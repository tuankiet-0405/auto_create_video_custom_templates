"""
Color audit: compare template HTML <style> colors vs styles.css
For each of 5 templates: callout, close, headline, hook-cinematic, hook-question
"""
import re
import os

TEMPLATES_DIR = "templates"
STYLES_CSS = "src/render/templates/styles.css"

with open(STYLES_CSS, "r", encoding="utf-8") as f:
    styles_css = f.read()

TEMPLATES = ["callout", "close", "headline", "hook-cinematic", "hook-question"]

# Extract all color values from a CSS string
COLOR_PAT = re.compile(
    r'#[0-9a-fA-F]{3,8}'
    r'|rgba?\s*\([^)]+\)'
    r'|linear-gradient\([^;{}]+\)'
    r'|radial-gradient\([^;{}]+\)'
)

# Extract CSS var with value pattern: property: value
PROP_COLOR_PAT = re.compile(
    r'([\w.-]+(?:\s+[\w.-]+)*)\s*\{[^}]*?((?:background|color|border|box-shadow)[^}]+)\}',
    re.DOTALL
)

def extract_class_colors(css: str) -> dict:
    """Map selector -> list of color/bg declarations."""
    result = {}
    # Match selector + block
    for m in re.finditer(r'([.#][\w\s.,:-]+)\{([^}]+)\}', css, re.DOTALL):
        selector = m.group(1).strip()
        block = m.group(2)
        color_lines = [l.strip() for l in block.split(';') if re.search(
            r'(background|color|border|box-shadow|gradient)', l, re.I
        ) and re.search(r'#[0-9a-fA-F]{3,8}|rgba?\(|gradient', l)]
        if color_lines:
            result[selector] = color_lines
    return result

print("=" * 80)
print("COLOR AUDIT: Template HTML <style> vs styles.css")
print("=" * 80)

for t in TEMPLATES:
    html_path = os.path.join(TEMPLATES_DIR, f"{t}.html")
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Extract embedded <style>
    style_match = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    if not style_match:
        print(f"\n[{t.upper()}] No <style> found")
        continue
    tmpl_style = style_match.group(1)

    # Get all unique colors in template
    tmpl_colors = set(COLOR_PAT.findall(tmpl_style))
    # Get bg color of .frame or body
    frame_bg = re.search(r'\.frame\s*\{[^}]*(background[^;]+)', tmpl_style, re.DOTALL)
    body_bg  = re.search(r'body\s*\{[^}]*(background[^;]+)', tmpl_style, re.DOTALL)

    # Check if each color appears in styles.css
    missing = []
    present = []
    for c in sorted(tmpl_colors):
        if c.lower() in styles_css.lower():
            present.append(c)
        else:
            missing.append(c)

    print(f"\n{'='*60}")
    print(f"TEMPLATE: {t.upper()}")
    print(f"{'='*60}")
    if frame_bg:
        print(f"  Frame BG: {frame_bg.group(1).strip()[:80]}")
    if body_bg:
        print(f"  Body BG:  {body_bg.group(1).strip()[:80]}")
    print(f"\n  Colors in template ({len(tmpl_colors)} total):")
    print(f"    PRESENT in styles.css ({len(present)}): {', '.join(sorted(present)[:15])}")
    print(f"\n    MISSING in styles.css ({len(missing)}):")
    for c in sorted(missing):
        # Find which CSS rule uses this color
        ctx = re.findall(r'[^;\n]*' + re.escape(c) + r'[^;\n]*', tmpl_style)
        for line in ctx[:2]:
            print(f"      {c}  <-- {line.strip()[:70]}")
