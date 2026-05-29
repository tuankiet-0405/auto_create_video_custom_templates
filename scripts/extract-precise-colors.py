"""
Precise fix: extract LAST !important values (light-page preview = actual template colors)
and the correct runtime frame background, then update styles.css scoped overrides.
"""
import re, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

TEMPLATES_DIR = "templates"
CSS_FILE = "src/render/templates/styles.css"
SKIP = {"index", "video-showcase-variants"}

with open(CSS_FILE, "r", encoding="utf-8") as f:
    css_content = f.read()

LAYOUT_MAP = {
    'hook-stat-punch': 'hook-stat',
    'video-showcase-B2': 'video-showcase-b2',
}

import pathlib
template_files = sorted(
    [p.stem for p in pathlib.Path(TEMPLATES_DIR).glob("*.html") if p.stem not in SKIP]
)

def get_last_value(css, selector, prop):
    """Get the LAST value of a property for a selector (last wins = highest specificity preview)."""
    values = []
    for m in re.finditer(rf'(?s)(?:^|[\s,]){re.escape(selector)}\s*\{{([^}}]+)\}}', css):
        body = m.group(1)
        pv = re.search(rf'(?:^|;|\n)\s*{re.escape(prop)}\s*:\s*([^;}}]+)', body)
        if pv:
            values.append(pv.group(1).strip())
    return values[-1] if values else None

def get_last_important(css, selector, prop):
    """Get value that has !important (the preview/runtime override)."""
    for m in re.finditer(rf'(?s)(?:^|[\s,]){re.escape(selector)}\s*\{{([^}}]+)\}}', css):
        body = m.group(1)
        pv = re.search(rf'(?:^|;|\n)\s*{re.escape(prop)}\s*:\s*([^;}}]+!important[^;}}]*)', body)
        if pv:
            v = pv.group(1).strip()
            return v.replace('!important', '').strip()
    return None

def normalize(v):
    if not v: return None
    return re.sub(r'\s+', ' ', v).strip().lower()

# Build precise fix table
fixes_needed = {}

for t in template_files:
    with open(os.path.join(TEMPLATES_DIR, f"{t}.html"), "r", encoding="utf-8") as f:
        html = f.read()
    sm = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    if not sm: continue
    tcss = sm.group(1)
    layout = LAYOUT_MAP.get(t, t)

    template_colors = {}

    # .frame: use first definition (runtime, not preview)
    frame_vals = []
    for m in re.finditer(r'(?s)\.frame\s*\{([^}]+)\}', tcss):
        bg = re.search(r'background:\s*([^;]+)', m.group(1))
        if bg: frame_vals.append(bg.group(1).strip())
    if frame_vals:
        template_colors['.frame background'] = frame_vals[0]

    # .frame::before: this is where gradient BG lives for callout etc
    for m in re.finditer(r'(?s)\.frame::before\s*\{([^}]+)\}', tcss):
        bg = re.search(r'background:\s*([^;]+)', m.group(1))
        if bg: template_colors['.frame::before background'] = bg.group(1).strip()

    # sg-diag-blue: get !important version (preview = real color intent)
    sb = get_last_important(tcss, '.sg-diag-blue', 'background')
    if not sb:
        sb = get_last_value(tcss, '.sg-diag-blue', 'background')
    if sb: template_colors['.sg-diag-blue background'] = sb

    # sg-diag-gold: same
    sg = get_last_important(tcss, '.sg-diag-gold', 'background')
    if not sg:
        sg = get_last_value(tcss, '.sg-diag-gold', 'background')
    if sg: template_colors['.sg-diag-gold background'] = sg

    # bottom-bar: get !important (preview override = real design intent)
    bb = get_last_important(tcss, '.bottom-bar', 'background')
    if not bb:
        bb = get_last_value(tcss, '.bottom-bar', 'background')
    if bb: template_colors['.bottom-bar background'] = bb

    # subtitle-zone: !important version
    sz = get_last_important(tcss, '.subtitle-zone', 'background')
    if not sz:
        sz = get_last_value(tcss, '.subtitle-zone', 'background')
    if sz: template_colors['.subtitle-zone background'] = sz

    # top-bar: !important version
    tb = get_last_important(tcss, '.top-bar', 'background')
    if not tb:
        tb = get_last_value(tcss, '.top-bar', 'background')
    if tb: template_colors['.top-bar background'] = tb

    fixes_needed[layout] = template_colors
    print(f"[{t}] -> layout={layout}")
    for k, v in template_colors.items():
        print(f"  {k}: {v[:80]}")

# Save for use in next step
import json
with open("scripts/precise-colors.json", "w", encoding="utf-8") as f:
    json.dump(fixes_needed, f, indent=2, ensure_ascii=False)
print(f"\nSaved precise-colors.json with {len(fixes_needed)} layouts.")
