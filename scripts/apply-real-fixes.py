"""Apply real bottom-bar and other fixes based on deep audit findings."""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

CSS_FILE = "src/render/templates/styles.css"
with open(CSS_FILE, "r", encoding="utf-8") as f:
    css = f.read()

fixes = [
    # tech-benchmark: indigo multi-color bottom-bar
    (r'\[data-layout="tech-benchmark"\] \.bottom-bar \{[^}]+\}',
     '[data-layout="tech-benchmark"] .bottom-bar { background: linear-gradient(90deg,#818cf8 0%,#22c55e 33%,#f59e0b 66%,#ef4444 100%) !important; }'),

    # tech-model: purple-cyan bottom-bar
    (r'\[data-layout="tech-model"\] \.bottom-bar \{[^}]+\}',
     '[data-layout="tech-model"] .bottom-bar { background: linear-gradient(90deg,#a855f7 0%,#6366f1 33%,#06b6d4 66%,#22c55e 100%) !important; }'),

    # tech-release: amber-purple bottom-bar
    (r'\[data-layout="tech-release"\] \.bottom-bar \{[^}]+\}',
     '[data-layout="tech-release"] .bottom-bar { background: linear-gradient(90deg,#fbbf24 0%,#f59e0b 25%,#a855f7 75%,#6366f1 100%) !important; }'),

    # tech-repo: green-multi bottom-bar
    (r'\[data-layout="tech-repo"\] \.bottom-bar \{[^}]+\}',
     '[data-layout="tech-repo"] .bottom-bar { background: linear-gradient(90deg,#22c55e 0%,#3b82f6 33%,#8b5cf6 66%,#f59e0b 100%) !important; }'),

    # terminal: green-cyan bottom-bar
    (r'\[data-layout="terminal"\] \.bottom-bar \{[^}]+\}',
     '[data-layout="terminal"] .bottom-bar { background: linear-gradient(90deg,#22c55e 0%,#06b6d4 33%,#a855f7 66%,#f59e0b 100%) !important; }'),

    # video-showcase: red-orange bottom-bar + dark top-bar
    (r'\[data-layout="video-showcase"\] \.bottom-bar \{[^}]+\}',
     '[data-layout="video-showcase"] .bottom-bar { background: linear-gradient(90deg,#ef4444 0%,#f97316 40%,#818cf8 100%) !important; }'),

    (r'\[data-layout="video-showcase"\] \.top-bar \{[^}]+\}',
     '[data-layout="video-showcase"] .top-bar { background: rgba(8,8,14,.85); border-bottom: 1px solid rgba(255,255,255,.06); }'),

    # callout: restore global multi-color bottom-bar (remove scoped red-orange override)
    # The template runtime bottom-bar IS the global multi-color
    (r'\[data-layout="callout"\] \.bottom-bar \{[^}]+\}',
     '/* callout .bottom-bar uses global default: #f59e0b, #ef4444, #8b5cf6, #22c55e */'),
]

count = 0
for pattern, replacement in fixes:
    new_css, n = re.subn(pattern, replacement, css, flags=re.DOTALL)
    if n:
        css = new_css
        print(f"OK ({n}x): {replacement[:60]}...")
        count += 1
    else:
        print(f"NOT FOUND: {pattern[:60]}")

# Add video-showcase sg-diag-blue if missing
if '[data-layout="video-showcase"] .sg-diag-blue' not in css:
    insert = '\n[data-layout="video-showcase"] .sg-diag-blue { background: linear-gradient(135deg,#1d4ed8 0%,#3b82f6 60%,transparent 100%); }'
    css = css.rstrip() + insert + '\n'
    print("Added: video-showcase sg-diag-blue")
    count += 1

with open(CSS_FILE, "w", encoding="utf-8") as f:
    f.write(css)

print(f"\nDone. {count} fixes applied.")
