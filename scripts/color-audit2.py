"""Color audit with UTF-8 output redirect."""
import re, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

TEMPLATES_DIR = "templates"
STYLES_CSS = "src/render/templates/styles.css"

with open(STYLES_CSS, "r", encoding="utf-8") as f:
    styles_css = f.read()

TEMPLATES = ["callout", "close", "headline", "hook-cinematic", "hook-question"]
COLOR_PAT = re.compile(
    r'#[0-9a-fA-F]{3,8}|rgba?\s*\([^)]+\)|linear-gradient\([^;{}]+\)|radial-gradient\([^;{}]+\)'
)

for t in TEMPLATES:
    with open(os.path.join(TEMPLATES_DIR, f"{t}.html"), "r", encoding="utf-8") as f:
        html = f.read()

    style_match = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    if not style_match:
        continue
    tmpl_style = style_match.group(1)

    # Key info extraction
    frame_bg = re.search(r'\.frame\s*\{[^}]*(background[^;]+)', tmpl_style, re.DOTALL)
    body_bg  = re.search(r'body\s*\{[^}]*(background[^;]+)', tmpl_style, re.DOTALL)

    # Main background & accent colors
    bg_color = frame_bg.group(1).strip()[:90] if frame_bg else "N/A"

    # sg-diag-blue and sg-diag-gold colors (these are key brand accents)
    sg_blue = re.search(r'\.sg-diag-blue\s*\{[^}]*(background[^;]+)', tmpl_style, re.DOTALL)
    sg_gold = re.search(r'\.sg-diag-gold\s*\{[^}]*(background[^;]+)', tmpl_style, re.DOTALL)
    bottom_bar = re.search(r'\.bottom-bar\s*\{[^}]*(background[^;]+)', tmpl_style, re.DOTALL)
    sub_zone = re.search(r'\.subtitle-zone\s*\{[^}]*(background[^;]+)', tmpl_style, re.DOTALL)
    top_bar = re.search(r'\.top-bar\s*\{[^}]*(background[^;]+)', tmpl_style, re.DOTALL)
    brand_logo = re.search(r'\.brand-logo\s*\{[^}]+', tmpl_style, re.DOTALL)

    # Unique hex colors
    hex_colors = set(re.findall(r'#[0-9a-fA-F]{3,8}', tmpl_style))

    missing_in_css = [c for c in sorted(hex_colors) if c.lower() not in styles_css.lower()]

    print(f"\n{'='*70}")
    print(f"[{t.upper()}]")
    print(f"  Frame BG    : {bg_color}")
    print(f"  sg-diag-blue: {sg_blue.group(1).strip()[:80] if sg_blue else 'NOT FOUND'}")
    print(f"  sg-diag-gold: {sg_gold.group(1).strip()[:80] if sg_gold else 'NOT FOUND'}")
    print(f"  bottom-bar  : {bottom_bar.group(1).strip()[:80] if bottom_bar else 'NOT FOUND'}")
    print(f"  subtitle-zone: {sub_zone.group(1).strip()[:80] if sub_zone else 'NOT FOUND'}")
    print(f"  top-bar     : {top_bar.group(1).strip()[:80] if top_bar else 'NOT FOUND'}")
    print(f"  Hex colors unique to template (missing in styles.css): {missing_in_css}")
