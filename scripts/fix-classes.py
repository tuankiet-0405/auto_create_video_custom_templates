"""Fix html-composer.ts structure mismatches against HTML templates."""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

COMPOSER = "src/render/html-composer.ts"
with open(COMPOSER, "r", encoding="utf-8") as f:
    ts = f.read()

changes = 0

# 1. hook-question: add bot-bar
if '<div class="bot-bar"></div>' not in ts.split('renderHookQuestionInner')[1].split('}')[0]:
    ts = re.sub(
        r'(<div class="progress-wrap">[^`]+</div>\n  </div>)(\n`)',
        r'\1\n  <div class="bot-bar"></div>\2',
        ts
    )
    changes += 1

# 2. callout: top-bar -> channel, ct-badge -> ct-tag in content
# The template has:
# <div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
# <div class="content">
#   <div class="ct-tag">Góc khuất</div>
callout_old = """  <div class="top-bar">
    <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
    <div class="ct-badge"><span class="ct-icon">${icon}</span><span class="ct-label">${escapeHtml(td.tag ?? 
"CALLOUT")}</span></div>
  </div>
  <div class="content">
    <div class="ct-eyebrow">${escapeHtml(td.eyebrow ?? "")}</div>"""

callout_new = """  <div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
  <div class="content">
    <div class="ct-tag">${icon} ${escapeHtml(td.tag ?? "CALLOUT")}</div>
    <div class="ct-eyebrow">${escapeHtml(td.eyebrow ?? "")}</div>"""
# The newline in string might break if line endings differ. Let's use regex.
ts = re.sub(
    r'<div class="top-bar">\s*<img class="brand-logo"[^>]+>\s*<div class="ct-badge">[^<]+<span class="ct-icon">\$\{icon\}</span><span class="ct-label">\$\{escapeHtml\(td\.tag \?\? "CALLOUT"\)\}</span></div>\s*</div>\s*<div class="content">\s*<div class="ct-eyebrow">\$\{escapeHtml\(td\.eyebrow \?\? ""\)\}</div>',
    r'<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>\n  <div class="content">\n    <div class="ct-tag">${icon} ${escapeHtml(td.tag ?? "CALLOUT")}</div>\n    <div class="ct-eyebrow">${escapeHtml(td.eyebrow ?? "")}</div>',
    ts
)

# 3. headline: Remove subtitle-zone (it uses headline-sub instead of subtitle-zone?)
# Wait, maybe it's just <div class="dynamic-subtitle"> but no subtitle-zone?
# Let's remove <div class="subtitle-zone"></div>
# but ONLY in renderHeadlineInner, img-evidence, list, video-showcase-b2.
for fn in ['renderHeadlineInner', 'renderImgEvidenceInner', 'renderListInner', 'renderVideoShowcaseB2Inner']:
    if fn in ts:
        parts = ts.split(fn)
        if len(parts) > 1:
            body_parts = parts[1].split('function render')
            body = body_parts[0]
            if '<div class="subtitle-zone"></div>' in body:
                body = body.replace('<div class="subtitle-zone"></div>\n', '')
                body = body.replace('  <div class="subtitle-zone"></div>\n', '')
                body_parts[0] = body
                ts = parts[0] + fn + 'function render'.join(body_parts)
                changes += 1

with open(COMPOSER, "w", encoding="utf-8") as f:
    f.write(ts)

print(f"Fixed {changes} class issues in html-composer.ts")
