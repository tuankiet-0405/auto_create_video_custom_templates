import { z } from "zod";

// ── Template data shapes (discriminated by template field) ─────────────────

// hook-cinematic: breaking news, drama, sự kiện lớn
const HookCinematicData = z.object({
  template: z.literal("hook-cinematic"),
  eyebrow: z.string().min(1).max(40),          // e.g. "Tin nổi bật hôm nay"
  headline: z.string().min(1).max(60),          // 2–3 line dramatic headline
  subhead: z.string().max(80).optional(),        // italic descriptive sentence
  badgeLabel: z.string().max(20).optional(),     // e.g. "BREAKING" (default "BREAKING")
  channelName: z.string().max(30).optional(),    // shown top-right
  tickerText: z.string().max(120).optional(),    // scrolling ticker at bottom
});

// hook-stat: số liệu lớn, kỷ lục, Top N, milestone
const HookStatData = z.object({
  template: z.literal("hook-stat"),
  catIcon: z.string().max(4).optional(),         // emoji icon e.g. "📊"
  catLabel: z.string().min(1).max(30),           // e.g. "Số liệu hôm nay"
  ctxLabel: z.string().max(60).optional(),       // monospace context e.g. "GitHub Trending"
  statValue: z.string().min(1).max(12),          // e.g. "12" (big number)
  statSup: z.string().max(6).optional(),         // superscript e.g. "k", "%", "M"
  statUnit: z.string().min(1).max(60),           // e.g. "⭐ Stars · Trong 48 giờ"
  headline: z.string().min(1).max(100),          // descriptive sentence
  sourceText: z.string().max(50).optional(),     // e.g. "github.com · 15/05/2026"
  channelName: z.string().max(30).optional(),
});

// hook-question: explainer, how-to, curiosity gap, "Bạn có biết...?"
const HookQuestionData = z.object({
  template: z.literal("hook-question"),
  tagIcon: z.string().max(4).optional(),         // emoji e.g. "💡"
  tagLabel: z.string().min(1).max(30),           // e.g. "Giải thích"
  questionLabel: z.string().max(40).optional(),  // e.g. "Câu hỏi của ngày"
  questionText: z.string().min(1).max(100),      // main question text (may contain <em>)
  hintText: z.string().max(60).optional(),       // e.g. "Câu trả lời ngay sau đây"
  channelName: z.string().max(30).optional(),
});

// hook: legacy / general fallback

const ComparisonSpec = z.object({
  name: z.string().min(1).max(12).describe("Short spec label e.g. 'Chip', 'Camera', 'Pin', 'Gi\u00e1'"),
  score: z.number().min(0).max(10).describe("Score 0-10 for this spec"),
});

const ComparisonSide = z.object({
  label: z.string().min(1).max(30),
  value: z.string().min(1).max(20),
  color: z.enum(["cyan", "purple"]),
  specs: z.array(ComparisonSpec).min(2).max(5).optional()
    .describe("2-4 spec scores shown as bar chart. Include if comparison-v2 template is used."),
  totalScore: z.number().min(0).max(10).optional()
    .describe("Overall score 0-10, displayed large at bottom of card. Auto-calculated if omitted."),
});

const ComparisonData = z.object({
  template: z.literal("comparison"),
  headline: z.string().describe("Main title for the comparison scene"),
  eyebrow: z.string().max(30).optional().describe("Small label above headline e.g. '\u0110\u1ed0I \u0110\u1ea6U TR\u1ef0C TI\u1ebcP'"),
  left: ComparisonSide,
  right: ComparisonSide.extend({ winner: z.boolean().optional() }),
});


const OutroData = z.object({
  template: z.literal("outro"),
  ctaTop: z.string().min(1).max(30),
  channelName: z.string().min(1).max(30),
  source: z.string().min(1).max(40),
});

// ── New templates (added alongside html-composer render functions) ────────────



const BreakingFact = z.object({
  label: z.string().min(1).max(30),
  value: z.string().min(1).max(40),
});


const TimelineEvent = z.object({
  date: z.string().min(1).max(40),
  event: z.string().min(1).max(80),
  subtext: z.string().max(60).optional(),
});

const TimelineData = z.object({
  template: z.literal("timeline"),
  tag: z.string().min(1).max(30),
  title: z.string().min(1).max(80),
  events: z.array(TimelineEvent).min(2).max(4),
});

const QuoteData = z.object({
  template: z.literal("quote"),
  quote: z.string().min(1).max(200),
  author: z.string().min(1).max(50),
  eyebrow: z.string().max(60).optional(),
  role: z.string().max(60).optional(),
  context: z.string().max(60).optional(),
});

const VerdictData = z.object({
  template: z.literal("verdict"),
  icon: z.string().min(1).max(4).optional(),
  verdictLabel: z.string().min(1).max(30),
  title: z.string().min(1).max(80),
  points: z.array(z.string().min(1).max(80)).min(1).max(4),
  scorePct: z.number().min(0).max(100).optional(),
});

const StoryData = z.object({
  template: z.literal("story"),
  tag: z.string().min(1).max(30),
  title: z.string().min(1).max(80),
  body: z.string().min(1).max(200),
  source: z.string().max(50).optional(),
});

// ── Spotlight template ─────────────────────────────────────────────────────────

const SpotlightStat = z.object({
  value: z.string().min(1).max(20),
  label: z.string().min(1).max(30),
});

/** Person / event spotlight with stats and tags */
const SpotlightData = z.object({
  template: z.literal("spotlight"),
  icon: z.string().min(1).max(4).optional(),             // emoji e.g. "🚀"
  eyebrow: z.string().min(1).max(40),         // e.g. "Nhân vật tuần này"
  title: z.string().min(1).max(80),           // person/event name
  body: z.string().min(1).max(200),          // short paragraph
  stats: z.array(SpotlightStat).min(1).max(3).optional(), // e.g. [{value:"$157B",label:"Định giá"}]
  tags: z.array(z.string().min(1).max(25)).min(1).max(4).optional(), // e.g. ["AI","Leadership"]
});

// ── Image+Screenshot templates ───────────────────────────────────────────────
// Source domain / URL come from script.metadata.source at pipeline render time.
// Template data only holds the editorial content fields.

/** Screenshot card on top, stat + headline below */
const ImgEvidenceData = z.object({
  template: z.literal("img-evidence"),
  tag: z.string().min(1).max(30),
  headline: z.string().min(1).max(80),
  caption: z.string().max(40).optional(),
  stats: z.array(z.object({
    label: z.string().min(1).max(20),
    value: z.string().min(1).max(20),
  })).max(3).optional(),
  body: z.string().max(100).optional(),
  /** URL to screenshot for THIS scene. Overrides script.metadata.source.url. */
  screenshotUrl: z.string().url().optional(),
});

/** Full-bleed screenshot background + overlay text */
const ImgWitnessData = z.object({
  template: z.literal("img-witness"),
  eyebrow: z.string().min(1).max(30),
  headline: z.string().min(1).max(100),
  body: z.string().max(120).optional(),
  /** URL to screenshot for THIS scene. Overrides script.metadata.source.url. */
  screenshotUrl: z.string().url().optional(),
});

/** Compact text block + prominent screenshot card + citation strip */
const ImgAnchorData = z.object({
  template: z.literal("img-anchor"),
  tag: z.string().min(1).max(30),
  headline: z.string().min(1).max(80),
  chips: z.array(z.string().min(1).max(25)).min(1).max(4),
  citation: z.object({
    title: z.string().min(1).max(80),
    domain: z.string().min(1).max(40),
  }).optional(),
  /** URL to screenshot for THIS scene. Overrides script.metadata.source.url. */
  screenshotUrl: z.string().url().optional(),
});


// ── Tech-specific templates ──────────────────────────────────────────────────

/** GitHub repository showcase */
const TechRepoData = z.object({
  template: z.literal("tech-repo"),
  repoOwner: z.string().min(1).max(40),
  repoName: z.string().min(1).max(40),
  headline: z.string().min(1).max(80),
  desc: z.string().max(120).optional(),
  stars: z.string().min(1).max(20),
  forks: z.string().min(1).max(20),
  language: z.string().min(1).max(30),
  languageColor: z.string().max(10).optional(), // hex e.g. "#3178c6"
  /** URL to screenshot for THIS scene (GitHub repo page). */
  screenshotUrl: z.string().url().optional(),
});

const BenchmarkItem = z.object({
  label: z.string().min(1).max(30),
  /** Relative width 0–100 (used for bar %) */
  value: z.number().min(0).max(100),
  displayValue: z.string().min(1).max(20),
  winner: z.boolean().optional(),
  color: z.enum(["green", "indigo", "amber", "cyan", "red"]).optional(),
});

/** Performance bar-chart comparison */
const TechBenchmarkData = z.object({
  template: z.literal("tech-benchmark"),
  tag: z.string().min(1).max(30),
  headline: z.string().min(1).max(80),
  metric: z.string().min(1).max(80),
  chartTitle: z.string().min(1).max(80).optional(),
  items: z.array(BenchmarkItem).min(2).max(6),
  screenshotUrl: z.string().url().optional(),
});

const ChangelogItem = z.object({
  type: z.enum(["feat", "fix", "perf", "break"]),
  text: z.string().min(1).max(120),
});

/** Version / release notes */
const TechReleaseData = z.object({
  template: z.literal("tech-release"),
  packageName: z.string().min(1).max(40),
  version: z.string().min(1).max(20),
  versionName: z.string().max(50).optional(),
  releaseDate: z.string().max(40).optional(),
  items: z.array(ChangelogItem).min(1).max(5),
  screenshotUrl: z.string().url().optional(),
});

const EvalScore = z.object({
  bench: z.string().min(1).max(30),
  score: z.string().min(1).max(20),
  context: z.string().max(30).optional(),
  isTop: z.boolean().optional(),
});

/** AI model launch card */
const TechModelData = z.object({
  template: z.literal("tech-model"),
  org: z.string().min(1).max(40),
  modelName: z.string().min(1).max(30),
  tagline: z.string().min(1).max(120),
  chips: z.array(z.string().min(1).max(25)).min(1).max(5),
  scores: z.array(EvalScore).min(2).max(4),
  screenshotUrl: z.string().url().optional(),
});

const CalloutData = z.object({
  template: z.literal("callout"),
  icon: z.string().max(4).optional(),
  tag: z.string().max(30).optional(),
  eyebrow: z.string().max(60).optional(),
  statement: z.string().min(1).max(200),
  items: z.array(z.string().max(100)).max(4).optional(),
});

// ── Fallback / general-purpose templates ────────────────────────────────────

/** Pure editorial text — universal fallback */
const NarrationData = z.object({
  template: z.literal("narration"),
  tag: z.string().min(1).max(30),
  text: z.string().min(1).max(300),
  /** Optional pull-quote / highlight sentence */
  highlight: z.string().max(120).optional(),
  source: z.string().max(80).optional(),
});

const StepItem = z.object({
  action: z.string().min(1).max(60),
  desc: z.string().max(80).optional(),
  /** Inline badge (e.g. "auto-deploy ✓") */
  badge: z.string().max(25).optional(),
});

/** Process / how-to with numbered steps */
const StepsData = z.object({
  template: z.literal("steps"),
  tag: z.string().min(1).max(30),
  title: z.string().min(1).max(80),
  steps: z.array(StepItem).min(2).max(4),
  /** 0-indexed step to highlight (default last) */
  activeStep: z.number().min(0).max(3).optional(),
});

const TerminalLine = z.object({
  type: z.enum(["cmd", "out-success", "out-info", "out-warn", "out-error", "out-dim", "blank"]),
  text: z.string().max(100).optional(),
});

/** Code / command / install scene */
const TerminalData = z.object({
  template: z.literal("terminal"),
  tag: z.string().min(1).max(30),
  headline: z.string().min(1).max(80),
  sub: z.string().max(100).optional(),
  lines: z.array(TerminalLine).min(1).max(12),
  /** Optional callout box below terminal */
  callout: z.string().max(120).optional(),
});

/** User-supplied video clip showcase — Sky Glass blue/white brand theme */

// ── Close template (visual outro — matches close.html) ───────────────────────
const CloseData = z.object({
  template: z.literal("close"),
  ctaTop: z.string().min(1).max(60),
  channelName: z.string().min(1).max(40),
  tagline: z.string().max(80).optional(),
});

// ── Headline template (breaking-news visual — matches headline.html) ──────────
const HeadlineFact = z.object({
  label: z.string().min(1).max(30),
  value: z.string().min(1).max(40),
});
const HeadlineData = z.object({
  template: z.literal("headline"),
  tag: z.string().min(1).max(40),
  title: z.string().min(1).max(120),
  facts: z.array(HeadlineFact).min(1).max(3),
  source: z.string().max(50).optional(),
});

// ── List template (numbered list visual — matches list.html) ──────────────────
const ListData = z.object({
  template: z.literal("list"),
  tag: z.string().min(1).max(40),
  title: z.string().min(1).max(80),
  items: z.array(z.string().min(1).max(80)).min(1).max(5),
  source: z.string().max(50).optional(),
});

// ── Video Showcase B2 (enhanced variant — matches video-showcase-B2.html) ─────
const VideoShowcaseB2Data = z.object({
  template: z.literal("video-showcase-b2"),
  tag: z.string().min(1).max(40),
  title: z.string().min(1).max(120),
  videoFile: z.string().min(1),
  caption: z.string().max(200).optional(),
  sourceUrl: z.string().max(80).optional(),
  ctaLabel: z.string().max(50).optional(),
  duration: z.string().max(10).optional(),
});


const FeatureItem = z.object({
  icon: z.string().max(4).optional(),
  title: z.string().min(1).max(60),
  desc: z.string().max(100).optional(),
});


export const TemplateData = z.discriminatedUnion("template", [
  // ── Hook variants (scene type=hook)
  HookCinematicData,
  HookStatData,
  HookQuestionData,
  // ── Body templates
  ComparisonData,
  OutroData,
  TimelineData,
  QuoteData,
  VerdictData,
  StoryData,
  SpotlightData,
  ImgEvidenceData,
  ImgWitnessData,
  ImgAnchorData,
  // Tech-specific
  TechRepoData,
  TechBenchmarkData,
  TechReleaseData,
  TechModelData,
  CalloutData,
  // Fallback / general-purpose
  NarrationData,
  StepsData,
  TerminalData,
  // ── Visual layout variants (standalone template files)
  CloseData,
  HeadlineData,
  ListData,
  VideoShowcaseB2Data,
]);


export type TemplateDataType = z.infer<typeof TemplateData>;

// ── SFX schema ─────────────────────────────────────────────────────────────
/**
 * Per-scene sound effect override. If omitted, the pipeline picks a default
 * SFX based on the template type (see SKILL.md / pipeline DEFAULT_SFX).
 *
 * `name` examples: "transition/whoosh-soft", "emphasis/ding", "alert/notification"
 *   → resolves to assets/sfx/<name>.mp3
 * Set `name: "none"` to explicitly disable SFX for this scene.
 */
const SfxSpec = z.object({
  name: z.string().min(1),
  /** Volume 0–1, default 0.4 (so SFX doesn't drown the voice) */
  volume: z.number().min(0).max(1).default(0.4),
  /** Seconds offset from scene start (default 0). Negative = before scene. */
  startOffsetSec: z.number().default(0),
});

export type SfxSpecType = z.infer<typeof SfxSpec>;

// ── Scene schema ───────────────────────────────────────────────────────────

const Scene = z.object({
  id: z.string().min(1),
  type: z.enum(["hook", "body", "outro"]),
  voiceText: z.string().min(1),
  templateData: TemplateData,
  /** Optional sound effect override (else pipeline picks per template) */
  sfx: SfxSpec.optional(),
});

/** Templates that are valid for the hook scene */
const HOOK_TEMPLATES = new Set(["hook-cinematic", "hook-stat", "hook-question"]);
/** Templates that are valid for the outro scene */
const OUTRO_TEMPLATES = new Set(["outro"]);

// ── Root schema ────────────────────────────────────────────────────────────

export const ScriptSchema = z.object({
  version: z.literal("1.0"),
  metadata: z.object({
    title: z.string().min(1),
    source: z.object({
      url: z.string(),
      domain: z.string(),
      image: z.string().url().nullable(),
    }),
    channel: z.string().min(1),
  }),
  voice: z.object({
    provider: z.literal("lucylab"),
    voiceId: z.string().min(1),
    speed: z.number().min(0.5).max(2.0),
  }),
  scenes: z
    .array(Scene)
    .min(5)
    .max(15, "scenes must have at most 15 items")
    .refine(
      (s) => s[0]?.type === "hook" && HOOK_TEMPLATES.has(s[0]?.templateData.template),
      { message: "scenes[0] must be type=hook with a hook-* template" }
    )
    .refine(
      (s) => s[s.length - 1]?.type === "outro" && OUTRO_TEMPLATES.has(s[s.length - 1]?.templateData.template),
      { message: "last scene must be type=outro" }
    ),
});

export type Script = z.infer<typeof ScriptSchema>;
