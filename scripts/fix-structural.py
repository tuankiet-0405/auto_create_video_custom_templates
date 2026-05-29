import re
FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Remove subtitle-zone from list, video-showcase-b2, headline
for fn in ["renderListInner", "renderVideoShowcaseB2Inner", "renderHeadlineInner"]:
    m = re.search(r'(function ' + fn + r'\([^\{]*\{[\s\S]*?\n\})', content)
    if m:
        old_fn = m.group(1)
        new_fn = old_fn.replace('<div class="subtitle-zone"></div>\n', '')
        content = content.replace(old_fn, new_fn)

# 2. Fix callout structure
CALLOUT = r'''function renderCalloutInner(td: Extract<TemplateDataType, { template: "callout" }>): string {
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="ct-tag">${escapeHtml(td.tag ?? "Góc khuất")}</div>
  <div class="ct-line"></div>
  <div class="statement">${escapeHtml(td.statement)}</div>
</div>
<div class="dynamic-subtitle"><div class="sub-line"></div></div>
<div class="bottom-bar"></div>`.trim();
}'''
content = re.sub(r'function renderCalloutInner\([^\{]*\{[\s\S]*?\n\}', CALLOUT, content)

# 3. Fix Hook Cinematic
HOOK_CINEMATIC = r'''function renderHookCinematicInner(td: Extract<TemplateDataType, { template: "hook-cinematic" }>, bgImageRelPath: string | null): string {
  const bgHtml = bgImageRelPath 
    ? `<div class="bg kb-zoom-in" style="background-image: url('${bgImageRelPath}')"></div>` 
    : `<div class="bg gradient-news-dark"></div>`;
  const subhead = td.subhead ? `<div class="hook-subhead">${escapeHtml(td.subhead)}</div>` : "";
  return `${bgHtml}
<div class="overlay" style="opacity: 0.55"></div>
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="layout-hook">
  <div class="hook-headline shimmer-sweep-target">${escapeHtml(td.headline)}</div>
  ${subhead}
</div>
<div class="bot-bar"></div>`.trim();
}'''
content = re.sub(r'function renderHookCinematicInner\([^\{]*\{[\s\S]*?\n\}', HOOK_CINEMATIC, content)

# 4. Fix Narration
NARRATION = r'''function renderNarrationInner(td: Extract<TemplateDataType, { template: "narration" }>): string {
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="narr-tag">${escapeHtml(td.tag)}</div>
  <div class="headline">${escapeHtml(td.headline)}</div>
</div>
<div class="bottom-bar"></div>`.trim();
}'''
content = re.sub(r'function renderNarrationInner\([^\{]*\{[\s\S]*?\n\}', NARRATION, content)

# 5. Fix Quote
QUOTE = r'''function renderQuoteInner(td: Extract<TemplateDataType, { template: "quote" }>): string {
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="big-q">&ldquo;</div>
  <div class="headline">${escapeHtml(td.quote)}</div>
  <div class="rule"></div>
  <div class="author-row">
    <div class="author-name">${escapeHtml(td.author)}</div>
    ${td.role ? `<div class="author-role">${escapeHtml(td.role)}</div>` : ""}
  </div>
</div>
<div class="bottom-bar"></div>`.trim();
}'''
content = re.sub(r'function renderQuoteInner\([^\{]*\{[\s\S]*?\n\}', QUOTE, content)

# 6. Fix Spotlight
SPOTLIGHT = r'''function renderSpotlightInner(td: Extract<TemplateDataType, { template: "spotlight" }>): string {
  const statsHtml = td.stats?.map(s => `<div class="stat-box"><div class="stat-val">${escapeHtml(s.value)}</div><div class="stat-lbl">${escapeHtml(s.label)}</div></div>`).join("") ?? "";
  const tagsHtml = td.tags?.map(t => `<span class="sl-tag">${escapeHtml(t)}</span>`).join("") ?? "";
  return `
<div class="grain"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="sl-tag-row">${tagsHtml}</div>
  <div class="sl-title">${escapeHtml(td.title)}</div>
  <div class="sl-rule"></div>
  <div class="sl-desc">${escapeHtml(td.description)}</div>
  ${statsHtml ? `<div class="sl-stats">${statsHtml}</div>` : ""}
</div>
<div class="bottom-bar"></div>`.trim();
}'''
content = re.sub(r'function renderSpotlightInner\([^\{]*\{[\s\S]*?\n\}', SPOTLIGHT, content)

# 7. Fix Verdict
VERDICT = r'''function renderVerdictInner(td: Extract<TemplateDataType, { template: "verdict" }>): string {
  const pointsHtml = td.points.map(p => `<div class="vd-point"><span class="vd-check">✓</span><span class="vd-text">${escapeHtml(p)}</span></div>`).join("");
  return `
<div class="grain"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="vd-tag"><span class="vd-icon">${escapeHtml(td.icon ?? "⚖️")}</span><span class="vd-label">${escapeHtml(td.verdictLabel)}</span></div>
  <div class="vd-title">${escapeHtml(td.title)}</div>
  <div class="vd-rule"></div>
  <div class="vd-points">${pointsHtml}</div>
</div>
<div class="bottom-bar"></div>`.trim();
}'''
content = re.sub(r'function renderVerdictInner\([^\{]*\{[\s\S]*?\n\}', VERDICT, content)


with open(FILE, "w", encoding="utf-8") as f:
    f.write(content)
print("Structural fixes applied!")
