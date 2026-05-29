import { describe, it, expect } from "vitest";
import { readFileSync } from "node:fs";
import { composeHtml } from "./html-composer.js";
import { renderSceneWithCheerio } from "./template-engine.js";
import type { Script } from "./script-schema.js";

describe("composeHtml", () => {
  it("produces deterministic HTML for sample script with image", () => {
    const script = JSON.parse(readFileSync("tests/fixtures/sample-script-with-image.json", "utf8")) as Script;
    const sceneAudio = [
      { id: "hook",   durationSec: 3.2 },
      { id: "body-1", durationSec: 11.5 },
      { id: "body-2", durationSec: 10.8 },
      { id: "body-3", durationSec: 12.1 },
      { id: "outro",  durationSec: 3.4 },
    ];
    const html = composeHtml({
      script,
      sceneAudio,
      gapSec: 0.3,
      bgImageRelPath: "images/bg.jpg",
      audioRelPath: "voice.mp3",
      screenshotMap: new Map(),
      sourceDomain: "example.com"
    });

    // ── HyperFrames structural requirements ──────────────────
    expect(html).toContain('id="stage"');
    expect(html).toContain('data-composition-id="news-video"');
    expect(html).toContain('data-width="1080"');
    expect(html).toContain('data-height="1920"');
    expect(html).toContain('data-start="0"');           // root composition timing
    expect(html).toContain('id="voice"');               // audio element discoverable by hyperframes
    expect(html).toContain('class="scene clip"');       // clip class required for hyperframes visibility
    expect(html).toContain('window.__timelines');       // timeline registry (inlined JS)

    // ── Persistent brand shell ────────────────────────────────
    expect(html).toContain('class="brand-shell-handle"');
    expect(html).toContain('class="brand-shell-keyword"');
    expect(html).toContain('id="grain-overlay"');
    
    // Brand Top Bar
    expect(html).toContain('class="brand-logo"');

    // hook-cinematic: check Sky Glass template classes
    expect(html).toContain('class="headline"');
    expect(html).toContain('class="eyebrow"');
    expect(html).toContain("iPhone 17");                // headline content

    // ── Body templates ─────────────────────────────────────────
    // body-1: hook-stat-punch
    expect(html).toContain('data-layout="hook-stat-punch"');
    expect(html).toContain('class="stat-num"');
    expect(html).toContain("200");

    // body-2: list
    expect(html).toContain('data-layout="list"');
    expect(html).toContain('class="list-item"');
    expect(html).toContain('class="title"');
    expect(html).toContain("Nâng cấp lớn");

    // body-3: callout
    expect(html).toContain('data-layout="callout"');
    expect(html).toContain('class="statement"');

    // ── Outro scene ────────────────────────────────────────────
    expect(html).toContain('data-layout="close"');
    expect(html).toContain('class="thanks-block"');

    // Audio src
    expect(html).toContain('src="voice.mp3"');
    expect(html).toMatch(/data-duration="[\d.]+"/);

    // Google Fonts present
    expect(html).toContain("fonts.googleapis.com");
  });

  it("falls back to default params when optional fields missing", () => {
    const script = JSON.parse(readFileSync("tests/fixtures/sample-script-with-image.json", "utf8")) as Script;
    const sceneAudio = script.scenes.map((s) => ({ id: s.id, durationSec: 5 }));
    const html = composeHtml({
      script,
      sceneAudio,
      gapSec: 0.3,
      bgImageRelPath: null,
      audioRelPath: "voice.mp3",
      screenshotMap: new Map(),
      sourceDomain: "test.com"
    });
    expect(html).toContain('class="scene clip"');
    expect(html).toContain('src="voice.mp3"');
  });

  it("keeps long hook and tech benchmark layouts inside their template chrome", () => {
    const hookHtml = renderSceneWithCheerio("templates", {
      template: "hook-cinematic",
      eyebrow: "BREAKING",
      headline: "OPENAI BRINGS CODEX\nTO SMARTPHONES!",
      subhead: "AI coding on mobile",
      badgeLabel: "BREAKING",
      channelName: "Sao Viet",
      tickerText: "OpenAI updates Codex."
    }, null);

    expect(hookHtml).toContain("headline-fit");

    const benchmarkHtml = renderSceneWithCheerio("templates", {
      template: "tech-benchmark",
      tag: "BENCHMARK",
      headline: "Mobile vs desktop workflow",
      metric: "Convenience score out of 100",
      items: [
        { label: "Remote log review", value: 95, displayValue: "95/100", winner: true, color: "green" },
        { label: "Approve pull requests", value: 90, displayValue: "90/100", winner: true, color: "indigo" },
        { label: "Write code manually", value: 30, displayValue: "30/100", color: "red" }
      ]
    }, null);

    expect(benchmarkHtml).toContain('class="img-chrome"');
    expect(benchmarkHtml).toContain("benchmark.local");
    expect(benchmarkHtml).toContain("100");
    expect(benchmarkHtml).toContain("Mobile vs desktop workflow");
  });
});
