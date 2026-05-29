import { readFile, writeFile, mkdir, copyFile } from "node:fs/promises";
import { join, dirname, basename } from "node:path";
import { fileURLToPath } from "node:url";
import pLimit from "p-limit";
import { ScriptSchema, type Script } from "./render/script-schema.js";
import { loadConfig } from "./config.js";
import { createTtsClient } from "./tts/tts-client.js";
import { fetchImage } from "./assets/image-fetcher.js";
import { takeScreenshot } from "./assets/screenshot-taker.js";
import { getDurationSec, concatWithSilence, mixSfxOntoVoice, type SfxMixSpec } from "./assets/audio-tools.js";
import { indexSfxLibrary, pickSfxForScene, defaultPlayback } from "./assets/sfx-selector.js";
import { existsSync } from "node:fs";

import { parsePhoneticMappings } from "./utils/phonetic-parser.js";
import { parseSrtToWords, applyPhoneticMappings } from "./assets/srt/srt-parser.js";
import { composeHtml } from "./render/html-composer.js";
import { renderWithHyperframes } from "./render/hyperframes-runner.js";
import { log } from "./utils/logger.js";

const TOTAL_STEPS = 8;
const DURATION_MIN_SEC = 48;
const DURATION_MAX_SEC = 72;
const SCENE_GAP_SEC = 0.3;

/** Templates that require a Puppeteer screenshot of the source URL. */
const IMG_TEMPLATES = new Set([
  "img-evidence", "img-witness", "img-anchor",
  // Tech templates: optional screenshotUrl — only shoot when provided
  "tech-repo", "tech-benchmark", "tech-release", "tech-model",
]);
/**
 * Extra seconds added to the outro scene visual duration AFTER the voice ends.
 * Gives the TikTok follow card time to be read by the viewer (otherwise the
 * video ends a few hundred ms after the card slides up + click animation).
 * Audio stays silent during this hold; visual stays on screen.
 */
const OUTRO_HOLD_SEC = 3;

const __dirname = dirname(fileURLToPath(import.meta.url));
const TPL_DIR = join(__dirname, "../templates");
/** Path to the SFX library (relative to project root) */
const SFX_DIR = join(__dirname, "..", "assets", "sfx");

const HYPERFRAMES_CONFIG = {
  $schema: "https://hyperframes.heygen.com/schema/hyperframes.json",
  registry: "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
  paths: {
    blocks: "compositions",
    components: "compositions/components",
    assets: "assets",
  },
};

export async function runPipeline(scriptPath: string): Promise<void> {
  const cfg = loadConfig();
  const outputDir = dirname(scriptPath);
  log.info(`Output directory: ${outputDir}`);

  // STEP 1
  log.step(1, TOTAL_STEPS, `Load env + validate script.json (TTS provider: ${cfg.ttsProvider})`);
  const raw = JSON.parse(await readFile(scriptPath, "utf8"));
  // Substitute env placeholder before validation (works for both providers)
  if (raw.voice?.voiceId === "${VIETNAMESE_VOICEID}" || raw.voice?.voiceId === "${VOICE_ID}") {
    raw.voice.voiceId = cfg.ttsProvider === "lucylab" ? cfg.lucylabVoiceId! : cfg.elevenlabsVoiceId!;
  }
  const script: Script = ScriptSchema.parse(raw);

  // STEP 2
  log.step(2, TOTAL_STEPS, "Write script.txt for CapCut");
  const fullText = script.scenes.map((s) => s.voiceText).join("\n\n");
  await writeFile(join(outputDir, "script.txt"), fullText);

  // STEP 3 + 4 in parallel: og:image fetch + screenshot (if needed) + TTS
  log.step(3, TOTAL_STEPS, "Fetch og:image + screenshot (parallel) + Step 4 TTS");
  const imgPath = join(outputDir, "images", "bg.jpg");
  const imgPromise = fetchImage(script.metadata.source.image, imgPath);

  // Screenshots: one per img-* scene, taken in parallel with TTS.
  // Each scene may override the URL via templateData.screenshotUrl;
  // otherwise falls back to script.metadata.source.url.
  const imgScenes = script.scenes.filter((s) =>
    IMG_TEMPLATES.has(s.templateData.template)
  );
  const screenshotJobs = imgScenes.flatMap((scene) => {
    const td = scene.templateData as { screenshotUrl?: string };
    const isTechTemplate = scene.templateData.template.startsWith("tech-");
    // img-* scenes: fall back to source.url if no screenshotUrl
    // tech-* scenes: only shoot if screenshotUrl explicitly provided
    const url = isTechTemplate
      ? td.screenshotUrl          // undefined → skip (filtered below)
      : (td.screenshotUrl ?? script.metadata.source.url);
    if (!url) return [];          // tech template without screenshotUrl → no screenshot
    const outPath = join(outputDir, "images", `screenshot-${scene.id}.jpg`);
    return [{ sceneId: scene.id, url, outPath }];
  });
  const screenshotLimit = pLimit(2);   // max 2 Puppeteer browsers at once (~400-800MB RAM)
  const screenshotPromises = screenshotJobs.map((job) =>
    screenshotLimit(() => takeScreenshot(job.url, job.outPath))
      .then((r) => ({ ...r, sceneId: job.sceneId, relPath: `images/screenshot-${job.sceneId}.jpg` }))
  );

  // STEP 4
  const ttsClient = createTtsClient(cfg);
  // Concurrency: LucyLab requires 1 (only 1 concurrent export per key);
  // ElevenLabs supports parallel calls but we keep 1 by default to be polite.
  const limit = pLimit(cfg.ttsConcurrency);
  const voiceDir = join(outputDir, "voice");
  await mkdir(voiceDir, { recursive: true });

  const sceneAudioPromises = script.scenes.map((scene) =>
    limit(async () => {
      const out = join(voiceDir, `scene-${scene.id}.mp3`);
      const srtOut = join(voiceDir, `scene-${scene.id}.srt`);

      // IDEMPOTENT: skip TTS if voice file already exists.
      // To force re-TTS for a scene, delete its mp3 file before running.
      // This saves API quota when only some scenes' voiceText changed.
      const parsed = parsePhoneticMappings(scene.voiceText);

      if (existsSync(out)) {
        const dur = await getDurationSec(out);
        log.info(`  scene ${scene.id}: REUSE existing mp3 (${dur.toFixed(2)}s) — delete to force re-TTS`);
        let words = parseSrtToWords(srtOut, 0);
        words = applyPhoneticMappings(words, parsed.mappings);
        return { id: scene.id, path: out, durationSec: dur, srtOut, words };
      }

      log.info(`  TTS scene ${scene.id} (${parsed.ttsText.length} chars)...`);
      await ttsClient.generate(parsed.ttsText, out, srtOut);
      const dur = await getDurationSec(out);
      log.info(`  scene ${scene.id}: ${dur.toFixed(2)}s`);
      let words = parseSrtToWords(srtOut, 0);
      words = applyPhoneticMappings(words, parsed.mappings);
      return { id: scene.id, path: out, durationSec: dur, srtOut, words };
    }),
  );

  const [imgResult, screenshotResults, sceneAudio] = await Promise.all([
    imgPromise,
    Promise.all(screenshotPromises),
    Promise.all(sceneAudioPromises),
  ]);

  let bgImageRelPath: string | null = null;
  if (imgResult.success) {
    bgImageRelPath = "images/bg.jpg";
  } else {
    log.warn(`Background image fetch failed: ${imgResult.reason} → using gradient fallback`);
  }

  const screenshotMap = new Map<string, string | null>();
  for (const r of screenshotResults) {
    if (r.success) {
      log.info(`  Screenshot [${r.sceneId}]: ${r.relPath}`);
      screenshotMap.set(r.sceneId, r.relPath);
    } else {
      log.warn(`  Screenshot [${r.sceneId}] failed: ${(r as any).reason} → using fallback UI`);
      screenshotMap.set(r.sceneId, null);
    }
  }

  // Copy video-showcase clips into outputDir/clips/ so HyperFrames can serve them.
  // User supplies videoFile as an absolute path in the JSON; pipeline normalises it
  // to a relative path ("clips/<basename>") after copying.
  const videoScenes = script.scenes.filter(
    (s) => s.templateData.template === "video-showcase-b2"
  );
  if (videoScenes.length > 0) {
    const clipsDir = join(outputDir, "clips");
    await mkdir(clipsDir, { recursive: true });
    for (const scene of videoScenes) {
      const td = scene.templateData as { videoFile: string };
      const srcAbs = td.videoFile;
      const destName = basename(srcAbs);
      const destAbs = join(clipsDir, destName);
      const relPath = `clips/${destName}`;
      if (!existsSync(destAbs)) {
        await copyFile(srcAbs, destAbs);
        log.info(`  Video clip [${scene.id}]: copied ${destName} → ${relPath}`);
      } else {
        log.info(`  Video clip [${scene.id}]: REUSE ${relPath}`);
      }
      // Patch in-memory so html-composer sees the relative path
      td.videoFile = relPath;
    }
  }

  // STEP 5
  log.step(5, TOTAL_STEPS, "Concat voice scenes + mix SFX layer");
  const voiceRawMp3 = join(outputDir, "voice-raw.mp3");
  const voiceMp3 = join(outputDir, "voice.mp3");
  await concatWithSilence(sceneAudio.map((a) => a.path), SCENE_GAP_SEC, voiceRawMp3);

  // Compute scene start times (cumulative voice durations + gaps)
  let cursor = 0;
  const sceneStarts: Record<string, number> = {};
  for (const a of sceneAudio) {
    sceneStarts[a.id] = cursor;
    cursor += a.durationSec + SCENE_GAP_SEC;
  }

  // Build SFX mix list using smart 3-tier selector
  const sfxIndex = indexSfxLibrary(SFX_DIR);
  const indexCats = Object.keys(sfxIndex).length;
  const indexFiles = Object.values(sfxIndex).reduce((s, a) => s + a.length, 0);
  log.info(`  SFX library: ${indexFiles} files in ${indexCats} categories`);

  const sfxList: SfxMixSpec[] = [];
  for (const scene of script.scenes) {
    const startSec = sceneStarts[scene.id];

    // Tier 1: explicit override in script.json
    if (scene.sfx) {
      if (scene.sfx.name === "none") {
        log.info(`  scene ${scene.id}: SFX disabled (explicit "none")`);
        continue;
      }
      const sfxPath = join(SFX_DIR, `${scene.sfx.name}.mp3`);
      if (existsSync(sfxPath)) {
        sfxList.push({ path: sfxPath, startSec: startSec + scene.sfx.startOffsetSec, volume: scene.sfx.volume });
        log.info(`  scene ${scene.id}: SFX override -> ${scene.sfx.name}.mp3`);
      } else {
        log.warn(`  scene ${scene.id}: explicit SFX not found, skipping: ${scene.sfx.name}.mp3`);
      }
      continue;
    }

    // Tier 2/3: smart selection by content + template
    const picked = pickSfxForScene({
      voiceText: scene.voiceText,
      templateName: scene.templateData.template,
      sceneId: scene.id,
      index: sfxIndex,
    });
    if (!picked) {
      log.warn(`  scene ${scene.id}: no SFX available (empty library?)`);
      continue;
    }

    const sfxPath = join(SFX_DIR, picked.relPath);
    const playback = defaultPlayback(picked);
    sfxList.push({ path: sfxPath, startSec: startSec + playback.offsetSec, volume: playback.volume });

    const why = picked.source === "semantic"
      ? `semantic match "${picked.matchedKeyword}"`
      : picked.source;
    log.info(`  scene ${scene.id}: SFX -> ${picked.relPath} (${why})`);
  }
  log.info(`  mixing ${sfxList.length} SFX into voice.mp3`);
  await mixSfxOntoVoice(voiceRawMp3, sfxList, voiceMp3);

  const totalAudioSec = await getDurationSec(voiceMp3);
  log.info(`  voice.mp3 total: ${totalAudioSec.toFixed(2)}s`);
  if (totalAudioSec < DURATION_MIN_SEC || totalAudioSec > DURATION_MAX_SEC) {
    log.warn(`Total duration ${totalAudioSec.toFixed(1)}s outside [${DURATION_MIN_SEC}, ${DURATION_MAX_SEC}]s tolerance — proceeding anyway`);
  }

  // STEP 6 — Compose HTML + write hyperframes project files
  log.step(6, TOTAL_STEPS, "Compose HTML + project files");

  // Resolve TikTok avatar — download URL if provided, else copy bundled default
  // Bundled avatar can be jpg/jpeg/png/webp — pick whichever exists
  const findBundledAvatar = (): string => {
    const baseDir = join(__dirname, "..", "assets");
    for (const ext of ["jpg", "jpeg", "png", "webp"]) {
      const p = join(baseDir, `avatar.${ext}`);
      if (existsSync(p)) return p;
    }
    throw new Error(`No bundled avatar found. Place an image at assets/avatar.{jpg,png,webp}`);
  };
  const bundledAvatar = findBundledAvatar();
  const ttAvatarExt = bundledAvatar.split(".").pop()!.toLowerCase();
  const ttAvatarFile = `tiktok-avatar.${ttAvatarExt}`;
  const ttAvatarOut = join(outputDir, ttAvatarFile);
  if (cfg.tiktok.avatarUrl) {
    const r = await fetchImage(cfg.tiktok.avatarUrl, ttAvatarOut);
    if (!r.success) {
      log.warn(`TikTok avatar download failed: ${r.reason} → falling back to bundled default`);
      await copyFile(bundledAvatar, ttAvatarOut);
    }
  } else {
    await copyFile(bundledAvatar, ttAvatarOut);
  }

  const html = composeHtml({
    script,
    sceneAudio: sceneAudio.map((a) => {
      return { id: a.id, durationSec: a.durationSec, words: a.words };
    }),
    gapSec: SCENE_GAP_SEC,
    bgImageRelPath,
    audioRelPath: "voice.mp3",
    screenshotMap,
    sourceDomain: script.metadata.source.domain,
    tiktok: cfg.tiktok,
    tiktokAvatarRelPath: ttAvatarFile,
    outroHoldSec: OUTRO_HOLD_SEC,
  });

  // hyperframes expects: index.html (NOT composition.html), hyperframes.json, meta.json in DIR
  await writeFile(join(outputDir, "index.html"), html);

  await writeFile(join(outputDir, "hyperframes.json"), JSON.stringify(HYPERFRAMES_CONFIG, null, 2));

  const slug = basename(outputDir);
  await writeFile(join(outputDir, "meta.json"), JSON.stringify({
    id: slug,
    name: script.metadata.title,
    createdAt: new Date().toISOString(),
  }, null, 2));

  // Copy template core files
  await copyFile(join(TPL_DIR, "styles.css"),    join(outputDir, "styles.css"));
  await copyFile(join(TPL_DIR, "animations.js"), join(outputDir, "animations.js"));
  // Copy assets folder (logo, etc.) to outputDir so relative paths work in index.html
  const assetsSrc = join(__dirname, "..", "assets");
  const assetsDest = join(outputDir, "assets");
  if (existsSync(assetsSrc)) {
    await mkdir(assetsDest, { recursive: true });
    // Copy logo specifically as it is critical for branding
    if (existsSync(join(assetsSrc, "logo-saoviet.png"))) {
      await copyFile(join(assetsSrc, "logo-saoviet.png"), join(assetsDest, "logo-saoviet.png"));
    }
  }

  // STEP 7
  log.step(7, TOTAL_STEPS, "Render with hyperframes");
  const videoPath = join(outputDir, "video.mp4");
  await renderWithHyperframes({ compositionDir: outputDir, outputPath: videoPath });

  // STEP 8
  log.step(8, TOTAL_STEPS, "Done");
  console.log("\n=== Result ===");
  console.log(`Video:  ${videoPath}`);
  console.log(`Audio:  ${voiceMp3}  (cho CapCut)`);
  console.log(`Script: ${join(outputDir, "script.txt")}  (cho CapCut auto-caption)`);
  console.log(`Tong thoi luong: ${totalAudioSec.toFixed(2)}s`);
}
