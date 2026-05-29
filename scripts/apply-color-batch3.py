"""Append template-scoped color overrides batch 3:
narration, quote, spotlight, steps, story."""

CSS_FILE = "src/render/templates/styles.css"

NEW_CSS = """
/* ── NARRATION: Warm cream tones (light mode page) ───────────────────────── */
/* Frame, sg-diag, bottom-bar all match global dark defaults */
/* narration.html uses warm #fefce8 in light page preview only — no change needed in runtime */

/* ── QUOTE: Purple palette (light background) ────────────────────────────── */
[data-layout="quote"] .frame {
  background: linear-gradient(160deg, #ffffff 0%, #faf5ff 45%, #ede9fe 100%);
}
[data-layout="quote"] .sg-diag-blue {
  background: linear-gradient(135deg, #6d28d9 0%, #a855f7 60%, transparent 100%);
}
[data-layout="quote"] .bottom-bar {
  background: linear-gradient(90deg, #6d28d9 0%, #a855f7 40%, #f59e0b 75%, #fcd34d 100%) !important;
}
[data-layout="quote"] .subtitle-zone {
  background: linear-gradient(180deg, transparent, rgba(245,243,255,.96) 38%, #ede9fe 100%) !important;
}
[data-layout="quote"] .top-bar {
  background: rgba(255,255,255,.72);
  border-bottom: 1px solid rgba(109,40,217,.1);
}
[data-layout="quote"] .eyebrow {
  color: #7c3aed;
}
[data-layout="quote"] .quote-text,
[data-layout="quote"] .attribution {
  color: #1e1b4b;
}
[data-layout="quote"] .quote-mark {
  color: rgba(109,40,217,.15);
}

/* ── SPOTLIGHT: Amber/Gold palette (light background) ────────────────────── */
[data-layout="spotlight"] .frame {
  background: linear-gradient(160deg, #ffffff 0%, #fefce8 45%, #fef3c7 100%);
}
[data-layout="spotlight"] .bottom-bar {
  background: linear-gradient(90deg, #b45309 0%, #d97706 40%, #f59e0b 75%, #fcd34d 100%) !important;
}
[data-layout="spotlight"] .subtitle-zone {
  background: linear-gradient(180deg, transparent, rgba(254,243,199,.96) 38%, #fef3c7 100%) !important;
}
[data-layout="spotlight"] .top-bar {
  background: rgba(255,255,255,.72);
  border-bottom: 1px solid rgba(217,119,6,.1);
}
[data-layout="spotlight"] .sp-tag {
  color: #92400e;
  background: rgba(217,119,6,.08);
  border: 1px solid rgba(217,119,6,.25);
}
[data-layout="spotlight"] .sp-title {
  color: #1c1407;
}
[data-layout="spotlight"] .left-accent {
  background: linear-gradient(180deg, #b45309 0%, rgba(180,83,9,.1) 100%);
}
[data-layout="spotlight"] .stat-accent {
  color: #d97706;
}

/* ── STEPS: Green/Emerald accent on dark ─────────────────────────────────── */
/* Frame, sg-diag match global dark; steps has unique green tones */
[data-layout="steps"] .step-num {
  color: #f59e0b;
  background: rgba(245,158,11,.12);
  border: 1px solid rgba(245,158,11,.4);
}
[data-layout="steps"] .step-title {
  color: #34d399;
}
[data-layout="steps"] .step-body {
  color: rgba(255,255,255,.65);
}
[data-layout="steps"] .steps-tag {
  color: #f59e0b;
}
[data-layout="steps"] .step-connector {
  background: linear-gradient(180deg, #047857 0%, rgba(4,120,87,.2) 100%);
}

/* ── STORY: Dark with violet accent ──────────────────────────────────────── */
/* Frame, sg-diag, bottom-bar match global */
[data-layout="story"] .chapter-num {
  color: rgba(196,181,253,.2);
}
[data-layout="story"] .story-headline em {
  color: #c4b5fd;
}
[data-layout="story"] .divider {
  background: linear-gradient(90deg, #8b5cf6 0%, rgba(139,92,246,.15) 100%);
}
[data-layout="story"] .body-text {
  color: rgba(255,255,255,.68);
}
"""

with open(CSS_FILE, "r", encoding="utf-8") as f:
    existing = f.read()

if '[data-layout="quote"] .frame' in existing:
    print("Batch 3 already applied. Skipping.")
else:
    with open(CSS_FILE, "w", encoding="utf-8") as f:
        f.write(existing + NEW_CSS)
    print(f"Done. Added {len(NEW_CSS.splitlines())} lines for batch 3.")
