"""Fix stat-hero and feature-list to match their actual schemas."""
import re

FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    src = f.read()


def replace_fn(src: str, fn_name: str, new_body: str) -> tuple[str, bool]:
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


# Also fix outro — the function may not be named renderOutroInner, check
outro_idx = src.find("function renderOutroInner")
if outro_idx == -1:
    print("renderOutroInner: checking for alternate pattern...")
    # Search for any outro function
    m2 = re.search(r'function render\w*Outro\w*\(', src)
    if m2:
        print(f"  Found at: {m2.group()}")
    else:
        print("  No outro render function found at all — will append it")

# ─── STAT-HERO fix: use td.label, td.value per schema (no td.headline) ────────
STAT_HERO = r'''function renderStatHeroInner(td: Extract<TemplateDataType, { template: "stat-hero" }>): string {
  const ctxHtml = td.context ? `<div class="stat-context">${escapeHtml(td.context)}</div>` : "";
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
  ${ctxHtml}
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── FEATURE-LIST fix: use td.bullets per schema (no td.items/td.tag) ─────────
FEATURE_LIST = r'''function renderFeatureListInner(td: Extract<TemplateDataType, { template: "feature-list" }>): string {
  const iconChar = escapeHtml(td.icon ?? "✓");
  const itemsHtml = td.bullets.map(
    b => `<div class="fl-item"><span class="fl-icon">${iconChar}</span><div class="fl-body"><div class="fl-title">${escapeHtml(b)}</div></div></div>`,
  ).join("\n");
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"></div>
<div class="layout-feature-list">
  <div class="fl-title-main">${escapeHtml(td.title)}</div>
  <div class="fl-divider"></div>
  <div class="fl-items">${itemsHtml}</div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

src, _ = replace_fn(src, "renderStatHeroInner", STAT_HERO)
src, _ = replace_fn(src, "renderFeatureListInner", FEATURE_LIST)

# ─── Fix outro — add it after renderMagazineInner since it was NOT FOUND ───────
OUTRO_NEW = r'''
// ── OUTRO SCENE ──────────────────────────────────────────────────────────────
function renderOutroInner(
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

if "function renderOutroInner" not in src:
    # Insert before the final export/buildScene section — after the last render function
    insert_after = "// ── HELPERS"
    idx = src.find(insert_after)
    if idx != -1:
        src = src[:idx] + OUTRO_NEW + "\n\n" + src[idx:]
        print("  INSERTED: renderOutroInner")
    else:
        # fallback: add before const escapeHtml
        idx2 = src.find("function escapeHtml")
        if idx2 != -1:
            src = src[:idx2] + OUTRO_NEW + "\n\n" + src[idx2:]
            print("  INSERTED (fallback): renderOutroInner")
else:
    print("  ALREADY EXISTS: renderOutroInner")

with open(FILE, "w", encoding="utf-8") as f:
    f.write(src)

print("Done — stat-hero, feature-list fixed; outro ensured.")
