"""Color audit batch 2: hook-stat-punch, img-anchor, img-evidence, img-witness, list"""
import re, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

TEMPLATES_DIR = "templates"
STYLES_CSS = "src/render/templates/styles.css"

with open(STYLES_CSS, "r", encoding="utf-8") as f:
    styles_css = f.read()

TEMPLATES = ["hook-stat-punch", "img-anchor", "img-evidence", "img-witness", "list"]

def extract_key(css, selector):
    m = re.search(rf'(?s){re.escape(selector)}\s*\{{([^}}]+)\}}', css)
    if m:
        bg = re.search(r'background[^;]+', m.group(1))
        return bg.group(0).strip()[:90] if bg else None
    return None

for t in TEMPLATES:
    with open(os.path.join(TEMPLATES_DIR, f"{t}.html"), "r", encoding="utf-8") as f:
        html = f.read()

    style_match = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    if not style_match:
        continue
    css = style_match.group(1)

    # Extract key elements
    frame_bg   = extract_key(css, '.frame')
    sg_blue    = extract_key(css, '.sg-diag-blue')
    sg_gold    = extract_key(css, '.sg-diag-gold')
    bottom_bar = extract_key(css, '.bottom-bar') or extract_key(css, '.bot-bar')
    sub_zone   = extract_key(css, '.subtitle-zone')
    top_bar    = extract_key(css, '.top-bar')

    # Unique hex colors missing in styles.css
    hex_colors  = set(re.findall(r'#[0-9a-fA-F]{3,8}', css))
    missing_hex = sorted(c for c in hex_colors if c.lower() not in styles_css.lower())

    # Key text/accent colors
    accent_colors = []
    for pat in [r'color:\s*(#[0-9a-fA-F]{3,8})', r'background:\s*(#[0-9a-fA-F]{3,8})']:
        accent_colors += re.findall(pat, css)

    print(f"\n{'='*70}")
    print(f"[{t.upper()}]")
    print(f"  frame BG     : {frame_bg or 'NOT FOUND'}")
    print(f"  sg-diag-blue : {sg_blue or 'NOT FOUND'}")
    print(f"  sg-diag-gold : {sg_gold or 'NOT FOUND'}")
    print(f"  bottom-bar   : {bottom_bar or 'NOT FOUND'}")
    print(f"  subtitle-zone: {sub_zone or 'NOT FOUND'}")
    print(f"  top-bar      : {top_bar or 'NOT FOUND'}")
    print(f"  missing hex  : {missing_hex}")

    # Special selectors per template
    specials = {
        'hook-stat-punch': ['.hook-tag', '.stat-num', '.stat-unit', '.hook-title'],
        'img-anchor':      ['.tag', '.headline', '.chip', '.live-dot'],
        'img-evidence':    ['.tag', '.headline', '.stat-pill'],
        'img-witness':     ['.eyebrow', '.headline', '.source-dot'],
        'list':            ['.tag', '.title', '.num', '.rule'],
    }
    print(f"  Key element colors:")
    for sel in specials.get(t, []):
        v = extract_key(css, sel)
        # also check color:
        m2 = re.search(rf'(?s){re.escape(sel)}\s*\{{([^}}]+)\}}', css)
        if m2:
            col = re.search(r'(?:^|\s)color:\s*([^;]+)', m2.group(1))
            border = re.search(r'border[^:]*:\s*[^;]*?(#[0-9a-fA-F]{3,8}|rgba?\([^)]+\))', m2.group(1))
            info = []
            if col: info.append(f"color:{col.group(1).strip()[:40]}")
            if v:   info.append(f"bg:{v[:40]}")
            if border: info.append(f"border:{border.group(1)[:30]}")
            if info:
                print(f"    {sel}: {' | '.join(info)}")
