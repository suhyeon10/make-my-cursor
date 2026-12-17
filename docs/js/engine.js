// 커서 엔진. 그림(점 배열)을 도트로 찍고, 움직이고, 칸을 채워 맥·윈도우 파일로 만든다.
// 브라우저와 Node에서 똑같이 돈다. 서버로 보내는 것은 없다.
// 그림 = { w, h, d: Uint8ClampedArray(RGBA) }

export const PX = 112, PT = 56;
const A = "com.apple.coregraphics.", Z = "com.apple.cursor.", z = (...n) => n.map(k => Z + k);

// 칸: [이름, 맥 키들, 작은 그림을 쓰는지]
export const SLOTS = {
  arrow: ["평소", [A + "Arrow", A + "ArrowS", A + "ArrowCtx", Z + 24], 0],
  text: ["글자", [A + "IBeam", A + "IBeamS"], 1],
  link: ["링크", z(13), 0],
  wait: ["기다림", [A + "Wait"], 0],
  busy: ["바쁨", z(4), 0],
  open_hand: ["편 손", z(12), 1],
  closed_hand: ["쥔 손", z(11), 1],
  forbidden: ["안 됨", z(3), 0],
  copy: ["복사", [A + "Copy", Z + 5], 0],
  alias: ["바로가기", [A + "Alias", Z + 2], 0],
  cross: ["십자", z(7), 1],
  resize_h: ["좌우 조절", z(19, 17, 18, 27, 28, 38), 1],
  resize_v: ["위아래 조절", z(23, 21, 22, 31, 32, 36), 1],
  resize_d1: ["대각선 조절", z(30, 29, 37), 1],
  resize_d2: ["대각선 조절", z(34, 33, 35), 1],
  zoom_in: ["확대", z(42), 1],
  zoom_out: ["축소", z(43), 1],
  move: ["이동", [Z + 39, A + "Move"], 1],
  help: ["물음표", z(40), 1],
  camera: ["카메라", z(9, 10), 1],
  plus: ["더하기", z(20, 41, 14, 15, 16), 1],
  poof: ["지우기", z(25), 1],
  text_v: ["세로 글자", z(26), 1],
};

// ── 그림 기본 ───────────────────────────────
export const blank = (w, h) => ({ w, h, d: new Uint8ClampedArray(w * h * 4) });
function paste(to, im, x0, y0) {          // 겹쳐 그리기
  for (let y = 0; y < im.h; y++) for (let x = 0; x < im.w; x++) {
    const X = x + x0, Y = y + y0; if (X < 0 || Y < 0 || X >= to.w || Y >= to.h) continue;
    const i = (y * im.w + x) * 4, j = (Y * to.w + X) * 4, a = im.d[i + 3] / 255; if (!a) continue;
    const b = to.d[j + 3] / 255, o = a + b * (1 - a);
    for (let c = 0; c < 3; c++) to.d[j + c] = (im.d[i + c] * a + to.d[j + c] * b * (1 - a)) / o;
    to.d[j + 3] = o * 255;
  }
  return to;
}
function box(im, min = 40) {
  let l = im.w, t = im.h, r = 0, b = 0;
  for (let y = 0; y < im.h; y++) for (let x = 0; x < im.w; x++) if (im.d[(y * im.w + x) * 4 + 3] > min) { l = Math.min(l, x); t = Math.min(t, y); r = Math.max(r, x + 1); b = Math.max(b, y + 1); }
  return r > l ? [l, t, r, b] : null;
}
function crop(im, [l, t, r, b]) {
  const o = blank(r - l, b - t);
  for (let y = 0; y < o.h; y++) o.d.set(im.d.subarray(((y + t) * im.w + l) * 4, ((y + t) * im.w + r) * 4), y * o.w * 4);
  return o;
}
export function trim(fr) {
  const bs = fr.map(f => box(f)).filter(Boolean); if (!bs.length) throw new Error("그림이 비어 있어요. 다른 그림을 골라 주세요.");
  const u = [0, 1, 2, 3].map(i => Math[i < 2 ? "min" : "max"](...bs.map(b => b[i]))); return fr.map(f => crop(f, u));
}
function near(im, w, h) {                 // 색을 섞지 않고 늘리고 줄이기
  const o = blank(w, h), s = new Uint32Array(im.d.buffer, im.d.byteOffset, im.w * im.h), t = new Uint32Array(o.d.buffer);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) t[y * w + x] = s[Math.floor((y + .5) * im.h / h) * im.w + Math.floor((x + .5) * im.w / w)];
  return o;
}
export function shrink(im, w, h) {        // 면적 평균으로 줄이기
  const o = blank(w, h), kx = im.w / w, ky = im.h / h;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let r = 0, g = 0, b = 0, a = 0, n = 0;
    for (let v = Math.floor(y * ky); v < Math.min(im.h, Math.ceil((y + 1) * ky)); v++) {
      const wy = Math.min(v + 1, (y + 1) * ky) - Math.max(v, y * ky);
      for (let u = Math.floor(x * kx); u < Math.min(im.w, Math.ceil((x + 1) * kx)); u++) {
        const q = wy * (Math.min(u + 1, (x + 1) * kx) - Math.max(u, x * kx)), i = (v * im.w + u) * 4, p = im.d[i + 3] * q;
        r += im.d[i] * p; g += im.d[i + 1] * p; b += im.d[i + 2] * p; a += p; n += q;
      }
    }
    if (a) o.d.set([r / a, g / a, b / a, a / n], (y * w + x) * 4);
  }
  return o;
}
function turn(im, deg) {
  const t = deg * Math.PI / 180, c = Math.cos(t), s = Math.sin(t), w = Math.ceil(Math.abs(im.w * c) + Math.abs(im.h * s)), h = Math.ceil(Math.abs(im.w * s) + Math.abs(im.h * c)), o = blank(w, h);
  const a = new Uint32Array(im.d.buffer, im.d.byteOffset, im.w * im.h), b = new Uint32Array(o.d.buffer);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const X = x + .5 - w / 2, Y = y + .5 - h / 2, u = Math.floor(X * c - Y * s + im.w / 2), v = Math.floor(X * s + Y * c + im.h / 2);
    if (u >= 0 && v >= 0 && u < im.w && v < im.h) b[y * w + x] = a[v * im.w + u];
  }
  return crop(o, box(o) || [0, 0, w, h]);
}

// 가장자리에서 이어진 단색 배경 지우기. { frames, ok }
export function cutout(fr) {
  const clear = fr.some(f => { let n = 0; for (let i = 3; i < f.d.length; i += 4) if (f.d[i] < 200) n++; return n > f.w * f.h * .02; });
  if (clear) return { frames: fr, ok: true };
  let ok = true;
  const frames = fr.map(f => {
    const { w, h, d } = f, o = { w, h, d: new Uint8ClampedArray(d) }, rim = [], cnt = new Map();
    for (let x = 0; x < w; x++) rim.push(x, (h - 1) * w + x); for (let y = 0; y < h; y++) rim.push(y * w, y * w + w - 1);
    for (const i of rim) { const k = (d[i * 4] >> 3) << 10 | (d[i * 4 + 1] >> 3) << 5 | d[i * 4 + 2] >> 3; cnt.set(k, (cnt.get(k) || 0) + 1); }
    const k = [...cnt].sort((a, b) => b[1] - a[1])[0][0], bg = [(k >> 10) * 8 + 4, (k >> 5 & 31) * 8 + 4, (k & 31) * 8 + 4];
    const hit = i => (d[i * 4] - bg[0]) ** 2 + (d[i * 4 + 1] - bg[1]) ** 2 + (d[i * 4 + 2] - bg[2]) ** 2 < 1400, seen = new Uint8Array(w * h), todo = []; let n = 0;
    const go = i => { if (!seen[i] && hit(i)) { seen[i] = 1; todo.push(i); n++; } };
    rim.forEach(go);
    while (todo.length) { const i = todo.pop(), x = i % w; if (x) go(i - 1); if (x < w - 1) go(i + 1); if (i >= w) go(i - w); if (i < w * (h - 1)) go(i + w); }
    if (n < w * h * .05 || n > w * h * .985) { ok = false; return f; }
    for (let i = 0; i < seen.length; i++) if (seen[i]) o.d.fill(0, i * 4, i * 4 + 4);
    return o;
  });
  return { frames, ok };
}

// ── 도트 ───────────────────────────────────
const lum = p => .3 * p[0] + .59 * p[1] + .11 * p[2], gap = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2;
function palette(px, n) {
  let cut = [px];
  while (cut.length < n) {
    let best = null;
    cut.forEach((c, i) => { if (c.length < 2) return; for (let k = 0; k < 3; k++) { let lo = 255, hi = 0; for (const p of c) { if (p[k] < lo) lo = p[k]; if (p[k] > hi) hi = p[k]; } const s = (hi - lo) * Math.sqrt(c.length); if (hi > lo && (!best || s > best[0])) best = [s, i, k]; } });
    if (!best) break;
    const [, i, k] = best, c = cut[i].slice().sort((a, b) => a[k] - b[k]); let m = c.length >> 1; while (m < c.length && c[m][k] === c[m - 1][k]) m++; if (m === c.length) { m = c.length >> 1; while (m > 1 && c[m][k] === c[m - 1][k]) m--; }
    cut.splice(i, 1, c.slice(0, m), c.slice(m));
  }
  const mean = c => [0, 1, 2].map(k => c.reduce((s, p) => s + p[k], 0) / c.length); let pal = cut.map(mean);
  for (let t = 0; t < 3; t++) { const g = pal.map(() => []); for (const p of px) { let b = 0, e = 1e9; pal.forEach((c, i) => { const q = gap(p, c); if (q < e) { e = q; b = i; } }); g[b].push(p); } pal = g.filter(c => c.length).map(mean); }
  return pal.map(c => c.map(Math.round));
}
function outline(im, ink) {
  const o = blank(im.w, im.h), on = (x, y) => x >= 0 && y >= 0 && x < im.w && y < im.h && im.d[(y * im.w + x) * 4 + 3];
  for (let y = 0; y < im.h; y++) for (let x = 0; x < im.w; x++) { const i = (y * im.w + x) * 4; if (im.d[i + 3]) o.d.set(im.d.subarray(i, i + 4), i); else if (on(x + 1, y) || on(x - 1, y) || on(x, y + 1) || on(x, y - 1)) o.d.set([...ink, 255], i); }
  return o;
}
export function dots(fr, size, colors, line) {
  let px = []; for (const f of fr) for (let i = 0; i < f.d.length; i += 4) if (f.d[i + 3] > 200) px.push([f.d[i], f.d[i + 1], f.d[i + 2]]);
  const st = Math.max(1, Math.floor(px.length / 20000)); px = px.filter((_, i) => i % st === 0); const pal = palette(px, colors);
  let ink = pal.reduce((a, b) => lum(b) < lum(a) ? b : a); if (lum(ink) > 95) ink = ink.map(v => Math.round(v * .4));
  const show = pal.map(c => lum(c) < 62 ? ink : c), memo = new Map(), k = Math.max(fr[0].w, fr[0].h) / (size - 2 * line), W = Math.max(1, Math.round(fr[0].w / k)), H = Math.max(1, Math.round(fr[0].h / k)); let prev = null;
  return fr.map(f => {
    const g = blank(W + 2 * line, H + 2 * line), now = new Int16Array(W * H).fill(-1);
    for (let Y = 0; Y < H; Y++) for (let X = 0; X < W; X++) {
      const v = new Float64Array(pal.length); let n = 0, on = 0;
      for (let y = Math.floor(Y * k); y < Math.max(Math.floor(Y * k) + 1, Math.min(f.h, Math.floor((Y + 1) * k))); y++) for (let x = Math.floor(X * k); x < Math.max(Math.floor(X * k) + 1, Math.min(f.w, Math.floor((X + 1) * k))); x++) {
        const i = (Math.min(y, f.h - 1) * f.w + Math.min(x, f.w - 1)) * 4; n++; if (f.d[i + 3] <= 110) continue; on++;
        const key = f.d[i] << 16 | f.d[i + 1] << 8 | f.d[i + 2]; let b = memo.get(key);
        if (b === undefined) { const p = [f.d[i], f.d[i + 1], f.d[i + 2]]; let e = 1e9; pal.forEach((c, j) => { const q = gap(p, c); if (q < e) { e = q; b = j; } }); memo.set(key, b); }
        v[b]++;
      }
      if (on / n < .45) continue;
      let b = 0; v.forEach((q, j) => { if (q > v[b]) b = j; }); const old = prev ? prev[Y * W + X] : -1; if (old >= 0 && v[old] > .72 * v[b]) b = old;   // 장면이 바뀌어도 색이 깜빡이지 않게
      now[Y * W + X] = b; g.d.set([...show[b], 255], ((Y + line) * g.w + X + line) * 4);
    }
    prev = now; let o = g; for (let i = 0; i < line; i++) o = outline(o, ink); return o;
  });
}

// ── 움직임 ──────────────────────────────────
const SWING = [0, 4, 8, 11, 8, 4, 0, -4, -8, -11, -8, -4];
function stage(fr, ups, g, { squash, swing, spark } = {}) {
  const n = ups.length, side = spark ? Math.floor(10 / g) : 0, u = ups.map(v => Math.round(v / g));
  const parts = u.map((_, i) => { let f = fr[Math.floor(i * fr.length / n)]; const s = squash ? Math.round(squash[i] / g) : 0; if (s) f = near(f, Math.max(1, f.w + s), Math.max(1, f.h - s)); if (swing && swing[i]) f = turn(f, swing[i]); return f; });
  const W = Math.max(...parts.map(f => f.w)) + 2 * side, H = Math.max(...parts.map((f, i) => f.h + u[i])) + side;
  return parts.map((f, i) => {
    const c = blank(W, H);
    if (spark) for (let k = 0; k < 5; k++) {
      const t = i / n, a = -Math.PI * (k + .5) / 5, r = .42 + .1 * Math.sin(2 * Math.PI * (t + k / 5)), x = Math.round(W / 2 + Math.cos(a) * W * r), y = Math.round(H * .6 + Math.sin(a) * H * (r + .08)), s = Math.max(1, Math.round((3 + 2 * Math.sin(2 * Math.PI * (t * 2 + k / 3))) / g));
      for (let Y = -s; Y <= s; Y++) for (let X = -s; X <= s; X++) if (Math.min(Math.abs(X), Math.abs(Y)) * 2 + Math.max(Math.abs(X), Math.abs(Y)) <= s + .5 && x + X >= 0 && y + Y >= 0 && x + X < W && y + Y < H) c.d.set([255, 206, 60, 255], ((y + Y) * W + x + X) * 4);
    }
    return paste(c, f, (W - f.w) >> 1, H - f.h - u[i]);
  });
}
function animate(fr, g, ms, move) {
  if (move === "float") return [stage(fr, [0, 2, 4, 6, 8, 8, 6, 4, 2, 0], g), 180];
  if (move === "sway") return [stage(fr, [0, 0, 2, 4, 2, 0, 0, 0, 2, 4, 2, 0], g, { swing: SWING }), 180];
  if (move === "hop" || move === "sparkle") return [stage(fr, [0, 0, 6, 12, 14, 12, 6, 0, 0, 0], g, { squash: [0, 4, 0, -2, 0, 0, 0, 4, 2, 0], spark: move === "sparkle" }), 120];
  return [fr, ms];
}
export function motion(fr, ms) {           // 1초에 바뀌는 면적(%)
  if (fr.length < 2) return 0;
  const W = Math.max(...fr.map(f => f.w)), H = Math.max(...fr.map(f => f.h)), g = fr.map(f => paste(blank(W, H), f, W - f.w, H - f.h)); let area = 0, d = 0;
  g.forEach((f, i) => { const n = g[(i + 1) % g.length]; for (let j = 0; j < f.d.length; j += 4) { if (f.d[j + 3] >= 200) area++; if (Math.max(Math.abs(f.d[j] - n.d[j]), Math.abs(f.d[j + 1] - n.d[j + 1]), Math.abs(f.d[j + 2] - n.d[j + 2]), Math.abs(f.d[j + 3] - n.d[j + 3])) > 40) d++; } });
  return area ? 100 * d / area / (ms / 1000) : 0;
}
// 그림 하나를 레티나 크기의 움직이는 도트로. spec = { frames, ms, dot, move, size, colors }
export function art(spec, size) {
  for (let t = 0; t < 5; t++) {
    let fr = spec.frames, g = 1, ms = spec.ms || 180;
    if (spec.dot === "pixel") g = spec.scale || Math.max(1, Math.round(size / Math.max(fr[0].w, fr[0].h)));
    else if (spec.dot === "chunky") { g = 2; fr = dots(fr, size >> 1, spec.colors || 12, 1); }
    else fr = dots(fr, size, spec.colors || 12, 2);
    let [o, m] = animate(fr, g, ms, spec.move || "auto"); if ((!spec.move || spec.move === "auto") && motion(o, m) < 80) [o, m] = animate(fr, g, ms, "float");
    o = o.map(f => g === 1 ? f : near(f, f.w * g, f.h * g)); const big = Math.max(...o.map(f => Math.max(f.w, f.h)));
    if (big <= PX - 2) { const v = motion(o, m); return { frames: o, ms: Math.round(v > 190 ? Math.min(280, m * v / 190) : m) }; }
    if (spec.scale) spec = { ...spec, scale: spec.scale - 1 };
    size = Math.floor(size * (PX - 4) / big);
  }
  throw new Error("그림이 너무 커요. 다른 그림을 골라 주세요.");
}

// ── 표시 모양: 거리 함수로 그린다 (좌표 = 56포인트) ───────────────
export function tone([r, g, b], l, k = 1) {
  r /= 255; g /= 255; b /= 255; const M = Math.max(r, g, b), m = Math.min(r, g, b), c = M - m, L = (M + m) / 2, s = Math.min(1, (c ? c / (1 - Math.abs(2 * L - 1)) : 0) * k); let h = 0;
  if (c) h = M === r ? ((g - b) / c + 6) % 6 : M === g ? (b - r) / c + 2 : (r - g) / c + 4;
  const C = (1 - Math.abs(2 * l - 1)) * s, f = n => { const q = (n + h * 2) % 12; return Math.round(255 * (l - C / 2 * Math.max(-1, Math.min(q - 3, 9 - q, 1)))); }; return [f(0), f(8), f(4)];
}
const seg = (a, b, c, e, r) => (x, y) => { const X = c - a, Y = e - b, t = Math.max(0, Math.min(1, ((x - a) * X + (y - b) * Y) / (X * X + Y * Y || 1))); return Math.hypot(x - a - X * t, y - b - Y * t) - r; };
const disc = (a, b, r) => (x, y) => Math.hypot(x - a, y - b) - r, ring = (a, b, r, w) => (x, y) => Math.abs(Math.hypot(x - a, y - b) - r) - w;
const rbox = (l, t, r, b, q) => (x, y) => { const X = Math.abs(x - (l + r) / 2) - (r - l) / 2 + q, Y = Math.abs(y - (t + b) / 2) - (b - t) / 2 + q; return Math.hypot(Math.max(X, 0), Math.max(Y, 0)) + Math.min(Math.max(X, Y), 0) - q; };
const poly = p => (x, y) => { let d = 1e9, s = 1; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const [a, b] = p[i], [c, e] = p[j], X = c - a, Y = e - b, t = Math.max(0, Math.min(1, ((x - a) * X + (y - b) * Y) / (X * X + Y * Y))); d = Math.min(d, Math.hypot(x - a - X * t, y - b - Y * t)); if ((b > y) !== (e > y) && x < (c - a) * (y - b) / (e - b) + a) s = -s; } return s * d; };
const any = (...f) => (x, y) => Math.min(...f.map(q => q(x, y))), spin = (f, cx, cy, deg) => { const c = Math.cos(deg * Math.PI / 180), s = Math.sin(deg * Math.PI / 180); return (x, y) => f((x - cx) * c + (y - cy) * s + cx, -(x - cx) * s + (y - cy) * c + cy); };
function ink(im, f, col, grow = 0) {
  for (let y = 0; y < PX; y++) for (let x = 0; x < PX; x++) { const a = Math.max(0, Math.min(1, .5 - (f((x + .5) / 2, (y + .5) / 2) - grow) * 2)); if (!a) continue; const i = (y * PX + x) * 4, b = im.d[i + 3] / 255, o = a + b * (1 - a); for (let c = 0; c < 3; c++) im.d[i + c] = (col[c] * a + im.d[i + c] * b * (1 - a)) / o; im.d[i + 3] = o * 255; }
}
const W = [255, 255, 255], ARROW = poly([[1.6, 1.6], [1.6, 15.2], [5, 12], [7.5, 17.2], [9.5, 16.3], [7.1, 11.2], [11.6, 11.2]]), tri = (x, y, s) => poly([[x - s, y], [x + s * .45, y - s], [x + s * .45, y + s]]);
const SIDE = any(tri(5.4, 9, 3.4), spin(tri(5.4, 9, 3.4), 12.5, 9, 180), seg(12.5, 4.6, 12.5, 13.4, 1)), CROSSARM = [0, 90, 180, 270], LENS = any(ring(9, 9, 6, 1.1), seg(13.4, 13.4, 18, 18, 1.5));
const SHAPES = {      // 모양, 눌리는 점
  text: [any(seg(6, 3, 6, 25, .5), seg(3.4, 3, 8.6, 3, .5), seg(3.4, 25, 8.6, 25, .5)), [6, 14]],
  cross: [any(...CROSSARM.map(a => spin(seg(2, 12, 9.4, 12, .5), 12, 12, a))), [12, 12]],
  resize_h: [SIDE, [12.5, 9]], resize_v: [spin(SIDE, 12.5, 12.5, 90), [16, 12.5]],
  resize_d1: [spin(any(tri(5.4, 12.5, 3.4), spin(tri(5.4, 12.5, 3.4), 12.5, 12.5, 180), seg(8, 12.5, 17, 12.5, .8)), 12.5, 12.5, -45), [12.5, 12.5]],
  resize_d2: [spin(any(tri(5.4, 12.5, 3.4), spin(tri(5.4, 12.5, 3.4), 12.5, 12.5, 180), seg(8, 12.5, 17, 12.5, .8)), 12.5, 12.5, 45), [12.5, 12.5]],
  zoom_in: [any(LENS, seg(6.2, 9, 11.8, 9, .8), seg(9, 6.2, 9, 11.8, .8)), [9, 9]], zoom_out: [any(LENS, seg(6.2, 9, 11.8, 9, .8)), [9, 9]],
  move: [any(...CROSSARM.map(a => spin(any(tri(4.6, 12, 2.8), seg(5, 12, 12, 12, .8)), 12, 12, a))), [12, 12]],
  help: [any(...[200, 235, 270, 305, 340, 15, 50].map((a, i, l) => { const p = t => [8 + 4 * Math.cos(t * Math.PI / 180), 7 + 4 * Math.sin(t * Math.PI / 180)]; return i < l.length - 1 ? seg(...p(a), ...p(l[i + 1]), 1) : seg(...p(a), 8, 13, 1); }), disc(8, 17, 1.3)), [8, 8]],
  camera: [(x, y) => Math.max(any(rbox(2, 4, 20, 17, 2.4), rbox(7, 2, 15, 8, 1.6))(x, y), -ring(11, 10.4, 3.6, .7)(x, y)), [11, 10.4]],
  plus: [any(seg(2.5, 9, 15.5, 9, 1), seg(9, 2.5, 9, 15.5, 1)), [9, 9]],
  text_v: [any(seg(3, 6, 21, 6, .5), seg(3, 3.6, 3, 8.4, .5), seg(21, 3.6, 21, 8.4, .5)), [12, 6]],
};
function mark(slot, col) {
  if (["wait", "open_hand", "closed_hand"].includes(slot)) return [null, [PT / 2, PT / 2]];
  const im = blank(PX, PX), s = SHAPES[slot];
  if (s) { ink(im, s[0], W, 1.1); ink(im, s[0], tone(col, .25, 1)); return [im, s[1]]; }
  ink(im, ARROW, tone(col, .16, 1.1), .55); ink(im, ARROW, tone(col, .86, 1.1), -.55);
  if (slot === "forbidden" || slot === "copy" || slot === "alias" || slot === "poof") {
    const c = { forbidden: [220, 50, 60], copy: [44, 168, 92], alias: [60, 130, 240], poof: [130, 130, 145] }[slot]; ink(im, disc(19, 6, 5.6), W); ink(im, disc(19, 6, 4.8), c);
    if (slot === "forbidden") { ink(im, disc(19, 6, 3.1), W); ink(im, seg(16.6, 8.4, 21.4, 3.6, .7), c); }
    if (slot === "copy") ink(im, any(seg(16.6, 6, 21.4, 6, .7), seg(19, 3.6, 19, 8.4, .7)), W);
    if (slot === "alias") ink(im, any(seg(16.6, 8.4, 20.8, 4.2, .7), seg(17.8, 4, 21, 4, .7), seg(21, 4, 21, 7.2, .7)), W);
    if (slot === "poof") ink(im, any(seg(17.2, 4.2, 20.8, 7.8, .7), seg(20.8, 4.2, 17.2, 7.8, .7)), W);
  }
  return [im, [1.4, 1.4]];
}

// ── 칸 채우기 ────────────────────────────────
// theme = { name, color:[r,g,b], art:{이름: spec}, slots:{칸: 이름} } → { 칸: { frames(112x112), ms, hot } }
export function fill(slots, names) {
  const hero = slots.arrow || names[0], rest = names.filter(n => n !== hero); if (!rest.length) rest.push(hero);
  const want = { arrow: hero, text: rest[0], link: rest[1 % rest.length], cross: hero, wait: hero, busy: rest[rest.length - 1], zoom_in: hero, zoom_out: rest[rest.length - 1] }, all = [hero, ...rest];
  return Object.fromEntries(Object.keys(SLOTS).map((s, i) => [s, slots[s] || want[s] || all[i % all.length]]));
}
export function mainColor(im) {
  const n = new Map(); for (let i = 0; i < im.d.length; i += 4) if (im.d[i + 3] > 200) { const k = [im.d[i], im.d[i + 1], im.d[i + 2]].map(v => v >> 4).join(); const e = n.get(k) || [0, [0, 0, 0]]; e[0]++; for (let c = 0; c < 3; c++) e[1][c] += im.d[i + c]; n.set(k, e); }
  let best = [-1, [150, 140, 200]]; for (const [q, s] of n.values()) { const p = s.map(v => v / q), M = Math.max(...p), m = Math.min(...p), l = (M + m) / 510, sat = M === m ? 0 : (M - m) / 255 / (1 - Math.abs(2 * l - 1)), v = q * (sat > .25 && l > .25 && l < .9 ? 100 : 1); if (v > best[0]) best = [v, p.map(Math.round)]; } return best[1];
}
export function build(theme, only) {
  const plan = fill(theme.slots || {}, Object.keys(theme.art)), made = {}, out = {};
  for (const s of only || Object.keys(SLOTS)) {
    const small = SLOTS[s][2], k = plan[s] + small, spec = theme.art[plan[s]]; made[k] ||= art(spec, Math.round(Math.min(100, spec.size || 86) * (small ? .84 : 1)));
    const { frames, ms } = made[k], [m, hot] = mark(s, theme.color);
    out[s] = { ms, hot, mark: m, art: frames, frames: frames.map(f => { const c = blank(PX, PX); m ? paste(c, f, PX - f.w, PX - f.h) : paste(c, f, (PX - f.w) >> 1, (PX - f.h) >> 1); return m ? paste(c, m, 0, 0) : c; }) };
  }
  return out;
}

// ── 파일 만들기 ───────────────────────────────
const CRC = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ n >>> 1 : n >>> 1; return n >>> 0; });
const crc = (...bs) => { let c = -1; for (const b of bs) for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ c >>> 8; return (c ^ -1) >>> 0; };
const join = bs => { const o = new Uint8Array(bs.reduce((n, b) => n + b.length, 0)); let i = 0; for (const b of bs) { o.set(b, i); i += b.length; } return o; };
const deflate = async (b, kind) => new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new CompressionStream(kind))).arrayBuffer());
const pack = (n, f) => { const b = new Uint8Array(n); f(new DataView(b.buffer)); return b; }, ascii = s => Uint8Array.from(s, c => c.charCodeAt(0)), utf8 = s => new TextEncoder().encode(s);
export async function png(im) {
  const raw = new Uint8Array(im.h * (im.w * 4 + 1)); for (let y = 0; y < im.h; y++) raw.set(im.d.subarray(y * im.w * 4, (y + 1) * im.w * 4), y * (im.w * 4 + 1) + 1);
  const chunk = (t, b) => { const n = ascii(t); return [pack(4, v => v.setUint32(0, b.length)), n, b, pack(4, v => v.setUint32(0, crc(n, b)))]; };
  return join([Uint8Array.of(137, 80, 78, 71, 13, 10, 26, 10), ...chunk("IHDR", pack(13, v => { v.setUint32(0, im.w); v.setUint32(4, im.h); v.setUint8(8, 8); v.setUint8(9, 6); })), ...chunk("IDAT", await deflate(raw, "deflate")), ...chunk("IEND", new Uint8Array(0))]);
}
const b64 = b => { let s = ""; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768)); return btoa(s); }, esc = s => s.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
const strip = fr => { const o = blank(fr[0].w, fr[0].h * fr.length); fr.forEach((f, i) => o.d.set(f.d, i * f.d.length)); return o; };

export async function macCursor(name, id, cells) {
  let body = ""; const real = v => `<real>${v}</real>`;
  for (const [s, c] of Object.entries(cells)) {
    const two = b64(await png(strip(c.frames))), one = b64(await png(strip(c.frames.map(f => shrink(f, PT, PT)))));
    const d = `<dict><key>FrameCount</key><integer>${c.frames.length}</integer><key>FrameDuration</key>${real(c.frames.length > 1 ? c.ms / 1000 : 0)}<key>HotSpotX</key>${real(c.hot[0])}<key>HotSpotY</key>${real(c.hot[1])}<key>PointsHigh</key>${real(PT)}<key>PointsWide</key>${real(PT)}<key>Representations</key><array><data>${one}</data><data>${two}</data></array></dict>`;
    for (const k of SLOTS[s][1]) body += `<key>${k}</key>${d}`;
  }
  return utf8(`<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict><key>Creator</key><string>make-my-cursor</string><key>HiDPI</key><true/><key>Identifier</key><string>${esc(id)}</string><key>ThemeName</key><string>${esc(name)}</string><key>ThemeVersion</key><real>1</real><key>UUID</key><string>${crypto.randomUUID().toUpperCase()}</string><key>Cursors</key><dict>${body}</dict></dict></plist>\n`);
}

// 윈도우: 크기 네 가지를 담은 .cur를 장면마다 만들어 .ani로 묶는다
export const WIN = [["arrow", "arrow"], ["help", "help"], ["busy", "busy"], ["wait", "wait"], ["cross", "cross"], ["text", "text"], ["pen", "plus"], ["no", "forbidden"], ["size_ns", "resize_v"], ["size_we", "resize_h"], ["size_nwse", "resize_d2"], ["size_nesw", "resize_d1"], ["size_all", "move"], ["up", "alias"], ["hand", "link"]], SIZES = [32, 48, 64, 96];
function small(c, i, n) {                  // 작은 크기에서는 표시를 줄이지 않고 그림만 줄여 화살표가 잘 보이게
  const o = blank(n, n), f = c.art[i], k = n / PX * .92, w = Math.max(1, Math.round(f.w * k)), h = Math.max(1, Math.round(f.h * k)); paste(o, shrink(f, w, h), n - w, n - h); return paste(o, shrink(c.mark, PT, PT), 0, 0);
}
function cur(c, i) {
  const f = c.frames[i], big = n => !c.mark || n >= PT, imgs = SIZES.map(n => {
    const s = big(n) ? shrink(f, n, n) : small(c, i, n), row = Math.ceil(n / 32) * 4;
    return [n, pack(40 + n * n * 4 + row * n, v => {
      v.setUint32(0, 40, true); v.setInt32(4, n, true); v.setInt32(8, n * 2, true); v.setUint16(12, 1, true); v.setUint16(14, 32, true); v.setUint32(20, n * n * 4 + row * n, true);
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = (y * n + x) * 4, j = 40 + ((n - 1 - y) * n + x) * 4; v.setUint8(j, s.d[i + 2]); v.setUint8(j + 1, s.d[i + 1]); v.setUint8(j + 2, s.d[i]); v.setUint8(j + 3, s.d[i + 3]); if (!s.d[i + 3]) { const m = 40 + n * n * 4 + (n - 1 - y) * row + (x >> 3); v.setUint8(m, v.getUint8(m) | 128 >> (x & 7)); } }
    })];
  });
  let at = 6 + 16 * imgs.length;
  const head = pack(at, v => { v.setUint16(2, 2, true); v.setUint16(4, imgs.length, true); imgs.forEach(([n, b], i) => { const o = 6 + i * 16; v.setUint8(o, n); v.setUint8(o + 1, n); v.setUint16(o + 4, Math.min(n - 1, Math.round(c.hot[0] * (big(n) ? n / PT : 1))), true); v.setUint16(o + 6, Math.min(n - 1, Math.round(c.hot[1] * (big(n) ? n / PT : 1))), true); v.setUint32(o + 8, b.length, true); v.setUint32(o + 12, at, true); at += b.length; }); });
  return join([head, ...imgs.map(i => i[1])]);
}
export function ani(c) {
  const chunk = (t, b) => join([ascii(t), pack(4, v => v.setUint32(0, b.length, true)), b, new Uint8Array(b.length & 1)]), n = c.frames.length;
  const head = pack(36, v => [36, n, n, 0, 0, 0, 0, Math.max(1, Math.round(c.ms * 60 / 1000)), 1].forEach((q, i) => v.setUint32(i * 4, q, true)));
  return chunk("RIFF", join([ascii("ACON"), chunk("anih", head), chunk("LIST", join([ascii("fram"), ...c.frames.map((_, i) => chunk("icon", cur(c, i)))]))]));
}
export function inf(name, id) {
  const nm = name.replace(/["%\r\n,]/g, " "), dir = "Cursors\\" + id, f = WIN.map(([n]) => n + ".ani");
  const s = ["[Version]", 'signature="$CHICAGO$"', "", "[DefaultInstall]", "CopyFiles=Scheme.Cur", "AddReg=Scheme.Reg", "", "[DestinationDirs]", `Scheme.Cur=10,"${dir}"`, "", "[Scheme.Reg]", `HKCU,"Control Panel\\Cursors\\Schemes","${nm}",0x00020000,"${f.map(n => `%10%\\${dir}\\${n}`).join(",")}"`, "", "[Scheme.Cur]", ...f, "", "[SourceDisksNames]", '1="cursor"', "", "[SourceDisksFiles]", ...f.map(n => n + "=1"), ""].join("\r\n");
  return pack(2 + s.length * 2, v => { v.setUint16(0, 0xFEFF, true); for (let i = 0; i < s.length; i++) v.setUint16(2 + i * 2, s.charCodeAt(i), true); });
}
export async function zip(files) {          // [[이름, 내용]]
  const out = [], dir = []; let at = 0;
  for (const [n, b] of files) {
    const nm = utf8(n), z = await deflate(b, "deflate-raw"), c = crc(b), head = (v, o) => { v.setUint16(o, 20, true); v.setUint16(o + 2, 0x800, true); v.setUint16(o + 4, 8, true); v.setUint16(o + 8, 0x5A21, true); v.setUint32(o + 10, c, true); v.setUint32(o + 14, z.length, true); v.setUint32(o + 18, b.length, true); v.setUint16(o + 22, nm.length, true); };
    const l = pack(30, v => { v.setUint32(0, 0x04034b50, true); head(v, 4); }); dir.push(pack(46, v => { v.setUint32(0, 0x02014b50, true); v.setUint16(4, 20, true); head(v, 6); v.setUint32(42, at, true); }), nm); out.push(l, nm, z); at += 30 + nm.length + z.length;
  }
  const d = join(dir); return join([...out, d, pack(22, v => { v.setUint32(0, 0x06054b50, true); v.setUint16(8, files.length, true); v.setUint16(10, files.length, true); v.setUint32(12, d.length, true); v.setUint32(16, at, true); })]);
}
const GUIDE = name => `${name} 커서 (윈도우용)\r\n\r\n1. 압축을 풀어요. 압축 파일 안에서 바로 설치하면 안 돼요.\r\n2. install.inf를 마우스 오른쪽으로 누르고 '설치'를 골라요.\r\n   윈도우 11에서는 '추가 옵션 표시'를 먼저 눌러요.\r\n3. 시작 메뉴에서 '마우스 포인터 모양 변경'을 찾아 열고, 구성표에서 '${name}'을 고른 뒤 확인을 눌러요.\r\n4. 그림이 작으면 설정 > 접근성 > 마우스 포인터 및 터치에서 크기를 3쯤으로 올려요.\r\n\r\n되돌리려면 구성표에서 'Windows 기본값'을 골라요.\r\n`;
export async function winZip(name, id, cells) {
  return zip([["install.inf", inf(name, id)], ...WIN.map(([n, s]) => [n + ".ani", ani(cells[s])]), ["readme.txt", join([Uint8Array.of(0xEF, 0xBB, 0xBF), utf8(GUIDE(name))])]]);
}
