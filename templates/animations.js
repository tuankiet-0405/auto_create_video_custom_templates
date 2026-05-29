/**
 * SKY GLASS ANIMATION ENGINE v3
 * Unified, clean, and optimized for performance.
 */

window.__timelines = window.__timelines || {};
const mainTimeline = gsap.timeline({ paused: true });
window.__timelines["news-video"] = mainTimeline;

(function() {
  const stage = document.getElementById("stage");
  if (!stage) return;

  const scenes = stage.querySelectorAll(".scene");
  
  scenes.forEach(scene => {
    const start = parseFloat(scene.dataset.start);
    const duration = parseFloat(scene.dataset.duration);
    const layout = scene.dataset.layout;

    // Base visibility
    mainTimeline.set(scene, { display: "none" }, 0);
    mainTimeline.set(scene, { display: "block", opacity: 1 }, start);
    mainTimeline.set(scene, { display: "none", opacity: 0 }, start + duration);

    // Dispatch animation based on layout
    switch(layout) {
      case 'hook-cinematic': animateHookCinematic(scene, start); break;
      case 'steps': animateSteps(scene, start); break;
      case 'story': animateStory(scene, start); break;
      case 'terminal': animateTerminal(scene, start); break;
      case 'outro': animateOutro(scene, start); break;
      // Add more cases here
      default: animateDefault(scene, start);
    }
    
    // Animate subtitles globally for every scene
    animateSubtitles(scene, mainTimeline, start);
  });

  // ── ANIMATION HELPERS ─────────────────────────────────────────────────────

  function animateSubtitles(scene, tl, sceneStart) {
    const lines = scene.querySelectorAll(".sub-line");
    lines.forEach(line => {
      const lstart = parseFloat(line.dataset.lstart);
      const lend = parseFloat(line.dataset.lend);

      // Line visibility
      tl.set(line, { opacity: 0 }, 0);
      tl.set(line, { opacity: 1 }, sceneStart + lstart);
      tl.set(line, { opacity: 0 }, sceneStart + lend);

      // Word highlights
      const words = line.querySelectorAll(".word-wrap");
      words.forEach(word => {
        const wstart = parseFloat(word.dataset.wstart);
        const wend = parseFloat(word.dataset.wend);
        const hl = word.querySelector(".word-hl");
        
        if (hl) {
          tl.set(hl, { opacity: 0 }, 0);
          tl.set(hl, { opacity: 1 }, sceneStart + wstart);
          tl.set(hl, { opacity: 0 }, sceneStart + wend);
        }
      });
    });
  }

  function animateSteps(scene, start) {
    const items = scene.querySelectorAll(".step-item");
    items.forEach((item, i) => {
      mainTimeline.fromTo(item, { x: -30, opacity: 0 }, { x: 0, opacity: 1, duration: 0.5 }, start + 1 + i * 0.3);
    });
  }

  function animateStory(scene, start) {
    const card = scene.querySelector(".card");
    if (card) {
      mainTimeline.fromTo(card, { scale: 0.9, opacity: 0 }, { scale: 1, opacity: 1, duration: 1, ease: "power2.out" }, start + 0.5);
    }
  }

  function animateTerminal(scene, start) {
    const card = scene.querySelector(".card");
    if (card) {
      mainTimeline.fromTo(card, { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 0.8 }, start + 0.3);
    }
  }

  function animateTechRepo(scene, start) {
    const card = scene.querySelector(".card");
    if (card) {
      mainTimeline.fromTo(card, { x: -50, opacity: 0 }, { x: 0, opacity: 1, duration: 0.8 }, start + 0.4);
    }
  }

  function animateImgEvidence(scene, start) {
    const card = scene.querySelector(".card");
    if (card) {
      mainTimeline.fromTo(card, { scale: 1.1, opacity: 0 }, { scale: 1, opacity: 1, duration: 1.2, ease: "power2.out" }, start + 0.3);
    }
  }

  function animateDefault(scene, start) {
    const card = scene.querySelector(".card");
    if (card) {
      mainTimeline.fromTo(card, 
        { y: 100, opacity: 0, scale: 0.9 }, 
        { y: 0, opacity: 1, scale: 1, duration: 1, ease: "power3.out" }, 
        start + 0.2
      );
    }
  }

  function animateHookCinematic(scene, start) {
    const headline = scene.querySelector(".headline");
    const topBar = scene.querySelector(".top-bar");
    
    if (topBar) {
      mainTimeline.fromTo(topBar, { y: -160 }, { y: 0, duration: 0.8, ease: "power2.out" }, start);
    }
    if (headline) {
      mainTimeline.fromTo(headline, { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 1, ease: "back.out(1.7)" }, start + 0.5);
    }
  }

  function animateOutro(scene, start) {
    const brand = scene.querySelector(".brand-big");
    if (brand) {
      mainTimeline.fromTo(brand, { scale: 0.5, opacity: 0 }, { scale: 1, opacity: 1, duration: 1.2, ease: "elastic.out(1, 0.5)" }, start + 0.3);
    }
  }

  // (More specific animations will be added as we rebuild html-composer.ts)

})();
