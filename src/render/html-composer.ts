import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import type { Script, TemplateDataType } from "./script-schema.js";
import type { TiktokConfig } from "../config.js";
import type { WordTiming } from "../assets/srt/srt-parser.js";
import { renderDynamicSubtitle } from "./subtitle-renderer.js";
import { renderSceneWithCheerio } from "./template-engine.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const TPL_DIR = join(__dirname, "../../templates");

const DEFAULT_TIKTOK: TiktokConfig = {
  displayName: "Sao Việt",
  handle: "@saoviet",
  followers: "1.2M followers",
};

export interface SceneAudio {
  id: string;
  durationSec: number;
  words?: WordTiming[];
}

export interface ComposeArgs {
  script: Script;
  sceneAudio: SceneAudio[];
  gapSec: number;
  bgImageRelPath: string | null;
  audioRelPath: string;
  screenshotMap: Map<string, string | null>;
  sourceDomain: string;
  tiktok?: TiktokConfig;
  tiktokAvatarRelPath?: string;
  outroHoldSec?: number;
}

export function composeHtml(args: ComposeArgs): string {
  const { script, sceneAudio, gapSec, bgImageRelPath, audioRelPath, screenshotMap, sourceDomain } = args;
  const tiktok = args.tiktok ?? DEFAULT_TIKTOK;
  const tiktokAvatar = args.tiktokAvatarRelPath ?? "tiktok-avatar.jpg";
  const outroHoldSec = args.outroHoldSec ?? 3;

  let cursor = 0;
  const timing = script.scenes.map((scene) => {
    const audio = sceneAudio.find((a) => a.id === scene.id);
    if (!audio) throw new Error(`No audio entry for scene id=${scene.id}`);
    const isOutro = scene.type === "outro";
    const dur = audio.durationSec + gapSec + (isOutro ? outroHoldSec : 0);
    const start = cursor;
    cursor += dur;
    return { scene, start, duration: dur };
  });
  const totalDuration = cursor;

  const sceneHtml = timing.map(({ scene, start, duration }) => {
    const audioInfo = sceneAudio.find((a) => a.id === scene.id);
    let subtitleHtml = "";
    if (audioInfo?.words && audioInfo.words.length > 0) {
      subtitleHtml = renderDynamicSubtitle(audioInfo.words);
    }
    return renderScene(scene, start, duration, bgImageRelPath, screenshotMap, sourceDomain, tiktok, tiktokAvatar, subtitleHtml);
  }).join("\n");

  const shellHtml = renderShell(script.metadata, tiktok);
  const animJs = readFileSync(join(TPL_DIR, "animations.js"), "utf8");
  const tpl = readFileSync(join(TPL_DIR, "base.html.tmpl"), "utf8");
  
  return tpl
    .replace("{{TITLE}}", escapeHtml(script.metadata.title))
    .replace(/{{TOTAL_DURATION}}/g, totalDuration.toFixed(2))
    .replace("{{STYLES}}", `<link rel="stylesheet" href="styles.css">`)
    .replace("{{SHELL}}", shellHtml)
    .replace("{{SCENES}}", sceneHtml)
    .replace(/src="voice\.mp3"/g, `src="${audioRelPath}"`)
    .replace('<script src="animations.js"></script>', `<script>\n${animJs}\n</script>`);
}

const GRAIN_OVERLAY_HTML = `<div id="grain-overlay" style="position:absolute;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:100;"><div class="grain-texture"></div></div>`;

function renderShell(metadata: Script["metadata"], tiktok: TiktokConfig): string {
  const handle = escapeHtml(tiktok.handle);
  const domain = escapeHtml(metadata.source.domain);
  return `
<!-- Shell: persistent brand elements -->
<div class="brand-shell-handle">
  <span class="handle-music">&#9835;</span>
  <span class="handle-text">${handle}</span>
</div>

<div class="brand-shell-keyword">
  <span>${escapeHtml(domain)}</span>
</div>

${GRAIN_OVERLAY_HTML}`.trim();
}

function renderScene(
  scene: Script["scenes"][number],
  start: number,
  duration: number,
  bgImageRelPath: string | null,
  screenshotMap: Map<string, string | null>,
  sourceDomain: string,
  tiktok: TiktokConfig,
  tiktokAvatarRelPath: string,
  subtitleHtml: string = ""
): string {
  const td = scene.templateData;
  const screenshotRelPath = screenshotMap.get(scene.id) ?? null;

  let inner: string | null = null;
  let layoutName: string = td.template;
  if (layoutName === 'outro') layoutName = 'close';
  if (layoutName === 'hook-stat') layoutName = 'hook-stat-punch';
  if (layoutName === 'comparison') layoutName = 'comparison-v2';

  // Try to use the dynamic HTML file inheriting engine first
  inner = renderSceneWithCheerio(TPL_DIR, td, screenshotRelPath, start);
  
  // If it returned a valid HTML block from the file, use it. Otherwise fallback.
  if (!inner) {
    throw new Error(`[Composer] Missing HTML template file for: ${td.template}. Please create templates/${td.template}.html`);
  }

  return `
<div class="scene clip" id="scene-${scene.id}" data-layout="${layoutName}" data-start="${start.toFixed(2)}" data-duration="${duration.toFixed(2)}">
  <div class="frame">
    ${inner}
    ${subtitleHtml}
  </div>
</div>`.trim();
}

function escapeHtml(val: any): string {
  if (val === undefined || val === null) return "";
  const s = String(val);
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}