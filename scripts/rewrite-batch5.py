"""Rewrite outro (→ close template), breaking (→ headline), magazine (→ list),
plus clean-up split, comparison, stat-hero, feature-list with shared Sky Glass infra."""
import re

FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    src = f.read()


def replace_fn(src: str, fn_name: str, new_body: str) -> tuple[str, bool]:
    # Also match end of file (no next // comment)
    pat = re.compile(
        rf"(function {fn_name}\(td: Extract<TemplateDataType,.*?)(?=\nfunction |\n// |\nconst escapeHtml)",
        re.DOTALL,
    )
    m = pat.search(src)
    if not m:
        print(f"  NOT FOUND: {fn_name}")
        return src, False
    src = src[: m.start()] + new_body + "\n" + src[m.end() :]
    print(f"  OK: {fn_name}")
    return src, True


# ─── 1. OUTRO → close template ────────────────────────────────────────────────
OUTRO = r'''function renderOutroInner(
  td: Extract<TemplateDataType, { template: "outro" }>,
): string {
  return `
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<div class="sg-grid"></div>
<div class="orb orb-1"></div>
<div class="orb orb-2"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="episode-badge"><div class="ep-dot"></div><span class="ep-text">SẮP CHIẾU</span></div>
</div>
<div class="content">
  <div class="outro-tag">Hẹn gặp lại</div>
  <div class="thanks-block">
    <div class="thanks-small">Cảm ơn bạn đã xem</div>
    <div class="thanks-big">${escapeHtml(td.ctaTop)}</div>
  </div>
  <div class="ornament"><div class="orn-line"></div><span class="orn-icon">⭐</span><div class="orn-line"></div></div>
  <p class="channel-blurb">${escapeHtml(td.channelName)}</p>
  <div class="cta-group">
    <div class="cta-primary"><span class="cta-icon">🔔</span>ĐĂNG KÝ KÊNH NGAY</div>
  </div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 2. BREAKING → headline template ──────────────────────────────────────────
BREAKING = r'''function renderBreakingInner(td: Extract<TemplateDataType, { template: "breaking" }>): string {
  const facts = td.facts.map(f =>
    `<div class="fact"><div class="fact-label">${escapeHtml(f.label)}</div><div class="fact-value">${escapeHtml(f.value)}</div></div>`
  ).join("");
  const ticker = td.ticker ? `<div class="ticker-text">${escapeHtml(td.ticker)}</div>` : "";
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="alert-bar"><span class="alert-dot"></span><span class="alert-label">⚡ BREAKING</span></div>
  <div class="headline">${escapeHtml(td.title)}</div>
  <div class="facts">${facts}</div>
  ${ticker}
</div>
<div class="dynamic-subtitle"><div class="sub-line"></div></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 3. MAGAZINE → list template ──────────────────────────────────────────────
MAGAZINE = r'''function renderMagazineInner(td: Extract<TemplateDataType, { template: "magazine" }>): string {
  const items = td.items.map((item, i) =>
    `<div class="item"><div class="num">0${i + 1}</div><div class="text">${escapeHtml(item)}</div></div>`
  ).join("");
  const source = td.source ? `<div class="source">Nguồn: ${escapeHtml(td.source)}</div>` : "";
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="bg-num">${td.items.length}</div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="tag">${escapeHtml(td.tag)}</div>
  <div class="title">${escapeHtml(td.title)}</div>
  <div class="rule"></div>
  <div class="items">${items}</div>
  ${source}
</div>
<div class="dynamic-subtitle"><div class="sub-line"></div></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 4. SPLIT — no template file; add shared Sky Glass infra ──────────────────
SPLIT = r'''function renderSplitInner(td: Extract<TemplateDataType, { template: "split" }>): string {
  const subtext = td.subtext ? `<div class="split-subtext">${escapeHtml(td.subtext)}</div>` : "";
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"></div>
<div class="layout-split">
  <div class="split-top">
    <div class="split-stat">${escapeHtml(td.statValue)}</div>
    <div class="split-unit">${escapeHtml(td.statUnit)}</div>
  </div>
  <div class="split-bottom">
    <div class="split-rule"></div>
    <div class="split-title">${escapeHtml(td.title)}</div>
    ${subtext}
  </div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 5. COMPARISON ────────────────────────────────────────────────────────────
COMPARISON = r'''function renderComparisonInner(td: Extract<TemplateDataType, { template: "comparison" }>): string {
  const lColor = td.left.color;
  const rColor = td.right.color;
  const winnerClass = td.right.winner ? " card-winner" : "";
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"></div>
<div class="layout-comparison">
  <div class="cmp-card cmp-left color-${lColor}">
    <div class="cmp-label">${escapeHtml(td.left.label)}</div>
    <div class="cmp-value">${escapeHtml(td.left.value)}</div>
  </div>
  <div class="cmp-vs">VS</div>
  <div class="cmp-card cmp-right color-${rColor}${winnerClass}">
    <div class="cmp-label">${escapeHtml(td.right.label)}</div>
    <div class="cmp-value">${escapeHtml(td.right.value)}</div>
    ${td.right.winner ? '<div class="cmp-winner-badge">WINNER</div>' : ""}
  </div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 6. STAT-HERO ─────────────────────────────────────────────────────────────
STAT_HERO = r'''function renderStatHeroInner(td: Extract<TemplateDataType, { template: "stat-hero" }>): string {
  const context = td.context ? `<div class="stat-context">${escapeHtml(td.context)}</div>` : "";
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"></div>
<div class="layout-stat-hero">
  <div class="hero-label">${escapeHtml(td.label)}</div>
  <div class="hero-value">${escapeHtml(td.value)}</div>
  <div class="hero-rule"></div>
  <div class="hero-headline">${escapeHtml(td.headline)}</div>
  ${context}
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 7. FEATURE-LIST ──────────────────────────────────────────────────────────
FEATURE_LIST = r'''function renderFeatureListInner(td: Extract<TemplateDataType, { template: "feature-list" }>): string {
  const items = td.items.map(item =>
    `<div class="fl-item">
  <span class="fl-icon">${escapeHtml(item.icon ?? "✓")}</span>
  <div class="fl-body">
    <div class="fl-title">${escapeHtml(item.title)}</div>
    ${item.desc ? `<div class="fl-desc">${escapeHtml(item.desc)}</div>` : ""}
  </div>
</div>`
  ).join("\n");
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"></div>
<div class="layout-feature-list">
  <div class="fl-tag">${escapeHtml(td.tag)}</div>
  <div class="fl-title-main">${escapeHtml(td.title)}</div>
  <div class="fl-divider"></div>
  <div class="fl-items">${items}</div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# Apply all replacements
for fn_name, new_body in [
    ("renderOutroInner",       OUTRO),
    ("renderBreakingInner",    BREAKING),
    ("renderMagazineInner",    MAGAZINE),
    ("renderSplitInner",       SPLIT),
    ("renderComparisonInner",  COMPARISON),
    ("renderStatHeroInner",    STAT_HERO),
    ("renderFeatureListInner", FEATURE_LIST),
]:
    src, _ = replace_fn(src, fn_name, new_body)

with open(FILE, "w", encoding="utf-8") as f:
    f.write(src)

print("Done — batch 5 (7 functions) rewritten.")
