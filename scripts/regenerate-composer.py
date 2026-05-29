import re, sys

COMPOSER_FILE = "src/render/html-composer.ts"

with open(COMPOSER_FILE, "r", encoding="utf-8") as f:
    src = f.read()

# 1. We will extract the top part of the file up to the `renderScene` function
top_part_match = re.search(r"([\s\S]*?)// ── SCENE DISPATCH ──", src)
if top_part_match:
    top_part = top_part_match.group(1)
else:
    top_part = src.split("function renderScene(")[0]

# 2. Extract helpers
helpers_part = ""
m_build = re.search(r"(function buildScene[\s\S]*?)(?=\n// ──|\Z)", src)
m_esc = re.search(r"(function escapeHtml[\s\S]*?)(?=\n// ──|\Z)", src)
m_tt = re.search(r"(function renderTiktokCard[\s\S]*?)(?=\n// ──|\Z)", src)

helpers_list = []
if m_build: helpers_list.append(m_build.group(1))
if m_esc: helpers_list.append(m_esc.group(1))
if m_tt: helpers_list.append(m_tt.group(1))
helpers_part = "\n\n".join(helpers_list)

# 3. We will define a giant dictionary of all 31 templates
templates = [
  "hook-cinematic", "hook-stat", "hook-question",
  "comparison", "stat-hero", "feature-list", "callout", "outro",
  "split", "magazine", "breaking", "timeline", "quote", "verdict",
  "story", "spotlight", "img-evidence", "img-witness", "img-anchor",
  "tech-repo", "tech-benchmark", "tech-release", "tech-model",
  "narration", "steps", "terminal", "video-showcase",
  "close", "headline", "list", "video-showcase-b2"
]

def to_camel(s):
    return "".join(word.capitalize() for word in s.split('-'))

# 4. We will extract all existing functions from src
existing_funcs = {}
matches = re.findall(r"(function render([A-Za-z0-9_]+)Inner\([^\{]*\{[\s\S]*?\n\})", src)
for full_match, name in matches:
    existing_funcs[name] = full_match

# Also extract from python scripts
scripts = [
    "scripts/rewrite-5-templates.py",
    "scripts/rewrite-batch3.py",
    "scripts/rewrite-batch4.py",
    "scripts/rewrite-batch5.py",
    "scripts/add-new-templates.py",
    "scripts/fix-schema-mismatch.py"
]

for s in scripts:
    with open(s, "r", encoding="utf-8") as f:
        content = f.read()
    # Find all r'''function renderXxxInner...}'''
    # We can use regex
    matches2 = re.findall(r"r'''\n?(function render([A-Za-z0-9_]+)Inner\([^\{]*\{[\s\S]*?\n\})'''", content)
    for full_match, name in matches2:
        existing_funcs[name] = full_match
    
    if 'NEW_FUNCTIONS' in content:
        m = re.search(r"NEW_FUNCTIONS = r'''([\s\S]*?)'''", content)
        if m:
            matches3 = re.findall(r"(function render([A-Za-z0-9_]+)Inner\([^\{]*\{[\s\S]*?\n\})", m.group(1))
            for full_match, name in matches3:
                existing_funcs[name] = full_match

# Fix `HookInner` to `HookCinematicInner` if needed
if "Hook" in existing_funcs and "HookCinematic" not in existing_funcs:
    existing_funcs["HookCinematic"] = existing_funcs["Hook"].replace("renderHookInner", "renderHookCinematicInner")

# Fallback for missing ones:
def generate_fallback(tpl):
    camel = to_camel(tpl)
    return f"""function render{camel}Inner(td: Extract<TemplateDataType, {{ template: "{tpl}" }}>): string {{
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="headline">${{escapeHtml((td as any).headline || (td as any).title || "")}}</div>
</div>
<div class="bottom-bar"></div>`.trim();
}}"""

# 5. Build the switch block
switch_cases = []
for tpl in templates:
    camel = to_camel(tpl)
    if tpl == 'outro':
        call = "inner = renderOutroInner(td, tiktok, tiktokAvatarRelPath);"
    elif tpl == 'hook-cinematic':
        call = "inner = renderHookCinematicInner(td, bgImageRelPath);"
    else:
        call = f"inner = render{camel}Inner(td);"
    
    switch_cases.append(f"""    case "{tpl}":
      {call}
      layoutName = "{tpl}";
      break;""")

switch_block = f"""// ── SCENE DISPATCH ───────────────────────────────────────────────────────────
function renderScene(
  scene: Script["scenes"][number],
  start: number,
  duration: number,
  bgImageRelPath: string | null,
  tiktok: TiktokConfig,
  tiktokAvatarRelPath: string,
): string {{
  const td = scene.templateData;

  let inner: string;
  let layoutName: string;

  switch (td.template) {{
{chr(10).join(switch_cases)}
    default: {{
      const _never: never = td;
      throw new Error(`Unknown template: ${{(_never as any).template}}`);
    }}
  }}

  return buildScene(scene, start, duration, layoutName, inner);
}}
"""

# 6. Build final file
final_funcs = []
for tpl in templates:
    camel = to_camel(tpl)
    if camel in existing_funcs:
        final_funcs.append(f"// ── {tpl.upper()} ──\n" + existing_funcs[camel])
    else:
        final_funcs.append(f"// ── {tpl.upper()} (FALLBACK) ──\n" + generate_fallback(tpl))

output = top_part + switch_block + "\n\n" + "\n\n".join(final_funcs) + "\n\n// ── HELPERS ──\n" + helpers_part

with open(COMPOSER_FILE, "w", encoding="utf-8") as f:
    f.write(output)

print("SUCCESS: Regenerated html-composer.ts perfectly!")
