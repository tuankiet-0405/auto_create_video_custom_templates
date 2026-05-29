import { describe, it, expect } from "vitest";
import { parsePhoneticMappings } from "./phonetic-parser.js";

describe("parsePhoneticMappings", () => {
  it("should extract ttsText, cleanText and mappings", () => {
    const text = "Hôm nay [OpenAI|ô pen ây ai] và [ChatGPT|chát giê pê tê] ra mắt.";
    const result = parsePhoneticMappings(text);

    expect(result.ttsText).toBe("Hôm nay ô pen ây ai và chát giê pê tê ra mắt.");
    expect(result.cleanText).toBe("Hôm nay OpenAI và ChatGPT ra mắt.");
    
    expect(result.mappings).toHaveLength(2);
    expect(result.mappings[0].displayWord).toBe("OpenAI");
    expect(result.mappings[0].phoneticWords).toEqual(["ô", "pen", "ây", "ai"]);

    expect(result.mappings[1].displayWord).toBe("ChatGPT");
    expect(result.mappings[1].phoneticWords).toEqual(["chát", "giê", "pê", "tê"]);
  });

  it("should handle punctuation in phonetic text", () => {
    const text = "[Apple|áp pồ!]";
    const result = parsePhoneticMappings(text);
    expect(result.ttsText).toBe("áp pồ!");
    expect(result.cleanText).toBe("Apple");
    expect(result.mappings[0].phoneticWords).toEqual(["áp", "pồ"]);
  });

  it("should handle no tags", () => {
    const text = "Không có gì thay đổi";
    const result = parsePhoneticMappings(text);
    expect(result.ttsText).toBe(text);
    expect(result.cleanText).toBe(text);
    expect(result.mappings).toHaveLength(0);
  });
});
