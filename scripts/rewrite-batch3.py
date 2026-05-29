"""Rewrite callout, hook-question, hook-stat (hook-stat-punch), tech-benchmark, tech-release."""
import re

FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    src = f.read()

def replace_fn(src: str, fn_name: str, new_body: str) -> tuple[str, bool]:
    pat = re.compile(
        rf"(function {fn_name}\(td: Extract<TemplateDataType,.*?(?=\n// ))",
        re.DOTALL,
    )
    m = pat.search(src)
    if not m:
        print(f"  NOT FOUND: {fn_name}")
        return src, False
    src = src[: m.start()] + new_body + src[m.end() :]
    print(f"  OK: {fn_name}")
    return src, True


# ─── 1. CALLOUT ──────────────────────────────────────────────────────────────
CALLOUT = r'''function renderCalloutInner(td: Extract<TemplateDataType, { template: "callout" }>): string {
  const icon = escapeHtml(td.icon ?? "💡");
  const items = td.items
    ? td.items.map((it: string) => `<div class="ct-item"><span class="ct-check">✓</span><span class="ct-text">${escapeHtml(it)}</span></div>`).join("")
    : "";
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="ct-badge"><span class="ct-icon">${icon}</span><span class="ct-label">${escapeHtml(td.tag ?? "CALLOUT")}</span></div>
</div>
<div class="content">
  <div class="ct-eyebrow">${escapeHtml(td.eyebrow ?? "")}</div>
  <div class="ct-line"></div>
  <div class="statement">${escapeHtml(td.statement)}</div>
  ${items ? `<div class="ct-items">${items}</div>` : ""}
</div>
<div class="dynamic-subtitle"><div class="sub-line"></div></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 2. HOOK-QUESTION ────────────────────────────────────────────────────────
HOOK_QUESTION = r'''function renderHookQuestionInner(td: Extract<TemplateDataType, { template: "hook-question" }>): string {
  const tagIcon  = td.tagIcon ?? "💡";
  const tagLabel = escapeHtml(td.tagLabel);
  const qLabel   = escapeHtml(td.questionLabel ?? "Câu hỏi của ngày");
  const qText    = escapeHtml(td.questionText);
  const hint     = escapeHtml(td.hintText ?? "Câu trả lời ngay sau đây");
  return `
<div class="top-line"></div>
<div class="bg"></div>
<div class="scanlines"></div>
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="zone-top">
  <div class="tag-left"><span class="tag-icon">${tagIcon}</span><span class="tag-text">${tagLabel}</span></div>
  <div class="episode-info"><div class="ep-num">01</div><div class="ep-label">Mở đầu</div></div>
</div>
<div class="zone-mid">
  <div class="circle-wrap">
    <div class="circle-outer"></div>
    <div class="circle-inner"></div>
    <div class="circle-tick"></div>
    <div class="circle-dot"></div>
    <div class="q-mark">?</div>
  </div>
  <div class="q-label">${qLabel}</div>
  <div class="q-text shimmer-sweep-target">${qText}</div>
  <div class="hint"><span class="hint-arrow">↓</span><span class="hint-text">${hint}</span></div>
</div>
<div class="zone-bot">
  <div class="progress-wrap">
    <div class="prog-track"><div class="prog-fill"></div></div>
    <div class="prog-row"><span class="prog-label">Thời lượng</span><span class="prog-time">2:00</span></div>
  </div>
</div>`.trim();
}'''

# ─── 3. HOOK-STAT (maps to hook-stat-punch template) ─────────────────────────
HOOK_STAT = r'''function renderHookStatInner(td: Extract<TemplateDataType, { template: "hook-stat" }>): string {
  const catIcon  = td.catIcon ?? "📊";
  const catLabel = escapeHtml(td.catLabel);
  const ctxLabel = td.ctxLabel   ? escapeHtml(td.ctxLabel)   : "";
  const statVal  = escapeHtml(td.statValue);
  const statSup  = td.statSup    ? escapeHtml(td.statSup)    : "";
  const statUnit = escapeHtml(td.statUnit);
  const headline = escapeHtml(td.headline);
  const source   = td.sourceText ? escapeHtml(td.sourceText) : "";
  return `
<div class="top-bar"></div>
<div class="bg"></div>
<div class="grid"></div>
<div class="v-rule"></div>
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="zone-top">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="cat-chip"><span class="cat-icon">${catIcon}</span><span class="cat-text">${catLabel}</span></div>
</div>
<div class="zone-mid">
  ${ctxLabel ? `<div class="ctx-label">${ctxLabel}</div>` : ""}
  <div class="stat-num">${statVal}${statSup ? `<sup>${statSup}</sup>` : ""}</div>
  <div class="stat-unit">${statUnit}</div>
  <div class="stat-headline">${headline}</div>
</div>
<div class="zone-bot">
  <div class="subtitle-bar"><div class="sub-pill"></div></div>
  <div class="source-row">
    <span class="source-text">${source}</span>
    <span class="source-cta">XEM NGAY</span>
  </div>
  <div class="bot-bar"></div>
</div>`.trim();
}'''

# ─── 4. TECH-BENCHMARK ───────────────────────────────────────────────────────
TECH_BENCHMARK = r'''function renderTechBenchmarkInner(td: Extract<TemplateDataType, { template: "tech-benchmark" }>): string {
  const rowsHtml = td.items.map(item => {
    const bg = BENCH_COLORS[item.color ?? (item.winner ? "green" : "indigo")] ?? BENCH_COLORS.indigo;
    return `<div class="chart-row">
  <div class="chart-label">${escapeHtml(item.label)}</div>
  <div class="bar-track"><div class="bar-fill${item.winner ? " winner" : ""}" style="width:${item.value}%;background:${bg}"><span>${escapeHtml(item.displayValue)}</span></div></div>
  ${item.winner ? `<span class="winner-label">🏆</span>` : ""}
</div>`;
  }).join("\n");
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="bench-badge"><span class="bench-icon">📊</span><span class="bench-text">Perf Test</span></div>
</div>
<div class="bench-header">
  <div class="bench-tag">${escapeHtml(td.tag)}</div>
  <div class="bench-headline">${escapeHtml(td.headline)}</div>
  <div class="bench-meta">${escapeHtml(td.metric)}</div>
</div>
<div class="chart-section">
  <div class="chart-title">Higher is better</div>
  <div class="chart-rows">${rowsHtml}</div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 5. TECH-RELEASE ─────────────────────────────────────────────────────────
TECH_RELEASE = r'''function renderTechReleaseInner(td: Extract<TemplateDataType, { template: "tech-release" }>): string {
  const itemsHtml = td.items.map(item => {
    const c = CHANGELOG_COLORS[item.type];
    return `<div class="cl-item"><span class="cl-badge ${item.type}" style="background:${c.bg};color:${c.text};border:1px solid ${c.border}">${c.label.toLowerCase()}</span><div class="cl-text">${escapeHtml(item.text)}</div></div>`;
  }).join("\n");
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="release-badge"><div class="release-dot"></div><span class="release-text">New Release</span></div>
</div>
<div class="version-hero">
  <div class="pkg-name">${escapeHtml(td.packageName)}</div>
  <div class="version-num">${escapeHtml(td.version)}</div>
  ${td.versionName ? `<div class="version-name">${escapeHtml(td.versionName)}</div>` : ""}
  ${td.releaseDate ? `<div class="release-date">${escapeHtml(td.releaseDate)}</div>` : ""}
</div>
<div class="divider"></div>
<div class="changelog">
  <div class="cl-title">What's Changed</div>
  <div class="cl-items">${itemsHtml}</div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# Apply all replacements
for fn_name, new_body in [
    ("renderCalloutInner",       CALLOUT),
    ("renderHookQuestionInner",  HOOK_QUESTION),
    ("renderHookStatInner",      HOOK_STAT),
    ("renderTechBenchmarkInner", TECH_BENCHMARK),
    ("renderTechReleaseInner",   TECH_RELEASE),
]:
    src, _ = replace_fn(src, fn_name, new_body)

with open(FILE, "w", encoding="utf-8") as f:
    f.write(src)

print("Done — all 5 functions rewritten.")
