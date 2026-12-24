// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// Manner: a screen print in four inks on rough paper. Flat shapes, shade only as rows of dots, one dark line round
// whatever moves, evening colours; far things without a line, paler and flatter.
// Units: 100 are a metre at full size, y DOWN.

import { both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, Pic, poly, rgb, ringed, type Shape } from './brush';
import { BEAST_IDS, type GearId } from './rules';

/** Pictures from files, once they exist: name → file. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Pic) => void }
type P2 = [number, number];

export const C = { ink: '#17304a', night: '#0f2038', orange: '#f0643a', gold: '#fbd07a', cream: '#fff3da', teal: '#2f908a', mint: '#9ad2b4', pink: '#f2a19c', cane: '#a9c65a', caneDark: '#5f8f45' };
export const STYLE = {
  ink: C.ink, dim: '#0f2038c4', ring: '#fff3da', digits: false, least: 25, broad: 0.92,
  buttons: {
    main: { ink: C.cream, font: 'sign', lift: 3 }, quiet: { ink: C.cream, font: 'sign', lift: 3 }, gold: { ink: C.ink, font: 'sign', lift: 3 }, round: { ink: C.cream, font: 'sign', lift: 2 }, act: { ink: C.cream, font: 'sign', lift: 2 }, act2: { ink: C.cream, font: 'sign', lift: 2 }, card: { ink: C.ink, font: 'sign' }, on: { ink: C.ink, font: 'sign' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};

// ───────── The print ─────────
const cl = (v: number): number => Math.max(0, Math.min(1, v));
/** How much of a printing dot covers this place: rows turned by 30 degrees. */
const dots = (x: number, y: number, t: number, size: number): number => { if (t <= 0.02) return 0; const u = (x * 0.866 + y * 0.5) / size, v = (y * 0.866 - x * 0.5) / size, a = u - Math.round(u), b = v - Math.round(v); return cl((Math.sqrt(t) * 0.72 - Math.hypot(a, b)) * size * 0.9 + 0.5); };
const paper = (x: number, y: number): number => (noise(x * 0.9 + 31, y * 0.9) - 0.5) * 9 + (noise(x * 2.4, y * 2.4) > 0.86 ? 11 : 0);
interface Ink { line?: number; shade?: number; to?: string; size?: number; from?: number }
/** One flat shape: dots of a darker ink toward the lower right. */
export function ink(s: Pic, f: Shape, c: string, o: Ink = {}): void {
  const a = rgb(c), b = rgb(o.to ?? mix(c, C.ink, 0.5)), m = o.shade ?? 0.5, size = o.size ?? 5, [x0, y0, x1, y1] = f.box, w = x1 - x0 || 1, h = y1 - y0 || 1;
  if (o.line) s.fill(grow(f, o.line), C.ink);
  s.fill(f, (x, y) => { const t = m * cl((((x - x0) / w) * 0.45 + ((y - y0) / h) * 0.75 - (o.from ?? 0.42)) * 1.7), q = dots(x, y, t, size), p = paper(x, y); return [a[0] + (b[0] - a[0]) * q + p, a[1] + (b[1] - a[1]) * q + p, a[2] + (b[2] - a[2]) * q + p]; });
}
const flat = (s: Pic, f: Shape, c: string, a = 1): void => { s.fill(f, c, a); };
const L = 2.6;
const eye = (s: Pic, x: number, y: number, r: number, c = C.ink): void => { flat(s, circle(x, y, r), c); flat(s, circle(x - r * 0.3, y - r * 0.35, r * 0.32), C.cream); };
const stroke = (s: Pic, p: P2[], r = 1.8, c = C.ink, steps = 5): void => { s.fill(line(p.length > 2 ? curve(p, steps, false) : p, r), c); };
const wave = (w: number, y: number, a: number, n: number): P2[] => { const l: P2[] = []; for (let i = 0; i <= n * 2; i++) l.push([-w / 2 + (w * i) / (n * 2), y + (i % 2 ? a : -a)]); return l; };

// ───────── The courier: a girl with the medicine chest on her back ─────────
export type Pose = 'a' | 'b' | 'kick' | 'step' | 'hurt' | 'fix' | 'glad' | 'sit';
export const POSES: Pose[] = ['a', 'b', 'kick', 'step', 'hurt', 'fix', 'glad', 'sit'];
/** 200 x 210, standing on y = 90 (the foot straps), looking right. */
function girl(s: Pic, p: Pose): void {
  const lean = { a: 3, b: 5, kick: -13, step: 16, hurt: -18, fix: 26, glad: -3, sit: 0 }[p], T = (f: Shape): Shape => move(f, 0, 48, lean), V = (x: number, y: number): P2 => { const a = (lean * Math.PI) / 180; return [x * Math.cos(a) - y * Math.sin(a), 48 + x * Math.sin(a) + y * Math.cos(a)]; };
  const sit = p === 'sit', skirt = '#24516b';
  // Chest on the back, legs, body
  ink(s, T(box(-34, -34, 36, 52, 6)), '#b9763c', { line: L }); flat(s, T(box(-34, -40, 26, 3, 1)), C.ink); flat(s, T(box(-34, -26, 5, 14, 1)), C.cream); flat(s, T(box(-34, -26, 14, 5, 1)), C.cream);
  if (!sit) for (const [x, k] of [[-13, p === 'b' ? 3 : 0], [13, p === 'a' ? 3 : 0]]) { ink(s, line([V(x * 0.7, -6), [x * 1.2, 70 - k], [x * 1.1, 84]], 8, 6.5), '#f3c79a', { line: L, shade: 0.3, to: '#c98455' }); ink(s, box(x * 1.25 + 3, 86, 25, 9, 4), C.orange, { line: L, shade: 0.2 }); }
  ink(s, T(poly(curve([[-20, -52], [18, -52], [27, 4], [0, 9], [-28, 4]], 5), 2)), C.orange, { line: L }); ink(s, T(poly(curve([[-25, -14], [24, -14], [32, 12], [0, 18], [-32, 12]], 5), 2)), skirt, { line: L }); flat(s, T(box(-1, -16, 46, 7, 3)), C.gold);
  flat(s, T(line([[-20, -48], [14, -20]], 3)), '#7c4a24');
  // Arms: [shoulder →] elbow, hand
  const arm: Record<Pose, [P2, P2, P2, P2]> = { a: [[-30, -34], [-42, -16], [30, -34], [42, -22]], b: [[-28, -30], [-38, -10], [32, -36], [46, -30]], kick: [[-40, -52], [-62, -62], [34, -56], [56, -66]], step: [[-38, -44], [-60, -34], [36, -46], [60, -40]], hurt: [[-38, -66], [-54, -92], [36, -68], [50, -94]], fix: [[-16, -20], [6, 4], [30, -20], [24, 8]], glad: [[-32, -36], [-40, -16], [30, -76], [40, -104]], sit: [[-34, -30], [-30, -4], [32, -30], [28, -4]] };
  const [e1, h1, e2, h2] = arm[p]; for (const [x, e, h] of [[-17, e1, h1], [17, e2, h2]] as [number, P2, P2][]) { ink(s, line([V(x, -44), V(...e), V(...h)], 8.5, 7), C.orange, { line: L, shade: 0.35 }); ink(s, circle(...V(h[0] * 1.03, h[1] * 1.02 - 1), 7), '#f8d3a8', { line: L, shade: 0.2, to: '#d99a6c' }); }
  // Head, scarf with a tail, fringe
  const H = (x: number, y: number): P2 => V(4 + x, -82 + y), hd = (f: Shape): Shape => { const [a, b] = H(0, 0); return move(f, a, b, lean * 0.6); };
  ink(s, hd(poly(curve([[-24, -2], [-50, 6], [-58, 24], [-38, 22], [-22, 18]], 5), 2)), C.cream, { line: L, shade: 0.4 }); ink(s, hd(circle(0, 0, 30)), '#fad9b0', { line: L, shade: 0.3, from: 0.5, to: '#eaa877' });
  ink(s, hd(both(circle(0, 0, 30.5), poly([[-40, 26], [-22, 4], [-8, -10], [14, -13], [40, -6], [40, -40], [-40, -40]], 1))), '#33241f', { shade: 0 }); ink(s, hd(both(grow(circle(0, -2, 31), 2), poly([[-44, 14], [-10, -14], [18, -20], [44, -16], [44, -50], [-44, -50]], 2))), C.cream, { line: L, shade: 0.45 }); for (const [x, y] of [[-20, -12], [-6, -24], [10, -28], [-26, 2], [20, -23]]) flat(s, hd(circle(x, y, 3.2)), C.orange);
  if (p === 'glad' || sit) for (const x of [4, 20]) stroke(s, ([[x - 5, 4], [x, -1], [x + 5, 4]] as P2[]).map((q) => H(...q)), 1.9); else if (p === 'hurt') for (const x of [4, 20]) { stroke(s, [H(x - 4, -3), H(x + 4, 5)]); stroke(s, [H(x + 4, -3), H(x - 4, 5)]); } else for (const x of [5, 20]) eye(s, ...H(x, 2), 3.6);
  for (const x of [-2, 25]) flat(s, circle(...H(x, 11), 4.6), C.pink); if (p === 'hurt' || p === 'kick') flat(s, oval(...H(13, 14), 4.5, p === 'hurt' ? 6 : 4), '#8c2f2a'); else stroke(s, ([[8, 13], [13, 16], [18, 13]] as P2[]).map((q) => H(...q)), 1.7);
}
/** One joint of a stilt, 34 x 82: its middle in the middle, 70 from knot to knot. */
function joint(s: Pic, n: number): void { const c = n ? '#c9d873' : C.cane; ink(s, box(0, 0, 17, 69, 4), c, { line: L, to: C.caneDark, shade: 0.7 }); for (const y of [-33, 33]) ink(s, box(0, y, 23, 8, 4), n ? '#e6e7a0' : '#d7e08c', { line: 2, shade: 0.2 }); flat(s, box(-3.5, 0, 2.6, 46, 1), '#f3f6c4', 0.9); }

// ───────── Animals ─────────
type Draw = (s: Pic) => void;
const dizzy = (s: Pic, x: number, y: number, r: number): void => stroke(s, [[x - r, y + r * 0.4], [x, y - r * 0.6], [x + r, y + r * 0.4]], 2);
/** All look to the LEFT, water line at y = 40 of their pictures. */
const FROG = (s: Pic, p: string): void => {
  const c = '#5fae5c', y = p === 'tell' ? 6 : p === 'go' ? -10 : 8, jump = p === 'go', sit = p === 'sit';
  if (jump) { ink(s, line(curve([[20, 0], [44, 10], [58, 30], [70, 26]], 5, false), 9, 5), c, { line: L }); ink(s, line(curve([[-16, 8], [-40, 20], [-52, 12]], 5, false), 6, 5), c, { line: L }); } else { ink(s, oval(34, 24, 24, 17), c, { line: L }); ink(s, line([[-20, 22], [-28, 40]], 6), c, { line: L }); ink(s, line([[26, 36], [48, 42]], 6), c, { line: L }); }
  ink(s, join([oval(4, y + 6, 40, 27), circle(-18, y - 16, 14), circle(12, y - 18, 14)], 8), c, { line: L }); ink(s, oval(-8, y + 16, 28, 14), '#d9e9a6', { shade: 0.3 });
  if (p === 'tell') for (const x of [-42, 24]) ink(s, circle(x, y + 10, 19), '#f7d58d', { line: L, to: C.orange }); for (const x of [-18, 12]) { flat(s, circle(x, y - 18, 9), C.cream); if (sit) dizzy(s, x, y - 18, 6); else eye(s, x - 3, y - 17, 5); }
  if (jump) { flat(s, oval(-12, y + 6, 20, 11), '#8c2f2a'); flat(s, oval(-12, y + 11, 12, 5), C.pink); } else stroke(s, sit ? [[-26, y + 8], [-10, y + 3], [8, y + 8]] : [[-30, y + 2], [-8, y + 9], [16, y + 2]], 2.2); for (const [x, q] of [[20, 0], [30, 10], [14, 12]]) flat(s, circle(x, y + q, 4), '#3c7f49');
};
const HERON = (s: Pic, p: string): void => {
  const sit = p === 'sit', go = p === 'go', tell = p === 'tell', c = '#f6f1e2', leg = '#d98a3a', y = sit ? 50 : 0;
  if (!sit) for (const x of [12, 34]) stroke(s, [[x, 40], [x + 3, 84], [x - 2, 128]], 3.4, leg, 3);
  ink(s, poly(curve([[-16, y + 20], [18, y - 6], [66, y + 6], [100, y + 34], [60, y + 44], [14, y + 48]], 6), 2), c, { line: L, to: '#7fa3b5' }); ink(s, poly(curve([[16, y + 10], [62, y + 14], [96, y + 40], [50, y + 38]], 5), 2), '#b9ccd1', { line: 1.6, to: '#5d8596' });
  const neck: P2[] = go ? [[-8, 24], [-40, 14], [-78, 40], [-104, 62]] : tell ? [[-8, y + 24], [14, y - 12], [-4, y - 44], [18, y - 66], [8, y - 84]] : sit ? [[-6, y + 24], [-34, y + 4], [-28, y - 24], [-44, y - 30]] : [[-8, y + 24], [-34, y - 4], [-12, y - 40], [-30, y - 72], [-26, y - 88]], [hx, hy] = neck[neck.length - 1];
  ink(s, line(curve(neck, 6, false), 12, 8.5), c, { line: L, to: '#7fa3b5' }); ink(s, circle(hx - 4, hy, 14), c, { line: L, shade: 0.2 }); ink(s, go ? poly([[hx - 12, hy - 4], [hx - 58, hy + 30], [hx - 8, hy + 12]], 2) : poly([[hx - 12, hy - 5], [hx - 66, hy + (tell ? -4 : 5)], [hx - 12, hy + 8]], 2), C.orange, { line: L, shade: 0.3 });
  stroke(s, [[hx + 4, hy - 9], [hx + 22, hy - 16], [hx + 38, hy - 8]], 2.8); if (sit) dizzy(s, hx - 6, hy - 1, 5); else eye(s, hx - 7, hy - 2, tell ? 4.6 : 3.8, tell ? '#b8321e' : C.ink);
};
const TURTLE = (s: Pic, p: string): void => {
  const inn = p === 'tell' || p === 'go', sit = p === 'sit', c = '#8dbf7a'; if (!inn) { ink(s, line(curve([[-40, 26], [-62, 14], [-74, sit ? 22 : 0]], 5, false), 10, 12), c, { line: L }); ink(s, circle(-76, sit ? 18 : -4, 15), c, { line: L }); if (sit) dizzy(s, -80, 16, 5); else { eye(s, -81, -7, 4); stroke(s, [[-88, 3], [-78, 5]], 2); } for (const x of [-34, 36]) ink(s, oval(x, 38, 16, 9), c, { line: L }); ink(s, poly([[52, 28], [74, 32], [54, 38]], 2), c, { line: L }); }
  const sh = both(oval(0, 26, 60, 58), box(0, -12, 140, 92, 12)); ink(s, sh, p === 'tell' ? '#d9703f' : '#b26a3c', { line: L }); for (const [x, y, r] of [[0, -8, 17], [-32, 4, 13], [32, 4, 13]]) { ink(s, poly([0, 1, 2, 3, 4, 5].map((i) => [x + Math.cos((i * Math.PI) / 3) * r, y + Math.sin((i * Math.PI) / 3) * r * 0.85] as P2), 2), '#e2a45e', { line: 1.8, shade: 0.4 }); }
  ink(s, box(0, 31, 118, 9, 4), C.gold, { line: L, shade: 0.3 }); if (inn) { flat(s, oval(-46, 22, 11, 7), C.ink); eye(s, -48, 21, 3, C.gold); } if (p === 'go') for (const y of [0, 16, 32]) stroke(s, [[68, y], [84, y - 1], [100, y]], 2.6, C.cream);
};
const GNAT = (s: Pic, p: string): void => {
  const sit = p === 'sit', up = p === 'a' ? 1 : p === 'b' ? -0.4 : 1.2; for (const q of [-1, 1]) if (!sit) ink(s, move(oval(0, -26, 13, 30), 4 + q * 4, -8, q * 34 * up + 10), '#d7ecea', { line: 2, shade: 0.4, to: C.teal }); else ink(s, move(oval(0, -20, 12, 26), 4, 14, q * 80), '#d7ecea', { line: 2, shade: 0.4, to: C.teal });
  for (const [x, y] of [[-8, 30], [6, 36], [18, 32]]) stroke(s, [[x * 0.5, 8], [x - 6, 20], [x, y]], 2); ink(s, line([[10, 4], [44, 20]], 11, 5), '#8a5a8e', { line: L }); for (const x of [22, 32]) flat(s, move(box(0, 0, 4, 20, 2), x, 9 + (x - 18) * 0.4, 24), C.cream); ink(s, circle(2, 0, 17), '#6d4a7e', { line: L }); ink(s, circle(-20, -2, 15), '#8a5a8e', { line: L });
  stroke(s, [[-32, 4], [-62, p === 'go' ? 26 : 16]], 3.2); for (const x of [-26, -13]) { flat(s, circle(x, -6, 6.5), p === 'tell' ? '#f7a08a' : C.cream); if (sit) dizzy(s, x, -6, 4); else eye(s, x - 1, -5, 3.4); } if (p === 'tell') for (const a of [-50, -20, 200]) { const r = (a * Math.PI) / 180; stroke(s, [[Math.cos(r) * 34 - 10, Math.sin(r) * 34 - 6], [Math.cos(r) * 46 - 10, Math.sin(r) * 46 - 6]], 2.6, C.orange); }
};
const CROC = (s: Pic, p: string): void => {
  const c = '#4f8a72', sit = p === 'sit', open = p === 'tell' ? 34 : p === 'go' ? 8 : sit ? 20 : 4, x = p === 'go' ? -14 : 0; ink(s, line(curve([[40, 24], [90, 18], [132, 30]], 5, false), 17, 4), c, { line: L }); ink(s, poly(curve([[-46, 14], [-30, -10], [20, -16], [70, 2], [78, 34], [-40, 38]], 6), 2), c, { line: L }); for (let i = 0; i < 7; i++) ink(s, poly([[-24 + i * 20, -8 + i * 2.2], [-15 + i * 20, -24 + i * 3.2], [-6 + i * 20, -6 + i * 2.6]], 2), '#2f6b5b', { line: 1.8, shade: 0 });
  ink(s, move(poly(curve([[0, -8], [-50, -5], [-92, 0], [-92, 12], [0, 14]], 5), 3), x - 40, 24, 0), c, { line: L }); if (open > 6) flat(s, poly([[x - 40, 18], [x - 126, 22], [x - 116, 22 - open * 1.1]], 2), '#8c2f2a');
  for (let i = 0; i < 5; i++) ink(s, poly([[x - 60 - i * 13, 18], [x - 66 - i * 13, 9], [x - 72 - i * 13, 18]], 0.6), C.cream, { shade: 0 }); const J = (f: Shape): Shape => move(f, x - 36, 14, open); ink(s, J(poly(curve([[8, -22], [-30, -18], [-88, -12], [-96, -2], [-88, 6], [8, 6]], 5), 2)), c, { line: L }); for (let i = 0; i < 6; i++) ink(s, J(poly([[-24 - i * 12, 5], [-30 - i * 12, 14], [-36 - i * 12, 5]], 0.6)), C.cream, { shade: 0 }); flat(s, J(circle(-86, -8, 3)), C.ink);
  ink(s, J(circle(-8, -24, 13)), c, { line: L }); const [ex, ey] = [x - 36 - 8 * Math.cos((open * Math.PI) / 180) + 24 * Math.sin((open * Math.PI) / 180), 14 - 24 * Math.cos((open * Math.PI) / 180) - 8 * Math.sin((open * Math.PI) / 180)]; if (sit) dizzy(s, ex, ey, 6); else { flat(s, circle(ex, ey, 8), C.gold); flat(s, oval(ex - 1, ey, 2.4, 6.5), C.ink); } stroke(s, [[ex + 8, ey - 12], [ex - 10, ey - 13]], 3.4, '#dfe8df');
};
const BEASTDRAW: Record<string, [number, number, (s: Pic, p: string) => void]> = { frog: [180, 120, FROG], heron: [340, 270, HERON], turtle: [220, 120, TURTLE], gnat: [170, 130, GNAT], croc: [320, 150, CROC] };
export const BEASTSIZE = Object.fromEntries(Object.entries(BEASTDRAW).map(([k, v]) => [k, [v[0], v[1]]])) as Record<string, [number, number]>;

// ───────── The evening ─────────
const SKIES: [string, string, string][] = [['#8cc9c4', '#f7dfa0', '#fbc274'], ['#4f8f9e', '#f6b183', '#f0744a'], ['#2b4a72', '#a8678a', '#ec7f64'], ['#0f2038', '#1d3b5e', '#3b6a80']];
function sky(s: Pic, n: number): void {
  const [a, b, c] = SKIES[n].map(rgb); s.fill(box(0, 0, 1280, 720), (x, y) => { const t = cl((y + 360) / 560), u = t < 0.55 ? t / 0.55 : (t - 0.55) / 0.45, p = t < 0.55 ? a : b, q = t < 0.55 ? b : c, st = Math.floor(u * 7) / 7, d = dots(x, y, cl((u * 7) % 1), 9), v = st + d / 7, g = paper(x, y) * 0.6; return [p[0] + (q[0] - p[0]) * v + g, p[1] + (q[1] - p[1]) * v + g, p[2] + (q[2] - p[2]) * v + g]; });
  if (n === 3) for (let i = 0; i < 70; i++) flat(s, circle(((i * 613) % 1280) - 640, ((i * 251) % 420) - 356, 1.2 + (i % 4) * 0.6), C.cream, 0.4 + (i % 5) * 0.12);
  const cloud = ['#fff6df', '#fbd3a4', '#f0a48e', '#2f5676'][n]; for (const [x, y, w] of [[-420, -190, 230], [120, -262, 300], [470, -120, 210], [-90, -90, 180]]) { const f = join([box(x, y, w, 20, 10), box(x + w * 0.16, y - 15, w * 0.5, 20, 10), box(x - w * 0.12, y + 14, w * 0.66, 14, 7)], 0); s.fill(f, (px, py) => { const q = rgb(cloud), g = paper(px, py); return [q[0] + g, q[1] + g, q[2] + g, 0.75 * (1 - 0.8 * dots(px, py, cl((py - y + 10) / 40), 6))]; }); }
}
/** Hills and roofs on the other shore, darker the nearer. */
function shore(s: Pic, n: number): void {
  const w = 1400, c = ['#6f9da3', '#3f7480', '#24516b'][n], hills = (seed: number, y: number, a: number): Shape => ({ d: (x, py) => (y - Math.sin((x / w) * Math.PI * 2 * 2 + seed) * a - Math.sin((x / w) * Math.PI * 2 * 5 + seed * 3) * a * 0.42 - py) * 0.8, box: [-w / 2, y - a * 1.5, w / 2, 130] });
  if (n === 0) { ink(s, hills(1, 10, 46), c, { shade: 0.5, to: '#fbd9a0', size: 7, from: 0.5 }); return; }
  if (n === 1) { ink(s, hills(2.4, 62, 16), c, { shade: 0.4, size: 7, to: '#8cc0b4', from: 0.6 }); for (let i = 0; i < 9; i++) { const x = -640 + i * 156 + ((i * 47) % 40), h = 40 + ((i * 29) % 30), y = 66 - h / 2; if (i % 4 === 3) { ink(s, box(x, 50, 8, 90), c); ink(s, join([circle(x, -4, 30), circle(x - 24, 14, 24), circle(x + 24, 12, 24)], 8), '#356877', { shade: 0.5 }); continue; } flat(s, box(x, y, 78, h), '#2c5c6d'); ink(s, poly([[x - 52, y - h / 2], [x, y - h / 2 - 34], [x + 52, y - h / 2]], 1), '#234c62', { shade: 0.3 }); for (const q of [-18, 14]) flat(s, box(x + q, y + 2, 13, 15, 2), i % 3 ? C.gold : '#f7a765'); for (const q of [-30, 30]) flat(s, box(x + q, 96, 6, 60), '#234c62'); } return; }
  for (let i = 0; i < 60; i++) { const x = -690 + i * 23.4 + ((i * 31) % 17), h = 60 + ((i * 53) % 90), b = ((i * 7) % 5) - 2; stroke(s, [[x, 130], [x + b * 2, 130 - h * 0.6], [x + b * 7, 130 - h]], 2.6, c, 3); if (i % 3 === 0) ink(s, move(oval(0, 0, 5.5, 17), x + b * 7, 122 - h, b * 9), '#8a5a3c', { shade: 0.3 }); }
}
const WATERS: Record<number, [string, string, string]> = { 1: ['#f3d28a', '#8fc6b0', '#fff3da'], 2: ['#a9d3b0', '#58a8a0', '#f6f2d4'], 3: ['#58aca4', '#2d7f86', '#bfe4d2'], 4: ['#3a8791', '#1f5d72', '#9fd2cc'], 5: ['#24607a', '#17405c', '#86bccb'], 6: ['#193f5e', '#0f2a45', '#6fa5bd'] };
/** 740 x 220 of water, its surface at the upper edge; the deeper, the darker. */
function water(s: Pic, n: number, edge = false): void {
  if (edge) { const [a, b] = WATERS[n], p = rgb(a), q = rgb(b); s.fill(box(0, 0, 240, 220), (x, y) => { const t = cl((y + 110) / 200), st = Math.floor(t * 4) / 4, v = st + dots(x, y, cl((t * 4) % 1), 8) / 4, g = paper(x, y) * 0.7, k = cl((x + 120 + Math.sin(y * 0.05) * 14) / 225); return [p[0] + (q[0] - p[0]) * v + g, p[1] + (q[1] - p[1]) * v + g, p[2] + (q[2] - p[2]) * v + g, 0.9 * dots(x + 3, y + 3, k, 9)]; }); return; }
  const [a, b, l] = WATERS[n], p = rgb(a), q = rgb(b); s.fill(box(0, 0, 740, 220), (x, y) => { const t = cl((y + 110) / 200), st = Math.floor(t * 4) / 4, v = st + dots(x, y, cl((t * 4) % 1), 8) / 4, g = paper(x, y) * 0.7; return [p[0] + (q[0] - p[0]) * v + g, p[1] + (q[1] - p[1]) * v + g, p[2] + (q[2] - p[2]) * v + g, 0.9]; });
  flat(s, box(0, -108, 740, 4), l, 0.95); for (let i = 0; i < 26; i++) { const y = -92 + ((i * 41) % 190), x = -330 + ((i * 197) % 660), w = 20 + ((i * 23) % 44) + (y + 90) * 0.15; flat(s, box(x, y, w, 3.2, 1.6), l, 0.55 - (y + 90) * 0.0016); }
}
const leaf = (x: number, y: number, a: number, l = 26, w = 7): Shape => move(poly(curve([[0, 0], [l * 0.45, -w], [l, 0], [l * 0.45, w * 0.7]], 4), 0.5), x, y, a);
/** What hangs over the water, 700 x 460: its lower edge is as far down as anybody may reach up. */
const ROOF: Record<string, Draw> = {
  willow: (s) => { ink(s, line(curve([[-350, -110], [-120, -170], [160, -150], [350, -110]], 6, false), 24), '#7c5236', { line: L }); for (const [x, y, r] of [[-240, -150, 78], [-90, -186, 90], [90, -186, 92], [250, -146, 78]]) ink(s, circle(x, y, r), '#4f9a5e', { line: L, size: 7 }); for (let i = 0; i < 34; i++) { const x = -338 + i * 20.4, y1 = 216 - ((i * 37) % 44), sway = Math.sin(i * 1.7) * 8; stroke(s, [[x, -120], [x + sway, 40], [x + sway * 0.4, y1]], 2, '#2f6b45', 4); for (let k = 0; k < 9; k++) { const t = (k + 1) / 9.4, y = -110 + (y1 + 110) * t, q = x + sway * Math.sin(t * 3); ink(s, leaf(q, y, k % 2 ? 62 : 118, 30, 7), (i + k) % 3 ? '#7cbd62' : '#a9cf6c', { shade: 0.4 }); } } flat(s, box(0, 226, 700, 5, 2), C.orange, 0.9); },
  bridge: (s) => { for (const x of [-300, 300]) { ink(s, box(x, 60, 34, 340, 4), '#8a5636', { line: L }); } ink(s, box(0, 196, 700, 44, 6), '#b87842', { line: L }); for (let i = 0; i < 12; i++) flat(s, box(-322 + i * 58, 196, 3, 40), '#6e4227'); ink(s, box(0, 30, 700, 18, 6), C.orange, { line: L }); ink(s, box(0, 96, 700, 14, 5), C.orange, { line: L }); for (let i = 0; i < 9; i++) ink(s, box(-300 + i * 75, 100, 14, 156, 4), C.orange, { line: L }); for (const x of [-190, 40, 230]) { stroke(s, [[x, 218], [x, 226]], 3); } flat(s, box(0, 224, 700, 5, 2), C.cream, 0.95); for (const x of [-150, 150]) { ink(s, circle(x, -6, 22), C.gold, { line: L, to: C.orange }); flat(s, box(x, -30, 18, 7, 2), C.ink); flat(s, box(x, 18, 18, 7, 2), C.ink); } },
  vine: (s) => { ink(s, line(curve([[-350, -40], [-180, -110], [10, -60], [190, -120], [350, -40]], 7, false), 30), '#5b4a57', { line: L, size: 7 }); ink(s, line(curve([[-350, 60], [-100, 10], [120, 70], [350, 60]], 7, false), 18), '#6d5563', { line: L }); for (let i = 0; i < 26; i++) { const x = -335 + i * 26.8, y1 = 214 - ((i * 53) % 60), y0 = 20 + Math.sin(i) * 20; stroke(s, [[x, y0], [x + 9, (y0 + y1) / 2], [x, y1]], 2.8, '#3e6a55', 4); for (let k = 0; k < 4; k++) { const y = y0 + (y1 - y0) * ((k + 0.7) / 4); ink(s, join([circle(x - 7, y, 9), circle(x + 7, y, 9), oval(x, y + 9, 8, 10)], 4), (i + k) % 2 ? '#5d9c7c' : '#3f7f6d', { line: 1.4, shade: 0.4 }); } if (i % 5 === 2) ink(s, circle(x, y1 + 2, 9), C.pink, { line: 1.8, to: C.orange }); } flat(s, box(0, 226, 700, 5, 2), C.orange, 0.9); },
};
const THING: Record<string, Art> = {
  sun: { w: 210, h: 210, k: 1, draw: (s) => { s.fill(circle(0, 0, 104), (_, __, d) => [255, 214, 140, 0.4 * cl(-d / 46)]); ink(s, circle(0, 0, 70), '#fbe3a0', { to: C.orange, shade: 0.8, size: 8, from: 0.4 }); } },
  moon: { w: 210, h: 210, k: 1, draw: (s) => { s.fill(circle(0, 0, 104), (_, __, d) => [220, 236, 226, 0.3 * cl(-d / 46)]); ink(s, circle(0, 0, 62), '#f6f1d8', { to: '#8fb4b8', shade: 0.6, size: 8 }); for (const [x, y, r] of [[-20, -14, 12], [18, 10, 16], [-8, 28, 8]]) flat(s, circle(x, y, r), '#cfd9c8', 0.7); } },
  stone: { w: 440, h: 170, k: 1.4, draw: (s) => { ink(s, poly(curve([[-200, -44], [-120, -60], [60, -56], [196, -46], [212, 10], [170, 70], [-160, 74], [-214, 14]], 6), 2), '#a58a72', { line: L, size: 7, to: '#4c4a5c', shade: 0.75 }); ink(s, poly(curve([[-196, -44], [-110, -58], [70, -54], [190, -44], [150, -34], [-140, -32]], 5), 1), '#d8c39c', { shade: 0.2 }); for (const [x, y] of [[-150, -34], [120, -34], [150, -40]]) ink(s, oval(x, y, 20, 6), '#7fa85c', { shade: 0.3 }); } },
  lantern: { w: 70, h: 130, draw: (s) => { ink(s, box(0, 40, 12, 60, 3), '#8a5636', { line: L }); ink(s, box(0, -8, 38, 40, 8), C.gold, { line: L, to: C.orange }); ink(s, poly([[-30, -28], [0, -50], [30, -28]], 2), C.ink, { shade: 0 }); } },
  board: { w: 100, h: 130, draw: (s) => { ink(s, box(0, 34, 11, 70, 3), '#8a5636', { line: L }); ink(s, box(0, -22, 84, 54, 6), '#d9a662', { line: L }); for (const y of [-34, -22, -10]) flat(s, box(0, y, 56 - (y === -10 ? 22 : 0), 4, 2), C.ink, 0.8); } },
  cane: { w: 90, h: 270, draw: (s) => { for (let i = 0; i < 3; i++) { ink(s, box(0, 92 - i * 70, 19, 68, 4), i % 2 ? '#c9d873' : '#8fc04e', { line: L, to: C.caneDark }); ink(s, box(0, 58 - i * 70, 25, 8, 4), '#e6e7a0', { line: 2, shade: 0.2 }); } for (const [x, y, a] of [[4, -90, -34], [-4, -88, 214], [6, -60, -12], [-6, -24, 196], [2, -100, -78]]) ink(s, leaf(x, y, a, 40, 10), '#5fae5c', { line: 1.8 }); } },
  stub: { w: 60, h: 60, draw: (s) => { ink(s, box(0, 8, 19, 34, 4), '#8fc04e', { line: L, to: C.caneDark }); ink(s, oval(0, -9, 9, 4), '#eef0c0', { line: 1.8, shade: 0 }); } },
  spare: { w: 30, h: 96, draw: (s) => { ink(s, box(0, 0, 13, 84, 4), '#b9cf66', { line: 2.2, to: C.caneDark }); for (const y of [-30, 30]) ink(s, box(0, y, 17, 6, 3), '#e6e7a0', { line: 1.6, shade: 0 }); } },
  ripple: { w: 140, h: 40, k: 1.4, draw: (s) => { s.fill(ringed(oval(0, 0, 60, 13), 1.8), C.cream, 0.85); s.fill(ringed(oval(0, 0, 40, 8), 1.2), C.cream, 0.55); } },
  mark: { w: 170, h: 50, k: 1.6, draw: (s) => { s.fill(oval(0, 0, 78, 18), (x, y) => [240, 82, 48, 0.42 + 0.4 * dots(x, y, 0.45, 7)]); s.fill(ringed(oval(0, 0, 78, 18), 2.4), C.cream); } },
  lane: { w: 256, h: 50, k: 1.6, draw: (s) => { s.fill(box(0, 0, 250, 36, 16), (x, y) => [240, 82, 48, 0.4 + 0.4 * dots(x, y, 0.45, 7)]); s.fill(ringed(box(0, 0, 246, 34, 16), 2), C.cream); for (const x of [-60, 10, 80]) s.fill(line([[x + 8, -9], [x - 8, 0], [x + 8, 9]], 3.4), C.cream); } },
  bang: { w: 60, h: 80, draw: (s) => { ink(s, poly([[-10, -30], [10, -30], [5, 10], [-5, 10]], 3), C.orange, { line: 3.4, shade: 0.2 }); ink(s, circle(0, 25, 7), C.orange, { line: 3.4, shade: 0 }); } },
  pow: { w: 130, h: 130, draw: (s) => { const p: P2[] = []; for (let i = 0; i < 18; i++) { const a = (i * Math.PI) / 9, r = i % 2 ? 30 : 54 + (i % 4) * 3; p.push([Math.cos(a) * r, Math.sin(a) * r]); } ink(s, poly(p, 1), C.gold, { line: L, to: C.orange }); flat(s, circle(0, 0, 18), C.cream); } },
  drop: { w: 20, h: 26, draw: (s) => ink(s, poly(curve([[0, -9], [6, 3], [0, 9], [-6, 3]], 5), 1), '#d7f0e6', { line: 1.6, shade: 0.3 }) },
  chip: { w: 20, h: 14, draw: (s) => ink(s, box(0, 0, 13, 7, 2), '#d7e08c', { line: 1.6, shade: 0.3 }) },
  swoosh: { w: 160, h: 160, k: 1.5, draw: (s) => { s.fill(cut(both(circle(0, 0, 74), poly([[0, 0], [90, -20], [90, 90], [0, 90]], 0)), circle(-10, -10, 62)), C.cream, 0.85); } },
  shroom: { w: 110, h: 130, k: 1.6, draw: (s) => { s.fill(circle(0, -10, 54), (_, __, d) => [140, 240, 210, 0.36 * cl(-d / 50)]); ink(s, line([[0, 56], [2, 0]], 7), '#dff5dc', { line: 2 }); ink(s, both(oval(0, -4, 34, 28), box(0, -26, 80, 46)), '#6fe0c0', { line: L, to: C.teal }); for (const [x, y] of [[-14, -14], [6, -20], [17, -10]]) flat(s, circle(x, y, 4), C.cream); } },
  hand: { w: 90, h: 110, draw: (s) => { ink(s, join([line([[-6, 12], [-6, -36]], 9), oval(4, 22, 25, 22)], 6), C.cream, { line: L, shade: 0.3 }); ink(s, box(6, 44, 40, 14, 5), C.orange, { line: L }); } },
  flag: { w: 80, h: 120, draw: (s) => { ink(s, box(-24, 4, 7, 104, 3), C.cane, { line: 2.2, to: C.caneDark }); ink(s, poly(curve([[-20, -46], [10, -40], [32, -46], [28, -12], [6, -8], [-20, -14]], 5), 1), C.orange, { line: L }); flat(s, circle(4, -28, 7), C.gold); } },
  'flag-off': { w: 80, h: 120, draw: (s) => { s.fill(box(-24, 4, 7, 104, 3), '#7fa3a5', 0.6); s.fill(ringed(poly(curve([[-20, -46], [10, -40], [32, -46], [28, -12], [6, -8], [-20, -14]], 5), 1), 1.8), '#7fa3a5', 0.8); } },
  heronfly: { w: 260, h: 160, draw: (s) => { ink(s, line([[30, 12], [100, 30]], 3.4), '#d98a3a', { line: 2 }); ink(s, poly(curve([[-10, 4], [-40, -60], [-4, -72], [40, -8]], 5), 2), '#dfe8e4', { line: L, to: '#5d8596' }); ink(s, oval(10, 8, 46, 15), '#f6f1e2', { line: L, to: '#7fa3b5' }); ink(s, line(curve([[-30, 6], [-56, 14], [-62, -6], [-80, -4]], 5, false), 9, 7), '#f6f1e2', { line: L }); ink(s, poly([[-84, -10], [-124, 2], [-84, 5]], 2), C.orange, { line: L }); eye(s, -82, -5, 3.4); } },
  tower: { w: 260, h: 560, k: 1.4, draw: (s) => { ink(s, poly([[-60, 250], [-42, -150], [42, -150], [60, 250]], 3), C.cream, { line: L, size: 8, to: '#7fa3b5' }); for (const y of [-60, 70, 200]) { const w = 46 + (y + 150) * 0.045; ink(s, poly([[-w, y - 34], [w, y - 34], [w + 3, y + 34], [-w - 3, y + 34]], 1), C.orange, { shade: 0.6 }); } ink(s, box(0, -160, 116, 18, 6), C.ink, { shade: 0 }); ink(s, box(0, -196, 62, 56, 6), '#9fc6c4', { line: L }); ink(s, poly([[-50, -224], [0, -268], [50, -224]], 3), C.orange, { line: L }); ink(s, poly(curve([[-120, 268], [-70, 238], [70, 238], [120, 268]], 5), 2), '#6b6a78', { line: L }); ink(s, box(0, 226, 34, 46, 14), '#8a5636', { line: L }); } },
  beam: { w: 700, h: 300, k: 1, draw: (s) => { s.fill(poly([[330, -10], [330, 10], [-346, 140], [-346, -140]], 0), (x) => [255, 238, 170, 0.62 * cl((x + 350) / 520) + 0.06]); } },
  lit: { w: 40, h: 40, draw: (s) => { s.fill(circle(0, 0, 19), (_, __, d) => [255, 220, 130, 0.7 * cl(-d / 16)]); ink(s, box(0, 0, 14, 18, 5), C.gold, { line: 2, shade: 0 }); } }, unlit: { w: 40, h: 40, draw: (s) => ink(s, box(0, 0, 14, 18, 5), '#35586c', { line: 2, shade: 0 }) },
  houses: { w: 420, h: 330, k: 1.5, draw: (s) => { for (const [x, y, w, h, c] of [[-120, 10, 130, 90, '#e9c48c'], [30, -20, 150, 120, C.cream], [150, 30, 90, 70, '#e2a878']] as [number, number, number, number, string][]) { for (const q of [-w * 0.36, 0, w * 0.36]) ink(s, box(x + q, 110, 9, 110, 2), '#6e4227', { line: 1.8 }); ink(s, box(x, y, w, h, 3), c, { line: L, size: 7 }); ink(s, poly([[x - w * 0.66, y - h / 2 + 4], [x - w * 0.2, y - h / 2 - 48], [x + w * 0.2, y - h / 2 - 48], [x + w * 0.66, y - h / 2 + 4]], 2), '#3a6d7a', { line: L, size: 7 }); for (const q of [-0.24, 0.2]) ink(s, box(x + q * w, y + 4, 26, 30, 3), C.gold, { line: 2.2, to: C.orange }); } } },
  chart: { w: 1280, h: 720, k: 1, draw: (s) => {
    const a = rgb('#f6d695'), b = rgb('#e9b27a'); s.fill(box(0, 0, 1280, 720), (x, y) => { const q = dots(x, y, cl((y + 420) / 1500 + (noise(x * 0.01, y * 0.012) - 0.5) * 0.5), 9), g = paper(x, y); return [a[0] + (b[0] - a[0]) * q + g, a[1] + (b[1] - a[1]) * q + g, a[2] + (b[2] - a[2]) * q + g]; });
    const way = curve(RIVER, 10, false); for (let i = 0; i < way.length - 1; i += 6) s.fill(line(way.slice(i, i + 7), 84), '#7fbcae'); for (let i = 0; i < way.length - 1; i += 6) s.fill(line(way.slice(i, i + 7), 72), '#3f938f'); for (let i = 0; i < way.length - 1; i += 6) s.fill(line(way.slice(i, i + 7), 34), '#2a7480'); for (let i = 0; i < 60; i++) { const [x, y] = way[(i * 7) % way.length]; flat(s, box(x + ((i * 37) % 90) - 45, y + ((i * 53) % 90) - 45, 26, 3, 1.5), C.cream, 0.5); }
    for (let i = 0; i < 46; i++) { const x = ((i * 283) % 1240) - 620, y = ((i * 197) % 640) - 300; if (way.some(([p, q], k) => k % 3 === 0 && Math.hypot(p - x, q - y) < 106)) continue; if (i % 3) for (const q of [-9, 0, 9]) stroke(s, [[x + q, y + 16], [x + q * 1.5, y - 14 - (q ? 0 : 10)]], 2.6, '#6f8f4a'); else ink(s, join([circle(x, y, 17), circle(x - 15, y + 8, 12), circle(x + 15, y + 8, 12)], 6), '#8fae58', { line: 2 }); }
  } },
  cover: { w: 1024, h: 1024, k: 1, draw: (s) => {
    stamp(s, 'sky-1', 0, -150, 1.44); stamp(s, 'sun', 230, 60, 2); stamp(s, 'shore-1', 0, 190, 1.2); for (const x of [-370, 370]) stamp(s, 'water-4', x, 410, 1.22);
    const leg = (x: number, a: number): void => { for (let i = 0; i < 5; i++) { const r = (a * Math.PI) / 180, l = 80 + i * 126; stamp(s, 'joint-' + (i % 2), x + Math.sin(r) * l, -176 + Math.cos(r) * l, 1.8, -a); } }; leg(-210, -7); leg(-160, 9); stamp(s, 'girl-kick', -190, -326, 1.9); stamp(s, 'frog-go', 110, 250, 1.7); stamp(s, 'heron-tell', 330, 170, 1.5); stamp(s, 'turtle-a', -390, 330, 1.3);
  } },
};
/** The river on the chart, from the town to the lighthouse, y DOWN. */
export const RIVER: P2[] = [[-560, 250], [-440, 262], [-300, 226], [-250, 90], [-330, -40], [-300, -180], [-150, -230], [-20, -150], [-30, 0], [40, 140], [190, 190], [320, 110], [330, -40], [420, -170], [560, -190]];
function stamp(s: Pic, name: string, x: number, y: number, z: number, deg = 0): void {
  const a = ART[name], t = new Pic(a.w, a.h, z); a.draw(t); const c = Math.cos((deg * Math.PI) / 180), n = Math.sin((deg * Math.PI) / 180);
  for (let j = 0; j < s.height; j++) for (let i = 0; i < s.width; i++) { const X = i - s.width / 2 - x, Y = j - s.height / 2 - y, u = Math.floor(X * c + Y * n + t.width / 2), v = Math.floor(Y * c - X * n + t.height / 2); if (u < 0 || v < 0 || u >= t.width || v >= t.height) continue; const q = (v * t.width + u) * 4, al = t.px[q + 3]; if (al > 0) s.put((j * s.width + i) * 4, t.px[q] / al, t.px[q + 1] / al, t.px[q + 2] / al, al); }
}

// ───────── Small signs ─────────
const icon = (draw: Draw): Art => ({ w: 72, h: 72, k: 2.4, draw });
export const ICONS: Record<string, Draw> = {
  pause: (s) => { for (const q of [-1, 1]) flat(s, box(q * 11, 0, 12, 40, 4), C.cream); }, back: (s) => stroke(s, [[10, -18], [-10, 0], [10, 18]], 6, C.cream, 1), next: (s) => stroke(s, [[-10, -18], [10, 0], [-10, 18]], 6, C.cream, 1), lock: (s) => { s.fill(ringed(circle(0, -10, 13), 4), C.cream); ink(s, box(0, 12, 40, 30, 6), C.gold, { line: 2 }); flat(s, circle(0, 11, 4.4), C.ink); },
  joint: (s) => { ink(s, move(box(0, 0, 17, 56, 4), 0, 0, 28), C.cane, { line: L, to: C.caneDark }); for (const q of [-1, 1]) ink(s, move(box(0, 0, 23, 8, 4), q * -12.5, q * 24, 28), '#e6e7a0', { line: 2, shade: 0 }); },
  kick: (s) => { ink(s, line([[-16, -26], [-6, 0], [22, 10]], 9), C.cream, { line: L }); ink(s, move(box(0, 0, 14, 26, 5), 27, 10, -14), C.gold, { line: L }); for (const [a, b] of [[30, -14], [14, -18], [34, 34]]) stroke(s, [[a, b], [a + 6, b - 7]], 2.6, C.cream); }, step: (s) => { stroke(s, [[24, 12], [8, -20], [-18, -14], [-22, 14]], 5, C.cream, 6); ink(s, poly([[-34, 6], [-10, 6], [-22, 26]], 2), C.cream, { shade: 0 }); },
  add: (s) => { ink(s, poly([[0, -28], [26, 0], [-26, 0]], 3), C.cream, { shade: 0 }); ink(s, box(0, 16, 18, 28, 4), C.cane, { line: 2.4, to: C.caneDark }); }, take: (s) => { ink(s, box(0, -16, 18, 28, 4), C.cane, { line: 2.4, to: C.caneDark }); ink(s, poly([[0, 28], [26, 0], [-26, 0]], 3), C.cream, { shade: 0 }); },
  deep: (s) => { flat(s, box(0, 12, 60, 36, 4), C.teal); stroke(s, wave(60, -6, 3, 3), 3, C.cream); ink(s, box(0, 0, 13, 56, 3), C.cane, { line: 2.2, to: C.caneDark }); }, roof: (s) => { flat(s, box(0, -22, 60, 16, 3), C.orange); stroke(s, [[0, 26], [0, -4]], 4, C.ink); ink(s, poly([[0, -12], [11, 2], [-11, 2]], 1), C.ink, { shade: 0 }); }, night: (s) => { ink(s, cut(circle(-2, 0, 24), circle(9, -7, 20)), C.gold, { shade: 0.3, to: C.orange }); flat(s, circle(18, 14, 3), C.cream); },
  done: (s) => ink(s, circle(0, 0, 22), C.orange, { line: 4 }), spot: (s) => { s.fill(ringed(circle(0, 0, 20), 4), '#b9a58a'); },
  soles: (s) => { for (const q of [-1, 1]) { ink(s, move(join([oval(0, -10, 10, 15), oval(0, 16, 8, 11)], 8), q * 14, 0, q * 8), C.orange, { line: L }); stroke(s, [[q * 14 - 4, -10], [q * 14 + 4, -10]], 1.8, C.cream); } }, light: (s) => { for (const q of [-13, 0, 13]) { ink(s, box(q, 0, 11, 56, 3), q ? C.cane : '#dbe695', { line: 2.2, to: C.caneDark }); } ink(s, box(0, 2, 46, 9, 3), C.orange, { line: 2.2 }); }, rings: (s) => { ink(s, box(0, 0, 18, 60, 4), C.cane, { line: 2.2, to: C.caneDark }); for (const y of [-16, 0, 16]) ink(s, box(0, y, 30, 9, 4), '#e0884a', { line: 2.2 }); }, basket: (s) => { for (const q of [-9, 3, 13]) ink(s, move(box(0, 0, 9, 40, 3), q, -14, q), C.cane, { line: 2, to: C.caneDark }); ink(s, poly([[-24, -6], [24, -6], [18, 28], [-18, 28]], 3), '#c98a4a', { line: L }); for (const y of [4, 15]) flat(s, box(0, y, 38, 3, 1), '#7c4a24'); },
  flag: (s) => { ink(s, box(-16, 2, 6, 56, 2), C.cane, { line: 2, to: C.caneDark }); ink(s, poly([[-12, -26], [22, -20], [-12, -4]], 2), C.orange, { line: 2.2 }); }, dot: (s) => flat(s, circle(0, 0, 16), C.cream), here: (s) => { ink(s, circle(0, 0, 25), C.orange, { line: 3 }); flat(s, circle(0, 0, 9), C.cream); },
};

export const ART: Record<string, Art> = { ...THING };
for (let i = 0; i < 4; i++) ART['sky-' + i] = { w: 1280, h: 720, k: 1, draw: (s) => sky(s, i) };
for (let i = 0; i < 3; i++) ART['shore-' + i] = { w: 1400, h: 260, k: 1, draw: (s) => shore(s, i) };
for (const n in WATERS) { ART['water-' + n] = { w: 740, h: 220, k: 1, draw: (s) => water(s, +n) }; ART['edge-' + n] = { w: 240, h: 220, k: 1.4, draw: (s) => water(s, +n, true) }; }
for (const r in ROOF) ART['roof-' + r] = { w: 700, h: 460, k: 1.2, draw: ROOF[r] };
for (const p of POSES) ART['girl-' + p] = { w: 200, h: 230, k: 1.6, draw: (s) => girl(s, p) };
for (const n of [0, 1]) ART['joint-' + n] = { w: 34, h: 82, k: 1.8, draw: (s) => joint(s, n) };
for (const id of BEAST_IDS) { const [w, h, d] = BEASTDRAW[id]; for (const p of id === 'gnat' ? ['a', 'b', 'tell', 'go', 'sit'] : ['a', 'tell', 'go', 'sit']) ART[`${id}-${p}`] = { w, h, k: 1.6, draw: (s) => d(s, p) }; }
for (const n in ICONS) ART['i-' + n] = icon(ICONS[n]);
export const GEARICON: Record<GearId, string> = { soles: 'i-soles', light: 'i-light', rings: 'i-rings', basket: 'i-basket' };

// ───────── Buttons and sheets, cut to size ─────────
const FACE: Record<string, [string, number]> = { main: [C.orange, 14], quiet: ['#2a6576', 14], gold: [C.gold, 14], round: ['#2a6576', 40], act: [C.orange, 99], act2: [C.teal, 99], card: ['#fdeccb', 12], on: [C.gold, 12], tag: [C.night, 12], sheet: ['#fbe6bd', 20], bar: [C.night, 14] };
export function plate(kind: string, w: number, h: number): Art {
  const [c, r0] = FACE[kind] ?? FACE.card, r = Math.min(r0, h / 2 - 2), flatOne = kind === 'tag' || kind === 'bar', big = w * h > 160000;
  return { w: w + 14, h: h + 18, k: big ? 1 : 1.8, draw: (s) => {
    const f = box(0, -2, w - 6, h - 6, r); if (flatOne) { s.fill(f, (x, y) => { const q = rgb(c), g = paper(x, y) * 0.5; return [q[0] + g, q[1] + g, q[2] + g, 0.9]; }); return; }
    flat(s, move(f, 4, 7), C.ink, kind === 'sheet' || kind === 'card' ? 0.55 : 1); ink(s, f, c, { line: 2.8, size: big ? 9 : 6, shade: kind === 'sheet' ? 0.22 : kind === 'card' ? 0.2 : 0.42, from: kind === 'sheet' ? 0.6 : 0.5, to: kind === 'sheet' || kind === 'card' ? '#e8a96a' : undefined }); if (!big && h > 50 && kind !== 'card') s.fill(both(ringed(grow(f, -5), 1.4), box(0, -h / 4, w, h / 2)), C.cream, 0.55);
  } };
}
