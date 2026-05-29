# Sky Glass Theme Batch Converter
# Converts all dark-theme preview templates to Sky Glass Enhanced (blue/white)
# Run from Auto-Create-Video root

$templatesDir = "c:\Users\Kiet\Auto-Create-Video\templates"

# Skip files already done or not needing conversion
$skipFiles = @("video-showcase-B2.html", "video-showcase-variants.html", "video-showcase.html", "index.html", "quote.html", "verdict.html", "timeline.html", "spotlight.html")

# ── Sky Glass CSS to INJECT after existing <style> tag ──────────────────────
$skyGlassOverride = @'

/* ═══════════════════════════════════════════════════════
   SKY GLASS ENHANCED OVERRIDE — Sao Viet Brand Theme
   ═══════════════════════════════════════════════════════ */

/* Page background */
body { background: #dbeafe !important; }
.label { color: #1d4ed8 !important; }

/* Frame: light blue-white gradient instead of dark */
.frame {
  background: linear-gradient(160deg, #ffffff 0%, #dbeafe 45%, #bfdbfe 100%) !important;
  box-shadow: 0 0 0 1px rgba(37,99,235,.15), 0 30px 80px rgba(37,99,235,.3) !important;
}

/* Remove old dark gradient from ::before */
.frame::before {
  background:
    radial-gradient(ellipse 90% 55% at 50% 0%, rgba(37,99,235,.12) 0%, transparent 65%),
    radial-gradient(ellipse 70% 50% at 100% 100%, rgba(245,158,11,.08) 0%, transparent 60%),
    linear-gradient(160deg, #ffffff 0%, #dbeafe 45%, #bfdbfe 100%) !important;
}
.frame::after { display: none !important; }

/* Diagonal blue accent — top left */
.sg-diag-blue {
  position: absolute; top: -50px; left: -35px;
  width: 240px; height: 180px;
  background: linear-gradient(135deg, #1d4ed8 0%, #3b82f6 60%, transparent 100%);
  transform: rotate(-12deg);
  border-radius: 0 0 50px 0;
  z-index: 2; opacity: .85;
  pointer-events: none;
}

/* Diagonal gold accent — bottom right */
.sg-diag-gold {
  position: absolute; bottom: -20px; right: -15px;
  width: 160px; height: 100px;
  background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%);
  transform: rotate(-12deg);
  border-radius: 40px 0 0 0;
  z-index: 2; opacity: .5;
  pointer-events: none;
}

/* Star watermark */
.sg-star {
  position: absolute; right: -50px; top: 80px;
  width: 280px; height: 280px;
  z-index: 1; opacity: .05;
  pointer-events: none;
}

/* Grid pattern */
.sg-grid {
  position: absolute; inset: 0; z-index: 1; pointer-events: none;
  background-image:
    linear-gradient(rgba(37,99,235,.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(37,99,235,.04) 1px, transparent 1px);
  background-size: 28px 28px;
}

/* Logo replaces ch-name text */
.logo-wrap { display: flex; align-items: center; }
.brand-logo { height: 30px; width: auto; object-fit: contain;
  background: rgba(255,255,255,.92); border-radius: 8px; padding: 4px 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,.2); }

/* TOP BAR: white frosted glass */
.top-bar, .channel {
  background: rgba(255,255,255,.75) !important;
  backdrop-filter: blur(10px) !important;
  border-bottom: 1px solid rgba(37,99,235,.1) !important;
}

/* ch-name → dark navy */
.ch-name { color: rgba(15,23,42,.5) !important; }
.ch-dot { background: #1d4ed8 !important; box-shadow: 0 0 6px rgba(29,78,216,.4) !important; }

/* Content text: white → dark navy */
.narr-text, .title, .body-text, .bc-title,
.bench-headline, .bench-meta, .hq-headline, .hq-body,
.tr-headline, .tr-body, .tm-headline, .tm-sub,
.repo-headline, .repo-desc, .steps-title, .step-text,
.tterm-title, .tterm-sub { color: #0f172a !important; }

/* Secondary/muted text */
.narr-source, .source, .tag-sub, .chart-meta,
.bar-meta, .bench-meta { color: rgba(15,23,42,.45) !important; }

/* Tags/labels: amber or blue depending on context */
.narr-tag, .tag, .vs-tag-text, .bench-tag,
.tr-tag, .tm-tag, .repo-tag, .steps-tag { color: #1d4ed8 !important; }

/* Tag decorative lines */
.narr-tag::after, .narr-tag::before,
.bench-tag::before { background: rgba(29,78,216,.3) !important; }

/* Left accent bars: blue instead of amber */
.left-accent { background: linear-gradient(180deg, #1d4ed8 0%, rgba(29,78,216,.15) 100%) !important; }

/* Content panels: semi-transparent white glass */
.card, .img-card, .bench-content, .step-item,
.tterm-window, .repo-card, .tm-card, .tr-card {
  background: rgba(255,255,255,.75) !important;
  border-color: rgba(37,99,235,.2) !important;
  box-shadow: 0 4px 24px rgba(37,99,235,.1) !important;
}

/* Chart bars on benchmark: keep vibrant */
/* (bar-fill colors left unchanged — they're inline styles) */
.chart-title { color: rgba(15,23,42,.4) !important; }
.chart-label { color: rgba(15,23,42,.65) !important; }
.chart-val { color: rgba(15,23,42,.5) !important; }

/* Opening quote mark — blue tint */
.narr-opening-mark, .big-q {
  color: rgba(29,78,216,.1) !important;
}

/* Highlight / pull-quote: blue border */
.narr-highlight {
  border-left-color: #1d4ed8 !important;
  color: #1d4ed8 !important;
}

/* Bottom bar: blue-gold brand gradient */
.bottom-bar {
  background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%, #fcd34d 100%) !important;
}

/* Subtitle zone: fade to light blue instead of dark */
.subtitle-zone {
  background: linear-gradient(180deg, transparent, rgba(219,234,254,.95) 40%, #bfdbfe 100%) !important;
}

/* Subtitle pill: keep dark for contrast */
.sub-line { background: rgba(15,23,42,.75) !important; }

/* Terminal: keep dark window — it's a code terminal, intentionally dark */
.tterm-window {
  background: #0f172a !important;
  border-color: rgba(37,99,235,.3) !important;
}
.tterm-titlebar { background: #1e293b !important; }
.tterm-body { color: rgba(200,220,255,.85) !important; }
.tterm-cmd { color: #22c55e !important; }
.tterm-out-success { color: #86efac !important; }
.tterm-out-info    { color: #93c5fd !important; }
.tterm-out-warn    { color: #fcd34d !important; }
.tterm-out-error   { color: #f87171 !important; }
.tterm-out-dim     { color: rgba(200,220,255,.35) !important; }

/* TechRepo / TechBenchmark URL bar: keep dark pill */
.img-chrome, .url-bar { background: rgba(15,23,42,.8) !important; }
.url-text { color: rgba(200,220,255,.5) !important; }

/* Hook question progress bar: blue instead of purple */
.hq-prog-fill { background: linear-gradient(90deg, #1d4ed8, #f59e0b) !important; }
.hq-bot-bar { background: linear-gradient(90deg, #1d4ed8 0%, #3b82f6 40%, #f59e0b 75%) !important; }
'@

# ── HTML block to inject INSIDE .frame after .grain ─────────────────────────
$skyGlassHtmlBlock = @'
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/>
</svg>
<div class="sg-grid"></div>
'@

$files = Get-ChildItem -Path $templatesDir -Filter "*.html" |
  Where-Object { $skipFiles -notcontains $_.Name -and $_.Length -gt 100 }

$count = 0
foreach ($file in $files) {
    $content = [System.IO.File]::ReadAllText($file.FullName)

    # Skip if already converted
    if ($content -contains "SKY GLASS ENHANCED OVERRIDE") {
        Write-Host "SKIP (already done): $($file.Name)"
        continue
    }

    # 1. Inject Sky Glass CSS before </style>
    $content = $content -replace '</style>', "$skyGlassOverride`n</style>"

    # 2. Inject HTML decorative elements after first .grain div
    $content = $content -replace '(<div class="grain"></div>)', "`$1`n$skyGlassHtmlBlock"

    # 3. Replace ch-name text spans with logo img
    $content = $content -replace '<span class="ch-name">[^<]*</span>', '<img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">'
    $content = $content -replace '<div class="ch-name">[^<]*</div>', '<img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">'

    [System.IO.File]::WriteAllText($file.FullName, $content)
    Write-Host "CONVERTED: $($file.Name)"
    $count++
}

Write-Host ""
Write-Host "Done! Converted $count templates."
