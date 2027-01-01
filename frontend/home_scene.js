// The 3D story on the homepage: a sandwich opens into its layers, closes, a guest asks,
// a phone scans the card on the table, and the sandwich opens again with its total.
// Build:  cd /tmp && npm i three@0.170.0 esbuild && npx esbuild <repo>/frontend/home_scene.js --bundle --minify
//         --format=iife --target=es2020 --outfile=<repo>/static/js/home_scene.js   (run where three is installed)
import * as T from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const story = document.getElementById('story'), stage = document.getElementById('stage'), cv = document.getElementById('scene');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x) => Math.max(0, Math.min(1, x));
const ease = (x) => { x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10); };
const mix = (a, b, k) => a + (b - a) * k;
const between = (p, a, b) => ease((p - a) / (b - a));

function start() {
  const data = JSON.parse(document.getElementById('scene-data').textContent);
  const R = new T.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, powerPreference: 'high-performance' });
  R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.12;
  R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
  const S = new T.Scene(), cam = new T.PerspectiveCamera(26, 1, .1, 100);
  const pm = new T.PMREMGenerator(R); S.environment = pm.fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .42;
  const key = new T.DirectionalLight('#ffe2b8', 3.1); key.position.set(-4, 7, 5); key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024); key.shadow.radius = 7; key.shadow.bias = -.0006; key.shadow.normalBias = .03;
  Object.assign(key.shadow.camera, { left: -5, right: 6, top: 6, bottom: -3, near: 1, far: 20 }); S.add(key);
  const rim = new T.DirectionalLight('#ff9a4a', 2.2); rim.position.set(5, 3, -6); S.add(rim);

  // ---- small painting helpers
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const paint = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h);
    const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
  const specks = (g, w, h, n, colors, r) => { for (let i = 0; i < n; i++) { g.fillStyle = colors[i % colors.length]; g.globalAlpha = .1 + rnd() * .35;
    g.beginPath(); g.ellipse(rnd() * w, rnd() * h, r * (.3 + rnd()), r * (.3 + rnd()) * .7, rnd() * 3, 0, 7); g.fill(); } g.globalAlpha = 1; };
  const mesh = (geo, mat, parent) => { const m = new T.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; parent && parent.add(m); return m; };
  const flatUV = (geo, r) => { const p = geo.attributes.position, u = geo.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / r / 2 + .5, p.getZ(i) / r / 2 + .5); return geo; };

  // ---- the table: a pool of light on dark wood
  const wood = paint(1024, 1024, (g, w, h) => {
    g.fillStyle = '#6a3f22'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 260; i++) { g.strokeStyle = rnd() > .5 ? '#3f2211' : '#8a5630'; g.globalAlpha = .1 + rnd() * .22; g.lineWidth = .6 + rnd() * 3; g.beginPath();
      const y = rnd() * h; g.moveTo(0, y); g.bezierCurveTo(w * .3, y + rnd() * 26 - 13, w * .7, y + rnd() * 26 - 13, w, y + rnd() * 16 - 8); g.stroke(); }
    g.globalAlpha = .8; g.fillStyle = '#2b160a'; for (let y = 0; y < h; y += 205) g.fillRect(0, y, w, 3);
    g.globalAlpha = 1; g.globalCompositeOperation = 'destination-in';
    const r = g.createRadialGradient(w / 2, h / 2, w * .1, w / 2, h / 2, w / 2); r.addColorStop(0, '#000'); r.addColorStop(.45, '#000c'); r.addColorStop(1, '#0000'); g.fillStyle = r; g.fillRect(0, 0, w, h);
  });
  const table = mesh(new T.CircleGeometry(6.6, 64), new T.MeshStandardMaterial({ map: wood, transparent: true, roughness: .62 }), S);
  table.rotation.x = -Math.PI / 2; table.position.set(1.5, -.1, 0); table.castShadow = false;
  const food = new T.Group(); S.add(food);
  const plate = mesh(new T.LatheGeometry([[0, 0], [1.15, 0], [1.3, .03], [1.78, .17], [1.82, .2], [1.78, .21], [1.28, .09], [1.1, .06], [0, .06]].map((p) => new T.Vector2(...p)), 96),
    new T.MeshPhysicalMaterial({ color: '#efe8dc', roughness: .28, clearcoat: .7 }), food); plate.position.y = -.1;

  // ---- the sandwich
  const crust = paint(512, 512, (g, w, h) => { const l = g.createLinearGradient(0, 0, 0, h);
    l.addColorStop(0, '#edc287'); l.addColorStop(.16, '#dd9a4c'); l.addColorStop(.45, '#bf6d28'); l.addColorStop(1, '#a2541b'); g.fillStyle = l; g.fillRect(0, 0, w, h);
    specks(g, w, h, 900, ['#8c4515', '#eeb56b', '#d98a3c'], 9); });
  const crumb = paint(512, 512, (g, w, h) => { g.fillStyle = '#f6e1b6'; g.fillRect(0, 0, w, h); specks(g, w, h, 1500, ['#d9b377', '#fff3d6', '#c99b5a'], 7);
    g.strokeStyle = '#c98a48'; g.lineWidth = 26; g.globalAlpha = .55; g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 12, 0, 7); g.stroke(); });
  const bunMat = new T.MeshPhysicalMaterial({ map: crust, roughness: .5, clearcoat: .35, clearcoatRoughness: .45 }), crumbMat = new T.MeshStandardMaterial({ map: crumb, roughness: .95 });
  const wob = (geo, amt, f) => { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x);
    const k = 1 + amt * (Math.sin(a * 3 + 1) * .6 + Math.sin(a * 5 + f) * .4); p.setXYZ(i, x * k, y * (1 + amt * Math.sin(x * 2 + z * 2.4 + f)), z * k); } geo.computeVertexNormals(); return geo; };
  const top = new T.Group(), prof = [new T.Vector2(1.2, 0)];
  for (let i = 0; i <= 26; i++) { const a = (i / 26) * Math.PI / 2; prof.push(new T.Vector2(Math.pow(Math.cos(a), .72) * 1.32, .12 + Math.pow(Math.sin(a), .92) * .8)); }
  const dome = wob(new T.LatheGeometry(prof, 96), .018, 2); mesh(dome, bunMat, top).rotation.y = Math.PI;
  const under = mesh(flatUV(new T.CylinderGeometry(1.21, 1.21, .02, 80), 1.21), crumbMat, top); under.position.y = .005;
  const seeds = new T.InstancedMesh(new T.SphereGeometry(1, 10, 8), new T.MeshStandardMaterial({ color: '#f7e5bd', roughness: .55 }), 120), M = new T.Matrix4(), Q = new T.Quaternion(), up = new T.Vector3(0, 1, 0);
  for (let i = 0; i < 120; i++) { const e = .42 + Math.sqrt(rnd()) * 0 + rnd() * 1.1, a = i * 2.39996, c = Math.pow(Math.cos(e), .72) * 1.32, y = .12 + Math.pow(Math.sin(e), .92) * .8;
    const nrm = new T.Vector3(Math.cos(a) * Math.cos(e), Math.sin(e) * 1.3, Math.sin(a) * Math.cos(e)).normalize(); Q.setFromUnitVectors(up, nrm); Q.multiply(new T.Quaternion().setFromAxisAngle(up, rnd() * 6));
    M.compose(new T.Vector3(Math.cos(a) * c, y, Math.sin(a) * c).addScaledVector(nrm, .008), Q, new T.Vector3(.062, .022, .036)); seeds.setMatrixAt(i, M); }
  seeds.castShadow = true; top.add(seeds);

  const leafTex = paint(512, 512, (g, w, h) => { const r = g.createRadialGradient(w / 2, h / 2, 20, w / 2, h / 2, w / 2);
    r.addColorStop(0, '#d5e8a0'); r.addColorStop(.55, '#86bb45'); r.addColorStop(1, '#3f8a2a'); g.fillStyle = r; g.fillRect(0, 0, w, h); g.strokeStyle = '#dff0b4'; g.globalAlpha = .5;
    for (let i = 0; i < 46; i++) { const a = i / 46 * 6.283; g.lineWidth = 1 + rnd() * 3; g.beginPath(); g.moveTo(w / 2, h / 2); g.quadraticCurveTo(w / 2 + Math.cos(a + .2) * 120, h / 2 + Math.sin(a + .2) * 120, w / 2 + Math.cos(a) * 250, h / 2 + Math.sin(a) * 250); g.stroke(); } });
  const leafMat = new T.MeshPhysicalMaterial({ map: leafTex, side: T.DoubleSide, roughness: .5, clearcoat: .25 });
  const leaf = (r, k, f, amp) => { const g = new T.RingGeometry(.01, r, 260, 16); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z) / r, a = Math.atan2(z, x), e = Math.pow(d, 5);
      const w = 1 + .07 * Math.sin(a * 5 + f) * d; p.setXYZ(i, x * w, amp * e * (Math.sin(a * k + f) + .5 * Math.sin(a * (k * 1.7 | 0) + f * 2)) - .1 * e + .03 * Math.sin(x * 5 + f) * d, z * w); }
    flatUV(g, r * 1.07); g.computeVertexNormals(); return mesh(g, leafMat); };
  const greens = new T.Group(); const l1 = leaf(1.5, 17, .4, .1), l2 = leaf(1.42, 14, 2.1, .11); l2.position.y = .07; greens.add(l1, l2);

  const tomTex = paint(512, 512, (g, w) => { const c = w / 2; g.fillStyle = '#c4281c'; g.fillRect(0, 0, w, w); g.fillStyle = '#e4513a'; g.beginPath(); g.arc(c, c, c - 16, 0, 7); g.fill();
    for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283; g.save(); g.translate(c, c); g.rotate(a); g.fillStyle = '#b92a17'; g.beginPath(); g.ellipse(134, 0, 74, 46, 0, 0, 7); g.fill(); g.fillStyle = '#ef8a4c'; g.globalAlpha = .55; g.beginPath(); g.ellipse(134, 0, 60, 33, 0, 0, 7); g.fill(); g.globalAlpha = 1;
      g.fillStyle = '#f8dc94'; for (let k = 0; k < 9; k++) { g.beginPath(); g.ellipse(92 + rnd() * 84, rnd() * 50 - 25, 9, 5, rnd() * 3, 0, 7); g.fill(); } g.restore(); }
    g.fillStyle = '#f0907a'; g.beginPath(); g.arc(c, c, 34, 0, 7); g.fill(); });
  const tomatoes = new T.Group(), tTop = new T.MeshPhysicalMaterial({ map: tomTex, roughness: .22, clearcoat: .9, clearcoatRoughness: .2 }), tSide = new T.MeshPhysicalMaterial({ color: '#c62a1c', roughness: .25, clearcoat: .8 });
  [[-.5, .0, .38, .05], [.52, .06, .34, -.05], [.02, .12, -.52, .03]].forEach(([x, y, z, r]) => { const t = mesh(new T.CylinderGeometry(.71, .69, .13, 56), [tSide, tTop, tTop], tomatoes); t.position.set(x, y + .04, z); t.rotation.set(r, x * 3, -r); });

  const meatTex = paint(1024, 1024, (g, w, h) => { g.fillStyle = '#d79a55'; g.fillRect(0, 0, w, h); specks(g, w, h, 2600, ['#a8642a', '#efc48a', '#bf7c3a', '#8a4b1c'], 22);
    g.translate(w / 2, h / 2); g.rotate(.5); g.lineCap = 'round'; for (let i = -4; i <= 4; i++) { g.strokeStyle = '#4a230d'; g.globalAlpha = .35; g.lineWidth = 46; g.beginPath(); g.moveTo(i * 118, -520); g.lineTo(i * 118 + 14, 520); g.stroke(); g.globalAlpha = .8; g.lineWidth = 24; g.stroke(); } });
  const mg = new T.SphereGeometry(1, 120, 60), mp = mg.attributes.position;
  for (let i = 0; i < mp.count; i++) { let x = mp.getX(i), y = mp.getY(i), z = mp.getZ(i); const a = Math.atan2(z, x), o = 1.36 + .07 * Math.sin(a * 2 + .6) + .05 * Math.sin(a * 3 + 2) + .02 * Math.sin(a * 9), q = Math.pow(Math.hypot(x, z), .55), n = Math.hypot(x, z) || 1;
    x = x / n * q * o; z = z / n * q * o; y = Math.sign(y) * Math.pow(Math.abs(y), .6) * .17 + .022 * Math.sin(x * 6 + z * 3) + .016 * Math.sin(z * 9 - x * 4); mp.setXYZ(i, x, y, z); }
  flatUV(mg, 1.5); mg.computeVertexNormals();
  const meat = new T.Group(); mesh(mg, new T.MeshPhysicalMaterial({ map: meatTex, roughness: .46, clearcoat: .45, clearcoatRoughness: .35 }), meat);

  const bottom = new T.Group(); mesh(wob(new T.LatheGeometry([[0, 0], [1.05, 0], [1.24, .07], [1.31, .2], [1.27, .36], [1.2, .4]].map((p) => new T.Vector2(...p)).reverse(), 96), .012, 1), bunMat.clone(), bottom);
  Object.assign(bottom.children[0].material, { side: T.DoubleSide }); bottom.children[0].rotation.y = Math.PI;
  const face = mesh(flatUV(new T.CylinderGeometry(1.215, 1.215, .02, 80), 1.215), crumbMat, bottom); face.position.y = .4;

  // [group, closed height, open height]
  const parts = [[top, 1.0, 3.62], [greens, .93, 2.82], [tomatoes, .75, 2.08], [meat, .57, 1.28], [bottom, -.04, -.04]];
  parts.forEach(([g, y]) => { g.position.y = y; food.add(g); });

  // ---- the card on the table
  const N = data.qr.length, drawQR = (g, x, y, s) => { const m = s / (N + 4); g.fillStyle = '#fff'; g.fillRect(x, y, s, s); g.fillStyle = '#14100d'; data.qr.forEach((r, j) => { for (let i = 0; i < N; i++) if (r[i] === '1') g.fillRect(x + (i + 2) * m, y + (j + 2) * m, m + .6, m + .6); }); };
  const font = (w, s) => `${w} ${s}px Figtree, sans-serif`;
  const cardTex = paint(640, 860, (g, w) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, 860); g.textAlign = 'center'; g.fillStyle = '#14100d'; g.font = font(800, 62); g.fillText(data.cafe, w / 2, 104); drawQR(g, 78, 140, 484); g.font = font(700, 50); g.fillText('Scan for calories', w / 2, 704); g.fillText('and protein', w / 2, 766); });
  const tent = new T.Group(); S.add(tent);
  const white = new T.MeshStandardMaterial({ color: '#f4efe6', roughness: .6 });
  const card = mesh(new T.BoxGeometry(1.28, 1.72, .05), [white, white, white, white, new T.MeshStandardMaterial({ map: cardTex, roughness: .5 }), white], tent); card.position.y = 1.0; card.rotation.x = -.12;
  const foot = mesh(new RoundedBoxGeometry(1.5, .24, .5, 4, .05), new T.MeshStandardMaterial({ color: '#b27a45', roughness: .55 }), tent); foot.position.y = .02;

  // ---- the phone
  const phone = new T.Group(); S.add(phone);
  mesh(new RoundedBoxGeometry(1.42, 2.92, .16, 8, .078), new T.MeshPhysicalMaterial({ color: '#23262a', metalness: .85, roughness: .28, clearcoat: .6 }), phone);
  const sc = document.createElement('canvas'); sc.width = 512; sc.height = 1092; const sg = sc.getContext('2d'), st = new T.CanvasTexture(sc); st.colorSpace = T.SRGBColorSpace; st.anisotropy = 8;
  const shape = new T.Shape(), sw = .655, sh = 1.4, sr = .17; shape.moveTo(-sw + sr, -sh); shape.lineTo(sw - sr, -sh); shape.quadraticCurveTo(sw, -sh, sw, -sh + sr); shape.lineTo(sw, sh - sr); shape.quadraticCurveTo(sw, sh, sw - sr, sh); shape.lineTo(-sw + sr, sh); shape.quadraticCurveTo(-sw, sh, -sw, sh - sr); shape.lineTo(-sw, -sh + sr); shape.quadraticCurveTo(-sw, -sh, -sw + sr, -sh);
  const sgeo = new T.ShapeGeometry(shape, 12), sp = sgeo.attributes.position; for (let i = 0; i < sp.count; i++) sgeo.attributes.uv.setXY(i, sp.getX(i) / sw / 2 + .5, sp.getY(i) / sh / 2 + .5);
  const screen = new T.Mesh(sgeo, new T.MeshBasicMaterial({ map: st, toneMapped: false })); screen.position.z = .082; phone.add(screen);
  let shown = '';
  function drawScreen(k, t) {          // k: 0 camera, 1 result
    const mode = k < .5 ? 'cam' + Math.floor(t * 30) : 'done'; if (mode === shown) return; shown = mode; const g = sg, w = 512, h = 1092;
    if (k < .5) { g.fillStyle = '#2a211a'; g.fillRect(0, 0, w, h); drawQR(g, 106, 372, 300); g.strokeStyle = '#8be04e'; g.lineWidth = 12; g.lineCap = 'round'; const a = 74, b = 438, y0 = 340, y1 = 704, L = 62;
      [[a, y0, 1, 1], [b, y0, -1, 1], [a, y1, 1, -1], [b, y1, -1, -1]].forEach(([x, y, i, j]) => { g.beginPath(); g.moveTo(x + i * L, y); g.lineTo(x, y); g.lineTo(x, y + j * L); g.stroke(); });
      const y = 522 + Math.sin(t * 4) * 140; g.fillStyle = '#8be04e'; g.shadowColor = '#8be04e'; g.shadowBlur = 34; g.fillRect(90, y, 332, 7); g.shadowBlur = 0;
      g.fillStyle = '#fff'; g.font = font(700, 34); g.textAlign = 'center'; g.fillText('Point at the code', w / 2, 820);
    } else { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#2d6a1e'; g.fillRect(0, 0, w, 210); g.textAlign = 'left'; g.fillStyle = '#fff'; g.font = font(800, 50); g.fillText(data.cafe, 40, 150);
      g.fillStyle = '#14100d'; g.font = font(800, 52); g.fillText('Grilled Chicken', 40, 306); g.fillText('Sandwich', 40, 364); g.font = font(800, 150); g.fillStyle = '#2d6a1e'; g.fillText(String(data.dish.calories), 34, 540); g.fillText(data.dish.protein + ' g', 34, 740);
      g.fillStyle = '#4d463f'; g.font = font(600, 38); g.fillText('calories', 42, 590); g.fillText('protein', 42, 790); g.fillStyle = '#2d6a1e'; g.beginPath(); g.roundRect(40, 880, 432, 110, 26); g.fill(); g.fillStyle = '#fff'; g.font = font(700, 38); g.textAlign = 'center'; g.fillText('Show this to staff', w / 2, 948); }
    st.needsUpdate = true;
  }

  // ---- labels: real text, placed beside each layer
  const labels = [...stage.querySelectorAll('.lay')], at = [greens, tomatoes, meat, bottom], off = [.02, .1, 0, .2], V = new T.Vector3();
  let W = 0, H = 0, mob = false, textEnd = 0;
  function size() { story.classList.toggle('is-live', innerHeight >= 460);   // a phone held sideways gets the still page
    W = stage.clientWidth; H = stage.clientHeight; mob = W < 860; R.setPixelRatio(Math.min(devicePixelRatio || 1, mob ? 1.75 : 2)); R.setSize(W, H, false);
    textEnd = Math.max(...[...stage.querySelectorAll('.beat')].map((b) => b.offsetTop + b.offsetHeight)); }

  let intro = 0, t0 = performance.now(), last = -1;
  function frame(now) {
    const t = (now - t0) / 1000, r = story.getBoundingClientRect(), p = clamp(-r.top / (r.height - innerHeight || 1)); intro = calm ? 1 : clamp((t - .15) / 1.7);
    // the story, as one number p from 0 to 1
    const close = between(p, .06, .22), again = between(p, .68, .86), open = Math.max(ease(intro) * (1 - close), again);
    const scan = between(p, .42, .54), rest = between(p, .66, .84), zoom = between(p, .08, .24) * (1 - between(p, .64, .82));
    parts.forEach(([g, a, b], i) => { g.position.y = mix(a, b, open) + (i < 4 ? Math.sin(t * 1.3 + i * .8) * .025 * open : 0); g.rotation.z = Math.sin(t * .9 + i) * .016 * open * (i < 4); });
    food.rotation.y = Math.sin(t * .35) * .22 + open * .25; top.rotation.x = open * .2;
    const away = Math.max(1 - close, rest); tent.position.set(mix(2.5, 9.5, away), 0, .1); tent.rotation.y = mix(-.28, -1.2, away); tent.visible = away < .99;
    phone.visible = scan > .002;
    phone.position.set(mix(mix(6.5, 2.42, scan), 2.85, rest), mix(mix(3.4, 1.45, scan), 1.9, rest) + Math.sin(t * 1.4) * .02, mix(mix(3.6, 1.55, scan), 1.0, rest));
    phone.rotation.set(mix(mix(-.5, -.1, scan), -.03, rest), mix(mix(-1.1, -.16, scan), -.3, rest), mix(mix(-.5, .05, scan), 0, rest));
    if (phone.visible) drawScreen(p > .6 ? 1 : 0, t);

    // camera: keep a box of the world inside the free part of the screen
    const open6 = 1 - zoom, bw = mix(5.7, 6.0, open6), bh = mix(3.5, 5.3, open6), cx = mix(mob ? .8 : .72, mob ? 1.0 : .95, open6), cy = mix(1.1, 2.0, open6);
    const X = mob ? 0 : W * .42, Y = mob ? Math.max(H * .4, textEnd + 6) : 74, w = mob ? W : W * .57, h = mob ? H - Y - 16 : H - 90, asp = W / H, tan = Math.tan(cam.fov * Math.PI / 360);
    const d = Math.max(bh * (H / h), bw * (W / w) / asp) / 2 / tan, tilt = .2; cam.aspect = asp;
    cam.position.set(cx, cy + Math.sin(tilt) * d, Math.cos(tilt) * d); cam.lookAt(cx, cy, 0); cam.setViewOffset(W, H, W / 2 - (X + w / 2), H / 2 - (Y + h / 2), W, H); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    R.render(S, cam);
    const show = p < .4 ? clamp((open - .72) / .25) : 0;
    labels.forEach((el, i) => { V.set(1.62, at[i].position.y + off[i], 0).project(cam); el.style.transform = `translate(${Math.round((V.x + 1) / 2 * W)}px,${Math.round((1 - V.y) / 2 * H)}px) translateY(-50%)`; el.style.opacity = show; });
    const beat = p < .1 ? 0 : p < .4 ? 1 : p < .68 ? 2 : 3; if (beat !== last) { stage.dataset.beat = last = beat; stage.querySelectorAll('.beat').forEach((b, i) => { b.inert = i !== beat; }); }
    stage.style.setProperty('--staff', p > .25 ? 1 : 0);
  }

  size(); addEventListener('resize', size);
  let on = false; const loop = (now) => { if (!on) return; if (story.classList.contains('is-live')) frame(now); requestAnimationFrame(loop); };
  new IntersectionObserver((e) => { const was = on; on = e[0].isIntersecting && !document.hidden; if (on && !was) requestAnimationFrame(loop); }).observe(story);
  document.addEventListener('visibilitychange', () => { const was = on, r = story.getBoundingClientRect(); on = !document.hidden && r.bottom > 0 && r.top < innerHeight; if (on && !was) requestAnimationFrame(loop); });
  cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); on = false; story.classList.remove('is-live'); });
}

// Still page with a picture when the visitor prefers no motion, saves data, or has no WebGL.
if (story && !calm && !(navigator.connection && navigator.connection.saveData)) {
  Promise.race([document.fonts ? document.fonts.load('800 40px Figtree') : 0, new Promise((r) => setTimeout(r, 1500))]).then(() => { try { start(); } catch (e) { story.classList.remove('is-live'); } });
}
