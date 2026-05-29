"""Append template-scoped color overrides batch 2:
hook-stat-punch, img-anchor, img-evidence, img-witness, list."""

CSS_FILE = "src/render/templates/styles.css"

NEW_CSS = """
/* ── HOOK-STAT-PUNCH: Blue-Gold palette (dark) ───────────────────────────── */
/* sg-diag, bottom-bar, subtitle-zone all match global defaults — OK */
/* top-bar has a special gradient in template: */
[data-layout="hook-stat"] .top-bar {
  background: linear-gradient(90deg, #f59e0b 0%, #ef4444 35%, #8b5cf6 65%, #22c55e 100%);
  border-bottom: none;
}
/* stat-unit amber accent */
[data-layout="hook-stat"] .stat-unit {
  color: #f59e0b;
}

/* ── IMG-ANCHOR: Teal/Cyan palette ───────────────────────────────────────── */
/* Frame, sg-diag, all match global — only missing teal palette hex */
[data-layout="img-anchor"] .top-bar {
  background: rgba(6,18,34,.85);
  border-bottom: 1px solid rgba(20,184,166,.15);
}
[data-layout="img-anchor"] .live-dot {
  background: #14b8a6;
  box-shadow: 0 0 8px rgba(20,184,166,.6);
}
[data-layout="img-anchor"] .live-text {
  color: #5eead4;
}
[data-layout="img-anchor"] .tag {
  color: #f59e0b;
}
[data-layout="img-anchor"] .chip {
  color: rgba(245,158,11,.9);
  background: rgba(245,158,11,.06);
  border: 1px solid rgba(245,158,11,.25);
}
[data-layout="img-anchor"] .ss-navbar {
  background: #0f766e;
}
[data-layout="img-anchor"] .img-card .img-chrome {
  background: linear-gradient(180deg, #022c22 0%, #134e4a 100%);
}

/* ── IMG-EVIDENCE: Rose/Pink palette overlay ─────────────────────────────── */
/* Main frame & sg-diag match global; missing rose tones used in overlay */
[data-layout="img-evidence"] .overlay-gradient {
  background: linear-gradient(180deg, transparent 0%, rgba(10,12,20,.85) 60%, #0a0c14 100%);
}
[data-layout="img-evidence"] .sim-img-block {
  background: linear-gradient(135deg, #1c0612 0%, #3b0a1a 100%);
  border: 1px solid rgba(244,63,94,.2);
}
[data-layout="img-evidence"] .sim-img-label {
  color: #f43f5e;
}
[data-layout="img-evidence"] .img-caption {
  color: rgba(255,255,255,.5);
}
[data-layout="img-evidence"] .tag {
  color: #f59e0b;
}

/* ── IMG-WITNESS: Dark overlay with amber accent ─────────────────────────── */
/* sg-diag, bottom-bar match global; subtitle-zone has unique dark gradient */
[data-layout="img-witness"] .subtitle-zone {
  background: linear-gradient(180deg, transparent 0%, rgba(0,0,0,.85) 50%, #0c0c0f 100%) !important;
}
[data-layout="img-witness"] .overlay-amber {
  background: linear-gradient(180deg, transparent 40%, rgba(245,158,11,.06) 100%);
}
[data-layout="img-witness"] .source-dot {
  background: #22c55e;
  box-shadow: 0 0 6px rgba(34,197,94,.5);
}
[data-layout="img-witness"] .eyebrow {
  color: #f59e0b;
}
[data-layout="img-witness"] .divider {
  background: rgba(245,158,11,.4);
}

/* ── LIST: Cyan/Teal big-number list ─────────────────────────────────────── */
/* Frame, sg-diag, gold accent all match global */
/* list.html has unique teal accent for bg-num */
[data-layout="list"] .bg-num {
  color: rgba(8,145,178,.12);
}
[data-layout="list"] .tag {
  color: #f59e0b;
  border-color: rgba(245,158,11,.3);
}
[data-layout="list"] .num {
  color: #0891b2;
}
[data-layout="list"] .rule {
  background: rgba(255,255,255,.12);
}
[data-layout="list"] .ch-dot {
  background: #1d4ed8;
}
"""

with open(CSS_FILE, "r", encoding="utf-8") as f:
    existing = f.read()

# Check not duplicated
if "[data-layout=\"hook-stat\"] .top-bar" in existing:
    print("Batch 2 already applied. Skipping.")
else:
    with open(CSS_FILE, "w", encoding="utf-8") as f:
        f.write(existing + NEW_CSS)
    print(f"Done. Added {len(NEW_CSS.splitlines())} lines for batch 2.")
