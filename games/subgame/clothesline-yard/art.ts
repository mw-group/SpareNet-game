// Every picture of Clothesline Yard, one name and one function each: flat shapes in a few printing colours, printed a
// little out of line, with rows of dots for the shade. A picture of the same name in PICTURES (made later by a
// painter) takes the place of the drawn one. Nothing else in the game draws.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, blob, box, curve, mix, oval } from './draw';
import { FOLK, type Who } from './yard';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};

export const C = { ink: '#1f2a5a', cream: '#fff3da', red: '#ee4b3c', yellow: '#ffc52f', blue: '#2f7fe0', green: '#2ba877', pink: '#ff9db1', sky: '#a9e0f0', grey: '#8f9bb8', plum: '#8a55c8' };

type Draw = { width: number; height: number; k?: number; draw: (p: Pic) => void };
const list: Record<string, Draw> = {};
const add = (name: string, width: number, height: number, draw: (p: Pic) => void, k = 2): void => { list[name] = { width, height, draw, k }; };
type P2 = [number, number];

/** Printed dots inside a shape, growing towards (tx, ty). */
function dots(p: Pic, path: string, x0: number, y0: number, x1: number, y1: number, c: string, o: { gap?: number; to?: 'down' | 'right' | 'up'; a?: number; big?: number } = {}): void {
  const { gap = 7, to = 'down', a = 0.5, big = 0.5 } = o;
  p.within(path, () => { let row = 0; for (let y = y0; y <= y1; y += gap * 0.72, row++) for (let x = x0 + (row % 2) * gap * 0.5; x <= x1; x += gap) { const t = to === 'down' ? (y - y0) / (y1 - y0) : to === 'up' ? (y1 - y) / (y1 - y0) : (x - x0) / (x1 - x0), r = gap * big * t; if (r > 0.45) p.fill(oval(x, y, r), c, { a }); } });
}

// ───────── The washing ─────────
export const SOCK = { width: 92, height: 112 };
interface Knit { base: string; mark: string; top: number; foot: number; wide: number }
// Every kind has its own length and foot, so that a grey picture still tells them apart.
const KNIT: Knit[] = [
  { base: '#ffffff', mark: '#ffffff', top: 0, foot: 0, wide: 0 },
  { base: '#ee4b3c', mark: '#fff3da', top: -40, foot: 40, wide: 30 },
  { base: '#2f7fe0', mark: '#ffffff', top: -40, foot: 14, wide: 34 },
  { base: '#e9f5c9', mark: '#2ba877', top: -40, foot: 30, wide: 30 },
  { base: '#ffc52f', mark: '#e8821e', top: -40, foot: 42, wide: 34 },
  { base: '#8a55c8', mark: '#ffe27a', top: -40, foot: 26, wide: 32 },
  { base: '#9aa5bd', mark: '#5b6786', top: -34, foot: 14, wide: 38 },
  { base: '#ffd3dc', mark: '#d8264a', top: -40, foot: 34, wide: 32 },
  { base: '#ffffff', mark: '#27304f', top: -40, foot: 40, wide: 28 },
];
function sockPath(q: Knit): string {
  const l = -q.wide / 2 - 7, r = q.wide / 2 - 7, t = q.top, f = q.foot;
  return `M${l} ${t}L${r} ${t}L${r} ${f - 16}C${r} ${f - 8} ${r + 6} ${f - 6} ${r + 14} ${f - 3}C${r + 27} ${f + 1} ${r + 25} ${f + 14} ${r + 13} ${f + 14}L${l + 10} ${f + 14}C${l} ${f + 14} ${l} ${f + 6} ${l} ${f - 4}Z`;
}
const star = (x: number, y: number, r: number, n = 5, t = -90, inn = 0.45): string => { let d = ''; for (let i = 0; i < n * 2; i++) { const a = ((t + (i * 180) / n) * Math.PI) / 180, s = i % 2 ? r * inn : r; d += `${i ? 'L' : 'M'}${x + Math.cos(a) * s} ${y + Math.sin(a) * s}`; } return d + 'Z'; };
function eyes(p: Pic, x: number, y: number, look: number): void { for (const s of [-1, 1]) { p.fill(oval(x + s * 8, y, 7), '#ffffff'); p.line(oval(x + s * 8, y, 7), C.ink, 1.8); p.fill(oval(x + s * 8, y + look * 3, 3.4), C.ink); } }
/** Kind 0 to 8; look: 0 hangs, 1 looks down, -1 looks up. */
function sock(p: Pic, n: number, look: number): void {
  if (n === 0) {
    const d = 'M-30 -38C-16 -31 12 -31 28 -39L31 18C20 26 14 18 3 25C-9 31 -20 21 -31 27Z';
    p.fill(d, C.ink, { a: 0.16, dx: 4, dy: 5 }); p.fill(d, '#ffffff'); dots(p, d, -34, -10, 34, 30, C.sky, { a: 0.9 });
    p.line('M-24 -30L-25 18M22 -32L25 13', C.red, 2, { a: 0.8 }); p.line(d, C.ink, 2.8); p.fill(star(14, 10, 6, 5), C.red);
    if (look) eyes(p, 0, -10, look); return;
  }
  const q = KNIT[n], d = sockPath(q), l = -q.wide / 2 - 7, r = q.wide / 2 - 7, t = q.top, f = q.foot;
  p.fill(d, C.ink, { a: 0.18, dx: 4, dy: 5 });
  p.fill(d, q.base);
  p.within(d, () => {
    if (n === 1) for (let y = t + 13; y < f + 14; y += 14) p.fill(box(0, y, 100, 7), q.mark);
    if (n === 2) for (const [x, y] of [[-17, -25], [-3, -16], [-17, -7], [-3, 3], [-15, 12], [2, 21], [14, 16]] as P2[]) p.fill(oval(x, y, 4.6), q.mark);
    if (n === 3) for (const [x, y, a] of [[-14, -21, -30], [-1, -6, 30], [-14, 8, -30], [0, 23, 60], [-12, 36, -20]]) p.at(x, y, a, 1, 1, () => { p.fill('M0 -10C8 -5 8 5 0 10C-8 5 -8 -5 0 -10Z', q.mark); p.line('M0 -7L0 8', q.base, 1.4); });
    if (n === 4) { for (let y = t + 6; y < 60; y += 15) p.fill(box(0, y, 100, 4), q.mark, { a: 0.85 }); for (let x = l + 5; x < 40; x += 13) p.fill(box(x, 0, 4, 130), q.mark, { a: 0.85 }); for (let y = t + 13.5; y < 60; y += 15) for (let x = l + 11.5; x < 40; x += 13) p.fill(oval(x, y, 1.7), '#ffffff', { a: 0.9 }); }
    if (n === 5) for (const [x, y, s] of [[-14, -20, 7.5], [1, -8, 5], [-13, 4, 6], [0, 18, 7.5], [-14, 27, 4.5], [14, 31, 5]]) p.fill(star(x, y, s), q.mark);
    if (n === 6) { p.fill(box(0, f + 13, 120, 9), '#ffffff'); p.fill(box(-7, 6, 60, 6), q.mark, { a: 0.4 }); }
    if (n === 7) for (const [x, y] of [[-12, -14], [0, 10], [-12, 30]] as P2[]) { p.line(curve([[x - 5, y + 4], [x + 1, y - 8], [x + 6, y + 4]]), C.green, 1.8); p.fill(oval(x - 5, y + 5, 5), q.mark); p.fill(oval(x + 6, y + 5, 5), q.mark); p.fill(oval(x - 6.4, y + 3.4, 1.4), '#ffffff'); }
    if (n === 8) { let row = 0; for (let y = t + 9; y < 60; y += 13, row++) for (let x = l + (row % 2) * 13; x < 50; x += 26) p.fill(box(x + 6.5, y + 6.5, 13, 13), q.mark); }
    if (n !== 6) { p.fill(box((l + r) / 2, t + 4, 90, 9), n === 8 ? C.red : n === 1 ? '#c92f2a' : mix(q.base, C.ink, 0.22)); }
  });
  dots(p, d, l - 2, f - 30, r + 32, f + 14, C.ink, { a: 0.3, gap: 6, big: 0.42 });
  p.line(d, C.ink, 2.8);
  if (n === 6) {
    p.fill(`M${l} ${t + 2}L${l + 3} ${t - 12}L${l + 13} ${t}Z`, q.base); p.fill(`M${r} ${t + 2}L${r - 3} ${t - 12}L${r - 13} ${t}Z`, q.base); p.line(`M${l} ${t + 2}L${l + 3} ${t - 12}L${l + 13} ${t}M${r} ${t + 2}L${r - 3} ${t - 12}L${r - 13} ${t}`, C.ink, 2.6);
    if (!look) { p.line('M-20 -16Q-16 -12 -12 -16M-2 -16Q2 -12 6 -16', C.ink, 2.4); }
    p.fill('M-10 -9L-4 -9L-7 -5Z', C.pink); p.line('M-7 -5Q-10 0 -13 -3M-7 -5Q-4 0 -1 -3M-28 -10L-19 -8M-28 -4L-19 -5M14 -10L5 -8M14 -4L5 -5', C.ink, 1.6);
  }
  if (look) eyes(p, (l + r) / 2, t + (n === 6 ? 17 : 22), look);
}
for (let n = 0; n < 9; n++) { add(`sock-${n}`, SOCK.width, SOCK.height, (p) => sock(p, n, 0)); add(`sock-${n}-down`, SOCK.width, SOCK.height, (p) => sock(p, n, 1)); add(`sock-${n}-up`, SOCK.width, SOCK.height, (p) => sock(p, n, -1)); }
add('peg', 20, 34, (p) => { const d = 'M-6 -13L6 -13L7 12L2 14L0 4L-2 14L-7 12Z'; p.fill(d, C.yellow); p.fill('M1 -13L6 -13L7 12L2 14Z', '#e59a1c'); p.line(d, C.ink, 2); p.line('M-6 -2L6 -2', C.ink, 2.6); });
add('peg-wet', 44, 58, (p) => { p.at(0, -8, 0, 1.15, 1.15, () => { const d = 'M-6 -13L6 -13L7 12L2 14L0 4L-2 14L-7 12Z'; p.fill(d, '#7fd3ef'); p.line(d, C.ink, 2); p.line('M-6 -2L6 -2', C.ink, 2.6); }); const w = 'M12 -2C20 9 21 14 12 17C3 14 4 9 12 -2Z'; p.fill(w, '#3aa7e6'); p.line(w, C.ink, 2); p.fill(oval(9.5, 10, 2), '#ffffff'); });
add('drop', 26, 34, (p) => { const w = 'M0 -13C11 2 11 13 0 14C-11 13 -11 2 0 -13Z'; p.fill(w, '#3aa7e6'); p.line(w, C.ink, 2.4); p.fill(oval(-4, 4, 2.4), '#ffffff'); });
add('pulley', 60, 60, (p) => { p.fill(oval(2, 3, 23), C.ink, { a: 0.2 }); p.fill(oval(0, 0, 22), C.red); p.line(oval(0, 0, 22), C.ink, 3); p.line(oval(0, 0, 15), '#ffffff', 2.4); for (let i = 0; i < 3; i++) p.at(0, 0, i * 60, 1, 1, () => p.line('M0 -14L0 14', '#ffffff', 2.4)); p.fill(oval(0, 0, 5), C.yellow); p.line(oval(0, 0, 5), C.ink, 2.2); });
add('rope', 520, 14, (p) => { p.line('M-258 0L258 0', C.ink, 5); p.line('M-258 0L258 0', C.cream, 2); for (let x = -254; x < 258; x += 9) p.line(`M${x} 1.4L${x + 4} -1.4`, C.ink, 1.1); });
add('rope-back', 520, 10, (p) => p.line('M-258 0L258 0', mix(C.ink, C.cream, 0.4), 2.6));
add('band', 540, 120, (p) => { p.fill(box(0, 0, 536, 112, 18), '#ffffff', { a: 0.42 }); p.line(box(0, 0, 532, 108, 18), C.ink, 3, { a: 0.75 }); });
add('gust', 74, 44, (p) => { const d = 'M-34 -7L8 -7L8 -19L34 0L8 19L8 7L-34 7Z'; p.fill(d, C.ink, { a: 0.2, dx: 3, dy: 3 }); p.fill(d, '#7fd3ef'); p.line(d, C.ink, 3); p.line('M-26 0L6 0', '#ffffff', 3); });
add('clip', 60, 60, (p) => { p.at(0, 0, 0, 1.5, 1.5, () => { const d = 'M-8 -17L8 -17L9 15L3 18L0 5L-3 18L-9 15Z'; p.fill(d, C.ink, { a: 0.2, dx: 2, dy: 2 }); p.fill(d, '#d58a4a'); p.fill('M2 -17L8 -17L9 15L3 18L1 8Z', '#a9612d'); p.line(d, C.ink, 2); p.line('M-9 -4L9 -4', C.ink, 3.4); }); });
add('hand', 84, 96, (p) => { const d = 'M-10 -40C-10 -48 4 -48 4 -40L5 -10C9 -14 17 -12 17 -5C22 -7 28 -3 27 3C32 3 34 8 33 14L29 32C26 40 20 43 10 43L-2 43C-10 43 -14 38 -19 30L-31 12C-35 4 -26 -2 -20 4L-10 14Z'; p.fill(d, C.ink, { a: 0.25, dx: 4, dy: 4 }); p.fill(d, '#ffffff'); p.line(d, C.ink, 3.4); p.line('M17 -4L17 10M27 4L26 14M5 -8L5 6', C.ink, 2.4); });

// ───────── The basket ─────────
const weave = (p: Pic, d: string): void => { p.within(d, () => { for (let r = 0; r < 6; r++) for (let c = -9; c < 10; c++) p.fill(box(c * 22 + (r % 2) * 11, -20 + r * 13, 19, 10, 3), (c + r) % 2 ? '#e2a04c' : '#f2bd6a'); }); dots(p, d, -100, 6, 100, 48, C.ink, { a: 0.35, gap: 8 }); };
add('basket', 210, 120, (p) => { const d = 'M-92 -26L92 -26L78 40C76 48 70 50 62 50L-62 50C-70 50 -76 48 -78 40Z'; p.fill(d, C.ink, { a: 0.2, dx: 5, dy: 6 }); p.fill(d, '#c67f34'); weave(p, d); p.line(d, C.ink, 3.4); p.fill(box(0, -28, 200, 18, 9), '#f7cf8a'); p.line(box(0, -28, 200, 18, 9), C.ink, 3.4); });
add('basket-in', 210, 60, (p) => { p.fill(oval(0, 8, 92, 20), '#8a5424'); p.line(oval(0, 8, 92, 20), C.ink, 3.4); });
add('pop', 130, 130, (p) => { p.fill(star(0, 0, 60, 12, -90, 0.72), C.yellow); p.line(star(0, 0, 60, 12, -90, 0.72), C.ink, 3); });
add('spark', 40, 40, (p) => { p.fill(star(0, 0, 18, 4, -90, 0.32), '#ffffff'); p.line(star(0, 0, 18, 4, -90, 0.32), C.ink, 2); });
add('flower', 70, 70, (p) => { for (let i = 0; i < 6; i++) p.at(0, 0, i * 60, 1, 1, () => { p.fill(oval(0, -18, 10, 13), C.red); p.line(oval(0, -18, 10, 13), C.ink, 2.4); }); p.fill(oval(0, 0, 10), C.yellow); p.line(oval(0, 0, 10), C.ink, 2.4); });
add('flower-none', 70, 70, (p) => { for (let i = 0; i < 6; i++) p.at(0, 0, i * 60, 1, 1, () => p.line(oval(0, -18, 10, 13), C.ink, 2, { a: 0.3 })); p.line(oval(0, 0, 10), C.ink, 2, { a: 0.3 }); });
add('coin', 50, 50, (p) => { p.at(0, 0, 25, 1.35, 1.35, () => { const d = 'M-6 -15L6 -15L7 13L2 16L0 5L-2 16L-7 13Z'; p.fill(d, C.yellow); p.fill('M1 -15L6 -15L7 13L2 16Z', '#e59a1c'); p.line(d, C.ink, 1.9); p.line('M-6 -3L6 -3', C.ink, 2.6); }); });
add('b-pause', 72, 72, (p) => { p.fill(box(3, 4, 56, 56, 12), C.ink); p.fill(box(0, 0, 56, 56, 12), '#ffffff'); p.line(box(0, 0, 56, 56, 12), C.ink, 3.4); p.fill(box(-8, 0, 9, 28, 2), C.ink); p.fill(box(8, 0, 9, 28, 2), C.ink); });
add('b-back', 72, 72, (p) => { p.fill(box(3, 4, 56, 56, 12), C.ink); p.fill(box(0, 0, 56, 56, 12), '#ffffff'); p.line(box(0, 0, 56, 56, 12), C.ink, 3.4); p.line('M8 -14L-8 0L8 14', C.ink, 7); });

// ───────── Garments: the twenty lanes and the letters of the title ─────────
const WEAR = ['M-22 -40L-46 -26L-36 -4L-26 -10L-26 40L26 40L26 -10L36 -4L46 -26L22 -40C12 -30 -12 -30 -22 -40Z', 'M-30 -40L30 -40L34 40L6 40L0 -6L-6 40L-34 40Z', 'M-16 -40L16 -40L20 -14L42 40L-42 40L-20 -14Z', 'M-36 -40L36 -40L36 40L-36 40Z'];
const DYE = [C.red, C.blue, C.yellow, C.green, C.pink];
WEAR.forEach((d, i) => { DYE.forEach((c, j) => add(`wear-${i}-${j}`, 104, 100, (p) => { p.fill(d, C.ink, { a: 0.2, dx: 5, dy: 6 }); p.fill(d, c); dots(p, d, -46, 4, 46, 42, mix(c, C.ink, 0.5), { a: 0.6 }); if (i === 1) p.fill(box(0, -36, 62, 8), mix(c, C.ink, 0.35)); if (i === 2) p.line('M-16 -12L16 -12', '#ffffff', 5); if (i === 3) p.within(d, () => p.fill(box(0, 32, 90, 8), '#ffffff', { a: 0.8 })); p.line(d, C.ink, 3.2); })); add(`wear-${i}-off`, 104, 100, (p) => { p.fill(d, '#ffffff', { a: 0.35 }); p.line(d, C.ink, 2.4, { a: 0.4 }); }); });
for (let j = 0; j < 5; j++) add(`cloth-${j}`, 112, 132, (p) => { const d = 'M-46 -58C-20 -52 20 -52 46 -58L49 48C30 58 18 46 0 53C-18 60 -32 48 -49 54Z', c = DYE[j]; p.fill(d, C.ink, { a: 0.22, dx: 6, dy: 7 }); p.fill(d, c); dots(p, d, -52, 2, 52, 58, mix(c, C.ink, 0.5), { a: 0.55, gap: 9 }); p.line(d, C.ink, 3.4); });

// ───────── Presents on the sill, goods of the stall ─────────
const pot = (p: Pic, c: string): void => { const d = 'M-22 6L22 6L17 36L-17 36Z'; p.fill(d, c); dots(p, d, -22, 10, 22, 36, C.ink, { a: 0.3, gap: 6 }); p.line(d, C.ink, 2.8); p.fill(box(0, 4, 52, 10, 3), c); p.line(box(0, 4, 52, 10, 3), C.ink, 2.8); };
const GIFT: Record<Who, (p: Pic) => void> = {
  tofu: (p) => { for (const [x, a] of [[-12, -14], [-4, -4], [5, 6], [13, 15]]) p.at(x, 0, a, 1, 1, () => { p.line('M0 2L0 -34', C.ink, 7.5); p.line('M0 2L0 -34', C.green, 4); }); pot(p, C.red); },
  umbrella: (p) => { p.line('M0 -20L0 30Q0 38 8 36', C.ink, 4.5); const d = 'M-36 0C-32 -36 32 -36 36 0Q24 -8 12 0Q0 -8 -12 0Q-24 -8 -36 0Z'; p.fill(d, C.pink); p.fill('M-12 0Q-10 -28 0 -28Q10 -28 12 0Q0 -8 -12 0Z', '#ffffff'); p.line(d, C.ink, 2.8); },
  bath: (p) => { p.fill(box(0, 12, 62, 40, 6), C.yellow); dots(p, box(0, 12, 62, 40, 6), -30, 0, 30, 32, C.ink, { a: 0.3 }); p.line(box(0, 12, 62, 40, 6), C.ink, 2.8); p.fill(oval(-14, 12, 11), '#ffffff'); p.line(oval(-14, 12, 11), C.ink, 2.4); p.line('M6 4L24 4M6 12L24 12M6 20L24 20M20 -8L32 -34', C.ink, 2.6); },
  noodle: (p) => { p.line('M-4 -8L18 -38M4 -8L28 -34', C.ink, 4); const d = 'M-34 -6L34 -6C32 22 18 30 10 30L-10 30C-18 30 -32 22 -34 -6Z'; p.fill(d, C.blue); p.fill(box(0, 6, 60, 5), '#ffffff'); p.line(d, C.ink, 2.8); p.fill(oval(0, -6, 34, 7), C.cream); p.line(oval(0, -6, 34, 7), C.ink, 2.6); },
  dyer: (p) => { for (let i = 0; i < 4; i++) p.at(0, -8, i * 90 + 20, 1, 1, () => { p.fill('M0 0L0 -28L20 -18Z', DYE[i]); p.line('M0 0L0 -28L20 -18Z', C.ink, 2.4); }); p.line('M0 -8L0 38', C.ink, 4); p.fill(oval(0, -8, 4), '#ffffff'); p.line(oval(0, -8, 4), C.ink, 2); },
  clock: (p) => { p.fill(oval(0, 8, 28), C.yellow); p.line(oval(0, 8, 28), C.ink, 3); p.fill(oval(0, 8, 20), '#ffffff'); p.line(oval(0, 8, 20), C.ink, 2); p.line('M0 8L0 -5M0 8L9 13', C.ink, 3); p.line(oval(0, -28, 7), C.ink, 3); },
  pigeon: (p) => { p.at(0, 0, 32, 1, 1, () => { const d = 'M0 -40C16 -22 16 14 0 28C-16 14 -16 -22 0 -40Z'; p.fill(d, C.grey); p.within(d, () => { for (let y = -30; y < 26; y += 9) p.line(`M-18 ${y}L0 ${y + 7}L18 ${y}`, '#ffffff', 2); }); p.line(d, C.ink, 2.8); p.line('M0 -36L0 40', C.ink, 2.8); }); },
  painter: (p) => { p.line(oval(0, 2, 30), C.ink, 9); p.line(oval(0, 2, 30), '#d58a4a', 4.6); p.fill(oval(0, 2, 25), '#ffffff'); for (let i = 0; i < 5; i++) p.at(0, 2, i * 72, 1, 1, () => p.fill(oval(0, -9, 5, 7), C.red)); p.fill(oval(0, 2, 5), C.yellow); p.line('M8 14Q14 20 20 10', C.green, 3); },
  post: (p) => { for (let i = 0; i < 7; i++) p.at(0, 30, -66 + i * 22, 1, 1, () => { p.fill('M0 0L-9 -52L9 -52Z', i % 2 ? '#ffffff' : C.green); p.line('M0 0L-9 -52L9 -52Z', C.ink, 2.2); }); p.fill(oval(0, 30, 5), C.red); p.line(oval(0, 30, 5), C.ink, 2); },
  grandma: (p) => { p.fill(box(0, 0, 70, 58, 3), '#d58a4a'); p.line(box(0, 0, 70, 58, 3), C.ink, 3); p.fill(box(0, 0, 54, 42), C.sky); for (const [x, y, s, c] of [[-16, 6, 0.8, C.red], [0, 3, 1, C.yellow], [15, 7, 0.75, C.blue]] as [number, number, number, string][]) { p.fill(oval(x, y + 10, 9 * s, 11 * s), c); p.fill(oval(x, y - 5, 6 * s), '#ffd9b8'); p.fill(oval(x, y - 9, 6 * s, 4 * s), C.ink); } p.line(box(0, 0, 54, 42), C.ink, 2); },
};
for (const w of FOLK) add('gift-' + w, 84, 92, (p) => { p.fill(oval(3, 38, 28, 4), C.ink, { a: 0.18 }); GIFT[w](p); });
add('hanky', 90, 90, (p) => p.at(0, 4, 0, 1.05, 1.05, () => sock(p, 0, 0)));
add('soap', 90, 90, (p) => { const d = box(0, 8, 64, 40, 14); p.fill(d, C.ink, { a: 0.2, dx: 4, dy: 5 }); p.fill(d, C.pink); dots(p, d, -32, 0, 32, 28, C.red, { a: 0.5 }); p.line(d, C.ink, 3); p.fill(star(0, 8, 10), '#ffffff'); for (const [x, y, r] of [[-22, -22, 8], [-4, -30, 11], [18, -23, 6]]) { p.fill(oval(x, y, r), '#ffffff', { a: 0.85 }); p.line(oval(x, y, r), C.ink, 2.2); } });
add('lock', 90, 90, (p) => { p.at(0, 0, 24, 2, 2, () => { const d = 'M-8 -17L8 -17L9 15L3 18L0 5L-3 18L-9 15Z'; p.fill(d, '#d58a4a'); p.fill('M2 -17L8 -17L9 15L3 18L1 8Z', '#a9612d'); p.line(d, C.ink, 1.6); p.line('M-9 -4L9 -4', C.ink, 2.8); }); });
add('twoway', 90, 90, (p) => { p.line('M-20 -24C10 -44 34 -16 22 8', C.ink, 9); p.line('M-20 -24C10 -44 34 -16 22 8', C.green, 4.5); p.fill('M10 4L36 6L20 26Z', C.green); p.line('M10 4L36 6L20 26Z', C.ink, 2.6); p.line('M20 28C-10 46 -34 18 -22 -6', C.ink, 9); p.line('M20 28C-10 46 -34 18 -22 -6', C.red, 4.5); p.fill('M-10 -2L-36 -4L-20 -24Z', C.red); p.line('M-10 -2L-36 -4L-20 -24Z', C.ink, 2.6); });
add('bright', 90, 90, (p) => { p.at(0, 14, 0, 0.42, 0.62, () => list.basket.draw(p)); for (let i = -2; i <= 2; i++) p.at(0, 0, i * 28, 1, 1, () => { p.line('M0 -22L0 -38', C.ink, 7); p.line('M0 -22L0 -38', C.yellow, 3.6); }); });

// ───────── The people at the window ─────────
interface Face { skin: string; hair: string; wear: string; style: 'bun' | 'short' | 'bald' | 'bob' | 'curls' | 'tail' | 'cap' | 'scarf' | 'beret' | 'long'; more?: (p: Pic) => void; beard?: string; round?: number }
const glasses = (p: Pic): void => { for (const s of [-1, 1]) p.line(oval(s * 14, -4, 11), C.ink, 2.8); p.line('M-3 -5L3 -5', C.ink, 2.4); };
const FACES: Record<Who, Face> = {
  tofu: { skin: '#ffd2a8', hair: '#4a3040', wear: '#ffffff', style: 'scarf', round: 1.08 }, umbrella: { skin: '#e8b083', hair: '#6b7189', wear: C.green, style: 'short', beard: '#6b7189' }, bath: { skin: '#ffcfa6', hair: '#d8264a', wear: C.sky, style: 'bald', round: 1.12, more: (p) => { p.fill(box(0, -38, 44, 14, 4), '#ffffff'); p.line(box(0, -38, 44, 14, 4), C.ink, 2.4); } },
  noodle: { skin: '#c98a5c', hair: '#2a2030', wear: C.red, style: 'curls', beard: '#2a2030' }, dyer: { skin: '#ffd9b8', hair: '#8a55c8', wear: C.yellow, style: 'tail' }, clock: { skin: '#ffe0c4', hair: '#e7e3ee', wear: C.ink, style: 'short', more: glasses }, pigeon: { skin: '#d99d6e', hair: '#8f9bb8', wear: '#c67f34', style: 'cap', beard: '#8f9bb8', round: 1.06 },
  painter: { skin: '#8d5a3e', hair: '#231a2c', wear: C.pink, style: 'beret' }, post: { skin: '#ffd2a8', hair: '#c4592a', wear: C.green, style: 'cap' }, grandma: { skin: '#ffdcc0', hair: '#ffffff', wear: C.plum, style: 'bun', more: glasses },
};
function face(p: Pic, who: Who, glad: boolean): void {
  const f = FACES[who], r = f.round ?? 1, frame = box(0, 0, 120, 120, 14);
  p.fill(box(4, 5, 120, 120, 14), C.ink, { a: 0.25 }); p.fill(frame, glad ? '#ffe08a' : '#bfe6f2'); dots(p, frame, -60, -40, 60, 60, '#ffffff', { a: 0.7, gap: 10 });
  p.within(frame, () => {
    if (f.style === 'long' || f.style === 'tail' || f.style === 'beret') { const h = f.style === 'tail' ? 'M20 -34C52 -40 52 4 38 24C34 6 34 -8 22 -14Z' : 'M-34 -14C-44 30 -36 40 -28 44L28 44C38 40 44 30 34 -14Z'; p.fill(h, f.hair); p.line(h, C.ink, 2.6); }
    const b = 'M-46 66C-46 40 -26 32 0 32C26 32 46 40 46 66Z'; p.fill(b, f.wear); dots(p, b, -46, 40, 46, 66, C.ink, { a: 0.3 }); p.line(b, C.ink, 3); if (who === 'tofu') { p.fill('M-14 34L14 34L10 66L-10 66Z', C.blue, { a: 0.8 }); }
    p.fill(box(0, 28, 20, 18, 6), mix(f.skin, C.red, 0.2)); p.line('M-10 24L-10 34M10 24L10 34', C.ink, 2.6);
    if (f.style === 'curls') for (const [x, y] of [[-28, -18], [-22, -32], [-6, -40], [12, -39], [26, -28], [31, -14]] as P2[]) { p.fill(oval(x, y, 13), f.hair); }
    if (f.style === 'bun') { p.fill(oval(0, -48, 14), f.hair); p.line(oval(0, -48, 14), C.ink, 2.8); }
    for (const s of [-1, 1]) { p.fill(oval(s * 31 * r, 0, 6, 8), f.skin); p.line(oval(s * 31 * r, 0, 6, 8), C.ink, 2.4); }
    const head = blob([[-30 * r, -8], [-20 * r, -34], [0, -40], [20 * r, -34], [30 * r, -8], [24 * r, 18], [0, 30], [-24 * r, 18]]); p.fill(head, f.skin); p.line(head, C.ink, 3);
    if (f.beard) { const d = `M${-29 * r} 2C${-26 * r} 30 -10 36 0 36C10 36 ${26 * r} 30 ${29 * r} 2C22 12 12 8 0 8C-12 8 -22 12 ${-29 * r} 2Z`; p.fill(d, f.beard); p.line(d, C.ink, 2.6); }
    const hair = f.style === 'short' ? 'M-31 -6C-36 -46 36 -46 31 -6C24 -14 22 -24 14 -26C0 -20 -16 -22 -22 -24C-24 -16 -28 -12 -31 -6Z' : f.style === 'bun' ? 'M-31 -4C-38 -46 38 -46 31 -4C26 -20 12 -30 0 -30C-12 -30 -26 -20 -31 -4Z' : f.style === 'tail' || f.style === 'long' ? 'M-32 0C-38 -50 40 -48 32 -4C28 -18 10 -20 4 -30C-6 -18 -26 -18 -32 0Z' : '';
    if (hair) { p.fill(hair, f.hair); p.line(hair, C.ink, 2.8); }
    if (f.style === 'scarf') { const d = 'M-34 -6C-38 -50 38 -50 34 -6C24 -24 -24 -24 -34 -6Z'; p.fill(d, C.red); p.within(d, () => { for (const [x, y] of [[-22, -24], [-8, -34], [8, -28], [22, -26], [0, -42]] as P2[]) p.fill(oval(x, y, 3.4), '#ffffff'); }); p.line(d, C.ink, 2.8); p.fill('M30 -14L46 -20L42 -4Z', C.red); p.line('M30 -14L46 -20L42 -4Z', C.ink, 2.4); }
    if (f.style === 'cap') { const c = who === 'post' ? C.green : '#8a5424', d = 'M-33 -14C-34 -48 34 -48 33 -14Z'; p.fill(d, c); p.line(d, C.ink, 2.8); p.fill('M-36 -14C-20 -22 20 -22 44 -12C30 -6 -20 -8 -36 -14Z', mix(c, C.ink, 0.3)); p.line('M-36 -14C-20 -22 20 -22 44 -12C30 -6 -20 -8 -36 -14Z', C.ink, 2.6); if (who === 'post') p.fill(oval(0, -30, 5), C.yellow); }
    if (f.style === 'beret') { const d = 'M-38 -20C-44 -50 30 -56 40 -26C30 -16 -20 -12 -38 -20Z'; p.fill(d, C.blue); p.line(d, C.ink, 2.8); p.line('M0 -50L4 -56', C.ink, 4); }
    f.more?.(p);
    for (const s of [-1, 1]) { if (glad) p.line(`M${s * 14 - 6} -2Q${s * 14} -10 ${s * 14 + 6} -2`, C.ink, 3); else p.fill(oval(s * 14, -4, 3.2, 4), C.ink); p.fill(oval(s * 20, 8, 6, 4), C.red, { a: 0.35 }); }
    if (glad) { const m = 'M-10 13Q0 11 10 13Q8 25 0 25Q-8 25 -10 13Z'; p.fill(m, '#a3233a'); p.line(m, C.ink, 2.2); } else p.line('M-7 16Q0 21 7 16', C.ink, 2.6);
    p.line('M0 2Q4 6 0 8', C.ink, 2, { a: 0.7 });
  });
  p.line(frame, C.ink, 4);
}
for (const w of FOLK) { add('who-' + w, 132, 132, (p) => face(p, w, false)); add(`who-${w}-glad`, 132, 132, (p) => face(p, w, true)); }

// ───────── The yard from early to late ─────────
export const HOURS: { sky: string; low: string; left: string; right: string; far: string; glass: string }[] = [
  { sky: '#ffe9b0', low: '#fff8e2', left: '#f6b98a', right: '#f3d3a0', far: '#f5c9a6', glass: '#8fd3e8' },
  { sky: '#9fdcf2', low: '#e6f8fb', left: '#f7c65b', right: '#f39a86', far: '#c7e6d2', glass: '#5fb7e0' },
  { sky: '#6cc7ee', low: '#c9eefa', left: '#ef8b74', right: '#f8d06e', far: '#a5dccb', glass: '#3c93d6' },
  { sky: '#8fd6cf', low: '#fdf0c4', left: '#e8a04c', right: '#7fb7c9', far: '#cfe3a6', glass: '#ffe08a' },
  { sky: '#ff9d7a', low: '#ffd98f', left: '#a86aa8', right: '#e0647a', far: '#ffb98c', glass: '#ffe27a' },
];
function yard(p: Pic, n: number, W: number, H: number): void {
  const h = HOURS[n], l = -W / 2, r = W / 2, t = -H / 2, b = H / 2;
  p.fill(box(0, 0, W + 4, H + 4), { from: [0, t], to: [0, b], stops: [[0, h.sky], [0.75, h.low], [1, h.low]] });
  const sun: P2 = [[-110, -340], [90, -390], [40, -410], [-60, -360], [120, -250]][n] as P2; p.fill(oval(sun[0], sun[1], 58), '#ffffff', { a: 0.75 }); dots(p, box(0, 0, W, H), l, t, r, t + 420, '#ffffff', { a: 0.35, gap: 16, to: 'up', big: 0.4 });
  // Roofs at the far end of the lane, then the two walls leaning in.
  for (const [x, y, w, c] of [[-70, 190, 150, 0.1], [70, 150, 130, 0.2], [0, 260, 200, 0]] as [number, number, number, number][]) { const c1 = mix(h.far, C.ink, c); p.fill(`M${x - w / 2} ${b}L${x - w / 2} ${y}L${x} ${y - 46}L${x + w / 2} ${y}L${x + w / 2} ${b}Z`, c1); p.fill(box(x - 20, y + 40, 20, 26), h.glass); p.fill(box(x + 20, y + 40, 20, 26), h.glass); }
  for (const s of [-1, 1]) {
    const c = s < 0 ? h.left : h.right, e = s < 0 ? l : r, wall = `M${e} ${t}L${e - s * 104} ${t + 30}L${e - s * 150} ${b}L${e} ${b}Z`;
    p.fill(wall, c); dots(p, wall, Math.min(e, e - s * 150), t, Math.max(e, e - s * 150), b, mix(c, C.ink, 0.5), { a: 0.22, gap: 12 });
    p.fill(`M${e - s * 104} ${t + 30}L${e - s * 150} ${b}L${e - s * 160} ${b}L${e - s * 112} ${t + 30}Z`, mix(c, C.ink, 0.25));
    for (let i = 0; i < 6; i++) { const y = t + 120 + i * 156, w = 56 + i * 3, x = e - s * (44 + i * 5); p.fill(box(x, y, w, 84, 4), mix(c, '#ffffff', 0.5)); p.fill(box(x, y, w - 12, 72), h.glass); p.fill(`M${x - w / 2 + 6} ${y + 36}L${x + w / 2 - 6} ${y - 36}L${x + w / 2 - 6} ${y - 10}L${x - 4} ${y + 36}Z`, '#ffffff', { a: 0.35 }); p.fill(box(x, y, 4, 72), mix(c, '#ffffff', 0.5)); p.fill(box(x, y + 46, w + 12, 9, 2), mix(c, C.ink, 0.35)); if ((i + n + (s > 0 ? 1 : 0)) % 3 === 0) for (const q of [-16, 0, 16]) { p.fill(oval(x + q, y + 34, 11), mix(C.green, h.low, 0.25)); p.fill(oval(x + q + 3, y + 30, 3.4), q ? C.red : C.yellow); } }
  }
  // The band where the washing hangs stays quiet.
  p.fill(box(0, 0, W + 4, H + 4), h.low, { a: 0.34 });
}
for (let n = 0; n < 5; n++) add('yard-' + n, 600, 1000, (p) => yard(p, n, 600, 1000), 1);
add('sill', 560, 74, (p) => { p.fill(box(0, 8, 556, 46, 4), '#c67f34'); dots(p, box(0, 8, 556, 46, 4), -278, 0, 278, 32, C.ink, { a: 0.3 }); p.fill(box(0, -18, 560, 20, 4), '#f2bd6a'); p.line('M-280 -28L280 -28M-280 -8L280 -8M-280 32L280 32', C.ink, 3); });
add('cat', 130, 80, (p) => { const d = 'M-56 30C-60 -6 -30 -22 0 -20C34 -18 56 0 54 30Z'; p.fill(d, '#f08a3c'); p.within(d, () => { for (const x of [-30, -12, 6, 24]) p.line(`M${x} -30L${x + 6} -4`, '#c45a1e', 6); }); p.line(d, C.ink, 3); const h = 'M-60 28C-64 6 -54 -4 -52 -16L-42 -4L-26 -4L-16 -16C-14 -4 -6 6 -10 28C-20 36 -50 36 -60 28Z'; p.fill(h, '#f59a4c'); p.line(h, C.ink, 3); p.line('M-48 10Q-44 14 -40 10M-30 10Q-26 14 -22 10', C.ink, 2.6); p.fill('M-38 16L-32 16L-35 20Z', C.red); p.line('M54 28C70 26 66 6 56 10', C.ink, 9); p.line('M54 28C70 26 66 6 56 10', '#f08a3c', 5); });
add('cover', 836, 470.5, (p) => {
  yard(p, 2, 840, 480);
  const line = (y: number, all: number[], from: number, gap: number, s: number, look?: Record<number, number>): void => { p.line(`M-420 ${y - 8}C-200 ${y + 6} 200 ${y + 6} 420 ${y - 8}`, C.ink, 6); p.line(`M-420 ${y - 8}C-200 ${y + 6} 200 ${y + 6} 420 ${y - 8}`, C.cream, 2.4); all.forEach((n, i) => { const x = from + i * gap; p.at(x, y + 40 * s, ((i * 37) % 9) - 4, s, s, () => sock(p, n, look?.[i] ?? 0)); p.at(x - 6 * s, y, 0, s, s, () => list.peg.draw(p)); }); };
  line(-176, [4, 1, 6, 3, 8, 2, 7], -330, 110, 1.35, { 2: 1, 3: 1 }); line(-10, [2, 7, 6, 3, 5, 1, 4], -330, 110, 1.35, { 2: -1, 3: -1 });
  p.at(-20, 178, 0, 1.45, 1.45, () => { p.at(0, -36, 0, 1, 1, () => list['basket-in'].draw(p)); p.at(-52, -48, -24, 1, 1, () => sock(p, 5, 0)); p.at(0, -58, 10, 1, 1, () => sock(p, 1, 0)); p.at(52, -46, 30, 1, 1, () => sock(p, 2, 0)); list.basket.draw(p); });
  p.at(-318, 150, 0, 1.35, 1.35, () => face(p, 'grandma', true)); p.at(300, 180, 0, 1.4, 1.4, () => list.cat.draw(p));
});

export const PICTURE_NAMES = Object.keys(list);
export function drawing(name: string): Pic { const l = list[name], p = new Pic(l.width, l.height, l.k); l.draw(p); return p; }
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });
const made = new Set<string>();
/** Makes sure that these pictures exist; draws the ones that no painter has made. */
export function need(ctx: Ctx, names: string[]): void {
  const tool = paint(ctx);
  for (const n of names) if (!PICTURES[n] && !made.has(n)) { tool.write(n, drawing(n).bytes(), sizeOf(n)); made.add(n); }
}
