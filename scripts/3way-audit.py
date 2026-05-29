"""
3-WAY AUDIT: templates/*.html  vs  html-composer.ts  vs  styles.css
Checks: brand-logo, sg-diag-blue/gold, bottom-bar, subtitle-zone,
        frame background, color accuracy.
"""
import re, os, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

TMPL_DIR   = "templates"
COMPOSER   = "src/render/html-composer.ts"
CSS_FILE   = "src/render/templates/styles.css"
SKIP       = {"index", "video-showcase-variants"}

LAYOUT_MAP = {
    "hook-stat-punch": "hook-stat",
    "video-showcase-B2": "video-showcase-b2",
}
# Reverse: layout -> template file name
REV_LAYOUT = {v: k for k, v in LAYOUT_MAP.items()}

with open(COMPOSER, "r", encoding="utf-8") as f:
    composer_src = f.read()
with open(CSS_FILE, "r", encoding="utf-8") as f:
    css_src = f.read()

import pathlib
templates = sorted(p.stem for p in pathlib.Path(TMPL_DIR).glob("*.html")
                   if p.stem not in SKIP)

# ── helpers ──────────────────────────────────────────────────────────────────

def get_render_fn(composer, layout):
    """Extract the body of render<PascalCase>Inner from composer."""
    pascal_map = {
        "callout": "Callout", "close": "Close", "headline": "Headline",
        "hook-cinematic": "HookCinematic", "hook-question": "HookQuestion",
        "hook-stat": "HookStat", "img-anchor": "ImgAnchor",
        "img-evidence": "ImgEvidence", "img-witness": "ImgWitness",
        "list": "List", "magazine": "Magazine", "narration": "Narration",
        "quote": "Quote", "spotlight": "Spotlight", "steps": "Steps",
        "story": "Story", "breaking": "Breaking", "split": "Split",
        "comparison": "Comparison", "stat-hero": "StatHero",
        "feature-list": "FeatureList", "terminal": "Terminal",
        "timeline": "Timeline", "tech-benchmark": "TechBenchmark",
        "tech-model": "TechModel", "tech-release": "TechRelease",
        "tech-repo": "TechRepo", "verdict": "Verdict",
        "video-showcase": "VideoShowcase",
        "video-showcase-b2": "VideoShowcaseB2",
    }
    pascal = pascal_map.get(layout)
    if not pascal:
        return None
    pattern = rf'function render{pascal}Inner\([\s\S]+?\n\}}'
    m = re.search(pattern, composer)
    return m.group(0) if m else None

def get_scoped_css(css, layout):
    """Get all [data-layout="layout"] rules as a block."""
    pattern = rf'\[data-layout="{re.escape(layout)}"\][^{{]*\{{[^}}]+\}}'
    return '\n'.join(re.findall(pattern, css, re.DOTALL))

def last_bg(css_block, selector):
    """Get last background value for selector in a CSS block."""
    vals = []
    for m in re.finditer(
        rf'(?s){re.escape(selector)}\s*\{{([^}}]+)\}}', css_block
    ):
        bg = re.search(r'background[^:]*:\s*([^;!]+)', m.group(1))
        if bg: vals.append(bg.group(1).strip())
    return vals[-1] if vals else None

def hexes(v):
    return set(re.findall(r'#[0-9a-fA-F]{3,8}', (v or '').lower()))

def check_logo(html, fn_body):
    """Check brand-logo presence in template HTML and render function."""
    tmpl_has = 'brand-logo' in html
    fn_has   = 'brand-logo' in (fn_body or '')
    return tmpl_has, fn_has

def check_elem(html, fn_body, class_name):
    """Check if a class appears in template HTML and render function."""
    tmpl_has = class_name in html
    fn_has   = class_name in (fn_body or '')
    return tmpl_has, fn_has

ISSUES_ALL = {}

for t in templates:
    with open(os.path.join(TMPL_DIR, f"{t}.html"), "r", encoding="utf-8") as f:
        html = f.read()

    style_m = re.search(r'<style>(.*?)</style>', html, re.DOTALL)
    tmpl_css = style_m.group(1) if style_m else ""

    layout  = LAYOUT_MAP.get(t, t)
    fn_body = get_render_fn(composer_src, layout)
    scoped  = get_scoped_css(css_src, layout)

    issues = []
    oks = []

    # ── 1. BRAND LOGO ────────────────────────────────────────────────────────
    tmpl_logo, fn_logo = check_logo(html, fn_body)
    if tmpl_logo and fn_logo:
        oks.append("brand-logo: ✅ present in both template & render fn")
    elif tmpl_logo and not fn_logo:
        issues.append("brand-logo: ❌ MISSING from render function (but in template)")
    elif not tmpl_logo and fn_logo:
        issues.append("brand-logo: ⚠️  render fn has logo but template does not")
    else:
        oks.append("brand-logo: ℹ️  absent in both (intentional)")

    # ── 2. DOM ELEMENTS CHECK ─────────────────────────────────────────────────
    key_classes = [
        "sg-diag-blue", "sg-diag-gold", "sg-grid", "sg-star",
        "bottom-bar", "subtitle-zone", "grain", "top-bar",
    ]
    # Also check bot-bar (used in hook templates)
    if "bot-bar" in html:
        key_classes.append("bot-bar")
    if "dynamic-subtitle" in html:
        key_classes.append("dynamic-subtitle")

    for cls in key_classes:
        th, fh = check_elem(html, fn_body, cls)
        if th and fh:
            oks.append(f"{cls}: ✅")
        elif th and not fh:
            issues.append(f"{cls}: ❌ MISSING from render function")
        elif not th and fh:
            issues.append(f"{cls}: ⚠️  render fn has it but template does not")
        # both absent: skip

    # ── 3. COLOR COMPARISON ───────────────────────────────────────────────────
    def compare_bg(selector, label):
        tmpl_val  = last_bg(tmpl_css, selector)
        # Effective in CSS = scoped override > global
        global_val = last_bg(css_src, selector)
        scoped_val = last_bg(scoped, f'[data-layout="{layout}"] {selector}')
        # Actually re-search in full css for scoped
        scoped_search = re.search(
            rf'\[data-layout="{re.escape(layout)}"\]\s*{re.escape(selector)}\s*\{{([^}}]+)\}}',
            css_src, re.DOTALL
        )
        scoped_val2 = None
        if scoped_search:
            bg2 = re.search(r'background[^:]*:\s*([^;!]+)', scoped_search.group(1))
            scoped_val2 = bg2.group(1).strip() if bg2 else None
        effective = scoped_val2 if scoped_val2 else global_val

        if not tmpl_val:
            return  # not in template
        tmpl_h = hexes(tmpl_val)
        eff_h  = hexes(effective) if effective else set()
        if tmpl_h and tmpl_h == eff_h:
            oks.append(f"{label}: ✅ hex match")
        elif tmpl_h and eff_h and tmpl_h & eff_h:  # partial overlap
            oks.append(f"{label}: ⚠️ partial hex match")
            issues.append(
                f"{label}: color diff\n"
                f"    TEMPLATE : {tmpl_val[:70]}\n"
                f"    EFFECTIVE: {effective[:70] if effective else 'none'}"
            )
        else:
            issues.append(
                f"{label}: ❌ COLOR MISMATCH\n"
                f"    TEMPLATE : {(tmpl_val or 'none')[:70]}\n"
                f"    EFFECTIVE: {(effective or 'MISSING')[:70]}"
            )

    compare_bg('.frame',         'frame-bg')
    compare_bg('.sg-diag-blue', 'sg-diag-blue')
    compare_bg('.sg-diag-gold', 'sg-diag-gold')
    compare_bg('.bottom-bar',   'bottom-bar')
    compare_bg('.subtitle-zone', 'subtitle-zone')

    ISSUES_ALL[t] = {"oks": oks, "issues": issues, "layout": layout}

# ── REPORT ────────────────────────────────────────────────────────────────────
total_ok = sum(len(v["oks"]) for v in ISSUES_ALL.values())
total_bad = sum(len(v["issues"]) for v in ISSUES_ALL.values())

print(f"\n{'='*80}")
print(f"3-WAY AUDIT: {len(templates)} templates | {total_ok} OK | {total_bad} issues")
print(f"{'='*80}")

clean = []
issues_list = []

for t, data in ISSUES_ALL.items():
    if data["issues"]:
        issues_list.append((t, data))
    else:
        clean.append(t)

print(f"\n✅ FULLY CLEAN ({len(clean)}): {', '.join(clean)}")

print(f"\n❌ TEMPLATES WITH ISSUES ({len(issues_list)}):")
for t, data in issues_list:
    print(f"\n  [{t.upper()}] (layout={data['layout']})")
    for issue in data["issues"]:
        for line in issue.split('\n'):
            print(f"    {line}")

# Save JSON for further processing
with open("scripts/3way-audit.json", "w", encoding="utf-8") as f:
    json.dump(
        {t: {"issues": d["issues"], "oks": d["oks"]} for t, d in ISSUES_ALL.items()},
        f, indent=2, ensure_ascii=False
    )
print(f"\n[Saved 3way-audit.json]")
