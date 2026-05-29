"""Restores html-composer.ts correctly by merging HEAD and python scripts."""
import re
import subprocess

FILE = "src/render/html-composer.ts"

# 1. Get original content from git HEAD
res = subprocess.run(["git", "show", "HEAD:src/render/html-composer.ts"], capture_output=True, text=True)
src = res.stdout

if not src:
    print("Could not read HEAD")
    exit(1)

# 2. Extract functions from python scripts
scripts = [
    "scripts/rewrite-5-templates.py",
    "scripts/rewrite-batch3.py",
    "scripts/rewrite-batch4.py",
    "scripts/rewrite-batch5.py",
    "scripts/add-new-templates.py"
]

functions_code = {}

for s in scripts:
    with open(s, "r", encoding="utf-8") as f:
        content = f.read()
    
    if 'NEW_FUNCTIONS' in content:
        m = re.search(r"NEW_FUNCTIONS = r'''(.*?)'''", content, re.DOTALL)
        if m:
            funcs = m.group(1).strip()
            # Split by function
            for chunk in re.split(r'(?=// ── .*? ──+)', funcs):
                if not chunk.strip(): continue
                fn_match = re.search(r'function (render[A-Za-z0-9_]+Inner)', chunk)
                if fn_match:
                    functions_code[fn_match.group(1)] = chunk.strip()
    else:
        # Match variables assigned to r'''...'''
        matches = re.findall(r"[A-Z0-9_]+\s*=\s*r'''(function render.*?\n})'''", content, re.DOTALL)
        for m in matches:
            fn_name = re.search(r'function (render[A-Za-z0-9_]+Inner)', m).group(1)
            # Find the comment if any, but let's just use a generated comment
            functions_code[fn_name] = f"// ── {fn_name.replace('render', '').replace('Inner', '').upper()} ──\n" + m

# 3. Replace existing functions in src or append
for fn_name, new_body in functions_code.items():
    pat = re.compile(
        rf"(// ── [^\n]+\nfunction {fn_name}\(td: Extract<TemplateDataType,.*?(?=\n// ── |\nfunction escapeHtml|\Z))",
        re.DOTALL,
    )
    m = pat.search(src)
    if m:
        src = src[:m.start()] + new_body + "\n\n" + src[m.end():]
    else:
        # If not found, insert before escapeHtml
        idx = src.rfind("function escapeHtml")
        if idx != -1:
            src = src[:idx] + new_body + "\n\n" + src[idx:]

# 4. Now rewrite the switch block to handle all functions
# Find all render functions in the file
all_fns = re.findall(r'function (render[A-Za-z0-9_]+Inner)', src)
switch_cases = []

for fn in all_fns:
    name = fn.replace('render', '').replace('Inner', '')
    name = re.sub(r'(?<!^)(?=[A-Z])', '-', name).lower()
    
    if name == 'video-showcase-b2': name = 'video-showcase-b2'
    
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

src = re.sub(r'  let layoutName: string;\s*switch \(td\.template\) \{.*return buildScene[^\}]+\}\s*\}', switch_block, src, flags=re.DOTALL)

with open(FILE, "w", encoding="utf-8") as f:
    f.write(src)

print(f"Done. Reconstructed html-composer.ts with {len(all_fns)} templates.")
