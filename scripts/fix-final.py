import re
FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Fix renderHookQuestionInner properties and signature
HOOK_QUESTION = r'''function renderHookQuestionInner(td: Extract<TemplateDataType, { template: "hook-question" }>): string {
  const hintHtml = td.hintText ? `<div class="hint"><span class="hint-arrow">↓</span><span class="hint-text">${escapeHtml(td.hintText)}</span></div>` : "";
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
  <div class="tag-left">
    <span class="tag-icon">${escapeHtml(td.tagIcon ?? "💡")}</span>
    <span class="tag-text">${escapeHtml(td.tagLabel)}</span>
  </div>
  <div class="episode-info">
    <div class="ep-num">01</div>
    <div class="ep-label">Mở đầu</div>
  </div>
</div>
<div class="zone-mid">
  <div class="circle-wrap">
    <div class="circle-outer"></div>
    <div class="circle-inner"></div>
    <div class="circle-tick"></div>
    <div class="circle-dot"></div>
    <div class="q-mark">?</div>
  </div>
  <div class="q-label">${escapeHtml(td.questionLabel ?? "Câu hỏi của ngày")}</div>
  <div class="q-text">${escapeHtml(td.questionText)}</div>
  ${hintHtml}
</div>
<div class="zone-bot">
  <div class="progress-wrap"><div class="prog-track"><div class="prog-fill"></div></div></div>
  <div class="subtitle-bar"></div>
  <div class="bot-bar"></div>
</div>`.trim();
}'''
content = re.sub(r'function renderHookQuestionInner\([^\{]*\{[\s\S]*?\n\}', HOOK_QUESTION, content)

# 2. Fix Spotlight (remove extra classes)
SPOTLIGHT = r'''function renderSpotlightInner(td: Extract<TemplateDataType, { template: "spotlight" }>): string {
  const statsHtml = td.stats?.map(s => `<div class="stat-box"><div class="stat-val">${escapeHtml(s.value)}</div><div class="stat-lbl">${escapeHtml(s.label)}</div></div>`).join("") ?? "";
  const tagsHtml = td.tags?.map(t => `<span class="sl-tag">${escapeHtml(t)}</span>`).join("") ?? "";
  return `
<div class="grain"></div>
<div class="sg-diag-gold"></div>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <span class="ch-dot"></span>
</div>
<div class="content">
  <div class="sl-tag-row">${tagsHtml}</div>
  <div class="sl-title">${escapeHtml(td.title)}</div>
  <div class="sl-rule"></div>
  <div class="sl-desc">${escapeHtml(td.body)}</div>
  ${statsHtml ? `<div class="sl-stats">${statsHtml}</div>` : ""}
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''
content = re.sub(r'function renderSpotlightInner\([^\{]*\{[\s\S]*?\n\}', SPOTLIGHT, content)

# 3. Fix Verdict (remove extra classes)
VERDICT = r'''function renderVerdictInner(td: Extract<TemplateDataType, { template: "verdict" }>): string {
  const pointsHtml = td.points.map(p => `<div class="vd-point"><span class="vd-check">✓</span><span class="vd-text">${escapeHtml(p)}</span></div>`).join("");
  return `
<div class="grain"></div>
<div class="sg-diag-gold"></div>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <span class="ch-dot"></span>
</div>
<div class="content">
  <div class="vd-tag"><span class="vd-icon">${escapeHtml(td.icon ?? "⚖️")}</span><span class="vd-label">${escapeHtml(td.verdictLabel)}</span></div>
  <div class="vd-title">${escapeHtml(td.title)}</div>
  <div class="vd-rule"></div>
  <div class="vd-points">${pointsHtml}</div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''
content = re.sub(r'function renderVerdictInner\([^\{]*\{[\s\S]*?\n\}', VERDICT, content)

# 4. Fix caller in renderScene
content = content.replace('inner = renderHookQuestionInner(td, bgImageRelPath);', 'inner = renderHookQuestionInner(td);')

with open(FILE, "w", encoding="utf-8") as f:
    f.write(content)
print("Final structural fixes applied!")
