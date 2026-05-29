$dir = "c:\Users\Kiet\Auto-Create-Video\templates"

# Per-template accent variations + text fixes
$fixes = @{

"narration.html" = @'
/* NARRATION — Amber editorial accent */
.frame { background: linear-gradient(160deg, #fff 0%, #fefce8 40%, #fef3c7 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #d97706 0%, #f59e0b 60%, transparent 100%) !important; }
.narr-text    { color: #1c1917 !important; }
.narr-text em { color: #92400e !important; }
.narr-tag     { color: #d97706 !important; }
.narr-tag::after, .narr-tag::before { background: rgba(217,119,6,.3) !important; }
.narr-highlight { border-left-color: #d97706 !important; color: #92400e !important; }
.narr-opening-mark { color: rgba(217,119,6,.12) !important; }
.narr-source  { color: rgba(28,25,23,.4) !important; }
.left-accent  { background: linear-gradient(180deg, #d97706 0%, rgba(217,119,6,.1) 100%) !important; }
.bottom-bar   { background: linear-gradient(90deg, #d97706, #f59e0b, #1d4ed8) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(254,243,199,.95) 40%, #fef3c7 100%) !important; }
.top-bar      { background: rgba(255,255,255,.7) !important; backdrop-filter:blur(8px) !important; border-bottom: 1px solid rgba(217,119,6,.1) !important; }
.ch-name      { color: rgba(28,25,23,.45) !important; }
.ch-dot       { background: #d97706 !important; }
'@

"story.html" = @'
/* STORY — Warm violet / analysis */
.frame { background: linear-gradient(160deg, #fff 0%, #ede9fe 45%, #ddd6fe 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #7c3aed 0%, #a78bfa 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%) !important; }
.sg-star polygon { fill: #7c3aed !important; }
.title    { color: #1e1b4b !important; }
.body-text { color: rgba(30,27,75,.6) !important; }
.tag      { color: #6d28d9 !important; }
.big-q    { color: rgba(109,40,217,.1) !important; }
.source   { color: rgba(30,27,75,.4) !important; }
.left-accent { background: linear-gradient(180deg, #7c3aed, #ef4444 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #7c3aed, #6d28d9, #f59e0b) !important; }
.ch-name  { color: rgba(30,27,75,.4) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(237,233,254,.95) 40%, #ddd6fe 100%) !important; }
'@

"callout.html" = @'
/* CALLOUT — Red-orange alert */
.frame { background: linear-gradient(160deg, #fff 0%, #fff7ed 45%, #fed7aa 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #dc2626 0%, #ef4444 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f97316 60%, #fb923c 100%) !important; }
.sg-star polygon { fill: #dc2626 !important; }
.bc-title, .callout-title, .title { color: #1c1917 !important; }
.bc-body, .callout-body, .body-text { color: rgba(28,25,23,.65) !important; }
.bc-tag, .tag { color: #dc2626 !important; }
.bc-icon, .callout-icon { color: #ef4444 !important; }
.left-accent { background: linear-gradient(180deg, #dc2626, rgba(220,38,38,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #dc2626, #ef4444, #f97316, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(254,247,237,.95) 40%, #fed7aa 100%) !important; }
.ch-name { color: rgba(28,25,23,.4) !important; }
'@

"steps.html" = @'
/* STEPS — Emerald green progress */
.frame { background: linear-gradient(160deg, #fff 0%, #ecfdf5 45%, #d1fae5 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #059669 0%, #34d399 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%) !important; }
.sg-star polygon { fill: #059669 !important; }
.steps-title, .step-title { color: #064e3b !important; }
.step-text, .step-sub { color: rgba(6,78,59,.6) !important; }
.steps-tag, .step-tag { color: #059669 !important; }
.step-num { color: #059669 !important; border-color: rgba(5,150,105,.3) !important; background: rgba(5,150,105,.08) !important; }
.step-item { background: rgba(255,255,255,.75) !important; border-color: rgba(5,150,105,.2) !important; }
.step-item.active { border-color: #059669 !important; background: rgba(5,150,105,.1) !important; }
.left-accent { background: linear-gradient(180deg, #059669, rgba(5,150,105,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #059669, #34d399, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(236,253,245,.95) 40%, #d1fae5 100%) !important; }
.ch-name { color: rgba(6,78,59,.4) !important; }
'@

"terminal.html" = @'
/* TERMINAL — Cyberpunk cyan on glass */
.frame { background: linear-gradient(160deg, #f0f9ff 0%, #e0f2fe 45%, #bae6fd 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #0369a1 0%, #0ea5e9 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #06b6d4 60%, #67e8f9 100%) !important; }
.sg-star polygon { fill: #0369a1 !important; }
.tterm-title  { color: #0c4a6e !important; }
.tterm-sub    { color: rgba(12,74,110,.55) !important; }
.tterm-tag    { color: #0369a1 !important; }
/* Terminal window stays dark — that's the point */
.tterm-window { background: #0c1a2e !important; border-color: rgba(14,165,233,.35) !important; box-shadow: 0 0 40px rgba(14,165,233,.15) !important; }
.tterm-titlebar { background: #172a45 !important; }
.tterm-title-label { color: rgba(148,210,240,.6) !important; }
.tterm-callout { background: rgba(14,165,233,.1) !important; border-color: rgba(14,165,233,.3) !important; }
.tterm-callout-label { color: #0ea5e9 !important; }
.tterm-callout-text { color: rgba(12,74,110,.8) !important; }
.left-accent { background: linear-gradient(180deg, #0369a1, rgba(3,105,161,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #0369a1, #0ea5e9, #06b6d4) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(240,249,255,.95) 40%, #bae6fd 100%) !important; }
.ch-name { color: rgba(12,74,110,.4) !important; }
'@

"tech-benchmark.html" = @'
/* TECH-BENCHMARK — Indigo data-viz */
.frame { background: linear-gradient(160deg, #fff 0%, #eef2ff 45%, #e0e7ff 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #4338ca 0%, #6366f1 60%, transparent 100%) !important; }
.sg-star polygon { fill: #4338ca !important; }
.bench-headline, .benchmark-title { color: #1e1b4b !important; }
.bench-meta, .benchmark-sub { color: rgba(30,27,75,.5) !important; }
.bench-tag { color: #4338ca !important; }
.chart-label { color: rgba(30,27,75,.65) !important; }
.chart-val   { color: rgba(30,27,75,.5) !important; }
.chart-title { color: rgba(30,27,75,.35) !important; }
.bench-content { background: rgba(255,255,255,.75) !important; border-color: rgba(99,102,241,.2) !important; }
.bottom-bar { background: linear-gradient(90deg, #4338ca, #6366f1, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(238,242,255,.95) 40%, #e0e7ff 100%) !important; }
.ch-name { color: rgba(30,27,75,.4) !important; }
.left-accent { background: linear-gradient(180deg, #4338ca, rgba(67,56,202,.1) 100%) !important; }
'@

"tech-model.html" = @'
/* TECH-MODEL — Purple AI brain */
.frame { background: linear-gradient(160deg, #fff 0%, #f5f3ff 45%, #ede9fe 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #7c3aed 0%, #a78bfa 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #8b5cf6 60%, #c4b5fd 100%) !important; }
.sg-star polygon { fill: #7c3aed !important; }
.tm-headline, .model-title { color: #1e1b4b !important; }
.tm-sub, .model-sub { color: rgba(30,27,75,.55) !important; }
.tm-tag, .model-tag { color: #7c3aed !important; }
.tm-card, .model-card { background: rgba(255,255,255,.75) !important; border-color: rgba(124,58,237,.2) !important; }
.tm-card.featured, .model-card.highlight { border-color: #7c3aed !important; background: rgba(124,58,237,.08) !important; }
.left-accent { background: linear-gradient(180deg, #7c3aed, rgba(124,58,237,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #7c3aed, #a78bfa, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(245,243,255,.95) 40%, #ede9fe 100%) !important; }
.ch-name { color: rgba(30,27,75,.4) !important; }
'@

"tech-release.html" = @'
/* TECH-RELEASE — Emerald changelog */
.frame { background: linear-gradient(160deg, #fff 0%, #f0fdf4 45%, #dcfce7 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #16a34a 0%, #4ade80 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%) !important; }
.sg-star polygon { fill: #16a34a !important; }
.tr-headline, .release-title { color: #14532d !important; }
.tr-body, .release-body { color: rgba(20,83,45,.6) !important; }
.tr-tag, .release-tag { color: #16a34a !important; }
.tr-card, .release-card { background: rgba(255,255,255,.75) !important; border-color: rgba(22,163,74,.2) !important; }
.version-badge { background: rgba(22,163,74,.1) !important; color: #15803d !important; border-color: rgba(22,163,74,.3) !important; }
.left-accent { background: linear-gradient(180deg, #16a34a, rgba(22,163,74,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #16a34a, #4ade80, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(240,253,244,.95) 40%, #dcfce7 100%) !important; }
.ch-name { color: rgba(20,83,45,.4) !important; }
'@

"tech-repo.html" = @'
/* TECH-REPO — Slate GitHub feel */
.frame { background: linear-gradient(160deg, #fff 0%, #f8fafc 45%, #f1f5f9 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #334155 0%, #64748b 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%) !important; }
.sg-star polygon { fill: #334155 !important; }
.repo-headline, .repo-title { color: #0f172a !important; }
.repo-desc, .repo-sub { color: rgba(15,23,42,.55) !important; }
.repo-tag { color: #334155 !important; }
.repo-card { background: rgba(255,255,255,.8) !important; border-color: rgba(51,65,85,.18) !important; }
.repo-lang-dot { /* keep colored */ }
.star-count { color: #0f172a !important; }
.left-accent { background: linear-gradient(180deg, #334155, rgba(51,65,85,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #334155, #64748b, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(248,250,252,.95) 40%, #f1f5f9 100%) !important; }
.ch-name { color: rgba(15,23,42,.4) !important; }
'@

"img-evidence.html" = @'
/* IMG-EVIDENCE — Red evidence/breaking */
.frame { background: linear-gradient(160deg, #fff 0%, #fff1f2 45%, #fecdd3 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #be123c 0%, #f43f5e 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%) !important; }
.sg-star polygon { fill: #be123c !important; }
.img-title, .evidence-title { color: #1c0612 !important; }
.img-sub, .evidence-sub { color: rgba(28,6,18,.55) !important; }
.img-tag, .evidence-tag { color: #be123c !important; }
.img-card { background: rgba(255,255,255,.8) !important; border-color: rgba(190,18,60,.2) !important; }
.img-chrome { background: rgba(15,23,42,.85) !important; }
.left-accent { background: linear-gradient(180deg, #be123c, rgba(190,18,60,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #be123c, #f43f5e, #f97316, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(255,241,242,.95) 40%, #fecdd3 100%) !important; }
.ch-name { color: rgba(28,6,18,.4) !important; }
'@

"img-witness.html" = @'
/* IMG-WITNESS — Amber witness/documentary */
.frame { background: linear-gradient(160deg, #fff 0%, #fffbeb 45%, #fef3c7 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #b45309 0%, #d97706 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%) !important; }
.sg-star polygon { fill: #b45309 !important; }
.img-title, .witness-title { color: #1c1407 !important; }
.img-sub, .witness-sub { color: rgba(28,20,7,.55) !important; }
.img-tag, .witness-tag { color: #b45309 !important; }
.img-card { background: rgba(255,255,255,.8) !important; border-color: rgba(180,83,9,.2) !important; }
.img-chrome { background: rgba(15,23,42,.85) !important; }
.left-accent { background: linear-gradient(180deg, #b45309, rgba(180,83,9,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #b45309, #d97706, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(255,251,235,.95) 40%, #fef3c7 100%) !important; }
.ch-name { color: rgba(28,20,7,.4) !important; }
'@

"img-anchor.html" = @'
/* IMG-ANCHOR — Teal news desk */
.frame { background: linear-gradient(160deg, #fff 0%, #f0fdfa 45%, #ccfbf1 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #0f766e 0%, #14b8a6 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%) !important; }
.sg-star polygon { fill: #0f766e !important; }
.img-title, .anchor-title { color: #022c22 !important; }
.img-sub, .anchor-sub { color: rgba(2,44,34,.55) !important; }
.img-tag, .anchor-tag { color: #0f766e !important; }
.img-card { background: rgba(255,255,255,.8) !important; border-color: rgba(15,118,110,.2) !important; }
.img-chrome { background: rgba(2,44,34,.85) !important; }
.left-accent { background: linear-gradient(180deg, #0f766e, rgba(15,118,110,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #0f766e, #14b8a6, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(240,253,250,.95) 40%, #ccfbf1 100%) !important; }
.ch-name { color: rgba(2,44,34,.4) !important; }
'@

"headline.html" = @'
/* HEADLINE — Breaking red-orange */
.frame { background: linear-gradient(160deg, #fff 0%, #fff7ed 45%, #ffedd5 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #c2410c 0%, #ea580c 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f97316 60%, #fb923c 100%) !important; }
.sg-star polygon { fill: #c2410c !important; }
.hl-headline, .headline, .big-title { color: #1c0a00 !important; }
.hl-sub, .subhead { color: rgba(28,10,0,.55) !important; }
.hl-tag, .eyebrow { color: #c2410c !important; }
.badge { background: rgba(255,255,255,.8) !important; border-color: rgba(194,65,12,.4) !important; }
.badge-text { color: #c2410c !important; }
.left-accent { background: linear-gradient(180deg, #c2410c, rgba(194,65,12,.1) 100%) !important; }
.bottom-bar, .bot-bar { background: linear-gradient(90deg, #c2410c, #ea580c, #f97316, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(255,247,237,.95) 40%, #ffedd5 100%) !important; }
.ch-name, .channel-name { color: rgba(28,10,0,.4) !important; }
.zone-bot, .zone-bottom {
  background: linear-gradient(0deg, rgba(255,237,213,.98) 0%, rgba(255,247,237,.85) 50%, transparent 100%) !important;
}
.bg {
  background:
    radial-gradient(ellipse 80% 50% at 70% 0%, rgba(234,88,12,.1) 0%, transparent 55%),
    transparent !important;
}
'@

"list.html" = @'
/* LIST — Teal feature bullets */
.frame { background: linear-gradient(160deg, #fff 0%, #f0fdfa 45%, #ccfbf1 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #0891b2 0%, #22d3ee 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%) !important; }
.sg-star polygon { fill: #0891b2 !important; }
.list-title, .fl-title { color: #082f49 !important; }
.list-sub, .fl-sub { color: rgba(8,47,73,.55) !important; }
.list-tag, .fl-tag { color: #0891b2 !important; }
.list-item, .fl-item { color: #0f172a !important; }
.list-num, .fl-num { color: #0891b2 !important; border-color: rgba(8,145,178,.3) !important; background: rgba(8,145,178,.08) !important; }
.list-dot, .fl-dot { background: #0891b2 !important; }
.left-accent { background: linear-gradient(180deg, #0891b2, rgba(8,145,178,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #0891b2, #22d3ee, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(240,253,250,.95) 40%, #ccfbf1 100%) !important; }
.ch-name { color: rgba(8,47,73,.4) !important; }
'@

"close.html" = @'
/* CLOSE/OUTRO — Purple CTA gradient */
.frame { background: linear-gradient(160deg, #fff 0%, #faf5ff 45%, #f3e8ff 100%) !important; }
.sg-diag-blue { background: linear-gradient(135deg, #6d28d9 0%, #a855f7 60%, transparent 100%) !important; }
.sg-diag-gold { background: linear-gradient(135deg, transparent 0%, #f59e0b 60%, #fcd34d 100%) !important; }
.sg-star polygon { fill: #6d28d9 !important; }
.outro-title, .out-title, .close-title { color: #2e1065 !important; }
.outro-sub, .out-sub { color: rgba(46,16,101,.55) !important; }
.outro-tag, .out-tag { color: #6d28d9 !important; }
.out-channel { color: rgba(46,16,101,.6) !important; }
.cta-btn, .out-cta { background: linear-gradient(135deg, #6d28d9, #a855f7) !important; color: #fff !important; }
.left-accent { background: linear-gradient(180deg, #6d28d9, rgba(109,40,217,.1) 100%) !important; }
.bottom-bar { background: linear-gradient(90deg, #6d28d9, #a855f7, #f59e0b) !important; }
.subtitle-zone { background: linear-gradient(180deg, transparent, rgba(250,245,255,.95) 40%, #f3e8ff 100%) !important; }
.ch-name { color: rgba(46,16,101,.4) !important; }
.gradient-outro-purple {
  background: linear-gradient(160deg, #faf5ff 0%, #f3e8ff 100%) !important;
}
'@
}

# Also add universal text fixes for all templates
$universalTextFix = @'

/* UNIVERSAL: remaining white text → dark */
.headline, .big-title, .section-title, .bc-title { color: #0f172a !important; }
.subhead, .body-text, .bc-body { color: rgba(15,23,42,.6) !important; }
.eyebrow { color: inherit !important; }
.zone-top { background: rgba(255,255,255,.5) !important; backdrop-filter: blur(8px) !important; border-bottom-color: rgba(0,0,0,.06) !important; }
.zone-bot { background: linear-gradient(0deg, rgba(219,234,254,.98) 0%, rgba(239,246,255,.85) 50%, transparent 100%) !important; }
.bg { background: transparent !important; }
'@

$count = 0
foreach ($fname in $fixes.Keys) {
    $path = "$dir\$fname"
    if (-not (Test-Path $path)) { Write-Host "SKIP (not found): $fname"; continue }
    $c = [System.IO.File]::ReadAllText($path)
    # Append before last </style>
    $injection = $universalTextFix + "`n" + $fixes[$fname]
    $c = $c -replace '(?s)(</style>\s*</head>)', "$injection`n`$1"
    [System.IO.File]::WriteAllText($path, $c)
    Write-Host "DONE: $fname"
    $count++
}

Write-Host "`nTotal: $count templates updated"
