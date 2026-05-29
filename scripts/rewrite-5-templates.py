"""Rewrite story, timeline, steps, terminal, tech-model render functions in html-composer.ts."""
import re

FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    src = f.read()

# ─── Helpers ──────────────────────────────────────────────────────────────────
def replace_fn(src: str, fn_name: str, new_body: str) -> tuple[str, bool]:
    """Replace entire function from 'function renderXxx' up to next '\\n// ──'."""
    pat = re.compile(
        rf"(function {fn_name}\(td: Extract<TemplateDataType,.*?(?=\n// ))",
        re.DOTALL,
    )
    m = pat.search(src)
    if not m:
        print(f"  NOT FOUND: {fn_name}")
        return src, False
    src = src[:m.start()] + new_body + src[m.end():]
    print(f"  OK: {fn_name} ({m.start()}..{m.end()})")
    return src, True


# ─── 1. STORY ─────────────────────────────────────────────────────────────────
STORY = r'''function renderStoryInner(td: Extract<TemplateDataType, { template: "story" }>): string {
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="left-accent"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="content">
  <div class="big-q">&ldquo;</div>
  <div class="tag">${escapeHtml(td.tag)}</div>
  <div class="title">${escapeHtml(td.title)}</div>
  <div class="body-text">${escapeHtml(td.body)}</div>
  ${td.source ? `<div class="source">${escapeHtml(td.source)}</div>` : ""}
</div>
<div class="dynamic-subtitle"><div class="sub-line"></div></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 2. TIMELINE ──────────────────────────────────────────────────────────────
TIMELINE = r'''function renderTimelineInner(td: Extract<TemplateDataType, { template: "timeline" }>): string {
  const events = td.events.map((ev, i) => {
    const isActive = i === td.events.length - 1;
    const dotIcon = String(i + 1);
    const descHtml = ev.subtext ? `<div class="tl-desc">${escapeHtml(ev.subtext)}</div>` : "";
    return `<div class="tl-item${isActive ? " active" : ""}">
  <div class="tl-left"><div class="tl-dot">${dotIcon}</div></div>
  <div class="tl-right">
    <div class="tl-year">${escapeHtml(ev.date)}</div>
    <div class="tl-event">${escapeHtml(ev.event)}</div>
    ${descHtml}
  </div>
</div>`;
  }).join("\n");
  return `
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="tl-badge"><span class="tl-badge-text">TIMELINE</span></div>
</div>
<div class="header">
  <div class="eyebrow">${escapeHtml(td.tag)}</div>
  <div class="tl-title">${escapeHtml(td.title)}</div>
  <div class="tl-divider"></div>
</div>
<div class="timeline">${events}</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 3. STEPS ─────────────────────────────────────────────────────────────────
STEPS = r'''function renderStepsInner(td: Extract<TemplateDataType, { template: "steps" }>): string {
  const total = td.steps.length;
  const activeIdx = td.activeStep ?? total - 1;
  const progressPct = Math.round(((activeIdx + 1) / total) * 100);
  const stepsHtml = td.steps.map((step, i) => `
<div class="step-item${i === activeIdx ? " active" : ""}">
  <div class="step-num-col"><div class="step-num">${i + 1}</div></div>
  <div class="step-body">
    <div class="step-action">${escapeHtml(step.action)}</div>
    ${step.desc ? `<div class="step-desc">${escapeHtml(step.desc)}</div>` : ""}
    ${step.badge ? `<span class="step-badge">${escapeHtml(step.badge)}</span>` : ""}
  </div>
</div>`).join("\n");
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <span class="step-count-badge">${total} Bước</span>
</div>
<div class="header">
  <div class="steps-tag">${escapeHtml(td.tag)}</div>
  <div class="steps-title">${escapeHtml(td.title)}</div>
</div>
<div class="divider"></div>
<div class="steps-list">${stepsHtml}</div>
<div class="progress-wrap">
  <div class="progress-label">
    <span class="prog-text">Tiến độ</span>
    <span class="prog-frac">Bước ${activeIdx + 1} / ${total}</span>
  </div>
  <div class="progress-bar"><div class="progress-fill" style="width:${progressPct}%"></div></div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 4. TERMINAL ──────────────────────────────────────────────────────────────
TERMINAL = r'''function renderTerminalInner(td: Extract<TemplateDataType, { template: "terminal" }>): string {
  const linesHtml = td.lines.map(line => {
    if (line.type === "blank") return `<div class="tline-blank"></div>`;
    if (line.type === "cmd") {
      return `<div class="tline"><span class="tline-prompt">❯</span><span class="tline-cmd">${escapeHtml(line.text ?? "")}</span></div>`;
    }
    const outCls = line.type.replace("out-", "");
    return `<div class="tline tline-out ${outCls}">${escapeHtml(line.text ?? "")}</div>`;
  }).join("\n");
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="terminal-badge"><div class="term-cursor"></div><span class="term-badge-text">Live</span></div>
</div>
<div class="header">
  <div class="term-tag">${escapeHtml(td.tag)}</div>
  <div class="term-headline">${escapeHtml(td.headline)}</div>
  ${td.sub ? `<div class="term-sub">${escapeHtml(td.sub)}</div>` : ""}
</div>
<div class="terminal-window">
  <div class="term-titlebar">
    <div class="tdot tdot-r"></div><div class="tdot tdot-y"></div><div class="tdot tdot-g"></div>
    <div class="term-title-text">terminal</div>
  </div>
  <div class="term-body">${linesHtml}</div>
</div>
${td.callout ? `<div class="callout-box"><div class="callout-label">Kết quả</div><div class="callout-text">${escapeHtml(td.callout)}</div></div>` : ""}
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 5. TECH-MODEL ────────────────────────────────────────────────────────────
TECH_MODEL = r'''function renderTechModelInner(td: Extract<TemplateDataType, { template: "tech-model" }>): string {
  const scoresHtml = td.scores.map(s => `
<div class="eval-box">
  <div class="eval-bench">${escapeHtml(s.bench)}</div>
  <div class="eval-score${s.isTop ? " top" : ""}">${escapeHtml(s.score)}</div>
  ${s.context ? `<div class="eval-sub">${escapeHtml(s.context)}</div>` : ""}
</div>`).join("");
  const chipsHtml = td.chips.map(c => `<span class="model-chip">${escapeHtml(c)}</span>`).join("");
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="ai-badge"><span class="ai-icon">🤖</span><span class="ai-text">AI Model</span></div>
</div>
<div class="model-hero">
  <div class="model-org">${escapeHtml(td.org)}</div>
  <div class="model-name">${escapeHtml(td.modelName)}</div>
  <div class="model-tagline">${escapeHtml(td.tagline)}</div>
  <div class="model-chips">${chipsHtml}</div>
</div>
<div class="eval-section">
  <div class="eval-title">Evaluation Benchmarks</div>
  <div class="eval-grid">${scoresHtml}</div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# Apply all replacements
for fn_name, new_body in [
    ("renderStoryInner", STORY),
    ("renderTimelineInner", TIMELINE),
    ("renderStepsInner", STEPS),
    ("renderTerminalInner", TERMINAL),
    ("renderTechModelInner", TECH_MODEL),
]:
    src, ok = replace_fn(src, fn_name, new_body)

with open(FILE, "w", encoding="utf-8") as f:
    f.write(src)

print("All replacements written to file.")
