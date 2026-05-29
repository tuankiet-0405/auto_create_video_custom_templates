"""Append template-scoped color overrides to styles.css for 5 templates."""

CSS_FILE = "src/render/templates/styles.css"

NEW_CSS = """

/* ============================================================
   TEMPLATE-SCOPED COLOR OVERRIDES
   Matches exact colors from template HTML files (source of truth)
   ============================================================ */

/* ── CALLOUT: Red-Orange palette ──────────────────────────────────────────── */
[data-layout="callout"] .frame {
  background: linear-gradient(135deg, #0c0c0f 0%, #121008 20%, rgba(245,158,11,.07) 35%, #0e0c0f 50%, #0d0a14 65%, rgba(55,18,85,.18) 80%, #0c0c0f 100%);
}
[data-layout="callout"] .sg-diag-blue {
  background: linear-gradient(135deg, #dc2626 0%, #ef4444 60%, transparent 100%);
}
[data-layout="callout"] .sg-diag-gold {
  background: linear-gradient(135deg, transparent 0%, #f97316 60%, #fb923c 100%);
}
[data-layout="callout"] .bottom-bar {
  background: linear-gradient(90deg, #dc2626, #ef4444, #f97316, #f59e0b) !important;
}
[data-layout="callout"] .subtitle-zone {
  background: linear-gradient(180deg, transparent, rgba(254,247,237,.95) 40%, #fed7aa 100%) !important;
}

/* ── CLOSE: Light Blue palette (light background) ─────────────────────────── */
[data-layout="close"] .frame {
  background: linear-gradient(165deg, #ffffff 0%, #e8f4fd 40%, #c8e6f8 75%, #a8d4f0 100%);
}
[data-layout="close"] .sg-diag-blue {
  background: linear-gradient(135deg, #0d4a8a 0%, #1a7fd4 55%, #3b9fe8 100%);
}
[data-layout="close"] .sg-diag-gold {
  background: linear-gradient(135deg, transparent 0%, #f5a623 55%, #fcd34d 100%);
}
[data-layout="close"] .bottom-bar {
  background: linear-gradient(90deg, #0d4a8a 0%, #1a7fd4 35%, #f5a623 70%, #fcd34d 100%) !important;
}
[data-layout="close"] .subtitle-zone {
  background: linear-gradient(180deg, transparent, rgba(200,230,248,.97) 38%, #a8d4f0 100%) !important;
}
[data-layout="close"] .top-bar {
  background: rgba(255,255,255,.72);
  border-bottom: 1px solid rgba(0,0,0,.06);
}
[data-layout="close"] .orb-1 {
  background: radial-gradient(circle, #c8e6f8 0%, transparent 70%);
}
[data-layout="close"] .orb-2 {
  background: radial-gradient(circle, #a8d4f0 0%, transparent 70%);
}
[data-layout="close"] .ep-dot {
  background: #0d4a8a;
  box-shadow: 0 0 6px rgba(13,74,138,.5);
}
[data-layout="close"] .outro-tag,
[data-layout="close"] .thanks-big,
[data-layout="close"] .cta-primary {
  color: #0d3b73;
}
[data-layout="close"] .cta-primary {
  background: linear-gradient(135deg, #0d4a8a, #1a7fd4);
  color: #fff;
}

/* ── HEADLINE: Orange palette ─────────────────────────────────────────────── */
[data-layout="headline"] .subtitle-zone {
  background: linear-gradient(180deg, transparent, rgba(255,237,213,.97) 38%, #ffedd5 100%) !important;
}
[data-layout="headline"] .alert-dot {
  background: #f97316;
  box-shadow: 0 0 8px rgba(249,115,22,.6);
}
[data-layout="headline"] .alert-label {
  color: #ea580c;
}
[data-layout="headline"] .headline {
  color: #fff;
}
[data-layout="headline"] .fact-value {
  color: #f97316;
}

/* ── HOOK-CINEMATIC: Dark Purple-Blue ─────────────────────────────────────── */
[data-layout="hook-cinematic"] .frame {
  background: #080610;
}
[data-layout="hook-cinematic"] .bot-bar {
  background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%);
}

/* ── HOOK-QUESTION: Purple palette ───────────────────────────────────────── */
[data-layout="hook-question"] .frame {
  background: radial-gradient(ellipse 110% 65% at 50% -5%, rgba(139,92,246,.18) 0%, transparent 55%),
              radial-gradient(ellipse 70% 45% at 85% 90%, rgba(99,102,241,.08) 0%, transparent 50%),
              linear-gradient(175deg, #07060f 0%, #0a0812 50%, #070a12 100%);
}
[data-layout="hook-question"] .sg-diag-blue {
  background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 60%, transparent 100%);
}
[data-layout="hook-question"] .bot-bar {
  background: linear-gradient(90deg, #8b5cf6 0%, #6366f1 40%, #f59e0b 75%, transparent 100%);
}
[data-layout="hook-question"] .prog-fill {
  background: linear-gradient(90deg, #8b5cf6, #f59e0b);
}
[data-layout="hook-question"] .tag-text {
  color: #8b5cf6;
}
[data-layout="hook-question"] .hint-arrow {
  color: #f59e0b;
}
[data-layout="hook-question"] .q-text em {
  color: #f59e0b;
}
[data-layout="hook-question"] .word-hi {
  color: #f59e0b;
}
"""

with open(CSS_FILE, "r", encoding="utf-8") as f:
    existing = f.read()

# Check if already added
if "TEMPLATE-SCOPED COLOR OVERRIDES" in existing:
    print("Already contains scoped overrides. Replacing...")
    import re
    existing = re.sub(
        r'/\* ={60,}\s*TEMPLATE-SCOPED COLOR OVERRIDES[\s\S]+$',
        NEW_CSS.lstrip(),
        existing,
        flags=re.DOTALL
    )
else:
    existing = existing + NEW_CSS

with open(CSS_FILE, "w", encoding="utf-8") as f:
    f.write(existing)

print(f"Done. Added {len(NEW_CSS.splitlines())} lines of scoped color overrides.")
