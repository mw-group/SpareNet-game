// Every picture of Open at Eight, one name and one function each: folded planes of coloured paper in the light of dusk. A
// picture of the same name in PICTURES (made later by a painter) takes the place of the drawn one.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, box, mix, noise, oval } from './draw';
import { KINDS, TOOLS } from './garden';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};

type P2 = [number, number];
type Draw = { width: number; height: number; k?: number; draw: (p: Pic) => void };
const list: Record<string, Draw> = {};
const add = (name: string, width: number, height: number, draw: (p: Pic) => void, k = 2): void => { list[name] = { width, height, draw, k }; };
const poly = (l: P2[]): string => 'M' + l.map((q) => `${q[0].toFixed(2)} ${q[1].toFixed(2)}`).join('L') + 'Z';
const ink = '#14244a';

/** One folded plane: a flat colour, lighter when it looks to the upper left. */
function plane(p: Pic, l: P2[], c: string, light = 0): void { p.fill(poly(l), light > 0 ? mix(c, '#fff3dc', light) : mix(c, ink, -light)); }
/** A cut stone: planes from every side to one point. */
function gem(p: Pic, l: P2[], c: string, top?: P2, deep = 0.3): void {
  const m: P2 = top ?? [l.reduce((s, q) => s + q[0], 0) / l.length, l.reduce((s, q) => s + q[1], 0) / l.length]; p.fill(poly(l), c);
  l.forEach((a, i) => { const b = l[(i + 1) % l.length], x = (a[0] + b[0]) / 2 - m[0], y = (a[1] + b[1]) / 2 - m[1], d = Math.hypot(x, y) || 1; plane(p, [a, b, m], c, ((-x * 0.55 - y * 0.83) / d) * deep); });
}
const ring = (x: number, y: number, rx: number, ry: number, n: number, turn = 0): P2[] => Array.from({ length: n }, (_, i) => { const a = turn + (i / n) * 6.2832; return [x + Math.cos(a) * rx, y + Math.sin(a) * ry] as P2; });
const shadow = (p: Pic, x: number, y: number, rx: number, ry: number, a = 0.4): void => { p.fill(oval(x, y, rx, ry), '#0a1734', { a, blur: ry * 0.7 }); };

// ───────── The ground ─────────
/** Uneven triangles over the whole picture. */
function folds(p: Pic, W: number, H: number, step: number, colour: (x: number, y: number) => string, deep = 0.12, seed = 3): void {
  const at = (i: number, j: number): P2 => [-W / 2 + (i + (noise(i * 3.1 + seed, j * 2.7) - 0.5) * 0.8) * step, -H / 2 + (j + (noise(i * 2.3, j * 3.3 + seed) - 0.5) * 0.8) * step];
  for (let j = -1; j <= H / step + 1; j++) for (let i = -1; i <= W / step + 1; i++) { const a = at(i, j), b = at(i + 1, j), c = at(i, j + 1), d = at(i + 1, j + 1), flip = (i + j) & 1; (flip ? [[a, b, c], [b, d, c]] : [[a, b, d], [a, d, c]]).forEach((t, n) => { const x = (t[0][0] + t[1][0] + t[2][0]) / 3, y = (t[0][1] + t[1][1] + t[2][1]) / 3, v = (noise(i * 1.7 + n * 5 + seed, j * 1.9 + n * 3) - 0.5) * 2 * deep; const col = colour(x, y), f = v > 0 ? mix(col, '#d8f0dc', v) : mix(col, ink, -v); p.fill(poly(t as P2[]), f); p.line(poly(t as P2[]), f, 1); }); }
}
export const STEPC = 58, stepR = (rows: number): number => (rows <= 4 ? 126 : rows <= 6 ? 112 : rows <= 7 ? 98 : 88);
/** Where the plots of a garden with `rows` rows lie on the screen; y up. */
export const place = (c: number, r: number, rows: number): P2 => [(r - (rows + 0.55) / 2) * stepR(rows) - 4, (2.5 - c) * STEPC - 32];
function bush(p: Pic, x: number, y: number, r: number, c: string): void { shadow(p, x + 5, y + r * 0.62, r * 0.95, r * 0.3, 0.35); gem(p, ring(x, y, r, r * 0.8, 7, x), c, [x - r * 0.18, y - r * 0.28], 0.34); }
function yard(p: Pic, rows: number, stream: boolean): void {
  folds(p, 1280, 760, 62, (x, y) => mix('#2c5f62', '#1f4552', Math.min(1, Math.hypot(x / 620, y / 380))), 0.14);
  const [l] = place(0, 0, rows), [e] = place(0, rows, rows), x0 = l - 64, x1 = e + 66, y0 = -146, y1 = 208; shadow(p, (x0 + x1) / 2, y1 + 6, (x1 - x0) / 2, 20, 0.3);
  // The lawn, a little lighter, and stepping stones from the well to the gate.
  p.within(poly([[x0 + 14, y0], [x1 - 14, y0], [x1, y0 + 18], [x1, y1 - 18], [x1 - 14, y1], [x0 + 14, y1], [x0, y1 - 18], [x0, y0 + 18]]), () => folds(p, 1280, 760, 47, (_x, y) => mix('#4b8f79', '#3b7a70', (y + 180) / 400), 0.1, 9));
  if (stream) { const y = -place(2.5, 0, rows)[1], a = l + 48; for (const [h, c] of [[19, '#2b6470'], [13, '#4b9fb8']] as const) p.fill(poly([[a, y], [a + 20, y - h], [e + 22, y - h], [e + 38, y], [e + 22, y + h], [a + 16, y + h]]), c); for (let i = 0; i < 10; i++) plane(p, [[a + 24 + i * 37, y - 6 + (i % 3) * 5], [a + 52 + i * 37, y - 8 + (i % 3) * 5], [a + 38 + i * 37, y - 3 + (i % 3) * 5]], '#8fd0dc'); const bx = place(0, 2.5, rows)[0]; shadow(p, bx, y + 24, 36, 8, 0.5); for (let k = 0; k < 6; k++) gem(p, [[bx - 30, y - 38 + k * 13], [bx + 30, y - 38 + k * 13], [bx + 30, y - 27 + k * 13], [bx - 30, y - 27 + k * 13]], '#b98a58', undefined, 0.18); for (const s of [-1, 1]) gem(p, [[bx + s * 33 - 4, y - 46], [bx + s * 33 + 4, y - 46], [bx + s * 33 + 4, y + 44], [bx + s * 33 - 4, y + 44]], '#8a5e3c', undefined, 0.2); }
  else for (let i = 0; i < 20; i++) { const x = l + 52 + i * 47; if (x > e + 50) break; gem(p, ring(x, 32 + (i % 2 ? 5 : -5), 15, 9, 6, i), '#7ba396', undefined, 0.14); }
  // A hedge all round, open at the gate on the right.
  for (let x = x0 - 6; x < x1 + 20; x += 44) bush(p, x, y0 - 16 + noise(x, 1) * 8, 30 + noise(x, 4) * 8, noise(x, 7) > 0.5 ? '#2f6f63' : '#28605e'); for (let y = y0 + 22; y < y1; y += 42) { bush(p, x0 - 18, y, 29, '#2a6660'); if (Math.abs(y - 32) > 62) bush(p, x1 + 20, y, 30, '#2f6f63'); } for (let x = x0 - 6; x < x1 + 20; x += 46) bush(p, x, y1 + 20 + noise(x, 3) * 8, 32 + noise(x, 9) * 6, noise(x, 2) > 0.5 ? '#2a6660' : '#245656');
}
for (let r = 2; r <= 8; r++) add('yard-' + r, 1280, 760, (p) => yard(p, r, false), 1);
add('yard-4s', 1280, 760, (p) => yard(p, 4, true), 1);
add('bed', 84, 50, (p) => { shadow(p, 2, 8, 38, 13, 0.4); gem(p, ring(0, 3, 38, 17, 9, 0.3), '#5b4a44', [-3, -2], 0.26); gem(p, ring(0, 1, 27, 10, 8, 0.7), '#443a40', [0, 0], 0.18); });
add('bed-wet', 84, 50, (p) => { shadow(p, 2, 8, 38, 13, 0.4); gem(p, ring(0, 3, 38, 17, 9, 0.3), '#3f3a48', [-3, -2], 0.26); gem(p, ring(0, 1, 27, 10, 8, 0.7), '#2d3148', [0, 0], 0.2); for (const [x, y] of [[-14, 2], [4, 6], [16, -1]]) plane(p, [[x - 6, y], [x, y - 2], [x + 6, y], [x, y + 2]], '#7fb6d0'); });
add('ring', 100, 62, (p) => { p.line(poly(ring(0, 2, 43, 22, 9, 0.3)), '#ffcf6b', 5); });
add('ghost', 60, 34, (p) => { for (const s of [-1, 1]) p.fill(oval(s * 10, s * 5, 8, 4.5), '#16243f', { a: 0.5 }); });

// ───────── Flowers. The foot of the stem is at y = 46 ─────────
interface Look { c: string; heart: string; leaf: string; head: 'trumpet' | 'cluster' | 'star' | 'fringe' | 'cup' | 'spike' | 'grand' | 'bell' | 'pad'; tall: number }
export const LOOK: Look[] = [
  { c: '#f6f3ff', heart: '#ffd98a', leaf: '#5aa27c', head: 'trumpet', tall: 40 }, { c: '#ffe58a', heart: '#fff8dc', leaf: '#4d9a86', head: 'cluster', tall: 46 }, { c: '#ff7f7a', heart: '#ffe2a8', leaf: '#6fae72', head: 'star', tall: 52 }, { c: '#d9f2ec', heart: '#8fd6b8', leaf: '#6aa38c', head: 'star', tall: 56 }, { c: '#f08ac0', heart: '#fff0f6', leaf: '#7fa9a0', head: 'fringe', tall: 38 },
  { c: '#ffc93f', heart: '#fff2b0', leaf: '#58a06a', head: 'cup', tall: 50 }, { c: '#6f8cff', heart: '#dfe6ff', leaf: '#5a9f8a', head: 'spike', tall: 58 }, { c: '#fffaf0', heart: '#ffe28a', leaf: '#4f947a', head: 'grand', tall: 44 }, { c: '#7fdcf5', heart: '#f2fdff', leaf: '#6fb07c', head: 'bell', tall: 40 }, { c: '#b88cff', heart: '#ffe9a0', leaf: '#3f8f80', head: 'pad', tall: 24 },
];
/** Petals round a point, each folded along its middle. */
function petals(p: Pic, x: number, y: number, n: number, r: number, wide: number, c: string, turn = 0, flat = 1, from = 0.12): void {
  for (let i = 0; i < n; i++) { const a = turn + (i / n) * 6.2832 - 1.5708, u: P2 = [Math.cos(a), Math.sin(a) * flat], v: P2 = [-Math.sin(a), Math.cos(a) * flat], q = (d: number, s: number): P2 => [x + u[0] * d * r + v[0] * s * r, y + u[1] * d * r + v[1] * s * r], light = (-u[0] * 0.5 - u[1] * 0.8) * 0.14; plane(p, [q(from, 0), q(0.62, wide), q(1, 0)], c, light + 0.05); plane(p, [q(from, 0), q(0.62, -wide), q(1, 0)], c, light - 0.13); }
}
function stalk(p: Pic, k: Look, droop = 0): void {
  const t = 46 - k.tall; p.line(droop ? `M0 46Q-2 ${t + 14} ${droop * 0.5} ${t + 6}Q${droop} ${t + 2} ${droop} ${t + 14}` : `M0 46Q-3 ${46 - k.tall * 0.5} 0 ${t}`, mix(k.leaf, ink, 0.25), 4.4);
  for (const s of [-1, 1]) { const y = 42 - (s > 0 ? 8 : 0), a: P2 = [0, y], b: P2 = [s * 17, y - 15], c: P2 = [s * 30, y - 9], d: P2 = [s * 18, y - 1]; plane(p, [a, b, c], k.leaf, 0.12); plane(p, [a, c, d], k.leaf, -0.2); }
}
function bud(p: Pic, k: Look, x: number, y: number, s = 1): void { const c = mix(k.c, '#fff6df', 0.3); p.fill(oval(x, y - 4 * s, 13 * s), { at: [x, y - 4 * s], r: 13 * s, stops: [[0, '#fff1c480'], [1, '#fff1c400']] }); plane(p, [[x, y - 17 * s], [x - 8 * s, y - 3 * s], [x, y + 5 * s]], c, 0.1); plane(p, [[x, y - 17 * s], [x + 8 * s, y - 3 * s], [x, y + 5 * s]], c, -0.22); plane(p, [[x - 8 * s, y - 3 * s], [x, y + 8 * s], [x + 8 * s, y - 3 * s], [x, y + 1 * s]], k.leaf, -0.1); }
function head(p: Pic, k: Look): void {
  const y = 46 - k.tall, dot = (r: number, dy = 0): void => gem(p, ring(0, y + dy, r, r * 0.86, 6), k.heart, undefined, 0.2);
  if (k.head === 'trumpet') { gem(p, ring(0, y - 4, 29, 26, 5, -1.5708), k.c, [0, y - 2], 0.2); petals(p, 0, y - 3, 5, 25, 0.12, '#cfc8f0', 0.6283); dot(6, -3); }
  if (k.head === 'cluster') { for (const [x, dy, r] of [[-17, 4, 12], [16, 6, 12], [-9, -14, 13], [12, -13, 12], [0, 0, 14], [1, -26, 11]]) { petals(p, x, y + dy, 5, r, 0.3, k.c, x * 0.1); p.fill(oval(x, y + dy, 2.6), k.heart); } }
  if (k.head === 'star') { const five = k.c === '#d9f2ec'; petals(p, 0, y - 2, five ? 5 : 6, 33, five ? 0.24 : 0.15, k.c, 0.2); if (!five) for (let i = 0; i < 6; i++) { const a = i * 1.0472 + 0.1; p.line(`M0 ${y - 2}L${Math.cos(a) * 26} ${y - 2 + Math.sin(a) * 24}`, k.heart, 1.8); p.fill(oval(Math.cos(a) * 27, y - 2 + Math.sin(a) * 25, 2.6), '#c9562e'); } dot(five ? 7 : 5, -2); }
  if (k.head === 'fringe') { petals(p, 0, y - 2, 9, 28, 0.2, k.c); petals(p, 0, y - 2, 9, 19, 0.2, mix(k.c, '#a02f6a', 0.35), 0.35); dot(6, -2); }
  if (k.head === 'cup') { petals(p, 0, y - 3, 4, 31, 0.44, k.c, 0.785); petals(p, 0, y - 3, 4, 18, 0.3, mix(k.c, '#ff9a3f', 0.4)); dot(6, -3); }
  if (k.head === 'spike') for (let i = 0; i < 8; i++) { const s = i % 2 ? 1 : -1, yy = y + 20 - i * 8, r = 15 - i * 1.15; petals(p, s * (8 - i * 0.7), yy, 5, r, 0.32, i % 3 ? k.c : mix(k.c, '#a9b9ff', 0.4), i); p.fill(oval(s * (8 - i * 0.7), yy, 2.4), k.heart); }
  if (k.head === 'grand') { petals(p, 0, y - 4, 11, 42, 0.13, mix(k.c, '#e7b9a4', 0.35), 0.1); petals(p, 0, y - 4, 10, 34, 0.2, k.c); petals(p, 0, y - 4, 8, 22, 0.24, mix(k.c, '#ffe9c0', 0.5), 0.3); dot(8, -4); }
  if (k.head === 'bell') for (const [x, dy, s] of [[-15, 6, 0.85], [14, 4, 0.9], [0, -10, 1.1]] as const) { const Y = y + dy; plane(p, [[x - 6 * s, Y - 13 * s], [x + 1, Y - 15 * s], [x, Y + 13 * s], [x - 15 * s, Y + 12 * s]], k.c, 0.12); plane(p, [[x + 1, Y - 15 * s], [x + 7 * s, Y - 12 * s], [x + 15 * s, Y + 12 * s], [x, Y + 13 * s]], k.c, -0.16); for (const q of [-9, 0, 9]) plane(p, [[x + (q - 6) * s, Y + 11 * s], [x + (q + 6) * s, Y + 11 * s], [x + q * s, Y + 20 * s]], k.heart, 0); }
  if (k.head === 'pad') { gem(p, ring(-13, 42, 28, 9, 8), k.leaf, undefined, 0.2); gem(p, ring(18, 45, 22, 7, 8), k.leaf, undefined, 0.2); petals(p, 0, y + 6, 11, 36, 0.17, k.c, 0, 0.72); petals(p, 0, y + 1, 8, 25, 0.22, mix(k.c, '#ffe6ff', 0.45), 0.3, 0.8); dot(7, 0); }
}
KINDS.forEach((q, i) => {
  const k = LOOK[i];
  add('shut-' + q.id, 100, 116, (p) => { shadow(p, 0, 47, 20, 5, 0.4); stalk(p, k); if (k.head === 'cluster') { bud(p, k, -13, 46 - k.tall + 4, 1.25); bud(p, k, 13, 46 - k.tall, 1.25); bud(p, k, 0, 46 - k.tall - 12, 1.15); } else if (k.head === 'spike') for (let n = 0; n < 5; n++) bud(p, k, n % 2 ? 7 : -7, 46 - k.tall + 20 - n * 9.5, 1.15); else bud(p, k, 0, 46 - k.tall, k.head === 'grand' ? 2.3 : 2.1); });
  add('open-' + q.id, 100, 116, (p) => { shadow(p, 0, 47, 22, 6, 0.4); if (k.head !== 'pad') stalk(p, k); head(p, k); });
  add('gone-' + q.id, 100, 116, (p) => { shadow(p, 0, 47, 20, 5, 0.4); const g = { ...k, leaf: mix(k.leaf, '#5d6f78', 0.5) }; stalk(p, g, 15); const y = 46 - k.tall + 22, c = mix(k.c, '#6a6a80', 0.55); for (const [x, s] of [[9, 0.2], [15, 0], [21, -0.2]]) plane(p, [[15, y - 10], [x - 4, y + 10 + s * 8], [x + 4, y + 9]], c, -0.05 + s); });
  add('glow-' + q.id, 128, 128, (p) => p.fill(oval(0, 0, 62), { at: [0, 0], r: 62, stops: [[0, k.c + 'aa'], [0.4, k.c + '4a'], [1, k.c + '00']] }), 1);
});
add('water', 44, 44, (p) => { for (const [x, y, s] of [[0, -4, 1], [-12, 8, 0.7], [12, 9, 0.7]]) { plane(p, [[x, y - 13 * s], [x - 7 * s, y + 3 * s], [x, y + 9 * s]], '#a9e2f5', 0.2); plane(p, [[x, y - 13 * s], [x + 7 * s, y + 3 * s], [x, y + 9 * s]], '#6dbadb', 0); } });
add('well', 116, 136, (p) => { shadow(p, 4, 50, 46, 12, 0.5); gem(p, [[-42, 14], [42, 14], [38, 52], [16, 60], [-16, 60], [-38, 52]], '#8a93a8', [-6, 30], 0.24); for (const [x, y] of [[-20, 26], [10, 24], [24, 40], [-6, 44], [-28, 42]]) gem(p, [[x - 9, y - 5], [x + 8, y - 6], [x + 10, y + 5], [x - 8, y + 6]], '#a5aec0', undefined, 0.16); gem(p, ring(0, 14, 42, 15, 10), '#6f7a94', undefined, 0.14); p.fill(oval(0, 14, 32, 10), '#1c3a64'); plane(p, [[-18, 13], [2, 9], [12, 14], [-6, 17]], '#6fb7d4'); for (const s of [-1, 1]) gem(p, [[s * 36 - 4, -40], [s * 36 + 4, -40], [s * 36 + 4, 16], [s * 36 - 4, 16]], '#8a5e3c'); plane(p, [[-54, -34], [0, -64], [0, -40]], '#d97b5c', 0.14); plane(p, [[54, -34], [0, -64], [0, -40]], '#d97b5c', -0.2); plane(p, [[-54, -34], [0, -40], [54, -34], [0, -28]], '#a7523f', 0); p.line('M0 -34L0 6', '#e8d7b0', 2.4); });

// ───────── People ─────────
interface Man { coat: string; hair: string; skin?: string; hat?: string; tall?: number; more?: (p: Pic) => void; old?: boolean }
function person(p: Pic, m: Man, x = 0, step = 0, s = 1): void {
  p.at(x, 0, 0, s, s, () => {
    const t = (m.tall ?? 1) * 62, y = 54 - t, sk = m.skin ?? '#f0bd94'; shadow(p, 0, 55, 22, 6, 0.45);
    for (const d of [-1, 1]) { const lift = step === d ? 6 : 0; gem(p, [[d * 8 - 6, 34], [d * 8 + 6, 34], [d * 9 + 7, 55 - lift], [d * 9 - 7, 55 - lift]], '#27324f', undefined, 0.16); }
    plane(p, [[0, y], [-13, y + 3], [-22, 40], [0, 43]], m.coat, 0.12); plane(p, [[0, y], [13, y + 3], [22, 40], [0, 43]], m.coat, -0.18); plane(p, [[-13, y + 3], [-20, 28], [-13, 31], [-7, y + 12]], m.coat, 0.26); plane(p, [[13, y + 3], [20, 28], [13, 31], [7, y + 12]], m.coat, -0.32); for (const d of [-1, 1]) p.fill(oval(d * 17, 31, 4.6), sk);
    const h = y - 13; gem(p, ring(0, h, 16, 17, 8, 0.39), sk, [-3, h - 3], 0.13); p.fill(poly([[-17, h - 1], [-13, h - 15], [0, h - 20], [13, h - 15], [17, h - 1], [9, h - 9], [-6, h - 9]]), m.hair); plane(p, [[-17, h - 1], [-13, h - 15], [0, h - 20], [-6, h - 9]], m.hair, 0.16);
    for (const d of [-1, 1]) p.fill(oval(d * 6, h + 1, 2.1, 2.7), '#24233a'); p.line(`M-4 ${h + 8}Q0 ${h + 11} 4 ${h + 8}`, '#8a4438', 1.8); for (const d of [-1, 1]) p.fill(oval(d * 10, h + 6, 3), '#f08a78', { a: 0.4 }); if (m.old) p.line(`M-10 ${h - 5}L-3 ${h - 4}M3 ${h - 4}L10 ${h - 5}`, '#ffffff', 2);
    if (m.hat) { plane(p, [[-25, h - 7], [0, h - 28], [0, h - 5]], m.hat, 0.14); plane(p, [[25, h - 7], [0, h - 28], [0, h - 5]], m.hat, -0.16); }
    m.more?.(p);
  });
}
const can = (p: Pic, x: number, y: number, c: string, tip = 0): void => { p.at(x, y, tip, 1, 1, () => { p.line('M-10 -8Q0 -22 10 -8', mix(c, ink, 0.35), 3); gem(p, [[-11, -8], [9, -8], [11, 10], [-12, 10]], c, [-3, 0], 0.24); p.line('M10 2L25 -9', mix(c, ink, 0.15), 4.4); plane(p, [[22, -14], [31, -8], [24, -4]], c, 0.2); }); };
const HERO: Man = { coat: '#ef7f5f', hair: '#4a3040', hat: '#f2cf86' };
([['hero-0', 0], ['hero-1', 1], ['hero-2', -1]] as const).forEach(([n, st]) => add(n, 104, 120, (p) => { person(p, HERO, -6, st); can(p, 20, 34, '#7fc4c8'); }));
add('hero-w', 104, 120, (p) => { person(p, HERO, -10); can(p, 18, 18, '#7fc4c8', 30); for (const [x, y] of [[40, 26], [45, 36], [38, 42]]) plane(p, [[x, y - 5], [x - 3, y + 2], [x + 3, y + 2]], '#a9e2f5', 0.1); });
const GUESTS: ((p: Pic) => void)[] = [
  (p) => person(p, { coat: '#8c7fc0', hair: '#e6e6f0', old: true, tall: 0.86, more: (q) => { q.fill(oval(0, -25, 7), '#d8d8e6'); gem(q, [[14, 30], [28, 30], [26, 44], [16, 44]], '#f6efe0'); } }),
  (p) => person(p, { coat: '#f4efe6', hair: '#6a4634', more: (q) => { gem(q, ring(0, -42, 17, 10, 7), '#ffffff', undefined, 0.12); gem(q, [[14, 26], [36, 22], [38, 30], [16, 34]], '#d99a4e'); } }),
  (p) => { person(p, { coat: '#58b0c0', hair: '#33283c', tall: 0.72 }, -28, 0, 0.8); person(p, { coat: '#f2b544', hair: '#8a4a2c', tall: 0.66 }, 28, 0, 0.8); person(p, { coat: '#e3697c', hair: '#4a2f2a', tall: 0.8 }, 0, 0, 0.8); },
  (p) => person(p, { coat: '#2f5f9a', hair: '#d6a45c', skin: '#d99c6e', tall: 1.05, more: (q) => { gem(q, [[-17, -44], [17, -44], [14, -36], [-14, -36]], '#f3f6fa'); gem(q, ring(-24, 36, 11, 14, 7), '#d8c49a'); } }),
  (p) => person(p, { coat: '#3c3a52', hair: '#b0522f', more: (q) => { gem(q, [[-14, -36], [10, -42], [18, -34], [-12, -30]], '#a8324a'); gem(q, [[14, 14], [40, 10], [42, 36], [16, 38]], '#f7f1e2'); plane(q, [[20, 18], [36, 16], [30, 30]], '#5b74c0'); } }),
  (p) => person(p, { coat: '#476a64', hair: '#8a8f9c', old: true, more: (q) => { for (const d of [-1, 1]) q.line(oval(d * 6, -19, 5), '#f0e0b0', 1.6); q.line('M18 34L36 6', '#c9a055', 6); } }),
  (p) => { person(p, { coat: '#d4627c', hair: '#33283c', tall: 0.95 }, -20, 0, 0.9); person(p, { coat: '#4f7fb8', hair: '#6a4634' }, 20, 0, 0.9); },
  (p) => person(p, { coat: '#eef3f6', hair: '#2f3348', more: (q) => { q.line('M-7 0Q0 16 8 0', '#3d5a78', 3); q.fill(oval(8, 14, 3.6), '#8fa4b8'); } }),
  (p) => person(p, { coat: '#b8432f', hair: '#26222e', skin: '#cf9268', more: (q) => { gem(q, [[-16, -34], [16, -34], [16, -28], [-16, -28]], '#f5f0e2'); q.line('M20 34L30 -6', '#8a5e3c', 4); q.fill(oval(30, -10, 8), '#ffcf6b'); } }),
  (p) => person(p, { coat: '#5a7f68', hair: '#f4f4f6', old: true, hat: '#d8c08a', more: (q) => { q.line('M-22 54L-26 14', '#8a5e3c', 4); } }),
];
GUESTS.forEach((f, i) => add('guest-' + i, 120, 124, f));

// ───────── The gate, the clock, marks and buttons ─────────
for (const on of [0, 1]) add('gate-' + on, 130, 210, (p) => { shadow(p, 6, 88, 50, 12, 0.5); if (on) p.fill(oval(0, 30, 62, 86), { at: [0, 30], r: 62, stops: [[0, '#fff0bcee'], [0.5, '#ffd98a88'], [1, '#ffd98a00']] }); for (const s of [-1, 1]) { gem(p, [[s * 44 - 9, -40], [s * 44 + 9, -40], [s * 44 + 10, 90], [s * 44 - 10, 90]], '#b9c2cc', [s * 44 - 2, 20], 0.2); gem(p, ring(s * 44, -48, 13, 11, 7), '#d5dbe2'); } gem(p, [[-58, -52], [-34, -78], [34, -78], [58, -52], [40, -58], [-40, -58]], '#d97b5c', [0, -74], 0.24); if (on) for (const s of [-1, 1]) gem(p, [[s * 35, -30], [s * 56, -18], [s * 56, 96], [s * 35, 84]], '#3f7a74', undefined, 0.2); else { for (const s of [-1, 1]) gem(p, [[s, -30], [s * 34, -34], [s * 34, 84], [s, 84]], '#3f7a74', [s * 17, 20], 0.18); for (const x of [-26, -13, 13, 26]) p.line(`M${x} -20L${x} 78`, '#2c5a5a', 2.6); p.fill(oval(-5, 28, 3), '#ffcf6b'); p.fill(oval(5, 28, 3), '#ffcf6b'); } gem(p, ring(0, -84, 11, 14, 6, 0.5), on ? '#ffe9a8' : '#9aa6b8', undefined, 0.2); });
add('lamp', 34, 34, (p) => { p.fill(oval(0, 0, 16), { at: [0, 0], r: 16, stops: [[0, '#ffe9a8'], [0.5, '#ffcf6b99'], [1, '#ffcf6b00']] }); gem(p, ring(0, 0, 8, 9, 6), '#ffdf8a', undefined, 0.24); });
add('dial', 92, 92, (p) => { shadow(p, 0, 6, 40, 36, 0.4); gem(p, ring(0, 0, 43, 43, 12, 0.26), '#f3ead2', [-4, -5], 0.1); gem(p, ring(0, 0, 36, 36, 12, 0.26), '#fbf6e6', [-3, -4], 0.05); for (let i = 0; i < 12; i++) { const a = i * 0.5236, r = i % 3 ? 29 : 27; p.fill(oval(Math.sin(a) * 29, -Math.cos(a) * 29, i % 3 ? 1.8 : 3), i === 8 ? '#ef7f5f' : ink); void r; } p.fill(oval(Math.sin(8 * 0.5236) * 29, -Math.cos(8 * 0.5236) * 29, 5), '#ef7f5f'); });
add('hand-h', 8, 48, (p) => plane(p, [[-3.4, 4], [0, -21], [3.4, 4]], ink)); add('hand-m', 8, 66, (p) => plane(p, [[-2.8, 5], [0, -31], [2.8, 5]], '#ef7f5f'));
add('drop', 30, 36, (p) => { plane(p, [[0, -16], [-11, 4], [0, 15]], '#8fdcf2', 0.24); plane(p, [[0, -16], [11, 4], [0, 15]], '#5cb2d8', 0); }); add('drop-0', 30, 36, (p) => { p.line(poly([[0, -15], [-10, 4], [0, 14], [10, 4]]), '#7fa6c6', 2.4); });
add('coin', 40, 40, (p) => { gem(p, ring(0, 0, 17, 17, 8, 0.39), '#ffcf6b', undefined, 0.26); petals(p, 0, 0, 5, 11, 0.3, '#d98a3c'); });
add('tick', 40, 40, (p) => { gem(p, ring(0, 0, 18, 18, 8, 0.39), '#ffcf6b', undefined, 0.2); p.line('M-9 0L-2 8L10 -8', ink, 5); }); add('cross', 40, 40, (p) => { gem(p, ring(0, 0, 18, 18, 8, 0.39), '#5d7f9e', undefined, 0.2); p.line('M-7 0L7 0', '#e9f1f5', 5); });
add('ribbon', 40, 34, (p) => { for (const s of [-1, 1]) { plane(p, [[0, 0], [s * 17, -11], [s * 15, 6]], '#ff6f86', s < 0 ? 0.16 : -0.1); plane(p, [[0, 0], [s * 4, 15], [s * 11, 13]], '#d94a6c', 0); } p.fill(oval(0, 0, 4), '#ffb3c0'); });
add('page', 60, 60, (p) => { gem(p, [[-18, -24], [12, -24], [20, -15], [20, 24], [-18, 24]], '#f6efdc', undefined, 0.08); for (let i = 0; i < 4; i++) p.line(`M-11 ${-10 + i * 9}L${i === 3 ? 4 : 13} ${-10 + i * 9}`, '#8a93a8', 2.4); });
add('finger', 70, 90, (p) => { p.at(0, 0, -14, 1, 1, () => { gem(p, [[-7, -36], [3, -39], [9, -32], [10, 0], [26, 8], [24, 30], [8, 38], [-14, 34], [-26, 10], [-18, 4], [-8, 12]], '#fbe3cc', [0, 10], 0.16); p.line(poly([[-7, -36], [3, -39], [9, -32], [10, 0], [26, 8], [24, 30], [8, 38], [-14, 34], [-26, 10], [-18, 4], [-8, 12]]), ink, 2.6); }); });
const plate = (p: Pic, c = '#2f5583'): void => { gem(p, [[-22, -30], [22, -30], [30, -22], [30, 22], [22, 30], [-22, 30], [-30, 22], [-30, -22]], c, undefined, 0.12); p.line(poly([[-22, -29], [22, -29], [29, -22], [29, 22], [22, 29], [-22, 29], [-29, 22], [-29, -22]]), '#8fb4d2', 2.4); };
const glyph = (name: string, draw: (p: Pic) => void, c?: string): void => add('b-' + name, 64, 64, (p) => { plate(p, c); draw(p); }); const pale = '#eef4f7';
glyph('pause', (p) => { for (const s of [-1, 1]) p.fill(box(s * 8, 0, 8, 26, 1), pale); }); glyph('back', (p) => p.fill(poly([[-15, 0], [4, -16], [4, -6], [15, -6], [15, 6], [4, 6], [4, 16]]), pale)); glyph('eye', (p) => { p.line('M-19 0Q0 -19 19 0Q0 19 -19 0Z', pale, 3.6); gem(p, ring(0, 0, 7, 7, 7), '#ffcf6b'); }); glyph('minus', (p) => p.fill(box(0, 0, 24, 7), pale)); glyph('plus', (p) => { p.fill(box(0, 0, 24, 7), pale); p.fill(box(0, 0, 7, 24), pale); }); glyph('spade', (p) => { p.line('M11 -15L-3 3', '#d9a15c', 5); plane(p, [[-1, -3], [5, 5], [-8, 18], [-14, 12]], '#c9d6e0', 0.1); });
const shoe = (p: Pic, c: string): void => { for (const d of [0, 1]) p.at(-8 + d * 20, -6 + d * 14, 0, 1, 1, () => { gem(p, [[-20, -4], [-4, -10], [6, 0], [20, 4], [21, 11], [-20, 11]], c, undefined, 0.24); }); };
const THING: Record<string, (p: Pic) => void> = { can4: (p) => p.at(-3, 4, 0, 1.2, 1.2, () => can(p, 0, 0, '#7fc4c8')), can5: (p) => p.at(-4, 4, 0, 1.5, 1.5, () => can(p, 0, 0, '#6fae72')), can7: (p) => p.at(-6, 4, 0, 1.75, 1.75, () => can(p, 0, 0, '#d98a4e')), sandals: (p) => shoe(p, '#e0bd74'), soft: (p) => shoe(p, '#d95f86'), spout: (p) => { p.line('M-22 18L4 -4', '#8fa4b8', 8); gem(p, [[0, -16], [20, -20], [26, 4], [10, 10]], '#c9d6e0'); for (const [x, y] of [[14, 20], [24, 16], [20, 27]]) plane(p, [[x, y - 5], [x - 3, y + 2], [x + 3, y + 2]], '#8fdcf2', 0.1); }, watch: (p) => { p.line(oval(0, -22, 5), '#c9964a', 3); gem(p, ring(0, 4, 23, 23, 10), '#e0b060'); gem(p, ring(0, 4, 17, 17, 10), '#fbf6e6', undefined, 0.06); p.line('M0 4L0 -8M0 4L8 8', ink, 3); } };
for (const t of TOOLS) add('t-' + t, 72, 72, THING[t]);

// ───────── The start page and the cover ─────────
function scene(p: Pic, crowd: boolean): void {
  folds(p, 1300, 420, 88, (_x, y) => mix(mix('#f7a36c', '#d9668a', Math.max(0, Math.min(1, (-y + 40) / 160))), '#2d3c78', Math.max(0, Math.min(1, (-y - 10) / 190))), 0.06, 5);
  p.at(0, 120, 0, 1, 1, () => { for (const [y, c, h, s] of [[-60, '#6a5a94', 60, 1], [-20, '#3f5688', 54, 7], [16, '#2c4a70', 44, 12]] as const) { const l: P2[] = []; for (let x = -680; x <= 680; x += 68) l.push([x, y - noise(x * 0.02 + s, s) * h * 1.6]); l.forEach((a, i) => { const b = l[i + 1]; if (!b) return; plane(p, [a, b, [b[0], 300], [a[0], 300]], c, 0); plane(p, [a, b, [(a[0] + b[0]) / 2, y + 60]], c, a[1] > b[1] ? 0.1 : -0.1); }); } });
  p.at(0, 270, 0, 1, 1, () => folds(p, 1300, 300, 58, (_x, y) => mix('#3d8478', '#1c3f54', Math.max(0, Math.min(1, (y + 130) / 230))), 0.14, 21));
  for (let x = -640; x < 660; x += 48) if (Math.abs(x - 210) > 70) bush(p, x, 122 + noise(x, 5) * 10, 34 + noise(x, 8) * 9, noise(x, 2) > 0.5 ? '#2f6f63' : '#265c60');
  p.at(210, 82, 0, 1.12, 1.12, () => { p.fill(oval(0, 40, 170, 120), { at: [0, 40], r: 170, stops: [[0, '#fff0bccc'], [0.4, '#ffd98a55'], [1, '#ffd98a00']] }); list['gate-1'].draw(p); });
  for (let i = 0; i < 7; i++) gem(p, ring(196 - i * 22, 196 + i * 13, 20 + i * 3, 9 + i, 7, i), '#86aca0', undefined, 0.14);
  if (!crowd) return; const spots: [number, number, number, number][] = [[-10, 206, 0.8, 0], [58, 224, 0.9, 1], [330, 200, 0.8, 4], [404, 226, 0.95, 5], [-90, 238, 1, 2], [280, 246, 1.05, 3], [-190, 218, 0.95, 6], [-300, 236, 1.1, 0], [-390, 218, 1, 8], [360, 268, 1.2, 9], [-130, 292, 1.35, 7], [30, 290, 1.2, 4], [-250, 290, 1.25, 5], [-430, 282, 1.25, 1], [190, 300, 1.25, 8], [440, 306, 1.3, 2]];
  for (const [x, y, s, k] of spots) p.at(x, y - 56 * s, 0, s, s, () => { p.fill(oval(0, -6, 60), { at: [0, -6], r: 60, stops: [[0, LOOK[k].c + '77'], [1, LOOK[k].c + '00']] }); list['open-' + KINDS[k].id].draw(p); });
  p.at(112, 152, 0, 1.05, 1.05, () => list['hero-0'].draw(p));
}
add('title', 1280, 760, (p) => scene(p, false), 1);
add('cover', 836, 470.5, (p) => p.at(0, 0, 0, 0.871, 0.871, () => scene(p, true)));

// ───────── Getting them ─────────
export const PICTURE_NAMES = Object.keys(list);
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });
export function drawing(name: string): Pic { const d = list[name], p = new Pic(d.width, d.height, d.k); d.draw(p); return p; }
const done = new Set<string>();
/** Makes sure these pictures are there: painted once, kept until the game ends. */
export function need(ctx: Ctx, names: string[]): void {
  for (const n of names) { if (PICTURES[n] || done.has(n)) continue; if (!list[n]) throw new Error('no picture ' + n); done.add(n); paint(ctx).write(n, drawing(n).bytes(), sizeOf(n)); }
}
