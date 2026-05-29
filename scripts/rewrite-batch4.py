"""Rewrite tech-repo, img-evidence, img-witness, img-anchor, video-showcase."""
import re

FILE = "src/render/html-composer.ts"

with open(FILE, "r", encoding="utf-8") as f:
    src = f.read()


def replace_fn(src: str, fn_name: str, new_body: str) -> tuple[str, bool]:
    pat = re.compile(
        rf"(function {fn_name}\(td: Extract<TemplateDataType,.*?(?=\n// ))",
        re.DOTALL,
    )
    m = pat.search(src)
    if not m:
        print(f"  NOT FOUND: {fn_name}")
        return src, False
    src = src[: m.start()] + new_body + src[m.end() :]
    print(f"  OK: {fn_name}")
    return src, True


# ─── 1. TECH-REPO ─────────────────────────────────────────────────────────────
TECH_REPO = r'''function renderTechRepoInner(td: Extract<TemplateDataType, { template: "tech-repo" }>): string {
  const langColor = td.languageColor ?? "#888";
  const repoUrl = `github.com/${escapeHtml(td.repoOwner)}/${escapeHtml(td.repoName)}`;
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="tag-pill"><div class="tag-dot"></div><span class="tag-text">Open Source</span></div>
</div>
<div class="repo-header">
  <div class="repo-path"><span class="repo-owner">${escapeHtml(td.repoOwner)}</span><span class="sep">/</span><span class="repo-name">${escapeHtml(td.repoName)}</span></div>
  <div class="repo-headline">${escapeHtml(td.headline)}</div>
  ${td.desc ? `<div class="repo-desc">${escapeHtml(td.desc)}</div>` : ""}
</div>
<div class="stats-row">
  <div class="stat-box"><div class="stat-icon">⭐</div><div class="stat-val">${escapeHtml(td.stars)}</div><div class="stat-lbl">Stars</div></div>
  <div class="stat-box"><div class="stat-icon">🍴</div><div class="stat-val">${escapeHtml(td.forks)}</div><div class="stat-lbl">Forks</div></div>
  <div class="stat-box"><div class="stat-icon">💻</div><div class="stat-val">${escapeHtml(td.language)}</div><div class="stat-lbl">Language</div></div>
</div>
<div class="img-card">
  <div class="img-chrome">
    <div class="dot dot-r"></div><div class="dot dot-y"></div><div class="dot dot-g"></div>
    <div class="url-bar"><span class="url-lock">🔒</span><span class="url-text">${repoUrl}</span></div>
  </div>
  <div class="gh-content">
    <div class="gh-repo-bar"><span>📁</span><span class="gh-repo-full">${escapeHtml(td.repoOwner)} / ${escapeHtml(td.repoName)}</span><div class="gh-star-btn">⭐ Star · ${escapeHtml(td.stars)}</div></div>
    <div class="gh-body"><div class="gh-line f"></div><div class="gh-line w80"></div>
      <div class="gh-meta">
        <div class="gh-meta-item"><div class="gh-lang-dot" style="background:${escapeHtml(langColor)}"></div>${escapeHtml(td.language)}</div>
        <div class="gh-meta-item">⭐ ${escapeHtml(td.stars)}</div>
        <div class="gh-meta-item">🍴 ${escapeHtml(td.forks)}</div>
      </div>
    </div>
  </div>
</div>
<div class="lang-bar-wrap">
  <div class="lang-bar"><div class="lang-seg" style="width:100%;background:${escapeHtml(langColor)}"></div></div>
  <div class="lang-legend"><span class="lang-dot" style="background:${escapeHtml(langColor)}"></span><span class="lang-name">${escapeHtml(td.language)}</span></div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 2. IMG-EVIDENCE ──────────────────────────────────────────────────────────
IMG_EVIDENCE = r'''function renderImgEvidenceInner(td: Extract<TemplateDataType, { template: "img-evidence" }>): string {
  const displayDomain = td.screenshotUrl
    ? (() => { try { return new URL(td.screenshotUrl!).hostname; } catch { return ""; } })()
    : "";
  const statsHtml = (td as any).stats
    ? ((td as any).stats as Array<{value: string; label: string}>).map(s =>
        `<div class="stat-pill"><span>${escapeHtml(s.value)}</span>${escapeHtml(s.label)}</div>`
      ).join("")
    : "";
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="img-card">
  <div class="img-chrome">
    <div class="dot-r"></div><div class="dot-y"></div><div class="dot-g"></div>
    <div class="url-bar"><span class="url-text">${escapeHtml(displayDomain)}</span></div>
  </div>
  <div class="img-screenshot">
    <div class="sim-headline">${escapeHtml(td.headline)}</div>
    <div class="sim-gap"></div>
    <div class="sim-line w-full"></div><div class="sim-line w-90"></div>
    <div class="sim-line w-full"></div><div class="sim-line w-75"></div>
    <div class="sim-gap"></div>
    <div class="sim-img-block"><span class="sim-img-label">📷 Ảnh minh họa</span></div>
    <div class="sim-gap"></div>
    <div class="sim-line w-full"></div><div class="sim-line w-60"></div>
  </div>
</div>
<div class="img-caption"><span class="caption-icon">🔗</span><span class="caption-text">Nguồn: ${escapeHtml(displayDomain)}</span></div>
<div class="content">
  <div class="tag">${escapeHtml(td.tag)}</div>
  <div class="headline">${escapeHtml(td.headline)}</div>
  ${statsHtml ? `<div class="stats">${statsHtml}</div>` : `<div class="stats"><div class="stat-pill"><span>${escapeHtml(td.statValue)}</span>${escapeHtml(td.statUnit)}</div></div>`}
  ${td.body ? `<div class="body-text">${escapeHtml(td.body)}</div>` : ""}
</div>
<div class="subtitle-demo"><div class="sub-pill"></div></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 3. IMG-WITNESS ───────────────────────────────────────────────────────────
IMG_WITNESS = r'''function renderImgWitnessInner(td: Extract<TemplateDataType, { template: "img-witness" }>): string {
  const displayDomain = td.screenshotUrl
    ? (() => { try { return new URL(td.screenshotUrl!).hostname; } catch { return ""; } })()
    : "";
  return `
<div class="img-bg">
  <div class="sim-domain">${escapeHtml(displayDomain)}</div>
  <div class="sim-big-headline">${escapeHtml(td.headline)}</div>
  <div class="sim-divider"></div>
  <div class="sim-img-area"><span>📷 Ảnh minh họa</span></div>
  <div class="sim-para">
    <div class="sim-line full"></div><div class="sim-line w90"></div>
    <div class="sim-line full"></div><div class="sim-line w80"></div>
  </div>
</div>
<div class="overlay-gradient"></div>
<div class="overlay-amber"></div>
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="channel"><img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet"><span class="ch-dot"></span></div>
<div class="source-badge"><div class="source-dot"></div><span class="source-text">TRỰC TIẾP · ${escapeHtml(displayDomain)}</span></div>
<div class="content">
  <div class="eyebrow">${escapeHtml(td.eyebrow)}</div>
  <div class="headline">${escapeHtml(td.headline)}</div>
  <div class="divider"></div>
  ${td.body ? `<div class="body-text">${escapeHtml(td.body)}</div>` : ""}
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 4. IMG-ANCHOR ────────────────────────────────────────────────────────────
IMG_ANCHOR = r'''function renderImgAnchorInner(td: Extract<TemplateDataType, { template: "img-anchor" }>): string {
  const displayDomain = td.screenshotUrl
    ? (() => { try { return new URL(td.screenshotUrl!).hostname; } catch { return ""; } })()
    : "";
  const chipsHtml = td.chips.map(c => `<div class="chip">${escapeHtml(c)}</div>`).join("");
  return `
<div class="grain"></div>
<div class="sg-diag-blue"></div>
<div class="sg-diag-gold"></div>
<svg class="sg-star" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"><polygon points="50,5 61,35 95,35 68,57 79,91 50,70 21,91 32,57 5,35 39,35" fill="#1d4ed8"/></svg>
<div class="sg-grid"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="live-badge"><div class="live-dot"></div><span class="live-text">Trực tiếp</span></div>
</div>
<div class="text-block">
  <div class="tag">${escapeHtml(td.tag)}</div>
  <div class="headline">${escapeHtml(td.headline)}</div>
  <div class="chips">${chipsHtml}</div>
</div>
<div class="img-card">
  <div class="img-chrome">
    <div class="dot dot-r"></div><div class="dot dot-y"></div><div class="dot dot-g"></div>
    <div class="url-bar"><span class="url-lock">🔒</span><span class="url-text">${escapeHtml(displayDomain)}</span></div>
  </div>
  <div class="img-screenshot">
    <div class="ss-navbar"><span class="ss-logo">${escapeHtml(displayDomain)}</span></div>
    <div class="ss-content"><div class="ss-headline">${escapeHtml(td.headline)}</div></div>
  </div>
</div>
<div class="subtitle-zone"></div>
<div class="bottom-bar"></div>`.trim();
}'''

# ─── 5. VIDEO-SHOWCASE ────────────────────────────────────────────────────────
VIDEO_SHOWCASE = r'''function renderVideoShowcaseInner(td: Extract<TemplateDataType, { template: "video-showcase" }>): string {
  const tag       = escapeHtml(td.tag);
  const title     = escapeHtml(td.title);
  const caption   = td.caption   ? escapeHtml(td.caption)   : "";
  const sourceUrl = td.sourceUrl ? escapeHtml(td.sourceUrl) : "";
  const ctaLabel  = escapeHtml(td.ctaLabel ?? "Xem video đầy đủ tại");
  const duration  = td.duration  ? escapeHtml(td.duration)  : "0:30";
  const videoFile = escapeHtml(td.videoFile);
  return `
<div class="grain"></div>
<div class="top-bar">
  <img class="brand-logo" src="../assets/logo-saoviet.png" alt="Sao Viet">
  <div class="live-badge"><div class="live-dot"></div><span class="live-text">Video</span></div>
</div>
<div class="vs-header">
  <div class="vs-tag">${tag}</div>
  <div class="vs-title">${title}</div>
</div>
<div class="video-wrap">
  <div class="video-bg">
    <video src="${videoFile}" muted playsinline preload="auto" style="width:100%;height:100%;object-fit:cover;"></video>
    <div class="play-ring"><div class="play-icon"></div></div>
    <div class="video-label">Video thực tế</div>
    <div class="duration-badge">${duration}</div>
    ${sourceUrl ? `<div class="source-badge"><div class="src-dot"></div>${sourceUrl}</div>` : ""}
  </div>
</div>
<div class="vid-progress"><div class="vid-prog-fill"></div></div>
${caption ? `<div class="vs-caption"><div class="caption-text">${caption}</div></div>` : ""}
${sourceUrl ? `<div class="vs-cta"><span class="vs-cta-icon">▶️</span><div class="vs-cta-body"><div class="vs-cta-label">${ctaLabel}</div><div class="vs-cta-url">${sourceUrl}</div></div><div class="vs-cta-arrow">→</div></div>` : ""}`.trim();
}'''

# Apply all replacements
for fn_name, new_body in [
    ("renderTechRepoInner",      TECH_REPO),
    ("renderImgEvidenceInner",   IMG_EVIDENCE),
    ("renderImgWitnessInner",    IMG_WITNESS),
    ("renderImgAnchorInner",     IMG_ANCHOR),
    ("renderVideoShowcaseInner", VIDEO_SHOWCASE),
]:
    src, _ = replace_fn(src, fn_name, new_body)

with open(FILE, "w", encoding="utf-8") as f:
    f.write(src)

print("Done — batch 4 (5 functions) rewritten.")
