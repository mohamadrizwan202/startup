/* PureFyul demo story: a ~27 second video built from this shop's own items.
 *
 * Drawn on a <canvas> in the browser (no video file to make or store), in the
 * style of the hand-made demo videos: a protein quiz, the answer, the item's
 * nutrition card on a phone, an add-on changing the numbers, and an end card.
 * "Download as video" records the same canvas with MediaRecorder (MP4 where the
 * browser supports it, otherwise WebM). Uses window.PF_DEMO from the page.
 *
 * Sound: every scene has a spoken line, shown as captions and read aloud by the
 * device's own voice once the viewer taps "Tap for sound" (browsers don't allow
 * sound before a tap). Soft background music is generated with Web Audio (no
 * licensed track) at a moderate volume, and is included in the downloaded video.
 */
(function () {
  "use strict";
  var canvas = document.getElementById("story-canvas");
  var data = window.PF_DEMO;
  if (!canvas || !data || !canvas.getContext) return;
  var meta = {};
  try { meta = JSON.parse(document.getElementById("story-data").textContent || "{}"); } catch (e) { meta = {}; }

  var ctx = canvas.getContext("2d");
  var W = 1280, H = 720;
  var C = { cream: "#F6F1E7", ink: "#0B1310", hot: "#FF6B3D", peach: "#FDECE6", brown: "#8A2A0F",
            line: "#E6DECF", muted: "#5C5A52", white: "#FFFFFF", soft: "#CFC8BA" };
  var SANS = '"PF Sans", Arial, sans-serif', SERIF = '"PF Serif", Georgia, serif';
  var KEYS = ["calories", "protein", "carbs", "fat", "fiber", "sugar", "sodium"];
  var business = meta.business || "your shop";

  // ------------------------------------------------------------ the numbers
  function totals(ings) {
    var t = {}; KEYS.forEach(function (k) { t[k] = 0; });
    ings.forEach(function (ing) {
      var f = data.facts[ing.key]; if (!f) return;
      KEYS.forEach(function (k) { t[k] += f.per100[k] * ing.grams / 100; });
    });
    return t;
  }
  var items = (data.items || []).map(function (it) { return { item: it, t: totals(it.ingredients) }; })
    .filter(function (x) { return x.t.calories > 0; });
  if (!items.length) { canvas.parentNode.parentNode.hidden = true; return; }
  items.sort(function (a, b) { return b.t.protein - a.t.protein; });
  var A = items[0], B = items.length > 1 ? items[items.length - 1] : null;
  if (B && Math.round(B.t.protein) === Math.round(A.t.protein)) B = items.length > 2 ? items[1] : null;

  var inA = {}; A.item.ingredients.forEach(function (i) { inA[i.key] = true; });
  var addKey = null, addGrams = 20;
  (data.addOns || []).forEach(function (k) {
    var f = data.facts[k]; if (!f || inA[k]) return;
    if (!addKey || f.per100.protein > data.facts[addKey].per100.protein) addKey = k;
  });
  var after = addKey ? totals(A.item.ingredients.concat([{ key: addKey, grams: addGrams }])) : null;
  var addName = addKey ? data.facts[addKey].name : "";

  // ------------------------------------------------------------ timeline (ms)
  function grams(n) { return Math.round(n); }
  var shortBiz = business.length > 28 ? business.split(/\s+(?:and|&)\s+/i)[0] : business;
  var scenes = [];
  if (B) {
    scenes.push({ d: 5500, draw: quiz,
                  say: "Quick quiz for " + shortBiz + ". Which has more protein?" });
    scenes.push({ d: 5500, draw: answer,
                  say: A.item.name + ": " + grams(A.t.protein) + " grams, versus " + grams(B.t.protein) + " for the " + B.item.name + "." });
  }
  scenes.push({ d: 6000, draw: phoneScene,
                say: "Calories, protein and labels for every item on your menu." });
  if (after) scenes.push({ d: 5500, draw: addScene,
                           say: "Add " + addName.toLowerCase() + ", and the numbers update live." });
  scenes.push({ d: 5000, draw: endCard, say: "Your whole menu, with live nutrition. By PureFyul." });
  var TOTAL = scenes.reduce(function (s, x) { return s + x.d; }, 0);
  var FADE = 380;

  // ------------------------------------------------------------ helpers
  function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function ease(x) { x = clamp(x, 0, 1); return 1 - Math.pow(1 - x, 3); }
  function seg(t, start, dur) { return ease((t - start) / dur); }
  function lerp(a, b, p) { return a + (b - a) * p; }
  function g(n) { return (Math.round(n * 10) / 10).toFixed(1).replace(/\.0$/, ".0"); }
  function font(size, weight, serif) { return (serif ? "italic 400 " : (weight || 400) + " ") + size + "px " + (serif ? SERIF : SANS); }
  function spacing(px) { if ("letterSpacing" in ctx) ctx.letterSpacing = px + "px"; }
  function text(s, x, y, size, opt) {
    opt = opt || {};
    ctx.font = font(size, opt.weight, opt.serif);
    ctx.fillStyle = opt.color || C.ink;
    ctx.textAlign = opt.align || "left";
    ctx.textBaseline = "alphabetic";
    spacing(opt.spacing || 0);
    ctx.fillText(s, x, y);
    spacing(0);
  }
  function lines(s, maxW, size, opt) {
    opt = opt || {}; ctx.font = font(size, opt.weight, opt.serif); spacing(opt.spacing || 0);
    var words = String(s).split(/\s+/), out = [], cur = "";
    words.forEach(function (w) {
      var test = cur ? cur + " " + w : w;
      if (ctx.measureText(test).width > maxW && cur) { out.push(cur); cur = w; } else { cur = test; }
    });
    if (cur) out.push(cur);
    spacing(0);
    if (opt.max && out.length > opt.max) { out = out.slice(0, opt.max); out[out.length - 1] += "…"; }
    return out;
  }
  function para(s, x, y, maxW, size, lh, opt) {
    var ls = lines(s, maxW, size, opt);
    ls.forEach(function (l, i) { text(l, x, y + i * lh, size, opt); });
    return y + ls.length * lh;
  }
  function rr(x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }
  function box(x, y, w, h, r, fill, stroke, lw) {
    rr(x, y, w, h, r);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 2; ctx.stroke(); }
  }
  function bg(color) { ctx.fillStyle = color; ctx.fillRect(0, 0, W, H); }
  function upper(s) { return String(s).toUpperCase(); }
  function fade(p, fn) { ctx.save(); ctx.globalAlpha *= clamp(p, 0, 1); fn(); ctx.restore(); }

  // ------------------------------------------------------------ scenes
  function quiz(t) {
    bg(C.cream);
    text(upper("Quick quiz · " + business), W / 2, 118, 17, { weight: 700, color: C.brown, align: "center", spacing: 2 });
    text("Which one has more protein?", W / 2, 196, 62, { serif: true, align: "center" });
    [A, B].forEach(function (x, i) {
      var p = seg(t, 300 + i * 350, 700), cx = i === 0 ? 250 : 710, cy = 270 + (1 - p) * 40;
      fade(p, function () {
      box(cx, cy, 320, 280, 26, C.white, C.line, 2);
      text(upper(x.item.kind), cx + 160, cy + 110, 14, { weight: 700, color: C.brown, align: "center", spacing: 1.6 });
      var ls = lines(x.item.name, 260, 32, { weight: 700, max: 2 });
      ls.forEach(function (l, k) { text(l, cx + 160, cy + 158 + k * 40, 32, { weight: 700, align: "center" }); });
      ctx.beginPath(); ctx.arc(cx + 296, cy + 24, 26, 0, Math.PI * 2); ctx.fillStyle = C.hot; ctx.fill();
      text("?", cx + 296, cy + 35, 30, { weight: 700, color: C.white, align: "center" });
      });
    });
    fade(seg(t, 900, 500), function () {
      ctx.beginPath(); ctx.arc(W / 2 + 10, 410, 30, 0, Math.PI * 2); ctx.fillStyle = C.ink; ctx.fill();
      text("vs", W / 2 + 10, 419, 22, { weight: 700, color: C.white, align: "center" });
    });
    box(230, 590, 820, 8, 4, C.line);
    box(230, 590, 820 * clamp((t - 600) / 4200, 0, 1), 8, 4, C.hot);
  }

  function answer(t) {
    bg(C.cream);
    text("THE ANSWER", 120, 150, 17, { weight: 700, color: C.brown, spacing: 2 });
    var y = para("\u201C" + A.item.name + " is fuel.\u201D", 120, 228, 1040, 64, 72, { serif: true, max: 2 });
    var max = Math.max(A.t.protein, B.t.protein, 1);
    [A, B].forEach(function (x, i) {
      var top = y + 70 + i * 110, p = seg(t, 600 + i * 250, 1300);
      text(x.item.name, 120, top, 26, { weight: 600 });
      text(g(x.t.protein * p) + " g protein", 1160, top, 26, { weight: 700, align: "right", color: i === 0 ? C.brown : C.muted });
      box(120, top + 22, 1040, 18, 9, C.line);
      box(120, top + 22, Math.max(18, 1040 * (x.t.protein / max) * p), 18, 9, i === 0 ? C.hot : "#B9A8C9");
    });
    text("Per serving, from our estimates of a typical portion.", 120, H - 118, 18, { color: C.muted });
  }

  function phone(t, startY, values, highlightAdd) {
    var px = 770, pw = 400, slide = seg(t, 0, 900), py = startY + (1 - slide) * 420;
    box(px, py, pw, 760, 54, C.ink);
    box(px + 14, py + 14, pw - 28, 760, 42, C.cream);
    box(px + pw / 2 - 60, py + 26, 120, 26, 13, C.ink);
    text("5:31", px + 52, py + 46, 17, { weight: 700 });
    var cx = px + 34, cw = pw - 68, cy = py + 78;
    box(cx, cy, cw, 600, 24, C.white);
    var x = cx + 24, y = cy + 44;
    text(upper(A.item.kind), x, y, 13, { weight: 700, color: C.brown, spacing: 1.4 });
    y = para(A.item.name, x, y + 34, cw - 48, 28, 32, { weight: 700, max: 2 });
    if (A.item.note) y = para(A.item.note, x, y + 2, cw - 48, 14, 19, { color: C.muted, max: 2 });
    text(String(Math.round(values.calories)), x, y + 66, 60, { weight: 700 });
    ctx.font = font(60, 700); var kw = ctx.measureText(String(Math.round(values.calories))).width;
    text("kcal", x + kw + 10, y + 66, 18, { color: C.muted });
    var my = y + 92, mw = (cw - 48 - 18) / 4;
    [["protein", "Protein"], ["carbs", "Carbs"], ["fat", "Fat"], ["fiber", "Fiber"]].forEach(function (m, i) {
      var bx = x + i * (mw + 6), hot = m[0] === "protein";
      box(bx, my, mw, 66, 12, C.cream, hot ? C.hot : null, hot ? (highlightAdd ? 3 : 2) : 0);
      text(g(values[m[0]]) + " g", bx + mw / 2, my + 32, 18, { weight: 700, align: "center" });
      text(m[1], bx + mw / 2, my + 53, 12, { color: C.muted, align: "center" });
    });
    text("Sugar " + Math.round(values.sugar) + " g \u00B7 Sodium " + Math.round(values.sodium) + " mg",
         x, my + 98, 14, { color: C.muted });
    var tags = [];
    if (values.protein >= 20) tags.push("High protein");
    if (values.fiber >= 6) tags.push("Good fiber");
    if (values.calories < 400) tags.push("Under 400 kcal");
    var tx = x;
    tags.slice(0, 3).forEach(function (tg) {
      ctx.font = font(13, 600); var w = ctx.measureText(tg).width + 22;
      if (tx + w > cx + cw - 16) return;  // only labels that fit the card
      box(tx, my + 116, w, 28, 14, C.peach);
      text(tg, tx + 11, my + 135, 13, { weight: 600, color: C.brown });
      tx += w + 8;
    });
    if (highlightAdd) {
      var ay = my + 166;
      fade(seg(t, 1500, 500), function () {
        box(x - 8, ay, cw - 32, 44, 10, C.peach);
        text("+ " + addName, x + 6, ay + 28, 16, { weight: 600 });
        text(addGrams + " g", x + cw - 56, ay + 28, 16, { weight: 700, align: "right", color: C.brown });
      });
    }
  }

  function phoneScene(t) {
    bg(C.cream);
    text("YOUR MENU, WORKED OUT", 110, 250, 17, { weight: 700, color: C.brown, spacing: 2 });
    para("\u201CCalories, protein and labels for " + A.item.name + ".\u201D", 110, 326, 560, 54, 62, { serif: true, max: 4 });
    text("Ready for the menu, the counter and a QR code.", 110, 560, 20, { color: C.muted });
    phone(t, 40, A.t, false);
  }

  function addScene(t) {
    bg(C.cream);
    text("MAKE IT THEIRS", 110, 250, 17, { weight: 700, color: C.brown, spacing: 2 });
    para("\u201CAdd " + addName.toLowerCase() + ". " + addGrams + " grams.\u201D", 110, 326, 560, 54, 62, { serif: true, max: 3 });
    text("Customers see the numbers change as they build it.", 110, 560, 20, { color: C.muted });
    var p = seg(t, 900, 1300), v = {};
    KEYS.forEach(function (k) { v[k] = lerp(A.t[k], after[k], p); });
    phone(1000 + t, 40, v, true);
  }

  function endCard(t) {
    bg(C.ink);
    fade(seg(t, 100, 900), function () {
    text("Prepared for " + business, W / 2, 150, 20, { color: C.soft, align: "center" });
    text("Your whole menu,", W / 2, 258, 76, { serif: true, color: C.white, align: "center" });
    text("with live nutrition.", W / 2, 342, 76, { serif: true, color: C.white, align: "center" });
    para("Calories, protein and goal labels for every item, on your menu, your counter and a QR code.",
         W / 2, 418, 760, 22, 32, { color: C.soft, align: "center" });
    text("PureFyul", W / 2 - 8, 556, 34, { weight: 800, color: C.white, align: "center" });
    ctx.font = font(34, 800); var lw = ctx.measureText("PureFyul").width;
    text(".", W / 2 - 8 + lw / 2 + 2, 556, 34, { weight: 800, color: C.hot });
    });
  }

  // ------------------------------------------------------------ captions + sound
  function caption(line, dark, left) {
    // Phone scenes: captions sit in the left column, clear of the phone.
    var cx = left ? 380 : W / 2, maxW = left ? 560 : 980;
    var ls = lines(line, maxW, 25, { weight: 600, max: 2 });
    var h = 22 + ls.length * 32, y = H - 32 - h;
    ctx.font = font(25, 600);
    var w = Math.min(maxW + 56, Math.max.apply(null, ls.map(function (l) { return ctx.measureText(l).width; })) + 56);
    box(cx - w / 2, y, w, h, 16, dark ? "rgba(255,255,255,.14)" : "rgba(11,19,16,.82)");
    ls.forEach(function (l, k) { text(l, cx, y + 36 + k * 32, 25, { weight: 600, color: C.white, align: "center" }); });
  }

  var soundOn = false, spokenScene = -1, audio = null, voice = null;
  function pickVoice() {
    if (!window.speechSynthesis) return null;
    var vs = speechSynthesis.getVoices().filter(function (v) { return /^en(-|_)?(US|GB)?/i.test(v.lang); });
    var liked = ["Samantha", "Google US English", "Microsoft Aria", "Microsoft Jenny", "Ava", "Allison", "Serena", "Google UK English Female"];
    for (var i = 0; i < liked.length; i++) {
      for (var j = 0; j < vs.length; j++) if (vs[j].name.indexOf(liked[i]) >= 0) return vs[j];
    }
    return vs[0] || null;
  }
  if (window.speechSynthesis) {
    voice = pickVoice();
    speechSynthesis.onvoiceschanged = function () { voice = pickVoice(); };
  }
  function speak(line) {
    if (!window.speechSynthesis || !line) return;
    speechSynthesis.cancel();
    var u = new SpeechSynthesisUtterance(line);
    if (voice) u.voice = voice;
    u.lang = (voice && voice.lang) || "en-US";
    u.rate = 1.1; u.pitch = 1; u.volume = 1;
    speechSynthesis.speak(u);
  }

  // Soft music, made in the browser: a slow chord pad and a gentle pluck.
  var MUSIC_LEVEL = 0.2;          // on the page: moderate, under the voice
  var MUSIC_LEVEL_FILE = 0.34;    // in the downloaded video (no voice track): a little fuller
  function musicStart(toStream) {
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    if (!audio) audio = { ctx: new AC() };
    var ac = audio.ctx;
    if (ac.state === "suspended") ac.resume();
    var master = ac.createGain(), lp = ac.createBiquadFilter();
    lp.type = "lowpass"; lp.frequency.value = 1800;
    master.connect(lp); lp.connect(ac.destination);
    var dest = null;
    if (toStream && ac.createMediaStreamDestination) { dest = ac.createMediaStreamDestination(); lp.connect(dest); }
    var now = ac.currentTime + 0.05, dur = TOTAL / 1000, end = now + dur;
    var level = toStream ? MUSIC_LEVEL_FILE : MUSIC_LEVEL;
    master.gain.setValueAtTime(0.0001, now);
    master.gain.exponentialRampToValueAtTime(level, now + 1.2);
    master.gain.setValueAtTime(level, end - 1.6);
    master.gain.exponentialRampToValueAtTime(0.0001, end);
    var chords = [[261.63, 329.63, 392.0, 493.88], [220.0, 261.63, 329.63, 392.0],
                  [174.61, 220.0, 261.63, 329.63], [196.0, 246.94, 293.66, 392.0]];
    var bar = 2.6, oscs = [];
    for (var t = now, c = 0; t < end; t += bar, c++) {
      var ch = chords[c % chords.length];
      ch.forEach(function (f, k) {   // pad
        var o = ac.createOscillator(), g = ac.createGain();
        o.type = k % 2 ? "triangle" : "sine"; o.frequency.value = f / (k === 0 ? 2 : 1);
        g.gain.setValueAtTime(0.0001, t);
        g.gain.linearRampToValueAtTime(0.18, t + 0.6);
        g.gain.linearRampToValueAtTime(0.0001, Math.min(t + bar + 0.3, end));
        o.connect(g); g.connect(master); o.start(t); o.stop(Math.min(t + bar + 0.35, end + 0.05)); oscs.push(o);
      });
      for (var n = 0; n < 8; n++) {     // pluck, eighth notes
        var nt = t + n * bar / 8; if (nt > end - 0.3) break;
        var po = ac.createOscillator(), pg = ac.createGain();
        po.type = "triangle"; po.frequency.value = ch[n % 4] * 2;
        pg.gain.setValueAtTime(0.0001, nt);
        pg.gain.linearRampToValueAtTime(0.09, nt + 0.01);
        pg.gain.exponentialRampToValueAtTime(0.0001, nt + 0.28);
        po.connect(pg); pg.connect(master); po.start(nt); po.stop(nt + 0.3); oscs.push(po);
      }
    }
    var stop = function () {
      try { master.gain.cancelScheduledValues(ac.currentTime); master.gain.setValueAtTime(0.0001, ac.currentTime); } catch (e) {}
      oscs.forEach(function (o) { try { o.stop(); } catch (e) {} });
    };
    return { stop: stop, stream: dest ? dest.stream : null, ctx: ac, dest: dest, start: now, master: master };
  }

  // ------------------------------------------------------------ recorded voice (owner's download only)
  // The device voice can't be recorded, so the download uses Kokoro, a free
  // open-source voice that runs in this browser. Loaded on the first click
  // (about 90 MB, then cached), never for people just watching the page.
  var KOKORO = null;
  var VOICE_SPEED = 1.12;
  function loadKokoro() {
    if (KOKORO) return KOKORO;
    var src = (document.getElementById("story-data").getAttribute("data-kokoro") || "");
    KOKORO = import(src).then(function (mod) {
      return mod.KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", { dtype: "q8", device: "wasm" });
    });
    KOKORO.catch(function () { KOKORO = null; });
    return KOKORO;
  }
  // One audio clip per scene line, sped up a little if a line would run past its scene.
  function voiceLines(tts, ac, onProgress) {
    var out = [], i = 0;
    function next() {
      if (i >= scenes.length) return Promise.resolve(out);
      var sc = scenes[i], room = sc.d / 1000 - 0.6, k = i;
      onProgress(k + 1, scenes.length);
      function make(speed) {
        return tts.generate(sc.say, { voice: "af_heart", speed: speed }).then(function (a) {
          var secs = a.audio.length / a.sampling_rate;
          if (secs > room && speed < 1.4) return make(Math.min(1.4, speed * secs / room + 0.02));
          var buf = ac.createBuffer(1, a.audio.length, a.sampling_rate);
          buf.copyToChannel(a.audio, 0);
          return buf;
        });
      }
      return make(VOICE_SPEED).then(function (buf) { out[k] = buf; i++; return next(); });
    }
    return next();
  }
  var music = null;
  function stopSound() {
    if (music) { music.stop(); music = null; }
    if (window.speechSynthesis) speechSynthesis.cancel();
  }

  // ------------------------------------------------------------ playback
  function render(t) {
    ctx.save(); ctx.globalAlpha = 1;
    var start = 0;
    for (var i = 0; i < scenes.length; i++) {
      var s = scenes[i], end = start + s.d;
      if (t < end || i === scenes.length - 1) {
        var local = t - start;
        s.draw(local);
        // dip through the background between scenes, so texts never overlap
        var edge = 1;
        if (i > 0) edge = Math.min(edge, local / FADE);
        if (i < scenes.length - 1) edge = Math.min(edge, (s.d - local) / FADE);
        if (edge < 1) fade(1 - edge, function () { bg(C.cream); });
        if (s.say && local > 250) fade(Math.min(1, edge * 1.6), function () {
          caption(s.say, s.draw === endCard, s.draw === phoneScene || s.draw === addScene);
        });
        if (soundOn && i !== spokenScene && !recording) { spokenScene = i; speak(s.say); }
        break;
      }
      start = end;
    }
    ctx.restore();
  }

  var playing = false, t0 = 0, onEnd = null, raf = 0;
  function frame(now) {
    var t = Math.min(now - t0, TOTAL);
    render(t);
    if (t < TOTAL) { raf = requestAnimationFrame(frame); return; }
    playing = false;
    if (onEnd) { var cb = onEnd; onEnd = null; cb(); }
  }
  function play(cb, opts) {
    cancelAnimationFrame(raf);
    stopSound(); spokenScene = -1;
    if (soundOn || (opts && opts.music)) music = musicStart(opts && opts.music);
    onEnd = cb || null; playing = true; t0 = performance.now();
    raf = requestAnimationFrame(frame);
    return music;
  }

  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var ready = (document.fonts && document.fonts.ready) ? document.fonts.ready : Promise.resolve();
  ready.then(function () {
    render(scenes.length > 2 ? scenes[0].d + scenes[1].d + 2500 : 2500); // a still frame until it plays
    if (reduce || !("IntersectionObserver" in window)) return;
    var seen = false;
    new IntersectionObserver(function (entries, obs) {
      if (!seen && entries[0].isIntersecting) { seen = true; obs.disconnect(); play(); }
    }, { threshold: 0.5 }).observe(canvas);
  });

  var boxEl = document.getElementById("story-box");
  function replay() { if (!recording) play(); }
  if (boxEl) {
    boxEl.addEventListener("click", replay);
    boxEl.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); replay(); } });
  }
  var again = document.getElementById("story-replay");
  if (again) again.addEventListener("click", replay);

  var soundBtn = document.getElementById("story-sound");
  function showSound() {
    if (!soundBtn) return;
    soundBtn.textContent = soundOn ? "\uD83D\uDD0A Sound on" : "\uD83D\uDD07 Tap for sound";
    soundBtn.setAttribute("aria-pressed", soundOn ? "true" : "false");
  }
  if (soundBtn) {
    showSound();
    soundBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      if (recording) return;
      soundOn = !soundOn; showSound();
      if (soundOn) play(); else stopSound();   // turning sound on starts it from the top
    });
  }

  // ------------------------------------------------------------ download as video
  var recording = false;
  var dl = document.getElementById("story-download"), status = document.getElementById("story-status");
  function pickType() {
    if (!window.MediaRecorder || !MediaRecorder.isTypeSupported) return "";
    // MP4 with AAC sound first: Instagram, Facebook and phones play it everywhere.
    var types = ["video/mp4;codecs=avc1.42E01E,mp4a.40.2", "video/mp4;codecs=avc1,mp4a.40.2",
                 "video/mp4;codecs=avc1.42E01E", "video/mp4", "video/webm;codecs=vp9,opus", "video/webm"];
    for (var i = 0; i < types.length; i++) if (MediaRecorder.isTypeSupported(types[i])) return types[i];
    return "";
  }
  if (dl) {
    var type = pickType();
    if (!type || !canvas.captureStream) {
      dl.disabled = true;
      if (status) status.textContent = "This browser can't record video. Try Chrome on a computer.";
    }
    dl.addEventListener("click", function () {
      if (recording || dl.disabled) return;
      recording = true; dl.disabled = true; stopSound();
      var AC = window.AudioContext || window.webkitAudioContext;
      if (AC && !audio) audio = { ctx: new AC() };
      var ac = audio && audio.ctx;
      if (ac && ac.state === "suspended") ac.resume();
      if (status) status.textContent = "Loading the voice\u2026 the first time takes about a minute.";
      var voiced = loadKokoro().then(function (tts) {
        return voiceLines(tts, ac, function (n, of) {
          if (status) status.textContent = "Making the voice\u2026 line " + n + " of " + of + ".";
        });
      }).catch(function (e) {
        if (window.console) console.warn("voice unavailable", e);
        return null;  // record with music and captions only
      });
      voiced.then(function (buffers) { record(buffers); });
    });
  }

  function record(buffers) {
    var stream = canvas.captureStream(30), chunks = [];
    var m = musicStart(true);              // music goes into the file
    if (m) {
      music = m;
      if (buffers) {                       // the voice, each line at its scene, music a little lower
        m.master.gain.cancelScheduledValues(m.start);
        m.master.gain.setValueAtTime(0.0001, m.start);
        m.master.gain.exponentialRampToValueAtTime(0.2, m.start + 1.2);
        m.master.gain.setValueAtTime(0.2, m.start + TOTAL / 1000 - 1.6);
        m.master.gain.exponentialRampToValueAtTime(0.0001, m.start + TOTAL / 1000);
        var vg = m.ctx.createGain(); vg.gain.value = 1.0;
        vg.connect(m.ctx.destination); if (m.dest) vg.connect(m.dest);
        var at = m.start;
        buffers.forEach(function (buf, k) {
          var src = m.ctx.createBufferSource(); src.buffer = buf; src.connect(vg);
          src.start(at + 0.35);
          at += scenes[k].d / 1000;
        });
      }
      if (m.stream) m.stream.getAudioTracks().forEach(function (tr) { stream.addTrack(tr); });
    }
    var rec = new MediaRecorder(stream, { mimeType: type, videoBitsPerSecond: 6000000 });
    rec.ondataavailable = function (e) { if (e.data && e.data.size) chunks.push(e.data); };
    rec.onstop = function () {
      recording = false; dl.disabled = false;
      var ext = type.indexOf("mp4") >= 0 ? "mp4" : "webm";
      var url = URL.createObjectURL(new Blob(chunks, { type: type.split(";")[0] }));
      var a = document.createElement("a");
      a.href = url; a.download = (meta.slug || "demo") + "-purefyul-video." + ext;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
      if (status) status.textContent = "Saved as " + ext.toUpperCase() + " to your downloads, with " +
        (buffers ? "voice, music and captions." : "music and captions (the voice couldn't load).") +
        (ext === "webm" ? " Convert to MP4 for older phones." : "");
    };
    if (status) status.textContent = "Recording\u2026 keep this tab open (" + Math.round(TOTAL / 1000) + " s).";
    rec.start(500);
    cancelAnimationFrame(raf); spokenScene = -1;
    onEnd = function () { setTimeout(function () { rec.stop(); stopSound(); }, 250); };
    playing = true; t0 = performance.now(); raf = requestAnimationFrame(frame);
  }
})();
