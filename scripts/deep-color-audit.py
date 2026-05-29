"""
Deep color comparison: template HTML <style> vs styles.css [data-layout] overrides.
For each template, extract exact CSS values for key elements and compare precisely.
"""
import re, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

TEMPLATES_DIR = "templates"
STYLES_CSS_PATH = "src/render/templates/styles.css"

with open(STYLES_CSS_PATH, "r", encoding="utf-8") as f:
    global_css = f.read()

# All template files to check (excluding index/variants)
SKIP = {"index", "video-showcase-variants"}
template_files = [
    f.stem for f in sorted(
        (p for p in __import__('pathlib').Path(TEMPLATES_DIR).glob("*.html") if p.stem not in SKIP),
        key=lambda p: p.stem
    )
]

# -- helpers ------------------------------------------------------------------

def get_blocks(css):
    """Return dict: selector -> full block text"""
    blocks = {}
    for m in re.finditer(r'([^{}]+)\{([^{}]+)\}', css, re.DOTALL):
        sel = m.group(1).strip()
        body = m.group(2).strip()
        if sel:
            blocks.setdefault(sel, []).append(body)
    return blocks

def get_prop(body, prop):
    """Extract value of a CSS property from a block body."""
    m = re.search(rf'(?:^|;|\n)\s*{re.escape(prop)}\s*:\s*([^;}}]+)', body)
    return m.group(1).strip() if m else None

def normalize(v):
    """Normalize whitespace for comparison."""
    if v is None:
        return None
    return re.sub(r'\s+', ' ', v).strip().rstrip('!important').strip()

def css_scoped(css, layout, selector):
    """Get a CSS block body for [data-layout="layout"] selector in css."""
    pattern = rf'\[data-layout="{re.escape(layout)}"\]\s*{re.escape(selector)}\s*\{{([^}}]+)\}}'
    m = re.search(pattern, css, re.DOTALL)
    return m.group(1) if m else None

KEY_ELEMENTS = {
    # element_selector: [list of CSS properties to check]
    '.frame':        ['background'],
    '.sg-diag-blue': ['background'],
    '.sg-diag-gold': ['background'],
    '.bottom-bar':   ['background'],
    '.subtitle-zone': ['background'],
    '.top-bar':      ['background'],
}

# Map from template name -> layout name used in data-layout attr
LAYOUT_MAP = {
    'hook-stat-punch': 'hook-stat',
    'video-showcase-B2': 'video-showcase-b2',
}

print("=" * 80)
print("DEEP COLOR AUDIT — Template HTML vs styles.css [data-layout] overrides")
print("=" * 80)

mismatches_total = 0
ok_total = 0
skipped_total = 0

for t in template_files:
    html_path = os.path.join(TEMPLATES_DIR, f"{t}.html")
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    style_m = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    if not style_m:
        print(f"\n[{t}] — No <style> block found. SKIP.")
        continue

    tmpl_css = style_m.group(1)
    layout = LAYOUT_MAP.get(t, t)

    # Get template blocks
    tmpl_blocks = get_blocks(tmpl_css)

    issues = []
    oks = []

    for sel, props in KEY_ELEMENTS.items():
        # Find selector value in template
        tmpl_body = None
        for k, vlist in tmpl_blocks.items():
            # Match last part of selector
            if k.strip().endswith(sel) or k.strip() == sel:
                tmpl_body = '\n'.join(vlist)
                break

        if not tmpl_body:
            skipped_total += 1
            continue

        for prop in props:
            tmpl_val = normalize(get_prop(tmpl_body, prop))
            if not tmpl_val:
                continue

            # Check global CSS first (non-scoped)
            global_blocks = get_blocks(global_css)
            global_body = None
            for k, vlist in global_blocks.items():
                if k.strip() == sel:
                    global_body = '\n'.join(vlist[-1:])  # last definition wins
                    break
            global_val = normalize(get_prop(global_body, prop)) if global_body else None

            # Check scoped override
            scoped_body = css_scoped(global_css, layout, sel)
            scoped_val = normalize(get_prop(scoped_body, prop)) if scoped_body else None

            # Effective value = scoped > global
            effective_val = scoped_val if scoped_val else global_val

            if effective_val and normalize(effective_val) == normalize(tmpl_val):
                oks.append(f"  ✅ {sel} {prop}: matches")
                ok_total += 1
            elif effective_val:
                # Check if they're close enough (same hex colors, different formatting)
                tmpl_hexes = set(re.findall(r'#[0-9a-fA-F]{3,8}', tmpl_val.lower()))
                eff_hexes  = set(re.findall(r'#[0-9a-fA-F]{3,8}', effective_val.lower()))
                if tmpl_hexes and tmpl_hexes == eff_hexes:
                    oks.append(f"  ✅ {sel} {prop}: hex match (format differs)")
                    ok_total += 1
                else:
                    issues.append(
                        f"  ❌ {sel} {prop}:\n"
                        f"     TEMPLATE : {tmpl_val[:80]}\n"
                        f"     EFFECTIVE: {effective_val[:80]}\n"
                        f"     (global={global_val[:60] if global_val else 'none'}, "
                        f"scoped={scoped_val[:60] if scoped_val else 'MISSING'})"
                    )
                    mismatches_total += 1
            else:
                # No value in CSS at all
                issues.append(
                    f"  ⚠️  {sel} {prop}:\n"
                    f"     TEMPLATE : {tmpl_val[:80]}\n"
                    f"     CSS      : NOT DEFINED (no global or scoped rule)"
                )
                mismatches_total += 1

    status = "❌ MISMATCHES" if issues else "✅ OK"
    print(f"\n[{t.upper()}] — {status}")
    for ok in oks:
        print(ok)
    for issue in issues:
        print(issue)

print(f"\n{'='*80}")
print(f"SUMMARY: {ok_total} OK, {mismatches_total} MISMATCHES, {skipped_total} skipped (element not in template)")
print(f"{'='*80}")
