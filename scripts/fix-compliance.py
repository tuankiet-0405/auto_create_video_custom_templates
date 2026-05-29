"""Fix 5 remaining compliance issues in html-composer.ts."""
import re

FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    src = f.read()

changes = 0


def replace_fn(src: str, fn_name: str, new_body: str) -> str:
    """Replace function using flexible end-of-function detection."""
    pat = re.compile(
        rf"(function {fn_name}\([\s\S]+?)(?=\n(?:function |// (?!\u2500)|\*\*|\w)|\Z)",
        re.DOTALL,
    )
    m = pat.search(src)
    if not m:
        print(f"  NOT FOUND: {fn_name}")
        return src
    src = src[: m.start()] + new_body + "\n" + src[m.end() :]
    print(f"  OK: {fn_name}")
    return src


# â”€â”€â”€ FIX 1: hook-cinematic â€” add brand-logo to zone-top â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
# Current zone-top:  <div class="zone-top"><div class="badge">...</div></div>
# Target: add brand-logo before badge

old_hc_zone = '<div class="zone-top">'
new_hc_zone = (
    '<div class="zone-top">\n'
    '  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">'
)

# Only patch inside renderHookCinematicInner
fn_start = src.find("function renderHookCinematicInner")
fn_end_m = re.search(
    r"(?s)(function renderHookCinematicInner\([\s\S]+?)(?=\nfunction |\n// (?!\u2500))",
    src,
)
if fn_end_m:
    fn_body = fn_end_m.group(1)
    fn_body_new = fn_body.replace(old_hc_zone, new_hc_zone, 1)
    if fn_body_new != fn_body:
        src = src[: fn_end_m.start()] + fn_body_new + src[fn_end_m.end() :]
        print("  OK: renderHookCinematicInner â€” brand-logo added to zone-top")
        changes += 1
    else:
        print("  SKIP: renderHookCinematicInner â€” zone-top pattern not found (may already have brand-logo)")
else:
    print("  NOT FOUND: renderHookCinematicInner")


# â”€â”€â”€ FIX 2: hook-question â€” add brand-logo to zone-top â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
fn_hq = re.search(
    r"(?s)(function renderHookQuestionInner\([\s\S]+?)(?=\nfunction |\n// (?!\u2500))",
    src,
)
if fn_hq:
    fn_body = fn_hq.group(1)
    old_hq = '<div class="zone-top">'
    new_hq = (
        '<div class="zone-top">\n'
        '  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">'
    )
    fn_body_new = fn_body.replace(old_hq, new_hq, 1)
    if fn_body_new != fn_body:
        src = src[: fn_hq.start()] + fn_body_new + src[fn_hq.end() :]
        print("  OK: renderHookQuestionInner â€” brand-logo added to zone-top")
        changes += 1
    else:
        print("  SKIP: renderHookQuestionInner â€” already has brand-logo in zone-top")


# â”€â”€â”€ FIX 3: img-evidence â€” swap subtitle-demo â†’ subtitle-zone â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
fn_ie = re.search(
    r"(?s)(function renderImgEvidenceInner\([\s\S]+?)(?=\nfunction |\n// (?!\u2500))",
    src,
)
if fn_ie:
    fn_body = fn_ie.group(1)
    old_sub = '<div class="subtitle-demo"><div class="sub-pill"></div></div>'
    new_sub = '<div class="subtitle-zone"></div>'
    fn_body_new = fn_body.replace(old_sub, new_sub, 1)
    if fn_body_new != fn_body:
        src = src[: fn_ie.start()] + fn_body_new + src[fn_ie.end() :]
        print("  OK: renderImgEvidenceInner â€” subtitle-demo â†’ subtitle-zone")
        changes += 1
    else:
        print("  SKIP: renderImgEvidenceInner â€” pattern not matched")
else:
    print("  NOT FOUND: renderImgEvidenceInner")


# â”€â”€â”€ FIX 4: video-showcase â€” add subtitle-zone + bottom-bar at end â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
fn_vs = re.search(
    r"(?s)(function renderVideoShowcaseInner\([\s\S]+?)(?=\nfunction |\n// (?!\u2500))",
    src,
)
if fn_vs:
    fn_body = fn_vs.group(1)
    # Insert subtitle-zone + bottom-bar before closing `.trim();`
    old_end = "`.trim();"
    new_end = (
        "\n<div class=\"subtitle-zone\"></div>\n"
        "<div class=\"bottom-bar\"></div>"
        "`.trim();"
    )
    fn_body_new = fn_body.replace(old_end, new_end, 1)
    if fn_body_new != fn_body:
        src = src[: fn_vs.start()] + fn_body_new + src[fn_vs.end() :]
        print("  OK: renderVideoShowcaseInner â€” subtitle-zone + bottom-bar added")
        changes += 1
    else:
        print("  SKIP: renderVideoShowcaseInner â€” already has subtitle-zone/bottom-bar")
else:
    print("  NOT FOUND: renderVideoShowcaseInner")


# â”€â”€â”€ FIX 5: outro â€” rewrite old 3-param function to match close.html DOM â”€â”€â”€â”€â”€
OUTRO_NEW = r'''function renderOutroInner(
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
  <div class="episode-badge"><div class="ep-dot"></div><span class="ep-text">Sáº®P CHIáº¾U</span></div>
</div>
<div class="content">
  <div class="outro-tag">Háº¹n gáº·p láº¡i</div>
  <div class="thanks-block">
    <div class="thanks-small">Cáº£m Æ¡n báº¡n Ä‘Ã£ xem</div>
    <div class="thanks-big">${escapeHtml(td.ctaTop)}</div>
  </div>
  <div class="ornament"><div class="orn-line"></div><span class="orn-icon">â­</span><div class="orn-line"></div></div>
  <p class="channel-blurb">${escapeHtml(td.channelName)}</p>
  <div class="cta-group">
    <div class="cta-primary"><span class="cta-icon">ðŸ””</span>ÄÄ‚NG KÃ KÃŠNH NGAY</div>
  </div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

fn_outro = re.search(
    r"(?s)(function renderOutroInner\([\s\S]+?(?:TiktokConfig[\s\S]+?|)?\}: string \{[\s\S]+?)(?=\n(?:/\*\*|function |\w)|\Z)",
    src,
)
if fn_outro:
    src = src[: fn_outro.start()] + OUTRO_NEW + "\n\n" + src[fn_outro.end() :]
    print("  OK: renderOutroInner â€” replaced with close.html DOM (2-param)")
    changes += 1
else:
    # Try simpler pattern
    fn_outro2 = re.search(
        r"(?s)function renderOutroInner\([\s\S]+?\n\}",
        src,
    )
    if fn_outro2:
        src = src[: fn_outro2.start()] + OUTRO_NEW + src[fn_outro2.end() :]
        print("  OK: renderOutroInner â€” replaced (fallback pattern)")
        changes += 1
    else:
        print("  NOT FOUND: renderOutroInner")

with open(FILE, "w", encoding="utf-8") as f:
    f.write(src)

print(f"\nDone â€” {changes} fixes applied.")

