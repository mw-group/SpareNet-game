// Every picture of the game: an old granary at night in large square pixels, deep teal and straw yellow. One name, one function;
// a file of the same name in assets/ (have.mjs) is used instead. Sizes are in pixels of the picture, each four units of the screen.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { HAVE } from './have';
import { blend, dice, K, Pix, type P } from './pix';
import { D, W, WALLS } from './rules';

export const C = { ink: '#0d1a1c', deep: '#12282a', cream: '#fff4d2', straw: '#ffd046', red: '#f4523b', orange: '#ff9838', dim: '#8fb3a5', ice: '#c6f0f4', leaf: '#9fdc5c' };
/** One step of the room in units of the screen, and in pixels of the picture. */
export const U = 66, S = U / K;
type How = (p: Pix) => void;
type Paint = [w: number, h: number, how: How];
const small = (w: number, h: number, how: How, rim = C.ink): Paint => [w, h, (p) => { how(p); p.rim(rim); }];

// ───────── the room ─────────

/** The four floors of the granary: planks, their joints, the light on them, the edge, the wall. */
const FLOORS = [['#1f5450', '#19453f', '#3a7560', '#0f2b2c', '#173c3b'], ['#5a2f3c', '#4a2532', '#8a4a44', '#2a1420', '#3c1d2a'], ['#2b4a78', '#223c66', '#4a6f94', '#131f3c', '#1d3054'], ['#4a5a2c', '#3c4a24', '#76803a', '#1f2812', '#2f3a1c']];
export const floorOf = (n: number): number => Math.floor(n / 5) % 4;
const room = (floor: number, shift: number): Paint => [320, 180, (p) => {
  const [plank, gap, light, dark, wall] = FLOORS[floor], d = dice(floor * 7 + shift + 3), x0 = Math.round(160 - W * S / 2), y0 = Math.round(90 - D * S / 2), w = Math.round(W * S), h = Math.round(D * S);
  p.box(0, 0, 320, 180, wall); for (let x = 0; x < 320; x += 11) p.box(x, 0, 1, 180, dark); for (let i = 0; i < 40; i++) p.box(d() * 320, d() * 180, 1, 4 + d() * 5, blend(wall, plank, 0.6));
  p.box(x0 - 3, y0 - 3, w + 6, h + 6, dark).box(x0, y0, w, h, plank);
  // Planks, with joints that are nowhere in a row.
  for (let r = 0, y = y0; y < y0 + h; r++, y += 11) { p.box(x0, y, w, 1, gap); for (let x = x0 + (r * 37 + shift * 13) % 60; x < x0 + w; x += 52 + (r * 7) % 20) { p.box(x, y, 1, 11, gap); for (const [a, b] of [[-2, 3], [2, 3], [-2, 8], [2, 8]]) p.dot(x + a, y + b, gap); } }
  for (let i = 0; i < 46; i++) p.box(x0 + d() * (w - 9), y0 + d() * h, 3 + d() * 6, 1, gap);
  // Light falls in through two shutters.
  for (const [at, wide] of [[0.2 + shift * 0.07, 34], [0.62 + shift * 0.05, 48]]) for (let y = 0; y < h; y++) for (let k = 0; k < wide; k++) { const x = Math.round(x0 + w * at - y * 0.55 + k), edge = Math.min(k, wide - 1 - k); if (x < x0 || x >= x0 + w || (edge < 3 || y > h * 0.72) && (x + y & 1) || y > h * 0.88 && (x + y >> 1 & 1)) continue; p.dot(x, y0 + y, y % 11 === 0 ? blend(light, gap, 0.45) : light); }
  // Straw in the corners.
  for (let i = 0; i < 90; i++) { const c = i % 4, a = d() * 22, b = d() * 14, x = c % 2 ? x0 + w - a - 4 : x0 + a, y = c > 1 ? y0 + h - b - 1 : y0 + b; p.box(x, y, 2 + d() * 3, 1, i % 3 ? '#d9a83c' : C.straw); }
}];
/** A thing that stands in the way, as large as it is for the feet: straw, a stack of boards, sacks. */
function block(p: Pix, kind: string): void {
  const { w, h } = p;
  if (kind === 'gap') { p.box(0, 0, w, h, '#c98a2e'); const d = dice(w * h); for (let i = 0; i < w * h / 7; i++) p.box(d() * w, d() * h, 1, 2 + d() * 3, i % 3 ? '#e8b440' : '#94602a'); p.box(0, 0, 1, h, '#ffe07a').box(w - 1, 0, 1, h, '#7a4c24'); for (let y = 9; y < h; y += 18) p.box(0, y, w, 1, '#8a3a2c'); }
  else if (kind === 'bars') { p.box(0, 0, w, h, '#8a5a38').box(0, 0, w, 4, '#c98f56').box(0, h - 3, w, 3, '#5a3626'); for (let x = 9; x < w; x += 14) p.box(x, 0, 1, h, '#5a3626').dot(x + 3, 2, '#5a3626').dot(x + 3, h - 5, '#5a3626'); }
  else { const n = w > 20 ? 2 : 1, a = w / n, b = h / n; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = i * a, y = j * b; p.box(x + 1, y, a - 2, b, '#d9b47c').box(x, y + 2, a, b - 4, '#d9b47c').box(x + 2, y + 1, a - 5, 3, '#f4d9a4').box(x + 1, y + b - 4, a - 2, 3, '#a67c4e').box(x + a / 2 - 2, y + b / 2 - 2, 4, 4, '#8a5a38').box(x + a / 2 - 1, y + b / 2 - 1, 2, 2, '#d9b47c'); } }
  for (let x = 0; x < w; x++) p.dot(x, 0, C.ink).dot(x, h - 1, C.ink); for (let y = 0; y < h; y++) p.dot(0, y, C.ink).dot(w - 1, y, C.ink);
}

// ───────── what walks ─────────

const eyes = (p: Pix, x: number, y: number, gap = 4): void => { for (const k of [0, 1]) { const X = x + k * gap; p.box(X, y, 2, 3, '#ffffff').box(X + (k ? 0 : 1), y + 1, 1, 2, C.ink).dot(X + (k ? 1 : 0), y - 1, C.ink).dot(X + (k ? 0 : 1), y, C.ink); } };
const legs = (p: Pix, x: number, y: number, wide: number, long: number, foot: number, c: string): void => { for (const k of [0, 1]) { const up = foot === k + 1 ? 2 : 0, X = x + k * wide; p.box(X, y, 2, long - up, c).box(X - 1, y + long - up - 1, 3, 1, '#ffffff'); } };
type Beast = (p: Pix, foot: number) => void;
export const BEAST: Record<string, [w: number, h: number, how: Beast]> = {
  rice: [17, 21, (p, f) => { legs(p, 5, 14, 4, 6, f, '#d8c9a0'); p.oval(8, 8, 5, 7, C.cream).oval(6.5, 5.5, 2, 3, '#ffffff').box(4, 12, 8, 2, '#dfd0a6').box(5, 14, 6, 1, '#dfd0a6'); eyes(p, 5, 7); p.box(7, 11, 3, 1, C.ink); }],
  bean: [21, 22, (p, f) => { legs(p, 6, 15, 6, 6, f, '#9c2c2c'); p.oval(7, 8, 6, 6, C.red).oval(13, 9, 6, 6, C.red).box(4, 13, 13, 2, '#b8352c').oval(6, 5, 2, 1.5, '#ff9a80'); eyes(p, 6, 8, 5); p.box(9, 13, 3, 1, C.ink); }],
  dash: [21, 24, (p, f) => { legs(p, 5, 14, 6, 9, f, '#c9671c'); p.poly([[10, 0], [17, 8], [16, 14], [5, 14], [4, 8]], C.orange).box(6, 12, 10, 3, C.cream).poly([[10, 1], [13, 5], [8, 5]], C.cream).box(3, 5, 15, 2, '#2f8fd0').box(17, 6, 3, 1, '#2f8fd0').box(18, 8, 2, 1, '#2f8fd0'); eyes(p, 7, 8); }],
  spud: [28, 26, (p, f) => { legs(p, 8, 19, 9, 6, f, '#7a4c2c'); p.oval(13, 11, 11, 9, '#c98f56').oval(17, 8, 7, 6, '#c98f56').oval(9, 7, 4, 2.5, '#eabf86').box(5, 18, 17, 2, '#94603a').box(3, 14, 2, 3, '#94603a'); for (const [x, y] of [[5, 10], [21, 6], [22, 13], [8, 16], [18, 17]]) p.box(x, y, 2, 1, '#7a4c2c'); eyes(p, 9, 9, 7); p.box(11, 15, 6, 1, C.ink).box(10, 14, 1, 1, C.ink).box(17, 14, 1, 1, C.ink); }],
  glass: [22, 25, (p, f) => { legs(p, 6, 18, 7, 6, f, '#8a97b0'); p.oval(10, 10, 9, 9, '#8a97b0').oval(10, 10, 7.5, 7.5, '#9fe3f0').oval(10, 11, 6, 6, '#c9f4fa'); for (let i = 0; i < 8; i++) p.dot(6 + i, 11 - i, '#ffffff').dot(7 + i, 11 - i, '#ffffff').dot(10 + (i >> 1), 16 - (i >> 1), '#ffffff'); eyes(p, 6, 9, 6); p.box(9, 15, 3, 1, C.ink); }],
  oil: [22, 24, (p, f) => { legs(p, 6, 17, 7, 6, f, '#8a6ad0'); p.oval(10, 11, 8.5, 7, '#7a50c4').poly([[10, 0], [15, 7], [5, 7]], '#7a50c4').box(3, 15, 15, 2, '#54349a').box(2, 13, 2, 6, '#7a50c4').box(17, 13, 2, 4, '#7a50c4').oval(6, 8, 1.5, 2.5, '#e6d4ff').box(12, 4, 2, 1, '#e6d4ff').box(14, 7, 2, 1, '#ff9ae0').box(13, 14, 3, 1, '#7ee0d0'); eyes(p, 7, 10, 5); }],
  twin: [22, 28, (p, f) => { legs(p, 6, 21, 7, 6, f, '#94602a'); p.oval(10, 7, 6.5, 6, '#e8b86a').oval(10, 16, 8, 6.5, '#e8b86a').box(5, 10, 11, 2, '#b8803c'); for (const [x, y] of [[5, 5], [14, 4], [4, 15], [15, 14], [6, 20], [13, 20], [10, 2]]) p.box(x, y, 1, 2, '#b8803c'); eyes(p, 7, 5, 4); eyes(p, 6, 14, 5); p.box(9, 9, 2, 1, C.ink).box(8, 19, 4, 1, C.ink); }],
  gourd: [42, 38, (p, f) => { legs(p, 12, 30, 15, 7, f, '#8a4a1c'); p.oval(9, 18, 8, 11, '#e8702a').oval(31, 18, 8, 11, '#e8702a').oval(15, 18, 9, 12.5, '#ff8c34').oval(25, 18, 9, 12.5, '#ff8c34').oval(20, 18, 7, 13, '#ffa550').box(9, 28, 22, 2, '#c9541c').oval(12, 10, 2, 3, '#ffd09a').box(18, 1, 5, 5, '#5f8a3a').box(22, 0, 5, 2, '#5f8a3a').box(12, 6, 16, 1, '#c9541c'); for (const k of [0, 1]) p.box(13 + k * 12, 14, 4, 5, '#ffffff').box(14 + k * 12, 16, 2, 3, C.ink).box(12 + k * 12, 13, 6, 1, C.ink); p.box(15, 23, 11, 2, C.ink).box(17, 23, 2, 1, C.cream).box(22, 23, 2, 1, C.cream); }],
};
const hero = (foot: number, back = false): Paint => small(24, 26, (p) => {
  for (const k of [0, 1]) { const up = foot === k + 1 ? 2 : 0; p.box(8 + k * 5, 19, 3, 5 - up, '#2f6fc0').box(8 + k * 5, 23 - up, 3, 1, '#5a3626'); }
  p.box(7, 13, 10, 7, '#3f8ae0').box(7, 13, 2, 7, '#2f6fc0').box(5, 13, 2, 5, C.cream).box(17, 13, 2, 5, C.cream).box(8, 12, 8, 2, C.red);
  p.box(7, 6, 10, 7, back ? '#6b3f2a' : '#f2b98a'); if (!back) p.box(7, 6, 10, 2, '#6b3f2a').box(9, 9, 2, 2, C.ink).box(14, 9, 2, 2, C.ink).dot(12, 11, '#c97a5a');
  p.oval(12, 5.5, 11, 2.5, C.straw).box(7, 1, 10, 4, C.straw).box(7, 4, 10, 1, C.red).box(3, 7, 18, 1, '#c98a2e').box(8, 1, 5, 1, '#ffe88f');
});
const aunt = (glad: boolean): Paint => small(28, 34, (p) => {
  p.oval(13, 9, 8, 8, '#d8d4cc').oval(13, 1.5, 3, 2, '#d8d4cc').oval(13, 11, 6.5, 6.5, '#e8a878').box(6, 5, 14, 3, '#d8d4cc').box(9, 10, 3, 1, C.ink).box(15, 10, 3, 1, C.ink); if (glad) p.box(8, 11, 1, 1, C.ink).box(18, 11, 1, 1, C.ink);
  const m = glad ? 13 : 15; p.box(10, 14, 7, 1, '#b8553c').dot(9, m, '#b8553c').dot(17, m, '#b8553c').box(8, 12, 2, 1, '#f08a6a').box(17, 12, 2, 1, '#f08a6a');
  p.box(5, 18, 17, 15, '#7a3a5c').box(8, 19, 11, 14, C.cream).box(8, 24, 11, 1, '#d8c9a0').box(2, 19, 4, 9, '#7a3a5c').box(21, 19, 4, 9, '#7a3a5c').box(23, 11, 2, 10, '#c98f56').oval(24, 9, 2.5, 2.5, '#c98f56');
});

// ───────── bullets and other small things ─────────

/** What the bullet looks like by its number (a grain, a walnut, a ball, a basin, a pot), and how many pixels it is round. */
export const SHAPES: [from: number, name: string, r: number][] = [[0, 'shot-0', 3], [4, 'shot-1', 4], [8, 'shot-2', 6], [15, 'shot-3', 9], [22, 'shot-4', 12]];
export const shapeOf = (n: number): number => { let i = 0; while (i < 4 && n >= SHAPES[i + 1][0]) i++; return i; };
const spin = (r: number, how: (p: Pix, m: number) => void): Paint => small(r * 2 + 3, r * 2 + 3, (p) => how(p, r + 1));
const TAIL: Record<string, How> = {
  none: (p) => p.oval(4, 4, 1.5, 1.5, C.cream), wheat: (p) => p.line(1, 7, 7, 1, '#d9a83c').box(3, 2, 2, 2, C.straw).box(5, 4, 2, 2, C.straw).box(5, 1, 2, 2, C.straw).box(2, 5, 1, 1, C.straw), paper: (p) => p.poly([[1, 3], [7, 1], [8, 5], [2, 7]], '#ff8fb4').box(3, 4, 3, 1, '#ffffff'), bubble: (p) => p.oval(4, 4, 3, 3, '#7ed8f0').oval(4, 4, 2, 2, null).dot(3, 2, '#ffffff'),
  wool: (p) => p.oval(4, 4, 3, 3, C.red).line(2, 3, 6, 5, '#ff9a80').line(2, 5, 5, 7, '#b8352c'), rail: (p) => p.box(1, 1, 1, 8, '#c98f56').box(6, 1, 1, 8, '#c98f56').box(0, 2, 8, 1, '#dfe6ea').box(0, 6, 8, 1, '#dfe6ea'), bone: (p) => p.box(1, 4, 7, 1, C.cream).box(3, 2, 1, 5, C.cream).box(5, 3, 1, 3, C.cream).box(7, 2, 1, 1, C.cream).box(7, 6, 1, 1, C.cream),
};
const bowl = (n: number): Paint => small(30, 24, (p) => { const d = dice(9); for (let i = 0; i < n * 9; i++) { const k = i / 27, x = 6 + d() * 17, y = 13 - k * 9 * (1 - Math.abs(x - 14.5) / 14) - d() * 2; p.oval(x, y, 2, 1.5, i % 4 ? C.cream : '#f4dc94').dot(x + 1, y + 1, '#d9a83c'); } p.poly([[1, 12], [28, 12], [22, 22], [7, 22]], C.red).box(1, 12, 27, 2, '#ff8a6a').box(8, 21, 14, 2, '#b8352c').box(11, 16, 2, 2, C.cream).box(16, 16, 2, 2, C.cream); });
const door = (kind: string): Paint => small(34, 45, (p) => {
  const c = kind === 'stamp' ? ['#d8402c', '#a82c24', '#f4705a'] : kind === 'shut' ? ['#6b5a4c', '#50433a', '#7f6c5c'] : ['#c98f56', '#94603a', '#e8b880'];
  p.box(1, 1, 32, 43, '#5a3626').box(4, 4, 26, 40, c[0]); for (let x = 10; x < 30; x += 7) p.box(x, 4, 1, 40, c[1]); p.box(4, 4, 26, 1, c[2]).box(4, 11, 26, 3, c[1]).box(4, 34, 26, 3, c[1]).box(5, 12, 24, 1, c[2]).box(5, 35, 24, 1, c[2]).box(25, 22, 3, 5, C.straw).box(25, 26, 3, 1, '#c98a2e');
  if (kind === 'shut') p.box(6, 22, 22, 4, '#94603a').box(6, 22, 22, 1, '#c98f56');
});
const sign = (rows: string, c = C.ink, tight = false): Paint => { const r = rows.split('/'), w = Math.max(...r.map((v) => v.length)); return tight ? small(w + 2, r.length + 2, (p) => p.map(1, 1, rows, { k: c })) : [w, r.length, (p) => p.map(0, 0, rows, { k: c })]; };
const HEART = '  rrrr  rrrr  / rrrrrrrrrrrr /rrwwrrrrrrrrrr/rrwrrrrrrrrrrr/rrrrrrrrrrrrrr/ rrrrrrrrrrrr /  rrrrrrrrrr  /   rrrrrrrr   /    rrrrrr    /     rrrr     /      rr      ';

export const PAINTINGS: Record<string, Paint> = {
  'hero-0': hero(0), 'hero-1': hero(1), 'hero-2': hero(2), 'hero-b0': hero(0, true), 'hero-b1': hero(1, true), 'hero-b2': hero(2, true), 'ma-0': aunt(false), 'ma-1': aunt(true),
  sling: small(13, 12, (p) => p.box(1, 5, 5, 2, '#a8683a').line(5, 5, 9, 2, '#a8683a', 2).line(5, 6, 9, 9, '#a8683a', 2).box(11, 2, 1, 9, C.red)),
  'shot-0': spin(3, (p, m) => p.oval(m, m, 1.6, 3, '#ffffff').dot(m, m + 2, '#e8d8a8')), 'shot-1': spin(4, (p, m) => p.oval(m, m, 4, 4, '#d9a066').box(m, m - 4, 1, 9, '#94603a').box(m - 3, m - 1, 2, 1, '#94603a').box(m + 2, m + 1, 2, 1, '#94603a').dot(m - 2, m - 2, '#f4d0a0')),
  'shot-2': spin(6, (p, m) => p.oval(m, m, 6, 6, '#ff6a4a').box(m - 6, m - 1, 13, 3, C.cream).oval(m - 2, m - 3, 1.5, 1, '#ffd0c0').box(m - 4, m + 4, 9, 1, '#c03a2c')), 'shot-3': spin(9, (p, m) => p.oval(m, m, 9, 9, '#6fd0e0').oval(m, m, 7, 7, '#3fa0bc').oval(m, m, 5, 5, '#8fe4f0').oval(m, m, 2, 2, '#3fa0bc').box(m - 5, m - 6, 4, 1, '#ffffff').box(m - 7, m - 4, 1, 2, '#ffffff')),
  'shot-4': spin(12, (p, m) => p.oval(m, m, 10, 10, '#5d6a78').oval(m, m, 8, 8, '#8a98a8').oval(m, m, 6, 6, '#5d6a78').box(m - 12, m - 2, 4, 4, '#c98f56').box(m + 9, m - 2, 4, 4, '#c98f56').box(m - 5, m - 6, 5, 1, '#ffffff').box(m - 7, m - 4, 1, 3, '#ffffff').box(m - 1, m - 1, 3, 3, C.straw)),
  corn: small(11, 11, (p) => p.oval(4, 4, 2.4, 2.4, C.cream).oval(6.5, 5, 2.4, 2.4, '#ffffff').oval(5, 7, 2.4, 2, C.cream).dot(5, 5, '#f0b040').dot(6, 6, '#f0b040'), '#7a5a34'), 'corn-2': small(10, 10, (p) => p.oval(4, 5, 2.2, 2.6, '#ffffff').oval(6, 4, 2, 1.8, '#f8e4ae').dot(5, 6, '#f0b040'), '#7a5a34'),
  heart: small(16, 13, (p) => p.map(1, 1, HEART, { r: C.red, w: '#ffffff' })), 'heart-0': small(16, 13, (p) => p.map(1, 1, HEART, { r: '#3a4a48', w: '#3a4a48' })), grain: small(10, 13, (p) => p.oval(4.5, 6, 3, 5, C.cream).oval(3.5, 4.5, 1, 2, '#ffffff').box(3, 9, 4, 2, '#dfd0a6')),
  stamp: small(20, 20, (p) => p.oval(9.5, 9.5, 8, 8, C.red).oval(9.5, 9.5, 6, 6, C.cream).oval(9.5, 9.5, 5, 5, C.red).box(8, 5, 4, 10, C.cream).box(5, 8, 10, 4, C.cream)), 'stamp-0': [20, 20, (p) => { for (let i = 0; i < 44; i++) if (i % 4 < 2) p.dot(9.5 + Math.cos(i / 44 * 6.283) * 8, 9.5 + Math.sin(i / 44 * 6.283) * 8, C.dim); }],
  'bowl-0': bowl(0), 'bowl-1': bowl(1), 'bowl-2': bowl(2), 'bowl-3': bowl(3), 'door-open': door('open'), 'door-shut': door('shut'), 'door-stamp': door('stamp'),
  ring: [20, 20, (p) => { for (let a = 0; a < 90; a++) if (a % 9 < 6) p.box(9 + Math.cos(a / 90 * 6.283) * 8, 9 + Math.sin(a / 90 * 6.283) * 8, 2, 2, C.straw); }], shadow: [20, 8, (p) => p.oval(9.5, 3.5, 9, 3, '#0a1516')], swirl: small(18, 18, (p) => { for (let i = 0; i < 60; i++) { const a = i / 60 * 11, r = 1 + i / 60 * 6; p.dot(8.5 + Math.cos(a) * r, 8.5 + Math.sin(a) * r, C.cream); } }, '#3a4a48'),
  'tool-big': small(24, 22, (p) => p.oval(5, 15, 2, 3, C.cream).poly([[9, 13], [13, 9], [13, 17]], C.straw).oval(16.5, 11, 5.5, 8, C.cream).oval(15, 8, 1.5, 3, '#ffffff').box(13, 17, 7, 2, '#dfd0a6')), 'tool-shoes': small(24, 22, (p) => p.poly([[4, 4], [11, 4], [12, 10], [21, 13], [21, 17], [3, 17]], C.red).box(3, 17, 19, 3, '#ffffff').line(11, 7, 14, 10, '#ffffff').line(9, 9, 13, 12, '#ffffff').box(4, 4, 7, 2, '#ff9a80')),
  'tool-bounce': small(24, 22, (p) => p.box(1, 1, 21, 2, '#a8683a').box(1, 18, 21, 2, '#a8683a').line(2, 15, 8, 4, C.straw, 2).line(8, 4, 14, 14, C.straw, 2).line(14, 14, 18, 7, C.straw, 2).oval(19, 7, 2.5, 2.5, C.red)), 'tool-fast': small(24, 22, (p) => { for (const y of [5, 10, 15]) p.box(1, y, 8 + (y === 10 ? 2 : 0), 2, '#5fc0e0'); p.oval(16, 11, 5, 5, C.orange).box(11, 10, 11, 2, C.cream); }),
  left: sign('     kk/   kkkk/ kkkkkk/kkkkkkk/ kkkkkk/   kkkk/     kk'), bars: sign('kkk kkk/kkk kkk/kkk kkk/kkk kkk/kkk kkk/kkk kkk/kkk kkk/kkk kkk'), finger: small(15, 15, (p) => p.map(1, 1, '   ww       /   ww       /   ww       /   wwww     /   wwwwww   /ww wwwwwww /wwwwwwwwww /  wwwwwwww  /   wwwwwww  /   wwwwww   /   rrrrrr   /   rrrrrr   ', { w: '#ffffff', r: C.red })),
  tick: sign('        kk/       kk /kk    kk  / kk  kk   /  kkkk    /   kk     ', C.leaf, true), cross: sign('kk   kk/ kk kk /  kkk  /  kkk  / kk kk /kk   kk', '#c9d4d0', true),
};
for (const k in BEAST) for (const f of [0, 1, 2]) PAINTINGS[`${k}-${f}`] = small(BEAST[k][0] + 2, BEAST[k][1] + 2, (p) => { const o = new Pix(BEAST[k][0], BEAST[k][1]); BEAST[k][2](o, f); p.lay(o, 1, 1); });
for (const k in TAIL) PAINTINGS['tail-' + k] = small(11, 11, (p) => { const o = new Pix(9, 9); TAIL[k](o); p.lay(o, 1, 1); });
for (const f of [0, 1, 2, 3]) for (const s of [0, 1]) PAINTINGS[`room-${f}-${s}`] = room(f, s * 2);
const high = (b: number[]): number => Math.round((Math.min(D, b[3]) - Math.max(0, b[1])) * S), long = (b: number[]): number => Math.round((b[2] - b[0]) * S);
export const blockName = (kind: string, b: number[]): string => `block-${kind}-${long(b)}-${high(b)}`;
for (const k in WALLS) for (const b of WALLS[k]) PAINTINGS[blockName(k, b)] = [long(b), high(b), (p) => block(p, k)];

/** The night outside: fields under a large moon. */
PAINTINGS.night = [320, 180, (p) => {
  p.fade([[0, '#0b2230'], [70, '#145058'], [130, '#2f8a78'], [180, '#6fbf8a']]); const d = dice(4); for (let i = 0; i < 70; i++) p.dot(d() * 320, d() * 90, i % 4 ? '#6fb0a0' : C.cream);
  p.oval(232, 58, 39, 39, '#f8e08a').oval(232, 58, 36, 36, '#fff0b4').oval(220, 48, 7, 5, '#f4d47a').oval(246, 70, 9, 6, '#f4d47a').oval(238, 38, 4, 3, '#f4d47a');
  p.under((x) => 146 - 12 * Math.sin(x * 0.012 + 0.4) + 2 * Math.sin(x * 0.09), (_x, deep) => deep < 2 ? '#1f6a50' : '#143f3c'); p.under((x) => 160 - 10 * Math.sin(x * 0.014 + 1.8), (x, deep) => deep < 2 ? '#d9a83c' : (x * 3 + deep * 5) % 11 < 3 ? '#b8802c' : '#8a5c24');
}];
/** The house of the twenty doors, cut open. */
PAINTINGS.house = [320, 180, (p) => {
  p.box(0, 0, 320, 180, '#0d2024'); for (let f = 0; f < 4; f++) { const y = 34 + (3 - f) * 36, [plank, gap, light, dark] = FLOORS[f]; p.box(18, y, 284, 36, plank); for (let x = 18; x < 302; x += 12) p.box(x, y, 1, 36, gap); for (let x = 60; x < 300; x += 56) for (let j = 0; j < 33; j++) for (let k = 0; k < 16; k++) if ((x + k + j) % 2 || k > 2 && k < 13) p.dot(x + k - (j >> 1), y + j, blend(plank, light, 0.5)); p.box(16, y + 33, 288, 3, '#94603a').box(16, y + 33, 288, 1, '#c98f56').box(16, y, 3, 36, dark).box(301, y, 3, 36, dark); }
  p.poly([[4, 35], [160, 3], [316, 35]], '#a8402c').poly([[4, 35], [160, 3], [160, 8], [22, 35]], '#d8553c'); for (let i = 0; i < 12; i++) p.box(20 + i * 24, 33, 14, 2, '#7a2c24');
}];

// ───────── numbers and plates ─────────

const DIGITS: Record<string, string> = { 0: ' kkk /kk kk/kk kk/kk kk/kk kk/kk kk/ kkk ', 1: '  kk / kkk /  kk /  kk /  kk /  kk / kkkk', 2: ' kkk /kk kk/   kk/  kk / kk  /kk   /kkkkk', 3: 'kkkk /   kk/   kk/ kkk /   kk/   kk/kkkk ', 4: '   kk/  kkk/ k kk/kk kk/kkkkk/   kk/   kk', 5: 'kkkkk/kk   /kkkk /   kk/   kk/kk kk/ kkk ', 6: ' kkk /kk   /kk   /kkkk /kk kk/kk kk/ kkk ', 7: 'kkkkk/   kk/   kk/  kk /  kk / kk  / kk  ', 8: ' kkk /kk kk/kk kk/ kkk /kk kk/kk kk/ kkk ', 9: ' kkk /kk kk/kk kk/ kkkk/   kk/   kk/ kkk ' };
const TONES = { c: '#ffffff', y: C.straw, r: '#ff8a6a', d: '#9fb4ac' };
const PLATES: Record<string, [face: string, edge: string, low: string]> = { button: [C.cream, C.ink, '#d8c07a'], main: [C.straw, C.ink, '#d08a24'], dark: [C.deep, C.ink, '#0f2224'], sheet: ['#17393a', C.straw, '#122d2e'], paper: [C.cream, '#94603a', '#dcc890'], none: ['#2a4a48', C.ink, '#223c3a'], red: [C.red, C.ink, '#a82c24'], board: ['#94603a', '#4a2c20', '#7a4c2c'] };
export class Art {
  private readonly ctx: Ctx; private static made = new Set<string>();
  constructor(ctx: Ctx) { this.ctx = ctx; }
  has(name: string): boolean { return !!HAVE[name] || Art.made.has(name); }
  private keep(name: string, w: number, h: number, how: How): string { if (this.has(name)) return name; const p = new Pix(w, h); how(p); paint(this.ctx).write(name, p.pixels(), { width: p.w * K, height: p.h * K }); Art.made.add(name); return name; }
  get(name: string): string { const v = PAINTINGS[name]; return this.keep(name, v[0], v[1], v[2]); }
  static size(name: string, k = 1): { width: number; height: number } { const v = PAINTINGS[name]; return { width: v[0] * K * k, height: v[1] * K * k }; }
  /** A number in square letters: cream, yellow, red or dull. */
  num(n: number, tone: keyof typeof TONES = 'c'): string { const t = String(n); return this.keep(`num-${tone}-${t}`, t.length * 6 + 1, 9, (p) => { [...t].forEach((c, i) => p.map(1 + i * 6, 1, DIGITS[c], { k: TONES[tone] })); p.rim(C.ink); }); }
  static numSize(n: number, k = 1): { width: number; height: number } { return { width: (String(n).length * 6 + 1) * K * k, height: 9 * K * k }; }
  /** A frame with cut corners. */
  plate(kind: string, w: number, h: number): string { const X = Math.round(w / K), Y = Math.round(h / K), [face, edge, low] = PLATES[kind]; return this.keep(`plate-${kind}-${X}-${Y}`, X, Y, (p) => { p.box(0, 0, X, Y, edge).box(1, 1, X - 2, Y - 2, face).box(1, Y - 3, X - 2, 2, low); for (const [x, y] of [[0, 0], [X - 1, 0], [0, Y - 1], [X - 1, Y - 1]] as P[]) p.dot(x, y, null); if (kind === 'board') { for (let x = 9; x < X - 2; x += 13) p.box(x, 1, 1, Y - 2, low); p.box(2, 2, 2, 2, '#4a2c20').box(X - 4, 2, 2, 2, '#4a2c20'); } }); }
}
