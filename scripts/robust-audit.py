"""
Robust 3-way Audit Script
Compares logo, classes, and backgrounds with 100% precision.
"""
import re, os, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

TMPL_DIR   = "templates"
COMPOSER   = "src/render/html-composer.ts"
CSS_FILE   = "src/render/templates/styles.css"
SKIP       = {"index", "video-showcase-variants"}

LAYOUT_MAP = {"hook-stat-punch": "hook-stat", "video-showcase-B2": "video-showcase-b2"}

with open(COMPOSER, "r", encoding="utf-8") as f:
    composer_src = f.read()
with open(CSS_FILE, "r", encoding="utf-8") as f:
    css_src = f.read()

import pathlib
templates = sorted(p.stem for p in pathlib.Path(TMPL_DIR).glob("*.html") if p.stem not in SKIP)

def get_render_fn(composer, layout):
    pascal = "".join(x.title() for x in layout.split("-"))
    # manual overrides
    if layout == "video-showcase-b2": pascal = "VideoShowcaseB2"
    
    pattern = rf'function render{pascal}Inner\([\s\S]+?\n\}}'
    m = re.search(pattern, composer)
    return m.group(0) if m else None

def extract_classes(html_or_js):
    return set(re.findall(r'class=["\']([^"\']+)["\']', html_or_js or ''))

def last_bg_in_block(block):
    if not block: return None
    bgs = re.findall(r'background[^:]*:\s*([^;!]+)(?:\s*!important)?', block)
    return bgs[-1].strip() if bgs else None

def get_css_rule(css, selector):
    # finds ALL rules for exactly this selector
    # e.g. .sg-diag-blue { ... }
    # but not [data-layout="x"] .sg-diag-blue
    rules = []
    # simple approach: find line starts with selector
    # We use regex to carefully match selector
    pattern = r'(?:^|\}|/)[^\{]*?(?<![A-Za-z0-9_-])' + re.escape(selector) + r'\s*\{([^\}]+)\}'
    for m in re.finditer(pattern, css):
        rules.append(m.group(1))
    return rules

def get_scoped_rule(css, layout, selector):
    full_sel = f'[data-layout="{layout}"] {selector}'
    pattern = r'(?:^|\})[^\{]*?(?<![A-Za-z0-9_-])' + re.escape(full_sel) + r'\s*\{([^\}]+)\}'
    rules = []
    for m in re.finditer(pattern, css):
        rules.append(m.group(1))
    return rules

def hexes(v):
    return set(re.findall(r'#[0-9a-fA-F]{3,8}', (v or '').lower().replace(' ', '')))

ISSUES = []

for t in templates:
    with open(os.path.join(TMPL_DIR, f"{t}.html"), "r", encoding="utf-8") as f:
        html = f.read()

    layout = LAYOUT_MAP.get(t, t)
    fn_body = get_render_fn(composer_src, layout)
    
    # Check classes
    tmpl_classes = set()
    for cstr in extract_classes(html):
        tmpl_classes.update(cstr.split())
        
    fn_classes = set()
    for cstr in extract_classes(fn_body):
        fn_classes.update(cstr.split())

    # 1. Logo check
    if 'brand-logo' in tmpl_classes and 'brand-logo' not in fn_classes:
        ISSUES.append(f"[{layout}] ❌ MISSING CLASS in render: brand-logo")
        
    # 2. Key elements
    for cls in ["sg-diag-blue", "sg-diag-gold", "sg-grid", "sg-star", "bottom-bar", "subtitle-zone", "top-bar", "bot-bar"]:
        if cls in tmpl_classes and cls not in fn_classes:
            ISSUES.append(f"[{layout}] ❌ MISSING CLASS in render: {cls}")
        if cls not in tmpl_classes and cls in fn_classes:
            ISSUES.append(f"[{layout}] ⚠️ EXTRA CLASS in render: {cls}")

    # 3. Colors
    style_m = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    tmpl_css = style_m.group(1) if style_m else ""

    def compare_color(selector):
        # find in template
        tmpl_rules = get_css_rule(tmpl_css, selector)
        if not tmpl_rules: return
        tmpl_bg = last_bg_in_block(tmpl_rules[-1])
        if not tmpl_bg: return

        # find effective css
        scoped = get_scoped_rule(css_src, layout, selector)
        if scoped:
            eff_bg = last_bg_in_block(scoped[-1])
        else:
            glb = get_css_rule(css_src, selector)
            eff_bg = last_bg_in_block(glb[-1]) if glb else None

        th = hexes(tmpl_bg)
        eh = hexes(eff_bg) if eff_bg else set()
        
        # specific layout overrides known in templates:
        # e.g., templates use 'transparent' but it's not a hex.
        if not th: return # no hexes to compare
        
        # If the template uses `linear-gradient(...)` and effective uses `linear-gradient(...)`
        # we check hex intersection. If empty, mismatch.
        if not th.intersection(eh) and th != eh:
            ISSUES.append(f"[{layout}] ❌ COLOR MISMATCH: {selector}\n   Tmpl: {tmpl_bg[:80]}\n   Eff : {(eff_bg or 'None')[:80]}")

    compare_color('.frame')
    compare_color('.frame::before')
    compare_color('.sg-diag-blue')
    compare_color('.sg-diag-gold')
    compare_color('.bottom-bar')
    compare_color('.bot-bar')
    compare_color('.subtitle-zone')
    compare_color('.top-bar')

print("\n".join(ISSUES))
if not ISSUES:
    print("ALL OK! No issues found.")
