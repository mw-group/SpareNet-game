// Every picture of the game. As long as there is no file for a name, it is drawn here by program. To use a file, name it in FILES: { bakery: 'art/bakery.webp' }.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { ball, box, cone, CORAL, face, flatten, GOLD, inside, line, lit, mesh, MILK, mix, NIGHT, pane, type Path, type Pen, rect, ring, roof, shape, sign, TAU, type V, wave } from './facet';
export { CORAL, GOLD, MILK, NIGHT };

export const FILES: Record<string, string> = {};
/** `foot`: the point of the picture that stands on the ground. */
export interface Picture { w: number; h: number; draw: (c: Pen, w: number, h: number) => void; scale?: number; foot?: [number, number] }
export const PICTURES: Record<string, Picture> = {};
const add = (name: string, w: number, h: number, draw: Picture['draw'], scale?: number): void => { PICTURES[name] = { w, h, draw, scale }; };
/** A thing that stands in the town: drawn round its foot. */
const stand = (name: string, w: number, h: number, fx: number, fy: number, draw: (c: Pen) => void, scale?: number): void => { PICTURES[name] = { w, h, scale, foot: [fx, fy], draw: (c) => { c.save(); c.translate(fx, fy); draw(c); c.restore(); } }; };
const SNOW = '#f4f8ff', WOOD = '#a5714b', STONE = '#c9c3cf';

// ───────── People ─────────

/** Bell of the flower shop, Joe the postman, Otto who minds the clock, Granny May, Pip on the way to school. */
export const TINT = ['#f0705a', '#4a7fd0', '#e0a024', '#9a72c8', '#38a88a'];
interface Who { skin: string; hair: string; coat: string; tall: number; wide: number }
const FOLK: Who[] = [
  { skin: '#f2bd98', hair: '#5a3030', coat: TINT[0], tall: 1, wide: 1 }, { skin: '#eab08a', hair: '#8a8fa0', coat: TINT[1], tall: 1.06, wide: 1.12 }, { skin: '#a8704c', hair: '#2c2838', coat: TINT[2], tall: 1.2, wide: 0.9 }, { skin: '#f0c4a4', hair: '#eceaf2', coat: TINT[3], tall: 0.86, wide: 1.14 }, { skin: '#dc9c70', hair: '#33282c', coat: TINT[4], tall: 0.72, wide: 0.94 },
];
/** Head with hat round the origin, r in page points. back: seen from behind. */
function head(c: Pen, i: number, r: number, mood: string, back = false): void {
  const p = FOLK[i], b = (x: number, y: number, z: number, q: number, col: string, o = {}): void => ball(c, x * r, y * r, z * r, q * r, col, o); c.save();
  if (i === 0) b(-0.5, -0.5, 0.55, 0.52, p.hair); if (i === 3) b(-0.42, -0.42, 0.95, 0.46, p.hair);
  b(-0.12, -0.12, 0.08, 0.96, p.hair, { n: 9, rows: 6, tall: 1.12 }); if (i === 0) for (const s of [-1, 1]) b(s * 0.55, -s * 0.55, -0.25, 0.42, p.hair, { tall: 1.5 }); if (!back) b(0.1, 0.1, -0.06, 0.86, p.skin, { n: 10, rows: 8, tall: 1.22, soft: 0.5 });
  if (i === 0) { b(-0.2, -0.2, 0.68, 0.86, p.hair, { n: 9, rows: 5, tall: 0.58 }); if (!back) { const fx = r * 0.62, fy = -r * 0.92; for (let k = 0; k < 5; k++) shape(c, ring(fx + Math.cos(k * 1.257) * r * 0.2, fy + Math.sin(k * 1.257) * r * 0.2, r * 0.17, r * 0.17, 6), k % 2 ? '#fff3dc' : '#ffe1c9'); shape(c, ring(fx, fy, r * 0.13, r * 0.13, 6), GOLD); } }
  if (i === 1) { cone(c, 0, 0, r * 0.52, r * 1.0, r * 1.12, r * 0.5, 9, '#31518f', '#4166ac'); if (!back) { shape(c, [-r * 0.95, -r * 0.5, 0, -r * 0.24, r * 0.95, -r * 0.5, r * 0.7, -r * 0.27, 0, -r * 0.03, -r * 0.7, -r * 0.27], '#22315f'); shape(c, ring(0, -r * 0.63, r * 0.17, r * 0.17, 6), GOLD); } }
  if (i === 2) for (let k = 0; k < 7; k++) b(Math.cos(k * 0.9) * 0.62 - 0.1, Math.sin(k * 0.9) * 0.62 - 0.1, 0.62 + (k % 2) * 0.16, 0.42, p.hair, { n: 6, rows: 4 });
  if (i === 3) b(-0.2, -0.2, 0.64, 0.88, p.hair, { n: 9, rows: 5, tall: 0.6 });
  if (i === 4) { cone(c, 0, 0, r * 0.44, r * 1.0, r * 0.5, r * 0.68, 8, '#ffd24a', '#ffe07c'); if (!back) shape(c, [-r * 1.0, -r * 0.42, 0, -r * 0.14, r * 1.0, -r * 0.42, r * 0.76, -r * 0.18, 0, r * 0.02, -r * 0.76, -r * 0.18], '#e0a52a'); }
  if (!back) {
    const ey = r * 0.2, ex = r * 0.36, L = Math.max(1.6, r * 0.1), my = ey + r * 0.46; c.save(); c.globalAlpha = 0.5; for (const s of [-1, 1]) shape(c, ring(s * r * 0.55, ey + r * 0.28, r * 0.17, r * 0.12, 7), '#ee7f66'); c.restore();
    for (const s of [-1, 1]) { if (mood === 'ok') line(c, L, [s * ex - r * 0.14, ey + r * 0.05, s * ex, ey - r * 0.1, s * ex + r * 0.14, ey + r * 0.05], NIGHT); else shape(c, ring(s * ex, ey, r * 0.115, r * 0.155, 9), NIGHT); if (mood !== 'ok') shape(c, ring(s * ex + r * 0.03, ey - r * 0.05, r * 0.035, r * 0.045, 5), MILK); if (mood === 'hm') line(c, L * 0.9, [s * (ex - r * 0.16), ey - r * 0.17, s * (ex + r * 0.16), ey - r * 0.28], NIGHT); }
    shape(c, [-r * 0.09, ey + r * 0.06, r * 0.05, ey + r * 0.08, r * 0.12, ey + r * 0.3, -r * 0.12, ey + r * 0.28], mix(p.skin, '#c25c48', 0.35));
    if (i === 1) { shape(c, [0, my - r * 0.14, r * 0.5, my + r * 0.04, r * 0.2, my + r * 0.12, 0, my + r * 0.02, -r * 0.2, my + r * 0.12, -r * 0.5, my + r * 0.04], '#a4a8b6'); if (mood === 'ok') shape(c, [-r * 0.14, my + r * 0.1, r * 0.14, my + r * 0.1, 0, my + r * 0.24], '#a13e3a'); }
    else if (mood === 'ok') shape(c, [-r * 0.2, my - r * 0.04, r * 0.2, my - r * 0.04, r * 0.1, my + r * 0.14, -r * 0.1, my + r * 0.14], '#a13e3a'); else line(c, L * 0.9, mood === 'hm' ? [-r * 0.14, my + r * 0.08, 0, my, r * 0.14, my + r * 0.08] : [-r * 0.13, my, 0, my + r * 0.06, r * 0.13, my], '#8d3b38');
    if (i === 2) { for (const s of [-1, 1]) line(c, L * 0.8, [...ring(s * ex, ey, r * 0.25, r * 0.25, 12), s * ex + r * 0.25, ey], '#fff3dc'); line(c, L * 0.8, [-r * 0.1, ey, r * 0.1, ey], '#fff3dc'); }
    if (i === 3) for (const s of [-1, 1]) line(c, L * 0.7, [s * ex - r * 0.2, ey + r * 0.1, s * ex - r * 0.12, ey + r * 0.24, s * ex + r * 0.12, ey + r * 0.24, s * ex + r * 0.2, ey + r * 0.1], GOLD);
  }
  c.restore();
}
/** Whole figure, feet at the origin. step: -1, 0, 1 for the legs. */
function figure(c: Pen, i: number, step: number, mood: string, back = false): void {
  const p = FOLK[i], t = p.tall, w = p.wide, leg = 17 * t, top = leg + 34 * t, y = (z: number): number => -(leg + z * t) * 0.86; c.save();
  for (const s of [-1, 1]) { const f = step * s * 6; box(c, s * 4.5 * w + f, -s * 4.5 * w + f, 0, 8, 8, 5, '#3a3350'); box(c, s * 4.5 * w + f * 0.6, -s * 4.5 * w + f * 0.6, 4, 6.5, 6.5, leg, i === 4 ? p.skin : i === 0 || i === 3 ? '#54406a' : '#3d4470'); }
  const arm = (s: number): void => { const f = -step * s * 5; line(c, 7.5 * w, [s * 15 * w, y(27), s * 19 * w + f * 0.4, y(15) + f * 0.3, s * 17 * w + f, y(5)], lit(p.coat, s < 0 ? [-0.2, 1, 0.2] : [1, 0, 0.2])); shape(c, ring(s * 17 * w + f, y(3), 4.2, 4.2, 7), p.skin); }; arm(1);
  const skirt = i === 0 || i === 3 || i === 4; cone(c, 0, 0, leg * (skirt ? 0.72 : 0.9), (skirt ? 17 : 13.5) * w, 9.5 * w, 36 * t, 8, p.coat);
  if (!back) {
    if (i === 0) shape(c, [-8, y(24), 8, y(24), 11, y(-2) + 8, -11, y(-2) + 8], MILK); if (i === 1) { line(c, 3.4, [-9, y(29), 13, y(4)], '#c8543f'); for (const k of [22, 14]) shape(c, ring(0, y(k), 1.8, 1.8, 6), GOLD); }
    if (i === 2) { shape(c, [-6, y(31), 6, y(31), 0, y(18)], MILK); shape(c, [-2, y(28), 2, y(28), 2.6, y(14), 0, y(10), -2.6, y(14)], '#8b3f58'); line(c, 1.4, [4, y(14), 9, y(11), 12, y(15)], GOLD); }
    if (i === 3) shape(c, [-15, y(28), 0, y(32), 15, y(28), 9, y(16), 0, y(9), -9, y(16)], '#f3d9ec'); if (i === 4) { line(c, 2.6, [0, y(30), 0, y(3)], '#e8fff6'); for (const s of [-1, 1]) line(c, 3.6, [s * 7, y(30), s * 9, y(12)], '#ffd24a'); }
  } else if (i === 4) box(c, -4, -4, leg + 8 * t, 20, 20, 20, '#ffd24a');
  arm(-1); if (i === 1 && !back) box(c, 0, 20, leg + 2, 14, 8, 15, '#d96048'); if (i === 3 && !back) { cone(c, 12, -12, leg - 4, 6, 9, 9, 7, '#c98f4e'); ball(c, 13, -13, leg + 8, 6, '#e8b56a', { n: 6, rows: 4, tall: 0.7 }); }
  c.translate(0, -(top + 9) * 0.86); head(c, i, 15.5, mood, back); c.restore();
}
for (let i = 0; i < 5; i++) {
  for (const [n, s, m, b] of [['', 0, '', false], ['_a', 1, '', false], ['_b', -1, '', false], ['_ok', 0, 'ok', false], ['_back', 0, '', true], ['_backa', 1, '', true], ['_backb', -1, '', true]] as [string, number, string, boolean][]) stand(`p${i}${n}`, 74, 110, 37, 102, (c) => figure(c, i, s, m, b), 3);
  for (const m of ['', '_ok', '_hm']) add(`f${i}${m}`, 120, 130, (c) => { const p = FOLK[i]; c.save(); c.translate(60, 70); inside(c, rect(-60, -70, 120, 130), () => { cone(c, 0, 0, -80, 52, 20, 52, 9, p.coat, p.coat, 0.1); if (i === 3) shape(c, [-34, 40, 0, 26, 34, 40, 20, 62, -20, 62], '#f3d9ec'); if (i === 0) shape(c, [-16, 36, 16, 36, 20, 62, -20, 62], MILK); if (i === 2) shape(c, [-13, 34, 13, 34, 0, 62], MILK); }); head(c, i, 34, m.slice(1)); c.restore(); });
}
/** Why somebody leaves later: the lace, the cat, the glasses, the kettle, the other sock. */
stand('r0', 60, 54, 30, 40, (c) => { shape(c, [-24, 2, -22, -12, -8, -14, 2, -6, 20, -4, 24, 4, 20, 8, -22, 8], CORAL); shape(c, [-22, 8, 20, 8, 24, 4, 24, 10, -24, 10], MILK); line(c, 3, [-6, -10, 4, -18, 12, -12, 0, -6, 14, 0, 24, -12], MILK); });
stand('r1', 60, 60, 30, 50, (c) => { line(c, 6, [14, -4, 24, -8, 24, -22], '#d98a3c'); cone(c, 0, 0, 0, 14, 8, 26, 7, '#e89a48'); c.translate(0, -28); ball(c, 0, 0, 0, 12, '#f2a852', { n: 8 }); for (const s of [-1, 1]) { shape(c, [s * 3, -9, s * 12, -20, s * 13, -3], '#d98a3c'); shape(c, ring(s * 5, 0, 1.9, 2.4, 6), NIGHT); line(c, 1, [s * 6, 5, s * 15, 3], MILK); } shape(c, [-2, 4, 2, 4, 0, 6.5], CORAL); });
stand('r2', 60, 44, 30, 26, (c) => { for (const s of [-1, 1]) { c.save(); c.globalAlpha = 0.5; shape(c, ring(s * 13, 0, 10, 10, 10), '#ffffff'); c.restore(); line(c, 3.6, [...ring(s * 13, 0, 11, 11, 12), s * 13 + 11, 0], NIGHT); line(c, 3, [s * 24, -2, s * 28, -10], NIGHT); } line(c, 3.6, [-3, -1, 3, -1], NIGHT); });
stand('r3', 64, 60, 30, 46, (c) => { line(c, 4, [-10, -26, -8, -38, 8, -38, 10, -26], NIGHT); cone(c, 0, 0, 0, 18, 11, 24, 8, '#58a7b8', '#8fd0da'); ball(c, 0, 0, 26, 4, GOLD, { n: 6, rows: 4 }); shape(c, [14, -6, 28, -20, 31, -16, 17, 0], '#3f8494'); c.save(); c.globalAlpha = 0.85; line(c, 3, [30, -26, 27, -32, 32, -38], '#ffffff'); c.restore(); });
stand('r4', 50, 58, 25, 46, (c) => { shape(c, [-10, -38, 8, -40, 9, -14, 20, -2, 14, 8, 4, 6, -10, -8], '#5fc0a0'); for (const k of [0, 1, 2]) shape(c, [-10, -32 + k * 9, 8.4, -34 + k * 9, 8.6, -30 + k * 9, -10, -28 + k * 9], MILK); shape(c, [20, -2, 14, 8, 8, 7, 14, -7], GOLD); });

// ───────── Houses ─────────

const win = (c: Pen, wall: 'x' | 'y', at: number, u: number, v: number, w = 15, h = 18, on = false): void => { sign(c, wall, at + 0.1, pane(u, v - 2, w + 5, h + 5), MILK); sign(c, wall, at + 0.2, pane(u, v, w, h), on ? '#ffd873' : '#6a86b8', !on); sign(c, wall, at + 0.3, [[u - w / 2, v], [u + w / 2, v + h], [u - w / 2, v + h]], on ? '#ffe9ad' : '#8fb0d8', !on); };
const door = (c: Pen, wall: 'x' | 'y', at: number, u: number, color: string, w = 18, h = 30): void => { sign(c, wall, at + 0.1, pane(u, 0, w + 6, h + 4), MILK); sign(c, wall, at + 0.2, pane(u, 0, w, h), color); };
/** A roof with four sides and a point. */
const point = (c: Pen, a: number, z: number, h: number, color: string): void => { face(c, [[-a, a, z], [a, a, z], [0, 0, z + h]], color, true, [0, 1, 0.6]); face(c, [[a, -a, z], [a, a, z], [0, 0, z + h]], color, true, [1, 0, 0.6]); };
function bakery(c: Pen, snow: boolean): void {
  box(c, -30, -22, 84, 14, 14, 44, '#c98470', '#8a4b48'); box(c, 0, 0, 0, 96, 74, 58, '#ffe0b8'); door(c, 'y', 37, -20, '#b9583f'); win(c, 'y', 37, 22, 14, 34, 22); win(c, 'x', 48, 14, 18, 16, 20); win(c, 'x', 48, -16, 18, 16, 20);
  for (let i = 0; i < 6; i++) { const u = -6 + i * 10; face(c, [[u, 37, 47], [u + 10, 37, 47], [u + 10, 56, 37], [u, 56, 37]], i % 2 ? MILK : CORAL, false, [0, 1, 1]); }
  roof(c, 0, 0, 58, 96, 74, 40, snow ? SNOW : '#e8644e', '#ffe0b8'); c.save(); c.translate(...flatten([48, 0, 82])); shape(c, ring(2, 4, 15, 15, 9), '#fff3dc'); shape(c, ring(2, 4, 10, 7, 8), '#d9924a'); line(c, 2, [-3, 5, 0, 1], '#fff3dc'); line(c, 2, [2, 6, 5, 2], '#fff3dc'); c.restore();
}
function post(c: Pen, snow: boolean): void {
  box(c, 0, 0, 0, 78, 92, 62, '#cfeee6'); door(c, 'y', 46, -16, '#2f6f86', 20, 32); win(c, 'y', 46, 18, 16, 18, 24); win(c, 'x', 39, 26, 18, 16, 22); win(c, 'x', 39, -26, 18, 16, 22); roof(c, 0, 0, 62, 78, 92, 38, snow ? SNOW : '#2f8f9d', '#cfeee6', 'y');
  c.save(); c.translate(...flatten([0, 46, 74])); shape(c, [-17, -20, 17, 0, 17, 20, -17, 0], MILK); line(c, 2.4, [-16, -18, 0, 6, 16, 0], CORAL); c.restore(); cone(c, 54, 34, 0, 9, 9, 24, 8, '#e0503f', '#f0705a'); ball(c, 54, 34, 25, 9.5, '#f0705a', { n: 8, rows: 4, tall: 0.6 }); sign(c, 'y', 43.2, pane(54, 15, 9, 3), NIGHT);
}
function tower(c: Pen, snow: boolean): void {
  box(c, 0, 0, 0, 76, 76, 16, '#a99fc4'); box(c, 0, 0, 16, 60, 60, 128, '#d9d0ea'); door(c, 'y', 38, 0, '#6b4a86', 20, 30); win(c, 'x', 30, 0, 40, 13, 24); win(c, 'x', 30, 0, 84, 13, 20); win(c, 'y', 30, 0, 74, 13, 22); box(c, 0, 0, 144, 70, 70, 46, '#efe8f7'); point(c, 43, 187, 65, snow ? SNOW : '#7d5aa6'); line(c, 3, [...flatten([0, 0, 250]), ...flatten([0, 0, 270])], GOLD); shape(c, ring(...flatten([0, 0, 271]), 5, 5, 7), GOLD);
  for (const wall of ['y', 'x'] as const) { const m = (r: number): [number, number][] => Array.from({ length: 14 }, (_, i) => { const q = (i / 14) * TAU; return [Math.cos(q) * r, 167 + Math.sin(q) * r]; }); sign(c, wall, 35.2, m(20), GOLD); sign(c, wall, 35.4, m(16.5), MILK, false); for (let i = 0; i < 4; i++) sign(c, wall, 35.5, pane(Math.cos((i * TAU) / 4) * 13, 166 + Math.sin((i * TAU) / 4) * 13, 2.4, 2.4), NIGHT, false); for (const [u, v] of [[-1.6, 179], [-9, 164]]) { const f = (p: number, q: number): [number, number] => flatten(wall === 'y' ? [p, 35.6, q] : [35.6, -p, q]); line(c, 2.6, [...f(0, 167), ...f(u, v)], NIGHT); } }
}
function well(c: Pen, snow: boolean): void {
  cone(c, 0, 0, 0, 34, 31, 24, 10, '#b9b4c6', '#dcd8e4'); cone(c, 0, 0, 24.5, 25, 25, 0.5, 10, '#3f7fa8', '#4f9cc4'); for (const s of [-1, 1]) box(c, s * 22, -s * 22, 18, 6, 6, 52, WOOD); line(c, 3, [...flatten([-22, 22, 60]), ...flatten([22, -22, 60])], '#7a5238'); line(c, 2, [...flatten([0, 0, 60]), ...flatten([0, 0, 38])], MILK); cone(c, 0, 0, 26, 7, 9, 12, 7, '#c98f4e', '#4f9cc4'); point(c, 30, 66, 34, snow ? SNOW : '#4a7fd0');
}
/** The bridge goes off to the lower left, over the river and out of the picture. */
function bridge(c: Pen, snow: boolean): void {
  const n = 9, h = (k: number): number => Math.sin((k / n) * Math.PI) * 26 + 4, y = (k: number): number => k * 21, W = 30, col = '#d8b48c';
  const rail = (x: number): void => { for (let k = 0; k < n; k++) { const a = h(k), b = h(k + 1); face(c, [[x, y(k), a], [x, y(k + 1), b], [x, y(k + 1), b + 13], [x, y(k), a + 13]], col, true, [1, 0, 0]); face(c, [[x - 6, y(k), a + 13], [x, y(k), a + 13], [x, y(k + 1), b + 13], [x - 6, y(k + 1), b + 13]], snow ? SNOW : '#f0d4ae', false, [0, 0, 1]); } };
  rail(-W + 6); for (let k = 0; k < n; k++) face(c, [[-W, y(k), h(k)], [W, y(k), h(k)], [W, y(k + 1), h(k + 1)], [-W, y(k + 1), h(k + 1)]], snow ? '#dfe8f4' : '#cfa57e', true, [0, 0, 1]);
  const p: V[] = []; for (let k = 0; k <= n; k++) p.push([W, y(k), h(k)]); for (let k = 0; k <= 10; k++) { const q = 7 - k * 0.5; p.push([W, y(q), -8 + Math.sin(((q - 2) / 5) * Math.PI) * 22]); } shape(c, p.flatMap(flatten), lit('#c4956c', [1, 0, 0])); for (let k = 0; k < n; k++) shape(c, [flatten([W, y(k), h(k)]), flatten([W, y(k + 1), h(k + 1)]), flatten([W, y(k + 0.5), h(k + 0.5) - 9])].flat(), lit('#d8b48c', [1, 0, 0], k % 2 ? 0.1 : 0));
  rail(W); for (const k of [0, n]) for (const s of [-1, 1]) { box(c, s * (W - 3), y(k), h(k) - 3, 12, 12, 24, '#e2c49e', snow ? SNOW : '#f6dfbf'); if (!k) ball(c, s * (W - 3), y(k), h(k) + 28, 7, '#ffe08a', { n: 7, rows: 4 }); }
}
function pier(c: Pen, snow: boolean): void {
  for (const x of [18, 62, 106]) for (const s of [-1, 1]) cone(c, x, s * 17, -22, 4, 4, 34, 6, '#7a5238'); for (let i = 0; i < 11; i++) box(c, 6 + i * 11, 0, 4, 10, 44, 5, i % 2 ? '#c08a5c' : '#b07a50', snow && i % 3 ? SNOW : i % 2 ? '#d6a271' : '#c89263');
  box(c, 10, -26, 0, 6, 6, 58, WOOD); face(c, [[13.5, -44, 40], [13.5, -8, 40], [13.5, -8, 58], [13.5, -44, 58]], MILK, false, [1, 0, 0]); const [x, y] = flatten([14, -26, 48]); shape(c, [x - 9, y + 2, x + 8, y + 7, x + 4, y + 13, x - 6, y + 9], CORAL); shape(c, [x - 1, y + 1, x - 1, y - 12, x + 8, y + 4], NIGHT);
}
function shop(c: Pen, snow: boolean, open: boolean): void {
  const wall = open ? '#d5e8a8' : '#b4bcae'; box(c, 0, 0, 0, 92, 70, 54, wall); door(c, 'y', 35, 24, open ? '#8b3f58' : '#7a7f86');
  if (open) { win(c, 'y', 35, -16, 12, 36, 26, true); for (let i = 0; i < 6; i++) sign(c, 'y', 35.6, pane(-30 + i * 5.4, 12, 4.4, 10 + wave(i) * 6), [CORAL, '#4a7fd0', '#38a88a', GOLD, '#9a72c8', MILK][i]); win(c, 'x', 46, 0, 18, 18, 20, true); } else { sign(c, 'y', 35.2, pane(-16, 10, 40, 30), '#8d968c'); for (let i = 0; i < 4; i++) sign(c, 'y', 35.3, pane(-16, 13 + i * 7, 40, 2), '#737b74'); sign(c, 'x', 46.2, pane(0, 16, 22, 24), '#7f8880'); }
  roof(c, 0, 0, 54, 92, 70, 34, snow ? SNOW : open ? '#a4567a' : '#8d8698', wall); const [x, y] = flatten([0, 44, 66]); shape(c, [x - 18, y - 12, x, y - 6, x + 18, y + 5, x + 18, y + 19, x, y + 9, x - 18, y + 3], open ? MILK : '#c6c3c6'); line(c, 2, [x, y - 6, x, y + 9], open ? CORAL : '#8d8698');
}
for (const [s, snow] of [['', false], ['_w', true]] as [string, boolean][]) { stand('K' + s, 170, 190, 85, 126, (c) => bakery(c, snow)); stand('P' + s, 180, 180, 84, 118, (c) => post(c, snow)); stand('T' + s, 140, 310, 70, 260, (c) => tower(c, snow)); stand('W' + s, 100, 130, 50, 98, (c) => well(c, snow)); stand('B' + s, 230, 190, 184, 56, (c) => bridge(c, snow)); stand('F' + s, 170, 170, 50, 74, (c) => pier(c, snow)); for (const o of [false, true]) stand(`S${o ? '_on' : ''}${s}`, 170, 180, 85, 120, (c) => shop(c, snow, o)); }
for (const [k, wall, top] of [[0, '#f8cfc4', '#6f8fd0'], [1, '#fbe6a6', '#d9735a'], [2, '#cfe0f4', '#5f9f8a']] as [number, string, string][]) for (const [s, snow] of [['', false], ['_w', true]] as [string, boolean][]) stand(`h${k}${s}`, 120, 140, 60, 100, (c) => { box(c, 0, 0, 0, 58, 50, 44, wall); door(c, 'y', 25, -12, '#7a5a86', 12, 22); win(c, 'y', 25, 13, 16, 11, 13); win(c, 'x', 29, 0, 16, 12, 14); roof(c, 0, 0, 44, 58, 50, 28, snow ? SNOW : top, wall, k === 1 ? 'y' : 'x', 5); });
/** A boat hull: outline of six corners at height z. */
const hull = (c: Pen, col: string, k: number, high: number, floor: string): void => { const side = (z: number, q: number): V[] => [[-52 * k * q, 0, z], [-30 * k * q, 20 * k * q, z], [30 * k * q, 20 * k * q, z], [58 * k * q, 0, z], [30 * k * q, -20 * k * q, z], [-30 * k * q, -20 * k * q, z]], a = side(0, 0.78), b = side(high, 1); for (let i = 0; i < 6; i++) { const j = (i + 1) % 6; face(c, [a[i], a[j], b[j], b[i]], col, true, [a[i][0] + a[j][0], (a[i][1] + a[j][1]) * 4, 0]); } face(c, b, floor, true, [0, 0, 1]); const r = b.flatMap(flatten); line(c, 3.4, [...r, r[0], r[1]], MILK); };
/** The ferry with a sail. */
stand('boat', 170, 170, 80, 128, (c) => { hull(c, '#e0503f', 1, 22, '#d6a271'); box(c, 0, 0, 20, 5, 5, 104, WOOD); shape(c, [flatten([3, 0, 118]), flatten([48, 0, 40]), flatten([3, 0, 34])].flat(), lit(MILK, [0, 1, 0.2])); shape(c, [flatten([3, 0, 118]), flatten([26, 0, 78]), flatten([3, 0, 72])].flat(), CORAL); shape(c, [flatten([-4, 0, 110]), flatten([-34, 0, 40]), flatten([-4, 0, 38])].flat(), lit('#ffe7c2', [0, 1, 0])); });
/** Bridge shut: a red and white bar on two trestles. */
stand('bar', 110, 80, 55, 62, (c) => { for (const s of [-1, 1]) line(c, 6, [s * 34 - 8, 0, s * 34, -34, s * 34 + 8, 0], WOOD); for (let i = 0; i < 6; i++) shape(c, [-48 + i * 16, -44, -32 + i * 16, -44, -32 + i * 16, -28, -48 + i * 16, -28], i % 2 ? MILK : CORAL); });

// ───────── Trees and the fourteen things ─────────

const LEAF = [['#f7b4c6', '#fbd0da'], ['#4fae6a', '#6cc27c'], ['#ee8f3c', '#f4b04a'], ['#dfe9f6', '#f4f8ff']];
for (let s = 0; s < 4; s++) {
  stand(`tree${s}`, 100, 130, 50, 116, (c) => { cone(c, 0, 0, 0, 6, 4, 40, 6, WOOD); ball(c, -9, 9, 56, 25, LEAF[s][0], { wild: 0.25 }); ball(c, 10, -8, 68, 24, LEAF[s][1], { wild: 0.25 }); ball(c, 4, 4, 88, 17, LEAF[s][1], { wild: 0.3 }); });
  stand(`pine${s}`, 80, 130, 40, 116, (c) => { cone(c, 0, 0, 0, 5, 4, 18, 6, WOOD); const g = s === 2 ? '#5f8a55' : s === 3 ? '#5f8f8a' : '#3f8f6c'; for (const [z, r, h] of [[16, 28, 44], [42, 22, 38], [66, 15, 34]]) cone(c, 0, 0, z, r, 0, h, 7, s === 3 && z > 20 ? SNOW : mix(g, '#8fd08a', z / 200)); });
}
const pole = (c: Pen, x: number, y: number, h: number, col = WOOD): void => box(c, x, y, 0, 5, 5, h, col), flower = (c: Pen, x: number, y: number, z: number, col: string, r = 5): void => ball(c, x, y, z, r, col, { n: 6, rows: 4 }), HUES = [CORAL, GOLD, '#f7b4c6', '#9a72c8', MILK];
const THINGS: [string, (c: Pen) => void][] = [
  ['bench', (c) => { box(c, 0, -10, 0, 60, 5, 34, '#4a7fd0'); for (const s of [-1, 1]) box(c, s * 24, 2, 0, 5, 18, 14, NIGHT); box(c, 0, 3, 14, 62, 20, 5, '#5f95e0'); }],
  ['flowers', (c) => { box(c, 0, 0, 0, 56, 22, 16, WOOD, '#5a3d30'); for (let i = 0; i < 10; i++) flower(c, -22 + (i % 5) * 11, i < 5 ? -5 : 6, 22 + wave(i) * 7, HUES[i % 5], 6.5); }],
  ['lamp', (c) => { cone(c, 0, 0, 0, 9, 6, 8, 7, NIGHT); cone(c, 0, 0, 8, 3, 3, 66, 6, '#474c7c'); c.save(); c.globalAlpha = 0.3; shape(c, ring(...flatten([0, 0, 84]), 25, 25, 12), '#ffe9a8'); c.restore(); cone(c, 0, 0, 74, 7, 11, 18, 6, '#ffdf7a', '#fff2bd'); cone(c, 0, 0, 92, 14, 0, 10, 6, NIGHT); }],
  ['washing', (c) => { pole(c, -38, 0, 62); pole(c, 38, 0, 62); line(c, 1.8, [...flatten([-38, 0, 58]), ...flatten([0, 0, 52]), ...flatten([38, 0, 58])], NIGHT); for (const [x, w, h, col] of [[-22, 18, 26, MILK], [0, 14, 20, CORAL], [20, 18, 30, '#7fc4e0']] as [number, number, number, string][]) face(c, [[x - w / 2, 0, 54], [x + w / 2, 0, 54], [x + w / 2, 3, 54 - h], [x - w / 2, 3, 54 - h]], col, true, [0, 1, 0]); }],
  ['chime', (c) => { pole(c, 0, 0, 72); box(c, 10, 0, 68, 30, 5, 5, WOOD); const [x, y] = flatten([22, 0, 66]); line(c, 1.6, [x, y, x, y + 12], NIGHT); shape(c, [x - 11, y + 28, x - 9, y + 16, x, y + 10, x + 9, y + 16, x + 11, y + 28], '#8fd6e4'); shape(c, [x - 11, y + 28, x - 9, y + 16, x, y + 10, x - 2, y + 28], '#c4eef4'); line(c, 1.6, [x, y + 28, x, y + 38], NIGHT); shape(c, rect(x - 5, y + 38, 10, 15), CORAL); }],
  ['dinghy', (c) => { hull(c, '#5fb8c4', 0.8, 18, '#5a3d30'); for (let i = 0; i < 9; i++) flower(c, -24 + i * 6.5, (i % 2) * 12 - 6, 25 + wave(i * 3) * 6, HUES[(i * 2) % 5], 7); }],
  ['barrel', (c) => { cone(c, 0, 0, 0, 15, 19, 18, 9, '#b07a50'); cone(c, 0, 0, 18, 19, 15, 18, 9, '#c08a5c', '#58a7d0'); }],
  ['birds', (c) => { pole(c, 0, 0, 62); box(c, 0, 0, 58, 26, 22, 20, '#ffe0b8'); shape(c, ring(...flatten([0, 11.4, 69]), 4, 5, 8), NIGHT); roof(c, 0, 0, 78, 26, 22, 14, CORAL, '#ffe0b8', 'x', 4); ball(c, 24, 14, 64, 6, '#58a7d0', { n: 6, rows: 4 }); }],
  ['signpost', (c) => { pole(c, 0, 0, 78); for (const [z, s, col] of [[60, 1, '#38a88a'], [42, -1, GOLD]] as [number, number, string][]) { const f = (u: number, v: number): [number, number] => flatten([u * s, 4, v]); shape(c, [f(-14, z), f(26, z), f(36, z + 7), f(26, z + 14), f(-14, z + 14)].flat(), lit(col, [0, 1, 0])); } }],
  ['table', (c) => { cone(c, -26, -14, 0, 10, 10, 18, 8, '#5fb8a0'); cone(c, 0, 0, 0, 7, 4, 26, 7, NIGHT); cone(c, 0, 0, 26, 24, 24, 4, 10, MILK); cone(c, 4, -4, 30, 5, 6, 8, 7, CORAL); cone(c, 26, 14, 0, 10, 10, 18, 8, '#5fb8a0'); }],
  ['books', (c) => { for (const s of [-1, 1]) for (const e of [-1, 1]) cone(c, s * 24, e * 11, 0, 7, 7, 4, 8, NIGHT); box(c, 0, 0, 8, 62, 28, 14, '#8b3f58', '#6a2f48'); for (let i = 0; i < 8; i++) box(c, -26 + i * 7.4, 2, 20, 6, 17, 12 + wave(i * 5) * 9, [CORAL, '#4a7fd0', GOLD, '#38a88a', MILK, '#9a72c8'][i % 6]); }],
  ['arch', (c) => { for (const s of [-1, 1]) pole(c, s * 30, 0, 70, MILK); for (let i = 0; i <= 12; i++) { const a = (i / 12) * Math.PI; ball(c, -Math.cos(a) * 32, 0, 64 + Math.sin(a) * 26, 10, i % 3 ? '#5fae6a' : HUES[(i / 3) % 3], { n: 6, rows: 4, wild: 0.3 }); } for (const s of [-1, 1]) for (const z of [18, 36, 52]) flower(c, s * 30, 4, z, HUES[(z / 18) % 5 | 0], 7); }],
  ['swing', (c) => { for (const s of [-1, 1]) line(c, 5, [...flatten([s * 30, -22, 0]), ...flatten([s * 30, 0, 78]), ...flatten([s * 30, 22, 0])], '#e08a3c'); line(c, 5, [...flatten([-30, 0, 78]), ...flatten([30, 0, 78])], '#f0a45a'); for (const s of [-1, 1]) line(c, 1.8, [...flatten([s * 11, 0, 78]), ...flatten([s * 11, 0, 22])], NIGHT); box(c, 0, 0, 18, 28, 12, 4, '#4a7fd0'); }],
  ['spring', (c) => { cone(c, 0, 0, 0, 36, 34, 14, 10, STONE, '#5fb8d8'); cone(c, 0, 0, 12, 8, 5, 26, 8, STONE); cone(c, 0, 0, 38, 8, 17, 8, 9, STONE, '#8fd6ec'); c.save(); c.globalAlpha = 0.85; for (const s of [-1, 1]) for (const k of [0.6, 1]) { const [x, y] = flatten([0, 0, 48]); c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + s * 16 * k, y - 24, x + s * 25 * k, y + 28); c.strokeStyle = '#eafaff'; c.lineWidth = 2.6; c.stroke(); } c.restore(); }],
];
export const THING = THINGS.map(([n]) => n); for (const [n, f] of THINGS) stand('t_' + n, 124, 130, 62, 104, f);

// ───────── Ground, water, sky ─────────

const LAND = [['#a9dba0', '#8ccb92'], ['#7fca84', '#5fb478'], ['#e6c477', '#d9a55f'], ['#eef4fc', '#d5e2f2']], SKY = [['#a8d8ec', '#fbe3d0'], ['#7fc8e8', '#dff3e6'], ['#8fb4d8', '#ffdcae'], ['#8ea6d4', '#e6e2f4']], WATER = [['#58b0cf', '#86d0de'], ['#3f9fc4', '#6cc4d4'], ['#4f92b8', '#7fb8cc'], ['#7fb0d4', '#b4d6ea']], GROUND: V = [0, 0, 1];
/** The model of the town without houses. Middle of the picture = middle of the town. */
for (let s = 0; s < 4; s++) add(`isle${s}`, 720, 660, (c) => {
  c.translate(360, 330); const N = 18, edge = (r: number, ry: number, dy: number): Path => ring(0, dy, r, ry, N, 0.1), top = edge(350, 262, -20), low = edge(338, 252, 28), base = edge(316, 232, 58);
  const wall = (a: Path, b: Path, col: string): void => { for (let i = 0; i < N; i++) { const j = (i + 1) % N; if (a[i * 2 + 1] + a[j * 2 + 1] < -60) continue; const k = 0.36 - ((a[i * 2] + a[j * 2]) / 700) * 0.75, p = [a[i * 2], a[i * 2 + 1], a[j * 2], a[j * 2 + 1], b[j * 2], b[j * 2 + 1], b[i * 2], b[i * 2 + 1]]; shape(c, p, lit(col, GROUND, k - 0.6)); shape(c, p.slice(0, 6), lit(col, GROUND, k - 0.52 + wave(i) * 0.06)); } };
  c.save(); c.globalAlpha = 0.18; shape(c, ring(14, 76, 330, 236, 24), NIGHT); c.restore(); wall(low, base, '#7d6a9a'); shape(c, low, '#8d78a8'); wall(top, low, s === 3 ? '#b9a898' : '#c08e68');
  inside(c, top, () => {
    const [g, d] = LAND[s], [wa, wb] = WATER[s]; mesh(c, -360, -300, 720, 600, 52, (u, v, r) => lit(mix(g, d, u * 0.7 + r * 0.6), GROUND, (r - 0.5) * 0.16));
    // The square in the middle, paved.
    const yard = [-250, 40, -238, -40, -190, -104, -96, -150, 30, -158, 142, -140, 222, -92, 262, -22, 256, 44, 196, 92, 96, 122, -30, 128, -150, 112, -214, 86]; shape(c, yard.map((v, i) => (i % 2 ? v + 5 : v)), mix(d, NIGHT, 0.18)); inside(c, yard, () => mesh(c, -270, -170, 550, 310, 40, (u, v, r) => lit(mix(s === 3 ? '#dfe3ee' : '#f3dcc0', s === 3 ? '#c9d2e4' : '#e2bfa0', r), GROUND, (r - 0.5) * 0.12)));
    // The river along the front, with its bank.
    const up = [-380, 86, -300, 92, -226, 122, -140, 146, -40, 158, 60, 154, 140, 134, 226, 104, 300, 60, 380, 20], river = [...up, 380, 300, -380, 300], down = (q: number): Path => river.map((v, i) => (i % 2 ? v + q : v)); shape(c, down(-9), s === 3 ? '#ffffff' : '#f6e2bd'); shape(c, down(-2), '#a8795a');
    inside(c, down(8), () => { mesh(c, -380, 0, 760, 300, 46, (u, v, r) => lit(mix(wa, wb, r * 0.9), GROUND, (r - 0.5) * 0.2)); c.save(); c.globalAlpha = 0.6; for (let i = 0; i < 16; i++) { const x = -330 + wave(i * 3) * 660, y = 150 + wave(i * 7) * 90; line(c, 2.4, [x, y, x + 12, y - 3, x + 26 + wave(i) * 20, y], '#ffffff'); } c.restore(); });
    // Flowers, leaves or heaps of snow.
    for (let i = 0; i < 60; i++) { const a = wave(i * 2.1) * TAU, k = 0.76 + wave(i * 5.7) * 0.2, x = Math.cos(a) * 350 * k, y = -20 + Math.sin(a) * 262 * k; if (y > 60 || (y > 20 && x > 200)) continue; if (s === 3) { shape(c, [x - 10, y + 3, x - 4, y - 5, x + 6, y - 4, x + 11, y + 3], '#ffffff'); continue; } const col = [['#ffffff', '#ffd6e2', GOLD], ['#f6f0a0', '#ffffff', '#4f9f62'], ['#e8703a', '#f4b04a', '#c9503a']][s][i % 3]; shape(c, ring(x, y, 3.6, 2.8, 5, i), col); shape(c, ring(x + 7, y + 3, 2.6, 2, 5, i), col); }
  });
}, 2);
for (let s = 0; s < 4; s++) add(`sky${s}`, 720, 1280, (c, w, h) => mesh(c, 0, 0, w, h, 130, (u, v, r) => mix(mix(SKY[s][0], SKY[s][1], v * 1.5), r > 0.5 ? '#ffffff' : SKY[s][0], Math.abs(r - 0.5) * 0.22), 0.8), 1);
/** A shadow that starts in the middle of the picture and lies to the right; the game turns and stretches it. */
add('shade', 200, 64, (c) => { c.globalAlpha = 0.3; shape(c, [100, 4, 178, 4, 196, 32, 178, 60, 100, 60], '#33306a', false); }); add('blob', 70, 34, (c) => { c.globalAlpha = 0.28; shape(c, ring(35, 17, 32, 14, 12), '#33306a', false); });
add('puff', 40, 40, (c) => { shape(c, ring(20, 20, 17, 17, 8), '#ffffff'); shape(c, [6, 28, 20, 36, 34, 28, 20, 24], '#dfe6f4'); });

// ───────── Wishes, clocks, boards ─────────

const LUMPS = [[0.17, 0.6, 0.17], [0.36, 0.42, 0.21], [0.62, 0.4, 0.22], [0.83, 0.58, 0.17], [0.5, 0.62, 0.26]];
/** A cloud of facets. */
const cloud = (c: Pen, w: number, h: number, a: string, b: string, rim?: string): void => {
  const lump = (k: number, g: number): Path => { const [x, y, r] = LUMPS[k]; return ring(x * w, y * h, r * w + g, r * h * 1.66 + g, 11, k); }; if (rim) LUMPS.forEach((_, k) => shape(c, lump(k, 5), rim)); LUMPS.forEach((_, k) => shape(c, lump(k, 0), a));
  LUMPS.forEach((_, k) => { const q = lump(k, 0); for (let i = 1; i < 10; i++) shape(c, [q[0], q[1], q[i * 2], q[i * 2 + 1], q[i * 2 + 2], q[i * 2 + 3]], mix(a, b, wave(i + k * 3) * 0.32)); }); shape(c, rect(w * 0.24, h * 0.46, w * 0.52, h * 0.24), a);
};
add('wish', 226, 136, (c, w, h) => cloud(c, w, h, '#ffffff', '#e4ebfa')); add('wish_ok', 226, 136, (c, w, h) => cloud(c, w, h, '#fff0b8', '#ffdc7c', GOLD)); add('wish_no', 226, 136, (c, w, h) => cloud(c, w, h, '#8f97c4', '#767eb0')); add('wish_bad', 226, 136, (c, w, h) => cloud(c, w, h, '#8f97c4', '#767eb0', CORAL)); add('wish_blank', 226, 136, (c, w, h) => cloud(c, w, h, '#d3dcf2', '#bccaea'));
add('heart', 50, 44, (c) => { shape(c, [25, 42, 4, 20, 5, 8, 14, 3, 25, 11, 36, 3, 45, 8, 46, 20], CORAL); shape(c, [25, 42, 4, 20, 5, 8, 14, 3, 25, 11], '#ff927c'); }); add('cross', 50, 50, (c) => { shape(c, [28, 2, 10, 28, 23, 28, 18, 48, 41, 20, 27, 20, 34, 2], GOLD); shape(c, [28, 2, 10, 28, 23, 28, 27, 20], '#ffe08a'); }); add('ask', 60, 70, (c) => { line(c, 9, [16, 22, 20, 12, 31, 8, 42, 13, 43, 25, 31, 34, 30, 44], '#7f88b8'); shape(c, ring(30, 58, 6, 6, 7), '#7f88b8'); });
for (const [n, col, f, k, dx, dy] of [['B', '#8fd0dc', bridge, 0.4, 26, -20], ['K', '#ffd2b8', bakery, 0.5, 0, 22], ['P', '#a8e0d4', post, 0.5, -2, 20], ['T', '#d4c4ec', tower, 0.31, 0, 38], ['W', '#b8d4f4', well, 0.72, 0, 26], ['F', '#8fd0dc', pier, 0.52, -26, 4], ['S', '#e4d4b0', (c: Pen) => shop(c, false, true), 0.5, 0, 22]] as [string, string, (c: Pen, s: boolean) => void, number, number, number][]) add('i_' + n, 96, 96, (c) => { shape(c, ring(48, 48, 46, 46, 12, 0.13), MILK); inside(c, ring(48, 48, 41, 41, 12, 0.13), () => { mesh(c, 0, 0, 96, 96, 30, (u, v, r) => mix(col, '#ffffff', r * 0.3 + (1 - v) * 0.2)); c.save(); c.translate(48 + dx, 48 + dy); c.scale(k, k); if (n !== 'F') f(c, false); else { c.translate(48, -14); c.scale(1.15, 1.15); const b = PICTURES.boat; c.translate(-80, -96); b.draw(c, b.w, b.h); } c.restore(); }); }, 3);
/** A cut stone: bevelled rim, facets inside. */
const gem = (c: Pen, w: number, h: number, col: string, rim?: string, calm = 1): void => {
  const k = Math.min(20, h * 0.26), i = 9, m = k + i * 0.4, p = [k, 0, w - k, 0, w, k, w, h - k, w - k, h, k, h, 0, h - k, 0, k], q = [m, i, w - m, i, w - i, m, w - i, h - m, w - m, h - i, m, h - i, i, h - m, i, m], light = [0.2, 0.12, 0, -0.22, -0.32, -0.2, 0, 0.14]; c.save(); if (rim) { shape(c, p, rim); c.translate(5, 5); c.scale((w - 10) / w, (h - 10) / h); }
  for (let e = 0; e < 8; e++) { const n = (e + 1) % 8, v = light[e]; shape(c, [p[e * 2], p[e * 2 + 1], p[n * 2], p[n * 2 + 1], q[n * 2], q[n * 2 + 1], q[e * 2], q[e * 2 + 1]], v > 0 ? mix(col, '#ffffff', v * 1.6) : mix(col, NIGHT, -v * 1.2)); } inside(c, q, () => mesh(c, 0, 0, w, h, Math.max(46, h * 0.6), (u, t, r) => mix(col, r > 0.5 ? '#ffffff' : NIGHT, (Math.abs(r - 0.5) * 0.14 + (r > 0.5 ? (1 - t) * 0.06 : t * 0.06)) * calm))); c.restore();
};
for (const [n, col] of [['main', '#e8604a'], ['side', '#50588f'], ['good', '#2a8f87']] as [string, string][]) { add('btn_' + n, 340, 110, (c, w, h) => gem(c, w, h, col)); add(`btn_${n}_on`, 340, 110, (c, w, h) => gem(c, w, h, col, '#fff0b8')); }
add('panel', 720, 500, (c, w, h) => { mesh(c, 0, 9, w, h, 90, (u, v, r) => mix('#3a4072', '#2b2f55', v * 0.8 + r * 0.35)); shape(c, rect(0, 0, w, 9), '#6f78b8'); shape(c, rect(0, 9, w, 5), '#4c548e'); }); add('plate', 640, 80, (c, w, h) => gem(c, w, h, '#343a69')); add('sheet', 640, 480, (c, w, h) => gem(c, w, h, '#fbf4e8', undefined, 0.45)); add('say', 620, 170, (c, w, h) => gem(c, w, h, '#fffaf0', undefined, 0.45));
add('card', 136, 252, (c, w, h) => gem(c, w, h, '#4a5290')); add('card_on', 136, 252, (c, w, h) => gem(c, w, h, '#5f69ae', '#fff0b8'));
add('dial', 104, 104, (c) => { shape(c, ring(52, 52, 51, 51, 14, 0.11), NIGHT); shape(c, ring(52, 52, 46, 46, 14, 0.11), GOLD); const q = ring(52, 52, 39, 39, 14, 0.11); shape(c, q, MILK); shape(c, [...q.slice(14, 28), 52, 52], '#f1e6d2'); for (let i = 0; i < 6; i++) { const a = -TAU / 4 + (i / 6) * TAU; shape(c, ring(52 + Math.cos(a) * 31, 52 + Math.sin(a) * 31, i ? 3 : 4.6, i ? 3 : 4.6, 6), i ? '#8f97c4' : CORAL); } }); add('pin', 16, 76, (c) => { shape(c, [8, 2, 13, 34, 11, 44, 5, 44, 3, 34], CORAL); shape(c, [8, 2, 3, 34, 5, 44, 8, 44], '#ff927c'); shape(c, ring(8, 38, 6.5, 6.5, 8), NIGHT); });
// The bar of time.
add('time', 660, 40, (c, w) => { shape(c, [12, 2, w - 12, 2, w, 20, w - 12, 38, 12, 38, 0, 20], '#232748'); shape(c, [16, 7, w - 16, 7, w - 7, 20, w - 16, 33, 16, 33, 7, 20], '#7f89c8'); shape(c, [16, 7, w - 16, 7, w - 7, 20, 7, 20], '#96a0dc'); });
add('sun', 84, 84, (c) => { for (let i = 0; i < 10; i++) { const a = (i / 10) * TAU; shape(c, [42 + Math.cos(a - 0.2) * 28, 42 + Math.sin(a - 0.2) * 28, 42 + Math.cos(a) * 41, 42 + Math.sin(a) * 41, 42 + Math.cos(a + 0.2) * 28, 42 + Math.sin(a + 0.2) * 28], '#ff9d5c'); } const q = ring(42, 42, 27, 27, 10); shape(c, q, GOLD); for (let i = 1; i < 9; i++) shape(c, [q[0], q[1], q[i * 2], q[i * 2 + 1], q[i * 2 + 2], q[i * 2 + 3]], mix(GOLD, i % 2 ? '#fff0b0' : '#ffab4a', 0.35 * wave(i))); });
add('dot_ok', 36, 36, (c) => { shape(c, ring(18, 18, 17, 17, 8), NIGHT); shape(c, ring(18, 18, 13, 13, 8), GOLD); shape(c, ring(18, 15, 7, 5, 6), '#fff0b0'); }); add('dot', 24, 24, (c) => { shape(c, ring(12, 12, 11, 11, 8), NIGHT); shape(c, ring(12, 12, 7, 7, 8), '#c4cbee'); }); add('dot_no', 36, 36, (c) => { shape(c, ring(18, 18, 17, 17, 8), CORAL); shape(c, ring(18, 18, 10, 10, 8), NIGHT); });
add('spot', 110, 60, (c) => line(c, 6, [...ring(55, 30, 50, 25, 16), 105, 30], '#ffffff')); add('step', 40, 24, (c) => shape(c, ring(20, 12, 18, 10, 9), '#ffffff'));
/** A star lamp: a little lantern in the shape of a star. */
const lantern = (c: Pen, on: boolean): void => { const p: Path = [], y = 48; for (let i = 0; i < 10; i++) { const a = -TAU / 4 + (i / 10) * TAU, r = i % 2 ? 15 : 33; p.push(35 + Math.cos(a) * r, y + Math.sin(a) * r); } line(c, 3, [35, 2, 35, 16], on ? '#c98f4e' : '#6a72a4'); shape(c, p, on ? GOLD : '#4a5290'); if (!on) { line(c, 2.5, [...p, p[0], p[1]], '#6a72a4'); return; } for (let i = 0; i < 10; i++) { const j = (i + 1) % 10; shape(c, [35, y, p[i * 2], p[i * 2 + 1], p[j * 2], p[j * 2 + 1]], i % 2 ? '#ffb23c' : '#ffe493'); } };
add('star', 70, 84, (c) => lantern(c, true)); add('star_off', 70, 84, (c) => lantern(c, false));
add('pause', 80, 80, (c) => { shape(c, ring(40, 40, 38, 38, 10), MILK); shape(c, rect(28, 24, 9, 32), NIGHT); shape(c, rect(43, 24, 9, 32), NIGHT); }); add('undo', 60, 60, (c) => { line(c, 7, [18, 20, 38, 20, 48, 30, 46, 43, 34, 50, 20, 50], MILK); shape(c, [22, 6, 22, 34, 4, 20], MILK); }); add('tie', 60, 60, (c) => { for (const s of [-1, 1]) line(c, 5, [...ring(30 + s * 13, 30, 13, 13, 10), 30 + s * 13 + 13, 30], s < 0 ? GOLD : MILK); line(c, 5, [22, 30, 38, 30], CORAL); });
add('lock', 60, 66, (c) => { line(c, 7, [18, 30, 18, 18, 24, 9, 36, 9, 42, 18, 42, 30], '#8f97c4'); shape(c, [8, 28, 52, 28, 52, 62, 8, 62], '#8f97c4'); shape(c, ring(30, 44, 5, 6, 7), NIGHT); });
add('hand', 90, 110, (c) => { const p = [32, 8, 40, 2, 48, 8, 50, 46, 70, 50, 80, 62, 78, 86, 66, 106, 34, 106, 22, 88, 8, 66, 14, 58, 26, 64, 32, 70]; line(c, 9, [...p, p[0], p[1]], NIGHT); shape(c, p, MILK); shape(c, [50, 46, 70, 50, 80, 62, 78, 86, 66, 106, 50, 106], '#eadfcb'); line(c, 3, [50, 48, 51, 62], '#c4b9a8'); line(c, 3, [63, 52, 64, 64], '#c4b9a8'); });
add('drop', 10, 40, (c) => { c.globalAlpha = 0.6; line(c, 3, [7, 3, 3, 36], '#dff0ff'); }); add('flake', 16, 16, (c) => shape(c, ring(8, 8, 6, 6, 6), '#ffffff'));

// ───────── The tall house where the mornings are chosen ─────────

const window1 = (c: Pen, w: number, h: number, frame: string, glass: string, shine: string, sill: string): void => { shape(c, rect(0, 0, w, h), frame); shape(c, rect(8, 8, w - 16, h - 18), glass); shape(c, [8, 8, w - 8, 8, 8, h - 40], shine); shape(c, rect(0, h - 10, w, 10), sill); };
add('win_on', 96, 116, (c, w, h) => window1(c, w, h, MILK, '#ffd873', '#ffe9ad', '#e2c49e')); add('win', 96, 116, (c, w, h) => window1(c, w, h, MILK, '#4c69a6', '#6385c2', '#e2c49e')); add('win_off', 96, 116, (c, w, h) => { window1(c, w, h, '#c9b8c4', '#8d86a4', '#8d86a4', '#b3a2ae'); for (let i = 0; i < 6; i++) shape(c, rect(8, 14 + i * 15, w - 16, 4), '#7a7394'); }); add('win_ring', 112, 132, (c, w, h) => line(c, 8, [5, 5, w - 5, 5, w - 5, h - 5, 5, h - 5, 5, 5], CORAL));
const WALL = ['#f6bfae', '#bfe0c0', '#f2cf95', '#c3cfee'];
/** Front of the house: a roof 124 high, then one storey for each season: 268, 168, 168, 168. */
add('house', 700, 904, (c, w) => { shape(c, [350, 0, w, 124, 0, 124], '#6a4f94'); shape(c, [350, 0, w, 124, 390, 124], '#5a4284'); shape(c, [350, 0, 200, 124, 0, 124], '#7d62a8'); let y = 124; [268, 168, 168, 168].forEach((h, s) => { inside(c, rect(20, y, w - 40, h), () => mesh(c, 20, y, w - 40, h, 84, (u, v, r) => mix(WALL[s], r > 0.5 ? '#ffffff' : '#7a5a86', Math.abs(r - 0.5) * 0.2 + u * (r > 0.5 ? 0 : 0.08)))); shape(c, rect(8, y, w - 16, 12), MILK); shape(c, rect(8, y + 10, w - 16, 5), mix(WALL[s], NIGHT, 0.3)); y += h; }); shape(c, rect(0, y, w, 8), '#8d78a8'); }, 1.5);

export function cover(c: Pen, w: number, h: number): void {
  const at = (n: string, x: number, y: number, k = 1, flip = 1): void => { const p = PICTURES[n], f = p.foot ?? [p.w / 2, p.h / 2]; c.save(); c.translate(x, y); c.scale(k * flip, k); c.translate(-f[0], -f[1]); p.draw(c, p.w, p.h); c.restore(); };
  mesh(c, 0, 0, w, h, 150, (u, v, r) => mix(mix('#8fa8e0', '#ffd0a8', v * 1.25), '#ffffff', r * 0.14), 0.8); at('sun', 1060, 170, 2.2); at('wish', 180, 130, 1.1); at('wish', 930, 90, 0.8);
  const X = 640, Y = 430, k = 1.12, put = (n: string, x: number, y: number, q = 1): void => at(n, X + x * k, Y - y * k, k * q); at('isle0', X, Y, k); put('tree0', -300, 90); put('h2', -40, 218); put('T', -140, 176); put('tree0', 60, 220, 0.9); put('K', 90, 164); put('h1', 220, 150); put('pine0', 300, 120); put('P', 262, 62); put('W', -262, 60); put('tree0', 330, 40, 0.8); put('B', -120, -84); put('F', 96, -118); put('boat', 238, -196, 0.9);
  at('p0_ok', 566, 526, 1.9); at('p1_ok', 690, 532, 1.9, -1); at('r1', 800, 536, 1.45); at('heart', 628, 292, 1.25);
}
add('cover', 1280, 720, cover, 1);

declare const document: { createElement(tag: 'canvas'): { width: number; height: number; getContext(kind: '2d', o?: unknown): Pen & { getImageData(x: number, y: number, w: number, h: number): { data: Uint8ClampedArray } } } };
/** The pixels of a picture, before it goes to the engine. */
export function draw(p: Picture): { width: number; height: number; data: Uint8ClampedArray } { const k = p.scale ?? 2, e = document.createElement('canvas'), w = Math.ceil(p.w * k), h = Math.ceil(p.h * k); e.width = w; e.height = h; const c = e.getContext('2d', { willReadFrequently: true }); c.scale(w / p.w, h / p.h); p.draw(c, p.w, p.h); return { width: w, height: h, data: c.getImageData(0, 0, w, h).data }; }
const made = new Set<string>();
/** Makes sure these pictures exist. Files come from assets.images, the rest is drawn once and kept. */
export function ready(ctx: Ctx, names: string[]): void { for (const n of names) { if (FILES[n] || made.has(n)) continue; const p = PICTURES[n]; if (!p) continue; made.add(n); paint(ctx).write(n, draw(p), { width: p.w, height: p.h }); } }
