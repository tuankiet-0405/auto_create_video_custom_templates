"""
Generate and apply precise CSS scoped overrides from precise-colors.json.
Replaces the existing TEMPLATE-SCOPED COLOR OVERRIDES section entirely.
"""
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

CSS_FILE = "src/render/templates/styles.css"

with open("scripts/precise-colors.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Map layout -> override rules
# Only emit if different from global defaults
GLOBAL_SG_BLUE = "linear-gradient(135deg, #1d4ed8 0%, #3b82f6 60%, transparent 100%)"
GLOBAL_SG_GOLD = "linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%)"
GLOBAL_FRAME   = "#0c0c0f"
GLOBAL_BOT_BAR = "linear-gradient(90deg, #f59e0b, #ef4444, #8b5cf6, #22c55e)"
GLOBAL_SUB_ZONE_DARK = "rgba(219,234,254"  # the dark-bg sub zone should be dark, not blue

def norm(v):
    if not v: return ""
    return re.sub(r'\s+', ' ', v).strip().lower().rstrip('!important').strip()

def hexes(v):
    return set(re.findall(r'#[0-9a-fA-F]{3,8}', (v or '').lower()))

def needs_override(tmpl_val, global_val):
    """True if template value differs meaningfully from global."""
    if not tmpl_val: return False
    return hexes(tmpl_val) != hexes(global_val)

# Dark layouts: subtitle-zone should be dark (rgba(0,0,0) based)
# Light layouts: subtitle-zone should be the light color from template
LIGHT_LAYOUTS = {'close', 'quote', 'spotlight', 'timeline', 'verdict', 'video-showcase-b2'}
# Dark layouts where subtitle-zone is actually the blue-cool (narration style) from preview
# But runtime they use dark gradient. Check template:
# callout, headline, hook-cinematic, hook-question, hook-stat, img-anchor, img-evidence,
# img-witness, list, narration, steps, story, tech-*, terminal, video-showcase
# all have subtitle-zone as BLUE in preview = that's what we want for runtime (subtitle readability)
DARK_WITH_BLUE_SUBTITLE = {
    'callout', 'headline', 'hook-cinematic', 'hook-question', 'hook-stat',
    'img-anchor', 'img-evidence', 'img-witness', 'list', 'narration',
    'steps', 'story', 'tech-benchmark', 'tech-model', 'tech-release',
    'tech-repo', 'terminal', 'video-showcase',
}

LINES = ["""
/* ============================================================
   TEMPLATE-SCOPED COLOR OVERRIDES (auto-generated from templates/)
   Each [data-layout="x"] block overrides only what differs from global.
   ============================================================ */
"""]

for layout, colors in sorted(data.items()):
    rules = []

    frame  = colors.get('.frame background', '')
    sg_b   = colors.get('.sg-diag-blue background', '')
    sg_g   = colors.get('.sg-diag-gold background', '')
    bot    = colors.get('.bottom-bar background', '')
    sub    = colors.get('.subtitle-zone background', '')
    topbar = colors.get('.top-bar background', '')
    frame_before = colors.get('.frame::before background', '')

    # .frame
    if frame and hexes(frame) != hexes(GLOBAL_FRAME):
        rules.append(f'[data-layout="{layout}"] .frame {{ background: {frame}; }}')
    elif frame_before and layout not in LIGHT_LAYOUTS:
        # Dark frame with gradient on ::before - we don't need to override .frame
        pass

    # .sg-diag-blue
    if sg_b and hexes(sg_b) != hexes(GLOBAL_SG_BLUE):
        rules.append(f'[data-layout="{layout}"] .sg-diag-blue {{ background: {sg_b}; }}')

    # .sg-diag-gold
    if sg_g and hexes(sg_g) != hexes(GLOBAL_SG_GOLD):
        rules.append(f'[data-layout="{layout}"] .sg-diag-gold {{ background: {sg_g}; }}')

    # .bottom-bar
    if bot and hexes(bot) != hexes(GLOBAL_BOT_BAR):
        rules.append(f'[data-layout="{layout}"] .bottom-bar {{ background: {bot} !important; }}')

    # .subtitle-zone
    # For dark layouts: use the preview blue if the template shows it
    if layout in LIGHT_LAYOUTS and sub:
        rules.append(f'[data-layout="{layout}"] .subtitle-zone {{ background: {sub} !important; }}')
    elif layout in DARK_WITH_BLUE_SUBTITLE and sub and 'rgba(219,234,254' in sub:
        # Keep blue subtitle-zone for dark dark templates (matches template)
        rules.append(f'[data-layout="{layout}"] .subtitle-zone {{ background: {sub} !important; }}')

    # .top-bar (light layouts only)
    if topbar and layout in LIGHT_LAYOUTS:
        rules.append(f'[data-layout="{layout}"] .top-bar {{ background: {topbar}; border-bottom: 1px solid rgba(0,0,0,.06); }}')

    if rules:
        LINES.append(f'/* ── {layout.upper()} ── */')
        LINES.extend(rules)
        LINES.append('')

# Additional hand-crafted rules not captured by the key element scan
EXTRA = """
/* ── Extra element overrides per template ── */

/* CALLOUT: sg-diag-blue uses red (callout template override) */
[data-layout="callout"] .sg-diag-blue { background: linear-gradient(135deg, #dc2626 0%, #ef4444 60%, transparent 100%); }
[data-layout="callout"] .sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f97316 60%, #fb923c 100%); }
[data-layout="callout"] .bottom-bar { background: linear-gradient(90deg, #dc2626, #ef4444, #f97316, #f59e0b) !important; }

/* CLOSE: special element colors */
[data-layout="close"] .sg-diag-blue { background: linear-gradient(135deg, #0d4a8a 0%, #1a7fd4 55%, #3b9fe8 100%); }
[data-layout="close"] .ep-dot { background: #0d4a8a; box-shadow: 0 0 6px rgba(13,74,138,.5); }
[data-layout="close"] .cta-primary { background: linear-gradient(135deg, #0d4a8a, #1a7fd4); color: #fff; }

/* HOOK-QUESTION: purple diag */
[data-layout="hook-question"] .sg-diag-blue { background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 60%, transparent 100%); }
[data-layout="hook-question"] .bot-bar { background: linear-gradient(90deg, #8b5cf6 0%, #6366f1 40%, #f59e0b 75%, transparent 100%); }

/* HOOK-CINEMATIC: bot-bar override */
[data-layout="hook-cinematic"] .bot-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%); }

/* NARRATION: amber sg-diag-blue (warm tone) */
[data-layout="narration"] .sg-diag-blue { background: linear-gradient(135deg, #d97706 0%, #f59e0b 60%, transparent 100%); }
[data-layout="narration"] .bottom-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important; }
[data-layout="narration"] .top-bar { background: rgba(255,255,255,.7); border-bottom: 1px solid rgba(37,99,235,.1); }

/* STEPS: emerald sg-diag-blue */
[data-layout="steps"] .sg-diag-blue { background: linear-gradient(135deg, #059669 0%, #34d399 60%, transparent 100%); }
[data-layout="steps"] .bottom-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important; }

/* STORY: violet sg-diag-blue */
[data-layout="story"] .sg-diag-blue { background: linear-gradient(135deg, #7c3aed 0%, #a78bfa 60%, transparent 100%); }
[data-layout="story"] .bottom-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important; }

/* TECH-BENCHMARK: indigo sg-diag-blue */
[data-layout="tech-benchmark"] .sg-diag-blue { background: linear-gradient(135deg, #4338ca 0%, #6366f1 60%, transparent 100%); }
[data-layout="tech-benchmark"] .bottom-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important; }

/* TECH-MODEL: violet sg-diag */
[data-layout="tech-model"] .sg-diag-blue { background: linear-gradient(135deg, #7c3aed 0%, #a78bfa 60%, transparent 100%); }
[data-layout="tech-model"] .sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #8b5cf6 60%, #c4b5fd 100%); }
[data-layout="tech-model"] .bottom-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important; }

/* TECH-RELEASE: green sg-diag-blue */
[data-layout="tech-release"] .sg-diag-blue { background: linear-gradient(135deg, #16a34a 0%, #4ade80 60%, transparent 100%); }
[data-layout="tech-release"] .bottom-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important; }

/* TECH-REPO: slate sg-diag-blue */
[data-layout="tech-repo"] .sg-diag-blue { background: linear-gradient(135deg, #334155 0%, #64748b 60%, transparent 100%); }
[data-layout="tech-repo"] .bottom-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important; }

/* TERMINAL: sky-blue sg-diag-blue, cyan sg-diag-gold */
[data-layout="terminal"] .sg-diag-blue { background: linear-gradient(135deg, #0369a1 0%, #0ea5e9 60%, transparent 100%); }
[data-layout="terminal"] .sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #06b6d4 60%, #67e8f9 100%); }
[data-layout="terminal"] .bottom-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important; }

/* VIDEO-SHOWCASE: specific frame + top-bar */
[data-layout="video-showcase"] .frame { background: #08080e; }
[data-layout="video-showcase"] .top-bar { background: rgba(255,255,255,.75); }
[data-layout="video-showcase"] .bottom-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important; }

/* VIDEO-SHOWCASE-B2: top-bar */
[data-layout="video-showcase-b2"] .top-bar { background: rgba(255,255,255,.72); border-bottom: 1px solid rgba(37,99,235,.15); }
"""

LINES.append(EXTRA)

NEW_SECTION = '\n'.join(LINES)

# Replace existing TEMPLATE-SCOPED section or append
with open(CSS_FILE, "r", encoding="utf-8") as f:
    original = f.read()

MARKER = "/* ============================================================\n   TEMPLATE-SCOPED COLOR OVERRIDES"
if MARKER in original:
    idx = original.index(MARKER)
    updated = original[:idx] + NEW_SECTION
else:
    updated = original + '\n' + NEW_SECTION

with open(CSS_FILE, "w", encoding="utf-8") as f:
    f.write(updated)

print(f"Done. CSS updated ({len(NEW_SECTION.splitlines())} lines in new section).")
