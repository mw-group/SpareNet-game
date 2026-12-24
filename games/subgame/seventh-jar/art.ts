// Everything that is seen, one name and one function each: watercolour and pen. A drawn picture with the same name in
// PICTURES takes the place of the painted one, and nothing else in the game has to change.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, poly, soft, type Shape } from './brush';
import { KINDS, type Kind } from './rules';

/** name → file in assets, filled in when drawn pictures arrive (list: art-tool/manifests/seventh-jar.json). */
export const PICTURES: Record<string, string> = {};

export const PAL = { paper: '#fbf2de', cream: '#f6e6c4', wheat: '#e3ad52', crust: '#c47a34', brick: '#b4553a', glass: '#a8d0ca', deep: '#5f9a98', ink: '#4a3428', olive: '#8d9a58', dusk: '#6f86a6', rose: '#e8a78e' };
export const FLOUR: Record<Kind, string> = { w: '#fff7e4', r: '#94755c', g: '#dda548', c: '#8fc4d6' };
type P2 = [number, number];
const arc = (x: number, y: number, rx: number, ry: number, a: number, b: number, n = 14): P2[] => Array.from({ length: n + 1 }, (_, i) => { const t = ((a + ((b - a) * i) / n) * Math.PI) / 180; return [x + Math.cos(t) * rx, y + Math.sin(t) * ry]; });

// ───────── The jar ─────────

/** Size of a jar's picture. */
export const JW = 132, JH = 196;
const GLASS = (): Shape => join([box(0, 14, 104, 142, 24), box(0, -62, 82, 34, 8)], 14);
const INNER = (): Shape => box(0, 14, 92, 130, 19);
const LIDS: ((p: Pic) => void)[] = [
  (p) => { const l = join([oval(0, -80, 43, 10), oval(0, -92, 11, 7)], 6); p.wash(l, '#f2ead8', { edge: 0.2 }).round(l); p.ink([[-34, -78], [-10, -74]], 0.9, '#7d92a8', 0.7); },
  (p) => { const l = box(0, -80, 88, 13, 5); p.wash(l, '#d9c6a0').round(l); const r = box(0, -60, 88, 8, 4); p.wash(r, '#cf4f3c', { edge: 0.3 }).round(r, 0.9); },
  (p) => { const l = box(0, -82, 80, 18, 6); p.wash(l, '#8d9a58').round(l); },
  (p) => { const l = poly(curve([[-48, -60], [-40, -88], [0, -95], [40, -88], [48, -60], [30, -66], [14, -58], [-4, -66], [-22, -58], [-36, -66]], 5)); p.wash(l, '#f4e8d0'); for (let i = -4; i <= 4; i++) { p.wash(box(i * 11, -78, 4, 60), '#7fa0b8', { inside: l, alpha: 0.6, edge: 0.1 }); p.wash(box(0, -78 + i * 8, 110, 3), '#7fa0b8', { inside: l, alpha: 0.5, edge: 0.1 }); } p.round(l); p.ink([[-44, -65], [44, -65]], 1.6, '#a06a3a'); },
  (p) => { const l = box(0, -80, 86, 16, 6); p.wash(l, '#c9885a').round(l); },
  (p) => { const l = box(0, -81, 84, 17, 4); p.wash(l, '#5d7fa8').round(l); p.ink([[-36, -81], [36, -81]], 0.9, '#f4ead0', 0.8); },
  (p) => { const l = poly(curve([[-50, -56], [-42, -90], [0, -98], [42, -90], [50, -56], [32, -64], [12, -54], [-8, -63], [-30, -55]], 5)); p.wash(l, '#e9dcc4', { edge: 0.35 }).round(l); p.ink([[-44, -66], [0, -62], [44, -66]], 2, '#b4553a'); p.wash(circle(6, -60, 5), '#b4553a'); },
];
/** What lies behind the dough. */
function back(): Pic { const p = new Pic(JW, JH, 1.6), g = GLASS(); p.shadow(oval(0, 88, 54, 8), 4, 3, 9, 0.4, '#5a3a24'); p.wash(g, '#dcece4', { edge: 0.2, under: 0.12, to: '#c4dfd8' }); return p; }
/** What lies in front of it: the shine of the glass, its line, lid and mark. */
function front(no: number): Pic {
  const p = new Pic(JW, JH, 1.6), g = GLASS();
  p.fill(both(box(-37, 14, 8, 96, 4), g), '#ffffff', 0.5); p.fill(both(box(-26, 6, 3, 60, 1.5), g), '#ffffff', 0.36); p.fill(both(box(40, 40, 5, 50, 2.5), g), '#ffffff', 0.3);
  p.fill(cut(g, grow(g, -5)), PAL.deep, 0.2);
  p.round(g, 1.5, '#4d6f70', 0.95);
  if (no === 2) { p.fill(both(box(0, 80, 110, 14, 6), g), PAL.deep, 0.4); p.ink([[-46, 72], [46, 72]], 1, '#4d6f70'); }
  if (no === 4) { p.fill(poly([[52, 34], [40, 42], [50, 50]], 1), PAL.paper, 0.9); p.ink([[52, 34], [41, 42], [51, 50]], 1.1, '#4d6f70'); p.ink([[41, 42], [32, 40]], 0.8, '#4d6f70', 0.7); }
  if (no === 5) { const t = move(box(0, 0, 44, 26, 2), 14, 52, -7); p.wash(t, '#ecd6a4', { edge: 0.3 }).round(t, 0.9); p.ink([[2, 50], [26, 47]], 1.1, '#b4553a'); p.ink([[4, 58], [20, 56]], 0.8, '#5d7fa8'); }
  LIDS[no](p);
  return p;
}
const EARTH: Record<Kind, [number, number, number]> = { w: [252, 240, 212], r: [176, 146, 118], g: [232, 194, 128], c: [240, 240, 226] };
/** The dough. `grown` 0 fed, 1 flat, above 1 sinking. The line of its top is the most important thing in the game. */
export function dough(mem: Kind[], grown: number, seed: number): Pic {
  const p = new Pic(100, 150, 1.4), inner = move(INNER(), 0, -10), n = Math.max(1, mem.length); let c = [0, 0, 0];
  for (const k of mem) c = c.map((v, i) => v + EARTH[k][i] / n);
  if (!mem.length) c = [246, 234, 208];
  const g = Math.max(0, grown), up = Math.min(1, g), high = grown < 0 ? 15 : 26 + 80 * Math.pow(up, 0.9) - Math.max(0, Math.min(1, (g - 1) / 1.6)) * 34, bow = grown < 0 ? 4 : g < 1 ? 20 * Math.pow(1 - g, 0.45) + (g < 0.985 ? 5 : 0) : g <= 1.02 ? 0 : -Math.min(24, 8 + (g - 1) * 34);
  const top = 69 - high, rye = mem.filter((k) => k === 'r').length / n, bran = mem.filter((k) => k === 'g').length / n;
  const rimAt = (x: number): number => { const u = Math.min(1, Math.abs(x) / 46); return top - bow * (1 - u * u) + (bow > 0 ? (u > 0.9 ? (u - 0.9) * 26 : 0) : bow < 0 && u > 0.86 ? -(u - 0.86) * 22 : 0); };
  const shape: Shape = { d: (x, y) => Math.max(inner.d(x, y), (rimAt(x) - y) * 0.86), box: [inner.box[0], top - Math.abs(bow) - 6, inner.box[2], inner.box[3]] };
  // Bubbles pressed against the glass: more and larger the higher it stands.
  const holes: [number, number, number, number][] = [], many = Math.round(6 + 20 * up);
  for (let i = 0; i < many; i++) { const a = noise(i * 7.3 + seed, 1.7), b = noise(3.1, i * 5.9 + seed), r = (1.4 + 4.6 * noise(i * 3.7, seed + 0.4)) * (0.5 + 0.7 * up); holes.push([-42 + 84 * ((a * 7.7) % 1), top + 10 + (high - 18) * ((b * 9.1) % 1), r * 1.25, r]); }
  p.fill(shape, (x, y, d) => {
    const deep = (y - top) / Math.max(20, high); let m = 1.02 - deep * 0.1 - Math.exp(d / 5) * 0.1 + (soft(x * 0.07 + seed, y * 0.07) - 0.5) * 0.1;
    for (const h of holes) { const q = Math.hypot((x - h[0]) / h[2], (y - h[1]) / h[3]); if (q < 1) m -= 0.1 * (1 - q * q) + (y < h[1] ? 0.05 : -0.05); else if (q < 1.25) m += 0.03; }
    const s = noise(x * 0.9 + seed * 3, y * 0.9); m -= bran && s > 1 - bran * 0.34 ? 0.24 : rye && s < rye * 0.3 ? 0.14 : 0;
    return [c[0] * m, c[1] * m * 0.995, c[2] * m * (0.97 - deep * 0.03)];
  });
  const rim: P2[] = []; for (let x = -44; x <= 44; x += 4) rim.push([x, rimAt(x) + 1]);
  p.fill(both(line(rim.map(([x, y]) => [x, y + 5] as P2), 3.4), shape), '#ffffff', 0.4);
  p.ink(rim, 2.1, g > 1.02 ? '#7a5a4a' : '#8a5426', 0.95);
  if (g > 1.25) for (const x of [-20, 6, 26]) p.ink([[x - 6, rimAt(x - 6) + 8], [x, rimAt(x) + 11], [x + 6, rimAt(x + 6) + 8]], 0.9, '#7a5a4a', 0.7);
  return p;
}
/** The seventh jar's dry crust with as many glowing cracks as good spoons. */
export function husk(cracks: number): Pic {
  const p = new Pic(100, 150, 1.4), s = both(move(INNER(), 0, -10), { d: (x, y) => 34 + 4 * Math.sin(x * 0.2) - y, box: [-46, 28, 46, 70] });
  p.wash(s, '#a5917c', { edge: 0.35, vary: 1.6 }).round(s, 1.1);
  const L: P2[][] = [[[-4, 34], [-10, 44], [-3, 52], [-9, 66]], [[16, 33], [20, 42], [14, 50]], [[-26, 34], [-24, 44], [-32, 52]], [[-3, 52], [8, 57], [10, 67]], [[14, 50], [26, 55], [28, 66]], [[-24, 44], [-14, 48]], [[-32, 52], [-24, 60], [-26, 68]], [[20, 42], [32, 40], [40, 46]]];
  L.forEach((l, i) => { if (i < cracks) { p.ink(l, 3.4, '#f2b24e', 0.5); p.ink(l, 1.5, '#fff0b8', 1); } else p.ink(l, 0.8, '#6a5646', 0.4); });
  return p;
}

// ───────── Bread ─────────

const CRUST = ['#dc9a48', '#e6b364', '#8a5a3a', '#74462e', '#b9793a', '#c98a3a', '#ecd09a', '#d9a258', '#a87048', '#b8783e', '#cc8f4c', '#d6963e', '#7e4e34', '#c9b08c', '#96603a', '#b8703a', '#d8a45e'];
/** A loaf: bread kinds 0 to 15, 16 is the plain one, 17 the failed one. */
function loaf(i: number): Pic {
  const p = new Pic(120, 90, 1.6), c = i === 17 ? '#8a6a4c' : CRUST[i]; let s: Shape, long = false;
  if (i === 6) s = join([oval(0, 20, 46, 9), oval(-4, 9, 44, 9), oval(2, -2, 42, 9)], 2);
  else if (i === 7) { s = move(oval(0, 0, 55, 14), 0, 8, -12); long = true; }
  else if (i === 2 || i === 14) s = box(0, 6, 88, 46, 13);
  else if (i === 1) s = join([oval(-22, 10, 26, 22), oval(4, -2, 29, 27), oval(28, 12, 23, 19)], 12);
  else if (i === 5) { s = join([line([[-46, 24], [38, -14]], 6), ...[-1, 1].flatMap((q) => [0, 1, 2].map((k) => move(oval(0, 0, 14, 7), -26 + k * 23, 13 - k * 11 + q * 11, -24 + q * 34)))], 6); long = true; }
  else if (i === 11) s = join([oval(-22, 8, 26, 21), oval(22, 8, 26, 21), circle(0, 4, 15)], 6);
  else if (i === 9) s = join([circle(-26, 12, 22), circle(26, 12, 22), circle(0, -8, 23)], 5);
  else if (i === 13) s = oval(0, 8, 46, 26);
  else if (i === 12) s = join([box(0, 14, 64, 34, 12), oval(0, -10, 24, 22)], 8);
  else if (i === 17) s = oval(0, 22, 50, 12);
  else s = oval(0, 6, 48, 31);
  p.shadow(oval(0, 34, 44, 7), 3, 2, 7, 0.35, '#5a3a24');
  p.wash(s, c, { edge: 0.42, vary: 1.3, to: mix(c, '#7a3f1e', 0.3) });
  const hi = move(s, -5, -7); p.fill({ d: (x, y) => Math.max(s.d(x, y) + 7, Math.abs(hi.d(x, y) + 9) - 5), box: s.box }, '#fff2cc', 0.22);
  const slash = (a: P2, b: P2, q: P2): void => { const w = curve([a, q, b], 6, false); p.ink(w, 3.4, mix(c, '#fff0c8', 0.72), 0.95); p.ink(w.map(([x, y]) => [x, y + 3.6] as P2), 1.1, mix(c, '#3a1c10', 0.55), 0.8); };
  if (i === 0) slash([-26, 2], [26, 2], [0, -13]);
  if (i === 1) p.fill(both(oval(-6, -10, 30, 12), s), '#fff8e8', 0.45);
  if (i === 2 || i === 14) for (const x of [-26, 0, 26]) slash([x - 8, 14], [x + 8, -8], [x, 0]);
  if (i === 3) { slash([-28, -4], [28, -4], [0, -12]); slash([-28, 12], [28, 12], [0, 5]); }
  if (i === 4) for (const y of [-10, 2, 14]) slash([-30, y + 4], [30, y], [0, y - 2]);
  if (i === 7) for (const k of [-2, -1, 0, 1, 2]) slash([k * 19 - 6, 12 - k * 4], [k * 19 + 6, 2 - k * 4], [k * 19, 5 - k * 4]);
  if (i === 8) { p.wash(both(s, box(-40, 6, 80, 90)), '#e9c078', { edge: 0.3 }); p.ink([[0, -24], [2, 6], [-1, 36]], 1.6, '#5e3a26'); slash([-32, 0], [-10, 8], [-20, 0]); slash([10, 0], [32, 8], [22, 0]); }
  if (i === 10) for (const a of [0, 90, 180, 270]) p.ink([[0, 5], [Math.cos((a * Math.PI) / 180) * 46, 5 + Math.sin((a * Math.PI) / 180) * 29]], 2.2, mix(c, '#fff0c8', 0.7));
  if (i === 13) { p.fill(both(oval(0, -6, 38, 15), s), (x, y) => [255, 252, 244, 0.35 + 0.55 * noise(x * 0.3, y * 0.3)]); slash([-20, 8], [20, 8], [0, 1]); }
  if (i === 15) { p.ink([[0, 22], [0, -16]], 2.4, '#fbe7b8'); for (const q of [-1, 1]) for (const y of [14, 4, -6]) p.ink([[0, y], [q * 15, y - 11]], 2.4, '#fbe7b8'); }
  if (i === 16) slash([-20, -2], [20, 4], [0, -6]);
  if (i === 9 || i === 11) for (const x of [-26, 26]) slash([x - 10, 10], [x + 10, 10], [x, 2]);
  p.round(s, long ? 1.1 : 1.4, '#5e3420', 0.85);
  return p;
}

// ───────── People ─────────

interface Face { skin: string; hair: string; wear: string; m: string }
export const PEOPLE: Record<string, Face> = {
  bero: { skin: '#e2ab80', hair: '#8a5a38', wear: '#8d9a58', m: 'beard pencil cap' }, sara: { skin: '#f0c8a4', hair: '#5a3a30', wear: '#6f86a6', m: 'bun glasses' }, ollo: { skin: '#c98a5e', hair: '#e6e0d4', wear: '#3f6f8c', m: 'beard knit' },
  mia: { skin: '#f4d0b0', hair: '#c4793c', wear: '#f6ead8', m: 'long flower' }, grim: { skin: '#dca680', hair: '#b8ae9e', wear: '#c9a06a', m: 'bald moustache' }, tata: { skin: '#b47a54', hair: '#3a2a26', wear: '#b4553a', m: 'long band' },
  bean: { skin: '#f2c6a0', hair: '#7a4a2c', wear: '#e3ad52', m: 'mop small' }, gran: { skin: '#eec4a2', hair: '#eee6da', wear: '#94677c', m: 'bun glasses old' },
};
function person(id: string): Pic {
  const p = new Pic(170, 190, 1.4), f = PEOPLE[id], has = (m: string): boolean => f.m.split(' ').includes(m), y = has('small') ? 8 : -14, dark = mix(f.hair, '#2a1810', 0.35);
  if (has('long')) { const h = join([oval(0, y - 6, 47, 48), box(0, y + 34, 84, 50, 24)], 10); p.wash(h, f.hair, { edge: 0.35 }).round(h, 1.1, dark); }
  if (has('bun')) { const b = circle(6, y - 56, 17); p.wash(b, f.hair).round(b, 1.1, dark); }
  const neck = box(0, y + 48, 27, 44, 8); p.wash(neck, mix(f.skin, '#a8644a', 0.18), { edge: 0.25 }).round(neck, 1, '#8a5640');
  const body = join([oval(0, 98, 72, 48), oval(0, 56, 24, 20)], 16); p.wash(body, f.wear, { edge: 0.4, vary: 1.4 }).round(body, 1.2);
  p.wash(poly([[-16, 44], [16, 44], [0, 66]], 2), mix(f.wear, '#fff8e8', 0.7), { edge: 0.2 });
  for (const s of [-1, 1]) { const e = oval(s * 40, y + 6, 8, 11); p.wash(e, f.skin, { edge: 0.3 }).round(e, 1, '#8a5640'); }
  const head = join([oval(0, y - 4, 40, 40), oval(0, y + 12, 34, 32)], 10); p.wash(head, f.skin, { edge: 0.22, vary: 0.8 }).round(head, 1.2, '#8a5640');
  for (const s of [-1, 1]) p.fill(oval(s * 22, y + 16, 11, 8), (x, q) => { const t = Math.max(0, 1 - Math.hypot((x - s * 22) / 11, (q - y - 16) / 8)); return [226, 122, 96, 0.5 * t]; });
  if (has('beard')) { const b = cut(join([oval(0, y + 26, 37, 28), oval(0, y + 42, 22, 16)], 12), oval(0, y - 4, 33, 27)); p.wash(b, f.hair, { edge: 0.3 }).round(b, 1, dark); }
  if (!has('bald') && !has('knit')) { const h = cut(join([oval(0, y - 16, 44, 34), ...(has('mop') ? [circle(-22, y - 40, 14), circle(4, y - 46, 15), circle(26, y - 36, 13)] : [])], 10), oval(has('mop') ? 4 : 9, y + 16, 40, 34)); p.wash(h, f.hair, { edge: 0.35 }).round(h, 1.1, dark); }
  if (has('bald')) for (const s of [-1, 1]) { const h = oval(s * 38, y - 2, 9, 17); p.wash(h, f.hair).round(h, 1, dark); }
  if (has('knit')) { const h = both(oval(0, y - 18, 45, 34), box(0, y - 40, 120, 52)); p.wash(h, '#b4553a').round(h, 1.2); const b = box(0, y - 16, 92, 14, 7); p.wash(b, '#d8735a').round(b, 1); }
  if (has('cap')) { const h = both(oval(0, y - 20, 45, 30), box(0, y - 44, 120, 50)); p.wash(h, '#c9a06a').round(h, 1.2); const b = line(curve([[-46, y - 18], [0, y - 26], [46, y - 18]], 6, false), 6); p.wash(b, '#a87d4a').round(b, 1); }
  if (has('band')) { const b = line(curve([[-43, y - 16], [0, y - 34], [43, y - 16]], 6, false), 6); p.wash(b, '#e3ad52').round(b, 1); }
  if (has('flower')) { for (let i = 0; i < 5; i++) p.wash(circle(34 + 8 * Math.cos(i * 1.257), y - 30 + 8 * Math.sin(i * 1.257), 6), '#fff4e4', { edge: 0.3 }); p.wash(circle(34, y - 30, 4), '#e3ad52'); }
  if (has('pencil')) p.ink([[34, y - 14], [52, y - 30]], 3, '#e3ad52');
  for (const s of [-1, 1]) {
    if (id === 'gran') p.ink(arc(s * 15, y + 6, 6, 4, 200, 340), 1.6); else p.fill(oval(s * 15, y + 4, 3.6, 4.8), '#3a2820');
    p.ink(arc(s * 15, y - 5, 8, 4, 215, 325), 1.5, dark);
    if (has('glasses')) p.ink(arc(s * 15, y + 4, 11, 10.5, 0, 360, 20), 1.1, '#6a5040');
    if (has('old')) p.ink([[s * 27, y + 4], [s * 33, y + 2]], 0.9, '#a8644a', 0.7);
  }
  if (has('glasses')) p.ink([[-4, y + 3], [4, y + 3]], 1.1, '#6a5040');
  p.ink([[0, y + 8], [-4, y + 15], [2, y + 16]], 1.2, '#a8644a');
  if (has('moustache')) { const m = join([move(oval(0, 0, 15, 6), -12, y + 21, -12), move(oval(0, 0, 15, 6), 12, y + 21, 12)], 4); p.wash(m, f.hair).round(m, 1, dark); } else p.ink(arc(0, y + 19, 9, 6, 25, 155), 1.6, '#8a4236');
  return p;
}

// ───────── Room, oven, tools ─────────

const plank = (x: number, y: number): number => (soft(x * 0.012, y * 0.16) - 0.5) * 34 + (noise(x * 0.05, y * 1.1) - 0.5) * 9;
/** The kitchen, with a hole where the window is. */
function room(): Pic {
  const p = new Pic(720, 1280, 0.8), hole = box(0, -218, 640, 250, 10), wall = box(0, 0, 760, 1300);
  p.fill(cut(wall, hole), (x, y) => { const q = (soft(x * 0.006, y * 0.006) - 0.5) * 26 + (soft(x * 0.03 + 5, y * 0.03) - 0.5) * 12 + (noise(x * 0.9, y * 0.9) - 0.5) * 7, low = Math.max(0, (y + 60) / 700); return [243 + q - low * 22, 227 + q - low * 30, 194 + q * 0.9 - low * 34]; });
  for (let i = 0; i < 15; i++) { const x = -340 + noise(i * 3.3, 1) * 680, y = 90 + noise(4, i * 2.7) * 520; p.fill(line([[x, y], [x + 26 + 20 * noise(i, i), y - 3]], 0.8), '#c9a878', 0.4); }
  p.wash(cut(grow(hole, 17), hole), '#c9945c', { edge: 0.35, wob: 1, vary: 1.5 }).round(grow(hole, 17), 1.4).round(hole, 1.4);
  p.wash(box(0, -218, 11, 250), '#c9945c', { wob: 0.8 }).round(box(0, -218, 11, 250), 1.1);
  const sill = box(0, -84, 712, 25, 5); p.shadow(sill, 0, 10, 14, 0.35, '#6a4224'); p.wash(sill, '#d9a86c', { edge: 0.4, vary: 1.6 }).round(sill, 1.5);
  const top = box(0, 205, 760, 46, 4); p.shadow(top, 0, 14, 20, 0.4, '#5a3420'); p.fill(top, (x, y) => { const q = plank(x, y) + (y < 188 ? 14 : 0); return [205 + q, 150 + q, 94 + q]; }).round(top, 1.7);
  p.fill(box(0, 660, 760, 160), (x, y) => { const q = plank(x + 300, y); return [168 + q, 116 + q, 74 + q, Math.min(1, (y - 580) / 16)]; });
  return p;
}
function sky(): Pic {
  const p = new Pic(640, 250, 0.7); p.fill(box(0, 0, 660, 270), (x, y) => { const t = (y + 125) / 250, q = (soft(x * 0.011, y * 0.022) - 0.45) * 54; return [150 + 84 * t + q, 190 + 38 * t + q * 0.8, 214 - 12 * t + q * 0.5]; });
  p.wash(poly([[-330, 70], [-240, 34], [-150, 62], [-60, 26], [60, 66], [170, 30], [330, 72], [330, 140], [-330, 140]], 8), '#a9b98a', { edge: 0.25, vary: 2, wob: 4 });
  for (const [x, h, c] of [[-250, 62, '#d8b890'], [-190, 78, '#c99a7c'], [70, 84, '#e0c49a'], [140, 60, '#c98a6c'], [215, 74, '#d8c0a0']] as [number, number, string][]) { p.wash(box(x, 125 - h / 2, 58, h, 2), c, { wob: 1 }); p.wash(poly([[x - 36, 125 - h], [x, 125 - h - 32], [x + 36, 125 - h]], 2), '#9a5a44', { wob: 1 }); p.fill(box(x - 6, 125 - h * 0.6, 12, 15, 2), '#5a5a66', 0.6); }
  const t = box(-60, 66, 34, 118, 2); p.wash(t, '#cdb594', { wob: 1 }).round(t, 0.9); p.wash(poly([[-82, 8], [-60, -42], [-38, 8]], 2), '#8a4a3c', { wob: 1 }); p.fill(circle(-60, 28, 10), '#fbf2de'); p.ink([[-60, 28], [-60, 21]], 1); p.ink([[-60, 28], [-55, 31]], 1);
  return p;
}
function oven(): Pic {
  const p = new Pic(430, 300, 1.2), arch = join([box(0, 30, 400, 230, 26), oval(0, -40, 200, 96)], 24); p.shadow(arch, 0, 10, 18, 0.35, '#5a3020'); p.wash(arch, '#c06a4a', { edge: 0.4, vary: 1.8 });
  for (let r = 0; r < 11; r++) for (let c = -4; c <= 4; c++) { const b = box(c * 58 + (r % 2 ? 29 : 0), -120 + r * 25, 53, 20.5, 4), t = noise(c * 3.1 + 40, r * 5.3); p.wash(b, mix(mix('#b4553a', '#d98a5c', t), '#8a4632', noise(r * 2.2, c * 4.4 + 90) * 0.5), { inside: grow(arch, -7), edge: 0.22, wob: 1.2, alpha: 0.9 }); }
  p.round(arch, 1.8, '#5e2c20'); const mouth = join([box(0, 58, 210, 104, 10), oval(0, 8, 105, 62)], 6), ring = grow(mouth, 17); p.wash(ring, '#a88a74', { edge: 0.4 }).round(ring, 1.4);
  p.fill(mouth, (x, y) => { const g = Math.max(0, 1 - Math.hypot(x / 120, (y - 80) / 100)); return [56 + 90 * g, 32 + 30 * g, 28]; }).round(mouth, 1.4, '#3a1c16');
  const l = box(0, 118, 260, 16, 5); p.wash(l, '#8f7a6a').round(l, 1.3); return p;
}

const MAKE: Record<string, () => Pic> = {
  room, sky, oven, 'jar.back': back,
  fire() { const p = new Pic(220, 130, 1); p.fill(box(0, 0, 220, 130), (x, y) => { const f = Math.max(0, 1 - Math.abs(x) / 106) * 0.9 + (soft(x * 0.05, y * 0.03) - 0.5) * 0.9, t = f - (55 - y) / 105; return [255, 170 + 70 * Math.min(1, Math.max(0, t)), 70 + 90 * Math.max(0, t), Math.min(1, Math.max(0, t * 2.2))]; }); return p; },
  glow() { const p = new Pic(200, 200, 0.6); p.fill(box(0, 0, 200, 200), (x, y) => [255, 214, 130, Math.pow(Math.max(0, 1 - Math.hypot(x, y) / 100), 2) * 0.9]); return p; },
  steam() { const p = new Pic(70, 90, 1); p.fill(box(0, 0, 70, 90), (x, y) => { const w = Math.sin(y * 0.07) * 9, d = Math.abs(x - w) / (7 + (45 - y) * 0.13); return [255, 252, 244, Math.max(0, 1 - d) * Math.max(0, 1 - Math.abs(y) / 45) * 0.85]; }); return p; },
  puff() { const p = new Pic(40, 40, 1.2); p.fill(circle(0, 0, 19), (x, y, d) => [255, 250, 238, Math.min(1, -d / 14) * (0.5 + 0.5 * soft(x * 0.15, y * 0.15))]); return p; },
  drop() { const p = new Pic(8, 34, 1.5); p.fill(line([[2, -14], [-2, 14]], 1.2), '#dfeef4', 0.8); return p; },
  flake() { const p = new Pic(18, 18, 1.5); p.fill(circle(0, 0, 7), (x, y, d) => [255, 255, 255, Math.min(1, -d / 5)]); return p; },
  spoon() { const p = new Pic(130, 80, 1.6), h = line([[-4, 8], [56, -26]], 6, 4.5), b = oval(-30, 14, 29, 18); p.wash(h, '#b98452', { edge: 0.35 }).round(h, 1.1); p.wash(b, '#c99660', { edge: 0.4 }).round(b, 1.2); return p; },
  'lbl.flat'() { const p = new Pic(180, 60, 1.4), s = box(0, 0, 170, 48, 6); p.wash(s, PAL.paper, { edge: 0.15 }).round(s, 1); for (const [x, b] of [[-54, 13], [0, 0], [54, -11]]) { p.ink([[x - 18, -14], [x - 18, 16], [x + 18, 16], [x + 18, -14]], 1.1, '#4d6f70'); p.ink(curve([[x - 17, 0], [x, -b], [x + 17, 0]], 6, false), 2.3, b === 0 ? '#c4503a' : '#8a5426'); } return p; },
  lock() { const p = new Pic(70, 80, 1.4), s = box(0, 10, 44, 36, 6); p.ink(arc(0, -8, 14, 16, 180, 360), 3.4, '#8a7a68'); p.wash(s, '#c9b494').round(s, 1.2); return p; },
  letter() { const p = new Pic(120, 90, 1.5), s = box(0, 0, 104, 72, 4), w = circle(0, 8, 11); p.shadow(s, 3, 5, 6, 0.3); p.wash(s, '#f4e4c0', { edge: 0.25 }).round(s, 1.2); p.ink([[-52, -34], [0, 8], [52, -34]], 1.2); p.wash(w, '#b4553a', { edge: 0.4 }).round(w, 1); return p; },
  stamp() { const p = new Pic(90, 90, 1.5), s = box(0, 0, 66, 76, 2), l = oval(0, 4, 21, 14); p.wash(s, '#f8ecd0', { edge: 0.15 }); for (let i = -3; i <= 3; i++) for (const q of [-1, 1]) { p.fill(circle(i * 11, q * 38, 3), '#e8d8b4'); p.fill(circle(q * 33, i * 11.4, 3), '#e8d8b4'); } p.wash(l, '#c47a34').round(l, 1); p.ink([[-10, 0], [0, -5], [10, 0]], 1.8, '#fbe7b8'); return p; },
  hand() { const p = new Pic(90, 110, 1.6), s = join([line([[-12, -38], [-6, 12]], 10), oval(8, 22, 27, 25), line([[6, -2], [8, 14]], 10), line([[23, 4], [24, 18]], 9), line([[-24, 14], [-8, 30]], 9)], 8); p.shadow(s, 4, 6, 7, 0.35); p.wash(s, '#fff2dc', { edge: 0.15 }).round(s, 1.8); return p; },
  clock() { const p = new Pic(130, 130, 1.5), s = circle(0, 0, 56), f = circle(0, 0, 45); p.shadow(s, 2, 6, 8, 0.35); p.wash(s, '#c9945c').round(s, 1.5); p.wash(f, PAL.paper, { edge: 0.15 }).round(f, 1.1); for (let i = 0; i < 12; i++) { const a = Math.sin(i * 0.5236), b = -Math.cos(i * 0.5236); p.ink([[a * 37, b * 37], [a * 41, b * 41]], i % 3 ? 1 : 2); } return p; },
  needle() { const p = new Pic(12, 80, 1.6); p.fill(line([[0, 2], [0, -30]], 3, 1.8), PAL.brick); return p; },
  mark() { const p = new Pic(150, 40, 1.2); p.fill(oval(0, 0, 70, 15), (x, y, d) => [242, 178, 70, Math.min(1, -d / 10) * 0.85]); return p; },
  sour() { const p = new Pic(50, 50, 1.8), s = circle(0, 0, 18); p.wash(s, '#e8c84a').round(s, 1.1); p.fill(circle(0, 0, 13), '#fbf0b0'); for (let i = 0; i < 6; i++) p.ink([[0, 0], [Math.cos(i * 1.047) * 12, Math.sin(i * 1.047) * 12]], 1, '#d8a82a'); return p; },
  scent() { const p = new Pic(50, 50, 1.8), top = oval(0, -15, 4.2, 8); p.ink([[0, 20], [0, -8]], 1.6, '#a87a30'); for (const q of [-1, 1]) for (const y of [10, 1, -8]) { const g = move(oval(0, 0, 4.2, 8), q * 7, y, q * 32); p.wash(g, '#dda548').round(g, 0.8); } p.wash(top, '#dda548').round(top, 0.8); return p; },
  soft() { const p = new Pic(50, 50, 1.8), s = join([circle(0, 5, 13), poly([[-9, -1], [0, -21], [9, -1]], 2)], 3); p.wash(s, '#8fc4d6', { edge: 0.35 }).round(s, 1.1); p.fill(oval(-5, 6, 3, 5), '#ffffff', 0.7); return p; },
  big() { const p = new Pic(50, 50, 1.8), s = join([oval(0, 6, 20, 13), oval(0, -3, 14, 12)], 6); p.wash(s, '#f0cf90').round(s, 1.2); p.ink([[-8, -4], [0, -8], [8, -4]], 1.5, '#fff6dc'); return p; },
  early() { const p = new Pic(50, 50, 1.8), s = both(circle(0, 8, 15), box(0, -4, 60, 24)); for (let i = 0; i < 5; i++) { const a = Math.PI + (i + 0.5) * 0.628; p.ink([[Math.cos(a) * 18, 8 + Math.sin(a) * 18], [Math.cos(a) * 24, 8 + Math.sin(a) * 24]], 1.8, '#e08a3a'); } p.wash(s, '#f0b24a').round(s, 1); p.ink([[-22, 9], [22, 9]], 1.6); return p; },
  coin() { const p = new Pic(50, 50, 1.8), s = circle(0, 0, 17); p.wash(s, '#d99a4a', { edge: 0.4 }).round(s, 1.2); p.ink(arc(0, 0, 10, 10, 0, 360, 20), 1.1, '#8a5426'); return p; },
  sun() { const p = new Pic(90, 90, 1.4); p.wash(circle(0, 0, 21), '#f0b24a'); for (let i = 0; i < 9; i++) { const a = Math.cos(i * 0.698), b = Math.sin(i * 0.698); p.ink([[a * 28, b * 28], [a * 36, b * 36]], 2.4, '#e09a3a'); } return p; },
  rain() { const p = new Pic(90, 90, 1.4), s = join([circle(-16, -6, 14), circle(4, -14, 18), circle(22, -4, 12), box(2, 2, 54, 14, 7)], 6); p.wash(s, '#8fa4b8'); for (const x of [-16, 2, 20]) p.ink([[x + 3, 16], [x - 3, 32]], 2.2, '#5f86a6'); return p; },
  snow() { const p = new Pic(90, 90, 1.4); for (let i = 0; i < 6; i++) { const a = i * 1.047, x = Math.cos(a) * 20, y = Math.sin(a) * 20; p.ink([[0, 0], [x * 1.5, y * 1.5]], 2.4, '#7fa0b8'); p.ink([[x + Math.cos(a + 0.8) * 9, y + Math.sin(a + 0.8) * 9], [x, y], [x + Math.cos(a - 0.8) * 9, y + Math.sin(a - 0.8) * 9]], 1.8, '#7fa0b8'); } return p; },
  south() { const p = new Pic(90, 90, 1.4); for (const [y, l] of [[-14, 26], [2, 32], [18, 20]]) p.ink(curve([[-32, y + 4], [-10, y - 4], [l - 10, y], [l, y - 8], [l - 9, y - 13]], 6, false), 2.4, '#c98a5c'); return p; },
  /** The long table seen from its end, for the shop, the books and the last morning. */
  table() { const p = new Pic(720, 420, 0.8), s = poly([[-330, -120], [330, -120], [420, 220], [-420, 220]], 6); p.shadow(s, 0, 8, 22, 0.35, '#5a3420'); p.fill(s, (x, y) => { const q = plank(x * (1 - y * 0.0008), y) + 10; return [214 + q, 160 + q, 102 + q]; }).round(s, 1.8); return p; },
  'bit.0'() { const p = new Pic(30, 34, 2), s = box(0, 0, 25, 29, 5); p.fill(s, '#8a6a4a', 0.16).round(s, 0.9, '#8a6a4a', 0.5); return p; },
};
const LEAF: Record<Kind, (p: Pic) => void> = {
  w: (p) => { const s = oval(0, 18, 20, 14); p.wash(s, '#fbf4e2', { edge: 0.25 }).round(s, 1, '#a88a5c'); },
  r: (p) => { for (const x of [-10, 0, 10]) p.ink([[x, 34], [x * 1.4, 2]], 2, '#5e4634'); },
  g: (p) => { p.ink([[0, 36], [0, 0]], 1.8, '#9a6a24'); for (const q of [-1, 1]) for (const y of [26, 16, 6]) p.ink([[0, y], [q * 11, y - 8]], 2.6, '#9a6a24'); },
  c: () => undefined,
};
KINDS.forEach((k, i) => {
  MAKE['bag.' + k] = () => {
    const p = new Pic(130, 150, 1.5);
    if (k === 'c') { const s = join([box(0, 22, 72, 84, 22), box(0, -28, 46, 30, 10)], 10), m = oval(0, -42, 22, 6); p.shadow(oval(0, 66, 40, 7), 3, 2, 8, 0.4); p.ink(arc(40, 14, 20, 26, -80, 80), 5, '#6f8ea0'); p.wash(s, '#a9c6d4', { edge: 0.35 }).round(s, 1.3); p.wash(m, '#d6ecf2').round(m, 1); p.ink([[-26, 20], [-26, 48]], 2, '#ffffff', 0.7); return p; }
    const s = poly(curve([[-40, 58], [-46, 10], [-36, -30], [-20, -36], [0, -30], [20, -37], [37, -29], [46, 12], [40, 58], [0, 64]], 6)), m = oval(0, -32, 34, 11); p.shadow(oval(0, 64, 46, 7), 3, 2, 8, 0.4); p.wash(s, ['#f1e4c8', '#b79a80', '#e2bd7c'][i], { edge: 0.35, vary: 1.5 });
    p.wash(m, FLOUR[k], { edge: 0.2 }); p.wash(join([oval(-6, -39, 19, 9), oval(10, -37, 15, 8)], 5), FLOUR[k], { edge: 0.15 }); p.round(s, 1.4).round(m, 1); LEAF[k](p); return p;
  };
  // One remembered spoon: a colour and a mark of its own, so that colour alone never has to do.
  MAKE['bit.' + k] = () => {
    const p = new Pic(30, 34, 2), s = box(0, 0, 25, 29, 5), n = { w: '#b08a50', r: '#f6e4cc', g: '#6a4414', c: '#ffffff' }[k]; p.wash(s, { w: '#fffaf0', r: '#8f6c54', g: '#e0a848', c: '#7fbcd2' }[k], { edge: 0.25, wob: 0.6 }).round(s, 1.2);
    if (k === 'w') p.ink(arc(0, 0, 6, 6, 0, 360, 16), 1.4, n); else if (k === 'r') for (const x of [-5, 0, 5]) p.ink([[x, 8], [x, -8]], 1.4, n); else if (k === 'g') { p.ink([[0, 9], [0, -8]], 1.4, n); for (const y of [4, -3]) p.ink([[-6, y - 5], [0, y], [6, y - 5]], 1.4, n); } else p.ink([[-7, 1], [-3, -3], [1, 1], [5, -3], [8, 0]], 1.6, n);
    return p;
  };
  MAKE['heap.' + k] = () => { const p = new Pic(70, 40, 1.6), s = join([oval(0, 6, 25, 11), oval(-3, -2, 15, 9)], 6); p.wash(s, FLOUR[k], { edge: 0.3 }).round(s, 0.9, '#8a6a4a', 0.6); return p; };
});
for (let i = 0; i < 7; i++) MAKE['jar.' + i] = () => front(i);
for (let i = 0; i < 18; i++) MAKE['loaf.' + i] = () => loaf(i);
for (const id of Object.keys(PEOPLE)) MAKE['p.' + id] = () => person(id);
export { MAKE };

// ───────── Getting a picture ─────────

const made = new Set<string>();
/** The name to use as `image`: the drawn file when there is one, else painted now (once) under a name of its own. */
export function pic(ctx: Ctx, name: string): string {
  if (PICTURES[name]) return name;
  const id = 'art.' + name;
  if (!made.has(id)) { const p = MAKE[name](); paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); made.add(id); }
  return id;
}
/** A picture that changes: written again under the same name. */
export function live(ctx: Ctx, id: string, p: Pic): string { paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); return id; }
