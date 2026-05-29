"""Add 4 render functions for close, headline, list, video-showcase-b2."""

FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    src = f.read()

# ── Find insertion point: right before function escapeHtml ────────────────────
INSERT_BEFORE = "function escapeHtml"
idx = src.rfind(INSERT_BEFORE)
assert idx != -1, "Could not find escapeHtml function"

NEW_FUNCTIONS = r'''
// ── CLOSE template (matches close.html — Sky Glass outro visual) ──────────────
function renderCloseInner(td: Extract<TemplateDataType, { template: "close" }>): string {
  const tagline = td.tagline
    ? `<p class="channel-blurb">${escapeHtml(td.tagline)}</p>`
    : `<p class="channel-blurb">${escapeHtml(td.channelName)}</p>`;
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
  ${tagline}
  <div class="cta-group">
    <div class="cta-primary"><span class="cta-icon">🔔</span>ĐĂNG KÝ KÊNH NGAY</div>
  </div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}

// ── HEADLINE template (matches headline.html — breaking news visual) ──────────
function renderHeadlineInner(td: Extract<TemplateDataType, { template: "headline" }>): string {
  const factsHtml = td.facts.map(f =>
    `<div class="fact"><div class="fact-label">${escapeHtml(f.label)}</div><div class="fact-value">${escapeHtml(f.value)}</div></div>`
  ).join("");
  const source = td.source ? `<div class="source-line">Nguồn: ${escapeHtml(td.source)}</div>` : "";
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="alert-bar"><span class="alert-dot"></span><span class="alert-label">${escapeHtml(td.tag)}</span></div>
  <div class="headline">${escapeHtml(td.title)}</div>
  <div class="facts">${factsHtml}</div>
  ${source}
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}

// ── LIST template (matches list.html — numbered list visual) ──────────────────
function renderListInner(td: Extract<TemplateDataType, { template: "list" }>): string {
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
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}

// ── VIDEO-SHOWCASE-B2 (matches video-showcase-B2.html — enhanced variant) ─────
function renderVideoShowcaseB2Inner(
  td: Extract<TemplateDataType, { template: "video-showcase-b2" }>,
): string {
  const tag       = escapeHtml(td.tag);
  const title     = escapeHtml(td.title);
  const caption   = td.caption   ? escapeHtml(td.caption)   : "";
  const sourceUrl = td.sourceUrl ? escapeHtml(td.sourceUrl) : "";
  const ctaLabel  = escapeHtml(td.ctaLabel ?? "Xem video đầy đủ tại");
  const duration  = td.duration  ? escapeHtml(td.duration)  : "0:30";
  const videoFile = escapeHtml(td.videoFile);
  return `
<div class="grid-bg"></div>
<svg class="star-bg" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="live-badge"><div class="live-dot"></div><span class="live-text">Video</span></div>
</div>
<div class="vs-header">
  <div class="vs-tag">${tag}</div>
  <div class="vs-title">${title}</div>
  <div class="title-underline"></div>
</div>
<div class="video-wrap">
  <div class="video-bg">
    <video src="${videoFile}" muted playsinline preload="auto" style="width:100%;height:100%;object-fit:cover;"></video>
    <div class="play-ring"><div class="play-icon"></div></div>
    <div class="video-label">Video thực tế</div>
    <div class="duration-badge">${duration}</div>
    ${sourceUrl ? `<div class="source-badge"><div class="src-dot"></div>${sourceUrl}</div>` : ""}
  </div>
</div>
<div class="vid-progress"><div class="vid-prog-fill"></div></div>
${caption ? `<div class="vs-caption"><div class="caption-text">${caption}</div></div>` : ""}
${sourceUrl ? `<div class="vs-cta"><span class="cta-icon">▶️</span><div class="cta-body"><div class="cta-text">${ctaLabel}</div><div class="cta-link">${sourceUrl}</div></div><div class="cta-arrow">→</div></div>` : ""}
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}

'''

src = src[:idx] + NEW_FUNCTIONS + src[idx:]

with open(FILE, "w", encoding="utf-8") as f:
    f.write(src)

print("Done — 4 render functions added (close, headline, list, video-showcase-b2).")
