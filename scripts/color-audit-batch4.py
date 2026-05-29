"""Color audit batch 4: tech-benchmark, tech-model, tech-release, tech-repo,
terminal, timeline, verdict, video-showcase, video-showcase-B2"""
import re, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

TEMPLATES_DIR = "templates"
STYLES_CSS = "src/render/templates/styles.css"

with open(STYLES_CSS, "r", encoding="utf-8") as f:
    styles_css = f.read()

TEMPLATES = [
    "tech-benchmark","tech-model","tech-release","tech-repo",
    "terminal","timeline","verdict","video-showcase","video-showcase-B2"
]

SPECIALS = {
    'tech-benchmark': ['.bench-tag', '.bar-fill', '.bar-val', '.bench-title'],
    'tech-model':     ['.tm-tag', '.tm-title', '.score-ring', '.score-label'],
    'tech-release':   ['.tr-tag', '.tr-title', '.version-badge', '.change-item'],
    'tech-repo':      ['.repo-name', '.gh-star-btn', '.lang-dot', '.stats-row'],
    'terminal':       ['.tterm-titlebar', '.tterm-cmd', '.tterm-out-success'],
    'timeline':       ['.tl-tag', '.event-dot', '.event-year', '.event-title'],
    'verdict':        ['.vd-tag', '.score-val', '.score-bar-fill', '.stamp'],
    'video-showcase': ['.vs-tag', '.vs-title', '.play-ring', '.duration-badge'],
    'video-showcase-B2': ['.vs-header', '.vs-tag', '.title-underline'],
}

def extract_key(css, sel):
    m = re.search(rf'(?s){re.escape(sel)}\s*\{{([^}}]+)\}}', css)
    if not m: return None
    bg = re.search(r'background[^;]+', m.group(1))
    return bg.group(0).strip()[:90] if bg else None

def get_info(css, sel):
    m = re.search(rf'(?s){re.escape(sel)}\s*\{{([^}}]+)\}}', css)
    if not m: return None
    col = re.search(r'(?:^|\s)color:\s*([^;]+)', m.group(1))
    bg  = re.search(r'background[^;:]*:\s*([^;]+)', m.group(1))
    brd = re.search(r'border[^;:]*:\s*[^;]*?(#[0-9a-fA-F]{3,8}|rgba?\([^)]+\))', m.group(1))
    parts = []
    if col: parts.append(f"color:{col.group(1).strip()[:40]}")
    if bg:  parts.append(f"bg:{bg.group(1).strip()[:40]}")
    if brd: parts.append(f"border:{brd.group(1)[:25]}")
    return ' | '.join(parts) if parts else None

for t in TEMPLATES:
    with open(os.path.join(TEMPLATES_DIR, f"{t}.html"), "r", encoding="utf-8") as f:
        html = f.read()
    style_match = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    if not style_match: continue
    css = style_match.group(1)

    frame_bg   = extract_key(css, '.frame')
    sg_blue    = extract_key(css, '.sg-diag-blue')
    sg_gold    = extract_key(css, '.sg-diag-gold')
    bottom_bar = extract_key(css, '.bottom-bar') or extract_key(css, '.bot-bar')
    sub_zone   = extract_key(css, '.subtitle-zone')

    hex_colors  = set(re.findall(r'#[0-9a-fA-F]{3,8}', css))
    missing_hex = sorted(c for c in hex_colors if c.lower() not in styles_css.lower())

    print(f"\n{'='*70}")
    print(f"[{t.upper()}]")
    print(f"  frame BG     : {frame_bg or 'NOT FOUND'}")
    print(f"  sg-diag-blue : {sg_blue or 'NOT FOUND'}")
    print(f"  sg-diag-gold : {sg_gold or 'NOT FOUND'}")
    print(f"  bottom-bar   : {bottom_bar or 'NOT FOUND'}")
    print(f"  subtitle-zone: {sub_zone or 'NOT FOUND'}")
    print(f"  missing hex  : {missing_hex}")
    print(f"  Key elements:")
    for sel in SPECIALS.get(t, []):
        info = get_info(css, sel)
        if info:
            print(f"    {sel}: {info}")
