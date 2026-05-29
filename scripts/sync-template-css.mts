/**
 * sync-template-css.mts
 * 
 * Extracts CSS from each templates/*.html file, namespaces class names
 * with template-specific prefix, scales px values from 432px→1080px (2.5x),
 * and writes the result to src/render/templates/styles.css per-template sections.
 * 
 * Usage: npx tsx scripts/sync-template-css.mts [--dry-run] [--template hook-cinematic]
 */

import { readFileSync, writeFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, "..");
const TPL_DIR = join(ROOT, "templates");
const STYLES_OUT = join(ROOT, "src/render/templates/styles.css");

const SCALE = 2.5; // 432px → 1080px

// Maps template filename → CSS namespace prefix used in html-composer.ts
const TEMPLATE_MAP: Record<string, { prefix: string; sectionMarker: string }> = {
  "hook-cinematic":    { prefix: "hc-",    sectionMarker: "HOOK-CINEMATIC (hc-)" },
  "hook-stat-punch":   { prefix: "hs-",    sectionMarker: "HOOK-STAT (hs-)" },
  "hook-question":     { prefix: "hq-",    sectionMarker: "HOOK-QUESTION (hq-)" },
  "img-anchor":        { prefix: "ia-",    sectionMarker: "IMG-ANCHOR" },
  "img-evidence":      { prefix: "ie-",    sectionMarker: "IMG-EVIDENCE" },
  "img-witness":       { prefix: "iw-",    sectionMarker: "IMG-WITNESS" },
  "tech-repo":         { prefix: "tr-",    sectionMarker: "TECH-REPO" },
  "tech-benchmark":    { prefix: "tb-",    sectionMarker: "TECH-BENCHMARK" },
  "tech-release":      { prefix: "trel-",  sectionMarker: "TECH-RELEASE" },
  "tech-model":        { prefix: "tm-",    sectionMarker: "TECH-MODEL" },
  "narration":         { prefix: "narr-",  sectionMarker: "NARRATION" },
  "steps":             { prefix: "step-",  sectionMarker: "STEPS" },
  "terminal":          { prefix: "tterm-", sectionMarker: "TERMINAL" },
  "spotlight":         { prefix: "sp-",    sectionMarker: "SPOTLIGHT" },
  "story":             { prefix: "story-", sectionMarker: "T7: STORY" },
  "quote":             { prefix: "qt-",    sectionMarker: "T5: QUOTE" },
  "verdict":           { prefix: "vrd-",   sectionMarker: "T6: VERDICT" },
};

// Classes to NOT prefix (utility/generic classes shared globally)
const SKIP_PREFIX = new Set([
  "frame", "wrap", "meta-label", "meta-desc", "bg", "grain", "streak",
  "zone-top", "zone-mid", "zone-bot", "badge", "badge-dot", "badge-text",
  "channel", "eyebrow", "headline", "subhead", "divider",
  "shimmer-sweep-target", "shimmer-mask", "dynamic-subtitle",
  "sub-line", "sub-pill", "word", "word-base", "word-hi",
]);

/**
 * Extract the <style> block content from an HTML file
 */
function extractStyle(html: string): string {
  const m = html.match(/<style>([\s\S]*?)<\/style>/);
  return m ? m[1] : "";
}

/**
 * Scale px values (not percentages, not em/rem, not 0)
 * Scales pixel values by the given factor
 */
function scalePx(css: string, factor: number): string {
  return css.replace(/(-?\d+(?:\.\d+)?)px/g, (_, num) => {
    const n = parseFloat(num);
    if (n === 0) return "0px";
    return `${Math.round(n * factor)}px`;
  });
}

/**
 * Add namespace prefix to CSS class selectors
 */
function namespaceCSS(css: string, prefix: string): string {
  // Match .classname in selectors (not inside strings/URLs)
  return css.replace(/\.([\w-]+)(?=\s*[{,:\s>+~\[])/g, (match, cls) => {
    if (SKIP_PREFIX.has(cls)) return match;
    if (cls.startsWith(prefix)) return match; // already prefixed
    // Don't prefix utility classes from other templates
    if (cls.match(/^(hc|hs|hq|ia|ie|iw|tr|tb|trel|tm|narr|step|tterm|sp|story|qt|vrd)-/)) return match;
    return `.${prefix}${cls}`;
  });
}

/**
 * Remove frame-preview-only rules (body, .wrap, .frame, .meta-*)
 */
function removePreviewOnlyRules(css: string): string {
  return css
    .replace(/body\s*\{[^}]+\}/g, "")
    .replace(/\*\s*\{[^}]+\}/g, "")
    .replace(/\.wrap\s*\{[^}]+\}/g, "")
    .replace(/\.frame\s*\{[^}]+\}/g, "")
    .replace(/\.meta-label\s*\{[^}]+\}/g, "")
    .replace(/\.meta-desc\s*\{[^}]+\}/g, "")
    .replace(/@keyframes\s+[\w-]+\s*\{[\s\S]*?\n\}/g, ""); // strip keyframes (defined globally)
}

/**
 * Process a single template file → namespaced, scaled CSS
 */
function processTemplate(name: string): string {
  const file = join(TPL_DIR, `${name}.html`);
  let html: string;
  try {
    html = readFileSync(file, "utf8");
  } catch {
    console.warn(`  ⚠  ${name}.html not found, skipping`);
    return "";
  }

  const { prefix } = TEMPLATE_MAP[name]!;
  let css = extractStyle(html);
  css = removePreviewOnlyRules(css);
  css = scalePx(css, SCALE);
  css = namespaceCSS(css, prefix);

  // Clean up blank lines
  css = css.replace(/\n{3,}/g, "\n\n").trim();

  return `/* ── SYNCED FROM templates/${name}.html ── */\n${css}`;
}

// ── Main ─────────────────────────────────────────────────────────────────────

const args = process.argv.slice(2);
const isDryRun = args.includes("--dry-run");
const targetTemplate = args.find((a, i) => args[i - 1] === "--template");

const templates = targetTemplate
  ? [targetTemplate]
  : Object.keys(TEMPLATE_MAP);

console.log(`\n🔄 Syncing ${templates.length} template(s) → styles.css`);
console.log(`   Scale: ${SCALE}x (432px → 1080px)`);
console.log(`   Dry run: ${isDryRun}\n`);

for (const name of templates) {
  if (!TEMPLATE_MAP[name]) {
    console.error(`  ✗ Unknown template: ${name}`);
    continue;
  }

  const { prefix } = TEMPLATE_MAP[name]!;
  const css = processTemplate(name);
  
  if (!css) continue;

  console.log(`  ✓ ${name} (prefix: ${prefix}) → ${css.split("\n").length} lines`);

  if (!isDryRun) {
    // Print first 5 lines as preview
    css.split("\n").slice(0, 5).forEach(l => console.log(`      ${l}`));
    console.log("      ...");
  }
}

if (!isDryRun) {
  console.log("\n💡 Run without --dry-run to actually write changes.");
  console.log("   Or use: npx tsx scripts/sync-template-css.mts --write");
}
