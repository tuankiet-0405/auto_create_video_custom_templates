import re
FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    content = f.read()

# Fix BENCH_COLORS and CHANGELOG_COLORS missing
colors_code = """
const BENCH_COLORS: Record<string, string> = {
  indigo: "linear-gradient(90deg, #4f46e5, #3b82f6)",
  cyan: "linear-gradient(90deg, #0891b2, #06b6d4)",
  fuchsia: "linear-gradient(90deg, #c026d3, #d946ef)",
  rose: "linear-gradient(90deg, #e11d48, #f43f5e)",
  emerald: "linear-gradient(90deg, #059669, #10b981)",
  green: "linear-gradient(90deg, #16a34a, #22c55e)",
};

const CHANGELOG_COLORS: Record<string, { bg: string; text: string; border: string; label: string }> = {
  feat: { bg: "#064e3b", text: "#34d399", border: "#059669", label: "Feature" },
  fix: { bg: "#7f1d1d", text: "#f87171", border: "#dc2626", label: "Bug Fix" },
  dep: { bg: "#4c1d95", text: "#a78bfa", border: "#7c3aed", label: "Deprecation" },
  break: { bg: "#7c2d12", text: "#fb923c", border: "#ea580c", label: "Breaking" },
};
"""
if "BENCH_COLORS" not in content:
    content = content.replace("export interface ComposeArgs", colors_code + "\nexport interface ComposeArgs")

# Fix HookCinematic
content = re.sub(r'\{ template:\s*"hook"\s*\}', '{ template: "hook-cinematic" }', content)
content = content.replace('td.bgSrc', 'false')
content = content.replace('td.kenBurns', '"zoom-in"')
content = content.replace('td.subhead', '(td as any).subhead')
content = content.replace('td.headline', '(td as any).headline')

# Fix renderOutroInner call (it takes 1 arg but was called with 3)
content = content.replace('inner = renderOutroInner(td, tiktok, tiktokAvatarRelPath);', 'inner = renderOutroInner(td);')

# Remove duplicate helpers at bottom
m = re.search(r"// ── HELPERS ──[\s\S]*", content)
if m:
    helpers_block = m.group(0)
    # just keep the first buildScene, escapeHtml, renderTiktokCard
    new_helpers = "// ── HELPERS ──\n"
    
    m_build = re.search(r"(function buildScene\([^\{]*\{[\s\S]*?\n\})", helpers_block)
    if m_build: new_helpers += m_build.group(1) + "\n\n"
    
    m_esc = re.search(r"(function escapeHtml\([^\{]*\{[\s\S]*?\n\})", helpers_block)
    if m_esc: new_helpers += m_esc.group(1) + "\n\n"
    
    m_tt = re.search(r"(function renderTiktokCard\([^\{]*\{[\s\S]*?\n\})", helpers_block)
    if m_tt: new_helpers += m_tt.group(1) + "\n"
    
    content = content[:m.start()] + new_helpers

with open(FILE, "w", encoding="utf-8") as f:
    f.write(content)
print("Patched completely!")
