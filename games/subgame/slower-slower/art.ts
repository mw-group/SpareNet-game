// Every picture: coloured pencil on dark blue paper, one lamp. A file of the same name in PICTURES takes its place.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, both, box, circle, curve, cut, join, line, mix, move, noise, oval, poly, rgb, ringed, soft, type Shape } from './brush';

export const PICTURES: Record<string, string> = {};
export const PAL = { night: '#131a38', deep: '#1c2650', blue: '#34437c', slate: '#6f80b8', lamp: '#ffd27a', cream: '#f8ead0', rose: '#dd7d74', skin: '#f3b795', leaf: '#7fa58a' };
type P2 = [number, number];
interface Hatch { dir?: number; dense?: number; under?: number; alpha?: number; inside?: Shape; light?: (x: number, y: number) => number }

/** The edge drawn by hand. */
const wob = (s: Shape, v = 2.4): Shape => ({ d: (x, y) => s.d(x + (noise(x * 0.045 + 3, y * 0.045) - 0.5) * v * 2, y + (noise(x * 0.045, y * 0.045 + 9) - 0.5) * v * 2), box: [s.box[0] - v, s.box[1] - v, s.box[2] + v, s.box[3] + v] });
/** Filled with pencil strokes: a dark under-layer, then strokes that let the paper through. */
function pen(p: Pic, shape: Shape, color: string, o: Hatch = {}): Pic {
  const s = wob(shape), a = ((o.dir ?? 32) * Math.PI) / 180, c = Math.cos(a), n = Math.sin(a), top = rgb(color), dense = o.dense ?? 0.82;
  p.fill(s, mix(color, PAL.night, o.under ?? 0.42), o.alpha ?? 1, o.inside); const base = rgb(mix(color, PAL.night, o.under ?? 0.42));
  return p.fill(s, (x, y, d) => {
    const u = x * c + y * n, v = y * c - x * n, k = soft(u * 0.018, v * 0.33), g = noise(x * 0.75, y * 0.75), e = Math.max(0, 1 + d / 9) * 0.22, l = o.light ? o.light(x, y) : 0;
    const t = Math.max(0, Math.min(1, dense + (k - 0.5) * 1.05 + (g - 0.5) * 0.5 - e + Math.min(0, l) * 0.7)), w = Math.max(0, l) * 0.55;
    return [0, 1, 2].map((i) => { const m = base[i] + (top[i] - base[i]) * t; return m + ([255, 232, 176][i] - m) * w; }) as [number, number, number];
  }, o.alpha ?? 1, o.inside);
}
/** One pencil line, pressed unevenly. */
const draw = (p: Pic, pts: P2[], r = 2.2, color = PAL.night, alpha = 0.9, inside?: Shape): Pic => { const c = rgb(color); return p.fill(line(pts, r), (x, y) => { const g = noise(x * 0.8, y * 0.8), b = soft(x * 0.05, y * 0.05); return [c[0], c[1], c[2], Math.min(1, 0.55 + g * 0.5 + (b - 0.5) * 0.5)]; }, alpha, inside); };
const rim = (p: Pic, s: Shape, r = 2, color = PAL.night, alpha = 0.85): Pic => { const c = rgb(color); return p.fill(ringed(wob(s), r), (x, y) => [c[0], c[1], c[2], 0.5 + noise(x * 0.7, y * 0.7) * 0.6], alpha); };
const arc = (x: number, y: number, rx: number, ry: number, a: number, b: number, n = 14): P2[] => Array.from({ length: n + 1 }, (_, i) => { const t = ((a + ((b - a) * i) / n) * Math.PI) / 180; return [x + Math.cos(t) * rx, y + Math.sin(t) * ry]; });
const blob = (pts: P2[], n = 7): Shape => poly(curve(pts, n), 0);
const glow = (w: number, h: number, color: string, k = 0.5, power = 2): (() => Pic) => () => { const p = new Pic(w, h, k), c = rgb(color); return p.fill(box(0, 0, w, h), (x, y) => { const d = Math.hypot(x / (w / 2), y / (h / 2)); return [c[0], c[1], c[2], Math.max(0, 1 - d) ** power]; }); };
/** Cuts a hole into what is painted. */
function hole(p: Pic, s: Shape): Pic { const { width, height, k, w, h, px } = p; for (let j = 0; j < height; j++) for (let i = 0; i < width; i++) { const a = Math.min(1, Math.max(0, 0.5 - s.d((i + 0.5) / k - w / 2, (j + 0.5) / k - h / 2) * k)); if (a > 0) for (let q = 0; q < 4; q++) px[(j * width + i) * 4 + q] *= 1 - a; } return p; }

// ───────── Little Yuan ─────────

/** 0 asleep, 1 calm, 2 uneasy, 3 one eye open. */
function head(no: number): Pic {
  const p = new Pic(330, 310, 1.7), skull = blob([[-118, 6], [-98, -78], [-20, -122], [72, -106], [122, -34], [116, 42], [66, 100], [-18, 112], [-88, 82]]), light = (x: number, y: number): number => (x + y * -0.8) / 240 + 0.12;
  pen(p, oval(126, 6, 22, 30), PAL.skin, { light: () => -0.12 }); draw(p, arc(126, 6, 10, 16, -90, 110), 1.8, '#a8604f'); pen(p, skull, PAL.skin, { light, dir: 60 });
  // Hair: a few soft strands and one that never lies down.
  for (let i = 0; i < 26; i++) { const t = i / 25, x = -96 + t * 200, y = -70 - Math.sin(t * Math.PI) * 50; draw(p, curve([[x, y], [x + 14, y + 13], [x + 20, y + 32 + Math.sin(i * 7) * 9]], 4, false), 2.3, i % 3 ? '#6b4436' : '#8a5a44', 0.8, skull); }
  draw(p, curve([[-4, -116], [-8, -138], [12, -147], [24, -134]], 6, false), 3, '#7a4d3c', 1); draw(p, curve([[6, -117], [10, -132], [22, -130]], 5, false), 2.4, '#8a5a44', 0.9);
  const blush = rgb('#e06a5c'); for (const [x, y, r] of [[-70, 38, 34], [58, 44, 36]]) p.fill(circle(x, y, r), (a, b) => [blush[0], blush[1], blush[2], Math.max(0, 1 - Math.hypot(a - x, b - y) / r) * (0.45 + noise(a * 0.6, b * 0.6) * 0.5)], no === 2 ? 0.9 : 0.62);
  const ink = '#4a2b33', eye = (x: number, open: boolean): void => {
    if (open) { p.fill(oval(x, 8, 17, 21), '#fff6e6'); p.fill(oval(x + 1, 10, 13, 17), ink); p.fill(circle(x + 5, 3, 5), '#ffffff'); p.fill(circle(x - 4, 16, 2.6), '#ffffff', 0.8); draw(p, arc(x, 8, 19, 22, 195, 345), 2.8, ink); return; }
    const sag = no === 0 ? 11 : 8; draw(p, arc(x, 6, 21, sag, 12, 168), no === 2 ? 3.6 : 3, ink, 1); for (const q of [35, 90, 145]) { const t = (q * Math.PI) / 180; draw(p, [[x + Math.cos(t) * 21, 6 + Math.sin(t) * sag], [x + Math.cos(t) * 27, 8 + Math.sin(t) * (sag + 8)]], 1.7, ink, 0.9); }
  };
  eye(-52, false); eye(40, no === 3);
  const brow = no === 2 ? 13 : no === 3 ? -7 : 0, b = no === 0 ? -34 : -36; draw(p, curve([[-76, b + brow * 0.6], [-54, b - 6 - Math.max(0, -brow)], [-32, b - brow]], 5, false), 3.2, '#8a5a44', 0.95); draw(p, curve([[18, b - brow], [42, b - 6 - Math.max(0, -brow) * 1.6], [66, b + brow * 0.6]], 5, false), 3.2, '#8a5a44', 0.95);
  if (no === 2) for (const x of [-10, 0]) draw(p, [[x, -44], [x + 1, -30]], 1.8, '#a8604f', 0.8);
  draw(p, arc(-6, 32, 9, 7, 20, 160), 2.4, '#a8604f'); 
  if (no === 0) { pen(p, oval(-4, 66, 11, 9), '#a34a4c', { under: 0.3 }); draw(p, arc(-4, 66, 13, 11, 180, 360), 2.2, ink); } else if (no === 2) draw(p, curve([[-24, 70], [-12, 62], [-2, 67], [10, 61], [18, 69]], 4, false), 3, ink); else if (no === 3) draw(p, arc(-3, 56, 19, 13, 15, 165), 3, ink); else draw(p, arc(-3, 60, 13, 7, 15, 165), 2.8, ink);
  rim(p, skull, 2, '#6b3a3c', 0.6); return p;
}
/** Her fist from the front, `n` fingers open. This is the picture that must be read at a glance. */
function fist(n: number): Pic {
  const p = new Pic(290, 280, 1.8), at: [number, number, number, number][] = [[-62, 14, -74, 50], [-37, -26, -31, 64], [-6, -40, -5, 70], [26, -30, 20, 66], [49, -2, 47, 54]], order = [4, 3, 2, 1, 0], sleeve = blob([[-46, 60], [46, 58], [60, 112], [-58, 114]]);
  p.shadow(join([circle(0, 20, 56), sleeve]), 5, 9, 12, 0.5, '#070b1e'); pen(p, sleeve, PAL.lamp, { dir: 80 }); for (const y of [76, 92]) draw(p, [[-50, y], [52, y - 2]], 2, '#b97a34', 0.8);
  const palm = blob([[-54, 4], [-34, -34], [10, -42], [48, -20], [56, 24], [34, 64], [-28, 66], [-54, 38]]);
  for (let i = 0; i < 5; i++) if (order.indexOf(i) < n) { const [x, y, a, l] = at[i], q = ((a - 90) * Math.PI) / 180, tip: P2 = [x + Math.cos(q) * l, y + Math.sin(q) * l], s = line([[x * 0.8, y * 0.8 + 6], tip], 17, 14.5); pen(p, s, PAL.skin, { dir: 60, light: () => 0.16 }); rim(p, s, 1.9, '#7a3f3c', 0.9); draw(p, arc(tip[0], tip[1], 7, 7, a + 200, a + 340), 1.8, '#c97765', 0.9); }
  pen(p, palm, PAL.skin, { dir: 60, light: (x, y) => (x - y) / 260 }); rim(p, palm, 2, '#7a3f3c', 0.9);
  for (let i = 0; i < 5; i++) if (order.indexOf(i) >= n) { const [x, y] = at[i], k: P2 = i === 0 ? [-26, 26] : [x * 0.72, y * 0.35 + 14], s = i === 0 ? line([[-46, 30], [4, 22]], 15, 14) : line([[x * 0.8, y * 0.62], k], 16.5, 16); pen(p, s, PAL.skin, { dir: 60, light: () => 0.02 }); rim(p, s, 1.9, '#7a3f3c', 0.95); }
  if (n >= 4) { draw(p, curve([[-28, 14], [-4, 26], [24, 14]], 5, false), 1.8, '#c97765', 0.8); draw(p, curve([[-24, 34], [0, 42], [22, 30]], 5, false), 1.6, '#c97765', 0.7); }
  return p;
}
/** The blanket over her: 0 quilt, 1 a travelling coat, 2 a sleeping bag. */
function body(no: number): Pic {
  const p = new Pic(600, 400, 1.35), s = blob([[-286, 176], [-262, 40], [-196, -92], [-70, -168], [90, -172], [214, -104], [276, 24], [292, 176], [150, 194], [-150, 194]], 8), light = (x: number, y: number): number => (x * 0.5 - y) / 420 + 0.02;
  if (no === 1) { pen(p, s, '#a8795a', { light, dir: 70 }); for (let i = -6; i < 7; i++) { draw(p, curve([[i * 48 - 30, -200], [i * 48, 0], [i * 48 + 10, 200]], 6, false), 1.6, '#5d3d34', 0.5, s); draw(p, curve([[-300, i * 46 + 40], [0, i * 46 - 20], [300, i * 46 + 30]], 6, false), 1.6, '#5d3d34', 0.5, s); } const lap = blob([[40, -190], [110, -60], [70, 60], [150, 200], [240, 200], [250, -160]]); pen(p, both(s, lap), '#8d6249', { light }); rim(p, both(s, lap), 2, '#4a2f2c'); for (const [x, y] of [[104, -40], [100, 60], [140, 150]]) { p.fill(circle(x, y, 13), '#3b2a35'); p.fill(ringed(circle(x, y, 8), 1.6), '#a8795a', 0.8); } }
  else if (no === 2) { pen(p, s, '#c9694f', { light, dir: 20 }); for (let i = -4; i < 5; i++) { const q = curve([[i * 66 + 10, -200], [i * 72, 0], [i * 78, 200]], 7, false); draw(p, q, 5, '#7e3b3c', 0.45, s); draw(p, q.map(([x, y]) => [x + 7, y] as P2), 2, '#f3a582', 0.5, s); } draw(p, curve([[-262, 60], [-120, 110], [60, 118], [280, 80]], 7, false), 4, PAL.lamp, 0.9, s); }
  else {
    const C = ['#5b77b5', '#d98b72', '#e9c27a', '#7fa58a', '#a58bb8', '#c9d0dc']; pen(p, s, '#5b77b5', { light });
    for (let r = 0; r < 6; r++) for (let c = 0; c < 8; c++) { const x = -286 + c * 78 + (r - 3) * 7, y = -170 + r * 68 + Math.abs(x) * 0.12, b = both(s, move(box(39, 34, 76, 66, 3), x, y, (x / 300) * 9)), k = (r * 5 + c * 3 + (r * c) % 4) % 6; pen(p, b, C[k], { light, dir: k * 31 }); if (k % 2) draw(p, [[x + 14, y + 34], [x + 62, y + 34]], 2, PAL.cream, 0.55, b); else p.fill(both(b, circle(x + 39, y + 34, 9)), PAL.cream, 0.6); }
    for (let r = 0; r < 6; r++) draw(p, curve(Array.from({ length: 9 }, (_, c) => { const x = -290 + c * 74; return [x, -170 + r * 68 + Math.abs(x) * 0.12] as P2; }), 3, false), 1.6, PAL.night, 0.7, s);
  }
  // The edge turned over, near her neck.
  const turn = both(s, blob([[-300, 200], [-280, 20], [-206, -100], [-160, -88], [-222, 40], [-236, 200]])); pen(p, turn, PAL.cream, { light, dir: 80 }); rim(p, turn, 1.8, '#5a4a5c', 0.7); rim(p, s, 2.4, '#0d1330', 0.8); return p;
}
/** Sitting up, wide awake, delighted. */
function up(): Pic {
  const p = new Pic(440, 520, 1.5), light = (x: number, y: number): number => (x - y) / 420 + 0.1, belly = blob([[-104, 40], [-70, -20], [70, -20], [106, 44], [118, 170], [60, 226], [-62, 226], [-120, 168]]); p.shadow(belly, 0, 14, 20, 0.5, '#070b1e');
  for (const s of [-1, 1]) { const leg = blob([[s * 30, 176], [s * 110, 160], [s * 168, 196], [s * 160, 238], [s * 60, 240]]); pen(p, leg, PAL.lamp, { light }); rim(p, leg, 2.2, '#7c5330'); }
  for (const s of [-1, 1]) { const arm = line([[s * 78, 30], [s * 140, -20], [s * 166, -86]], 28, 22); pen(p, arm, PAL.lamp, { light }); rim(p, arm, 2.2, '#7c5330'); const h = circle(s * 172, -112, 26); pen(p, h, PAL.skin, { light }); rim(p, h, 2, '#7a3f3c'); for (let i = -1; i < 2; i++) { const f = line([[s * 172 + i * 15, -124], [s * 172 + i * 21, -148]], 8); pen(p, f, PAL.skin, { light }); rim(p, f, 1.6, '#7a3f3c'); } }
  pen(p, belly, PAL.lamp, { light, dir: 75 }); rim(p, belly, 2.4, '#7c5330'); for (const y of [70, 118, 166]) p.fill(circle(0, y, 8), PAL.cream);
  const f = new Pic(1, 1, 1); void f; const skull = blob([[-122, -104], [-104, -188], [-30, -238], [58, -230], [118, -166], [122, -90], [74, -24], [-6, -6], [-82, -34]]); for (const s of [-1, 1]) pen(p, oval(s * 124, -100, 20, 28), PAL.skin, { light }); pen(p, skull, PAL.skin, { light, dir: 60 });
  for (let i = 0; i < 22; i++) { const t = i / 21, x = -92 + t * 188, y = -186 - Math.sin(t * Math.PI) * 46; draw(p, curve([[x, y], [x + 8, y + 16], [x + 6, y + 32]], 4, false), 2.4, i % 3 ? '#6b4436' : '#8a5a44', 0.8, skull); } draw(p, curve([[0, -232], [-6, -252], [16, -256], [26, -242]], 6, false), 3.2, '#7a4d3c', 1);
  const ink = '#4a2b33'; for (const s of [-1, 1]) { const x = s * 46; p.fill(oval(x, -112, 21, 26), '#fff6e6'); p.fill(oval(x, -110, 17, 22), ink); p.fill(circle(x + 6, -119, 6.5), '#ffffff'); p.fill(circle(x - 6, -101, 3.4), '#ffffff', 0.8); draw(p, arc(x, -112, 23, 27, 200, 340), 3, ink); draw(p, arc(x, -148, 20, 10, 200, 340), 3, '#8a5a44'); const b = rgb('#e06a5c'); p.fill(circle(s * 80, -72, 30), (a, c) => [b[0], b[1], b[2], Math.max(0, 1 - Math.hypot(a - s * 80, c + 72) / 30)], 0.7); }
  const mouth = both(oval(0, -62, 30, 30), box(0, -44, 70, 36)); p.fill(mouth, '#8e3240'); p.fill(both(mouth, oval(0, -32, 18, 12)), '#e98a80'); p.fill(both(mouth, box(-6, -58, 12, 9, 2)), '#fff6e6'); rim(p, mouth, 2, ink); rim(p, skull, 2.2, '#6b3a3c', 0.6); return p;
}

// ───────── Hands ─────────

/** A big hand from above, coming from the upper right. 0 mother, 1 father, 2 seat neighbour, 3 brother, 4 aunt. */
function hand(no: number): Pic {
  const p = new Pic(500, 620, 1.4), look = [['#f0b08c', '#b05a68', 1], ['#dd9a74', '#4f7a78', 1.18], ['#eab495', '#4a5a8e', 1.05], ['#f2b896', '#d79a3e', 0.74], ['#c98a66', '#6f9a6a', 1.02]][no] as [string, string, number], [skin, cloth, z] = look, S = (pts: P2[]): P2[] => pts.map(([x, y]) => [x * z - 20 + (1 - z) * 60, y * z + 120 - (1 - z) * 10] as P2), light = (x: number, y: number): number => (x - y) / 520 + 0.06, edge = '#6b3834';
  const arm = poly(S([[60, -30], [104, 34], [330, -150], [240, -270]]), 0), back = blob(S([[-64, 0], [-30, -52], [36, -66], [96, -44], [112, 16], [70, 62], [-6, 72], [-58, 50]]), 7);
  p.shadow(join([back, arm]), -6, 16, 18, 0.5, '#070b1e'); pen(p, arm, skin, { dir: 130, light }); rim(p, arm, 2, edge);
  const cuff = poly(S(no === 3 ? [[170, -126], [214, -62], [420, -220], [330, -330]] : [[122, -92], [176, -14], [420, -200], [320, -330]]), 6); pen(p, cuff, cloth, { dir: 40, light }); rim(p, cuff, 2.4, '#0d1330');
  const q = S([[136, -88], [186, -18]]); if (no === 0) { for (let i = 0; i < 5; i++) { const t = i / 4; p.fill(circle(q[0][0] + (q[1][0] - q[0][0]) * t + 26, q[0][1] + (q[1][1] - q[0][1]) * t - 18, 6), PAL.cream, 0.8); } } else if (no === 1) { for (const k of [16, 38, 60]) draw(p, [[q[0][0] + k, q[0][1] - k * 0.7], [q[1][0] + k, q[1][1] - k * 0.7]], 5, '#c9d8c4', 0.55, cuff); } else if (no === 2) { const c = poly(S([[112, -86], [166, -8], [190, -26], [138, -104]]), 4); pen(p, c, '#e9edf4', { light }); rim(p, c, 2, '#0d1330'); p.fill(circle(q[1][0] + 2, q[1][1] - 12, 7), PAL.lamp); } else if (no === 3) { for (const k of [30, 56]) draw(p, [[q[0][0] + k + 20, q[0][1] - k * 0.7 + 6], [q[1][0] + k + 20, q[1][1] - k * 0.7 + 6]], 7, '#b3563f', 0.9, cuff); } else for (let i = 0; i < 6; i++) { const t = i / 5, w = S([[86, -50], [126, 14]]); p.fill(circle(w[0][0] + (w[1][0] - w[0][0]) * t, w[0][1] + (w[1][1] - w[0][1]) * t, 7), [PAL.rose, PAL.lamp, '#7fb0c4'][i % 3]); }
  // Four fingers lying close together, and the thumb.
  const th = line(S([[-6, 52], [-46, 92], [-84, 104]]), 21 * z, 16 * z); pen(p, th, skin, { dir: 130, light }); rim(p, th, 2, edge);
  const F: [P2, P2, P2][] = [[[-6, -46], [-60, -84], [-108, -84]], [[-36, -30], [-100, -58], [-152, -48]], [[-48, -4], [-116, -20], [-168, -4]], [[-50, 24], [-106, 22], [-150, 40]]];
  for (const f of F) { const pts = S(f), s = line(curve(pts, 5, false), 20 * z, 15.5 * z); pen(p, s, skin, { dir: 130, light }); rim(p, s, 2, edge); const [x, y] = pts[2]; p.fill(oval(x - 5 * z, y + 1, 9 * z, 7 * z), no === 4 ? '#e07b6c' : '#fbd9c4', 0.9); const m = pts[1]; draw(p, arc(m[0], m[1], 9 * z, 9 * z, 210, 330, 6), 1.6, edge, 0.5); }
  pen(p, back, skin, { dir: 130, light }); draw(p, curve(S([[-52, 44], [-6, 70], [68, 60], [108, 18]]), 5, false), 2, edge); draw(p, curve(S([[-30, -52], [36, -66], [90, -48]]), 5, false), 2, edge); for (const [x, y] of S([[-22, -30], [-36, -4], [-34, 24]])) draw(p, arc(x, y, 11 * z, 9 * z, 100, 240, 6), 1.8, edge, 0.5);
  if (no === 1) for (let i = 0; i < 16; i++) { const [x, y] = S([[30 + (i * 37) % 62, -34 + (i * 23) % 70]])[0]; draw(p, [[x, y], [x + 9, y - 6]], 1.3, '#6b4436', 0.55); }
  if (no === 3) { const s = move(box(0, 0, 44, 17, 7), S([[40, 6]])[0][0], S([[40, 6]])[0][1], -34); pen(p, s, '#f0d0a6', { light, under: 0.2 }); rim(p, s, 1.6, '#8a5a44'); p.fill(move(box(0, 0, 14, 16, 2), S([[40, 6]])[0][0], S([[40, 6]])[0][1], -34), '#fff3dc', 0.9); }
  return p;
}

// ───────── Who ─────────

function face(no: number): Pic {
  const p = new Pic(220, 230, 1.8), [skin, hair, cloth] = [['#f0b08c', '#5b3a34', '#b05a68'], ['#dd9a74', '#3c3340', '#4f7a78'], ['#eab495', '#8d8794', '#4a5a8e'], ['#f2b896', '#6b4436', '#d79a3e'], ['#c98a66', '#2f2a3c', '#6f9a6a']][no], light = (x: number, y: number): number => (x - y) / 300 + 0.08, ink = '#3a2430', kid = no === 3;
  if (no === 0) pen(p, blob([[-66, 0], [-58, -78], [0, -104], [58, -78], [68, 0], [60, 66], [-58, 66]]), hair, { under: 0.3 }); if (no === 4) pen(p, blob([[-78, 10], [-84, -50], [-40, -100], [40, -100], [84, -50], [78, 20], [50, 50], [-50, 50]]), hair, { under: 0.3 });
  const bust = blob([[-96, 118], [-78, 70], [-26, 52], [26, 52], [78, 70], [96, 118]]); pen(p, bust, cloth, { light }); rim(p, bust, 2, '#0d1330'); pen(p, box(0, 48, 36, 40, 10), mix(skin, PAL.night, 0.15), { light });
  const w = kid ? 60 : no === 1 ? 58 : 52, f = blob([[-w, -14], [-w * 0.8, -62], [0, -80], [w * 0.8, -62], [w, -14], [w * 0.74, 34], [0, 56], [-w * 0.74, 34]]); for (const s of [-1, 1]) pen(p, oval(s * (w + 3), -8, 12, 17), skin, { light }); pen(p, f, skin, { light, dir: 60 });
  if (no === 0) { pen(p, both(f, blob([[-70, -14], [-66, -90], [10, -100], [70, -80], [62, -30], [30, -56], [-20, -50], [-46, -20]])), hair, { under: 0.3 }); } else if (no === 1) { pen(p, blob([[-62, -28], [-66, -72], [-20, -98], [34, -94], [66, -66], [60, -28], [40, -58], [-34, -56]]), hair, { under: 0.3 }); const b = cut(both(f, box(0, 34, 130, 60)), oval(0, 6, 40, 30)); pen(p, b, hair, { under: 0.3, dense: 0.5, alpha: 0.75 }); } else if (no === 2) { pen(p, blob([[-56, -20], [-58, -64], [-20, -84], [50, -78], [58, -20], [44, -50], [-10, -60]]), hair, { under: 0.3 }); const h = join([oval(0, -74, 76, 12), box(0, -98, 84, 44, 14)]); pen(p, h, '#4a5a8e', { light }); draw(p, [[-42, -84], [42, -84]], 5, PAL.lamp, 0.9); rim(p, h, 2, '#0d1330'); } else if (kid) { pen(p, blob([[-64, -22], [-72, -60], [-40, -96], [-10, -86], [16, -104], [50, -86], [70, -56], [62, -20], [40, -50], [10, -40], [-30, -52]]), hair, { under: 0.3 }); } else { pen(p, both(f, blob([[-70, -20], [-60, -90], [60, -90], [70, -20], [30, -52], [-30, -52]])), hair, { under: 0.3 }); pen(p, box(0, -62, 118, 22, 10), PAL.rose, { light }); pen(p, circle(0, -104, 28), hair, { under: 0.3 }); }
  for (const s of [-1, 1]) { const x = s * (kid ? 25 : 22); p.fill(oval(x, -8, kid ? 7.5 : 5.6, kid ? 9.5 : 7), ink); p.fill(circle(x + 2, -11, 2), '#fff'); draw(p, arc(x, -24, 13, no === 1 ? 5 : 7, 205, 335, 7), no === 1 ? 4 : 2.8, hair, 1); p.fill(circle(s * 34, 14, 14), '#e06a5c', 0.22); }
  if (no === 2) { for (const s of [-1, 1]) p.fill(ringed(circle(s * 22, -8, 15), 1.8), '#e9edf4', 0.9); draw(p, [[-7, -9], [7, -9]], 1.8, '#e9edf4'); const m = blob([[-24, 24], [0, 14], [24, 24], [0, 25]]); pen(p, m, hair, { under: 0.25 }); }
  draw(p, arc(0, 6, 7, 6, 10, 150), 2.2, '#8e4a42'); draw(p, arc(0, no === 2 ? 30 : 22, no === 2 ? 9 : 15, no === 2 ? 4 : 8, 15, 165), 2.8, ink); rim(p, f, 1.8, '#6b3a3c', 0.5); if (kid) for (const [x, y] of [[-34, 8], [-28, 14], [30, 8], [36, 13]]) p.fill(circle(x, y, 1.8), '#a8604f'); return p;
}

// ───────── The small pictures of the nights: on the quilt, and beside the window when something is heard ─────────

const M: ((p: Pic) => void)[] = [];
const put = (p: Pic, s: Shape, c: string, r = 1.8): Pic => { pen(p, s, c, { under: 0.25 }); return rim(p, s, r, PAL.night, 0.8); };
M.push(
  (p) => { put(p, blob([[-20, -38], [14, -38], [14, 4], [38, 18], [30, 38], [-4, 36], [-20, 18]]), PAL.rose); put(p, box(-3, -34, 40, 14, 5), PAL.cream); },
  (p) => { put(p, join([circle(0, 4, 24), box(0, 28, 30, 24, 6)]), PAL.skin); for (let i = -1; i < 3; i++) draw(p, [[-12 + i * 11, -14], [-12 + i * 11, 4]], 2, '#7a3f3c'); },
  (p) => { put(p, box(0, 0, 66, 72, 4), PAL.cream); p.fill(box(0, 0, 54, 60), PAL.blue); draw(p, [[0, -30], [0, 30]], 3, PAL.cream); draw(p, [[-27, 0], [27, 0]], 3, PAL.cream); p.fill(circle(14, -16, 8), PAL.lamp); },
  (p) => { for (const [x, y, a] of [[-18, 12, -12], [18, -14, 12]]) { put(p, move(join([oval(0, -10, 12, 17), oval(0, 18, 9, 10)], 5), x, y, a), PAL.lamp); } },
  (p) => { put(p, oval(0, 14, 21, 17), '#b98a5e'); for (const [x, y] of [[-27, -6], [-10, -24], [10, -24], [27, -6]]) put(p, oval(x, y, 8.5, 11), '#b98a5e'); },
  (p) => { put(p, box(0, 0, 40, 72, 8), PAL.slate); p.fill(box(0, -4, 30, 48, 3), PAL.cream); for (const s of [-1, 1]) for (const k of [0, 1]) draw(p, arc(s * (24 + k * 8), 0, 6, 14 + k * 6, s > 0 ? -60 : 120, s > 0 ? 60 : 240, 8), 2.6, PAL.lamp, 1); },
  (p) => { put(p, circle(0, 0, 36), PAL.slate); p.fill(circle(0, 0, 25), PAL.deep); for (let i = 0; i < 6; i++) { const a = i * 1.047; draw(p, [[0, 0], [Math.cos(a) * 27, Math.sin(a) * 27]], 3, PAL.slate, 1); } p.fill(circle(0, 0, 8), PAL.lamp); },
  (p) => { draw(p, [[-42, 4], [42, 4]], 5, PAL.rose, 1); for (const s of [-1, 1]) put(p, box(s * 24, 4, 9, 66, 2), PAL.rose); for (let i = 0; i < 9; i++) { const x = -20 + i * 5; draw(p, [[x, -26 + (1 - (x / 24) ** 2) * 22], [x, 4]], 1.4, PAL.cream); } draw(p, arc(0, -28, 24, 22, 0, 180), 2.4, PAL.cream, 1); draw(p, curve([[-42, 30], [-20, 24], [0, 31], [20, 25], [42, 31]], 4, false), 3, '#7fb0c4', 1); },
  (p) => { put(p, blob([[-44, 34], [-40, -20], [0, -42], [40, -20], [44, 34]]), PAL.leaf); p.fill(join([circle(0, 4, 20), box(0, 20, 40, 32)]), '#0a0f26'); p.fill(circle(0, 8, 5), PAL.lamp); draw(p, [[-8, 36], [-2, 16]], 1.6, PAL.slate); draw(p, [[8, 36], [2, 16]], 1.6, PAL.slate); },
  (p) => { put(p, box(0, 0, 60, 74, 10), PAL.cream); p.fill(circle(0, -8, 17), PAL.rose); p.fill(circle(0, -8, 9), PAL.cream); for (const x of [-14, 0, 14]) p.fill(circle(x, 25, 3), PAL.night); },
  (p) => { for (const [x, y, r] of [[-14, 18, 17], [12, -2, 13], [-4, -26, 9], [20, -28, 6]]) { p.fill(circle(x, y, r), '#a9d4dd', 0.35); rim(p, circle(x, y, r), 2.2, '#a9d4dd', 1); p.fill(circle(x - r * 0.35, y - r * 0.35, r * 0.2), PAL.cream); } },
  (p) => { put(p, box(0, 4, 78, 54, 4), PAL.cream); for (let i = -2; i < 3; i++) draw(p, [[i * 15 - 7, -20], [i * 15 - 7, 30]], 1.6, PAL.night); for (const i of [-2, -1, 1, 2]) p.fill(box(i * 15 - 7, -6, 9, 32, 2), PAL.night); },
  (p) => { for (let i = 0; i < 12; i++) { const a = i * 0.5236, c = [PAL.rose, PAL.lamp, '#a58bb8'][i % 3]; draw(p, [[Math.cos(a) * 12, Math.sin(a) * 12], [Math.cos(a) * 33, Math.sin(a) * 33]], 3, c, 1); p.fill(circle(Math.cos(a) * 40, Math.sin(a) * 40, 3.4), c); } },
  (p) => { for (const [x, y, z] of [[-20, 8, 1], [14, -14, 1.2], [20, 26, 0.8]]) put(p, move(blob(([[0, -20], [10, 2], [6, 13], [-6, 13], [-10, 2]] as P2[]).map(([a, b]) => [a * z, b * z] as P2)), x, y, 8), '#7fb0c4'); },
  (p) => { put(p, poly([[0, -36], [44, 32], [-44, 32]], 2), '#c9694f'); p.fill(poly([[0, -14], [15, 32], [-15, 32]], 1), PAL.lamp); draw(p, [[0, -36], [0, -46]], 2.6, PAL.cream); },
  (p) => { put(p, oval(0, 12, 34, 24), '#8dbb72'); for (const s of [-1, 1]) { put(p, circle(s * 17, -14, 12), '#8dbb72'); p.fill(circle(s * 17, -15, 6.5), PAL.cream); p.fill(circle(s * 17, -15, 3.6), PAL.night); } draw(p, arc(0, 10, 20, 9, 15, 165), 2.4, PAL.night); },
  (p) => { put(p, move(join([box(0, 12, 20, 46, 5), poly([[-18, -26], [18, -26], [10, -8], [-10, -8]], 2)]), -8, 8, 24), PAL.slate); draw(p, [[14, -30], [26, -42]], 2.4, PAL.lamp, 1); draw(p, [[24, -20], [40, -24]], 2.4, PAL.lamp, 1); draw(p, [[-2, -36], [2, -46]], 2.4, PAL.lamp, 1); },
  (p) => { for (const s of [-1, 1]) { put(p, move(join([box(0, 8, 24, 30, 9), ...[-9, -3, 3, 9].map((x) => line([[x, -4], [x * 1.3, -24]], 4.4)), line([[s * -10, 8], [s * -19, -6]], 4.6)], 3), s * 21, 4, s * 8), s < 0 ? PAL.skin : '#c98a66'); } },
  (p) => { put(p, poly([[-36, -8], [36, -8], [36, 34], [-36, 34]], 2), '#c39a6a'); put(p, poly([[-36, -8], [-22, -26], [22, -26], [36, -8]], 1), '#d9b483'); p.fill(box(0, 6, 12, 58), PAL.cream, 0.8); },
  (p) => { put(p, box(0, 14, 58, 46, 2), PAL.cream); put(p, poly([[-42, -8], [0, -42], [42, -8]], 3), PAL.rose); p.fill(box(0, 20, 18, 34, 2), PAL.lamp); p.fill(circle(20, 6, 5), PAL.lamp); });
/** Which small picture stands for a sound. */
export const HEARD: Record<string, number> = { steps: 3, dog: 4, phone: 5, bridge: 7, tunnel: 8, hic: 10, piano: 11, boom: 12, rain: 13, frog: 15, tape: 18 };
const CLOTH = ['#40599c', '#93505c', '#4d7a70', '#6b5590', '#a06a3e'];
const square = (no: number): Pic => { const p = new Pic(140, 140, 1.7), s = box(0, 0, 132, 132, 3); pen(p, s, CLOTH[(no * 2 + Math.floor(no / 4)) % 5], { dir: (no * 47) % 180, dense: 0.7 }); M[no](p); for (let i = 0; i < 12; i++) for (const [x, y] of [[-55 + i * 10, -58], [-55 + i * 10, 58], [-58, -55 + i * 10], [58, -55 + i * 10]]) p.fill(circle(x, y, 1.9), PAL.cream, 0.85); return p; };

// ───────── Rooms: painted around a window through which the sky is seen ─────────

/** The window of each place, in screen units from the middle, y down: x, y, width, height. */
export const WINDOW: [number, number, number, number][] = [[-120, -390, 300, 330], [0, -400, 640, 300], [140, -400, 270, 300], [0, -330, 380, 420], [-40, -400, 380, 360]];
/** Where the light stands. */
export const LAMP: P2[] = [[228, -262], [0, -600], [-226, -270], [-262, -470], [250, -520]];
function room(no: number): Pic {
  const p = new Pic(720, 1280, 0.85), [wx, wy, ww, wh] = WINDOW[no], [lx, ly] = LAMP[no], light = (x: number, y: number): number => 0.72 * Math.exp(-Math.hypot(x - lx, y - ly) / 230) - 0.2 + 0.1 * Math.exp(-Math.abs(y + 60) / 200), wall = ['#46589a', '#6a5a86', '#3f7a8a', '#a8663e', '#7583a8'][no], all = box(0, 0, 760, 1320);
  pen(p, all, wall, { light, dense: 0.62, dir: [68, 0, 40, 84, 75][no] }); const bed = blob([[-420, -108], [-200, -136], [40, -140], [260, -132], [420, -106], [430, 700], [-430, 700]], 6);
  const frame = (r: number, c: string): void => { const o = box(wx, wy, ww + r * 2, wh + r * 2, no === 1 ? 46 : 5); pen(p, o, c, { light }); rim(p, o, 2.4, '#0d1330'); rim(p, box(wx, wy, ww + 4, wh + 4, no === 1 ? 34 : 2), 2.4, '#0d1330'); };
  if (no === 0) { for (let i = -7; i < 8; i++) for (let j = 0; j < 9; j++) { const x = i * 56 + (j % 2) * 28, y = -620 + j * 62; draw(p, arc(x, y, 7, 7, 0, 300, 7), 1.7, '#9fb0e0', 0.35); } frame(18, '#8d6f5e'); for (const s of [-1, 1]) { const c = blob([[wx + s * (ww / 2 + 30), wy - wh / 2 - 34], [wx + s * (ww / 2 - 40), wy - wh / 2 - 30], [wx + s * (ww / 2 - 22), wy], [wx + s * (ww / 2 - 4), wy + wh / 2 + 40], [wx + s * (ww / 2 + 52), wy + wh / 2 + 36]]); pen(p, c, '#c98d72', { light, dir: 88 }); rim(p, c, 2, '#0d1330'); for (const k of [0, 16, 32]) draw(p, [[wx + s * (ww / 2 + 22 - k * 0.8), wy - wh / 2 - 10], [wx + s * (ww / 2 + 34 - k), wy + wh / 2 + 30]], 1.8, '#6d3f42', 0.6); } draw(p, [[wx - ww / 2 - 60, wy - wh / 2 - 34], [wx + ww / 2 + 60, wy - wh / 2 - 34]], 6, '#8d6f5e', 1); const t = box(232, -148, 190, 26, 4); pen(p, t, '#8d6f5e', { light }); rim(p, t, 2.2, '#0d1330'); }
  if (no === 1) { frame(26, '#8a5f52'); draw(p, [[-360, -222], [360, -222]], 7, '#b98a5e', 1); const r = box(0, -590, 760, 22, 4); pen(p, r, '#b98a5e', { light }); for (const x of [-300, -190, 210, 300]) { const c = box(x, -624, 90, 52, 8); pen(p, c, ['#a05a4e', '#6f9a6a', '#a8795a', '#4a5a8e'][(x + 300) % 4 | 0] ?? '#a8795a', { light }); rim(p, c, 2, '#0d1330'); draw(p, arc(x, -650, 14, 9, 180, 360, 7), 3, PAL.cream, 0.7); } }
  if (no === 2) { for (let i = 0; i < 15; i++) { const x = -330 + ((i * 137) % 660), y = -610 + ((i * 89) % 420); draw(p, [[x - 6, y], [x + 6, y]], 1.8, PAL.lamp, 0.4); draw(p, [[x, y - 6], [x, y + 6]], 1.8, PAL.lamp, 0.4); } frame(18, '#d7b877'); const s = box(-220, -160, 250, 18, 3), sh = box(-190, -470, 250, 16, 3); for (const q of [s, sh]) { pen(p, q, '#d7b877', { light }); rim(p, q, 2, '#0d1330'); } for (const [i, h] of [70, 92, 60, 84].entries()) { const b = box(-292 + i * 27, -478 - h / 2, 22, h, 2); pen(p, b, [PAL.rose, PAL.leaf, PAL.lamp, '#a58bb8'][i], { light }); rim(p, b, 1.6, '#0d1330'); } const r = join([box(-130, -520, 40, 56, 8), poly([[-150, -546], [-130, -590], [-110, -546]], 2)]); pen(p, r, '#c9d0dc', { light }); rim(p, r, 1.8, '#0d1330'); p.fill(circle(-130, -530, 9), PAL.blue); for (let i = 0; i < 3; i++) { const g = blob([[60 + i * 100, -230], [100 + i * 100, -230], [104 + i * 100, -196], [56 + i * 100, -196]]); if (i < 2) { pen(p, g, [PAL.rose, PAL.leaf][i], { light }); rim(p, g, 1.8, '#0d1330'); } } }
  if (no === 3) { for (const s of [-1, 1]) { draw(p, curve([[0, -640], [s * 180, -300], [s * 380, 100]], 7, false), 5, '#5d2f2c', 0.6); draw(p, curve([[s * 60, -640], [s * 330, -420]], 5, false), 3, '#5d2f2c', 0.4); } }
  if (no === 4) { const paper = '#a9b6d6'; for (let i = -6; i < 7; i++) draw(p, [[i * 64, -640], [i * 64, -130]], 1.6, paper, 0.25); frame(16, '#cdbf9f'); for (const [x, y, w, h] of [[278, -200, 150, 130], [250, -300, 116, 86], [-306, -196, 120, 120]]) { const b = box(x, y, w, h, 3); pen(p, b, '#b98a5e', { light }); rim(p, b, 2.2, '#0d1330'); p.fill(both(b, box(x, y, 17, h)), '#e9d9b6', 0.6); draw(p, [[x - w / 2, y - h / 2 + 18], [x + w / 2, y - h / 2 + 18]], 1.8, '#5d3d34', 0.7); } draw(p, [[250, -640], [250, -560]], 3, PAL.night, 1); }
  // The bed (seat, mat) she lies on, and the pillow.
  p.shadow(bed, 0, -10, 26, 0.55, '#0a0f26'); pen(p, bed, ['#8fa0d2', '#7a4a52', '#7fa9b4', '#6d5d78', '#9aa3bd'][no], { light: (x, y) => -0.05 - (y + 60) / 900 + 0.35 * Math.exp(-Math.hypot(x - lx, y + 60) / 260), dir: 8, dense: 0.62 }); draw(p, curve([[-380, -110], [-200, -136], [40, -140], [260, -132], [380, -108]], 6, false), 3, '#0d1330', 0.8);
  for (let i = 0; i < 9; i++) { const y = 260 + i * 44; draw(p, curve([[-370, y + 14], [-120, y - 6 + (i % 3) * 8], [140, y + 10], [370, y - 4]], 7, false), 2.2, i % 2 ? '#1c2650' : '#c9d3f2', 0.22); }
  const pil = blob([[-350, 60], [-330, -70], [-200, -112], [-40, -84], [0, 30], [-30, 148], [-180, 176], [-330, 156]], 8); p.shadow(pil, 6, 14, 20, 0.45, '#0a0f26'); pen(p, pil, no === 1 ? '#c9a37c' : no === 3 ? '#8c9c74' : PAL.cream, { light: (x, y) => -0.18 + (lx - x) * (lx > 0 ? -0.0002 : 0.0004) - y / 900, dir: 20 }); rim(p, pil, 2.2, '#0d1330'); for (const [a, b] of [[-300, -20], [-60, 90], [-250, 130]]) draw(p, curve([[a, b], [a + 26, b + 12], [a + 40, b + 34]], 5, false), 2, '#5a5a78', 0.5);
  // The window is open to the sky lying behind; its bars stay.
  if (no === 3) { const flap = blob([[wx, wy - wh / 2], [wx + 70, wy - 30], [wx + ww / 2, wy + wh / 2 - 40], [wx, wy + wh / 2 - 10], [wx - ww / 2, wy + wh / 2 - 40], [wx - 70, wy - 30]]); hole(p, flap); rim(p, flap, 4, '#5d2f2c', 1); draw(p, [[wx, wy - wh / 2 - 6], [wx, wy - wh / 2 - 60]], 3, '#e9c9a0', 0.8); return p; }
  hole(p, box(wx, wy, ww, wh, no === 1 ? 30 : 0)); if (no !== 1) { const c = no === 2 ? '#d7b877' : no === 4 ? '#cdbf9f' : '#8d6f5e'; for (const b of [box(wx, wy, 11, wh), box(wx, wy, ww, 11)]) { pen(p, b, c, { light }); rim(p, b, 1.5, '#0d1330', 0.7); } } return p;
}
/** What stands outside: 0 night with the moon, 1 the grey-blue before morning with the first gold. */
function sky(no: number): Pic {
  const p = new Pic(660, 460, 0.95), all = box(0, 0, 680, 480), a = rgb(no ? '#8fb4d8' : '#0f1738'), b = rgb(no ? '#ffcf9a' : '#2a3a78'); p.fill(all, (x, y) => { const t = Math.max(0, Math.min(1, (y + 230) / 460 + (soft(x * 0.012, y * 0.06) - 0.5) * 0.35)), g = (noise(x * 0.7, y * 0.7) - 0.5) * 16; return [0, 1, 2].map((i) => a[i] + (b[i] - a[i]) * t + g) as [number, number, number]; });
  if (!no) { for (let i = 0; i < 46; i++) { const x = ((i * 173) % 640) - 320, y = ((i * 97) % 330) - 215; p.fill(circle(x, y, i % 7 ? 1.7 : 3), '#fff2cf', 0.5 + (i % 4) * 0.14); } } else for (const [x, y, w] of [[-160, -60, 120], [90, -110, 150], [220, 10, 110]]) for (let i = 0; i < 4; i++) draw(p, curve([[x - w + i * 20, y + i * 11], [x, y - 7 + i * 11], [x + w - i * 24, y + i * 11]], 5, false), 5, '#fff0dc', 0.35);
  return p;
}
/** Roofs, or the land beside the railway, or the wood behind the tent. */
function land(no: number): Pic {
  const p = new Pic(660, 170, 0.95);
  if (no === 0) for (let i = 0; i < 9; i++) { const x = -310 + i * 78, h = 60 + ((i * 53) % 60), s = join([box(x, 85 - h / 2, 84, h), poly([[x - 48, 86 - h], [x, 54 - h], [x + 48, 86 - h]], 1)]); pen(p, s, '#26336a', { under: 0.6, dense: 0.5 }); if (i % 3 === 1) p.fill(box(x - 8, 108 - h, 13, 16), PAL.lamp, 0.9); }
  else if (no === 1) { pen(p, blob([[-420, 120], [-330, 30], [-200, 0], [-60, 34], [70, 10], [220, -14], [330, 30], [420, 120]]), '#24346a', { under: 0.6, dense: 0.5 }); for (let i = 0; i < 7; i++) { const x = -300 + i * 96; draw(p, [[x, 85], [x, 20 + (i * 31) % 26]], 3, '#0d1330', 1); pen(p, circle(x, 14 + (i * 31) % 26, 20 + (i * 7) % 11), '#1c2650', { under: 0.5 }); } for (const x of [-210, 60, 250]) p.fill(box(x, 60, 8, 8), PAL.lamp, 0.8); }
  else for (let i = 0; i < 15; i++) { const x = -320 + i * 46, h = 90 + ((i * 41) % 66); pen(p, poly([[x - 32, 90], [x, 90 - h], [x + 32, 90]], 2), i % 2 ? '#1c2f52' : '#253f60', { under: 0.5, dense: 0.5 }); }
  return p;
}
function lamp(no: number): Pic {
  const p = new Pic(180, 200, 1.6);
  if (no === 1) { const s = blob([[-60, 10], [-40, -30], [40, -30], [60, 10]]); pen(p, s, PAL.lamp, { under: 0.1 }); rim(p, s, 2.2, '#7c5330'); } else if (no === 3) { const s = box(0, 20, 54, 84, 14); pen(p, s, PAL.lamp, { under: 0.08 }); rim(p, s, 2.6, '#4a3340'); for (const y of [-26, 66]) put(p, box(0, y, 66, 16, 6), '#6f9a6a'); draw(p, arc(0, -34, 26, 34, 180, 360), 3, '#c9d0dc', 1); } else if (no === 4) { draw(p, [[0, -96], [0, -20]], 3, '#c9d0dc', 1); const s = join([circle(0, 20, 30), box(0, -10, 24, 26, 4)], 8); pen(p, s, '#ffe6ab', { under: 0.05 }); rim(p, s, 2.2, '#7c5330'); draw(p, curve([[-10, 18], [-4, 30], [4, 14], [10, 28]], 4, false), 2, '#d98b3e', 1); } else if (no === 2) { const s = join([circle(0, 14, 44), poly([[-38, -4], [-34, -52], [-6, -26]], 3), poly([[38, -4], [34, -52], [6, -26]], 3)], 4); pen(p, s, PAL.lamp, { under: 0.1 }); rim(p, s, 2.4, '#7c5330'); for (const x of [-15, 15]) draw(p, arc(x, 10, 8, 6, 15, 165, 6), 2.6, '#7c5330'); draw(p, arc(0, 26, 7, 5, 15, 165, 6), 2.4, '#7c5330'); put(p, box(0, 68, 60, 16, 5), '#d7b877'); } else { const s = blob([[-62, 26], [-34, -58], [34, -58], [62, 26], [0, 36]]); put(p, box(0, 62, 14, 60, 4), '#8d6f5e'); put(p, box(0, 90, 74, 14, 5), '#8d6f5e'); pen(p, s, PAL.lamp, { under: 0.1, dir: 85 }); rim(p, s, 2.4, '#7c5330'); }
  return p;
}
const small = (w: number, h: number, fn: (p: Pic) => void, k = 2): (() => Pic) => () => { const p = new Pic(w, h, k); fn(p); return p; };
export const MAKE: Record<string, () => Pic> = {
  up, 'sky.0': () => sky(0), 'sky.1': () => sky(1), light: glow(700, 700, '#ffcf7e', 0.4, 1.7), breath: glow(760, 520, '#ffffff', 0.4, 1.4), dark: () => { const p = new Pic(720, 1280, 0.3), c = rgb('#070b1e'); return p.fill(box(0, 0, 730, 1290), (x, y) => [c[0], c[1], c[2], Math.min(0.72, Math.max(0, Math.hypot(x / 470, (y - 60) / 760) - 0.52) * 1.25)]); },
  moon: small(110, 110, (p) => { const s = cut(circle(0, 0, 40), circle(22, -10, 35)); pen(p, s, PAL.lamp, { under: 0.05 }); }), z: small(70, 74, (p) => { draw(p, [[-20, -24], [20, -24], [-20, 24], [21, 24]], 5, PAL.cream, 1); draw(p, [[-20, -24], [20, -24], [-20, 24], [21, 24]], 3, PAL.cream, 1); }),
  strap: small(80, 190, (p) => { draw(p, [[0, -95], [0, 26]], 7, '#c39a6a', 1); p.fill(ringed(circle(0, 58, 28), 7), PAL.cream); rim(p, circle(0, 58, 35), 1.6, '#4a3340'); rim(p, circle(0, 58, 21), 1.6, '#4a3340'); }), strapon: small(80, 190, (p) => { draw(p, [[0, -95], [0, 26]], 7, '#c39a6a', 1); p.fill(ringed(circle(0, 58, 28), 7), PAL.lamp); rim(p, circle(0, 58, 35), 1.6, '#7c5330'); }),
  ring: small(700, 480, (p) => { p.fill(ringed(oval(0, 0, 330, 220), 4), PAL.lamp, 0.95); }, 0.9), finger: small(100, 120, (p) => { const h = join([line([[0, -44], [0, 6]], 12), box(8, 24, 46, 48, 18), line([[-15, 18], [-24, 4]], 9), circle(16, 4, 10), circle(28, 10, 9)], 6); p.shadow(h, 0, 5, 6, 0.5, '#070b1e'); pen(p, h, PAL.cream, { under: 0.1 }); rim(p, h, 2.2, PAL.night, 1); }),
  puff: small(60, 60, (p) => { const c = rgb(PAL.cream); p.fill(circle(0, 0, 27), (x, y) => [c[0], c[1], c[2], Math.max(0, 1 - Math.hypot(x, y) / 27) * (0.4 + noise(x * 0.4, y * 0.4) * 0.6)]); }, 1), lock: small(60, 60, (p) => { p.fill(cut(circle(0, 0, 19), circle(10, -6, 17)), PAL.slate, 0.8); }), needle: small(150, 60, (p) => { draw(p, [[-62, 14], [58, -12]], 3.4, '#e9edf4', 1); p.fill(ringed(move(oval(0, 0, 10, 4), 58, -12, -12), 1.8), '#e9edf4'); draw(p, curve([[58, -12], [74, 6], [50, 20], [70, 28]], 5, false), 2, PAL.rose, 1); }),
  tassel: small(26, 70, (p) => { for (const x of [-6, -2, 2, 6]) draw(p, [[0, -28], [x, 32]], 2, PAL.lamp, 1); draw(p, [[-5, -16], [5, -16]], 3, PAL.rose, 1); }), hem: small(300, 24, (p) => { pen(p, box(0, 0, 296, 20, 4), PAL.lamp, { under: 0.2 }); for (let i = 0; i < 18; i++) p.fill(circle(-140 + i * 16.5, 0, 2.4), PAL.night, 0.7); }), pause: small(60, 60, (p) => { for (const x of [-9, 9]) p.fill(box(x, 0, 8, 28, 3), PAL.cream); }),
};
for (let i = 0; i < 5; i++) { MAKE['room.' + i] = () => room(i); MAKE['hand.' + i] = () => hand(i); MAKE['who.' + i] = () => face(i); MAKE['lamp.' + i] = () => lamp(i); }
for (let i = 0; i < 4; i++) MAKE['head.' + i] = () => head(i); for (let i = 0; i < 6; i++) MAKE['fist.' + i] = () => fist(i); for (let i = 0; i < 3; i++) { MAKE['body.' + i] = () => body(i); MAKE['land.' + i] = () => land(i); }
for (let i = 0; i < 20; i++) { MAKE['m.' + i] = small(100, 100, M[i]); MAKE['sq.' + i] = () => square(i); }

const made = new Set<string>();
/** The name to use as `image`: the drawn file when there is one, else painted now (once) under a name of its own. */
export function pic(ctx: Ctx, name: string): string { if (PICTURES[name]) return name; const id = 'art.' + name; if (!made.has(id)) { const p = MAKE[name](); paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); made.add(id); } return id; }
