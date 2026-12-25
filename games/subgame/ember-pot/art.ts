// Every picture of the game. Each has a name: if FILES holds a picture of that name it is used, otherwise it is painted here (ink.ts).
// Ink wash in blue-grey fog. Only embers and lit windows are warm. Depth comes from layers that move at different speeds: sky, far ridge, near ridge, trees, path, grass in front.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { below, box, circle, curve, cut, join, line, mix, move, noise, oval, Pic, poly, rgb, soft, SUMI, type Shape } from './ink';

/** Finished picture files by name, e.g. { title: 'pics/title.jpg' }. Empty for now: everything is painted. */
export const FILES: Record<string, string> = {};

export const PAPER = '#dfe6e8', CREAM = '#f3f6f5', INK = '#26323c', SLATE = '#5d7482', MIST = '#a9bac2', DEEP = '#1d2a36', EMBER = '#ef7d33', GOLD = '#ffcf7d';
export const W = 1280, H = 720, FULLW = 1700, FULLH = 980;

const edge = (c: string, w = 2): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: CREAM, color2: '#dbe4e7', radius: 8, edge: 4, edgeColor: '#8a9ca6', gloss: 0, highlight: 0, border: edge(INK), text: { size: 30, color: INK } },
  buttons: {
    primary: { color: '#f6b36a', color2: '#ec8f48', edgeColor: '#9c4d1e', border: edge('#3a2418'), text: { color: '#2c1a10' } },
    dull: { color: '#b9c5ca', color2: '#b9c5ca', edgeColor: '#92a1a8', border: edge('#6f7f88'), text: { color: '#4f5e67' } },
    dark: { color: '#2b3b48', color2: '#22303c', edgeColor: '#121b24', border: edge('#8fa3ae'), text: { color: CREAM } },
  },
  panel: { color: CREAM, color2: '#e3eaec', radius: 8, edge: 0, highlight: 0, border: edge(INK) },
  panels: {
    card: { color: CREAM, color2: '#e6edee', radius: 8, highlight: 0, edge: 0, border: edge(SLATE) }, pick: { color: '#fbe7c8', color2: '#f7dcb2', radius: 8, highlight: 0, edge: 0, border: edge('#c0672c', 4) }, off: { color: '#b4c1c7', color2: '#b4c1c7', radius: 8, highlight: 0, edge: 0, border: edge('#8496a0') },
    veil: { color: '#e4ebedf5', color2: '#d3dde1f5', radius: 0, highlight: 0, edge: 0 }, chip: { color: '#1c2934e0', color2: '#1c2934e0', radius: 10, highlight: 0, edge: 0 }, strip: { color: '#1c2934c4', color2: '#1c2934c4', radius: 16, highlight: 0, edge: 0 }, lit: { color: '#4a3324f0', color2: '#4a3324f0', radius: 12, highlight: 0, edge: 0, border: edge(EMBER, 3) },
    hole: { color: '#0f1921', color2: '#0f1921', radius: 10, highlight: 0, edge: 0, border: edge('#6f8592') },
  },
  dialog: { title: { color: INK }, text: { color: INK } },
};

type Draw = (p: Pic) => void; type P2 = [number, number];
interface Item { size: [number, number]; draw: Draw; k: number }
const PICS: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: Draw, k = 1.5): void => { PICS[name] = { size: [w, h], draw: draw, k: k }; };
const c3 = (l: P2[], n = 5): Shape => poly(curve(l, n));
const mirror = (s: Shape): Shape => join([s, { d: (x, y) => s.d(-x, y), box: [-s.box[2], s.box[1], -s.box[0], s.box[3]] }]);
const arc = (l: P2[], n = 5): P2[] => curve(l, n, false);
const whole = box(0, 0, 4000, 4000);
/** Points of a ridge from left to right, flat at both ends so that it can be laid beside its mirror image. */
const ridge = (y: number, high: number, seed: number, rough = 1, step = 26): P2[] => { const l: P2[] = []; for (let x = -880; x <= 880; x += step) { const n = noise(x * 0.0042 + seed, seed) * 0.72 + noise(x * 0.017 * rough + seed * 3, 2.5) * 0.28; l.push([x, y - high * (n * 1.5 - 0.4)]); } return l; };

// ───────── The land, layer by layer ─────────
// 0 slope, 1 forest, 2 stone, 3 water and meadow, 4 snow. Every layer is laid beside its mirror image, again and again.

const TINT = ['#7f97a3', '#6e8a92', '#8593a0', '#7c98a8', '#94a6b4'];
for (let g = 0; g < 5; g++) {
  add('sky' + g, FULLW, FULLH, (p) => {
    const top = rgb(mix(TINT[g], '#53697a', 0.35)), low = rgb(mix(TINT[g], '#eef2f2', 0.72));
    p.fill(whole, (x, y) => { const t = Math.max(0, Math.min(1, (y + 420) / 620)), n = (soft(x * 0.004, y * 0.009) - 0.5) * 34 + (noise(x * 0.7, y * 0.7) - 0.5) * 5; return [top[0] + (low[0] - top[0]) * t + n, top[1] + (low[1] - top[1]) * t + n, top[2] + (low[2] - top[2]) * t + n]; });
    p.wash(below(0, FULLW, 700, ridge(-60, 230, 4 + g, g === 4 || g === 2 ? 2 : 0.6)), mix(TINT[g], '#4d6472', 0.3), { tone: 0.5, fade: [-190, 130], pool: 0.1 });
  }, 0.55);
  add('far' + g, FULLW, 460, (p) => {
    const l = ridge(g === 3 ? 10 : -50, g === 2 || g === 4 ? 210 : 130, 11 + g * 5, g === 2 ? 3 : g === 4 ? 2 : 0.8), s = below(0, FULLW, 300, l); p.wash(s, mix(TINT[g], '#34495a', 0.62), { tone: 0.78, fade: [-110, 190] });
    if (g === 4 || g === 2) for (let i = 2; i < l.length - 2; i += 2) p.brush(arc([[l[i][0], l[i][1] + 6], [l[i][0] + 12, l[i][1] + 34], [l[i][0] + (i % 4 ? 26 : -4), l[i][1] + 66 + (i % 5) * 12]]), 2.4, g === 4 ? '#eaf0f2' : '#4b5d69', 0.6, 0.55);
    if (g === 1 || g === 0) for (let i = 1; i < 70; i++) { const x = -850 + i * 24.6, q = Math.max(0, Math.min(l.length - 1, Math.round((x + 880) / 26))), y = l[q][1], h = 26 + (i * 37) % 30; if (g === 0 && i % 3) continue; p.wash(poly([[x - 9, y + 12], [x, y - h], [x + 9, y + 12]], 2), '#3d5361', { tone: 0.72, pool: 0, fade: [y - h, y + 40] }); }
  }, 0.7);
  add('near' + g, FULLW, 420, (p) => {
    const l = ridge(40, 80, 31 + g * 7, 0.7), s = below(0, FULLW, 260, l); p.wash(s, mix(TINT[g], '#22343f', 0.72), { tone: 0.86, fade: [0, 230] });
    for (let i = 0; i < 46; i++) { const x = -840 + i * 37 + (i * 53) % 20, q = Math.max(0, Math.min(l.length - 1, Math.round((x + 880) / 26))), y = l[q][1]; if (g === 1) pine(p, x, y + 20, 74 + (i * 29) % 60, 0.8); else if (g === 0 && i % 3 === 0) bare(p, x, y + 14, 60 + (i * 31) % 40, 0.7, i); else if (g === 3) { for (let q2 = 0; q2 < 4; q2++) p.brush([[x + q2 * 6, y + 14], [x + q2 * 6 + 6 - q2 * 3, y - 20 - (i * 7 + q2 * 13) % 26]], 1.7, '#33474f', 0.4, 0.7); } else if (g === 2 && i % 4 === 0) p.sk(c3([[x - 30, y + 24], [x - 22, y - 16], [x, y - 40 - i % 9 * 3], [x + 22, y - 12], [x + 32, y + 24]]), '#5c6d78', { tone: 0.9 }); else if (g === 4 && i % 3 === 0) p.wash(oval(x, y + 6, 46, 16), '#eef3f4', { tone: 1, solid: true, pool: 0 }); }
  }, 0.8);
  add('path' + g, FULLW, 460, (p) => {
    const l = ridge(-196, 14, 51 + g, 0.8), s = below(0, FULLW, 260, l), base = ['#6e7b76', '#5b6b64', '#7d868b', '#5f7466', '#dfe7ea'][g]; p.wash(s, base, { tone: 0.96, solid: true, vary: 0.42 });
    // The trodden part: lighter, wet, with a brush edge above and below.
    const road = ['#a9ada4', '#97a098', '#b0b6b8', '#8d7a63', '#c3d0d6'][g]; p.wash(cut(below(-176, FULLW, 260), below(-88, FULLW, 260, ridge(-88, 16, 61 + g, 0.8))), road, { tone: 0.9, solid: true, vary: 0.3 });
    for (let i = 0; i < 60; i++) { const x = -845 + i * 29, y = -166 + (i * 47) % 74; if (g === 3) continue; if (i % 4 === 0) p.sk(oval(x, y, 9 + (i * 13) % 15, 4 + (i * 7) % 5), g === 4 ? '#f2f6f7' : '#8d999c', { tone: 0.8, w: 0.8 }); if (i % 3 === 0) p.brush([[x - 20, y + 9], [x + 26, y + 9]], 1.6, '#eef4f5', 0.4, 0.55); }
    if (g === 3) for (let x = -850; x < 860; x += 44) { p.sk(poly([[x - 21, -172], [x + 20, -172], [x + 16, -96], [x - 25, -96]], 1), (x / 44) % 2 ? '#8f8274' : '#9d9183', { w: 1.4 }); p.brush([[x - 10, -160], [x - 13, -104]], 1.1, '#5d5348', 0.5, 0.5); }
    if (g === 2) for (let i = 0; i < 22; i++) p.sk(box(-820 + i * 78, -128 + (i % 3) * 14, 66, 30, 8), '#9aa4a8', { w: 1.4, tone: 0.9 });
    for (let i = 0; i < 120; i++) { const x = -848 + i * 14.3, y = i % 2 ? -178 : -76 + (i * 31) % 40; if (g === 4 && i % 4) continue; p.brush([[x, y], [x + (i % 3 - 1) * 7, y - 12 - (i * 17) % 16]], 1.8, g === 4 ? '#7d8b92' : '#3f5148', 0.3, 0.75); }
    for (let i = 0; i < 30; i++) p.brush(arc([[-830 + i * 57, 10 + (i * 61) % 190], [-800 + i * 57, 4 + (i * 61) % 190], [-760 + i * 57, 14 + (i * 61) % 190]]), 2, g === 4 ? '#a9b9c1' : '#3d4d49', 0.4, 0.45);
  }, 0.9);
}
add('ice', FULLW, 460, (p) => {
  p.wash(below(-190, FULLW, 260), '#7fa0ae', { tone: 0.96, solid: true, vary: 0.35 }); p.wash(cut(below(-176, FULLW, 260), below(-80, FULLW, 260)), '#c5d9df', { tone: 0.95, solid: true, vary: 0.2, pool: 0 });
  for (let i = 0; i < 26; i++) { const x = -830 + i * 66, y = -160 + (i * 59) % 330; p.brush(arc([[x, y], [x + 30, y + 14 - (i % 5) * 7], [x + 58, y + 4], [x + 96, y + 20 - (i % 3) * 16]]), 1.6, '#f4fafb', 0.4, 0.8); p.brush([[x + 30, y + 14 - (i % 5) * 7], [x + 44, y + 40]], 1.2, '#f4fafb', 0.3, 0.7); }
}, 0.8);

function pine(p: Pic, x: number, y: number, h: number, tone = 0.9, dark = '#2b3f49'): void { const n = h > 150 ? 17 : 8; p.wash(poly([[x - h * 0.17, y - h * 0.12], [x, y - h * 0.97], [x + h * 0.17, y - h * 0.12]], 2), dark, { tone: tone * 0.5, pool: 0, vary: 0.9 }); p.brush([[x, y], [x, y - h]], h > 150 ? 4.6 : 2.4, dark, 1, tone); for (let i = 0; i < n; i++) { const t = i / n, yy = y - h * (0.13 + 0.85 * t), w = (h * 0.27 * (1 - t) + 3) * (0.8 + 0.4 * noise(i * 1.7 + x, 3)); for (const d of [-1, 1]) p.brush(arc([[x, yy - 3], [x + d * w * 0.55, yy + 2], [x + d * w, yy + h * 0.035 + 3]], 3), (h > 150 ? 7.5 : 3.8) * (1.15 - t), dark, 0.7, tone * 0.85); } }
function bare(p: Pic, x: number, y: number, h: number, tone = 0.9, seed = 0, dark = '#33454f'): void {
  const go = (a: number, b: number, l: number, deg: number, w: number, n: number): void => { const t = (deg * Math.PI) / 180, u = a + Math.cos(t) * l, v = b - Math.sin(t) * l; p.brush(arc([[a, b], [(a + u) / 2 + 3, (b + v) / 2], [u, v]], 3), w, dark, w * 0.6, tone); if (n) for (const d of [-1, 1]) go(u, v, l * (0.62 + 0.14 * soft(seed + n * 3.3, d * 5 + a * 0.1)), deg + d * (20 + 22 * soft(seed * 1.7 + n, d + b * 0.1)), w * 0.6, n - 1); };
  go(x, y, h * 0.42, 86 + (seed % 3) * 5, h * 0.045, 4);
}
add('pine', 240, 420, (p) => { pine(p, 0, 196, 380, 0.95); p.wash(oval(0, 198, 70, 9), '#33454d', { tone: 0.5, soft: 8 }); }, 1);
add('pine2', 170, 300, (p) => { pine(p, 0, 140, 260, 0.9, '#3a515c'); }, 1);
add('bare', 340, 400, (p) => { bare(p, 0, 190, 330, 0.92, 2); p.wash(oval(0, 192, 60, 8), '#33454d', { tone: 0.5, soft: 8 }); }, 1);
add('bare2', 300, 340, (p) => { bare(p, 0, 160, 280, 0.85, 7, '#465a66'); }, 1);
add('rock', 260, 220, (p) => { p.sk(c3([[-110, 96], [-96, 20], [-40, -70], [14, -92], [66, -40], [108, 30], [116, 98]]), '#7a8a93', { w: 2.4 }); for (const [x, y, l] of [[-40, -40, 70], [10, -70, 96], [52, -20, 66]]) p.brush(arc([[x, y], [x + 12, y + l * 0.4], [x - 2, y + l]]), 3, '#46565f', 0.8, 0.7); p.wash(c3([[-60, -34], [-24, -66], [10, -84], [-6, -40], [-50, -10]]), '#8aa083', { tone: 0.6 }); }, 1);
add('snowrock', 260, 220, (p) => { p.sk(c3([[-110, 96], [-96, 20], [-40, -70], [14, -92], [66, -40], [108, 30], [116, 98]]), '#8496a0', { w: 2.4 }); p.sk(c3([[-100, 10], [-44, -74], [14, -98], [70, -46], [90, -8], [40, -30], [0, -40], [-40, -8]]), '#f6f9f9', { tone: 0.9 }); }, 1);
add('reed', 180, 260, (p) => { for (let i = 0; i < 15; i++) { const x = -66 + i * 9.4, h = 150 + (i * 47) % 70; p.brush(arc([[x, 124], [x + 4, 124 - h * 0.6], [x + 14, 124 - h]]), 2.2, '#465b58', 0.5, 0.85); if (i % 3 === 0) p.brush([[x + 13, 128 - h], [x + 18, 104 - h]], 4.4, '#6a6156', 2, 0.9); } }, 1);
for (let i = 0; i < 4; i++) add('front' + i, 260, 150, (p) => { if (i === 3) { p.wash(c3([[-126, 74], [-70, 6], [0, -14], [70, 10], [126, 74]]), '#e9f0f2', { tone: 0.95, solid: true }); return; } for (let q = 0; q < 26; q++) { const x = -112 + q * 9, h = 46 + (q * 41 + i * 17) % 70; p.brush(arc([[x, 74], [x + 3, 74 - h * 0.6], [x + (q % 2 ? 16 : -14), 74 - h]]), 2.8, '#1d2b30', 0.4, 0.95); } if (i === 1) p.wash(c3([[-60, 76], [-40, 20], [6, 4], [48, 26], [66, 76]]), '#202e35', { tone: 0.95 }); }, 1);
add('mist', 900, 240, (p) => p.fill(oval(0, 0, 440, 110), (x, y) => { const t = Math.max(0, 1 - Math.hypot(x / 440, y / 112)); return [226, 234, 236, 0.75 * t * t * (0.6 + 0.8 * soft(x * 0.008, y * 0.02))]; }), 0.35);
add('rain', FULLW, FULLH, (p) => { for (let i = 0; i < 230; i++) { const x = -840 + (i * 379) % 1690, y = -480 + (i * 211) % 940, l = 26 + (i * 13) % 40; p.brush([[x, y], [x - l * 0.16, y + l]], 1.1, '#f4f8fa', 0.8, 0.66); } }, 0.8);
add('snow', FULLW, FULLH, (p) => { for (let i = 0; i < 170; i++) p.fill(circle(-840 + (i * 379) % 1690, -480 + (i * 211) % 940, 1.6 + (i * 7) % 5 * 0.7), '#f7fafb', 0.8); }, 0.7);
add('gust', 520, 90, (p) => { p.brush(arc([[-240, 16], [-120, -8], [20, 8], [150, -6], [214, -22], [204, -38], [184, -30]]), 2.6, '#f2f7f8', 0.8, 0.75); p.brush(arc([[-170, 34], [-40, 18], [90, 30], [190, 18]]), 1.8, '#f2f7f8', 0.4, 0.6); }, 1);
add('night', 3400, 2300, (p) => p.fill(whole, (x, y) => { const r = Math.hypot(x, y * 1.12) / 430; return [16, 24, 34, Math.min(1, Math.max(0, (r - 0.14) / 0.95)) ** 1.5]; }), 0.12);
add('dusk', FULLW, FULLH, (p) => p.fill(whole, () => [22, 32, 46]), 0.05);
add('frost', W, H, (p) => p.fill(whole, (x, y) => { const e = Math.max(Math.abs(x) / 640, Math.abs(y) / 360), c = Math.hypot(x / 640, y / 360) / 1.41, v = e * 0.62 + c * 0.38, n = soft(x * 0.012, y * 0.012) * 0.5 + Math.abs(soft(x * 0.045, y * 0.045) - 0.5) * 1.1; return [236, 245, 250, Math.max(0, Math.min(1, (v - 0.62 + n * 0.2 - 0.1) * 3.2)) * (0.55 + n * 0.6)]; }), 0.7);
add('glow', 900, 900, (p) => p.fill(circle(0, 0, 446), (x, y) => { const r = Math.hypot(x, y) / 446, t = Math.max(0, 1 - r) ** 2.2; return [255, 150 + 60 * t, 72 + 70 * t, t * 0.9]; }), 0.3);
add('spark', 24, 24, (p) => p.glow(0, 0, 11, '#ffd98a', 1, 1)); add('puff', 120, 90, (p) => p.fill(oval(0, 0, 56, 42), (x, y) => { const t = Math.max(0, 1 - Math.hypot(x / 56, y / 42)); return [238, 243, 245, 0.7 * t]; }), 0.6);

// ───────── The helper with the pot: 260 wide, 340 high, feet at y = 156, walking to the right ─────────

const COAT = '#4f6b7d', CAPE = '#93805c';
/** Where the middle of the pot is, y down. */
export const POT: P2 = [44, 10];
export const GLAZES = ['#a0604a', '#5f86a3', '#7d9468', '#dfe3df'], CORDS = ['#b99f66', '#b8483a', '#8f7c4e', '#59708f'];
function limbs(step: number): { legs: Shape[]; feet: Shape[] } { const A = [[-30, 30], [-12, 14], [26, -28], [12, -12], [0, 2]][step], lift = [0, 10, 0, -10, 0][step]; const one = (dx: number, up: number, back: number): [Shape, Shape] => { const x = back + dx, y = 146 - up; return [line(curve([[back, 84], [back + dx * 0.35 + 7, 114], [x, y - 6]], 5, false), 12, 9), c3([[x - 13, y - 5], [x - 2, y - 12], [x + 14, y - 3], [x + 24, y + 6], [x + 12, y + 11], [x - 13, y + 10]])]; }; const a = one(A[0], Math.max(0, lift), -8), b = one(A[1], Math.max(0, -lift), 8); return { legs: [a[0], b[0]], feet: [a[1], b[1]] }; }
const body = c3([[-34, -58], [-2, -74], [30, -56], [42, -6], [44, 50], [46, 96], [2, 106], [-48, 98], [-52, 40]]), cape = c3([[-36, -66], [0, -84], [28, -66], [34, -24], [14, 8], [-34, 18], [-60, 4], [-52, -30]]), hat = c3([[-62, -114], [-30, -140], [4, -166], [40, -134], [74, -108], [36, -104], [-30, -106]]), face = c3([[-26, -112], [0, -122], [30, -112], [38, -92], [30, -70], [6, -62], [-20, -70], [-30, -92]]), armB = line(curve([[8, -48], [16, -10], [46, 26]], 5, false), 12, 10), potS = join([oval(POT[0], POT[1], 33, 30), box(POT[0], POT[1] - 26, 40, 12, 4)], 4);
/** A round pot with straw round its belly. `x`, `y` is its middle. */
function pot(p: Pic, x: number, y: number, k: number, glaze: number, cord: number): void {
  const at = (s: Shape): Shape => move({ d: (a, b) => s.d(a / k, b / k) * k, box: s.box.map((v) => v * k) as Shape['box'] }, x, y); p.sk(at(join([oval(0, 0, 33, 30), box(0, -26, 40, 12, 4)], 4)), GLAZES[glaze], { w: 1.3 * k }); p.fill(at(oval(0, -30, 17, 5)), '#28170f'); p.brush(arc([[x - 31 * k, y + 2 * k], [x, y + 10 * k], [x + 31 * k, y + 2 * k]]), 2.6 * k, CORDS[cord], 2.2 * k, 1); p.brush(arc([[x - 31 * k, y + 8 * k], [x, y + 16 * k], [x + 31 * k, y + 8 * k]]), 2.2 * k, CORDS[cord], 2 * k, 1); if (cord === 2) p.sk(circle(x + 14 * k, y + 17 * k, 5 * k), '#d9b95a', { w: k }); if (cord === 3) p.brush([[x + 12 * k, y + 14 * k], [x + 15 * k, y + 30 * k]], 2.4 * k, CORDS[3], 1.4 * k, 1); p.brush(arc([[x - 20 * k, y - 14 * k], [x - 26 * k, y - 2 * k], [x - 22 * k, y + 5 * k]]), 2.4 * k, '#f2f5f4', 0.6 * k, 0.5);
}
function helper(p: Pic, step: number, thick: number): void {
  const { legs, feet } = limbs(step); legs.forEach((l, i) => { p.sk(l, i ? '#3c4c58' : '#33424d', { w: 1.2 }); p.sk(feet[i], '#6d5a48', { w: 1.3 }); }); p.sk(body, COAT, { w: 1.8 }); for (const x of [-26, -4, 20]) p.brush(arc([[x, 24], [x - 3, 60], [x + 2, 94]]), 1.8, '#2e4351', 0.5, 0.7); if (thick) p.brush(arc([[-48, 92], [0, 100], [44, 90]]), 6, thick > 1 ? '#c9b48c' : '#b0a17e', 5, 0.9);
  p.sk(cape, CAPE, { w: 1.8 }); for (let i = 0; i < 12; i++) p.brush([[-40 + i * 6, -58 - (i < 6 ? i : 11 - i) * 3], [-54 + i * 7.4, 4 - Math.abs(i - 4) * 3]], 1.5, i % 2 ? '#5f5238' : '#c3b184', 0.4, 0.8);
  p.sk(face, '#e9d3bd', { w: 1.5 }); p.wash(oval(24, -78, 8, 5), '#d98f74', { tone: 0.5, soft: 3 }); p.fill(oval(23, -93, 3, 4.4), INK); p.brush([[17, -101], [29, -100]], 1.4, INK, 0.7); p.brush(arc([[22, -76], [27, -73], [32, -76]]), 1.3, '#7a4434', 0.8); p.sk(c3([[-32, -108], [-6, -116], [4, -98], [-8, -70], [-30, -64], [-38, -86]]), '#2c333a', { w: 1 });
  p.sk(c3([[-28, -70], [4, -60], [34, -70], [32, -54], [2, -46], [-30, -54]]), '#d5dde0', { w: 1.4 }); p.sk(hat, '#c2ab78', { w: 1.8 }); for (let i = -3; i < 4; i++) p.brush([[4 + i * 2, -162], [i * 17, -109]], 1.2, '#7f6c43', 0.4, 0.7);
}
for (let t = 0; t < 2; t++) for (let i = 0; i < 5; i++) add(`me${t}-${i}`, 260, 340, (p) => helper(p, i, t));
for (let i = 0; i < 4; i++) for (let c = 0; c < 4; c++) add(`pot${i}${c}`, 100, 100, (p) => pot(p, 0, 6, 1, i, c), 2);
// Hands and sleeves go over the pot; the lid lies between, at one of three heights.
add('arms', 260, 340, (p) => { p.sk(armB, '#5b7a8d', { w: 1.6 }); p.sk(circle(52, 28, 9), '#e9d3bd', { w: 1.2 }); p.sk(oval(76, 6, 7, 10), '#e9d3bd', { w: 1.2 }); });
add('lid', 60, 30, (p) => { p.sk(join([oval(0, 5, 24, 6), oval(0, 0, 14, 5)], 4), '#8a6a50', { w: 1.3 }); p.sk(circle(0, -7, 4), '#8a6a50', { w: 1 }); }, 2);
add('fire', 60, 40, (p) => { p.glow(0, 6, 26, '#ff9a3f', 0.9, 1.1); for (const [x, y, r] of [[-9, 8, 6], [2, 6, 7], [11, 9, 5]]) p.fill(circle(x, y, r), '#ffb14e'); for (const [x, y, r] of [[-8, 7, 3], [3, 5, 3.6]]) p.fill(circle(x, y, r), '#fff0b8'); }, 2);
/** What the embers light: the same outline, warm on the side of the pot. */
add('lit', 260, 340, (p) => { const { legs, feet } = limbs(4), s = join([body, cape, hat, face, armB, ...legs, ...feet, potS]); p.fill(s, (x, y) => { const r = Math.hypot(x - POT[0], y - POT[1] + 24) / 150, t = Math.max(0, 1 - r); return [255, 150 + 60 * t, 70 + 40 * t, t ** 1.4 * 0.85]; }); }, 1);
add('lampman', 220, 340, (p) => { const { legs, feet } = limbs(0); legs.forEach((l, i) => { p.sk(l, '#4a4640', { w: 1.2 }); p.sk(feet[i], '#3c352d', { w: 1.2 }); }); p.sk(c3([[-32, -56], [0, -72], [30, -56], [46, 30], [48, 108], [0, 116], [-50, 108], [-46, 20]]), '#6d6a66', { w: 1.8 }); p.sk(circle(4, -92, 27), '#e2c9b0', { w: 1.5 }); p.sk(c3([[-20, -84], [6, -76], [32, -84], [26, -50], [8, -34], [-12, -52]]), '#eef1f1', { w: 1.3 }); p.fill(oval(16, -96, 2.6, 3.4), INK); p.sk(c3([[-30, -102], [-14, -126], [18, -126], [34, -104], [2, -110]]), '#46525a', { w: 1.6 }); p.sk(line([[16, -40], [58, -18]], 11, 9), '#7c7974', { w: 1.4 }); p.brush([[62, -20], [62, 6]], 1.8, INK, 1.6); p.glow(62, 28, 44, '#ffb95a', 0.9, 1.4); p.sk(box(62, 26, 26, 38, 6), '#ffd78f', { w: 2, tone: 1 }); });

// ───────── Things at the roadside and in the bag ─────────

const thing: Draw[] = [
  (p) => { p.sk(c3([[-32, 18], [-28, -8], [-10, -20], [12, -16], [30, -4], [34, 18], [0, 24]]), '#8fa06a', { w: 1.8 }); for (let i = 0; i < 9; i++) p.brush(arc([[-24 + i * 6, 12], [-24 + i * 6 + 2, 0], [-20 + i * 6, -8 + (i % 3) * 5]]), 2, '#56683c', 0.6, 0.8); },
  (p) => { for (const [a, b, c, d, w] of [[-36, 16, 34, -14, 5], [-30, -8, 32, 14, 4.4], [2, 0, 18, -24, 2.6], [-14, 6, -20, 26, 2.4]]) { p.fill(line([[a, b], [c, d]], w + 1.4, w * 0.7 + 1.2), INK); p.fill(line([[a, b], [c, d]], w, w * 0.7), '#a5835a'); } p.brush([[-30, 12], [26, -10]], 1.4, '#e0c79c', 0.5); },
  (p) => { p.sk(c3([[-28, 14], [-22, -14], [-2, -22], [22, -14], [30, 10], [10, 22], [-14, 22]]), '#4a3a34', { w: 1.8 }); p.wash(c3([[-10, -14], [10, -16], [16, 0], [2, 8], [-8, 0]]), '#e09a45', { tone: 0.95 }); p.brush(arc([[14, 0], [18, 14], [12, 20]]), 4, '#f0b35c', 2, 0.95); },
  (p) => { for (const [a, b, c, d, w] of [[-36, 10, 34, -8, 5.4], [-26, -10, 30, 14, 4.4]]) { p.fill(line([[a, b], [c, d]], w + 1.4, w * 0.7 + 1.2), INK); p.fill(line([[a, b], [c, d]], w, w * 0.7), '#5f6a6b'); } for (const [x, y] of [[-20, 18], [6, 16], [26, 10]]) { p.sk(c3([[x, y - 7], [x + 5, y + 4], [x, y + 9], [x - 5, y + 4]]), '#9fc3d6', { w: 1 }); } },
];
thing.forEach((d, i) => add('fuel' + i, 90, 64, d, 2));
add('cairn', 110, 120, (p) => { for (const [y, rx, ry] of [[44, 40, 15], [22, 32, 13], [2, 24, 12], [-16, 16, 9], [-30, 9, 7]]) p.sk(oval((y * 7) % 5, y, rx, ry), y % 4 ? '#8d9aa1' : '#a7b2b7', { w: 1.8 }); p.wash(oval(-14, 34, 16, 6), '#7f9668', { tone: 0.7 }); });

const S: Record<string, [number, number, Draw]> = {
  shrine: [150, 170, (p) => { p.sk(box(0, 34, 70, 80, 3), '#8b96a0'); p.fill(box(0, 36, 40, 50, 3), '#26323c'); p.sk(circle(0, 26, 11), '#b9c3c7'); p.sk(c3([[-13, 60], [-10, 36], [10, 36], [13, 60]]), '#b9c3c7'); p.wash(box(0, 44, 22, 7, 2), '#b8483a', { tone: 0.8 }); p.sk(poly([[-62, -4], [0, -46], [62, -4]], 3), '#5f6d77', { w: 2 }); p.sk(oval(0, 76, 9, 4), '#d9b98a', { w: 1 }); }],
  cart: [230, 150, (p) => { p.sk(box(10, 4, 150, 22, 3), '#8f8067'); p.brush([[-60, 4], [-112, 34]], 5, '#6d604b', 4); for (const x of [-20, 50]) p.brush([[x, -8], [x, -34]], 4, '#6d604b', 3); p.brush([[-56, -32], [88, -34]], 4, '#6d604b', 3); const w = circle(22, 34, 34); p.fill({ d: (x, y) => Math.abs(w.d(x, y)) - 4, box: w.box }, '#4f4638'); for (let i = 0; i < 4; i++) { const a = (i * Math.PI) / 4; p.brush([[22 - Math.cos(a) * 32, 34 - Math.sin(a) * 32], [22 + Math.cos(a) * 32, 34 + Math.sin(a) * 32]], 2, '#4f4638', 2); } }],
  sign: [150, 180, (p) => { p.brush([[0, 86], [-3, -70]], 7, '#6d604b', 6); p.sk(poly([[-56, -52], [36, -58], [58, -38], [36, -18], [-56, -20]], 2), '#a7977a'); p.brush(arc([[-36, -36], [0, -30], [10, -44], [-4, -54]]), 3, INK, 2.6); p.brush([[-4, -54], [-12, -46]], 3, INK, 2); }],
  boots: [110, 110, (p) => { p.sk(c3([[-22, -46], [16, -46], [16, 10], [40, 26], [42, 44], [-22, 44]]), '#5c6f5c', { w: 2 }); p.fill(oval(-3, -46, 18, 5), '#26323c'); p.brush([[-20, 36], [40, 36]], 2, INK, 2); }],
  frog: [100, 80, (p) => { p.sk(c3([[-34, 26], [-30, -2], [-6, -18], [22, -16], [38, 6], [34, 26]]), '#7f9668'); p.sk(circle(18, -20, 9), '#a5b98a'); p.fill(circle(20, -21, 4), INK); p.sk(oval(-22, 20, 17, 10), '#6d8558'); p.brush(arc([[12, 2], [24, 6], [36, 0]]), 1.6, INK, 1); }],
  scare: [190, 240, (p) => { p.brush([[0, 112], [0, -60]], 6, '#6d604b', 5); p.brush([[-60, -14], [60, -14]], 5, '#6d604b', 4); p.sk(c3([[-50, -24], [50, -24], [44, 6], [26, 8], [30, 64], [-30, 64], [-26, 8], [-44, 6]]), '#76889a'); p.sk(circle(0, -44, 22), '#d3c4a2'); p.fill(circle(-7, -46, 2.6), INK); p.fill(circle(8, -46, 2.6), INK); p.brush([[60, -14], [62, -96]], 3, INK, 3); p.sk(c3([[2, -72], [28, -108], [62, -116], [94, -92], [92, -72], [62, -80], [30, -80]]), '#5a7383'); }],
  fox: [170, 120, (p) => { p.sk(c3([[-70, 40], [-78, 10], [-50, 4], [-30, 22], [-30, 44]]), '#a99a86'); p.sk(c3([[-34, 46], [-30, 0], [0, -18], [20, -14], [22, 46]]), '#9b8b78'); p.sk(poly([[2, -44], [10, -24], [26, -26], [36, -46], [40, -14], [58, 4], [34, 10], [8, -2]], 3), '#a99a86'); p.fill(circle(56, 3, 3.4), INK); p.fill(oval(30, -12, 2.6, 3.6), INK); }],
  lantern: [110, 190, (p) => { p.sk(box(0, 76, 56, 20, 3), '#8d9aa1'); p.sk(box(0, 34, 20, 70, 3), '#9ba7ac'); p.sk(box(0, -14, 50, 34, 3), '#aab5b9'); p.fill(box(0, -14, 20, 20, 2), '#26323c'); p.sk(c3([[-46, -32], [0, -62], [46, -32], [30, -26], [-30, -26]]), '#8d9aa1'); p.sk(circle(0, -66, 7), '#8d9aa1'); }],
  owl: [150, 190, (p) => { p.brush(arc([[-70, 56], [0, 48], [70, 60]]), 7, '#46555c', 4); p.sk(c3([[-32, -40], [0, -56], [32, -40], [36, 20], [0, 50], [-36, 20]]), '#8b8a86'); p.sk(mirror(circle(14, -22, 13)), '#e8ebe8'); p.fill(circle(-14, -22, 6), INK); p.brush([[5, -22], [23, -22]], 2.4, INK, 2); p.sk(poly([[-4, -14], [4, -14], [0, -4]], 1), '#c9a557', { w: 1 }); for (let i = 0; i < 5; i++) p.brush([[-18 + i * 9, 6], [-16 + i * 9, 18]], 2, '#4c5154', 1); }],
  stump: [170, 110, (p) => { p.sk(c3([[-56, 44], [-46, -8], [46, -8], [58, 44], [0, 50]]), '#7d6f5a'); p.sk(oval(0, -10, 48, 15), '#b9a988'); for (let i = 0; i < 5; i++) p.sk(oval(-26 + i * 13, -14 + (i * 7) % 9, 5, 3.4), i % 2 ? '#26323c' : '#f3f6f5', { w: 1, tone: 1 }); }],
  mush: [150, 100, (p) => { for (const [x, h] of [[-44, 44], [-8, 60], [32, 38]]) { p.sk(box(x, 40 - h / 2, 13, h, 5), '#e3dccb', { w: 1.4 }); p.sk(c3([[x - 24, 42 - h], [x, 18 - h], [x + 24, 42 - h], [x, 46 - h]]), '#8f6f5c', { w: 1.6 }); } }],
  swing: [190, 230, (p) => { for (const d of [-1, 1]) p.brush([[d * 74, 104], [d * 52, -96]], 6, '#5d5446', 5); p.brush([[-66, -94], [66, -94]], 6, '#5d5446', 5); for (const x of [-20, 20]) p.brush([[x, -92], [x, 40]], 1.6, INK, 1.6); p.sk(box(0, 42, 54, 9, 2), '#a08f70'); }],
  tools: [170, 120, (p) => { p.sk(box(-10, 32, 120, 34, 4), '#8d9aa1'); p.brush([[-60, 40], [-10, -44]], 5, '#7d6a4e', 4); p.sk(box(-8, -44, 40, 15, 3), '#5f6d77'); p.sk(c3([[24, -8], [54, -8], [50, 14], [28, 14]]), '#e6ecee'); p.fill(oval(39, -8, 13, 4), '#a8c6d4'); }],
  goat: [170, 200, (p) => { p.sk(c3([[-50, 96], [-40, 20], [0, -4], [40, 24], [48, 96]]), '#7a8a93'); p.sk(c3([[-38, -4], [-34, -36], [10, -42], [26, -30], [24, -6]]), '#dfe5e5'); for (const x of [-28, -16, 10, 20]) p.brush([[x, -8], [x * 0.6, 20]], 4, '#b8c2c5', 3); p.sk(c3([[18, -34], [26, -62], [52, -56], [56, -44], [36, -30]]), '#dfe5e5'); p.brush(arc([[30, -60], [22, -78], [8, -80]]), 4, '#6d6656', 1.4); p.fill(circle(38, -52, 2.6), INK); p.brush([[46, -40], [44, -24]], 3, '#cfd7d8', 1); }],
  flags: [260, 170, (p) => { p.brush([[-112, 80], [-112, -60]], 5, '#6d604b', 4); p.brush([[112, 80], [112, -40]], 5, '#6d604b', 4); p.brush(arc([[-112, -56], [0, -10], [112, -36]]), 1.6, INK, 1.6); for (let i = 0; i < 6; i++) { const x = -84 + i * 34, y = -46 + 34 * (1 - ((x) / 112) ** 2) + 4; p.sk(c3([[x - 11, y], [x + 11, y + 1], [x + 14, y + 30], [x - 5, y + 25]]), ['#7f97a3', '#c8d2d5', '#8f8f86'][i % 3], { w: 1.2 }); } }],
  hole: [170, 170, (p) => { p.sk(c3([[-72, 78], [-60, -20], [-10, -74], [44, -56], [74, 10], [74, 78]]), '#7f8d95'); p.fill(c3([[-16, -14], [6, -30], [24, -10], [18, 14], [-10, 14]]), '#1f2a33'); }],
  heron: [130, 220, (p) => { p.brush([[-6, 104], [-4, 30]], 3, '#5b6468', 2.6); p.brush([[8, 104], [6, 30]], 3, '#5b6468', 2.6); p.sk(c3([[-46, 40], [-26, -8], [14, -20], [28, 6], [8, 38]]), '#a7b7c0'); p.sk(line(curve([[16, -10], [28, -40], [12, -66], [20, -88]], 6, false), 7, 6), '#cfd9dc', { w: 1.3 }); p.brush([[24, -90], [58, -80]], 3.6, '#6d6656', 1); p.fill(circle(22, -91, 2), INK); p.brush([[16, -94], [-14, -84]], 2.6, INK, 0.6); }],
  boat: [260, 110, (p) => { p.sk(c3([[-114, -14], [-60, -4], [60, -4], [114, -18], [80, 34], [-76, 34]]), '#7d6f5a', { w: 2 }); p.sk(oval(0, 0, 84, 9), '#9fb8c4', { w: 1.2 }); p.brush([[-40, 4], [-74, -46]], 4, '#5d5446', 3); }],
  net: [190, 170, (p) => { p.brush([[-66, 80], [-62, -70]], 5, '#6d604b', 4); p.brush([[66, 80], [62, -70]], 5, '#6d604b', 4); for (let i = 0; i < 8; i++) { p.brush(arc([[-60 + i * 17, -62], [-54 + i * 15, 0], [-42 + i * 12, 46]]), 1.2, '#55646c', 1.2); p.brush(arc([[-60 + i * 2, -58 + i * 14], [0, -48 + i * 15], [60 - i * 2, -58 + i * 14]]), 1.2, '#55646c', 1.2); } p.sk(c3([[-8, 4], [12, -10], [24, 6], [6, 18]]), '#b08e54', { w: 1.2 }); }],
  lily: [150, 90, (p) => { for (const x of [-34, 32]) p.sk(oval(x, 24, 36, 12), '#7d9480', { w: 1.4 }); for (const a of [-50, -25, 0, 25, 50]) p.sk(move(c3([[0, 0], [-9, -20], [0, -38], [9, -20]]), 0, 20, a), '#eef0f2', { w: 1.2 }); p.fill(circle(0, 8, 5), '#d8c078'); }],
  tracks: [230, 80, (p) => { for (let i = 0; i < 4; i++) for (const [a, b, r] of [[0, 0, 6], [13, -9, 5], [13, 9, 5], [28, 0, 4]]) p.wash(oval(-92 + i * 40 + a, b - i * 2, r, r * 0.6), '#7f94a0', { tone: 0.8 }); }],
  snowman: [140, 200, (p) => { p.sk(circle(0, 54, 40), '#f3f7f8'); p.sk(circle(-6, -8, 30), '#f3f7f8'); p.sk(circle(-16, -56, 22), '#f3f7f8'); p.fill(circle(-12, -60, 2.8), INK); p.fill(circle(-24, -60, 2.8), INK); p.brush([[-18, -53], [4, -48]], 4, '#a98f6b', 1); p.sk(c3([[-40, -70], [-36, -92], [-6, -92], [2, -72], [-18, -76]]), '#5f7483'); p.brush([[20, -12], [56, -36]], 3, '#5d5446', 2); }],
  sled: [200, 90, (p) => { p.sk(box(0, -10, 130, 12, 3), '#a08f70'); for (const x of [-40, 40]) p.brush([[x, -6], [x, 20]], 4, '#6d604b', 4); p.brush(arc([[-70, 22], [60, 22], [88, 8], [80, -14]]), 4, '#5d5446', 3); }],
  icicle: [230, 150, (p) => { p.sk(c3([[-108, -66], [108, -66], [104, -34], [40, -26], [-40, -30], [-106, -26]]), '#7a8a93'); for (let i = 0; i < 9; i++) p.sk(poly([[-94 + i * 23, -34], [-78 + i * 23, -34], [-86 + i * 23, -14 + i * 9]], 1), '#d9e8ee', { w: 1.2 }); }],
};
for (const [n, [w, h, d]] of Object.entries(S)) add('s-' + n, w, h, d, 1.2);

// ───────── A village: six houses, dark or lit; the people who stand under the eaves ─────────

const HS = [[210, 190], [180, 210], [230, 180]];
/** Where windows are, relative to the middle of the house, y down. */
export const PANE: P2[] = [[-34, 30], [0, 36], [44, 26]];
function house(p: Pic, i: number): void {
  const [w, h] = HS[i], a = w / 2 - 26, foot = h / 2 - 12, eave = -h / 2 + 78, wall = ['#8e9aa0', '#7f8d95', '#98a0a0'][i]; p.sk(poly([[-a, eave], [a, eave], [a - 4, foot], [-a + 4, foot]], 1), wall, { w: 2 }); for (const x of [-a + 10, a - 10]) p.brush([[x, eave], [x, foot]], 4, '#4a555b', 4, 0.9); p.brush([[-a, foot - 16], [a, foot - 16]], 3, '#59656c', 3, 0.7);
  const top = -h / 2 + 12; p.sk(c3([[-a - 24, eave + 10], [-a * 0.5, eave - 34], [-14, top], [14, top], [a * 0.5, eave - 34], [a + 24, eave + 10], [0, eave - 2]]), ['#45565f', '#5d5a4d', '#4d5b66'][i], { w: 2.4 }); for (let q = -4; q < 5; q++) p.brush(arc([[q * 3, top + 8], [q * a * 0.14, eave - 34], [q * a * 0.25, eave + 2]]), 2, '#2d3b43', 0.6, 0.7);
  const [x, y] = PANE[i]; p.sk(box(x, y, 42, 38, 2), '#1c2731', { w: 2 }); const dx = i === 0 ? 34 : i === 1 ? -44 : -34; p.sk(box(dx, foot - 30, 32, 60, 2), '#39454c', { w: 1.6 }); p.brush([[x, y - 18], [x, y + 18]], 1.6, '#5c6970', 1.6); p.brush([[x - 20, y], [x + 20, y]], 1.6, '#5c6970', 1.6);
}
for (let i = 0; i < 3; i++) { add('house' + i, HS[i][0], HS[i][1], (p) => house(p, i), 1.4); add('snowroof' + i, HS[i][0], HS[i][1], (p) => { const [w, h] = HS[i], a = w / 2 - 26, eave = -h / 2 + 78, top = -h / 2 + 12; p.sk(c3([[-a - 26, eave + 8], [-a * 0.5, eave - 40], [-14, top - 5], [14, top - 5], [a * 0.5, eave - 40], [a + 26, eave + 8], [a * 0.5, eave - 10], [0, eave - 26], [-a * 0.5, eave - 8]]), '#f3f7f8', { w: 1.6 }); }, 1.2); }
add('window', 190, 170, (p) => { p.glow(0, 0, 84, '#ffb14e', 0.75, 1.5); p.fill(box(0, 0, 40, 36, 2), (x, y) => [255, 214 - Math.abs(y) * 1.4, 128 - Math.abs(x)]); p.brush([[0, -18], [0, 18]], 1.8, '#6b3f1e', 1.8, 1); p.brush([[-20, 0], [20, 0]], 1.8, '#6b3f1e', 1.8, 1); }, 1.2);
add('floorlight', 260, 80, (p) => p.fill(oval(0, 0, 126, 36), (x, y) => { const t = Math.max(0, 1 - Math.hypot(x / 126, y / 36)); return [255, 176, 88, 0.6 * t]; }), 0.7); add('rooflamp', 90, 100, (p) => { p.glow(0, 6, 44, '#ffc56b', 0.95, 1.3); p.sk(oval(0, 6, 15, 18), '#ffdb96', { tone: 1, w: 2 }); p.brush([[-9, -13], [9, -13]], 3, '#4a3324', 3); p.brush([[-8, 25], [8, 25]], 3, '#4a3324', 3); p.brush([[0, -14], [0, -40]], 2, INK, 2); });
add('smoke', 90, 150, (p) => { p.wash(line(curve([[0, 66], [12, 30], [-10, -8], [14, -56]], 7, false), 5, 19), '#eef3f4', { tone: 0.6, soft: 11, vary: 0.8 }); }, 0.7);
const HAIR = ['#dfe4e5', '#33393f', '#5a4a3d', '#8d8f8e'], CLOTH = ['#5d7482', '#7a6f86', '#6f8168', '#8a6f5f', '#596273', '#8b8671'];
/** Twelve people from the waist up. */
function folk(p: Pic, i: number): void {
  const old = i % 4 === 0, child = i % 4 === 3, y = child ? 26 : 0, c = CLOTH[i % 6], hair = old ? HAIR[0] : HAIR[1 + (i % 3)], skin = ['#e9d0b8', '#dcb999', '#e4c5ab'][i % 3]; p.sk(c3([[-66, 112], [-56, 52 + y], [-24, 32 + y], [24, 32 + y], [56, 52 + y], [66, 112]]), c, { w: 2 }); p.sk(poly([[-20, 34 + y], [0, 66 + y], [20, 34 + y]], 3), '#e8ecec', { w: 1.4 });
  if (i % 3 === 0) p.sk(c3([[-44, y - 14], [-36, y - 58], [0, y - 74], [36, y - 58], [44, y - 14], [34, y + 30], [-34, y + 30]]), hair, { w: 1.6 }); p.sk(c3([[-32, y - 34], [0, y - 48], [32, y - 34], [35, y - 2], [20, y + 26], [-20, y + 26], [-35, y - 2]]), skin, { w: 1.7 }); p.sk(c3(i % 2 ? [[-37, y - 6], [-34, y - 46], [0, y - 62], [34, y - 46], [37, y - 6], [22, y - 32], [-6, y - 36], [-26, y - 26]] : [[-37, y - 8], [-36, y - 44], [0, y - 60], [36, y - 44], [37, y - 8], [28, y - 34], [-28, y - 34]]), hair, { w: 1.5 });
  for (const x of [-13, 13]) { if (old) p.brush(arc([[x - 6, y - 5], [x, y - 9], [x + 6, y - 5]]), 1.8, INK, 1.4); else p.fill(oval(x, y - 6, child ? 4 : 3.2, child ? 5 : 4), INK); } p.brush(arc([[-9, y + 11], [0, y + 16], [10, y + 11]]), 1.9, '#7a4434', 1.2); p.wash(mirror(oval(21, y + 5, 8, 5)), '#d58c70', { tone: 0.45, soft: 3 });
  if (i === 1 || i === 8) p.sk(c3([[-42, y - 30], [-30, y - 60], [0, y - 70], [30, y - 60], [42, y - 30], [0, y - 38]]), '#c2ab78', { w: 1.6 }); if (i === 4 || i === 10) p.sk(c3([[-22, y + 10], [0, y + 6], [22, y + 10], [14, y + 40], [0, y + 50], [-14, y + 40]]), '#eef1f1', { w: 1.3 }); if (i === 5) p.sk(c3([[-38, 46], [0, 60], [38, 46], [32, 70], [0, 78], [-32, 70]]), '#b8574a', { w: 1.4 }); if (i === 6) p.brush([[-34, y - 40], [34, y - 40]], 6, '#8fa9b8', 6, 1); if (child) p.sk(mirror(circle(38, y - 32, 11)), hair, { w: 1.3 });
}
for (let i = 0; i < 12; i++) add('folk' + i, 160, 230, (p) => folk(p, i), 1.3);
for (let i = 0; i < 4; i++) add('stand' + i, 80, 150, (p) => { const c = CLOTH[(i * 2 + 1) % 6], y = i === 3 ? 22 : 0; p.sk(c3([[-18, -22 + y], [0, -30 + y], [18, -22 + y], [25, 60], [0, 66], [-25, 60]]), c, { w: 1.6 }); p.sk(circle(0, -44 + y, 17), '#e4c9ae', { w: 1.3 }); p.sk(c3([[-19, -42 + y], [-15, -60 + y], [0, -66 + y], [15, -60 + y], [19, -42 + y], [8, -54 + y], [-8, -54 + y]]), HAIR[i], { w: 1.2 }); p.fill(circle(-6, -43 + y, 1.9), INK); p.fill(circle(6, -43 + y, 1.9), INK); p.brush(arc([[-17, -10 + y], [0, 4 + y], [17, -10 + y]]), 6, mix(c, '#22303a', 0.3), 6, 1); });
add('potter', 200, 250, (p) => { p.sk(c3([[-84, 122], [-70, 48], [-28, 26], [28, 26], [70, 48], [84, 122]]), '#7b5a4c', { w: 2.2 }); p.sk(c3([[-40, 56], [40, 56], [48, 122], [-48, 122]]), '#c9c2b2', { w: 1.6 }); p.sk(c3([[-36, -36], [0, -52], [36, -36], [40, -2], [22, 30], [-22, 30], [-40, -2]]), '#dcb999', { w: 1.8 }); p.sk(c3([[-44, -10], [-44, -50], [0, -76], [44, -50], [44, -10], [30, -38], [-30, -38]]), '#d3d9da', { w: 1.6 }); p.sk(circle(20, -80, 18), '#d3d9da', { w: 1.5 }); p.brush([[-38, -40], [38, -40]], 8, '#a0604a', 8, 1); for (const x of [-15, 15]) { p.fill(oval(x, -8, 3.2, 3.8), INK); p.brush([[x - 8, -20], [x + 8, -19]], 2, '#8d9292', 1.2); } p.brush(arc([[-10, 13], [2, 17], [14, 11]]), 2, '#7a4434', 1.2); p.wash(oval(-24, 6, 10, 4), '#6b5548', { tone: 0.6 }); });
add('oldman', 200, 250, (p) => { p.sk(c3([[-80, 122], [-68, 50], [-26, 30], [26, 30], [68, 50], [80, 122]]), '#6d6a66', { w: 2.2 }); p.sk(c3([[-34, -32], [0, -46], [34, -32], [38, 0], [20, 30], [-20, 30], [-38, 0]]), '#e2c9b0', { w: 1.8 }); p.sk(c3([[-36, 4], [0, 12], [36, 4], [30, 48], [0, 74], [-30, 48]]), '#eef1f1', { w: 1.6 }); p.sk(c3([[-46, -22], [-34, -64], [34, -64], [46, -22], [0, -34]]), '#46525a', { w: 2 }); for (const x of [-14, 14]) p.brush(arc([[x - 7, -4], [x, -9], [x + 7, -4]]), 2, INK, 1.4); p.glow(72, 88, 44, '#ffb95a', 0.9, 1.4); p.sk(box(72, 88, 26, 40, 6), '#ffd78f', { w: 2, tone: 1 }); });

// ───────── Mountains seen from the potter's door: the map ─────────

/** Where the twelve villages are, y up, on the map. */
export const SPOTS: P2[] = [[-520, -232], [-360, -176], [-196, -206], [-40, -152], [124, -190], [284, -126], [440, -66], [296, 0], [140, 40], [-20, 84], [-190, 122], [-10, 214]];
add('map', FULLW, FULLH, (p) => {
  p.fill(whole, (x, y) => { const n = (soft(x * 0.005, y * 0.005) - 0.5) * 22, t = (y + 490) / 980; return [176 + 44 * t + n, 192 + 36 * t + n, 201 + 30 * t + n]; });
  const layer: [P2[], string, number][] = [[[[-860, -40], [-600, -150], [-420, -120], [-200, -250], [-20, -330], [120, -240], [320, -170], [560, -120], [860, -60]], '#6b808d', -300], [[[-860, 60], [-560, -10], [-300, -80], [-60, -70], [180, -70], [420, 10], [640, 0], [860, 60]], '#5b727f', -80], [[[-860, 210], [-620, 150], [-340, 90], [-60, 80], [200, 90], [460, 40], [700, 90], [860, 160]], '#4b626e', 40], [[[-860, 330], [-520, 280], [-200, 240], [100, 220], [360, 190], [620, 220], [860, 300]], '#40555f', 200]];
  for (const [l, c, y] of layer) p.wash(below(0, FULLW, 600, curve(l, 8, false).map(([a, b]) => [a, b + (noise(a * 0.03, y) - 0.5) * 26])), c, { tone: 0.92, solid: true, fade: [y, y + 330] });
  for (let i = 0; i < 9; i++) p.brush(arc([[-40 + i * 12, -300 + Math.abs(i - 3) * 16], [-60 + i * 20, -250 + i * 6], [-80 + i * 26, -200 + i * 9]]), 3, '#eef3f4', 0.8, 0.7); for (let i = 0; i < 40; i++) pine(p, -820 + i * 42, 330 + (i * 37) % 90, 46 + (i * 13) % 30, 0.7);
  const l = SPOTS.map(([x, y]) => [x, -y + 14] as P2); for (let i = 0; i < l.length - 1; i++) { const [a, b] = l[i], [c, d] = l[i + 1], n = Math.round(Math.hypot(c - a, d - b) / 15); for (let q = 1; q < n; q++) p.fill(circle(a + ((c - a) * q) / n, b + ((d - b) * q) / n + Math.sin((q / n) * Math.PI) * 14, 2.6), '#eef3f4', 0.85); }
}, 0.62);
add('spot0', 110, 80, (p) => { for (const [x, y] of [[-26, 8], [4, -2], [30, 10]]) { p.sk(box(x, y + 10, 24, 18, 1), '#3b4a54', { w: 1.4 }); p.sk(poly([[x - 18, y + 3], [x, y - 14], [x + 18, y + 3]], 2), '#2b3944', { w: 1.4 }); } });
add('spotlamp', 36, 36, (p) => { p.glow(0, 0, 17, '#ffb14e', 0.9, 1.2); p.fill(circle(0, 0, 5), '#ffe3a0'); }); add('flag', 40, 60, (p) => { p.brush([[-10, 26], [-10, -26]], 3, INK, 3); p.sk(poly([[-9, -26], [16, -16], [-9, -5]], 1), EMBER, { w: 1.4, tone: 1 }); });

// ───────── Signs, 64 by 64 ─────────

const icon = (n: string, d: Draw): void => add('i-' + n, 64, 64, d, 2);
icon('rain', (p) => { p.sk(c3([[-24, 0], [-20, -16], [-4, -22], [14, -18], [25, -4], [18, 6], [-16, 7]]), '#a9bcc6'); for (const x of [-12, 2, 16]) p.brush([[x, 12], [x - 4, 27]], 2.8, '#4f86a6', 2, 1); }); icon('wind', (p) => { for (const [y, l] of [[-12, 1], [4, 0.8], [18, 0.6]]) p.brush(arc([[-26, y], [0, y - 2], [20 * l, y], [24 * l, y - 9], [14 * l, y - 11]]), 3.2, '#5e8397', 1.6, 1); });
icon('hand', (p) => p.sk(join([box(0, 10, 30, 28, 9), line([[-10, 4], [-12, -16]], 4), line([[-2, 2], [-2, -22]], 4), line([[7, 2], [8, -19]], 4), line([[13, 8], [22, -5]], 4)], 2), '#ecd2ba'));
icon('coal', (p) => { p.glow(0, 0, 31, '#ff9a3f', 0.85, 1.1); p.sk(c3([[-17, 9], [-14, -10], [4, -16], [18, -4], [14, 14], [-6, 16]]), '#f58a3c', { tone: 1, line: '#5a2413' }); p.fill(c3([[-8, 4], [-4, -6], [6, -7], [9, 3], [0, 8]]), '#ffe39a'); }); icon('ash', (p) => p.sk(c3([[-17, 9], [-14, -10], [4, -16], [18, -4], [14, 14], [-6, 16]]), '#4c5a64', { line: '#8fa3ae' }));
icon('lid0', (p) => { p.sk(join([oval(0, 12, 21, 16), box(0, -3, 26, 8, 2)], 3), '#a0604a'); p.sk(join([oval(0, -10, 18, 5), circle(0, -16, 4)], 3), '#8a6a50'); }); icon('lid1', (p) => { p.sk(join([oval(0, 12, 21, 16), box(0, -3, 26, 8, 2)], 3), '#a0604a'); p.glow(0, -8, 14, '#ff9a3f', 1, 0.8); p.sk(move(join([oval(0, 0, 18, 5), circle(0, -6, 4)], 3), 4, -17, 16), '#8a6a50'); }); icon('lid2', (p) => { p.glow(0, -10, 25, '#ff9a3f', 1, 0.7); p.sk(join([oval(0, 12, 21, 16), box(0, -3, 26, 8, 2)], 3), '#a0604a'); p.fill(oval(0, -6, 11, 4), '#ffe39a'); });
icon('menu', (p) => { for (const y of [-14, 0, 14]) p.brush([[-20, y], [20, y]], 3.6, INK, 2.6, 1); }); icon('back', (p) => p.brush([[14, -20], [-12, 0], [14, 20]], 5, INK, 4, 1)); icon('go', (p) => { p.brush([[-20, 0], [18, 0]], 5, INK, 4, 1); p.brush([[4, -15], [20, 0], [4, 15]], 5, INK, 4, 1); }); icon('stand', (p) => { for (const x of [-9, 9]) p.brush([[x, -17], [x, 17]], 5, INK, 5, 1); });
icon('gift', (p) => { p.sk(c3([[-22, 20], [-20, -4], [0, -10], [20, -4], [22, 20], [0, 24]]), '#cdb98d'); p.brush(arc([[-10, -20], [0, -8], [11, -21]]), 4, '#b8483a', 2.4, 1); p.brush([[-12, -7], [12, -7]], 3, '#b8483a', 3, 1); }); icon('house', (p) => { p.sk(box(0, 10, 34, 26, 1), '#c3cfd4'); p.sk(poly([[-26, 0], [0, -24], [26, 0]], 2), '#45565f'); p.fill(box(0, 11, 12, 12, 1), '#ffc56b'); }); icon('tick', (p) => p.brush([[-17, 0], [-5, 13], [18, -15]], 5.4, '#4e7a4c', 4, 1)); icon('lining', (p) => { p.sk(c3([[-22, -10], [-24, 14], [0, 26], [24, 14], [22, -10], [12, -10], [14, 8], [0, 15], [-14, 8], [-12, -10]]), '#c09373'); }); icon('cloth', (p) => { p.sk(c3([[-24, -14], [0, -20], [24, -14], [20, 20], [8, 15], [-6, 22], [-20, 17]]), '#c9b48c'); for (const x of [-10, 4]) p.brush([[x, -12], [x - 1, 14]], 1.8, '#8d7a54', 1, 1); });
add('ring', 100, 100, (p) => p.fill({ d: (x, y) => Math.abs(box(0, 0, 90, 90, 12).d(x, y)) - 3.4, box: [-50, -50, 50, 50] }, EMBER)); add('point', 70, 90, (p) => { p.sk(join([line([[-6, -34], [0, 4]], 8), box(4, 14, 34, 30, 10)], 7), '#ecd2ba', { w: 2 }); p.sk(box(4, 35, 38, 14, 3), COAT); }); 
/** The open pot from above: `n` embers glow, the others are ash. */
add('deeppot', 460, 460, (p) => { p.sk(circle(0, 0, 214), '#a0604a', { w: 4 }); p.sk(circle(0, 0, 176), '#2a1a12', { w: 3 }); for (let i = 0; i < 60; i++) { const a = i * 2.4, r = 20 * Math.sqrt(i); p.sk(oval(Math.cos(a) * r, Math.sin(a) * r, 15, 11), '#55504d', { w: 1 }); } }, 1);

// ───────── Title and cover ─────────

const sit = (p: Pic, name: string, x: number, y: number, k: number): void => { const o = PICS[name], q = new Pic(o.size[0], o.size[1], p.k * k); o.draw(q); p.stamp(q, x, y); };
function view(p: Pic, x: number, foot: number, k: number): void { sit(p, 'me0-0', x, foot, k); sit(p, 'pot00', x + POT[0] * k, foot + POT[1] * k - 6 * k, k); sit(p, 'fire', x + POT[0] * k, foot + (POT[1] - 34) * k, k); sit(p, 'arms', x, foot, k); sit(p, 'lit', x, foot, k); }
function scene(p: Pic): void { PICS.sky0.draw(p); sit(p, 'far1', 0, -70, 1); sit(p, 'near1', 0, 70, 1); sit(p, 'path0', 0, 330, 1); for (const [n, x, y, k] of [['pine', -700, 10, 1.25], ['pine2', -540, 60, 1.1], ['bare', 660, 0, 1.2], ['pine2', 780, 60, 1.2], ['rock', 560, 170, 1]] as [string, number, number, number][]) sit(p, n, x, y, k); }
add('title', FULLW, FULLH, (p) => { scene(p); sit(p, 'cairn', 700, 236, 1.1); }, 0.75);
add('cover', 1200, 800, (p) => { scene(p); p.fill(whole, (x, y) => { const r = Math.hypot(x + 10, (y - 20) * 1.1) / 520; return [16, 24, 34, Math.min(0.72, Math.max(0, r - 0.2) * 0.8)]; }); for (const [x, y] of [[-430, -150], [-396, -138], [-366, -154], [404, -190], [436, -176], [470, -192], [-120, -230], [-92, -222]]) p.glow(x, y, 26, '#ffc56b', 1, 1.6); sit(p, 'glow', 60, 60, 1.05); view(p, -20, 96, 1.62); sit(p, 'front0', -470, 340, 1.5); sit(p, 'front1', 440, 350, 1.5); }, 1);

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
export function drawn(name: string): Pic { const q = PICS[name], p = new Pic(q.size[0], q.size[1], q.k); q.draw(p); return p; }
const ready = new Set<string>();
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  const size = SIZES[name];
  if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).done(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Forgets the large pictures that are not needed now. */
export function clear(ctx: Ctx, ...keep: string[]): void { for (const n of [...ready]) if (SIZES[n][0] * SIZES[n][1] > 600000 && !keep.includes(n)) { ready.delete(n); paint(ctx).drop(n); } }
void SUMI;
