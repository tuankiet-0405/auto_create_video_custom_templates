import { launch } from "puppeteer";
import { mkdir } from "node:fs/promises";
import { dirname } from "node:path";
import { log } from "../utils/logger.js";

export interface ScreenshotResult {
  success: boolean;
  path?: string;
  reason?: string;
}

/**
 * Known article content selectors per domain.
 * When matched, Puppeteer screenshots ONLY the article element (no navbar/ads).
 * Falls back to full-page clip if selector not found.
 *
 * To add a new domain: inspect the page, find the wrapper element
 * around the article body, add its CSS selector here.
 */
const ARTICLE_SELECTORS: Record<string, string> = {
  // ── Vietnamese news sites ─────────────────────────────────────
  "vnexpress.net":     "article.fck_detail",
  "tuoitre.vn":        ".detail-cmain",
  "thanhnien.vn":      ".detail__cmain",
  "dantri.com.vn":     ".singular-content",
  "zingnews.vn":       ".the-article-body",
  "vietnamnet.vn":     ".ArticleContent",
  "baodautu.vn":       ".detail-content",
  "laodong.vn":        ".article-content-detail",
  "nhandan.vn":        ".detail__content",
  "nguoiduatin.vn":    ".detail-content",
  "tienphong.vn":      ".article__body",
  "soha.vn":           ".detail-content",
  "cafef.vn":          ".detail-content",
  // ── International news ────────────────────────────────────────
  "theguardian.com":   "article#maincontent",
  "bbc.com":           "article[data-component='text-block']",
  "reuters.com":       ".article-body__content",
  // ── GitHub & code hosting ─────────────────────────────────────
  "github.com":        "#readme .markdown-body",   // README only (no nav/file tree)
  // ── AI / ML platforms ─────────────────────────────────────────
  "huggingface.co":    ".prose",                   // Model card / README
  // ── Package registries ────────────────────────────────────────
  "npmjs.com":         "#readme",                  // npm package README
  "pypi.org":          ".project-description",     // PyPI package description
  // ── Research / papers ─────────────────────────────────────────
  "arxiv.org":         "#abs",                     // Paper abstract + metadata
  // ── Tech blogs ────────────────────────────────────────────────
  "dev.to":            "#article-body",
  "medium.com":        "article",
  "producthunt.com":   ".discussion-body",
};

/** Extract hostname without www. prefix */
function getHostname(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return "";
  }
}

/**
 * Takes a screenshot of a webpage URL using Puppeteer.
 * Saves as JPEG to outPath. Creates parent directories if needed.
 *
 * Strategy (best → fallback):
 *   1. Domain-specific article selector → screenshot ONLY the article body
 *      (clean, no navbar/ads — highest quality for video templates)
 *   2. Full-page clip 1440×900 → if selector not found or unknown domain
 *
 * Graceful: always resolves (never throws). Returns success=false on any error.
 */
export async function takeScreenshot(
  url: string,
  outPath: string,
): Promise<ScreenshotResult> {
  // Early validation — avoid launching a full browser for invalid URLs
  if (!url || !url.startsWith("http")) {
    return { success: false, reason: `invalid URL (must start with http): "${url}"` };
  }

  let browser;
  try {
    await mkdir(dirname(outPath), { recursive: true });

    browser = await launch({
      headless: true,
      args: [
        "--no-sandbox",
        "--disable-setuid-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--lang=vi-VN",
      ],
    });

    const page = await browser.newPage();
    await page.setViewport({ width: 1440, height: 900 });

    // Block heavy resources for faster load, but keep CSS and images
    await page.setRequestInterception(true);
    page.on("request", (req) => {
      const type = req.resourceType();
      if (type === "media" || type === "font") {
        req.abort();
      } else {
        req.continue();
      }
    });

    log.info(`  Screenshot: loading ${url}`);
    const response = await page.goto(url, {
      waitUntil: "networkidle2",
      timeout: 25000,
    });

    // ── Hard HTTP error (4xx / 5xx) ──────────────────────────────────
    const httpStatus = response?.status() ?? 200;
    if (httpStatus >= 400) {
      log.warn(`  Screenshot: HTTP ${httpStatus} from ${url} → skip`);
      return { success: false, reason: `HTTP ${httpStatus}` };
    }

    // ── Soft-404 detection (page returns 200 but shows error page) ──
    // Catches: HuggingFace 404, GitHub 404, custom error pages, etc.
    const pageTitle = await page.title().catch(() => "");
    const soft404 = /(404|not found|page not found|sorry.*can.*find|error 404)/i.test(pageTitle);
    if (soft404) {
      log.warn(`  Screenshot: soft-404 detected (title="${pageTitle}") → skip`);
      return { success: false, reason: `soft-404: title="${pageTitle}"` };
    }

    // Extra wait for lazy-loaded hero images (common on Vietnamese news sites)
    await new Promise((r) => setTimeout(r, 2500));

    // Hide cookie banners / popups
    await page.evaluate(() => {
      const selectors = [
        "[class*='cookie']", "[class*='Cookie']",
        "[class*='consent']", "[class*='Consent']",
        "[class*='gdpr']", "[class*='GDPR']",
        "[class*='popup']", "[class*='overlay']",
        "[id*='cookie']", "[id*='consent']",
      ];
      selectors.forEach((sel) => {
        document.querySelectorAll(sel).forEach((el) => {
          (el as HTMLElement).style.display = "none";
        });
      });
    }).catch(() => { /* ignore eval errors */ });

    // Strategy 1: domain-specific article selector (clean, no navbar/ads)
    const hostname = getHostname(url);
    const articleSelector = ARTICLE_SELECTORS[hostname];
    if (articleSelector) {
      const element = await page.$(articleSelector);
      if (element) {
        await element.screenshot({
          path: outPath as `${string}.jpg`,
          type: "jpeg",
          quality: 90,   // higher quality for element-level shots
        });
        log.info(`  Screenshot [selector: ${articleSelector}] saved: ${outPath}`);
        return { success: true, path: outPath };
      }
      log.warn(`  Selector "${articleSelector}" not found on ${hostname} — falling back to full-page clip`);
    }

    // Strategy 2: full-page clip fallback
    await page.screenshot({
      path: outPath as `${string}.jpg`,
      type: "jpeg",
      quality: 85,
      clip: { x: 0, y: 0, width: 1440, height: 900 },
    });

    log.info(`  Screenshot [full-page clip] saved: ${outPath}`);
    return { success: true, path: outPath };
  } catch (e: any) {
    const msg = String(e?.message ?? e);
    log.warn(`  Screenshot failed: ${msg}`);
    return { success: false, reason: msg };
  } finally {
    await browser?.close().catch(() => { /* ignore close errors */ });
  }
}

