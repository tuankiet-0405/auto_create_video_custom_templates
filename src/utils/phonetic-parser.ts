export interface PhoneticMapping {
  phoneticWords: string[];
  displayWord: string;
}

export interface PhoneticParseResult {
  ttsText: string;
  cleanText: string;
  mappings: PhoneticMapping[];
}

/**
 * Parses custom phonetic syntax [Display|Phonetic] from voiceText.
 * Example: "Hello [OpenAI|ô pen ây ai] world"
 * Returns ttsText: "Hello ô pen ây ai world"
 * Returns cleanText: "Hello OpenAI world"
 * Returns mappings: [{ phoneticWords: ["ô", "pen", "ây", "ai"], displayWord: "OpenAI" }]
 */
export function parsePhoneticMappings(text: string): PhoneticParseResult {
  if (!text) return { ttsText: "", cleanText: "", mappings: [] };

  const mappings: PhoneticMapping[] = [];
  
  // Match [Display|Phonetic] where Phonetic can contain spaces
  const regex = /\[([^|\]]+)\|([^\]]+)\]/g;
  
  let ttsText = text;
  let cleanText = text;

  // We must process iteratively to build mappings.
  // Actually, string.replace can do it elegantly.
  ttsText = ttsText.replace(regex, (match, display, phonetic) => {
    // Normalize phonetic string into lower-cased array of words
    const words = phonetic
      .toLowerCase()
      .replace(/[.,!?]/g, "") // remove basic punctuation
      .trim()
      .split(/\s+/)
      .filter((w: string) => w.length > 0);
      
    if (words.length > 0) {
      mappings.push({
        displayWord: display.trim(),
        phoneticWords: words,
      });
    }
    
    return phonetic.trim();
  });

  cleanText = cleanText.replace(regex, "$1");

  return {
    ttsText,
    cleanText,
    mappings,
  };
}
