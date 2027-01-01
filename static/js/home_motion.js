// Homepage motion. Everything works without it: the page is complete, only still.
(function () {
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (id) { return document.getElementById(id); };
  var clamp = function (x) { return Math.max(0, Math.min(1, x)); };

  // ---------- the QR code whose squares build the numbers
  (function () {
    var root = $('scan'), cv = $('scan-canvas');
    if (!root || !cv) return;
    var ctx = cv.getContext('2d'), S = 840, INK = '#12382A';
    var base = JSON.parse(root.dataset.totals), rows = JSON.parse($('scan-qr').textContent);
    var views = root.querySelectorAll('[data-view]'), extras = root.querySelectorAll('.scan__extra');

    // the code itself, with the empty border that phones need
    var n = rows.length, m = Math.floor((S - 40) / (n + 4)), off = (S - m * n) / 2, qr = [];
    rows.forEach(function (row, r) {
      for (var c = 0; c < n; c++) if (row[c] === '1') qr.push({ x: off + c * m, y: off + r * m, s: m });
    });
    var N = qr.length;

    // a word made of about N squares: try finer grids until the squares run out
    function word(str) {
      var t = document.createElement('canvas'); t.width = t.height = S;
      var g = t.getContext('2d', { willReadFrequently: true }), size = 460;
      g.textAlign = 'center'; g.textBaseline = 'alphabetic';
      do { size -= 6; g.font = '800 ' + size + 'px "PF Archivo", sans-serif'; } while (g.measureText(str).width > S - 70);
      g.fillText(str, S / 2, S / 2 + size * .35);
      var px = g.getImageData(0, 0, S, S).data, best = [];
      for (var s = 60; s >= 8; s -= 1) {
        var pts = [], o = (S % s) / 2;
        for (var y = o; y + s <= S; y += s) for (var x = o; x + s <= S; x += s) {
          if (px[(Math.floor(y + s / 2) * S + Math.floor(x + s / 2)) * 4 + 3] > 127) pts.push({ x: x, y: y, s: s });
        }
        if (pts.length > N) break;
        best = pts;
      }
      // squares left over sit under others, so none of them disappears
      for (var i = 0, k = best.length; k && best.length < N; i++) best.push(best[(i * 7) % k]);
      return best;
    }

    // give each square a target near it, column by column, so the flight is readable
    function order(pts) { return pts.slice().sort(function (a, b) { return Math.round(a.x / 60) - Math.round(b.x / 60) || a.y - b.y; }); }

    var now = order(qr).map(function (p) { return { x: p.x, y: p.y, s: p.s }; }), from = now, to = now, t0 = 0, raf = 0, DUR = 1100;
    function draw(k) {
      ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, S, S);
      ctx.fillStyle = INK;
      for (var i = 0; i < N; i++) {
        var a = from[i], b = to[i], d = (b.x / S) * .35, e = clamp((k - d) / .65);
        e = e < .5 ? 4 * e * e * e : 1 - Math.pow(-2 * e + 2, 3) / 2;
        var lift = Math.sin(e * Math.PI) * (40 + (i % 9) * 14);
        var s = a.s + (b.s - a.s) * e;
        now[i] = { x: a.x + (b.x - a.x) * e, y: a.y + (b.y - a.y) * e - lift, s: s };
        // whole pixels when still, so the code stays sharp enough to scan
        if (k >= 1) ctx.fillRect(Math.round(b.x), Math.round(b.y), b.s, b.s); else ctx.fillRect(now[i].x, now[i].y, s + .4, s + .4);
      }
    }
    function go(pts) {
      from = now.slice(); to = order(pts); cancelAnimationFrame(raf);
      if (calm) { now = to.slice(); from = to; draw(1); return; }
      t0 = performance.now();
      (function step(t) { var k = clamp((t - t0) / DUR); draw(k); if (k < 1) raf = requestAnimationFrame(step); else now = to.slice(); })(t0);
    }

    var view = 'qr';
    function total(key) {
      var t = base[key];
      extras.forEach(function (b) { if (b.getAttribute('aria-pressed') === 'true') t += parseFloat(b.dataset[key]); });
      return Math.round(t);
    }
    function show(v, byHand) {
      view = v;
      views.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.view === v ? 'true' : 'false'); });
      var line = v === 'qr' ? 'This code works. Scan it.' : v === 'calories' ? 'calories in the wrap' : 'of protein in the wrap';
      $('scan-line').textContent = line;
      var str = v === 'qr' ? '' : total(v) + (v === 'protein' ? 'g' : '');
      cv.setAttribute('aria-label', v === 'qr' ? 'A QR code that opens the example menu' : str + ' ' + line);
      if (byHand && v !== 'qr') $('scan-live').textContent = total('calories') + ' calories, ' + total('protein') + ' grams of protein';
      go(v === 'qr' ? qr : word(str));
    }

    // plays by itself, only while visible, and stops for good at the first tap
    var timer = 0, auto = !calm, seen = false, NEXT = { qr: 'calories', calories: 'protein', protein: 'qr' };
    function queue() { clearTimeout(timer); if (auto && seen) timer = setTimeout(function () { show(NEXT[view]); queue(); }, view === 'qr' ? 4200 : 2600); }
    function stop() { auto = false; clearTimeout(timer); }
    views.forEach(function (b) { b.addEventListener('click', function () { stop(); show(b.dataset.view, true); }); });
    extras.forEach(function (b) {
      b.addEventListener('click', function () {
        stop();
        b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
        show(view === 'qr' ? 'protein' : view, true);
      });
    });
    draw(1);
    (document.fonts ? document.fonts.load('800 100px "PF Archivo"') : Promise.resolve()).then(function () {
      new IntersectionObserver(function (en) { seen = en[0].isIntersecting; queue(); }, { threshold: .35 }).observe(cv);
    });
  })();

  // ---------- the question, played by the scroll
  var ask = $('ask');
  if (ask && !calm) {
    ask.classList.add('is-live');
    var busy = false;
    var play = function () {
      busy = false;
      var r = ask.getBoundingClientRect(), p = clamp(-r.top / (r.height - innerHeight));
      ask.style.setProperty('--b', clamp((p - .12) / .2));
      ask.style.setProperty('--c', clamp((p - .45) / .3));
    };
    addEventListener('scroll', function () { if (!busy) { busy = true; requestAnimationFrame(play); } }, { passive: true });
    addEventListener('resize', play);
    play();
  }

  // ---------- once, when they come into view: the step lines draw, the check prints
  if (calm || !('IntersectionObserver' in window)) return;
  var once = function (el, threshold, before, after) {
    if (el.getBoundingClientRect().top < innerHeight) return;    // already on screen: leave it
    before(el);
    var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); after(el); } }, { threshold: threshold });
    io.observe(el);
  };
  document.querySelectorAll('.how li').forEach(function (li) {
    once(li, .6, function () { li.style.setProperty('--d', 0); }, function () { li.style.setProperty('--d', 1); });
  });
  var check = $('check'), sum = $('check-total');
  if (check) once(check, .35, function () { check.classList.add('is-wait'); sum.textContent = '$49'; }, function () {
    check.classList.remove('is-wait');
    var t0 = performance.now() + 1500;
    (function tick(t) { var k = clamp((t - t0) / 900); sum.textContent = '$' + Math.round(49 * (1 - k)); if (k < 1) requestAnimationFrame(tick); })(t0 - 1500);
  });
})();
