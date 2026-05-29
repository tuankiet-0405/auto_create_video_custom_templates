import type { WordTiming } from "../assets/srt/srt-parser.js";

/**
 * Render dynamic subtitle HTML for a single scene.
 *
 * Strategy: HyperFrames renders by seeking the GSAP timeline — `tl.call()` and
 * CSS class changes do NOT work. Instead we use a **dual-layer** approach:
 *
 *  1. Base layer (`.word`): white text, always visible during its line's window.
 *  2. Highlight layer (`.word-hl`): cyan text, positioned exactly on top of base,
 *     starts at opacity:0. GSAP sets opacity:1 when the word is active, back to 0 after.
 *
 * Words are grouped into lines of ~MAX_WORDS_PER_LINE. Each line fades in/out
 * as a group so the viewer only sees one subtitle line at a time.
 *
 * All animations use only HyperFrames-safe props: opacity, scale, y.
 */

const MAX_WORDS_PER_LINE = 7; // fallback if no blockIdx
const MAX_WORDS_PER_DISPLAY = 10; // ≈ 2 visual lines per display chunk

function escapeHtml(s: string): string {
  return s
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

export interface SubtitleLine {
  words: WordTiming[];
  startSec: number;
  endSec: number;
}

/**
 * Group words into display lines by sentence boundary (blockIdx),
 * then split each sentence into chunks of MAX_WORDS_PER_DISPLAY (≈2 visual lines).
 * Each chunk is shown sequentially within the sentence's time window.
 */
function groupIntoLines(words: WordTiming[]): SubtitleLine[] {
  // Sentence-boundary grouping (requires blockIdx from srt-parser)
  if (words.length > 0 && words[0].blockIdx !== undefined) {
    const sentenceGroups = new Map<number, WordTiming[]>();
    for (const w of words) {
      if (!sentenceGroups.has(w.blockIdx)) sentenceGroups.set(w.blockIdx, []);
      sentenceGroups.get(w.blockIdx)!.push(w);
    }

    const lines: SubtitleLine[] = [];
    for (const [, sentenceWords] of Array.from(sentenceGroups.entries()).sort(([a], [b]) => a - b)) {
      // Split sentence into display chunks of MAX_WORDS_PER_DISPLAY
      for (let i = 0; i < sentenceWords.length; i += MAX_WORDS_PER_DISPLAY) {
        const chunk = sentenceWords.slice(i, i + MAX_WORDS_PER_DISPLAY);
        lines.push({
          words: chunk,
          startSec: chunk[0].startSec,
          endSec: chunk[chunk.length - 1].endSec,
        });
      }
    }
    return lines;
  }

  // Fallback: fixed word count per line
  const lines: SubtitleLine[] = [];
  for (let i = 0; i < words.length; i += MAX_WORDS_PER_LINE) {
    const lineWords = words.slice(i, i + MAX_WORDS_PER_LINE);
    lines.push({
      words: lineWords,
      startSec: lineWords[0].startSec,
      endSec: lineWords[lineWords.length - 1].endSec,
    });
  }
  return lines;
}

export function renderDynamicSubtitle(words: WordTiming[]): string {
  if (!words || words.length === 0) return "";

  const lines = groupIntoLines(words);

  const linesHtml = lines.map((line, li) => {
    const wordsHtml = line.words.map((w, wi) => {
      const id = `sub-${li}-${wi}`;
      const escaped = escapeHtml(w.word);
      // Use data-wstart/data-wend (not data-start/data-end) to avoid HyperFrames clip detection
      return `<span class="word-wrap" id="${id}" data-wstart="${w.startSec.toFixed(3)}" data-wend="${w.endSec.toFixed(3)}"><span class="word-base">${escaped}</span><span class="word-hl">${escaped}</span></span>`;
    }).join(" ");

    return `<div class="sub-line" id="sub-line-${li}" data-lstart="${line.startSec.toFixed(3)}" data-lend="${line.endSec.toFixed(3)}">${wordsHtml}</div>`;
  }).join("\n  ");

  return `
<div class="dynamic-subtitle">
  ${linesHtml}
</div>`;
}
