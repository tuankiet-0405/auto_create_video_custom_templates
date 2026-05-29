"""Append template-scoped color overrides batch 4 (final):
tech-benchmark, tech-model, tech-release, tech-repo,
terminal, timeline, verdict, video-showcase, video-showcase-B2."""

CSS_FILE = "src/render/templates/styles.css"

NEW_CSS = """
/* ── TECH-BENCHMARK: Indigo palette ──────────────────────────────────────── */
[data-layout="tech-benchmark"] .bottom-bar {
  background: linear-gradient(90deg, #818cf8 0%, #22c55e 33%, #f59e0b 66%, #ef4444 100%) !important;
}
[data-layout="tech-benchmark"] .subtitle-zone {
  background: linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(6,6,14,.98) 30%, #0c0c0f 100%) !important;
}
[data-layout="tech-benchmark"] .bench-tag {
  color: #818cf8;
}
[data-layout="tech-benchmark"] .bar-fill {
  background: linear-gradient(90deg, #4338ca, #818cf8);
}
[data-layout="tech-benchmark"] .a5b4fc { color: #a5b4fc; }

/* ── TECH-MODEL: Purple-Cyan palette ─────────────────────────────────────── */
[data-layout="tech-model"] .bottom-bar {
  background: linear-gradient(90deg, #a855f7 0%, #6366f1 33%, #06b6d4 66%, #22c55e 100%) !important;
}
[data-layout="tech-model"] .subtitle-zone {
  background: linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(10,6,16,.98) 30%, #0c0c0f 100%) !important;
}

/* ── TECH-RELEASE: Amber-Purple palette ──────────────────────────────────── */
[data-layout="tech-release"] .bottom-bar {
  background: linear-gradient(90deg, #fbbf24 0%, #f59e0b 25%, #a855f7 75%, #6366f1 100%) !important;
}
[data-layout="tech-release"] .subtitle-zone {
  background: linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(8,6,12,.98) 30%, #0c0c0f 100%) !important;
}
[data-layout="tech-release"] .version-badge {
  color: #15803d;
  background: rgba(22,163,74,.1);
  border: 1px solid rgba(22,163,74,.3);
}
[data-layout="tech-release"] .change-item.added { color: #4ade80; }
[data-layout="tech-release"] .change-item.fixed { color: #60a5fa; }
[data-layout="tech-release"] .change-item.breaking { color: #f97316; }

/* ── TECH-REPO: Green-GitHub palette ─────────────────────────────────────── */
[data-layout="tech-repo"] .bottom-bar {
  background: linear-gradient(90deg, #22c55e 0%, #3b82f6 33%, #8b5cf6 66%, #f59e0b 100%) !important;
}
[data-layout="tech-repo"] .subtitle-zone {
  background: linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(8,10,8,.98) 30%, #0a0f0a 100%) !important;
}
[data-layout="tech-repo"] .repo-name { color: #22c55e; }
[data-layout="tech-repo"] .gh-star-btn {
  color: rgba(255,255,255,.7);
  background: #21262d;
  border: 1px solid #30363d;
}
[data-layout="tech-repo"] .lang-dot { background: #f59e0b; }

/* ── TERMINAL: Green-Cyan dev palette ────────────────────────────────────── */
[data-layout="terminal"] .bottom-bar {
  background: linear-gradient(90deg, #22c55e 0%, #06b6d4 33%, #a855f7 66%, #f59e0b 100%) !important;
}
[data-layout="terminal"] .subtitle-zone {
  background: linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(6,10,6,.98) 30%, #0a0f0a 100%) !important;
}
[data-layout="terminal"] .tterm-titlebar {
  background: #1e293b;
}
[data-layout="terminal"] .tterm-body {
  color: rgba(200,220,255,.85);
}
[data-layout="terminal"] .tterm-cmd {
  color: #22c55e;
}
[data-layout="terminal"] .tterm-out-success { color: #86efac; }
[data-layout="terminal"] .tterm-out-info    { color: #93c5fd; }
[data-layout="terminal"] .tterm-out-warn    { color: #fcd34d; }

/* ── TIMELINE: Deep Blue / light background ──────────────────────────────── */
[data-layout="timeline"] .frame {
  background: linear-gradient(160deg, #ffffff 0%, #eff6ff 45%, #dbeafe 100%);
}
[data-layout="timeline"] .sg-diag-blue {
  background: linear-gradient(135deg, #1e3a8a 0%, #1d4ed8 55%, #3b82f6 100%);
}
[data-layout="timeline"] .bottom-bar {
  background: linear-gradient(90deg, #1e3a8a 0%, #1d4ed8 35%, #3b82f6 65%, #f59e0b 100%) !important;
}
[data-layout="timeline"] .subtitle-zone {
  background: linear-gradient(180deg, transparent, rgba(239,246,255,.96) 38%, #dbeafe 100%) !important;
}
[data-layout="timeline"] .top-bar {
  background: rgba(255,255,255,.72);
  border-bottom: 1px solid rgba(30,58,138,.1);
}
[data-layout="timeline"] .event-dot {
  background: #1d4ed8;
  box-shadow: 0 0 8px rgba(29,78,216,.5);
}
[data-layout="timeline"] .event-year {
  color: #1d4ed8;
}

/* ── VERDICT: Rose/Red palette (light background) ────────────────────────── */
[data-layout="verdict"] .frame {
  background: linear-gradient(160deg, #ffffff 0%, #fff1f2 45%, #ffe4e6 100%);
}
[data-layout="verdict"] .sg-diag-blue {
  background: linear-gradient(135deg, #9f1239 0%, #be123c 60%, transparent 100%);
}
[data-layout="verdict"] .bottom-bar {
  background: linear-gradient(90deg, #9f1239 0%, #be123c 35%, #e11d48 65%, #f59e0b 100%) !important;
}
[data-layout="verdict"] .subtitle-zone {
  background: linear-gradient(180deg, transparent, rgba(255,241,242,.96) 38%, #ffe4e6 100%) !important;
}
[data-layout="verdict"] .top-bar {
  background: rgba(255,255,255,.72);
  border-bottom: 1px solid rgba(159,18,57,.1);
}
[data-layout="verdict"] .vd-tag {
  color: #be123c;
}
[data-layout="verdict"] .score-bar-fill {
  background: linear-gradient(90deg, #be123c, #f43f5e);
}
[data-layout="verdict"] .stamp {
  border-color: #be123c;
  color: #be123c;
}

/* ── VIDEO-SHOWCASE: Dark purple, red accent ──────────────────────────────── */
[data-layout="video-showcase"] .frame {
  background: #08080e;
}
[data-layout="video-showcase"] .bottom-bar {
  background: linear-gradient(90deg, #ef4444 0%, #f97316 40%, #818cf8 100%) !important;
}
[data-layout="video-showcase"] .subtitle-zone {
  background: linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(8,8,14,.98) 30%, #08080e 100%) !important;
}
[data-layout="video-showcase"] .vs-tag {
  color: #ef4444;
}
[data-layout="video-showcase"] .live-dot {
  background: #ef4444;
  box-shadow: 0 0 8px rgba(239,68,68,.6);
}

/* ── VIDEO-SHOWCASE-B2: Light blue background ────────────────────────────── */
[data-layout="video-showcase-b2"] .frame {
  background: linear-gradient(160deg, #ffffff 0%, #dbeafe 40%, #bfdbfe 100%);
}
[data-layout="video-showcase-b2"] .bottom-bar {
  background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 70%, #fcd34d 100%) !important;
}
[data-layout="video-showcase-b2"] .top-bar {
  background: rgba(255,255,255,.72);
  border-bottom: 1px solid rgba(37,99,235,.15);
}
[data-layout="video-showcase-b2"] .vs-tag {
  color: #fff;
  background: #1d4ed8;
}
[data-layout="video-showcase-b2"] .title-underline {
  background: linear-gradient(90deg, #f59e0b, #fcd34d);
}
[data-layout="video-showcase-b2"] .live-dot {
  background: #1d4ed8;
  box-shadow: 0 0 6px rgba(29,78,216,.5);
}
"""

with open(CSS_FILE, "r", encoding="utf-8") as f:
    existing = f.read()

if '[data-layout="tech-benchmark"] .bottom-bar' in existing:
    print("Batch 4 already applied. Skipping.")
else:
    with open(CSS_FILE, "w", encoding="utf-8") as f:
        f.write(existing + NEW_CSS)
    print(f"Done. Added {len(NEW_CSS.splitlines())} lines for batch 4 (final).")
