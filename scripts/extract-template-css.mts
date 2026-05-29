/**
 * extract-template-css.mts
 * 
 * Reads each templates/*.html, extracts the <style> block CSS,
 * scales px values 2.5× (432→1080), strips preview-only rules,
 * and prints the result for inclusion in styles.css.
 * 
 * Usage: npx tsx scripts/extract-template-css.mts
 */
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, "..");
const TPL_DIR = join(ROOT, "templates");
const STYLES_SRC = join(ROOT, "src/render/templates/styles.css");

const SCALE = 2.5;

// Templates to process in order
const TEMPLATES = [
  "hook-cinematic",
  "hook-stat-punch",
  "hook-question",
  "terminal",
  "tech-benchmark",
  "tech-repo",
  "tech-release",
  "tech-model",
  "img-anchor",
  "img-evidence",
  "img-witness",
  "narration",
  "steps",
  "spotlight",
  "quote",
  "verdict",
  "story",
];

function extractStyleBlock(html: string): string {
  const m = html.match(/<style>([\s\S]*?)<\/style>/i);
  return m ? m[1] : "";
}

function scalePx(css: string): string {
  return css.replace(/(-?\d*\.?\d+)px/g, (_, n) => {
    const v = parseFloat(n);
    if (v === 0) return "0";
    return `${Math.round(v * SCALE)}px`;
  });
}

// Rules to strip (preview/frame wrapper only)
function stripPreviewRules(css: string): string {
  // Remove * { } reset
  css = css.replace(/^\*\s*\{[^}]+\}/gm, "");
  // Remove body { } rules
  css = css.replace(/^body\s*\{[^}]+\}/gm, "");
  // Remove .wrap { }
  css = css.replace(/^\.wrap\s*\{[^}]+\}/gm, "");
  // Remove .frame { } and .frame::before/after
  css = css.replace(/^\.frame(?:::[\w-]+)?\s*\{[^}]+\}/gm, "");
  // Remove .label, .meta-label, .meta-desc
  css = css.replace(/^\.(label|meta-label|meta-desc)\s*\{[^}]+\}/gm, "");
  return css.replace(/\n{3,}/g, "\n\n");
}

// Extract the Sky Glass shared block (sg-* classes, top-bar, bottom-bar, etc.)
// This will be the SAME in all templates — we only need it once
function extractSharedSkyGlass(html: string): string {
  // Find the Sky Glass override comment
  const sgStart = html.indexOf("SKY GLASS");
  if (sgStart === -1) return "";
  const styleEnd = html.indexOf("</style>", sgStart);
  if (styleEnd === -1) return "";
  return html.substring(sgStart, styleEnd);
}

// Extract template-SPECIFIC rules (before the SKY GLASS section)
function extractTemplateSpecificRules(html: string): string {
  const css = extractStyleBlock(html);
  const sgIdx = css.indexOf("SKY GLASS");
  const specific = sgIdx > 0 ? css.substring(0, sgIdx) : css;
  return stripPreviewRules(specific);
}

// ── Main ──────────────────────────────────────────────────────────────────────

// 1. Extract shared Sky Glass CSS from first template that has it
let sharedSgCss = "";
for (const t of TEMPLATES) {
  const file = join(TPL_DIR, `${t}.html`);
  if (!existsSync(file)) continue;
  const html = readFileSync(file, "utf8");
  const sg = extractSharedSkyGlass(html);
  if (sg) {
    sharedSgCss = scalePx(stripPreviewRules(sg));
    break;
  }
}

// 2. Extract template-specific CSS
const sections: string[] = [];
for (const t of TEMPLATES) {
  const file = join(TPL_DIR, `${t}.html`);
  if (!existsSync(file)) {
    console.warn(`SKIP ${t}.html — not found`);
    continue;
  }
  const html = readFileSync(file, "utf8");
  const specific = extractTemplateSpecificRules(html);
  const scaled = scalePx(specific).trim();
  if (!scaled) continue;
  sections.push(
    `/* ═══════════════════════════════════════════════════════════\n` +
    `   TEMPLATE: ${t.toUpperCase()}\n` +
    `   Synced from templates/${t}.html (scaled 2.5×: 432→1080px)\n` +
    `   ═══════════════════════════════════════════════════════════ */\n${scaled}`
  );
}

// 3. Assemble output
const output = [
  "/* ═══════════════════════════════════════════════════════════════════════",
  "   SKY GLASS SHARED INFRASTRUCTURE — Used across ALL templates",
  "   Synced from templates/*.html Sky Glass override sections",
  "   ═══════════════════════════════════════════════════════════════════════ */",
  sharedSgCss,
  "",
  ...sections,
].join("\n");

// 4. Write to a new file for review
const outFile = join(ROOT, "src/render/templates/template-css-extracted.css");
writeFileSync(outFile, output, "utf8");
console.log(`✅ Written ${output.split("\n").length} lines → ${outFile}`);
console.log("   Review then copy relevant sections into styles.css");
