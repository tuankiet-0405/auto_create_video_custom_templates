"""Fix remaining 3 compliance issues in html-composer.ts.
Run after fix-compliance.py already applied hook-cinematic and hook-question fixes.
"""
import re

FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    src = f.read()

changes = 0

# ── FIX 3: img-evidence — subtitle-demo => subtitle-zone ─────────────────────
fn_ie = re.search(
    r"(?s)(function renderImgEvidenceInner\([\s\S]+?)(?=\nfunction )", src
)
if fn_ie:
    body = fn_ie.group(1)
    OLD = '<div class="subtitle-demo"><div class="sub-pill"></div></div>'
    NEW = '<div class="subtitle-zone"></div>'
    body2 = body.replace(OLD, NEW, 1)
    if body2 != body:
        src = src[: fn_ie.start()] + body2 + src[fn_ie.end() :]
        print("OK: img-evidence subtitle-demo->subtitle-zone")
        changes += 1
    else:
        print("SKIP: img-evidence pattern not found")
else:
    print("NOT FOUND: renderImgEvidenceInner")

# ── FIX 4: video-showcase — add subtitle-zone + bottom-bar ───────────────────
fn_vs = re.search(
    r"(?s)(function renderVideoShowcaseInner\([\s\S]+?)(?=\nfunction )", src
)
if fn_vs:
    body = fn_vs.group(1)
    if "subtitle-zone" not in body:
        TRIM = "`.trim();"
        body2 = body.replace(
            TRIM,
            '\n<div class="subtitle-zone"></div>\n<div class="bottom-bar"></div>' + TRIM,
            1,
        )
        src = src[: fn_vs.start()] + body2 + src[fn_vs.end() :]
        print("OK: video-showcase subtitle-zone+bottom-bar added")
        changes += 1
    else:
        print("SKIP: video-showcase already has subtitle-zone")
else:
    print("NOT FOUND: renderVideoShowcaseInner")

# ── FIX 5: outro — rewrite old 3-param to close.html DOM ─────────────────────
fn_out = re.search(r"(?s)function renderOutroInner\([\s\S]+?\n\}", src)
if fn_out:
    OUTRO_NEW = (
        'function renderOutroInner(\n'
        '  td: Extract<TemplateDataType, { template: "outro" }>,\n'
        '): string {\n'
        '  return `\n'
        '<div class="sg-diag-blue"></div>\n'
        '<div class="sg-diag-gold"></div>\n'
        '<div class="sg-grid"></div>\n'
        '<div class="orb orb-1"></div>\n'
        '<div class="orb orb-2"></div>\n'
        '<div class="top-bar">\n'
        '  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">\n'
        '  <div class="episode-badge"><div class="ep-dot"></div>'
        '<span class="ep-text">S\u1eafP CHI\u1ebcU</span></div>\n'
        '</div>\n'
        '<div class="content">\n'
        '  <div class="outro-tag">H\u1eb9n g\u1eb7p l\u1ea1i</div>\n'
        '  <div class="thanks-block">\n'
        '    <div class="thanks-small">C\u1ea3m \u01a1n b\u1ea1n \u0111\u00e3 xem</div>\n'
        '    <div class="thanks-big">${escapeHtml(td.ctaTop)}</div>\n'
        '  </div>\n'
        '  <div class="ornament"><div class="orn-line"></div>'
        '<span class="orn-icon">\u2b50</span><div class="orn-line"></div></div>\n'
        '  <p class="channel-blurb">${escapeHtml(td.channelName)}</p>\n'
        '  <div class="cta-group">\n'
        '    <div class="cta-primary">'
        '<span class="cta-icon">\U0001f514</span>'
        '\u0110\u0102NG K\u00dd K\u00canh NGAY</div>\n'
        '  </div>\n'
        '</div>\n'
        '<div class="subtitle-zone"></div>\n'
        '<div class="bottom-bar"></div>`.trim();\n'
        '}'
    )
    src = src[: fn_out.start()] + OUTRO_NEW + src[fn_out.end() :]
    print("OK: outro rewritten to close.html DOM (2-param)")
    changes += 1
else:
    print("NOT FOUND: renderOutroInner")

with open(FILE, "w", encoding="utf-8") as f:
    f.write(src)

print(f"Done: {changes} fixes applied.")
