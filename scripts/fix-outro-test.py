"""Fix outro test assertions."""
with open("src/render/html-composer.test.ts", "r", encoding="utf-8") as f:
    src = f.read()

# Find and replace the 4 old outro assertions
replacements = [
    ('class="out-channel"',   'class="thanks-block"'),
    ('class="out-underline"', 'class="channel-blurb"'),
    ('class="out-source"',    'class="cta-group"'),
    ('class="out-cta-top"',   'class="outro-tag"'),
]

for old, new in replacements:
    if old in src:
        src = src.replace(old, new, 1)
        print(f"OK: {old!r} -> {new!r}")
    else:
        print(f"SKIP (not found): {old!r}")

with open("src/render/html-composer.test.ts", "w", encoding="utf-8") as f:
    f.write(src)

print("Done.")
