"""
Extract absolute truth from templates and apply it to styles.css.
"""
import re, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

TMPL_DIR   = "templates"
CSS_FILE   = "src/render/templates/styles.css"
SKIP       = {"index", "video-showcase-variants"}

LAYOUT_MAP = {"hook-stat-punch": "hook-stat", "video-showcase-B2": "video-showcase-b2"}

import pathlib
templates = sorted(p.stem for p in pathlib.Path(TMPL_DIR).glob("*.html") if p.stem not in SKIP)

def extract_last_css_val(css_text, selector):
    pattern = r'(?:^|\})[^\{]*?(?<![A-Za-z0-9_-])' + re.escape(selector) + r'\s*\{([^\}]+)\}'
    matches = re.findall(pattern, css_text)
    if not matches: return None
    
    last_block = matches[-1]
    bgs = re.findall(r'background[^:]*:\s*([^;!]+)(?:\s*!important)?', last_block)
    if not bgs: return None
    return bgs[-1].strip()

def hexes(v):
    return set(re.findall(r'#[0-9a-fA-F]{3,8}', (v or '').lower().replace(' ', '')))

# Get global defaults from styles.css
with open(CSS_FILE, "r", encoding="utf-8") as f:
    css_src = f.read()

# To get pure globals, we look before the TEMPLATE-SCOPED COLOR OVERRIDES
if "/* ============================================================" in css_src:
    base_css = css_src.split("/* ============================================================")[0]
else:
    base_css = css_src

global_defaults = {
    '.frame': extract_last_css_val(base_css, '.frame'),
    '.frame::before': extract_last_css_val(base_css, '.frame::before'),
    '.sg-diag-blue': extract_last_css_val(base_css, '.sg-diag-blue'),
    '.sg-diag-gold': extract_last_css_val(base_css, '.sg-diag-gold'),
    '.bottom-bar': extract_last_css_val(base_css, '.bottom-bar'),
    '.bot-bar': extract_last_css_val(base_css, '.bot-bar'),
    '.subtitle-zone': extract_last_css_val(base_css, '.subtitle-zone'),
    '.top-bar': extract_last_css_val(base_css, '.top-bar'),
}

print("Global defaults detected:")
for k, v in global_defaults.items():
    print(f"  {k}: {v[:50] if v else 'None'}")

new_rules = ["""
/* ============================================================
   TEMPLATE-SCOPED COLOR OVERRIDES (100% PARITY)
   Extracted directly from final Enhanced Overrides in HTML files.
   ============================================================ */
"""]

for t in templates:
    with open(os.path.join(TMPL_DIR, f"{t}.html"), "r", encoding="utf-8") as f:
        html = f.read()
    
    style_m = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    tmpl_css = style_m.group(1) if style_m else ""
    layout = LAYOUT_MAP.get(t, t)
    
    layout_rules = []
    
    for sel in global_defaults.keys():
        tmpl_val = extract_last_css_val(tmpl_css, sel)
        if not tmpl_val: continue
        
        g_val = global_defaults[sel]
        
        # If no hexes, we must compare exactly string, else compare hexes
        th = hexes(tmpl_val)
        gh = hexes(g_val) if g_val else set()
        
        needs_override = False
        if th and gh:
            if th != gh: needs_override = True
        else:
            if tmpl_val != g_val: needs_override = True
            
        if needs_override:
            layout_rules.append(f'[data-layout="{layout}"] {sel} {{ background: {tmpl_val} !important; }}')

    if layout_rules:
        new_rules.append(f'/* ── {layout.upper()} ── */')
        new_rules.extend(layout_rules)
        new_rules.append('')

# Custom rule for close (not just background but color/border etc)
new_rules.append("""
/* ── CLOSE CTA FIXES ── */
[data-layout="close"] .ep-dot { background: #0d4a8a; box-shadow: 0 0 6px rgba(13,74,138,.5); }
[data-layout="close"] .cta-primary { background: linear-gradient(135deg, #0d4a8a, #1a7fd4); color: #fff; }
[data-layout="video-showcase"] .top-bar { border-bottom: 1px solid rgba(255,255,255,.06); }
""")

new_section = "\n".join(new_rules)

MARKER = "/* === TEMPLATE-SCOPED COLOR OVERRIDES (100% PARITY) ==="

if MARKER in css_src:
    idx = css_src.index(MARKER)
    updated_css = css_src[:idx] + new_section
else:
    updated_css = css_src + "\n" + MARKER + "\n" + new_section

with open(CSS_FILE, "w", encoding="utf-8") as f:
    f.write(updated_css)

print(f"Applied 100% parity overrides to styles.css ({len(new_rules)} lines generated)")
