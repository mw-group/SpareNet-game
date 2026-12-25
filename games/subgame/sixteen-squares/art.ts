// Sixteen Squares of Me, every picture: large dots, four units each, four colours to a quarter. The body is always yellow.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint, type PixelData } from '../../../engine/api/paint';
import { FILES } from './files';
import { tall, wide } from './run';

export const INK = '#1d1838', ME = '#ffd23f', LITE = '#fff0a0', DARK = '#e79a1c', CREAM = '#fff6e0', RED = '#e8503a', MINT = '#2f9e83', FAINT = '#7d7596';
/** Sky, far things, ground, what one stands on. */
export const AREAS = [
  { sky: '#c4ebe4', far: '#8fcfcd', deep: '#1e5165', top: '#f0a852' },
  { sky: '#ffe3b3', far: '#f3b98a', deep: '#74304a', top: '#e8613f' },
  { sky: '#cfcbea', far: '#a29cd0', deep: '#322d63', top: '#49bfa4' },
  { sky: '#ffd0d3', far: '#e39bb4', deep: '#4a3268', top: '#fff0d2' },
];
export const U = 4;
const hex = (c: string): number[] => [1, 3, 5].map((k) => parseInt(c.slice(k, k + 2), 16));
export const blend = (a: string, b: string, k: number): string => { const p = hex(a), q = hex(b); return '#' + p.map((v, i) => Math.round(v + (q[i] - v) * k).toString(16).padStart(2, '0')).join(''); };
/** A small picture made of dots, counted from the upper left corner. */
export class Dots {
  readonly w: number; readonly h: number; private c: string[];
  constructor(w: number, h: number) { this.w = w; this.h = h; this.c = new Array<string>(w * h).fill(''); }
  dot(x: number, y: number, c: string): void { x = Math.round(x); y = Math.round(y); if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.c[y * this.w + x] = c; }
  at(x: number, y: number): string { return x >= 0 && y >= 0 && x < this.w && y < this.h ? this.c[y * this.w + x] : ''; }
  box(x: number, y: number, w: number, h: number, c: string): void { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.dot(x + i, y + j, c); }
  /** A box whose corners are cut in steps. */
  soft(x: number, y: number, w: number, h: number, c: string, r = 2): void { for (let j = 0; j < h; j++) { const e = Math.min(j, h - 1 - j), cut = e < r ? r - e : 0; this.box(x + cut, y + j, w - 2 * cut, 1, c); } }
  disc(x: number, y: number, rx: number, ry: number, c: string): void { for (let j = Math.floor(-ry); j <= ry; j++) for (let i = Math.floor(-rx); i <= rx; i++) if ((i * i) / (rx * rx) + (j * j) / (ry * ry) <= 1) this.dot(x + i, y + j, c); }
  line(x0: number, y0: number, x1: number, y1: number, c: string): void { const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0), 1); for (let i = 0; i <= n; i++) this.dot(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, c); }
  rows(x: number, y: number, rows: string[], ink: Record<string, string>): void { rows.forEach((r, j) => [...r].forEach((k, i) => { if (ink[k]) this.dot(x + i, y + j, ink[k]); })); }
  put(from: Dots, x: number, y: number): void { for (let j = 0; j < from.h; j++) for (let i = 0; i < from.w; i++) { const c = from.at(i, j); if (c) this.dot(x + i, y + j, c); } }
  /** A dark line round everything that is painted. */
  rim(c: string): void { const now = this.c.slice(), on = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < this.w && y < this.h && !!now[y * this.w + x]; for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (!on(x, y) && (on(x - 1, y) || on(x + 1, y) || on(x, y - 1) || on(x, y + 1))) this.dot(x, y, c); }
  pixels(u: number): { data: Uint8ClampedArray; width: number; height: number } {
    const W = this.w * u, H = this.h * u, data = new Uint8ClampedArray(W * H * 4), known = new Map<string, number[]>();
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) {
      const c = this.c[y * this.w + x]; if (!c) continue;
      let v = known.get(c); if (!v) { v = [1, 3, 5, 7].map((k) => parseInt(c.slice(k, k + 2) || 'ff', 16)); known.set(c, v); }
      for (let j = 0; j < u; j++) for (let i = 0; i < u; i++) { const o = ((y * u + j) * W + x * u + i) * 4; data[o] = v[0]; data[o + 1] = v[1]; data[o + 2] = v[2]; data[o + 3] = v[3]; }
    }
    return { data: data, width: W, height: H };
  }
}

interface Item { w: number; h: number; u: number; px: number; draw: (d: Dots) => void }
export const ART: Record<string, Item> = {};
/** w and h in dots; u: units of the screen to a dot; px: pixels painted to a dot. */
const add = (name: string, w: number, h: number, draw: (d: Dots) => void, u = U, px = u): void => { ART[name] = { w: w, h: h, u: u, px: px, draw: draw }; };
const grain = (x: number, y: number): number => { const v = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return v - Math.floor(v); };
const GRID = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const veil = (x: number, y: number, k: number): boolean => GRID[(y & 3) * 4 + (x & 3)] < k * 16;

// ── The one who is walking ──
/** One square of the body, six dots wide. */
export function cell(d: Dots, x: number, y: number, c = ME, l = LITE, k = DARK): void { d.box(x, y, 6, 6, c); d.box(x, y, 5, 1, l); d.box(x, y, 1, 5, l); d.box(x + 5, y + 1, 1, 5, k); d.box(x + 1, y + 5, 5, 1, k); }
export const POSES = ['stand', 'walk0', 'walk1', 'up', 'down', 'brace'] as const;
export type Pose = typeof POSES[number];
export const ME_W = 30, ME_H = 30;
for (let n = 2; n <= 16; n++) for (const pose of POSES) add(`me-${n}-${pose}`, ME_W, ME_H, (d) => {
  const w = wide(n), h = tall(n), x0 = 15 - w * 3, lift = pose.startsWith('walk') ? 1 : 0, y0 = 28 - h * 6 - lift, miss = w * h - n;
  for (let i = 0; i < w; i++) for (let j = 0; j < h; j++) if (i > 0 || j >= miss) cell(d, x0 + i * 6, y0 + j * 6);
  // The face looks out of the front squares; the ones at the back go first.
  const fx = x0 + (w - 1) * 6, fy = y0 + (h > 2 ? 6 : 0), far = w > 2 ? 6 : 3, ex = w > 2 ? fx + 2 : fx + 3, a = ex - far + (w > 2 ? 1 : 0), high = w > 2 ? 3 : 2;
  if (pose === 'brace') { for (const x of [a, ex]) d.box(x, fy + 2, w > 2 ? 3 : 2, 1, INK); } else for (const x of [a, ex]) { d.box(x, fy + (pose === 'up' ? 0 : 1), w > 2 ? 2 : 1, high, INK); if (w > 2) d.dot(x + 1, fy + (pose === 'up' ? 0 : 1), CREAM); }
  if (h > 2) { const m = w > 2 ? a + 3 : fx + 2; if (pose === 'down') d.box(m, fy + 6, 2, 3, INK); else if (pose === 'brace') d.box(m - 1, fy + 5, 3, 1, INK); else { d.box(m - 1, fy + 5, w > 2 ? 4 : 3, 1, INK); if (pose === 'up') d.box(m, fy + 6, 2, 1, RED); } if (w > 2) { d.box(a - 2, fy + 4, 2, 1, '#ff9a6b'); d.box(ex + 1, fy + 4, 2, 1, '#ff9a6b'); } }
  d.rim(INK);
  const foot = (x: number, up: number): void => { d.box(x, 27 - up, w > 1 ? 3 : 2, 2, INK); };
  const l = w > 1 ? x0 + 1 : x0, r = w > 1 ? x0 + w * 6 - 4 : x0 + 4; if (pose === 'walk0') { foot(l, 0); foot(r, 1); } else if (pose === 'walk1') { foot(l, 1); foot(r, 0); } else if (pose === 'up' || pose === 'down') { foot(l, 0); foot(r, 0); }
});
add('bit', 10, 10, (d) => { cell(d, 2, 2); d.dot(4, 4, INK); d.dot(6, 4, INK); d.rim(INK); });
add('stone', 8, 8, (d) => { cell(d, 1, 1); d.rim(INK); });
add('crumb', 2, 2, (d) => d.box(0, 0, 2, 2, ME)); add('drop', 2, 2, (d) => d.box(0, 0, 2, 2, '#ffffff')); add('puff', 3, 3, (d) => { d.box(0, 1, 3, 1, '#ffffff'); d.box(1, 0, 1, 3, '#ffffff'); });

// ── The people of the town, all made of squares ──
const eyes = (d: Dots, x: number, y: number, gap: number): void => { d.box(x, y, 2, 3, INK); d.dot(x + 1, y, CREAM); d.box(x + gap, y, 2, 3, INK); d.dot(x + gap + 1, y, CREAM); };
const crowd = (d: Dots, x: number, y: number, w: number, h: number, c: string, skip: (i: number, j: number) => boolean = () => false): void => { for (let i = 0; i < w; i++) for (let j = 0; j < h; j++) if (!skip(i, j)) cell(d, x + i * 6, y + j * 6, c, blend(c, '#ffffff', 0.35), blend(c, INK, 0.3)); };
export const PEOPLE = ['uncle', 'girl', 'lamp', 'post', 'guard'] as const;
add('p-uncle', 40, 48, (d) => { crowd(d, 5, 9, 5, 6, '#5b8fd6'); eyes(d, 13, 18, 11); d.box(14, 24, 12, 3, CREAM); d.box(12, 25, 3, 3, CREAM); d.box(25, 25, 3, 3, CREAM); d.box(6, 5, 28, 4, '#27507f'); d.box(3, 8, 34, 2, '#27507f'); d.rim(INK); d.box(9, 45, 6, 2, INK); d.box(25, 45, 6, 2, INK); });
add('p-girl', 16, 20, (d) => { cell(d, 5, 11, '#ff8f9c', '#ffc6cb', '#d9596f'); d.box(6, 13, 1, 2, INK); d.box(9, 13, 1, 2, INK); d.box(3, 8, 4, 3, RED); d.box(9, 8, 4, 3, RED); d.box(7, 9, 2, 2, LITE); d.rim(INK); });
add('p-lamp', 34, 34, (d) => { crowd(d, 5, 12, 3, 3, '#7ac58a'); eyes(d, 10, 18, 6); d.box(11, 24, 6, 1, INK); d.box(4, 9, 20, 3, '#3d7a55'); d.box(8, 6, 12, 3, '#3d7a55'); d.box(26, 8, 1, 22, INK); d.box(24, 12, 6, 7, ME); d.box(25, 13, 4, 5, LITE); d.rim(INK); });
add('p-post', 34, 36, (d) => { crowd(d, 5, 10, 4, 4, '#e8503a'); d.box(7, 7, 20, 3, '#b5352c'); d.box(9, 5, 16, 2, '#b5352c'); d.box(8, 14, 18, 4, INK); d.box(12, 15, 8, 3, CREAM); eyes(d, 11, 21, 9); d.box(14, 27, 5, 1, INK); d.rim(INK); });
add('p-guard', 36, 36, (d) => { crowd(d, 6, 14, 4, 3, '#9b7fd1'); eyes(d, 13, 19, 9); d.box(15, 26, 5, 1, INK); d.box(8, 6, 20, 5, INK); d.box(5, 11, 26, 3, '#4a3268'); d.box(16, 7, 4, 3, ME); d.rim(INK); d.box(32, 6, 1, 27, INK); });

// ── Things along the way ──
for (const [n, lean] of [['flag-0', 0], ['flag-1', 1]] as const) add(n, 24, 32, (d) => { const x = (y: number): number => Math.round(7 + lean * (31 - y) * 0.3); for (let y = 3; y < 32; y++) d.box(x(y), y, 2, 1, CREAM); for (let i = 0; i < 11; i++) { const h = 9 - Math.abs(i - 0) * 0.7; d.box(x(4) + 2 + i, 4 + Math.round(i * (0.35 + lean * 0.5)), 1, Math.max(2, Math.round(h)), i % 4 === 3 ? '#b5352c' : RED); } d.rim(INK); });
add('board', 34, 34, (d) => { d.box(15, 20, 4, 14, '#8a5a3c'); d.soft(2, 2, 30, 20, CREAM, 2); d.box(3, 20, 28, 1, '#d8c7a4'); d.rim(INK); });
for (const n of [12, 8, 4]) add('gauge-' + n, 34, 40, (d) => { const w = wide(n), h = tall(n); d.box(15, 30, 4, 10, '#8a5a3c'); d.soft(2, 2, 30, 30, CREAM, 2); for (let i = 0; i < w; i++) for (let j = 0; j < h; j++) d.box(17 - w * 3 + i * 6, 17 - h * 3 + j * 6, 5, 5, i + j & 1 ? '#e79a1c' : '#f3b431'); d.rim(INK); });
add('gate', 48, 60, (d) => { // The end of a walk: a piece of the town wall with an open place in it.
  for (let j = 0; j < 9; j++) for (let i = 0; i < 7; i++) if (!(i > 1 && i < 5 && j > 3)) cell(d, 3 + i * 6, 5 + j * 6, '#8e86b8', '#b6b0d8', '#625a90'); d.box(15, 29, 18, 30, INK); for (const [i, j] of [[1, 1], [5, 2], [3, 0]]) cell(d, 3 + i * 6, 5 + j * 6); d.box(22, 25, 4, 4, ME); d.rim(INK); });
add('streak', 26, 1, (d) => { for (let i = 0; i < 26; i++) if (i > 3 || i % 2) d.dot(i, 0, '#ffffff'); });

// ── Four quarters ──
AREAS.forEach((a, k) => {
  const seam = blend(a.deep, '#000000', 0.18), lift = blend(a.deep, '#ffffff', 0.1), edge = blend(a.top, INK, 0.35), shine = blend(a.top, '#ffffff', 0.45);
  add('top-' + k, 48, 60, (d) => {
    d.box(0, 0, 48, 60, a.deep);
    if (k === 0) { d.box(0, 0, 48, 5, a.top); d.box(0, 0, 48, 1, shine); d.box(0, 5, 48, 1, edge); for (let x = 7; x < 48; x += 12) { d.box(x, 0, 1, 5, edge); d.dot(x - 2, 2, edge); d.dot(x + 2, 2, edge); } for (const x of [4, 28]) { d.box(x, 6, 5, 54, lift); d.box(x + 4, 6, 1, 54, seam); d.box(x, 16, 5, 1, seam); } d.line(9, 8, 27, 26, lift); d.line(9, 9, 27, 27, lift); }
    if (k === 1) { for (let x = 0; x < 48; x++) { const c = x % 8; d.box(x, 0, 1, 6 + (c > 1 && c < 6 ? 1 : 0), c === 7 ? edge : a.top); d.dot(x, 0, shine); } for (let j = 0; j < 4; j++) for (let x = 0; x < 48; x++) { const c = (x + j * 4) % 8; if (c === 7 || (c > 1 && c < 6)) d.dot(x, 11 + j * 5 + (c === 7 ? 0 : 1), seam); } for (const [x, y] of [[6, 36], [30, 36]]) { d.box(x, y, 10, 13, seam); d.box(x + 1, y + 1, 8, 11, blend(a.deep, '#ffd98a', 0.5)); d.box(x + 4, y + 1, 1, 11, seam); d.box(x, y + 6, 10, 1, seam); } }
    if (k === 2) { d.box(0, 0, 48, 4, a.top); d.box(0, 0, 48, 1, shine); d.box(0, 4, 48, 1, edge); for (let x = 0; x < 48; x += 8) d.line(x, 1, x + 3, 3, edge); for (let j = 0; j < 7; j++) { d.box(0, 12 + j * 8, 48, 1, seam); for (let i = 0; i < 4; i++) d.box(i * 12 + (j & 1) * 6, 5 + j * 8, 1, 8, seam); } d.box(0, 26, 48, 3, lift); d.box(0, 29, 48, 1, seam); d.box(20, 24, 4, 7, lift); }
    if (k === 3) { d.box(0, 0, 48, 5, a.top); d.box(0, 5, 48, 1, edge); d.box(0, 6, 48, 2, blend(a.top, a.deep, 0.5)); for (let x = 0; x < 48; x += 16) d.box(x, 0, 1, 5, edge); for (let j = 0; j < 6; j++) { d.box(0, 16 + j * 9, 48, 1, seam); for (let i = 0; i < 3; i++) { const x = i * 16 + (j & 1) * 8; d.box(x, 8 + j * 9, 1, 9, seam); if (grain(i, j) > 0.6) d.box(x + 3, 10 + j * 9, 6, 1, lift); } } }
  });
  add('mass-' + k, 48, 60, (d) => { const c = blend(a.deep, a.far, 0.22), s2 = blend(a.deep, '#000000', 0.05), l2 = blend(c, '#ffffff', 0.12); d.box(0, 0, 48, 60, c); for (let j = 0; j < 10; j++) { d.box(0, j * 6 + 5, 48, 1, s2); for (let i = 0; i < 4; i++) { const x = i * 12 + (j & 1) * 6; d.box(x, j * 6, 1, 5, s2); if (grain(i + k * 9, j) > 0.7) d.box(x + 2, j * 6 + 1, 5, 1, l2); } } if (k !== 2) for (const [x, y] of [[8, 14], [30, 38]]) { d.box(x, y, 11, 14, s2); d.box(x + 1, y + 1, 9, 12, blend(a.deep, '#ffd98a', 0.55)); d.box(x + 5, y, 1, 14, s2); } else for (const y of [20, 50]) { d.box(0, y, 48, 4, l2); d.box(0, y + 4, 48, 1, s2); } });
  add('sky-' + k, 480, 270, (d) => { const b = blend(a.sky, '#ffffff', 0.45); for (let y = 0; y < 270; y++) for (let x = 0; x < 480; x++) d.dot(x, y, veil(x, y, Math.max(0, (y - 110) / 150)) ? b : a.sky); const cl = (x: number, y: number, w: number): void => { d.soft(x, y, w, 7, b, 3); d.soft(x + w * 0.2, y - 5, w * 0.45, 8, b, 3); };
    if (k !== 2) { cl(60, 70, 60); cl(230, 48, 84); cl(380, 92, 56); cl(150, 120, 40); } if (k === 0) d.disc(400, 52, 15, 15, '#fff4c4'); if (k === 1) d.disc(120, 78, 22, 22, '#fff4cf'); if (k === 3) { d.disc(350, 70, 26, 26, '#fff1e0'); for (let i = 0; i < 26; i++) d.dot(grain(i, 3) * 480, grain(i, 8) * 90, '#fff6ea'); }
    if (k === 2) for (let i = 0; i < 6; i++) { const x = i * 84 + 20; d.box(x, 0, 14, 270, blend(a.sky, a.far, 0.35)); d.box(x + 30, 40, 26, 12, '#fff4d0'); d.box(x + 28, 38, 30, 2, a.far); } }, 4, 2);
  add('far-' + k, 480, 110, (d) => {
    const c = a.far, s2 = blend(c, a.deep, 0.16), w2 = blend(c, '#ffffff', 0.4);
    if (k === 0) { d.box(0, 82, 480, 28, blend(c, a.deep, 0.1)); for (let i = 0; i < 40; i++) d.box(grain(i, 1) * 470, 85 + grain(i, 2) * 22, 8, 1, w2); for (const [x, s] of [[40, 1], [210, 0.8], [350, 1.15]]) { const h = Math.round(50 * s); d.box(x, 82 - h, 2, h, c); d.box(x + 3, 80, 34 * s, 5, c); d.box(x - 12, 80, 60 * s, 6, s2); for (let i = 0; i < h - 12; i++) d.box(x + 3, 82 - h + 4 + i, Math.round(i * 0.55), 1, i % 9 === 8 ? s2 : c); } d.box(290, 24, 12, 58, c); d.box(287, 20, 18, 5, s2); d.box(291, 12, 10, 8, w2); d.box(289, 9, 14, 3, s2); d.box(290, 40, 12, 5, w2); d.box(290, 58, 12, 5, w2); }
    if (k === 1) { let x = 0, i = 0; while (x < 480) { const w = Math.min(480 - x, [38, 26, 50, 32][i % 4]), h = [52, 78, 44, 64][(i * 3) % 4]; d.box(x, 110 - h, w, h, i % 2 ? c : s2); for (let j = 0; j < w / 2; j++) d.box(x + j, 110 - h - Math.min(j, 10), w - 2 * j, 1, i % 2 ? c : s2); if (i % 2) { d.box(x + 5, 110 - h - 16, 5, 14, c); } for (let v = 0; v < h - 14; v += 13) for (let u = 5; u < w - 6; u += 10) if (grain(u + x, v) > 0.45) d.box(x + u, 110 - h + 8 + v, 4, 6, w2); x += w; i++; } }
    if (k === 2) { d.box(0, 60, 480, 9, c); d.box(0, 66, 480, 3, s2); d.box(0, 86, 480, 6, c); for (let x = 20; x < 480; x += 60) { d.box(x, 0, 9, 110, c); d.box(x + 7, 0, 2, 110, s2); d.box(x - 2, 57, 13, 15, s2); } for (let x = 50; x < 480; x += 120) { d.disc(x, 88, 12, 12, s2); d.disc(x, 88, 8, 8, a.sky); d.box(x - 1, 78, 2, 20, s2); d.box(x - 10, 87, 20, 2, s2); } }
    if (k === 3) { for (let x = 0; x < 480; x++) { const h = 26 + Math.round(10 * Math.sin(x * 0.0393) + 6 * Math.sin(x * 0.0916)); d.box(x, 110 - h, 1, h, s2); } for (const [x, h, w] of [[60, 88, 26], [190, 66, 20], [330, 100, 30], [430, 60, 18]]) { d.box(x, 110 - h, w, h, c); for (let i = 0; i < w; i += 6) d.box(x + i, 106 - h, 4, 4, c); for (let v = 10; v < h - 20; v += 16) d.box(x + w / 2 - 2, 110 - h + v, 4, 7, w2); } }
  }, 4, 3);
  add('water-' + k, 480, 16, (d) => { const c = blend(a.far, k === 3 ? '#ffffff' : a.deep, 0.35), l = blend(c, '#ffffff', 0.45); d.box(0, 3, 480, 13, c); for (let x = 0; x < 480; x++) { const u = x % 20; d.box(x, u < 10 ? 2 : 3, 1, 2, l); if (u > 5 && u < 9) d.dot(x, 1, l); } for (let i = 0; i < 30; i++) d.box(grain(i, 5) * 470, 7 + grain(i, 6) * 8, 7, 1, l); });
  // A door whose lower half is made of places for squares.
  add('door-' + k, 92, 110, (d) => { d.box(4, 8, 84, 102, a.deep); d.box(8, 4, 76, 4, a.deep); d.box(12, 14, 68, 96, blend(a.top, INK, 0.12)); for (let x = 12; x < 80; x += 17) d.box(x, 14, 1, 96, edge); d.box(12, 14, 68, 2, shine); d.disc(46, 26, 7, 7, a.deep); d.disc(46, 26, 4, 4, a.sky); d.rim(INK); });
});

// ── Signs for buttons ──
const mono = (name: string, rows: string[], u = 6): void => add(name, rows[0].length, rows.length, (d) => d.rows(0, 0, rows, { '#': CREAM, o: ME }), u);
mono('i-left', ['....##', '...###', '..####', '.#####', '######', '.#####', '..####', '...###', '....##']); mono('i-right', ['##....', '###...', '####..', '#####.', '######', '#####.', '####..', '###...', '##....']);
mono('i-jump', ['....##....', '...####...', '..######..', '.########.', '##########', '...####...', '...####...', '..........', '..oooooo..', '..oooooo..']); mono('i-drop', ['...####...', '...####...', '.########.', '..######..', '...####...', '....##....', '..........', '...oooo...', '...oooo...', '...oooo...']);
mono('i-pause', ['##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##'], 5); mono('i-back', ['...##.', '..##..', '.##...', '##....', '.##...', '..##..', '...##.'], 5);
mono('i-look', ['..######..', '.#......#.', '#...##...#', '#...##...#', '.#......#.', '..######..'], 5);
add('tick', 11, 9, (d) => { d.rows(0, 0, ['.........##', '........##.', '##.....##..', '.##...##...', '..##.##....', '...###.....', '....#......'], { '#': MINT }); }, 4);
add('finger', 18, 22, (d) => { d.box(6, 2, 4, 12, CREAM); d.box(3, 10, 12, 8, CREAM); d.box(10, 8, 5, 4, CREAM); d.box(1, 11, 3, 5, CREAM); d.box(5, 18, 9, 3, CREAM); d.box(14, 12, 1, 6, '#d8c7a4'); d.rim(INK); });

const TINT: Record<string, string> = { red: '#e8503a', blue: '#4676c9', green: '#2f9e83', gold: '#d98a14', dark: '#4a4270', off: '#8f88a6' };
export class Art {
  private tool: { read(name: string, w?: number, h?: number): PixelData; write(name: string, p: PixelData, size?: { width: number; height: number }): void }; private made = new Set<string>();
  constructor(ctx: Ctx) { this.tool = paint(ctx) as unknown as Art['tool']; for (const f of FILES) this.made.add(f); }
  make(name: string, w: number, h: number, u: number, draw: (d: Dots) => void, px = u): string { if (!this.made.has(name)) { const d = new Dots(w, h); draw(d); this.tool.write(name, d.pixels(px), { width: w * u, height: h * u }); this.made.add(name); } return name; }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.u, a.draw, a.px); }
  /** A piece of ground or wall: the pattern of 192 x 240 units laid side by side, with a dark rim where it is open. */
  piece(pattern: string, w: number, h: number, open: string): string {
    const name = `${pattern}-${w}-${h}-${open}`; if (this.made.has(name)) return name;
    let p: PixelData; if (FILES.includes(pattern)) p = this.tool.read(pattern, 192, 240); else { const a = ART[pattern], d = new Dots(a.w, a.h); a.draw(d); p = d.pixels(4); }
    const data = new Uint8ClampedArray(w * h * 4), top = pattern.startsWith('top'); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const v = top ? y : (240 - (h - y) % 240) % 240, o = (y * w + x) * 4, i = ((Math.min(239, v)) * 192 + x % 192) * 4; const rim = open.includes('l') && x < 4 || open.includes('r') && x >= w - 4 || open.includes('t') && y < 4 || open.includes('b') && y >= h - 4; if (rim) { data[o] = 29; data[o + 1] = 24; data[o + 2] = 56; } else { data[o] = p.data[i]; data[o + 1] = p.data[i + 1]; data[o + 2] = p.data[i + 2]; } data[o + 3] = 255; }
    this.tool.write(name, { width: w, height: h, data: data }, { width: w, height: h }); this.made.add(name); return name;
  }
  /** A plain plate with cut corners. */
  sheet(w: number, h: number, color = CREAM): string { const a = Math.round(w / U), b = Math.round(h / U); return this.make(`sheet-${a}-${b}-${color.slice(1)}`, a + 4, b + 5, U, (d) => { d.soft(2, 3, a, b, '#1d183855', 2); d.soft(1, 1, a + 2, b + 2, INK, 3); d.soft(2, 2, a, b, color, 2); d.box(4, 2, a - 4, 1, blend(color, '#ffffff', 0.4)); d.box(4, b + 1, a - 4, 1, blend(color, INK, 0.18)); }, w * h > 300000 ? 2 : U); }
  button(w: number, h: number, kind: string): string { const a = Math.round(w / U), b = Math.round(h / U), c = TINT[kind]; return this.make(`button-${kind}-${a}-${b}`, a + 2, b + 4, U, (d) => { d.soft(0, 2, a + 2, b + 2, INK, 3); d.soft(0, 0, a + 2, b + 2, INK, 3); d.soft(1, 3, a, b - 1, blend(c, INK, 0.45), 2); d.soft(1, 1, a, b - 2, c, 2); d.box(3, 1, a - 4, 2, blend(c, '#ffffff', 0.4)); d.box(3, b - 3, a - 4, 1, blend(c, INK, 0.15)); }); }
}
