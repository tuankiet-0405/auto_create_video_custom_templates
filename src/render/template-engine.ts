import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import * as cheerio from "cheerio";
import type { TemplateDataType } from "./script-schema.js";

export function renderSceneWithCheerio(
  tplDir: string,
  td: any,
  screenshot: string | null,
  startSec?: number
): string | null {
  // Determine filename
  let filename = td.template;
  if (filename === 'outro') filename = 'close';
  if (filename === 'hook-stat') filename = 'hook-stat-punch';
  if (filename === 'comparison') filename = 'comparison-v2';

  const filepath = join(tplDir, `${filename}.html`);
  if (!existsSync(filepath)) {
    return null; // Let the caller fallback
  }

  const html = readFileSync(filepath, "utf8");
  const $ = cheerio.load(html);

  // Helper for bold/italic formatting
  const formatText = (text: string) => escapeHtml(text).replace(/\*(.*?)\*/g, "<em>$1</em>").replace(/\n/g, "<br>");
  const formatBold = (text: string) => escapeHtml(text).replace(/\*(.*?)\*/g, "<strong>$1</strong>").replace(/\n/g, "<br>");
  const plainText = (text: string) => String(text ?? "").replace(/\*(.*?)\*/g, "$1").replace(/\s+/g, " ").trim();
  const needsCompactHookHeadline = (text: string) => {
    const plain = plainText(text);
    const longestWord = plain.split(/\s+/).reduce((max, word) => Math.max(max, word.length), 0);
    return plain.length > 24 || longestWord > 10 || String(text).split(/\n/).length > 2;
  };

  switch (td.template) {
    case "hook-cinematic":
      if (td.eyebrow) $('.eyebrow').text(td.eyebrow);
      $('.headline').html(formatBold(td.headline));
      if (needsCompactHookHeadline(td.headline)) $('.headline').addClass('headline-fit');
      if (td.subhead) $('.subhead').text(td.subhead);
      if (td.badgeLabel) $('.badge-text').text(td.badgeLabel);
      if (td.channelName) $('.channel-name').text(td.channelName);
      if (td.tickerText) $('.ticker-scroll').text(td.tickerText);
      break;

    case "hook-stat":
    case "hook-stat-punch":
      if (td.catIcon) $('.cat-icon').text(td.catIcon);
      $('.cat-label').text(td.catLabel);
      if (td.ctxLabel) $('.ctx-label').text(td.ctxLabel);
      $('.stat-val').text(td.statValue);
      if (td.statSup) $('.stat-sup').text(td.statSup);
      $('.stat-unit').text(td.statUnit);
      $('.headline').html(formatBold(td.headline));
      if (td.sourceText) $('.source-text').text(td.sourceText);
      if (td.channelName) $('.channel-name').text(td.channelName);
      break;

    case "hook-question":
      if (td.tagIcon) $('.tag-icon').text(td.tagIcon);
      $('.tag-label').text(td.tagLabel);
      if (td.questionLabel) $('.question-label').text(td.questionLabel);
      $('.question-text').html(formatBold(td.questionText));
      if (td.hintText) $('.hint-text').text(td.hintText);
      if (td.channelName) $('.channel-name').text(td.channelName);
      break;

    case "list":
      $('.tag').text(td.tag);
      $('.title').html(formatBold(td.title));
      if (td.items) {
          const itemsHtml = td.items.map((it: any, i: number) => `
            <div class="list-item">
              <div class="li-num">${i + 1}</div>
              <div class="li-text">${escapeHtml(it)}</div>
            </div>
          `).join("");
          $('.items').html(itemsHtml);
      }
      if (td.source) $('.source').text(td.source);
      break;

    case "video-showcase-b2":
      $('.vs-tag').text(td.tag);
      $('.vs-title').html(formatBold(td.title));
      if (td.caption) $('.vs-caption').text(td.caption);
      if (td.sourceUrl) $('.source-badge').html(`<div class="src-dot"></div>${escapeHtml(td.sourceUrl)}`);
      if (td.duration) $('.duration-badge').text(td.duration);
      if (td.videoFile && $('.mock-screen').length > 0) {
          const videoStart = startSec ? startSec.toFixed(2) : "0";
          $('.mock-screen').replaceWith(`<video id="showcase-video" src="${td.videoFile}" data-start="${videoStart}" data-volume="0" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; border-radius:32px; z-index:0;" autoplay loop muted playsinline></video>`);
          $('.play-ring').remove();
          $('.video-label').remove();
      }
      break;

    case "terminal":
      $('.term-tag').text(td.tag);
      $('.term-headline').html(formatBold(td.headline));
      if (td.sub) $('.term-sub').text(td.sub);
      if (td.callout) $('.term-callout').text(td.callout);
      if (td.lines) {
          const linesHtml = td.lines.map((l: any) => {
              if (l.type === "cmd") return `<div class="tline"><span class="tline-prompt">$_</span><span class="tline-cmd">${escapeHtml(l.text)}</span></div>`;
              if (l.type === "blank") return `<div class="tline-blank"></div>`;
              return `<div class="tline tline-out ${l.type.replace('out-', '')}">${escapeHtml(l.text)}</div>`;
          }).join("");
          $('.term-body').html(linesHtml);
      }
      break;

    case "story":
      $('.tag').text(td.tag);
      $('.title').html(formatBold(td.headline));
      $('.body-text').text(td.body);
      if (td.source) $('.source').text(td.source);
      break;

    case "spotlight":
      if (td.eyebrow) $('.eyebrow').text(td.eyebrow);
      $('.sp-title').html(formatBold(td.headline));
      $('.sp-body').html(formatBold(td.body));
      if (td.chips) {
          const tagsHtml = td.chips.map((c: any) => `<span class="sp-tag">${escapeHtml(c)}</span>`).join("");
          $('.tag-row').html(tagsHtml);
      }
      break;

    case "callout":
      $('.ct-tag').text(td.tag || "");
      $('.statement').html(formatText(td.statement));
      break;

    case "quote":
      if (td.eyebrow) $('.eyebrow').text(td.eyebrow);
      $('.quote-text').html(escapeHtml(td.quote));
      // quote.html has <div class="attr-name"> and <div class="attr-role">
      if ($('.attr-name').length) $('.attr-name').text(td.author);
      if ($('.attr-role').length) $('.attr-role').text((td.role || "") + (td.context ? ` · ${td.context}` : ""));
      break;

    case "headline":
      $('.alert-label').text(td.tag);
      $('.headline').html(escapeHtml(td.title));
      $('.ticker').text(td.source || "");
      if (td.facts && td.facts.length > 0) {
        const factsHtml = td.facts.map((f: any) => `
          <div class="fact">
            <div class="fact-label">${escapeHtml(f.label)}</div>
            <div class="fact-value">${escapeHtml(f.value)}</div>
          </div>
        `).join("");
        $('.facts').html(factsHtml);
      }
      break;

    case "tech-release":
      $('.pkg-name').text(td.packageName);
      $('.version-num').text(td.version);
      if (td.versionName) $('.version-name').text(td.versionName);
      if (td.releaseDate) $('.release-date').text(td.releaseDate);
      
      const itemsHtml = td.items.map((item: any) => `
        <div class="cl-item">
          <span class="cl-badge ${item.type}">${escapeHtml(item.type)}</span>
          <div class="cl-text">${formatText(item.text)}</div>
        </div>
      `).join("");
      $('.cl-items').html(itemsHtml);
      break;

    case "tech-repo":
      $('.repo-headline').text(td.repoName);
      if (td.desc) $('.repo-desc').text(td.desc);
      const starForkWrap = $('.repo-desc').next();
      if (starForkWrap.length) {
          starForkWrap.html(`
            <span style="color:#1d4ed8;">★ ${td.stars} stars</span>
            <span style="color:#f59e0b;">⑂ ${td.forks} forks</span>
          `);
      }
      break;

    case "tech-benchmark":
      $('.bench-tag').text(td.tag);
      $('.bench-headline').html(formatText(td.headline));
      $('.bench-meta').text(td.metric);
      if ($('.chart-title').length) {
        const metricText = plainText(td.metric);
        const chartTitle = td.chartTitle || (/100/.test(metricText) ? "Thang điểm 100 (cao hơn = tốt hơn)" : metricText);
        $('.chart-title').text(chartTitle);
      }
      
      const chartRowsHtml = td.items.map((item: any) => {
        const colorMap: Record<string, string> = { green: "#22c55e", indigo: "#6366f1", amber: "#f59e0b", cyan: "#06b6d4", red: "#ef4444" };
        const color = colorMap[item.color || "indigo"];
        return `
          <div class="chart-row">
            <div class="chart-label">${escapeHtml(item.label)}</div>
            <div class="bar-track">
              <div class="bar-fill ${item.winner ? 'winner' : ''}" style="width:${item.value}%; background:${color};">
                <span>${escapeHtml(item.displayValue)}</span>
              </div>
            </div>
            ${item.winner ? '<span class="winner-label">🏆</span>' : ''}
          </div>
        `;
      }).join("");
      $('.chart-rows').html(chartRowsHtml);
      if (!screenshot) {
         if ($('.bc-title').length) $('.bc-title').text(plainText(td.headline));
         if ($('.url-text').length) {
           let fallbackUrl = "benchmark.local";
           if (td.screenshotUrl) {
             try {
               fallbackUrl = new URL(td.screenshotUrl).hostname;
             } catch {
               fallbackUrl = plainText(td.screenshotUrl);
             }
           }
           $('.url-text').text(fallbackUrl);
         }
      }
      break;

    case "tech-model":
      $('.model-org').text(td.org);
      $('.model-name').text(td.modelName);
      $('.model-tagline').text(td.tagline);
      const chipsHtml = td.chips.map((c: any) => `<span class="model-chip chip-ctx">${escapeHtml(c)}</span>`).join("");
      $('.model-chips').html(chipsHtml);
      
      const scoresHtml = td.scores.map((s: any) => `
        <div class="eval-box">
          <div class="eval-bench">${escapeHtml(s.bench)}</div>
          <div class="eval-score ${s.isTop ? 'top' : ''}">${escapeHtml(s.score)}</div>
          <div class="eval-sub">${escapeHtml(s.context || "")} ${s.isTop ? '<span class="eval-rank">#1</span>' : ''}</div>
        </div>
      `).join("");
      $('.eval-grid').html(scoresHtml);
      break;

    case "comparison": {
      // Headline area
      if (td.eyebrow) $('.cmp-eyebrow').text(td.eyebrow);
      $('.cmp-title').text(td.headline);
      // Fallback for old .cmp-main-headline selector (backward compat)
      $('.cmp-main-headline').text(td.headline);

      // Helper: render spec rows HTML
      const renderSpecs = (specs: { name: string; score: number }[] | undefined, fillClass: string): string => {
        if (!specs || specs.length === 0) return '';
        return specs.map(s => `
          <div class="spec-row">
            <span class="spec-name">${escapeHtml(s.name)}</span>
            <div class="spec-track"><div class="spec-fill ${fillClass}" style="width:${Math.round(s.score * 10)}%"></div></div>
            <span class="spec-num">${s.score.toFixed(1)}</span>
          </div>`).join('');
      };

      // Auto-calculate total score if not provided
      const autoScore = (specs: { name: string; score: number }[] | undefined, provided: number | undefined): string => {
        if (provided !== undefined) return provided.toFixed(1);
        if (!specs || specs.length === 0) return '--';
        return (specs.reduce((sum, s) => sum + s.score, 0) / specs.length).toFixed(1);
      };

      // Left card (card-a / side-cyan)
      $('.card-a .cmp-product-name').html(td.left.label.replace(/\s+/g, '<br>'));
      $('.card-a .cmp-product-price').text(td.left.value);
      if (td.left.specs) $('.card-a .cmp-specs').html(renderSpecs(td.left.specs, 'fill-a'));
      $('.card-a .score-val').text(autoScore(td.left.specs, td.left.totalScore));
      // Fallback: old selectors
      $('.side-cyan .cmp-label-v2').text(td.left.label);
      $('.side-cyan .cmp-value-v2').text(td.left.value);

      // Right card (card-b / side-amber)
      $('.card-b .cmp-product-name').html(td.right.label.replace(/\s+/g, '<br>'));
      $('.card-b .cmp-product-price').text(td.right.value);
      if (td.right.specs) $('.card-b .cmp-specs').html(renderSpecs(td.right.specs, 'fill-b'));
      $('.card-b .score-val').text(autoScore(td.right.specs, td.right.totalScore));
      // Fallback: old selectors
      $('.side-amber .cmp-label-v2').text(td.right.label);
      $('.side-amber .cmp-value-v2').text(td.right.value);

      // Winner state
      if (td.right.winner) {
        $('.card-b, .side-amber').addClass('is-winner');
        if (!$('.winner-crown').length) {
          $('.card-b').prepend('<div class="winner-crown">\u{1F451} WINNER</div>');
        }
        if (!$('.side-amber .winner-label').length) {
          $('.side-amber').prepend('<div class="winner-label">WINNER</div>');
        }
      } else {
        $('.card-b, .side-amber').removeClass('is-winner');
        $('.winner-crown, .side-amber .winner-label').remove();
      }
      break;
    }

    case "steps":
      $('.steps-tag').text(td.tag);
      $('.steps-title').html(formatBold(td.title));
      if (td.steps) {
        const activeIndex = td.activeStep !== undefined ? td.activeStep : td.steps.length - 1;
        
        // Update badge count
        $('.step-count-badge').text(`${td.steps.length} BƯỚC`);
        
        // Update progress frac
        $('.prog-frac').text(`Bước ${activeIndex + 1} / ${td.steps.length}`);
        
        // Update progress fill
        $('.progress-bar .progress-fill').css('width', `${((activeIndex + 1) / td.steps.length) * 100}%`);
        
        // Render step items
        const stepsHtml = td.steps.map((s: any, i: number) => {
          const isActive = i === activeIndex ? " active" : "";
          const badgeHtml = s.badge ? `<span class="step-tag-inline">${escapeHtml(s.badge)}</span>` : "";
          const descHtml = s.desc ? `<div class="step-desc">${escapeHtml(s.desc)}</div>` : "";
          return `
            <div class="step-item${isActive}">
              <div class="step-num-col">
                <div class="step-num">${i + 1}</div>
              </div>
              <div class="step-body">
                <div class="step-action">${escapeHtml(s.action)}</div>
                ${descHtml}
                ${badgeHtml}
              </div>
            </div>
          `;
        }).join("");
        $('.steps-list').html(stepsHtml);
      }
      break;

    case "verdict":
      if (td.icon) $('.verdict-stamp').text(td.icon);
      $('.verdict-word').text(td.title);
      $('.verdict-sub').text(td.verdictLabel);
      
      const reasonsHtml = td.points.map((p: any, i: number) => `
        <div class="reason-item">
          <div class="r-num">${i + 1}</div>
          <div class="r-text">${formatBold(p)}</div>
        </div>
      `).join("");
      $('.reasons').html(reasonsHtml);
      break;

    case "narration":
      $('.narr-tag').text(td.tag);
      $('.narr-text').text(td.text);
      if (td.highlight) {
          if ($('.narr-highlight').length) {
              $('.narr-highlight').text(td.highlight);
          } else {
              $('.narr-text').after(`<div class="narr-highlight" style="margin-top:30px; padding-left:20px; border-left:4px solid #1d4ed8; font-style:italic;">${escapeHtml(td.highlight)}</div>`);
          }
      } else {
          $('.narr-highlight').remove();
      }
      if (td.source) {
          $('.narr-source').text(`Nguồn: ${td.source}`);
      }
      break;

    case "timeline":
      $('.eyebrow').text(td.tag);
      $('.tl-title').html(escapeHtml(td.title).replace(/\s+/g, "<br>"));
      const tlHtml = td.events.map((ev: any, i: number) => `
        <div class="tl-item ${i === 1 ? 'active' : ''}">
          <div class="tl-left"><div class="tl-dot">📍</div></div>
          <div class="tl-right">
            <div class="tl-year">${escapeHtml(ev.date)}</div>
            <div class="tl-event">${escapeHtml(ev.event)}</div>
            <div class="tl-desc">${escapeHtml(ev.subtext || "")}</div>
          </div>
        </div>
      `).join("");
      $('.timeline').html(tlHtml);
      break;

    case "close":
    case "outro":
      // maps to close.html
      // In close.html, the structure is slightly different from the old composer string
      if ($('.cta-primary').length) {
          $('.cta-primary').text(td.channelName);
      }
      if (td.ctaTop && $('.thanks-big').length) {
          $('.thanks-big').html(escapeHtml(td.ctaTop));
      }
      if (td.tagline && $('.thanks-small').length) {
          $('.thanks-small').text(td.tagline);
      }
      break;








    case "img-evidence":
      $('.tag').text(td.tag);
      $('.headline').html(formatText(td.headline));
      if (td.caption) $('.caption-text').text(td.caption);
      if (td.stats && $('.stats').length) {
         $('.stats').html(td.stats.map((s: any) => `<div class="stat-pill"><span>${escapeHtml(s.value)}</span> ${escapeHtml(s.label)}</div>`).join(""));
      }
      if (td.body) $('.body-text').text(td.body);
      break;

    case "img-anchor":
      $('.tag').text(td.tag);
      $('.headline').html(formatText(td.headline));
      if (td.chips && $('.chips').length) {
          $('.chips').html(td.chips.map((c: any) => `<div class="chip">${escapeHtml(c)}</div>`).join(""));
      }
      if (td.citation) {
          $('.url-text').text(td.citation.domain);
          $('.cit-title').text(td.citation.title || td.headline);
          $('.cit-domain').text(td.citation.domain);
      }
      break;

    case "img-witness":
      $('.eyebrow').text(td.eyebrow);
      $('.headline').html(formatText(td.headline));
      if (td.body) $('.body-text').text(td.body);
      break;

    // ... for anything else, just return null so it falls back!
    default:
      // We no longer fallback in html-composer, we should return null and let it crash to enforce inheritance
      return null;
  }

  // Inject Screenshot (Common logic)
  if (screenshot) {
      // Find where the screenshot should go
      if ($('.img-screenshot').length > 0) {
          $('.img-screenshot').html(`<img src="${screenshot}" style="width:100%; height:100%; object-fit:cover;">`);
      } else if ($('.img-card').length > 0) {
          $('.img-card').html(`<img src="${screenshot}" style="width:100%; height:100%; object-fit:cover;">`);
      } else if ($('.img-bg').length > 0) {
          $('.img-bg').html(`<img src="${screenshot}" style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; z-index:0;">`);
      }
  }

  // Remove legacy subtitle divs to prevent conflicts with new dynamic subtitle injection
  $('.subtitle-zone, .subtitle-demo, .subtitle-bar, .sub-zone, .sub-demo').remove();

  return $('.frame').html() || null;
}

function escapeHtml(val: any): string {
  if (val === undefined || val === null) return "";
  const s = String(val);
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
