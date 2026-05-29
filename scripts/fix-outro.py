import re
FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update renderOutroInner to accept and use TikTok card
OUTRO_FIXED = r'''function renderOutroInner(
  td: Extract<TemplateDataType, { template: "outro" }>,
  tiktok: TiktokConfig,
  avatarRelPath: string
): string {
  const ttCardHtml = renderTiktokCard(tiktok, avatarRelPath);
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
    ${ttCardHtml}
    <div class="cta-primary"><span class="cta-icon">🔔</span>ĐĂNG KÝ KÊNH NGAY</div>
  </div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''
content = re.sub(r'function renderOutroInner\([^\{]*\{[\s\S]*?\n\}', OUTRO_FIXED, content)

# 2. Update caller in renderScene
content = content.replace('inner = renderOutroInner(td);', 'inner = renderOutroInner(td, tiktok, tiktokAvatarRelPath);')

with open(FILE, "w", encoding="utf-8") as f:
    f.write(content)
print("TikTok Card bug fixed in Outro scene!")
