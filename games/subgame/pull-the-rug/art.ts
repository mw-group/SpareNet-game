// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// Manner: a sprayed poster from the days of the gramophone. Plain shapes, a soft spray of shade along one side of
// each, thin gold lines, fans and sunrays. Gold floors, red walls; the butler alone is black and white.
// Units are screen units, y DOWN, a metre of the room is 72.

import { both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, Pic, poly, rgb, ringed, type Fill, type Shape } from './brush';

/** Pictures from files, once they exist: name → file. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Pic) => void }
type P2 = [number, number];

export const C = { ink: '#1b1420', red: '#c42a31', deep: '#6e1422', gold: '#e3a83a', pale: '#f8dc96', cream: '#fff3da', sea: '#1f7f7c', skin: '#f3c39c', brown: '#8a4b2c' };
export const STYLE = {
  ink: C.ink, dim: '#1b1420cc', ring: '#fff3da', digits: false, least: 24, broad: 1.02,
  buttons: {
    main: { ink: C.cream, font: 'sign', lift: 2 }, quiet: { ink: C.pale, font: 'sign', lift: 2 }, gold: { ink: C.ink, font: 'sign', lift: 2 }, round: { ink: C.pale, font: 'sign', lift: 2 }, card: { ink: C.ink, font: 'sign' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};
export const METRE = 72;

// ───────── The spray can ─────────
const step = (a: number, b: number, v: number): number => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** One colour, lighter on the upper left, darker on the lower right, with the fine dots of a spray. */
const spray = (f: Shape, c: string, dark = 0.34, light = 0.2, way = 0.4): Fill => {
  const a = rgb(mix(c, '#fff2cf', light)), b = rgb(c), d = rgb(mix(c, '#2a0a24', dark)), [x0, y0, x1, y1] = f.box, w = x1 - x0 || 1, h = y1 - y0 || 1;
  return (x, y) => {
    const n = (noise(x * 2.7, y * 2.7) - 0.5) * 0.12, t = ((x - x0) / w) * way + ((y - y0) / h) * (1 - way) + n, q = t < 0.42 ? t / 0.42 : (t - 0.42) / 0.58, p = t < 0.42 ? a : b, r = t < 0.42 ? b : d, k = Math.max(0, Math.min(1, q));
    return [p[0] + (r[0] - p[0]) * k, p[1] + (r[1] - p[1]) * k, p[2] + (r[2] - p[2]) * k];
  };
};
const put = (s: Pic, f: Shape, c: string, dark?: number, light?: number, way?: number): Pic => s.fill(f, spray(f, c, dark, light, way));
const flat = (s: Pic, f: Shape, c: string, a = 1, inside?: Shape): Pic => s.fill(f, c, a, inside);
type Part = [Shape, string, number?];
/** Parts with one dark edge round all of them. */
const parts = (s: Pic, list: Part[], edge = 1.7): void => { s.fill(grow(join(list.map((a) => a[0])), edge), C.ink); for (const [f, c, d] of list) put(s, f, c, d); };
const deg = (a: number): P2 => [Math.cos((a * Math.PI) / 180), Math.sin((a * Math.PI) / 180)];
/** Half a sun: rays from a point, gold on something. */
const rays = (s: Pic, x: number, y: number, r0: number, r1: number, a0: number, a1: number, n: number, c: string, alpha: number, inside?: Shape): void => { for (let i = 0; i < n; i += 2) { const p = deg(a0 + ((a1 - a0) * i) / n), q = deg(a0 + ((a1 - a0) * (i + 1)) / n); flat(s, poly([[x + p[0] * r0, y + p[1] * r0], [x + p[0] * r1, y + p[1] * r1], [x + q[0] * r1, y + q[1] * r1], [x + q[0] * r0, y + q[1] * r0]]), c, alpha, inside); } };

// ───────── People ─────────
export interface Look { body: 'gown' | 'suit' | 'robe'; main: string; second: string; skin: string; hair: string; head: 'bob' | 'slick' | 'curls' | 'bald' | 'bun'; hat?: 'top' | 'feather' | 'cap' | 'bowler' | 'ribbon'; face?: 'beard' | 'lens' | 'lips'; wide?: number; tall?: number; hold?: 'pillow' }
export const LOOKS: Record<string, Look> = {
  'plain-0': { body: 'gown', main: '#d8343a', second: C.pale, skin: '#f6cba6', hair: '#3a2230', head: 'bob', hat: 'feather', face: 'lips' },
  'plain-1': { body: 'suit', main: '#3b5a9a', second: C.cream, skin: '#efba90', hair: '#7a4326', head: 'slick', hat: 'top', face: 'beard' },
  'plain-2': { body: 'gown', main: '#1f8f88', second: C.gold, skin: '#a8683f', hair: '#2a1a1c', head: 'bun', hat: 'ribbon', face: 'lips' },
  'plain-3': { body: 'suit', main: '#fff0d2', second: '#7d3f7a', skin: '#c98a5c', hair: '#2a1a1c', head: 'slick', face: 'lens' },
  large: { body: 'suit', main: '#7b3f86', second: '#f0b440', skin: '#f3b58c', hair: '#c2632c', head: 'bald', hat: 'bowler', face: 'beard', wide: 1.62, tall: 1.12 },
  hasty: { body: 'suit', main: '#f07a2c', second: C.cream, skin: '#f6cba6', hair: '#f3cf62', head: 'curls', wide: 0.84, tall: 0.94 },
  pillow: { body: 'gown', main: '#e58aa2', second: C.cream, skin: '#f0bd97', hair: '#e8e0e6', head: 'curls', hat: 'ribbon', face: 'lips', wide: 1.18, hold: 'pillow' },
  host: { body: 'robe', main: '#a51f3b', second: C.gold, skin: '#f0b48c', hair: '#f4efe6', head: 'bald', hat: 'cap', face: 'beard', wide: 1.4, tall: 1.12 },
  butler: { body: 'suit', main: '#231c2a', second: '#ffffff', skin: '#f6cfae', hair: '#1b1420', head: 'slick', tall: 1.06 },
};
export type Pose = 'a' | 'b' | 'k' | 's' | 'd' | 'h' | 'lay' | 'pull';
export const POSES: Pose[] = ['a', 'b', 'k', 's', 'd', 'h'];

const spiral = (x: number, y: number, r: number): Shape => { const p: P2[] = []; for (let i = 0; i <= 16; i++) { const q = deg(i * 52); p.push([x + (q[0] * r * i) / 16, y + (q[1] * r * i) / 16]); } return line(p, 0.8); };
type Mood = 'keen' | 'oh' | 'dizzy' | 'sleepy' | 'calm' | 'strain';
/** A head, its chin a little under 0, 0, looking to the right. `back` shows only hair. */
function head(s: Pic, L: Look, mood: Mood, at: (f: Shape) => Shape, back = false): void {
  const list: Part[] = [], skull = oval(0, -12, 13.5, 14.5);
  if (L.head === 'bob') list.push([join([oval(-3, -15, 17, 16), box(-10, -4, 13, 19, 6), box(12, -8, 6, 14, 3)], 4), L.hair]);
  if (L.head === 'bun') list.push([join([oval(-1, -15, 16, 15), circle(-14, -24, 8)], 3), L.hair]);
  if (L.head === 'curls') list.push([join([0, 1, 2, 3, 4, 5].map((i) => { const q = deg(150 + i * 42); return circle(-1 + q[0] * 13, -15 + q[1] * 13, 7); }), 2), L.hair]);
  if (L.head === 'slick') list.push([join([oval(-2, -16, 15, 13.5), box(-11, -8, 7, 12, 3)], 3), L.hair]);
  if (L.head === 'bald') list.push([join([circle(-13, -9, 5.5), circle(-11, -15, 5)], 2), L.hair]);
  if (!back) list.push([skull, L.skin, 0.22]);
  if (!back) list.push([circle(-9, -9, 3.4), L.skin, 0.3]);
  parts(s, list.map(([f, c, d]) => [at(f), c, d] as Part));
  if (back && L.head === 'bald') { put(s, at(skull), L.skin); put(s, at(both(oval(0, -11, 14.5, 14.5), box(0, -4, 40, 13))), L.hair); }
  if (back && L.head !== 'bald') put(s, at(oval(-1, -13, 14, 14)), L.hair);
  if (L.head === 'bob' && !back) put(s, at(both(oval(1, -21, 14, 8), box(0, -26, 40, 13))), L.hair);
  if ((L.head === 'slick' || L.head === 'bun') && !back) put(s, at(cut(both(oval(-1, -16, 15, 14), box(0, -26, 40, 13)), oval(8, -15, 10, 7))), L.hair);
  if (!back) {
    const ink = (f: Shape, c: string = C.ink): void => { flat(s, at(f), c); };
    if (mood === 'dizzy') { for (const x of [0, 8.8]) { ink(line([[x - 2.6, -16], [x + 2.6, -10.4]], 1.1)); ink(line([[x + 2.6, -16], [x - 2.6, -10.4]], 1.1)); } }
    else if (mood === 'sleepy') { ink(line(curve([[-4, -13], [-0.5, -11], [3, -13]], 4, false), 1)); ink(line(curve([[6, -13], [8.6, -11], [11, -13]], 4, false), 1)); }
    else { const big = mood === 'oh' ? 1.35 : 1; ink(oval(0, -13, 2.1 * big, 3 * big)); ink(oval(8.6, -13, 1.9 * big, 3 * big)); if (mood === 'strain') { ink(line([[-3, -19], [2, -17]], 0.9)); ink(line([[11, -19], [7, -17]], 0.9)); } if (mood === 'keen') { ink(line([[-3, -19], [2, -19.6]], 0.9)); ink(line([[6.6, -19.6], [11, -18.6]], 0.9)); } }
    if (L.face === 'lens') { flat(s, at(ringed(circle(8.6, -13, 5), 0.8)), C.gold); flat(s, at(line([[12, -9], [14, 2]], 0.6)), C.gold); }
    flat(s, at(oval(-4, -7, 3, 2)), '#e8674f', 0.5); flat(s, at(oval(11, -7, 2.4, 1.8)), '#e8674f', 0.5); put(s, at(oval(5, -9.4, 2.6, 2.2)), mix(L.skin, '#d2583e', 0.32));
    if (L.face === 'beard') put(s, at(join([oval(-1, -5.6, 6.5, 2.8), oval(9.6, -5.6, 5.4, 2.6)], 2)), L.hair === '#f4efe6' ? '#ffffff' : L.hair, 0.3);
    if (mood === 'oh' || mood === 'strain') ink(oval(4.6, -2, 2.6, 3), '#5a1426'); else if (mood === 'dizzy') ink(line(curve([[0, -2], [2.4, -3.6], [4.6, -1.6], [7, -3.2], [9, -2]], 4, false), 0.9)); else ink(line(curve([[0.6, -3.4], [4.6, -1], [8.6, -3.4]], 4, false), L.face === 'lips' ? 1.5 : 0.9), L.face === 'lips' ? '#b3182c' : C.ink);
  }
  if (L.hat === 'top') parts(s, [[at(box(-1, -38, 23, 24, 3)), '#2b2236'], [at(oval(0, -26.5, 20, 4)), '#2b2236']], 1.2), flat(s, at(box(-1, -30, 23, 4.4)), C.red);
  if (L.hat === 'bowler') parts(s, [[at(both(oval(0, -27, 14, 14), box(0, -36, 60, 20))), '#5a3426'], [at(oval(0, -26, 20, 3.8)), '#5a3426']], 1.2);
  if (L.hat === 'feather') { flat(s, at(line(curve([[-14, -20], [2, -25], [14, -19]], 5, false), 2.4)), C.gold); parts(s, [[at(line(curve([[6, -24], [2, -38], [-8, -46], [-15, -42]], 6, false), 5, 1.6)), C.pale, 0.2]], 1.2); }
  if (L.hat === 'ribbon') parts(s, [[at(poly([[-2, -28], [-14, -36], [-14, -22]], 2)), L.second], [at(poly([[2, -28], [13, -36], [13, -22]], 2)), L.second], [at(circle(0, -28.5, 3.4)), C.gold]], 1.2);
  if (L.hat === 'cap') { parts(s, [[at(poly(curve([[-15, -20], [-6, -34], [-24, -44], [-33, -30], [-28, -42], [-6, -42], [15, -20]], 5), 1)), '#f2ead8', 0.3], [at(circle(-32, -29, 5)), C.gold], [at(box(0, -21, 32, 7, 3.5)), '#ffffff']], 1.4); for (const x of [-20, -8]) flat(s, at(line([[x, -44], [x + 5, -34]], 1.6)), C.red, 0.8); }
}

/** Somebody, feet at y = 54, middle of the body at x = 0, turned to the right. */
export function person(s: Pic, L: Look, pose: Pose): void {
  const w = L.wide ?? 1, tall = L.tall ?? 1, gown = L.body === 'gown', robe = L.body === 'robe', back = pose === 'k', glove = L.body === 'suit' && L.main === '#231c2a', hand = glove ? '#ffffff' : L.skin, shoe = gown ? C.gold : robe ? '#d6a24a' : '#1b1420';
  // On the seat of his trousers and off he goes
  const lie = pose === 's', sit = pose === 'd', turn = lie ? -52 : pose === 'pull' ? -20 : pose === 'lay' ? 30 : pose === 'a' ? 5 : pose === 'b' ? 8 : 0;
  const hip: P2 = lie ? [-6, 32] : sit ? [0, 40] : [0, 54 - 34 * tall], T = (f: Shape): Shape => move(f, hip[0], hip[1], turn);
  const leg = (x0: number, k: P2, f: P2, c: string): Part[] => [[line([[hip[0] + x0, hip[1]], k, f], 5.4 * Math.sqrt(w)), c], [join([oval(f[0] + 4, f[1] + 1, 8.4, 4.4), circle(f[0] - 1, f[1] - 1, 4.4)], 2), shoe]];
  const legs: Part[] = [], cloth = gown ? L.skin : robe ? '#efe2c4' : L.main === '#fff0d2' ? '#2b2236' : mix(L.main, C.ink, 0.35);
  if (lie) legs.push(...leg(-2, [18, 24], [36, 6], cloth), ...leg(3, [22, 34], [42, 24], cloth));
  else if (sit) legs.push(...leg(-6, [-16, 48], [-34, 50], cloth), ...leg(6, [18, 48], [34, 50], cloth));
  else if (pose === 'a') legs.push(...leg(-5 * w, [-10 * w, 38], [-17 * w, 47], cloth), ...leg(5 * w, [13 * w, 36], [13 * w, 49], cloth));
  else if (pose === 'b') legs.push(...leg(5 * w, [2, 38], [-6 * w, 49], cloth), ...leg(-5 * w, [2, 36], [6 * w, 45], cloth));
  else if (pose === 'pull') legs.push(...leg(-4, [6, 40], [2, 50], cloth), ...leg(4, [22, 36], [25, 50], cloth));
  else legs.push(...leg(-6 * w, [-7 * w, 40], [-9 * w, 50], cloth), ...leg(6 * w, [7 * w, 40], [7 * w, 50], cloth));
  parts(s, legs);
  // Clothes: from the hip up to the shoulders at -34
  const up = -32 * tall, arm = (pts: P2[], far = false): void => { const f = T(line(pts, 4.8 * Math.sqrt(w), 4)), e = pts[pts.length - 1]; parts(s, [[f, far ? mix(gown ? L.skin : L.main, C.ink, 0.25) : gown ? L.skin : L.main], [T(circle(e[0], e[1], 4.8)), hand, 0.2]], 1.4); };
  const reach: Record<Pose, [P2[], P2[]]> = {
    a: [[[6 * w, up + 7], [18 * w, up + 14], [31 * w, up + 7]], [[-6 * w, up + 7], [6 * w, up + 18], [27 * w, up + 16]]],
    b: [[[6 * w, up + 7], [20 * w, up + 10], [32 * w, up + 1]], [[-6 * w, up + 7], [8 * w, up + 16], [29 * w, up + 11]]],
    k: [[[10 * w, up + 7], [22 * w, up + 2], [26 * w, up - 12]], [[-10 * w, up + 7], [-22 * w, up + 2], [-26 * w, up - 12]]],
    s: [[[8 * w, up + 9], [24 * w, up + 8], [38 * w, up - 2]], [[-8 * w, up + 7], [-22 * w, up - 2], [-32 * w, up - 14]]],
    d: [[[10 * w, up + 8], [20 * w, up + 18], [24 * w, 2]], [[-10 * w, up + 8], [-20 * w, up + 18], [-24 * w, 2]]],
    h: [[[9 * w, up + 7], [19 * w, up + 17], [8, up - 1]], [[-9 * w, up + 7], [-17 * w, up + 18], [-15 * w, up + 32]]],
    lay: [[[6, up + 7], [18, up + 16], [20, up + 34]], [[-4, up + 7], [10, up + 20], [12, up + 38]]],
    pull: [[[6, up + 8], [20, up + 13], [32, up + 24]], [[-4, up + 8], [12, up + 17], [30, up + 29]]],
  };
  const [near, far] = reach[pose]; if (!back) arm(far, true);
  const shell: Part[] = [];
  if (gown) shell.push([T(join([poly([[-9 * w, up + 4], [9 * w, up + 4], [11 * w, up + 18], [-11 * w, up + 18]], 3), poly([[-10 * w, up + 16], [10 * w, up + 16], [sit ? 24 * w : 20 * w, lie || sit ? 8 : 16], [sit ? -24 * w : -20 * w, lie || sit ? 8 : 16]], 3)], 3)), L.main]);
  else if (robe) shell.push([T(join([poly([[-12 * w, up + 5], [12 * w, up + 5], [16 * w, sit || lie ? 6 : 20], [-16 * w, sit || lie ? 6 : 20]], 5)], 0)), L.main]);
  else { if (glove && !sit && !lie) shell.push([T(poly([[-11, -4], [-4, -4], [-9, 17], [-15, 14]], 1)), L.main]); shell.push([T(w > 1.3 ? oval(0, up / 2 + 1, 15 * w, -up / 2 + 5) : poly([[-11 * w, up + 5], [11 * w, up + 5], [9.5 * w, 2], [-9.5 * w, 2]], 4)), L.main]); }
  parts(s, shell);
  const body = shell[shell.length - 1][0];
  if (!back) {
    if (gown) { flat(s, T(line(curve([[-12 * w, up + 18], [0, up + 21], [12 * w, up + 18]], 4, false), 1.8)), L.second); for (let i = -2; i <= 2; i++) flat(s, T(line([[i * 4 * w, up + 23], [i * 7.6 * w, 13]], 0.8)), L.second, 0.75, body); flat(s, T(poly([[-5, up + 1], [5, up + 1], [0, up + 10]], 1)), L.skin); for (let i = -3; i <= 3; i++) flat(s, T(circle(i * 2.6, up + 6 + (9 - i * i) * 0.45, 1.3)), C.cream); }
    else if (robe) { flat(s, T(poly([[-6, up], [8, up], [3, up + 24]], 1)), L.second); flat(s, T(line([[-14 * w, up + 24], [14 * w, up + 24]], 2.2)), L.second); flat(s, T(line([[3, up + 24], [6, up + 40]], 1.8)), L.second); flat(s, T(line([[3, up + 24], [-1, up + 38]], 1.8)), L.second); for (const [x, y] of [[-12, up + 14], [13, up + 14], [-15, up + 34], [14, up + 36]]) flat(s, T(circle(x, y, 2.4)), C.gold, 0.9, body); }
    else { const v = w > 1.3 ? 1.5 : 1; flat(s, T(poly([[-1 * v, up + 2], [9 * v, up + 2], [5 * v, up + 24 * (v > 1 ? 1.2 : 1)]], 1)), L.second === '#7d3f7a' ? C.cream : w > 1.3 ? C.cream : L.second); if (w > 1.3) { put(s, T(poly([[-3, up + 14], [17, up + 14], [13, -4], [0, -4]], 3)), L.second); for (const y of [up + 18, up + 25]) flat(s, T(circle(7, y, 1.5)), C.ink); } flat(s, T(join([poly([[4, up + 5], [-2, up + 1.6], [-2, up + 8.4]], 0.6), poly([[4, up + 5], [10, up + 1.6], [10, up + 8.4]], 0.6)])), glove ? '#231c2a' : L.second === '#7d3f7a' ? '#7d3f7a' : C.red); }
  } else flat(s, T(line([[0, up + 8], [0, 4]], 0.8)), C.ink, 0.35, body);
  const mood: Mood = lie ? 'oh' : sit ? 'dizzy' : pose === 'h' ? 'sleepy' : glove ? (pose === 'pull' || pose === 'lay' ? 'strain' : 'calm') : 'keen', nod = pose === 'd' ? 14 : pose === 'h' ? 10 : 0;
  const c = Math.cos((turn * Math.PI) / 180), n = Math.sin((turn * Math.PI) / 180), nx = hip[0] - n * (up + 2), ny = hip[1] + c * (up + 2);
  if (back) { arm(near); arm(far); }
  const size = Math.sqrt(w) * (glove ? 1 : 1), hatless = sit || pose === 'h', at = (f: Shape): Shape => { const m = move(f, nx + (back ? 0 : 1), ny - 1, turn * 0.55 + nod); return size === 1 ? m : scaled(m, nx, ny, 0.5 + 0.5 * size); };
  head(s, hatless && (L.hat === 'top' || L.hat === 'bowler') ? { ...L, hat: undefined } : L, mood, at, back);
  if (hatless && (L.hat === 'top' || L.hat === 'bowler')) { const hx = pose === 'h' ? -15 * w : -36, hy = pose === 'h' ? 34 - 32 * tall + 20 : 42; parts(s, [[box(hx, hy, 20, 16, 3), L.hat === 'top' ? '#2b2236' : '#5a3426'], [oval(hx, hy + 9, 17, 3.6), L.hat === 'top' ? '#2b2236' : '#5a3426']], 1.2); }
  if (L.hold && !back) { const q = T(box(lie ? 6 : 12, up + 24, 30, 28, 9)); parts(s, [[q, '#f0b440']], 1.8); flat(s, T(ringed(box(lie ? 6 : 12, up + 24, 22, 20, 6), 0.8)), C.red); flat(s, T(circle(lie ? 6 : 12, up + 24, 3)), C.red); for (const [x, y] of [[-3, 10], [27, 10], [-3, 38], [27, 38]]) flat(s, T(circle(x + (lie ? -6 : 0), up + y, 3)), C.red); }
  if (!back) arm(near);
}
const scaled = (f: Shape, x: number, y: number, k: number): Shape => ({ d: (a, b) => f.d(x + (a - x) / k, y + (b - y) / k) * k, box: [x + (f.box[0] - x) * k, y + (f.box[1] - y) * k, x + (f.box[2] - x) * k, y + (f.box[3] - y) * k] });
const tray = (s: Pic, x: number, y: number): void => { parts(s, [[oval(x, y, 15, 4), C.gold, 0.2]], 1.2); for (const i of [-7, 0, 7]) { flat(s, poly([[x + i - 3.4, y - 14], [x + i + 3.4, y - 14], [x + i, y - 6]], 0.6), '#fff8e6', 0.95); flat(s, line([[x + i, y - 6], [x + i, y - 2]], 0.7), '#fff8e6'); flat(s, poly([[x + i - 2.4, y - 11.6], [x + i + 2.4, y - 11.6], [x + i, y - 7]], 0.3), C.gold); } };

/** The host on his chair with wheels. */
const chair = (s: Pic, pose: 'a' | 's' | 'd'): void => {
  const t = pose === 's' ? -14 : 0, M = (f: Shape): Shape => move(f, 0, 0, t);
  parts(s, [[circle(-24, 50, 6), C.gold], [circle(26, 50, 6), C.gold], [M(join([box(-24, 4, 22, 78, 10), box(-20, -34, 26, 20, 9)], 4)), '#1f7f7c'], [M(box(4, 30, 66, 24, 9)), '#1f7f7c']], 1.8);
  for (const [x, y] of [[-26, -30], [-26, -12], [-26, 8]]) flat(s, M(circle(x, y, 2)), C.gold); flat(s, M(line([[-28, 41], [36, 41]], 1.6)), C.gold);
  const L = LOOKS['host'], A = (f: Shape): Shape => move(f, 2, 22, t);
  parts(s, [[A(line([[4, 6], [30, 4], [34, 24]], 7)), '#efe2c4'], [A(oval(38, 26, 10, 5)), '#d6a24a'], [A(poly([[-14, -34], [14, -34], [20, 10], [-16, 10]], 5)), L.main]]);
  flat(s, A(poly([[-5, -38], [9, -38], [4, -14]], 1)), C.gold); flat(s, A(line([[-16, -10], [18, -10]], 2.2)), C.gold);
  head(s, L, pose === 's' ? 'oh' : pose === 'd' ? 'dizzy' : 'keen', (f) => scaled(move(f, 3, -14, t), 3, -14, 1.1));
  parts(s, [[A(line(pose === 's' ? [[8, -26], [26, -38], [30, -56]] : [[8, -26], [24, -18], [40, pose === 'd' ? 0 : -26]], 6)), L.main], [A(circle(pose === 's' ? 30 : 40, pose === 's' ? -58 : pose === 'd' ? 0 : -26, 5.4)), L.skin]], 1.4);
  parts(s, [[M(box(6, 20, 40, 10, 5)), '#2a928e']], 1.4);
};

// ───────── Rugs: seen from above, long side along x ─────────
type RugLook = { long: number; wide: number; base: string; edge: string; draw: (s: Pic, w: number, h: number) => void };
const fan = (s: Pic, x: number, y: number, r: number, a: number, cols: string[], inside?: Shape): void => cols.forEach((c, i) => { const f = both(circle(x, y, r * (1 - i / cols.length)), move(box(0, -r, r * 4, r * 2), x, y, a)); flat(s, f, c, 1, inside); });
const RUGART: Record<string, RugLook> = {
  mat: { long: 2, wide: 1.5, base: '#f7e7c4', edge: C.ink, draw: (s, w, h) => { const f = box(0, 0, w - 18, h - 18); for (let i = -5; i <= 5; i++) flat(s, move(box(0, 0, 7, h * 2), i * 18, 0, 28), C.ink, 1, f); flat(s, circle(0, 0, 26), '#f7e7c4'); flat(s, circle(0, 0, 21), C.red); flat(s, circle(0, 0, 9), '#f7e7c4'); } },
  runner: { long: 6, wide: 1.2, base: '#d3242f', edge: C.pale, draw: (s, w, h) => { const f = box(0, 0, w - 16, h - 20); for (let x = -w / 2 + 30; x < w / 2; x += 36) { flat(s, line([[x - 14, -h / 2], [x + 8, 0], [x - 14, h / 2]], 4), C.pale, 1, f); flat(s, circle(x + 20, 0, 3.6), C.ink, 1, f); } } },
  square: { long: 3, wide: 3, base: '#157a78', edge: C.pale, draw: (s, w, h) => { const f = box(0, 0, w - 24, h - 24); rays(s, 0, 0, 34, 170, 0, 360, 32, C.pale, 0.9, f); flat(s, circle(0, 0, 60), '#157a78'); flat(s, ringed(circle(0, 0, 52), 2.4), C.pale); flat(s, circle(0, 0, 40), C.red); flat(s, circle(0, 0, 14), C.pale); for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) [C.red, C.pale, C.ink].forEach((c, i) => flat(s, circle(x * (w / 2 - 13), y * (h / 2 - 13), 44 - i * 15), c, 1, f)); } },
  long: { long: 4.5, wide: 2, base: '#fbeccb', edge: C.red, draw: (s, w, h) => { const f = box(0, 0, w - 22, h - 22); for (let i = -2; i <= 2; i++) { const x = i * 62; flat(s, poly([[x - 31, 0], [x, -h / 2 + 16], [x + 31, 0], [x, h / 2 - 16]]), i % 2 ? '#157a78' : C.red, 1, f); flat(s, poly([[x - 17, 0], [x, -26], [x + 17, 0], [x, 26]]), C.pale, 1, f); flat(s, circle(x, 0, 6), C.ink); } } },
  big: { long: 5, wide: 3.5, base: '#2a1c34', edge: C.pale, draw: (s, w, h) => { const f = box(0, 0, w - 26, h - 26); for (let r = 0; r < 5; r++) for (let c = -1; c < 6; c++) fan(s, -w / 2 + 36 + c * 72 + (r % 2 ? 36 : 0), -h / 2 + 62 + r * 50, 46, 0, [C.pale, '#2a1c34', C.red, '#2a1c34', C.pale], f); } },
};
const STRIPS = 0.5;
export const rugStrips = (id: string): number => Math.round(RUGART[id].long / STRIPS);
const rugWhole = (s: Pic, id: string, dx = 0): void => {
  const r = RUGART[id], w = r.long * METRE, h = r.wide * METRE, M = (f: Shape): Shape => move(f, dx, 0);
  s.shadow(M(box(0, 0, w, h)), 0, 4, 6, 0.4);
  // Fringes stick out at the short ends.
  for (let y = -h / 2 + 4; y < h / 2; y += 7) for (const q of [-1, 1]) flat(s, M(line([[q * (w / 2 - 2), y], [q * (w / 2 + 7), y + ((y * 13) % 3) - 1]], 1.5)), C.pale);
  flat(s, M(box(0, 0, w, h, 2)), r.edge); flat(s, M(box(0, 0, w - 8, h - 8)), r.base); flat(s, M(ringed(box(0, 0, w - 15, h - 15), 1.1)), r.edge);
  const t = new Pic(w, h, s.k); r.draw(t, w, h);
  const W0 = t.width, H0 = t.height, ox = Math.round((dx - w / 2 + s.w / 2) * s.k), oy = Math.round((s.h / 2 - h / 2) * s.k);
  for (let j = 0; j < H0; j++) for (let i = 0; i < W0; i++) { const X = i + ox, Y = j + oy; if (X < 0 || Y < 0 || X >= s.width || Y >= s.height) continue; const a = (j * W0 + i) * 4, v = t.px[a + 3]; if (v > 0) s.put((Y * s.width + X) * 4, t.px[a] / v, t.px[a + 1] / v, t.px[a + 2] / v, v); }
  // Woven: fine ribs and a sheen.
  const f = M(box(0, 0, w, h, 2)); s.fill(f, (x, y) => { const k = Math.floor((x + 900) / 2.2) % 2 ? 0.05 : 0; return [20, 8, 24, k + noise(x * 0.5, y * 0.5) * 0.07]; });
};
const rugs: Record<string, Art> = {};
for (const id of Object.keys(RUGART)) {
  const r = RUGART[id], n = rugStrips(id), sw = STRIPS * METRE;
  rugs['rug-' + id] = { w: r.long * METRE + 20, h: r.wide * METRE + 20, k: 1.5, draw: (s) => rugWhole(s, id) };
  // The same in strips, so that it can be rolled out and bunched up. The ends carry the fringe.
  for (let i = 0; i < n; i++) rugs[`rug-${id}-${i}`] = { w: sw + 20, h: r.wide * METRE + 20, k: 1.5, draw: (s) => { rugWhole(s, id, r.long * METRE / 2 - (i + 0.5) * sw); const px = s.px, e = 10 * s.k; for (let y = 0; y < s.height; y++) for (let x = 0; x < s.width; x++) if ((i > 0 && x < e - 0.5) || (i < n - 1 && x >= s.width - e + 0.5)) px.fill(0, (y * s.width + x) * 4, (y * s.width + x) * 4 + 4); } };
  rugs['roll-' + id] = { w: 34, h: r.wide * METRE + 12, k: 1.6, draw: (s) => { const h = r.wide * METRE, f = box(0, 0, 22, h, 4); s.shadow(f, 2, 5, 6, 0.5); flat(s, f, r.base); for (const y of [-h / 2 + 4, h / 2 - 4]) flat(s, box(0, y, 22, 6, 2), r.edge); s.fill(f, (x) => { const t = (x + 11) / 22; return t < 0.35 ? [255, 246, 220, 0.4 * (1 - t / 0.35)] : [25, 10, 30, (t - 0.35) * 0.75]; }); } };
  rugs['card-' + id] = { w: 120, h: 76, k: 2, draw: (s) => { const t = new Pic(r.long * METRE + 20, r.wide * METRE + 20, 1.5); rugWhole(t, id); const z = Math.min(116 / t.w, 70 / t.h), K = s.k; for (let y = 0; y < s.height; y++) for (let x = 0; x < s.width; x++) { const u = Math.floor(((x + 0.5) / K - 60) / z * t.k + t.width / 2), v = Math.floor(((y + 0.5) / K - 38) / z * t.k + t.height / 2); if (u < 1 || v < 1 || u >= t.width - 1 || v >= t.height - 1) continue; let q = [0, 0, 0, 0]; for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const i = ((v + b) * t.width + u + a) * 4; q = q.map((o, c) => o + t.px[i + c] / 4); } if (q[3] > 0.01) s.put((y * s.width + x) * 4, q[0] / q[3], q[1] / q[3], q[2] / q[3], q[3]); } } };
}

// ───────── Rooms ─────────
const FLOORS: [string, string, string][] = [['#e2a743', '#c98a2c', C.pale], ['#d99a45', '#c07f30', '#f6d58d'], ['#e8b455', '#cf9335', C.cream], ['#efd7a2', '#d9b673', '#c42a31'], ['#dba14b', '#bf7f33', C.pale], ['#e7b2a0', '#cf8d7c', C.cream], ['#edbd58', '#d59a37', '#ffffff'], ['#dfa548', '#c6872e', '#fbe3a6'], ['#e9d3a8', '#c9a56a', '#1f7f7c'], ['#e6aa3c', '#c8842a', '#fff3da'], ['#c98f3e', '#a86d2a', C.pale], ['#e3a83a', '#c98a2c', C.cream]];
const floor = (i: number): Art => ({ w: 864, h: 648, k: 1, draw: (s) => {
  const [a, b, g] = FLOORS[i], f = box(0, 0, 864, 648), A = rgb(a), B = rgb(b), kind = i % 6;
  s.fill(f, (x, y) => {
    let m = 0;
    if (kind === 0) { const u = Math.floor((x + 900) / 36), v = ((y + 900 + (u % 2 ? 1 : -1) * ((x + 900) % 36) * 0.9) / 30) % 2; m = v < 1 ? 0.28 : 0.75; }
    else if (kind === 1) { const u = Math.floor((y + 900) / 27), v = Math.floor((x + 900 + u * 61) / 144); m = 0.2 + ((u * 7 + v * 3) % 5) * 0.16; }
    else if (kind === 2) { const u = Math.floor((x + 936) / 72), v = Math.floor((y + 936) / 72); m = (u + v) % 2 ? 0.75 : 0.15; }
    else if (kind === 3) { const u = Math.floor((x + 912) / 48), v = Math.floor((y + 912) / 48); m = (u + v) % 2 ? 0.6 : 0.05; }
    else if (kind === 4) { const p = Math.abs(((x + 900) % 96) - 48) + Math.abs(((y + 900) % 96) - 48); m = p < 34 ? 0.7 : p > 62 ? 0.7 : 0.2; }
    else { const r = Math.hypot(x, y); m = Math.floor(r / 54) % 2 ? 0.62 : 0.2; }
    const n = (noise(x * 0.05, y * 0.4) - 0.5) * 0.25 + (noise(x * 2.3, y * 2.3) - 0.5) * 0.08, t = Math.max(0, Math.min(1, m + n)), edge = 1 - 0.34 * step(170, 500, Math.hypot(x, y * 1.25));
    return [(A[0] + (B[0] - A[0]) * t) * edge, (A[1] + (B[1] - A[1]) * t) * edge, (A[2] + (B[2] - A[2]) * t) * edge];
  });
  // Brass laid into the wood
  const frame = box(0, 0, 828, 612); flat(s, ringed(frame, 1.6), g, 0.8); flat(s, ringed(box(0, 0, 812, 596), 0.8), g, 0.6);
  if (kind === 0 || kind === 4) for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as P2[]) for (const r of [50, 76, 102]) flat(s, both(ringed(circle(x * 414, y * 306, r), 1.2), frame), g, 0.7);
  if (kind === 1) for (const y of [-190, 190]) flat(s, line([[-400, y], [400, y]], 1.4), g, 0.6);
  if (kind === 2 || kind === 5) { rays(s, 0, 0, 62, 118, 0, 360, 48, g, 0.55); flat(s, ringed(circle(0, 0, 58), 1.6), g, 0.8); flat(s, ringed(circle(0, 0, 122), 1.6), g, 0.8); }
  s.shadow(box(0, -334, 900, 20), 0, 6, 26, 0.55); s.shadow(box(-440, 0, 16, 700), 4, 0, 18, 0.35);
} });
/** The wall behind, seen from the front: 864 wide, foot at the lower edge. */
const wall = (i: number): Art => ({ w: 864, h: 72, k: 1.5, draw: (s) => {
  const base = [C.red, '#a9232f', '#b8283a', '#1f7f7c', '#b52a2f', '#8b2f63', '#c42a31', '#9c2230', '#2b6f8a', '#a81e2c', '#7d1a2b', C.red][i], f = box(0, 0, 864, 72);
  put(s, f, base, 0.45, 0.06, 0.05); for (let x = -414; x <= 414; x += 36) { flat(s, line([[x, -36], [x, 22]], 0.7), C.gold, 0.45); fan(s, x + 18, 20, 15, 0, [mix(base, C.gold, 0.45), mix(base, C.ink, 0.12), mix(base, C.gold, 0.3)], f); }
  flat(s, box(0, 27, 864, 18), C.ink); flat(s, box(0, 18.4, 864, 2.4), C.gold); flat(s, box(0, 34, 864, 2), C.gold, 0.7); flat(s, box(0, -34, 864, 4), C.gold);
  const at = [[-300, 0], [-170, 1], [170, 1], [300, 0]]; for (const [x, k] of at) { if ((x === -170 || x === 170) && i % 3 === 1) continue;
    if (k === (i % 2)) { parts(s, [[box(x, -8, 62, 40, 2), C.gold, 0.4]], 1.4); put(s, box(x, -8, 52, 30), ['#2b6f8a', '#e8b455', '#1f7f7c', '#e58aa2'][(i + (x > 0 ? 1 : 0)) % 4]); if (i % 4 < 2) { flat(s, both(circle(x + 8, 0, 13), box(x, -8, 52, 30)), C.pale); flat(s, both(poly([[x - 30, 8], [x - 10, -10], [x + 12, 8]]), box(x, -8, 52, 30)), C.ink, 0.8); } else { flat(s, both(oval(x, 9, 15, 13), box(x, -8, 52, 30)), C.ink); flat(s, circle(x, -9, 7), '#f3c39c'); } }
    else { flat(s, circle(x, -10, 22), C.pale, 0.16); flat(s, circle(x, -10, 14), C.pale, 0.25); parts(s, [[poly([[x - 12, -18], [x + 12, -18], [x + 5, 2], [x - 5, 2]], 1), C.pale, 0.15], [box(x, 6, 8, 9, 2), C.gold]], 1.2); } }
} });
const doorArt = (k: 'T' | 'L' | 'B'): Art => k === 'T' ? { w: 110, h: 86, k: 2, draw: (s) => { parts(s, [[join([box(0, 8, 92, 72), both(circle(0, -14, 46), box(0, -34, 100, 40))]), C.gold, 0.35]]); flat(s, join([box(0, 12, 76, 64), both(circle(0, -14, 38), box(0, -30, 90, 34))]), '#2a1226'); rays(s, 0, -16, 10, 36, 180, 360, 9, C.gold, 0.9); flat(s, box(0, 27, 70, 34), '#4a1a30'); flat(s, box(0, 40, 76, 6), C.pale, 0.5); } }
  : k === 'L' ? { w: 44, h: 132, k: 2, draw: (s) => { parts(s, [[box(-6, 0, 28, 124, 3), C.gold, 0.35]]); flat(s, box(-8, 4, 20, 104, 2), '#2a1226'); flat(s, poly([[2, -48], [16, -40], [16, 56], [2, 56]], 1), '#f8dc96', 0.28); } }
    : { w: 132, h: 40, k: 2, draw: (s) => { parts(s, [[box(0, 6, 124, 26, 3), C.gold, 0.35]]); flat(s, box(0, 8, 104, 18, 2), '#2a1226'); flat(s, poly([[-50, -4], [50, -4], [40, -16], [-40, -16]], 1), '#f8dc96', 0.28); } };

const icon = (f: (s: Pic) => void): Art => ({ w: 72, h: 72, k: 2.4, draw: f });
const glass = (s: Pic, x: number, y: number, k: number, full = true): void => { const M = (f: Shape): Shape => scaled(move(f, x, y), x, y, k); parts(s, [[M(poly([[-11, -20], [11, -20], [2, 2], [-2, 2]], 1.5)), full ? '#fff6e0' : '#6a5866', 0.1], [M(box(0, 9, 3, 14)), full ? '#fff6e0' : '#6a5866', 0.1], [M(oval(0, 17, 9, 2.6)), full ? '#fff6e0' : '#6a5866', 0.1]], 1.4); if (full) { put(s, M(poly([[-8.6, -14], [8.6, -14], [1, 0], [-1, 0]], 1)), C.gold); for (const [a, b] of [[-3, -9], [3, -11], [0, -5]]) flat(s, M(circle(a, b, 1.2)), C.cream); } };
/** A star of n points, worked out for one half of one point. */
const spiky = (n: number, r0: number, r1: number, x: number, y: number): Shape => {
  const w = Math.PI / n, bx = r0 * Math.sin(w), by = r0 * Math.cos(w), l = Math.hypot(bx, by - r1), nx = (r1 - by) / l, ny = bx / l;
  return { d: (a, b) => { const r = Math.hypot(a - x, b - y); let t = Math.abs(Math.atan2(a - x, y - b)) % (2 * w); if (t > w) t = 2 * w - t; return r * Math.sin(t) * nx + (r * Math.cos(t) - r1) * ny; }, box: [x - r1, y - r1, x + r1, y + r1] };
};
const burst = (s: Pic, n: number, r0: number, r1: number, c: string, x = 0, y = 0): void => parts(s, [[spiky(n, r0, r1, x, y), c]], 1.4);

export const ART: Record<string, Art> = {
  ...rugs,
  // The house at night, behind the front page and the map
  back: { w: 1280, h: 720, k: 1, draw: (s) => { const f = box(0, 0, 1280, 720), a = rgb('#8f1a2a'), b = rgb('#3a0d1f'); s.fill(f, (x, y) => { const t = Math.min(1, Math.hypot(x * 0.7, y + 330) / 760) + (noise(x * 1.9, y * 1.9) - 0.5) * 0.05; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }); rays(s, 0, 380, 120, 1100, 180, 360, 34, C.gold, 0.13); for (const r of [128, 140]) flat(s, ringed(circle(0, 380, r), 2), C.gold, 0.6); for (const x of [-1, 1]) { for (let i = 0; i < 5; i++) flat(s, line([[x * (632 - i * 9), -360], [x * (632 - i * 9), 360]], 0.9), C.gold, 0.5 - i * 0.08); } } },
  side: { w: 216, h: 720, k: 1, draw: (s) => { const f = box(0, 0, 216, 720); put(s, f, '#5b1222', 0.5, 0.05, 0.1); rays(s, 0, 380, 60, 900, 230, 310, 17, C.gold, 0.1, f); flat(s, box(106, 0, 3, 720), C.gold, 0.8); flat(s, box(100, 0, 1.4, 720), C.gold, 0.5); } },
  ...Object.fromEntries(FLOORS.map((_, i) => ['floor-' + i, floor(i)])), ...Object.fromEntries(FLOORS.map((_, i) => ['wall-' + i, wall(i)])),
  'door-T': doorArt('T'), 'door-L': doorArt('L'), 'door-B': doorArt('B'),
  post: { w: 64, h: 128, k: 2, draw: (s) => { s.shadow(oval(4, 52, 26, 10), 2, 3, 7, 0.5); parts(s, [[join([oval(0, 50, 25, 9), box(0, 44, 50, 10)]), C.gold], [box(0, -2, 34, 88, 2), '#fdf0d6', 0.45], [join([oval(0, -50, 26, 9), box(0, -44, 52, 10)]), C.gold]]); for (const x of [-10, -3, 4, 11]) flat(s, line([[x, -34], [x, 36]], 0.9), '#a4603f', 0.5); flat(s, oval(0, -52, 17, 5), C.pale); } },
  shade: { w: 80, h: 36, k: 1.5, draw: (s) => { s.shadow(oval(0, 0, 26, 8), 0, 0, 9, 0.6); } },
  halo: { w: 110, h: 60, k: 1.6, draw: (s) => { const f = oval(0, 0, 44, 21); s.fill(f, (_, __, d) => [255, 250, 225, 0.5 * step(-20, 0, d) + 0.12]); flat(s, ringed(f, 2.4), '#ffffff'); flat(s, ringed(oval(0, 0, 49, 25), 0.9), C.ink, 0.7); } },
  grip: { w: 110, h: 60, k: 1.6, draw: (s) => { flat(s, ringed(oval(0, 0, 47, 23), 3), '#ff4a3a'); } },
  way: { w: 72, h: 80, k: 1.6, draw: (s) => { flat(s, poly([[-24, -30], [2, -30], [26, 0], [2, 30], [-24, 30], [0, 0]], 1), C.ink, 0.85); flat(s, poly([[-18, -26], [0, -26], [21, 0], [0, 26], [-18, 26], [5, 0]], 0), '#ffffff'); } },
  streak: { w: 90, h: 34, k: 1.5, draw: (s) => { for (const y of [-9, 9]) s.fill(line([[-42, y], [40, y]], 2.4), (x) => [255, 248, 222, 0.75 * step(-44, 36, x)]); } },
  bang: { w: 90, h: 90, k: 1.8, draw: (s) => { burst(s, 9, 20, 40, C.pale); burst(s, 9, 10, 24, C.red); } },
  star: { w: 26, h: 26, k: 2.4, draw: (s) => { burst(s, 5, 4.6, 11, C.pale); } },
  zzz: { w: 40, h: 40, k: 2, draw: (s) => { const z = (x: number, y: number, r: number): void => { const p = line([[x - r, y - r], [x + r, y - r], [x - r, y + r], [x + r, y + r]], 1.8); s.fill(grow(p, 1.6), C.ink); flat(s, p, C.cream); }; z(-7, 6, 7); z(9, -8, 5); } },
  hand: { w: 90, h: 110, k: 2, draw: (s) => { parts(s, [[join([line([[-6, -40], [-4, 6]], 8), line([[6, -8], [8, 10]], 8), line([[19, -4], [20, 12]], 7.6), line([[-22, 8], [-10, 22]], 7.6), box(4, 20, 40, 34, 14)], 3), '#ffffff', 0.18], [box(4, 45, 42, 16, 5), '#231c2a']], 2.2); flat(s, circle(-5, 45, 2.4), C.gold); } },
  bell: icon((s) => { parts(s, [[join([poly(curve([[-20, 14], [-13, 4], [-11, -12], [0, -22], [11, -12], [13, 4], [20, 14]], 5), 2)], 0), '#e9e4ee', 0.45], [circle(0, 21, 5), '#cfc6d6'], [circle(0, -25, 4), '#e9e4ee']]); flat(s, line([[-17, 11], [17, 11]], 1.4), C.ink, 0.4); }),
  'bell-off': icon((s) => { flat(s, join([poly(curve([[-20, 14], [-13, 4], [-11, -12], [0, -22], [11, -12], [13, 4], [20, 14]], 5), 2), circle(0, 21, 5), circle(0, -25, 4)]), C.ink, 0.32); }),
  glass: { w: 40, h: 52, k: 2.4, draw: (s) => glass(s, 0, 2, 1.1) }, 'glass-off': { w: 40, h: 52, k: 2.4, draw: (s) => { s.fill(join([poly([[-11, -20], [11, -20], [2, 2], [-2, 2]], 1.5), box(0, 9, 3, 14), oval(0, 17, 9, 2.6)]), C.pale, 0.22); } },
  clock: { w: 156, h: 156, k: 2, draw: (s) => { s.shadow(circle(0, 0, 68), 0, 5, 8, 0.6); burst(s, 24, 64, 75, C.gold); parts(s, [[circle(0, 0, 62), C.cream, 0.12]], 2); for (let i = 0; i < 12; i++) { const q = deg(i * 30), l = i % 3 ? 7 : 12; flat(s, line([[q[0] * 55, q[1] * 55], [q[0] * (55 - l), q[1] * (55 - l)]], i % 3 ? 1.4 : 2.6), C.ink); } flat(s, both(circle(0, 0, 44), poly([[0, 0], [-26, -60], [0, -60]])), C.red, 0.85); } },
  'clock-hand': { w: 16, h: 120, k: 2, draw: (s) => { flat(s, poly([[-4, 8], [4, 8], [1.4, -48], [-1.4, -48]], 1), C.ink); flat(s, circle(0, 0, 6.5), C.gold); } },
  'i-pause': icon((s) => { for (const x of [-10, 10]) put(s, box(x, 0, 11, 36, 3), C.pale); }),
  'i-turn': icon((s) => { flat(s, line(curve([[-20, -4], [-8, -18], [12, -14], [18, 0]], 6, false), 3.6), C.pale); flat(s, poly([[8, 0], [28, 0], [18, 14]], 1), C.pale); }),
  'i-lay': { w: 110, h: 110, k: 2, draw: (s) => { put(s, poly([[-44, -8], [16, -8], [16, 30], [-44, 30]], 2), C.red); for (const x of [-32, -14, 4]) flat(s, line([[x - 7, -8], [x + 5, 11], [x - 7, 30]], 2.6), C.pale); parts(s, [[box(24, 11, 24, 44, 9), '#d3242f']], 1.6); flat(s, spiral(25, 10, 10), C.pale); } },
  'i-pull': { w: 110, h: 110, k: 2, draw: (s) => { put(s, poly(curve([[-46, 26], [-30, 8], [-14, 26], [0, 4], [14, 22], [14, 34], [-46, 36]], 5), 2), C.red); parts(s, [[join([box(26, 6, 30, 28, 9), line([[14, -2], [6, 8]], 5), line([[14, 6], [5, 14]], 5), line([[14, 14], [6, 20]], 5)], 2), '#ffffff', 0.2], [box(46, 4, 14, 32, 4), '#231c2a']], 1.8); for (const y of [-26, -36]) flat(s, line([[-34, y], [-4 - (y + 26) * 1.4, y]], 2.4), C.pale); } },
  'i-coin': icon((s) => { parts(s, [[circle(0, 0, 26), C.gold, 0.4]]); flat(s, ringed(circle(0, 0, 20), 1.4), C.pale); burst(s, 8, 6, 14, C.pale); }),
  'i-glass': icon((s) => glass(s, 0, 2, 1.45)),
  'i-wax': icon((s) => { parts(s, [[box(0, 8, 46, 34, 5), '#1f7f7c'], [oval(0, -10, 23, 9), C.pale]]); flat(s, oval(0, -10, 15, 5), C.gold); flat(s, circle(0, 11, 10), C.pale); burst(s, 6, 3, 7, C.red, 0, 11); }),
  'i-cord': icon((s) => { const r = line(curve([[-22, 20], [-24, -14], [0, -24], [20, -10], [8, 8], [-8, 0], [2, -10], [24, 22]], 7, false), 4); s.fill(grow(r, 1.6), C.ink); put(s, r, C.gold); for (const [x, y] of [[-22, 22], [24, 23]] as P2[]) put(s, circle(x, y, 5.6), C.red); }),
  'i-fringe': icon((s) => { parts(s, [[circle(0, -22, 7), C.gold], [box(0, -10, 24, 10, 4), C.gold], [poly([[-11, -4], [11, -4], [17, 27], [-17, 27]], 2), C.red]]); for (const x of [-9, -3, 3, 9]) flat(s, line([[x * 0.8, 0], [x * 1.3, 25]], 1), C.pale, 0.8); }),
  'i-soles': icon((s) => { for (const [x, a] of [[-13, -8], [13, 8]]) { parts(s, [[move(join([oval(0, -10, 10, 14), oval(0, 13, 7.6, 10), box(0, 2, 13, 14, 5)], 4), x, 0, a), '#2b2236']]); flat(s, move(oval(0, -10, 6, 9), x, 0, a), C.red); flat(s, move(oval(0, 13, 4.4, 6), x, 0, a), C.red); } }),
  'i-lock': icon((s) => { flat(s, ringed(both(circle(0, -8, 13), box(0, -18, 40, 22)), 3), C.pale); flat(s, box(0, 10, 38, 28, 5), C.pale); flat(s, circle(0, 8, 4.4), C.ink); flat(s, line([[0, 8], [0, 16]], 2), C.ink); }),
  'i-moon': icon((s) => { put(s, cut(circle(-2, 0, 25), circle(10, -7, 21)), C.pale); burst(s, 5, 3, 7, C.gold, 16, -6); }),
  'i-back': icon((s) => { flat(s, line([[10, -17], [-11, 0], [10, 17]], 4.6), C.pale); }),
  'i-go': icon((s) => { flat(s, poly([[-12, -20], [18, 0], [-12, 20]], 3), C.cream); }),
  // Things that slide on the last morning
  sofa: { w: 190, h: 110, k: 1.6, draw: (s) => { s.shadow(oval(0, 44, 84, 9), 0, 2, 7, 0.5); parts(s, [[box(0, -10, 150, 58, 20), C.red], [box(0, 20, 160, 38, 10), '#d8434a'], [box(-76, 14, 26, 52, 12), C.red], [box(76, 14, 26, 52, 12), C.red], [box(-66, 45, 8, 12), C.gold], [box(66, 45, 8, 12), C.gold]]); for (const x of [-46, 0, 46]) flat(s, circle(x, -12, 3), C.gold); } },
  piano: { w: 220, h: 170, k: 1.6, draw: (s) => { s.shadow(oval(0, 74, 96, 10), 0, 2, 7, 0.5); parts(s, [[box(-70, 52, 8, 44), '#2b2236'], [box(74, 52, 8, 44), '#2b2236'], [poly(curve([[-96, -70], [-20, -78], [40, -40], [92, -24], [92, 6], [-92, 6]], 6), 2), '#33283f'], [box(0, 18, 196, 34, 4), '#2b2236']]); flat(s, box(0, 16, 172, 14), C.cream); for (let i = 0; i < 20; i++) if (i % 7 !== 2 && i % 7 !== 6) flat(s, box(-80 + i * 8.4, 13, 4, 8), C.ink); flat(s, line([[-60, -56], [60, -8]], 1.6), C.gold); } },
  table: { w: 130, h: 110, k: 1.6, draw: (s) => { s.shadow(oval(0, 46, 40, 8), 0, 2, 7, 0.5); parts(s, [[box(0, 22, 10, 46), C.gold], [oval(0, 46, 26, 6), C.gold], [oval(0, -4, 58, 17), '#8a4b2c']]); flat(s, oval(0, -6, 48, 12), C.cream); for (const x of [-24, 0, 24]) glass(s, x, -20, 0.62); } },
  lamp: { w: 90, h: 180, k: 1.6, draw: (s) => { s.shadow(oval(0, 82, 26, 6), 0, 2, 6, 0.5); parts(s, [[box(0, 16, 6, 128), C.gold], [oval(0, 80, 24, 7), C.gold], [poly([[-20, -78], [20, -78], [38, -34], [-38, -34]], 2), C.pale, 0.2]]); for (let x = -34; x <= 34; x += 6) flat(s, line([[x, -31], [x, -24]], 1), C.red); } },
  palm: { w: 130, h: 170, k: 1.6, draw: (s) => { s.shadow(oval(0, 76, 30, 7), 0, 2, 6, 0.5); const p: Part[] = []; for (let i = 0; i < 7; i++) { const a = deg(-168 + i * 26); p.push([line(curve([[0, 26], [a[0] * 34, 26 + a[1] * 62], [a[0] * 62, 20 + a[1] * 46]], 6, false), 4, 9), '#1f7f5c']); } parts(s, p); parts(s, [[poly([[-24, 28], [24, 28], [17, 76], [-17, 76]], 3), C.gold]]); flat(s, box(0, 40, 42, 5), C.red); } },
  gramophone: { w: 130, h: 150, k: 1.6, draw: (s) => { s.shadow(oval(0, 66, 46, 7), 0, 2, 6, 0.5); parts(s, [[box(0, 46, 82, 38, 5), '#8a4b2c'], [oval(0, 26, 36, 9), '#2b2236'], [line(curve([[26, 22], [40, -4], [20, -24]], 6, false), 5), C.gold], [poly(curve([[14, -20], [-34, -58], [-6, -70], [38, -62], [52, -36], [28, -14]], 6), 1), C.gold, 0.5]]); flat(s, oval(8, -46, 26, 16), '#8b5a1c'); flat(s, oval(0, 26, 10, 3), C.red); flat(s, box(0, 48, 60, 3), C.gold); } },
  tea: icon((s) => { parts(s, [[ringed(circle(21, 6, 8), 2.4), C.cream], [both(oval(0, 0, 21, 24), box(0, 13, 60, 26)), C.cream], [oval(0, 27, 28, 4.5), C.gold]]); flat(s, oval(0, 0, 21, 5), C.cream); flat(s, oval(0, 0, 17, 3.6), C.brown); for (const x of [-6, 6]) flat(s, line(curve([[x, -8], [x + 4, -14], [x, -20], [x + 3, -27]], 4, false), 1.4), C.pale); }),
  cover: { w: 1024, h: 1024, k: 1, draw: (s) => {
    const f = box(0, 0, 1024, 1024), a = rgb('#f0b545'), b = rgb('#b7651f'); s.fill(f, (x, y) => { const t = Math.min(1, Math.hypot(x, y - 60) / 780) + (noise(x * 1.7, y * 1.7) - 0.5) * 0.06; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; });
    rays(s, -20, 150, 150, 1200, 0, 360, 40, C.pale, 0.3); put(s, box(0, -470, 1024, 90), C.red); flat(s, box(0, -424, 1024, 5), C.gold); for (let x = -490; x < 512; x += 60) fan(s, x + 26, -430, 26, 0, [C.gold, C.deep, C.gold]);
    // The red runner, bunched up, on its way to the butler
    const wave: P2[] = [[-480, 330], [-390, 250], [-300, 320], [-210, 230], [-110, 310], [0, 260], [120, 300], [250, 290]], R = poly([...curve(wave, 10, false), ...curve(wave.map(([x, y]) => [x + 40, y + 130] as P2).reverse(), 10, false)], 3); s.shadow(R, 10, 26, 22, 0.5); s.fill(grow(R, 5), C.ink); put(s, R, '#d3242f', 0.5); for (let i = 0; i < 9; i++) { const x = -430 + i * 82; flat(s, line([[x, 200], [x + 50, 350], [x + 20, 480]], 9), C.pale, 1, both(R, grow(R, -12))); }
    const at = (L: string, pose: Pose, x: number, y: number, z: number, turn: number, mirror = false): void => { const t = new Pic(176, 156, z); person(t, LOOKS[L], pose); const c = Math.cos((turn * Math.PI) / 180), n = Math.sin((turn * Math.PI) / 180); for (let j = 0; j < 1024; j++) for (let i = 0; i < 1024; i++) { let dx = i - 512 - x, dy = j - 512 - y; if (Math.abs(dx) > 90 * z || Math.abs(dy) > 90 * z) continue; [dx, dy] = [dx * c + dy * n, dy * c - dx * n]; if (mirror) dx = -dx; const u = Math.floor(dx + t.width / 2), v = Math.floor(dy + t.height / 2); if (u < 0 || v < 0 || u >= t.width || v >= t.height) continue; const q = (v * t.width + u) * 4, al = t.px[q + 3]; if (al > 0) s.put((j * 1024 + i) * 4, t.px[q] / al, t.px[q + 1] / al, t.px[q + 2] / al, al); } };
    at('plain-2', 's', 90, -150, 2.9, -24, true); at('large', 's', 300, 40, 3.2, 14, true); at('plain-1', 's', -110, -20, 3, 30, true); at('plain-0', 's', 90, 210, 3.2, -8, true); at('butler', 'pull', -330, 60, 4, 0);
    for (const [x, y, r] of [[-60, -250, 26], [220, -210, 34], [400, -90, 24], [-240, -210, 20], [420, 260, 30]]) burst(s, 5, r * 0.42, r, C.cream, x, y);
  } },
};
for (const [id, L] of Object.entries(LOOKS)) for (const p of id === 'butler' ? (['a', 'b', 'k', 'lay', 'pull', 's', 'h'] as Pose[]) : POSES) ART[`${id}-${p}`] = { w: 176, h: 156, k: 1.6, draw: (s) => { person(s, L, p); if (id === 'butler' && (p === 'a' || p === 'b')) tray(s, 38, 54 - 34 * 1.06 - 32 * 1.06 + (p === 'a' ? 5 : -1)); } };
for (const p of ['a', 's', 'd'] as const) ART['chair-' + p] = { w: 176, h: 156, k: 1.6, draw: (s) => chair(s, p) };

/** Surfaces made for one size: button faces, plates, sheets. */
export function plate(kind: string, w: number, h: number): Art {
  const base = { w: w + 16, h: h + 18, k: w > 700 ? 1.2 : w > 320 ? 1.5 : 1.9 }, cutBox = (W: number, H: number, c: number, y = 0): Shape => ({ d: (a, b) => { const u = Math.abs(a) - W / 2, v = Math.abs(b - y) - H / 2; return Math.max(u, v, (u + v + c) * 0.7071); }, box: [-W / 2, -H / 2 + y, W / 2, H / 2 + y] });
  if (kind === 'round') return { ...base, draw: (s) => { const r = Math.min(w, h) / 2 - 2, f = circle(0, 0, r); s.shadow(f, 0, 4, 5, 0.5); flat(s, f, C.gold); put(s, circle(0, 0, r - 3.4), '#3a1424', 0.5, 0.12); } };
  if (kind === 'act') return { ...base, draw: (s) => { const r = Math.min(w, h) / 2 - 2, f = circle(0, 0, r); s.shadow(f, 0, 5, 6, 0.6); burst(s, 24, r - 7, r + 1, C.gold); put(s, circle(0, 0, r - 11), '#8c1a2b', 0.55, 0.14); flat(s, ringed(circle(0, 0, r - 16), 1.2), C.pale, 0.7); } };
  if (kind === 'zone') return { ...base, k: 1.4, draw: (s) => { const r = Math.min(w, h) / 2 - 4; flat(s, circle(0, 0, r), C.ink, 0.28); flat(s, ringed(circle(0, 0, r), 1.6), C.pale, 0.55); for (let i = 0; i < 4; i++) flat(s, move(poly([[-9, 5], [9, 5], [0, -7]], 1), 0, 0, 0).box ? move(poly([[-9, -r + 24], [9, -r + 24], [0, -r + 12]], 1), 0, 0, i * 90) : circle(0, 0, 1), C.pale, 0.6); } };
  if (kind === 'tag') return { ...base, draw: (s) => { const f = cutBox(w, h, Math.min(12, h / 3)); s.shadow(f, 0, 3, 4, 0.35); flat(s, f, C.ink, 0.94); flat(s, ringed(cutBox(w - 8, h - 8, Math.min(9, h / 4)), 0.8), C.gold, 0.9); } };
  if (kind === 'spot') return { ...base, k: 1, draw: (s) => { const f = box(0, 0, w, h, 6); flat(s, f, '#fff3da', 0.16); s.fill(ringed(f, 2), (x, y) => [255, 246, 220, Math.floor((x + y + 2000) / 11) % 2 ? 0.95 : 0.12]); } };
  if (kind === 'ink') return { ...base, k: 1, draw: (s) => { flat(s, box(0, 0, w, h), C.ink); } };
  return { ...base, draw: (s) => {
    const col: Record<string, string> = { main: C.red, quiet: '#3a1424', gold: C.gold, sheet: '#4a1122', card: '#f4dfae', on: C.pale, room: '#f4dfae' }, c = kind === 'sheet' ? 22 : Math.min(16, h / 4), f = cutBox(w, h - 4, c, 0);
    s.shadow(f, 0, 5, 6, 0.5); if (kind === 'main' || kind === 'quiet' || kind === 'gold') flat(s, cutBox(w, h - 4, c, 4), C.ink); flat(s, f, kind === 'gold' || kind === 'on' ? '#8a5215' : C.gold); put(s, cutBox(w - 6, h - 10, c - 2), col[kind] ?? C.pale, kind === 'card' || kind === 'on' || kind === 'room' ? 0.12 : 0.36, 0.1, 0.15);
    if (kind !== 'card') flat(s, ringed(cutBox(w - 18, h - 22, Math.max(4, c - 6)), 0.8), kind === 'gold' || kind === 'on' || kind === 'room' ? '#8a5215' : C.gold, 0.85);
    if (kind === 'sheet') for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as P2[]) for (const r of [26, 38, 50]) flat(s, both(ringed(circle(x * (w / 2 - 12), y * (h / 2 - 14), r), 1), cutBox(w - 24, h - 28, 16)), C.gold, 0.8);
  } };
}
