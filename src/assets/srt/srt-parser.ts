import parser from "srt-parser-2";
import { readFileSync, existsSync } from "node:fs";
import type { PhoneticMapping } from "../../utils/phonetic-parser.js";

export interface WordTiming {
  word: string;
  startSec: number;
  endSec: number;
  blockIdx: number;  // which SRT block/sentence this word belongs to
}

export interface SceneTiming {
  sceneId: string;
  words: WordTiming[];
}

/**
 * Parses an SRT file and interpolates word-level timings if the SRT only contains sentences.
 */
export function parseSrtToWords(srtPath: string, sceneOffsetSec: number): WordTiming[] {
  if (!existsSync(srtPath)) return [];
  
  const content = readFileSync(srtPath, "utf-8");
  const p = new parser();
  const blocks = p.fromSrt(content);
  
  const words: WordTiming[] = [];
  
  for (let blockIndex = 0; blockIndex < blocks.length; blockIndex++) {
    const block = blocks[blockIndex];
    const text = block.text.replace(/\n/g, " ").trim();
    if (!text) continue;
    
    // Convert timestamp to seconds
    const startSec = block.startSeconds + sceneOffsetSec;
    const endSec = block.endSeconds + sceneOffsetSec;
    const duration = endSec - startSec;
    
    // Split into words
    const tokens = text.split(/\s+/).filter(Boolean);
    if (tokens.length === 0) continue;
    
    // Interpolate equally (LucyLab gives sentence-level blocks usually)
    const timePerWord = duration / tokens.length;
    
    let currentStart = startSec;
    for (const token of tokens) {
      words.push({
        word: token,
        startSec: currentStart,
        endSec: currentStart + timePerWord,
        blockIdx: blockIndex,
      });
      currentStart += timePerWord;
    }
  }
  
  return words;
}

function cleanWord(w: string) {
  return w.toLowerCase().replace(/[.,!?]/g, "");
}

/**
 * Iterates through word timings, merging sequences that match phonetic mapping.
 * E.g., ['ô', 'pen', 'ây', 'ai'] -> 'OpenAI'
 */
export function applyPhoneticMappings(words: WordTiming[], mappings: PhoneticMapping[]): WordTiming[] {
  if (!mappings || mappings.length === 0) return words;

  const result: WordTiming[] = [];
  let i = 0;

  while (i < words.length) {
    let matched = false;

    for (const mapping of mappings) {
      const phoneticCount = mapping.phoneticWords.length;
      if (i + phoneticCount <= words.length) {
        let sequenceMatch = true;
        for (let j = 0; j < phoneticCount; j++) {
          const srtWord = cleanWord(words[i + j].word);
          const expectedWord = cleanWord(mapping.phoneticWords[j]);
          if (srtWord !== expectedWord) {
            sequenceMatch = false;
            break;
          }
        }

        if (sequenceMatch) {
          const firstWord = words[i];
          const lastWord = words[i + phoneticCount - 1];
          result.push({
            word: mapping.displayWord,
            startSec: firstWord.startSec,
            endSec: lastWord.endSec,
            blockIdx: firstWord.blockIdx,
          });
          i += phoneticCount;
          matched = true;
          break;
        }
      }
    }

    if (!matched) {
      result.push(words[i]);
      i++;
    }
  }

  return result;
}
