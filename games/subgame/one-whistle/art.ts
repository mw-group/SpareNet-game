// Everything that is seen: enamel poured between golden wires. A drawn picture with the same name in PICTURES takes the
// place of the painted one.
import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, both, box, circle, curve, grow, join, line, mix, move, noise, oval, poly, rgb, ringed, soft, type RGB, type Shape } from './brush';

export const PICTURES: Record<string, string> = {};
type P = [number, number];
const GOLD = '#c9973c', CREAM = '#f6edd6', NIGHT = '#1f2c50';
const clamp = (v: number): number => Math.max(0, Math.min(255, v));

/** Enamel: darker where it runs up to the wire, small clouds in the glass, a light lying on it. */
const glass = (color: string, pool = 9) => { const c = rgb(color); return (x: number, y: number, d: number): RGB => { const e = Math.min(1, -d / pool), m = 0.8 + 0.24 * e + (soft(x * 0.07, y * 0.07 + 9) - 0.5) * 0.16 + (noise(x * 0.8, y * 0.8) > 0.86 ? 0.05 : 0); return c.map((v) => clamp(v * m + (e - 0.5) * 8)) as RGB; }; };
const metal = (x: number, y: number): RGB => { const m = 0.86 + 0.34 * soft(x * 0.05 + 3, y * 0.09); return [clamp(214 * m), clamp(164 * m), clamp(70 * m)]; };
/** One cell: wire round it, enamel inside. */
function cell(p: Pic, s: Shape, color: string, w = 2.2, pool = 9): void { p.fill(grow(s, w), metal); p.fill(s, glass(color, pool)); }
const wire = (p: Pic, pts: P[], w = 1.3): void => { p.fill(line(pts, w), metal); };
const shine = (p: Pic, s: Shape, x: number, y: number, rx: number, ry: number, a = 0.35): void => { p.fill(both(oval(x, y, rx, ry), s), '#ffffff', a); };
const curl = (x: number, y: number, r: number, t = 0, dir = 1): P[] => { const l: P[] = []; for (let i = 0; i <= 14; i++) { const a = t + dir * i * 0.42, q = r * (1 - i * 0.055); l.push([x + Math.cos(a) * q, y + Math.sin(a) * q]); } return l; };

// ───────── Sheep and dogs, all looking to the left ─────────

/** pose: 0, 1 walking, 2 head up, 3 grazing. */
export function sheep(tough: boolean, pose: number): Pic {
  const p = new Pic(96, 82, 2), leg = '#3a3f5c', wool = tough ? '#e6dcc0' : CREAM, skin = tough ? '#2a2f4a' : '#e2b896', s = pose === 0 ? 5 : pose === 1 ? -5 : 0;
  for (const [x, q] of [[-14, s], [-6, -s], [14, -s], [22, s]]) cell(p, line([[x, 16], [x + q, 31]], 3.4), leg, 1.6, 4);
  const body = join([oval(4, 2, 27, 19), circle(-15, -2, 14), circle(-2, -12, 14), circle(14, -10, 14), circle(25, 3, 12), circle(10, 10, 14)], 5); cell(p, body, wool, 2.4, 11);
  for (const [x, y, r, t, d] of [[-10, -4, 8, 0.4, 1], [6, -9, 8, 2.2, -1], [20, -1, 8, 1, 1], [3, 8, 7, 3.6, 1]] as [number, number, number, number, 1 | -1][]) wire(p, curl(x, y, r, t, d), 1); shine(p, body, 0, -16, 16, 5);
  const [hx, hy] = pose === 2 ? [-27, -17] : pose === 3 ? [-30, 13] : [-30, -5], head = move(oval(0, 0, 8.4, 11.4), hx, hy, pose === 3 ? 38 : pose === 2 ? 14 : 24);
  cell(p, move(oval(0, 0, 8, 3.8), hx + 9, hy - 5, pose === 2 ? -14 : 12), skin, 1.6, 4); cell(p, head, skin, 2, 6); cell(p, circle(hx + 4, hy - 10, 6), wool, 1.6, 4);
  p.fill(circle(hx - 2.4, hy - 1, 2.3), tough ? '#fff4d0' : NIGHT); if (tough) { p.fill(circle(hx - 2.8, hy - 1, 1.1), NIGHT); wire(p, curl(hx + 9, hy - 9, 7, 2.6, 1), 2.1); for (const a of [-0.6, 0.2, 1]) wire(p, [[hx + 6 + a * 6, hy - 15], [hx + 8 + a * 9, hy - 22]], 0.9); }
  return p;
}
const COATS: [string, string, string][] = [['#26345c', CREAM, '#26345c'], [CREAM, '#d8a86a', '#c98f4e'], ['#a5522e', CREAM, '#a5522e'], ['#8c93a4', '#dfe2e6', '#6a7186']];
export const COLLAR = ['#d6573f', '#2f62b4'];
/** pose: 0, 1 running, 2 standing, 3 lying, 4 ears up. */
export function dog(kind: number, pose: number, side: number): Pic {
  const p = new Pic(110, 104, 2), [coat, belly, ear] = COATS[kind], lie = pose === 3, y0 = lie ? 15 : 0, run = pose === 0 ? 1 : pose === 1 ? -1 : 0, old = kind === 3;
  cell(p, line(curve([[30, y0 - 2], [42, y0 - (lie ? -4 : 12)], [48, y0 - (lie ? -2 : 20)]], 5, false), old ? 7 : 5.4, 2.6), coat, 1.7, 4);
  if (!lie) for (const [x, q] of [[-18, -13 * run], [-9, 9 * run], [20, -11 * run], [28, 12 * run]]) cell(p, line([[x, 8], [x + q * 0.5, 20], [x + q, 32]], 4.2, 3.2), q > 0 ? coat : belly, 1.6, 4); else { cell(p, line([[-16, 26], [-36, 30]], 4), belly, 1.6, 4); cell(p, line([[20, 26], [8, 31]], 5), coat, 1.6, 4); }
  const body = join([oval(8, y0 + 2, 25, lie ? 12 : 13.5), circle(-13, y0 - 1, lie ? 12 : 14)], 8); cell(p, body, coat, 2.2, 9); p.fill(both(oval(-17, y0 + 7, 11, 9), body), glass(belly, 6)); wire(p, curve([[-27, y0 + 2], [-15, y0 - 1], [-7, y0 + 8]], 5, false), 1); if (old) for (const x of [2, 13, 24]) wire(p, [[x, y0 + 8], [x + 3, y0 + 15]], 1); shine(p, body, 8, y0 - 7, 14, 3.4);
  const hx = -30, hy = lie ? 6 : pose === 4 ? -22 : -15; cell(p, line([[-21, y0 - 6], [-26, y0 - 12 + (lie ? 6 : 0)]], 7.5), COLLAR[side], 1.8, 4);
  const up = pose === 4; for (const x of [6, -3]) cell(p, up ? poly([[hx + x - 4, hy - 6], [hx + x + 5, hy - 5], [hx + x + 3, hy - 21]], 1) : poly([[hx + x - 3, hy - 9], [hx + x + 6, hy - 7], [hx + x + 9, hy + (old ? 5 : -14)]], 1), ear, 1.4, 4);
  const head = join([circle(hx, hy, 11), line([[hx - 4, hy + 3], [hx - 16, hy + 5]], 5.6, 4.4)], 4); cell(p, head, coat, 2, 6); p.fill(both(join([line([[hx - 1, hy - 12], [hx - 6, hy - 1]], 2.8), oval(hx - 15, hy + 7, 8, 5.4)], 3), head), glass(belly, 4)); p.fill(circle(hx - 20, hy + 3, 2.8), NIGHT); p.fill(circle(hx - 4, hy - 2, 2.4), kind === 1 ? NIGHT : '#ffd76a'); p.fill(circle(hx - 4.5, hy - 2, 1.2), '#10182c'); return p;
}

// ───────── The hillside ─────────

/** From the field to the screen: the shepherd at the bottom, forty-four steps up to the hedge. */
/** Between two curves, and along one: cheap, for shapes as wide as the screen. */
const between = (top: (x: number) => number, low: (x: number) => number, y0: number, y1: number): Shape => ({ d: (x, y) => Math.max(top(x) - y, y - low(x)), box: [-850, y0, 850, y1] });
const stripe = (f: (x: number) => number, w: number): Shape => { let a = 1e9, b = -1e9; for (let x = -850; x <= 850; x += 50) { a = Math.min(a, f(x)); b = Math.max(b, f(x)); } return { d: (x, y) => Math.abs(y - f(x)) - w, box: [-850, a - w - 3, 850, b + w + 3] }; };
export const deep = (y: number): number => 1 / (1 + Math.max(-20, y) * 0.01);
export const at = (x: number, y: number): P => { const k = deep(y); return [x * 30 * k, -262 + 1526 * (1 - k)]; };
interface Air { sky: [string, string]; hills: [string, string]; grass: [string, string, string]; far: string }
const AIR: Air[] = [
  { sky: ['#8fd0dc', '#d2ecdf'], hills: ['#4f9f8e', '#77b98c'], grass: ['#58a85a', '#68b562', '#4c9a55'], far: 'house' }, { sky: ['#86c4e0', '#cfe6ea'], hills: ['#4a8fa0', '#6cb08e'], grass: ['#64ad52', '#76ba5a', '#559e4e'], far: 'trees' }, { sky: ['#9cc8e8', '#e4eee0'], hills: ['#3f7f94', '#5f9f7a'], grass: ['#4f9d62', '#5faa68', '#43905a'], far: 'trees' },
  { sky: ['#7ab8dc', '#c6e4ec'], hills: ['#5688ac', '#6aa898'], grass: ['#6cb04c', '#7dbd55', '#5ca248'], far: 'house' }, { sky: ['#a4d4d8', '#e2efe0'], hills: ['#46909a', '#7cb89a'], grass: ['#5caa72', '#6cb67c', '#4d9c68'], far: 'trees' }, { sky: ['#b0bcd4', '#e0e2e4'], hills: ['#6a7a9c', '#7f9a94'], grass: ['#7fa858', '#8eb462', '#709a50'], far: 'walls' },
  { sky: ['#f0c890', '#f8e8c4'], hills: ['#a88a6c', '#a8a868'], grass: ['#a8b04c', '#b6bc58', '#989f44'], far: 'trees' }, { sky: ['#7cc4cc', '#c4e8e0'], hills: ['#3f8a90', '#5aa494'], grass: ['#4fa088', '#5eac92', '#43927c'], far: 'mill' }, { sky: ['#84bce8', '#dcecec'], hills: ['#4f8ab0', '#70b088'], grass: ['#5fb05a', '#70bc64', '#50a250'], far: 'stand' }, { sky: ['#e88a70', '#f8d8a4'], hills: ['#6a5488', '#8a6a8c'], grass: ['#3f8f70', '#4c9c7a', '#358264'], far: 'stand' },
];
/** A picture larger than the screen, so that every shape of screen is filled. */
export function field(n: number): Pic {
  const a = AIR[n % AIR.length], p = new Pic(1700, 960, 0.85), oy = 0, hor = -at(0, 45)[1] + oy, all = box(0, 0, 1700, 960), s0 = rgb(a.sky[0]), s1 = rgb(a.sky[1]);
  p.fill(all, (x, y) => { const t = Math.max(0, Math.min(1, (y + 480) / (hor + 480))), m = 1 + (soft(x * 0.01, y * 0.03) - 0.5) * 0.12; return [0, 1, 2].map((i) => clamp((s0[i] + (s1[i] - s0[i]) * t) * m)) as RGB; });
  for (let i = 0; i < 6; i++) { const y = -440 + i * 46; p.fill(stripe((x) => y + Math.sin(x * 0.006 + i * 1.7) * 14, 1), metal); }
  for (const [x, y, s] of [[-420, -300, 1.1], [180, -330, 0.8], [560, -270, 1]]) { cell(p, join([circle(x - 34 * s, y + 6, 22 * s), circle(x, y - 6, 30 * s), circle(x + 36 * s, y + 6, 20 * s), box(x, y + 16 * s, 100 * s, 22 * s, 11 * s)], 4), '#f4f4e8', 2, 12); wire(p, curl(x, y - 4, 16 * s, 2.8, 1), 1); }
  const ridge = (y: number, h: number, f: number, q: number): Shape => between((x) => y - Math.sin(x * f + q) * h - Math.sin(x * f * 2.3 + q * 2) * h * 0.4, () => hor + 20, y - h * 1.5, hor + 20);
  cell(p, ridge(hor - 48, 26, 0.0062, n), a.hills[0], 2, 40); cell(p, ridge(hor - 16, 15, 0.0094, n * 2 + 1), a.hills[1], 2, 30);
  if (a.far === 'house' || a.far === 'stand') { const x = a.far === 'house' ? -330 : 0, y = hor - 4; if (a.far === 'house') { cell(p, box(x, y - 26, 120, 54, 2), CREAM, 2, 10); cell(p, poly([[x - 72, y - 52], [x + 72, y - 52], [x + 46, y - 88], [x - 46, y - 88]], 1), '#d6573f', 2, 9); cell(p, box(x + 24, y - 16, 20, 32, 2), '#25519c', 1.6, 5); for (const q of [-34, -8]) cell(p, box(x + q, y - 28, 15, 15, 1), '#8fd0dc', 1.6, 5); cell(p, box(x + 32, y - 92, 12, 22, 1), '#8a93a8', 1.6, 5); } else for (const q of [-1, 1]) { const u = q * 330; cell(p, poly([[u - 150, y - 62], [u + 150, y - 62], [u + 170, y - 92], [u - 170, y - 92]], 1), q < 0 ? '#25519c' : '#d6573f', 2, 9); cell(p, box(u, y - 28, 290, 66, 2), '#efe0b8', 2, 10); for (let r = 0; r < 3; r++) for (let i = 0; i < 15; i++) { const cx = u - 130 + i * 18.6 + (r % 2) * 8; cell(p, circle(cx, y - 46 + r * 20, 6), ['#d6573f', '#f6edd6', '#2a9c96', '#e8b84a', '#6a3f72', '#e2b896'][(i * 5 + r * 3) % 6], 1.2, 4); } } }
  if (a.far === 'mill') { const y = hor - 6; cell(p, poly([[300, y], [356, y], [346, y - 78], [310, y - 78]], 1), CREAM, 2, 9); cell(p, poly([[304, y - 78], [352, y - 78], [328, y - 100]], 1), '#d6573f', 2, 6); for (let i = 0; i < 4; i++) { const g = i * 1.571 + 0.4; cell(p, line([[328 + Math.cos(g) * 10, y - 76 + Math.sin(g) * 10], [328 + Math.cos(g) * 52, y - 76 + Math.sin(g) * 52]], 5), '#f0d48a', 1.4, 4); } }
  for (let i = 0; i < 17; i++) { const x = -800 + i * 100 + ((i * 53) % 37), y = hor + 2, s = 0.75 + ((i * 7) % 5) * 0.09; if ((a.far === 'stand' && Math.abs(Math.abs(x) - 330) < 200) || (a.far === 'house' && Math.abs(x + 330) < 100) || (a.far === 'mill' && Math.abs(x - 330) < 70) || (a.far === 'walls' && i % 3)) continue; cell(p, box(x, y - 10 * s, 6 * s, 22 * s, 1), '#7a4a34', 1.4, 3); cell(p, oval(x, y - 40 * s, 24 * s, 28 * s), i % 3 ? mix(a.hills[1], '#1f6a4c', 0.55) : '#2a9c96', 2, 10); wire(p, curl(x, y - 42 * s, 13 * s, i, 1), 1); }
  p.fill(box(0, (hor + 480) / 2, 1700, 480 - hor), a.grass[0]);
  // Long cells following the ground, wider toward the shepherd.
  const tilt = n === 2 || n === 9 ? 5 : n === 7 ? -3 : 0; const row = (f: number, x: number): number => { const k = deep(f); return -(-262 + 1526 * (1 - k)) + Math.sin(x * 0.005 + f) * 14 * k + (x / 850) * -tilt * 4 * k; };
  let prev = (_x: number): number => hor; for (let i = 0, f = 41; f > -14; i++, f -= 4.6 + i * 0.12) { const top = prev, now = f, low = (x: number): number => Math.max(hor, row(now, x)), y0 = Math.min(top(-850), top(0), top(850)) - 16, y1 = Math.max(low(-850), low(0), low(850)) + 16; p.fill(between(top, low, y0, y1), glass(a.grass[i % 3], 26)); p.fill(stripe(low, 1.6), metal); prev = low; }
  p.fill(box(0, hor, 1700, 4), metal);
  if (a.far === 'walls') for (const [x0, y0, x1, y1] of [[-23, 33, -23, 8], [23, 36, 24, 6]]) for (let i = 0; i < 22; i++) { const [sx, sy] = at(x0 + ((x1 - x0) * i) / 21, y0 + ((y1 - y0) * i) / 21), k = deep(y0 + ((y1 - y0) * i) / 21); cell(p, box(sx + ((i * 7) % 5) - 2, -sy - 8 * k, 24 * k, 17 * k, 6), ['#8a93a8', '#a4aaba', '#767f98'][i % 3], 1.5, 5); }
  for (let i = 0; i < 46; i++) { const f = 2 + ((i * 7.3) % 40), [sx, sy] = at(-30 + ((i * 13.7) % 60), f), k = deep(f); for (let q = 0; q < 5; q++) { const g = q * 1.257; p.fill(circle(sx + Math.cos(g) * 4.4 * k, -sy + Math.sin(g) * 3 * k, 2.5 * k), i % 3 ? '#f6edd6' : i % 2 ? '#e8b84a' : '#e58a86'); } p.fill(circle(sx, -sy, 1.9 * k), metal); }
  return p;
}

// ───────── Things ─────────

const post = (ribbon: string): Pic => { const p = new Pic(50, 124, 2); cell(p, box(0, 12, 11, 92, 3), CREAM, 2, 5); for (const y of [-14, 14, 42]) cell(p, box(0, y, 11, 13, 1), '#d6573f', 1.4, 4); cell(p, circle(0, -42, 9), '#e8b84a', 2, 5); cell(p, poly(curve([[4, -34], [20, -30], [19, -17], [6, -20]], 4)), ribbon, 1.6, 5); return p; };
/** A bust for the talks, looking a little to the left. */
function bust(who: string, mood: number): Pic {
  const p = new Pic(230, 240, 1.8), ge = who === 'ge', gran = who === 'gran', skin = ge ? '#eec29c' : gran ? '#e8bb98' : '#dca680', hair = ge ? '#6a3a26' : gran ? '#dfe2e6' : '#3a3f5c', coat = ge ? '#2a9c96' : gran ? '#6a3f72' : '#25519c';
  if (who === 'seven') { cell(p, join([circle(-30, 70, 56), circle(44, 76, 62), circle(6, 40, 50)], 10), '#e6dcc0', 3, 18); for (const [x, y, t] of [[-34, 76, 0], [40, 72, 2], [6, 98, 4]]) wire(p, curl(x, y, 26, t, 1), 1.6); for (const s of [-1, 1]) { cell(p, move(oval(0, 0, 30, 12), s * 52 - 6, -26, s * -16), '#2a2f4a', 2.4, 8); wire(p, curl(s * 38 - 6, -58, 20, s > 0 ? 2.6 : 0.5, s), 4); } cell(p, poly(curve([[-38, -50], [24, -50], [28, -6], [10, 46], [-22, 46], [-42, -6]], 6)), '#2a2f4a', 3, 14); cell(p, join([circle(-24, -62, 18), circle(-4, -70, 20), circle(16, -62, 18)], 5), '#e6dcc0', 2.4, 9); for (const s of [-1, 1]) { p.fill(oval(-7 + s * 17, -18, 8.5, 7), '#fff4d0'); p.fill(box(-9 + s * 17, -18, 5, 10, 2), NIGHT); p.fill(line([[-7 + s * 17 - 10, -27], [-7 + s * 17 + 10, -27]], 2.4), '#10182c'); } wire(p, [[-16, 28], [2, 28]], 1.6); if (mood) { cell(p, join([box(-18, 34, 34, 13, 5), circle(-34, 34, 9)], 3), '#e8b84a', 2, 5); p.fill(circle(-34, 34, 3), NIGHT); } return p; }
  cell(p, poly(curve([[-84, 122], [-74, 62], [-28, 42], [30, 42], [76, 62], [88, 122]], 6)), coat, 3, 16); cell(p, poly([[-22, 44], [22, 44], [2, 80]], 2), CREAM, 2, 7); if (gran) for (const x of [-44, 46]) wire(p, curl(x, 92, 17, 1, 1), 1.6); if (ge) { wire(p, curve([[-26, 46], [-6, 96], [26, 46]], 6, false), 2); cell(p, circle(-4, 98, 9), '#e8b84a', 2, 5); }
  if (who === 'caller') { cell(p, box(-58, 58, 13, 60, 4), '#8a93a8', 2, 5); cell(p, oval(-58, 28, 16, 22), '#3a3f5c', 2.4, 8); wire(p, [[-72, 24], [-44, 24]], 1.2); wire(p, [[-72, 32], [-44, 32]], 1.2); }
  cell(p, box(0, 34, 32, 34, 10), mix(skin, '#8a4a30', 0.18), 2, 8); if (ge || gran) cell(p, ge ? join([circle(-26, -44, 34), circle(16, -52, 38), circle(42, -26, 24)], 8) : join([circle(-4, -46, 50), circle(30, -78, 24)], 6), hair, 2.4, 12);
  cell(p, poly(curve([[-46, -30], [-30, -62], [16, -64], [44, -34], [40, 8], [14, 34], [-20, 34], [-42, 10]], 6)), skin, 2.6, 13); cell(p, oval(44, -10, 8, 12), skin, 2, 5);
  if (ge) { cell(p, poly(curve([[-50, -34], [-34, -70], [16, -74], [46, -40], [26, -42], [-4, -52], [-28, -34]], 5)), hair, 2, 8); for (const [x, y] of [[-30, 6], [-22, 10], [16, 8], [24, 4]]) p.fill(circle(x, y, 1.8), '#c07a50'); } else if (gran) { cell(p, poly(curve([[-48, -28], [-32, -66], [18, -68], [46, -30], [16, -48], [-20, -44]], 5)), hair, 2, 8); for (const x of [-22, 14]) { p.fill(ringed(circle(x, -14, 15), 1.5), metal); } p.fill(line([[-7, -14], [-1, -14]], 1.5), metal); } else { cell(p, join([box(-2, -68, 92, 30, 12), box(-16, -52, 126, 13, 6)], 2), '#8a5a34', 2.4, 8); cell(p, box(-2, -58, 90, 9, 1), '#d6573f', 1.4, 4); cell(p, poly(curve([[-30, 10], [-4, 4], [22, 10], [10, 18], [-4, 14], [-20, 18]], 4)), '#5a4638', 1.6, 5); }
  for (const x of [-22, 14]) { if (mood === 1) p.fill(line(curve([[x - 8, -13], [x, -19], [x + 8, -13]], 5, false), 2.4), NIGHT); else { p.fill(oval(x, -14, 5, 6.4), NIGHT); p.fill(circle(x - 1.6, -16.4, 1.8), '#ffffff'); } const b = gran && mood === 2 ? (x < 0 ? -44 : -34) : mood === 2 ? -38 : -33; p.fill(line([[x - 10, b + (mood === 2 && x > 0 ? 0 : 2)], [x + 9, b]], 2.6), gran ? '#a8adb8' : hair); }
  p.fill(line(curve([[-8, -8], [-13, 5], [-6, 6]], 4, false), 1.6), mix(skin, '#7a3a20', 0.5)); if (who !== 'caller') { if (mood === 1) { p.fill(poly(curve([[-20, 14], [12, 14], [6, 25], [-14, 25]], 4)), '#8a2f34'); p.fill(box(-4, 16, 24, 4, 1), '#fff8ec'); } else if (mood === 2) p.fill(oval(-4, 19, 5, 6), '#8a2f34'); else p.fill(line(curve([[-15, 17], [-3, 21], [9, 16]], 4, false), 2), '#8a2f34'); } for (const x of [-32, 26]) p.fill(circle(x, 4, 7), '#e07a60', 0.3); return p;
}
const coin = (color: string, r = 40): [Pic, Shape] => { const p = new Pic(r * 2 + 16, r * 2 + 16, 2), s = circle(0, 0, r); p.shadow(s, 0, 5, 6, 0.35, '#0c1a34'); cell(p, s, color, 5, 12); return [p, s]; };
const O: Record<string, () => Pic> = {
  'post.0': () => post('#f6edd6'), 'post.1': () => post('#e8b84a'), 'post.2': () => post('#3fae68'),
  pen: () => { const p = new Pic(250, 90, 1.6); for (const x of [-104, -35, 35, 104]) cell(p, box(x, 4, 11, 68, 3), '#a86a3c', 1.8, 5); for (const y of [-14, 8, 28]) cell(p, box(0, y, 226, 9, 3), '#c98a50', 1.8, 5); return p; },
  penside: () => { const p = new Pic(60, 130, 1.6); for (const y of [-34, 26]) cell(p, box(0, y, 11, 62, 3), '#a86a3c', 1.8, 5); for (const d of [-20, 0, 18]) cell(p, line([[0, -40 + d], [0, 24 + d]], 4), '#c98a50', 1.6, 5); return p; },
  ge: () => { const p = new Pic(110, 170, 1.8); for (const s of [-1, 1]) cell(p, box(s * 13, 58, 19, 50, 5), '#25519c', 2, 6); cell(p, join([box(0, 12, 58, 66, 18), box(0, 34, 50, 26, 6)], 4), '#2a9c96', 2.4, 10); wire(p, [[-14, -14], [0, 30]], 1.6); cell(p, line([[-28, -4], [-36, 34]], 8), '#2a9c96', 2, 6); cell(p, line([[27, -4], [38, -30], [14, -42]], 7.5, 6), '#2a9c96', 2, 6); cell(p, join([circle(-6, -48, 24), circle(10, -44, 22), circle(2, -60, 18)], 6), '#6a3a26', 2.4, 10); wire(p, curl(-4, -50, 13, 1, 1), 1.2); return p; },
  sheet: () => { const p = new Pic(150, 130, 1.7); for (const x of [-60, 60]) cell(p, box(x, 6, 8, 112, 3), '#a86a3c', 1.8, 4); wire(p, curve([[-60, -44], [0, -38], [60, -44]], 6, false), 1.4); cell(p, poly(curve([[-46, -40], [-4, -36], [-6, 26], [-26, 20], [-48, 28]], 4)), '#f6edd6', 2, 9); cell(p, poly(curve([[4, -36], [46, -40], [48, 14], [26, 20], [6, 12]], 4)), '#e58a86', 2, 9); for (const y of [-20, 0]) wire(p, [[8, y], [44, y - 3]], 1); return p; },
  pool: () => { const p = new Pic(400, 110, 1.4), s = poly(curve([[-186, 0], [-120, -36], [-10, -44], [110, -38], [186, -4], [120, 34], [0, 44], [-130, 34]], 7)); cell(p, s, '#3f9fc4', 3, 20); for (let i = 0; i < 6; i++) wire(p, curve([[-130 + i * 48, -14 + (i % 3) * 16], [-112 + i * 48, -20 + (i % 3) * 16], [-92 + i * 48, -14 + (i % 3) * 16]], 5, false), 1); shine(p, s, -60, -26, 60, 6); return p; },
  tuft: () => { const p = new Pic(34, 34, 2); for (const [x, h] of [[-6, 16], [0, 23], [6, 15]]) { p.fill(line(curve([[x * 0.5, 14], [x * 0.8, 4], [x * 1.4, 14 - h]], 4, false), 2.6, 0.7), metal); p.fill(line(curve([[x * 0.5, 14], [x * 0.8, 4], [x * 1.4, 15 - h]], 4, false), 1.5, 0.3), '#a6d884'); } return p; },
  tip: () => { const p = new Pic(60, 60, 2); cell(p, poly(curve([[0, -26], [15, -4], [5, -7], [5, 24], [-5, 24], [-5, -7], [-15, -4]], 2)), '#f0d48a', 1.8, 5); return p; },
  dot: () => { const p = new Pic(18, 18, 2); p.fill(circle(0, 0, 6), '#fff6d8'); return p; }, shade: () => { const p = new Pic(90, 34, 1.4); p.shadow(oval(0, 0, 30, 8), 0, 0, 8, 0.45, '#12304a'); return p; },
  wind: () => { const p = new Pic(200, 40, 1.4); for (const [y, l] of [[-9, 80], [1, 56], [11, 88]]) p.fill(line(curve([[-l, y], [0, y - 4], [l * 0.7, y], [l, y - 7], [l * 0.86, y - 11]], 6, false), 1.8, 1), '#ffffff', 0.75); return p; },
  ribbon: () => { const p = new Pic(130, 190, 1.8); for (const s of [-1, 1]) cell(p, poly([[s * 6, 20], [s * 34, 14], [s * 44, 84], [s * 27, 74], [s * 16, 88]], 1), '#25519c', 2.2, 8); const l: P[] = []; for (let i = 0; i < 24; i++) { const a = (i / 24) * 6.283, r = i % 2 ? 52 : 44; l.push([Math.cos(a) * r, -28 + Math.sin(a) * r]); } cell(p, poly(l, 1), '#2f62b4', 2.6, 9); cell(p, circle(0, -28, 29), '#f0d48a', 2.4, 9); wire(p, curl(0, -28, 17, 1, 1), 1.8); return p; },
  star: () => { const p = new Pic(64, 64, 2); const l: P[] = []; for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.283 - 1.571, r = i % 2 ? 11 : 24; l.push([Math.cos(a) * r, Math.sin(a) * r]); } cell(p, poly(l, 2), '#e8b84a', 2.4, 7); return p; }, nostar: () => { const p = new Pic(64, 64, 2); const l: P[] = []; for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.283 - 1.571, r = i % 2 ? 11 : 24; l.push([Math.cos(a) * r, Math.sin(a) * r]); } p.fill(ringed(poly(l, 2), 1.6), '#a8a48e'); return p; },
  ticket: () => { const p = new Pic(70, 50, 2); cell(p, box(0, 0, 54, 32, 5), '#e58a86', 2.2, 7); wire(p, [[-10, -14], [-10, 14]], 1.1); cell(p, circle(8, 0, 7), '#f0d48a', 1.6, 4); return p; }, lock: () => { const p = new Pic(60, 70, 1.8); p.fill(ringed(circle(0, -12, 14), 4), metal); cell(p, box(0, 12, 44, 34, 7), '#8a93a8', 2.4, 8); p.fill(circle(0, 10, 5), NIGHT); return p; },
  whistle: () => { const p = new Pic(120, 90, 2), s = join([circle(20, 8, 26), box(-20, -7, 70, 24, 6)], 3); cell(p, s, '#e8b84a', 3, 10); cell(p, circle(20, 8, 11), '#8a5a24', 2, 5); cell(p, box(-14, -14, 14, 8, 1), '#8a5a24', 1.4, 3); shine(p, s, -22, -13, 22, 3, 0.5); p.fill(ringed(circle(47, 24, 7), 2), metal); return p; },
  knob: () => { const [p] = coin('#f0d48a', 34); cell(p, poly([[0, -20], [11, -6], [-11, -6]], 2), '#25519c', 1.4, 4); cell(p, poly([[0, 20], [11, 6], [-11, 6]], 2), '#25519c', 1.4, 4); return p; },
  hand: () => { const p = new Pic(90, 100, 1.8); p.shadow(join([line([[-6, -34], [-2, 8]], 9), box(6, 22, 42, 34, 14)], 5), 3, 6, 5, 0.3); cell(p, join([line([[-6, -34], [-2, 8]], 9), box(6, 22, 42, 34, 14), line([[14, 4], [16, 16]], 8), line([[26, 10], [26, 18]], 7)], 5), '#fffaf0', 2.6, 8); return p; },
  flag: () => { const p = new Pic(60, 90, 1.8); cell(p, box(-16, 6, 5, 76, 2), CREAM, 1.6, 4); cell(p, poly([[-13, -32], [22, -22], [-13, -10]], 1), '#d6573f', 1.8, 6); return p; }, stage: () => field(8),
};
const MAKE: Record<string, () => Pic> = { ...O }; for (let i = 0; i < 10; i++) MAKE['field.' + i] = () => field(i); for (const t of [0, 1]) for (let i = 0; i < 4; i++) MAKE[`sheep.${t}.${i}`] = () => sheep(!!t, i); for (let k = 0; k < 4; k++) for (let i = 0; i < 5; i++) for (const s of [0, 1]) MAKE[`dog.${k}.${i}.${s}`] = () => dog(k, i, s);
for (const w of ['ge', 'gran', 'caller', 'seven']) for (let i = 0; i < 3; i++) MAKE[`face.${w}.${i}`] = () => bust(w, i);
for (const s of [0, 1]) for (const d of [0, 1]) MAKE[`btn.${s}.${d}`] = () => { const p = new Pic(176, 176, 1.6), c = s ? box(0, 0, 136, 136, 26) : circle(0, 0, 72); p.shadow(c, 0, 6, 7, 0.4, '#0c1a34'); cell(p, c, d ? mix(COLLAR[s], '#10203c', 0.45) : COLLAR[s], 5, 18); shine(p, c, 0, -44, 44, 12, 0.2); return p; };
export { MAKE };

const made = new Set<string>();
/** The name to use as `image`: the drawn file when there is one, else painted now (once) under a name of its own. */
export function pic(ctx: Ctx, name: string): string {
  if (PICTURES[name]) return name; const id = 'art.' + name;
  if (!made.has(id)) { const p = MAKE[name](); paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); made.add(id); } return id;
}
/** Only one hillside is kept at a time; they are large. */
export function forget(ctx: Ctx, stay: string): void { for (const id of [...made]) if (id.startsWith('art.field.') && id !== 'art.field.' + stay) { paint(ctx).drop(id); made.delete(id); } }
export function hillside(ctx: Ctx, n: number): Actor { const a = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'field.' + n), layer: -50 }); return a; }
void GOLD;
