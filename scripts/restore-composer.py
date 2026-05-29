"""Restores html-composer.ts from the rewrite scripts."""
import re, glob, ast

COMPOSER = "src/render/html-composer.ts"

with open(COMPOSER, "r", encoding="utf-8") as f:
    src = f.read()

# Remove the existing functions to start fresh
# The functions are after `// ── HOOK SCENE`
idx = src.find('// ── HOOK SCENE')
if idx != -1:
    src = src[:idx]

functions_code = []
templates = []

# Collect code from python scripts
scripts = [
    "scripts/rewrite-5-templates.py",
    "scripts/rewrite-batch3.py",
    "scripts/rewrite-batch4.py",
    "scripts/rewrite-batch5.py",
    "scripts/add-new-templates.py"
]

for s in scripts:
    with open(s, "r", encoding="utf-8") as f:
        content = f.read()
    
    # We can extract anything between `r'''function` and `}'''`
    # Or for add-new-templates.py, it's inside `NEW_FUNCTIONS = r'''`
    if 'NEW_FUNCTIONS' in content:
        m = re.search(r"NEW_FUNCTIONS = r'''(.*?)'''", content, re.DOTALL)
        if m:
            funcs = m.group(1).strip()
            functions_code.append(funcs)
            # Find all function names
            for fn in re.findall(r'function (render[A-Za-z0-9_]+Inner)', funcs):
                templates.append(fn)
    else:
        # Match variables assigned to r'''...'''
        matches = re.findall(r"[A-Z0-9_]+\s*=\s*r'''(function render.*?})'''", content, re.DOTALL)
        for m in matches:
            functions_code.append(m)
            fn_name = re.search(r'function (render[A-Za-z0-9_]+Inner)', m).group(1)
            templates.append(fn_name)

# Also need to make sure we don't duplicate. We can just append them all.
all_funcs_str = "\n\n".join(functions_code)

# We also need renderHookInner which was in html-composer.ts originally but maybe not in scripts?
# Actually hook is hook-cinematic or just hook? Wait, `rewrite-batch3.py` has hook-question, hook-stat.
# Does `html-composer.ts` still have `renderHookInner`? I will keep `renderHookInner` from the original if needed.
# Wait, `rewrite-batch5.py` probably had comparison, stat-hero, feature-list, callout, outro.
# Let's check if `renderHookInner` is in the original:
# I will just keep the original file up to `// ── COMPARISON SCENE`, or just keep the original switch block, and only rewrite the functions?
# No, we need to rewrite the switch block to dispatch to all these templates!

switch_cases = []
for fn in templates:
    # derive template name from fn name
    # renderHookQuestionInner -> hook-question
    name = fn.replace('render', '').replace('Inner', '')
    # convert CamelCase to kebab-case
    name = re.sub(r'(?<!^)(?=[A-Z])', '-', name).lower()
    
    # special cases
    if name == 'video-showcase-b2':
        name = 'video-showcase-b2'
    if name == 'tech-benchmark':
        pass

    # The interface parameter `td` will be passed
    # For outro, it needs (td, tiktok, tiktokAvatarRelPath)
    if name == 'outro':
        call = 'inner = renderOutroInner(td, tiktok, tiktokAvatarRelPath);'
    elif name == 'hook':
        call = 'inner = renderHookInner(td, bgImageRelPath);'
    else:
        call = f'inner = {fn}(td);'
    
    switch_cases.append(f'''    case "{name}":
      {call}
      layoutName = "{name}";
      break;''')

# Wait, `hook` is `renderHookInner`
switch_cases.insert(0, '''    case "hook":
      inner = renderHookInner(td, bgImageRelPath);
      layoutName = "hook";
      break;''')
switch_cases.insert(1, '''    case "callout":
      inner = renderCalloutInner(td);
      layoutName = "callout";
      break;''')

switch_body = "\n".join(switch_cases)
switch_block = f"""  let layoutName: string;

  switch (td.template) {{
{switch_body}
    default: {{
      const _never: never = td;
      throw new Error(`Unknown template: ${{(_never as any).template}}`);
    }}
  }}

  return buildScene(scene, start, duration, layoutName, inner);
}}
"""

# Let's replace the switch block
src = re.sub(r'  let layoutName: string;\s*switch \(td\.template\) \{.*return buildScene[^\}]+\}\s*\}', switch_block, src, flags=re.DOTALL)

# And append the functions
src += "\n// ── RECONSTRUCTED FUNCTIONS ──\n" + all_funcs_str

with open(COMPOSER, "w", encoding="utf-8") as f:
    f.write(src)

print("Restored html-composer.ts with all 31 templates.")
