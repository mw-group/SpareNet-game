// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// An old matchbox label: four inks on cream paper, the colours a little beside the black lines, worn spots, borders.
// While somebody runs, only the sash of our own team is red.
import { both, box, circle, curve, cut, grow, join, line, move, noise, oval, Pic, poly, rgb, ringed, type Shape } from './brush';
import type { Id } from './rules';

export const C = { red: '#cf3a24', green: '#1d4a3a', cream: '#f3e4c1', black: '#1d1a17', gold: '#dda23c', leaf: '#7fa583', paper: '#e6d2a2', skin: '#f0c795', pale: '#f0a48c' };
/** Files that take the place of a painted picture: name → path under assets/. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Pic) => void; /** How much the picture is carried on beyond its size: at each side, above, below. */ grow?: [number, number, number] }

export const STYLE = {
  ink: C.black, dim: '#12211ab8', ring: '#cf3a24', digits: false, least: 25, broad: 1.32,
  buttons: {
    main: { ink: C.cream, font: 'sign', lift: 2 }, quiet: { ink: C.cream, font: 'sign', lift: 2 }, gold: { ink: C.black, font: 'sign', lift: 2 }, round: { ink: C.cream, font: 'sign', lift: 0 }, card: { ink: C.black, font: 'sign' }, on: { ink: C.black, font: 'sign' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};

// ───────── Four inks ─────────
const cl = (v: number): number => Math.max(0, Math.min(1, v));
/** A flat ink, printed a little beside its place, worn where the paper was rough. */
function ink(s: Pic, f: Shape, c: string, off = 1.5, worn = 1): void {
  const p = rgb(c), g = off ? move(f, off, off * 0.8) : f;
  s.fill(g, (x, y) => { const n = noise(x * 1.3, y * 1.3), m = noise(x * 0.12, y * 0.12), a = 1 - worn * 0.75 * cl((n * 0.6 + m * 0.4 - 0.68) * 7), t = (n - 0.5) * 9; return [p[0] + t, p[1] + t, p[2] + t, a]; });
}
const key = (s: Pic, f: Shape, r = 1.4, c: string = C.black): void => { s.fill(ringed(f, r), c); };
const both_ = (s: Pic, f: Shape, c: string, r = 1.4): void => { ink(s, f, c); key(s, f, r); };
const stroke = (s: Pic, p: [number, number][], r: number, c: string = C.black): void => { s.fill(line(p, r), c); };
const arc = (p: [number, number][], n = 5): [number, number][] => curve(p, n, false);
const dot = (s: Pic, x: number, y: number, r: number, c: string = C.black): void => { s.fill(circle(x, y, r), c); };
const star = (x: number, y: number, r: number, n = 5): Shape => poly(Array.from({ length: n * 2 }, (_, i): [number, number] => { const a = -Math.PI / 2 + (i * Math.PI) / n, q = i % 2 ? r * 0.45 : r; return [x + Math.cos(a) * q, y + Math.sin(a) * q]; }), 0.6);

// ───────── Runners ─────────
interface Look { shirt: string; shorts: string; hair: string; own: boolean; head: (s: Pic, x: number, y: number) => void; bib?: string; wide?: number }
const HAIR: Record<Id, [string, (s: Pic, x: number, y: number, c: string) => void]> = {
  hatsu: [C.black, (s, x, y, c) => ink(s, join([both(circle(x - 1, y - 1, 16), box(x - 6, y - 10, 30, 20)), poly([[x - 16, y - 8], [x - 12, y - 24], [x - 4, y - 16], [x + 4, y - 26], [x + 8, y - 15], [x + 17, y - 18], [x + 13, y - 6]], 1)]), c, 0)],
  umi: [C.black, (s, x, y, c) => { ink(s, both(circle(x - 1, y - 1, 16), join([box(x - 1, y - 12, 36, 14), box(x - 12, y, 14, 30)])), c, 0); ink(s, poly(arc([[x - 14, y - 8], [x - 34, y - 6], [x - 40, y + 8], [x - 26, y + 4], [x - 13, y + 2]]), 2), c, 0); }],
  gaku: [C.green, (s, x, y, c) => { ink(s, both(circle(x - 1, y - 2, 16.5), box(x, y - 14, 40, 18)), c, 0); ink(s, line([[x + 6, y - 7], [x + 23, y - 6]], 2.6), c, 0); ink(s, both(circle(x - 1, y - 1, 15), box(x - 12, y + 2, 10, 14)), C.black, 0); }],
  suzu: [C.black, (s, x, y, c) => { ink(s, both(circle(x - 1, y - 1, 16), join([box(x - 1, y - 12, 36, 13), box(x - 13, y, 12, 30)])), c, 0); ink(s, circle(x - 18, y - 10, 8.5), c, 0); dot(s, x - 12, y - 8, 3, C.gold); }],
  mei: [C.black, (s, x, y, c) => { ink(s, both(circle(x - 1, y - 1, 16), join([box(x - 1, y - 12, 36, 12), box(x - 12, y, 14, 30)])), c, 0); ink(s, poly(arc([[x - 15, y - 6], [x - 26, y + 6], [x - 25, y + 24], [x - 14, y + 18], [x - 9, y + 6]]), 2), c, 0); stroke(s, arc([[x - 15, y - 7], [x, y - 13], [x + 14, y - 7]]), 2.6, C.gold); }],
  sora: [C.gold, (s, x, y, c) => ink(s, join([both(circle(x - 1, y - 1, 16), box(x - 5, y - 9, 30, 18)), circle(x - 8, y - 14, 7), circle(x + 3, y - 15, 7), circle(x - 15, y - 5, 6)]), c, 0)],
  kei: [C.black, (s, x, y, c) => { ink(s, both(circle(x - 1, y - 1, 16), join([box(x - 2, y - 13, 34, 12), box(x - 13, y - 2, 11, 24)])), c, 0); s.fill(ringed(circle(x + 8, y - 1, 5), 1.2), C.black); }],
  nana: [C.red, (s, x, y, c) => { ink(s, both(circle(x - 1, y - 1, 16), join([box(x - 1, y - 12, 36, 13), box(x - 12, y, 12, 30)])), c, 0); ink(s, line([[x - 14, y], [x - 28, y + 14]], 5, 3), c, 0); }],
};
function runner(s: Pic, l: Look, ph: number, bob = true): void {
  const hip: [number, number] = [-4, 8 + (bob ? Math.abs(Math.sin(ph)) * -5 : 0)], sh: [number, number] = [hip[0] + 9, hip[1] - 42], hd: [number, number] = [sh[0] + 7, sh[1] - 23], w = l.wide ?? 1;
  const at = (p: [number, number], a: number, n: number): [number, number] => [p[0] + Math.sin(a) * n, p[1] + Math.cos(a) * n];
  const leg = (q: number, back: boolean): void => { const th = 0.18 + 0.72 * Math.sin(q), fl = 0.22 + 1.25 * Math.max(0, Math.cos(q - 0.35)), k = at(hip, th, 32), f = at(k, th - fl, 34), c = back ? '#d9a878' : C.skin; s.fill(line([hip, k, f], 7.4 * w, 5.4), C.black); s.fill(line([hip, k, f], 5.6 * w, 3.8), c); ink(s, line([hip, at(hip, th, 19)], 9.5 * w, 9), l.shorts, 0); const t = th - fl + 1.35; s.fill(line([f, at(f, t, 12)], 5.2, 4), C.black); };
  const arm = (q: number, back: boolean): void => { const a = 0.05 + 0.75 * Math.sin(q), e = at([sh[0] - 1, sh[1] + 3], a, 19), h = at(e, a + 1.75, 18); s.fill(line([[sh[0] - 1, sh[1] + 3], e, h], 6, 4.6), C.black); s.fill(line([[sh[0] - 1, sh[1] + 3], e, h], 4.4, 3.2), back ? '#d9a878' : C.skin); dot(s, h[0], h[1], 4.6, back ? '#d9a878' : C.skin); ink(s, line([[sh[0] - 1, sh[1] + 2], at([sh[0] - 1, sh[1] + 2], a, 8)], 7, 6.4), l.shirt, 0); };
  arm(ph + Math.PI, true); leg(ph + Math.PI, true); const body = poly(curve([[sh[0] - 13 * w, sh[1] - 2], [sh[0] + 9 * w, sh[1] - 4], [hip[0] + 11 * w, hip[1] + 4], [hip[0] - 11 * w, hip[1] + 4]], 4), 3); ink(s, body, l.shirt, 1); key(s, body, 1.2); leg(ph, false);
  if (l.bib) { ink(s, poly([[sh[0] - 3, sh[1] + 9], [sh[0] + 9, sh[1] + 9], [hip[0] + 10, hip[1] - 10], [hip[0] - 1, hip[1] - 10]], 1), l.bib, 0); }
  if (l.own) { s.fill(both(line([[sh[0] - 13, sh[1] - 2], [hip[0] + 12, hip[1] + 2]], 4.6), grow(body, 1.4)), C.red); s.fill(line([[hip[0] - 9, hip[1]], [hip[0] - 22, hip[1] + 6 + Math.sin(ph) * 5]], 3.2, 2.2), C.red); }
  s.fill(line([[sh[0] + 1, sh[1]], [hd[0] - 2, hd[1] + 8]], 5), C.skin); s.fill(circle(hd[0], hd[1], 15.4), C.black); s.fill(circle(hd[0], hd[1], 14), C.skin); s.fill(circle(hd[0] + 14, hd[1] + 2, 2.6), C.skin); dot(s, hd[0] + 8, hd[1] - 1, 1.9); stroke(s, [[hd[0] + 7, hd[1] + 7], [hd[0] + 11, hd[1] + 6]], 1); l.head(s, hd[0], hd[1]); arm(ph, false);
}
const own = (id: Id): Look => ({ shirt: C.cream, shorts: C.green, hair: C.black, own: true, wide: id === 'umi' ? 1.2 : id === 'mei' ? 0.92 : 1, head: (s, x, y) => HAIR[id][1](s, x, y, HAIR[id][0]) });
const cap = (c: string) => (s: Pic, x: number, y: number): void => { ink(s, both(circle(x - 1, y - 1, 16), box(x - 4, y - 11, 34, 18)), c, 0); };
const LOOKS: Record<string, Look> = {
  'rival-0': { shirt: C.green, shorts: C.black, hair: C.black, own: false, head: cap(C.black) }, 'rival-1': { shirt: C.gold, shorts: C.green, hair: C.black, own: false, head: (s, x, y) => HAIR.umi[1](s, x, y, C.black) }, 'rival-2': { shirt: C.black, shorts: C.gold, hair: C.black, own: false, head: cap('#5a4a38') },
  road: { shirt: '#fbf5e4', shorts: '#8b8573', hair: C.black, own: false, bib: '#cfc4a4', head: cap('#6b6252') },
};
export const FRAMES = 6;

// ───────── Faces for the lists ─────────
function face(s: Pic, coat: string, head: (s: Pic) => void, extra?: (s: Pic) => void): void {
  s.fill(circle(0, 0, 56), C.green); ink(s, circle(0, 0, 53), C.paper, 0); const b = both(join([oval(0, 58, 44, 34)]), circle(0, 0, 53)); ink(s, b, coat, 0); key(s, both(oval(0, 58, 44, 34), circle(0, 0, 53)), 1.4); s.fill(box(0, 20, 18, 18, 3), '#d9a878'); s.fill(oval(0, -4, 25.5, 28), C.black); s.fill(oval(0, -4, 24, 26.5), C.skin); for (const x of [-9, 9]) dot(s, x, -3, 2.6); stroke(s, arc([[-6, 10], [0, 13], [7, 9]]), 1.3); head(s); extra?.(s);
}
const top = (c: string, f: Shape): ((s: Pic) => void) => (s) => ink(s, both(oval(0, -7, 28, 30), f), c, 0);
const sash = (s: Pic): void => { s.fill(both(line([[-34, 34], [30, 62]], 7), circle(0, 0, 53)), C.red); };
const FACE: Record<string, (s: Pic) => void> = {
  hatsu: (s) => face(s, C.cream, (q) => { ink(q, join([both(oval(0, -7, 28, 30), box(0, -28, 70, 24)), poly([[-26, -14], [-22, -40], [-10, -30], [0, -44], [9, -30], [22, -40], [26, -14]], 1)]), C.black, 0); }, sash),
  umi: (s) => face(s, C.cream, (q) => { top(C.black, join([box(0, -30, 70, 22), box(-26, -4, 12, 40), box(26, -4, 12, 40)]))(q); ink(q, poly(arc([[18, -30], [42, -30], [44, 6], [30, -8]]), 2), C.black, 0); }, sash),
  gaku: (s) => face(s, C.cream, (q) => { ink(q, both(oval(0, -8, 29, 31), box(0, -32, 70, 30)), C.green, 0); ink(q, oval(4, -17, 30, 5), C.green, 0); for (const x of [-24, 24]) dot(q, x, -8, 4); }, sash),
  suzu: (s) => face(s, C.cream, (q) => { for (const x of [-28, 28]) { ink(q, circle(x, -22, 11), C.black, 0); dot(q, x * 0.8, -16, 4, C.gold); } top(C.black, join([box(0, -29, 70, 20), box(-25, -6, 9, 30), box(25, -6, 9, 30)]))(q); }, sash),
  mei: (s) => face(s, C.cream, (q) => { ink(q, join([line([[-25, -10], [-30, 26]], 7), line([[25, -10], [30, 26]], 7)]), C.black, 0); top(C.black, box(0, -28, 70, 18))(q); stroke(q, arc([[-26, -14], [0, -26], [26, -14]]), 3.4, C.gold); }, sash),
  sora: (s) => face(s, C.cream, (q) => ink(q, join([both(oval(0, -7, 28, 30), box(0, -28, 70, 20)), ...[-22, -11, 0, 11, 22].map((x) => circle(x, -28 - (22 - Math.abs(x)) * 0.4, 9))]), C.gold, 0), sash),
  kei: (s) => face(s, C.cream, (q) => { top(C.black, box(-3, -30, 70, 20))(q); for (const x of [-10, 10]) key(q, circle(x, -3, 8), 1.5); stroke(q, [[-2, -3], [2, -3]], 1.4); }, sash),
  nana: (s) => face(s, C.cream, (q) => { top('#8a3a22', join([box(0, -30, 70, 20), box(-24, -6, 10, 30), box(24, -6, 10, 30)]))(q); ink(q, line([[-24, 12], [-32, 38]], 6, 4), '#8a3a22', 0); ink(q, line([[24, 12], [32, 38]], 6, 4), '#8a3a22', 0); }, sash),
  shima: (s) => face(s, C.black, (q) => { top('#6b6252', join([box(0, -34, 70, 16), box(-26, -10, 7, 24), box(26, -10, 7, 24)]))(q); for (const x of [-10, 10]) key(q, box(x, -3, 15, 12, 3), 1.5); stroke(q, [[-2, -4], [2, -4]], 1.4); }, (q) => { ink(q, poly([[-8, 30], [8, 30], [0, 52]], 1), C.cream, 0); }),
  granny: (s) => face(s, C.leaf, (q) => { ink(q, join([both(oval(0, -7, 28, 30), box(0, -30, 70, 18)), circle(0, -40, 12)]), '#fbf5e4', 0); for (const x of [-9, 9]) stroke(q, arc([[x - 5, -3], [x, -6], [x + 5, -3]]), 1.6); for (const x of [-16, 16]) dot(q, x, 6, 3.4, C.pale); }, (q) => { stroke(q, [[20, 34], [40, 14]], 2, C.black); stroke(q, [[30, 40], [40, 10]], 2, C.black); dot(q, 24, 40, 9, C.red); }),
  mashiro: (s) => face(s, C.green, (q) => { ink(q, join([line([[-25, -12], [-27, 14]], 6), line([[25, -12], [27, 14]], 6), both(oval(0, -7, 28, 30), box(0, -28, 70, 19))]), '#fbf5e4', 0); key(q, both(oval(0, -7, 28, 30), box(0, -28, 70, 19)), 1); }),
};

// ───────── Ten places: an emblem, the sky with the far land, a strip that rolls by ─────────
const rays = (s: Pic, x: number, y: number, a: string, b: string, n = 22): void => { const p = rgb(a), q = rgb(b); s.fill(box(0, 0, s.w + 4, s.h + 4), (u, v) => { const t = Math.atan2(v - y, u - x) / (Math.PI * 2), k = Math.abs((((t * n) % 1) + 1) % 1 - 0.5) * 2, r = Math.hypot(u - x, v - y), e = cl((k - 0.5) * r * 0.12 + 0.5), m = (noise(u * 1.2, v * 1.2) - 0.5) * 9 + (noise(u * 0.06, v * 0.06) - 0.5) * 8; return [p[0] * e + q[0] * (1 - e) + m, p[1] * e + q[1] * (1 - e) + m, p[2] * e + q[2] * (1 - e) + m]; }); };
const hills = (s: Pic, f: (x: number) => number, c: string, w = 1290): void => { const p = rgb(c); s.fill({ d: (x, y) => f(x) - y, box: [-w / 2, -s.h / 2, w / 2, s.h / 2 + 2] }, (x, y) => { const m = (noise(x * 1.3, y * 1.3) - 0.5) * 10; return [p[0] + m, p[1] + m, p[2] + m]; }); };
const TAU = Math.PI * 2, per = (x: number, n: number, ph = 0): number => Math.sin((x / 1280) * TAU * n + ph);
const cloudOf = (x: number, y: number, k: number): Shape => join([oval(x, y, 60 * k, 13 * k), oval(x - 22 * k, y - 9 * k, 26 * k, 15 * k), oval(x + 20 * k, y - 11 * k, 30 * k, 18 * k)], 3);
const house = (s: Pic, x: number, y: number, k: number, roof: string): void => { both_(s, box(x, y - 18 * k, 50 * k, 36 * k, 1), C.cream); both_(s, poly([[x - 34 * k, y - 34 * k], [x - 20 * k, y - 60 * k], [x + 20 * k, y - 60 * k], [x + 34 * k, y - 34 * k]], 1), roof); s.fill(box(x, y - 14 * k, 14 * k, 26 * k), C.black); };
const pine = (s: Pic, x: number, y: number, k: number, c: string, snow = false): void => { stroke(s, [[x, y], [x, y - 20 * k]], 3 * k); for (let i = 0; i < 3; i++) { const w = (30 - i * 7) * k, b = y - (12 + i * 22) * k, f = poly([[x - w, b], [x + w, b], [x, b - 34 * k]], 1); both_(s, f, c, 1.2); if (snow) ink(s, poly([[x - w * 0.5, b - 17 * k], [x + w * 0.5, b - 17 * k], [x, b - 34 * k]], 1), '#fbf5e4', 0); } };
const reed = (s: Pic, x: number, y: number, h: number, c = C.green): void => { stroke(s, arc([[x, y], [x + 3, y - h * 0.6], [x + 14, y - h]]), 1.6, c); ink(s, oval(x + 16, y - h + 2, 5, 11), C.gold, 0); };
const wave = (s: Pic, y: number, amp: number, n: number, c: string, r = 2): void => { const p: [number, number][] = []; for (let x = -s.w / 2; x <= s.w / 2; x += 8) p.push([x, y + Math.sin((x / s.w) * TAU * n) * amp]); s.fill(line(p, r), c); };
const flake = (s: Pic, x: number, y: number, r: number, c: string): void => { for (let i = 0; i < 3; i++) { const a = (i * Math.PI) / 3; stroke(s, [[x - Math.cos(a) * r, y - Math.sin(a) * r], [x + Math.cos(a) * r, y + Math.sin(a) * r]], r * 0.1, c); for (const d of [-1, 1]) for (const e of [-0.5, 0.5]) { const u = x + Math.cos(a) * r * 0.62 * d, v = y + Math.sin(a) * r * 0.62 * d; stroke(s, [[u, v], [u + Math.cos(a + e + (d < 0 ? Math.PI : 0)) * r * 0.32, v + Math.sin(a + e + (d < 0 ? Math.PI : 0)) * r * 0.32]], r * 0.08, c); } } };
const EMBLEM: ((s: Pic) => void)[] = [
  (s) => { for (const [x, h] of [[-34, 70], [-16, 88], [2, 66], [20, 84], [36, 60]]) reed(s, x, 34, h); for (const y of [38, 48]) wave(s, y, 3, 2, C.green, 1.8); },
  (s) => { for (const x of [-26, 0, 26]) { for (const d of [-9, -3, 3, 9]) stroke(s, arc([[x, 40], [x + d * 0.7, 0], [x + d * 2, -26 + Math.abs(d)]]), 1.5, C.green); for (const d of [-8, 0, 8]) ink(s, oval(x + d * 2, -28, 5, 11), C.gold, 1); } stroke(s, [[-46, 42], [46, 42]], 2.4); },
  (s) => { key(s, circle(0, -34, 8), 3); stroke(s, [[0, -26], [0, 38]], 4.4); stroke(s, [[-20, -14], [20, -14]], 4); stroke(s, arc([[-34, 12], [-22, 34], [0, 40], [22, 34], [34, 12]]), 4.4); for (const d of [-1, 1]) ink(s, poly([[d * 42, 16], [d * 26, 16], [d * 36, 2]], 1), C.black, 0); },
  (s) => { both_(s, poly([[-50, 40], [-14, -30], [8, 10], [20, -8], [50, 40]], 1), C.green); ink(s, poly([[-24, -12], [-14, -30], [-3, -10], [-10, -6], [-16, -12]], 1), '#fbf5e4', 0); both_(s, circle(28, -28, 11), C.gold); },
  (s) => { for (const [x, y] of [[-24, 26], [24, 26], [0, 4]]) both_(s, join([circle(x - 12, y, 14), circle(x + 12, y, 14), circle(x, y - 8, 16)], 3), C.leaf); for (const d of [-1, 0, 1]) both_(s, poly(curve([[d * 12, -16], [d * 20 - 7, -36], [d * 24, -50], [d * 20 + 8, -34]], 4), 1), C.green, 1.2); },
  (s) => { both_(s, both(circle(0, 0, 40), box(0, -22, 100, 46)), C.green); for (const x of [-20, 0, 20]) stroke(s, [[0, -40], [x * 1.3, 0]], 1.6, C.cream); stroke(s, arc([[0, 0], [0, 32], [-8, 40], [-15, 33]]), 3.4); for (const [x, y] of [[-34, 20], [30, 16], [22, 36], [-26, 42]]) stroke(s, [[x, y], [x - 4, y + 12]], 2.2, C.green); },
  (s) => { ink(s, poly(arc([[-50, 42], [-40, -8], [0, -36], [36, -18], [28, 6], [14, -6], [0, 6], [10, 42]], 5), 1), C.green, 1); stroke(s, arc([[-38, 32], [-28, 0], [2, -22], [24, -14]]), 2.6, C.cream); for (const [x, y, r] of [[40, -24, 5], [46, -6, 4], [34, 12, 5]]) dot(s, x, y, r, C.green); wave(s, 44, 3, 2, C.black, 2); },
  (s) => flake(s, 0, 0, 44, C.green),
  (s) => { both_(s, circle(0, -8, 30), C.gold); for (let i = 0; i < 12; i++) { const a = (i * TAU) / 12; stroke(s, [[Math.cos(a) * 35, -8 + Math.sin(a) * 35], [Math.cos(a) * 45, -8 + Math.sin(a) * 45]], 2.4, C.gold); } both_(s, poly([[-52, 44], [-20, 4], [0, 26], [18, 10], [52, 44]], 1), C.green); },
  (s) => { s.fill(line(arc([[-30, 40], [-34, -10], [0, -40], [34, -10], [18, 16], [-6, 8]]), 11), C.black); s.fill(line(arc([[-30, 40], [-34, -10], [0, -40], [34, -10], [18, 16], [-6, 8]]), 9.4), C.red); stroke(s, [[-38, 42], [-36, 50]], 1.6, C.red); stroke(s, [[-28, 44], [-28, 52]], 1.6, C.red); },
];
const LAND: ((s: Pic) => void)[] = [
  (s) => { hills(s, (x) => 30 - per(x, 2) * 14, C.leaf); hills(s, (x) => 62 + per(x, 1) * 4, C.paper); for (const y of [74, 88]) wave(s, y, 2, 10, C.leaf, 1.6); for (let i = 0; i < 26; i++) reed(s, -620 + i * 49, 100, 40 + ((i * 37) % 26)); },
  (s) => { hills(s, (x) => 10 - per(x, 3) * 16 - per(x, 1) * 12, C.leaf); hills(s, () => 52, C.gold); for (let i = 0; i < 40; i++) stroke(s, [[-640 + i * 32, 100], [-640 + i * 32 + 10, 54]], 1.1, C.green); for (const x of [-420, 240]) house(s, x, 56, 0.8, C.green); },
  (s) => { hills(s, () => 40, C.leaf); wave(s, 58, 2, 14, C.green, 1.4); wave(s, 76, 2, 10, C.green, 1.6); for (const [x, k] of [[-480, 1], [-40, 0.8], [360, 1.1]]) { stroke(s, [[x, 40], [x, 40 - 110 * k]], 3); stroke(s, [[x, 40 - 108 * k], [x + 80 * k, 40 - 96 * k]], 3); stroke(s, [[x + 74 * k, 40 - 96 * k], [x + 74 * k, 40 - 50 * k]], 1.2); s.fill(box(x, 38, 34, 8), C.black); } for (const x of [-240, 170, 540]) { both_(s, poly([[x - 50, 44], [x + 50, 44], [x + 36, 64], [x - 38, 64]], 1), C.green); both_(s, box(x - 8, 32, 40, 22, 1), C.cream); s.fill(box(x + 4, 12, 9, 20), C.black); } },
  (s) => { hills(s, (x) => -20 - per(x, 2, 1) * 34 - per(x, 5) * 10, C.leaf); hills(s, (x) => 44 - per(x, 3, 2) * 16, C.green); for (const x of [-520, -180, 200, 500]) house(s, x, 84, 0.7, C.gold); },
  (s) => { hills(s, (x) => -10 - per(x, 2) * 30, C.leaf); hills(s, (x) => 26 - per(x, 2, 1.4) * 14, C.green); for (let r = 0; r < 3; r++) { const p: [number, number][] = []; for (let x = -640; x <= 640; x += 16) p.push([x, 50 + r * 19 - per(x, 2, 1.4) * (10 - r * 3) + (x % 32 ? 2 : -3)]); s.fill(line(p, 5), C.leaf); } },
  (s) => { hills(s, (x) => 6 - per(x, 2, 2) * 26, '#9aa58e'); hills(s, (x) => 48 - per(x, 3) * 9, '#5f7f6c'); for (const x of [-560, -330, -60, 150, 420]) house(s, x, 78, 0.75, C.black); for (let i = 0; i < 60; i++) { const x = -640 + ((i * 97) % 1280), y = -96 + ((i * 53) % 180); stroke(s, [[x, y], [x - 6, y + 20]], 0.9, '#5f7f6c'); } },
  (s) => { hills(s, () => 14, C.green); for (const [y, n] of [[26, 16], [44, 12], [66, 9]]) wave(s, y, 4, n, C.cream, 1.8); hills(s, () => 84, C.gold); both_(s, box(420, -34, 26, 94, 2), C.cream); both_(s, box(420, -84, 34, 16, 1), C.black); for (const [x, k] of [[-460, 1], [-120, 0.7], [180, 0.9]]) { both_(s, poly([[x, 10], [x, -52 * k], [x + 36 * k, 10]], 1), C.cream); both_(s, poly([[x - 26 * k, 12], [x + 42 * k, 12], [x + 28 * k, 24], [x - 16 * k, 24]], 1), C.black); } },
  (s) => { hills(s, (x) => -14 - per(x, 2) * 34 - per(x, 7) * 5, C.leaf); hills(s, (x) => 34 - per(x, 3, 1) * 14, '#fbf5e4'); for (let i = 0; i < 13; i++) pine(s, -610 + i * 101, 86 - ((i * 7) % 3) * 6, 0.85, C.green, true); },
  (s) => { hills(s, (x) => -30 - Math.abs(per(x, 1.5)) * 50, C.leaf); hills(s, (x) => 30 - per(x, 4) * 12, C.green); for (const x of [-500, -470, 80, 300, 330]) pine(s, x, 86, 0.9, C.leaf); for (const x of [-250, 510]) house(s, x, 84, 0.8, C.gold); },
  (s) => { hills(s, (x) => -36 - Math.abs(per(x, 1)) * 44, '#a9b8a4'); hills(s, (x) => 20 - per(x, 3, 2) * 12, C.green); for (let i = 0; i < 16; i++) { const x = -610 + i * 81; both_(s, box(x, 62 - ((i * 13) % 4) * 7, 56, 60 + ((i * 13) % 4) * 14, 1), i % 3 ? C.cream : C.gold, 1.2); for (const d of [-13, 13]) s.fill(box(x + d, 56, 9, 13), C.green); } },
];
const SKY: [string, string, number, number][] = [[C.cream, '#f0d9a6', 300, 170], [C.cream, '#eccb84', -200, 190], [C.cream, '#dcdcb8', 0, 200], ['#f4e6c6', '#e9d3a0', 420, 180], [C.cream, '#d9dfb4', -380, 180], ['#d9dac2', '#cfd0b4', 0, 260], [C.cream, '#cfdcbc', 200, 170], ['#f6efdc', '#e3e4d0', -300, 160], [C.cream, '#edc877', 100, 180], ['#f3dfb4', '#e8bd7a', 340, 150]];

export const ART: Record<string, Art> = {};
const put = (n: string, w: number, h: number, draw: (s: Pic) => void, k = 2): void => { ART[n] = { w, h, k, draw }; };
for (const id of Object.keys(HAIR) as Id[]) for (let f = 0; f < FRAMES; f++) put(`${id}-${f}`, 130, 170, (s) => runner(s, own(id), (f / FRAMES) * TAU));
for (const [id, l] of Object.entries(LOOKS)) for (let f = 0; f < FRAMES; f++) put(`${id}-${f}`, 130, 170, (s) => runner(s, l, (f / FRAMES) * TAU));
for (const [id, d] of Object.entries(FACE)) put('face-' + id, 120, 120, d);
EMBLEM.forEach((d, i) => put('emb-' + i, 120, 120, d));
SKY.forEach(([a, b, x, y], i) => put('sky-' + i, 1280, 440, (s) => { rays(s, x, y, a, b); if (i !== 5) { both_(s, circle(x, Math.min(60, y - 160), 34), i === 7 ? '#fbf5e4' : C.gold, 1.6); } const c = i === 5 ? '#b9bfa6' : '#fbf5e4'; for (const [u, v, k] of [[-430, -110, 1.3], [-60, -150, 1], [380, -90, 1.5]]) { const f = cloudOf(u + i * 23, v, k); ink(s, f, c); key(s, f, 1.1, C.green); } }, 1));
LAND.forEach((d, i) => put('land-' + i, 1280, 210, d, 1));

// ───────── The road and what stands beside it ─────────
put('road', 1500, 240, (s) => { const p = rgb('#ead7ab'); s.fill(box(0, 0, 1504, 244), (x, y) => { const m = (noise(x * 1.1, y * 1.1) - 0.5) * 12 + (noise(x * 0.03, y * 0.2) - 0.5) * 8; return [p[0] + m, p[1] + m, p[2] + m]; }); s.fill(box(0, -114, 1504, 14), C.leaf); s.fill(box(0, -106, 1504, 3), C.black); s.fill(box(0, 62, 1504, 3), C.black); s.fill(box(0, 94, 1504, 62), C.leaf); }, 1);
put('dash', 70, 8, (s) => s.fill(box(0, 0, 62, 4, 2), '#fbf5e4')); put('tuft', 40, 30, (s) => { for (const d of [-9, -3, 3, 9]) stroke(s, arc([[d * 0.4, 12], [d * 0.8, 2], [d * 1.4, -10 + Math.abs(d) * 0.5]]), 1.8, C.green); });
const PROP: Record<string, [number, number, (s: Pic) => void]> = {
  reed: [80, 130, (s) => { for (const [x, h] of [[-22, 80], [-8, 104], [6, 86], [18, 98]]) reed(s, x, 62, h); }], tree: [120, 150, (s) => { stroke(s, [[0, 72], [0, 20]], 5); both_(s, join([circle(-20, 0, 30), circle(22, -2, 30), circle(0, -26, 34)], 5), C.leaf); }], pine: [90, 130, (s) => pine(s, 0, 62, 1.4, C.green)], snowpine: [90, 130, (s) => pine(s, 0, 62, 1.4, C.green, true)],
  house: [110, 100, (s) => house(s, 0, 46, 1.4, C.green)], rack: [130, 90, (s) => { for (const x of [-54, 0, 54]) stroke(s, [[x, 42], [x, -22]], 3); stroke(s, [[-60, -20], [60, -20]], 3); for (let i = 0; i < 9; i++) both_(s, poly([[-54 + i * 13, -24], [-44 + i * 13, -24], [-46 + i * 13, 16], [-54 + i * 13, 18]], 1), C.gold, 1); }], crates: [100, 80, (s) => { for (const [x, y] of [[-22, 20], [22, 20], [0, -14]]) { both_(s, box(x, y, 40, 32, 1), C.gold); stroke(s, [[x - 16, y - 12], [x + 16, y + 12]], 1.6); } }], tea: [150, 70, (s) => { both_(s, join([-54, -27, 0, 27, 54].map((x) => circle(x, 12, 22)), 4), C.leaf); for (const x of [-46, -18, 10, 38]) stroke(s, arc([[x, 8], [x + 4, 0], [x + 10, 4]]), 1.5, C.green); }],
  lamp: [50, 170, (s) => { stroke(s, [[0, 82], [0, -52]], 3.4); both_(s, box(0, -64, 22, 26, 3), C.gold); s.fill(poly([[-15, -76], [15, -76], [0, -84]], 1), C.black); }], drift: [130, 60, (s) => { const f = both(oval(0, 26, 58, 40), box(0, 4, 140, 46)); both_(s, f, '#fbf5e4'); }], flag: [60, 150, (s) => { stroke(s, [[-16, 72], [-16, -70]], 2.6); both_(s, poly([[-14, -68], [24, -60], [18, -10], [-14, -14]], 1), C.green); s.fill(circle(3, -40, 8), C.cream); }],
  fans: [130, 120, (s) => { for (const [x, c, up] of [[-34, C.green, 0], [0, C.gold, 1], [34, C.black, 0]] as [number, string, number][]) { ink(s, poly(curve([[x - 17, 56], [x - 13, 6], [x + 13, 6], [x + 17, 56]], 4), 2), c, 1); if (up) stroke(s, [[x + 10, 12], [x + 24, -26]], 4, C.skin); s.fill(circle(x, -8, 13.4), C.black); s.fill(circle(x, -7, 12), C.skin); ink(s, both(circle(x, -8, 13.5), box(x, -18, 40, 16)), C.black, 0); dot(s, x - 4, -5, 1.6); dot(s, x + 4, -5, 1.6); } }], umbrella: [100, 130, (s) => { ink(s, poly(curve([[-17, 62], [-13, 12], [13, 12], [17, 62]], 4), 2), C.black, 0); s.fill(circle(0, 2, 11), C.skin); stroke(s, [[14, 30], [14, -30]], 2); both_(s, both(circle(5, -16, 38), box(5, -38, 96, 44)), C.gold); }],
  granny: [100, 120, (s) => { stroke(s, [[-22, 54], [10, 14]], 2.6); stroke(s, [[10, 54], [-22, 14]], 2.6); stroke(s, [[-22, 14], [-24, -22]], 2.6); both_(s, poly(curve([[-20, 26], [-16, -18], [10, -18], [18, 26], [20, 50], [2, 50]], 4), 3), C.leaf); s.fill(circle(-2, -30, 14), C.black); s.fill(circle(-2, -30, 12.6), C.skin); ink(s, join([both(circle(-2, -30, 14), box(-2, -40, 40, 16)), circle(-8, -46, 7)]), '#fbf5e4', 0); dot(s, 4, -30, 1.7); stroke(s, [[12, 0], [30, -8]], 1.6); dot(s, 22, 4, 7, C.red); }], km: [60, 90, (s) => { stroke(s, [[0, 42], [0, 0]], 3); both_(s, box(0, -18, 48, 34, 2), C.cream); }],
  table: [150, 90, (s) => { both_(s, box(0, 6, 130, 10, 1), C.cream); for (const x of [-52, 52]) stroke(s, [[x, 10], [x, 42]], 3); for (let i = 0; i < 7; i++) both_(s, poly([[-54 + i * 17, -16], [-42 + i * 17, -16], [-44 + i * 17, 2], [-52 + i * 17, 2]], 1), i % 2 ? C.gold : '#fbf5e4', 1); }], rail: [260, 60, (s) => { stroke(s, [[-130, -10], [130, -10]], 4); stroke(s, [[-130, 8], [130, 8]], 2.4); for (let i = -3; i <= 3; i++) stroke(s, [[i * 42, -16], [i * 42, 26]], 4); }], line: [110, 210, (s) => { for (const x of [-44, 44]) stroke(s, [[x, 100], [x, -70]], 4); both_(s, box(0, -82, 104, 34, 2), C.green); for (let i = 0; i < 5; i++) for (let j = 0; j < 2; j++) if ((i + j) % 2) s.fill(box(-32 + i * 16, -90 + j * 16, 15, 15), C.cream); }],
};
for (const [k, [w, h, d]] of Object.entries(PROP)) put('p-' + k, w, h, d);
put('lee', 90, 110, (s) => { for (let i = 0; i < 3; i++) stroke(s, arc([[30 - i * 24, -42 + i * 7], [16 - i * 24, 0], [30 - i * 24, 42 - i * 7]]), 2.4 - i * 0.4, C.green); }); put('gust', 220, 16, (s) => stroke(s, arc([[-104, 2], [-40, -4], [30, 3], [104, -2]]), 2, C.green)); put('drop', 14, 40, (s) => stroke(s, [[5, -17], [-4, 17]], 1.6, C.green)); put('flake', 24, 24, (s) => dot(s, 0, 0, 5, '#fbf5e4')); put('shade', 100, 18, (s) => s.shadow(oval(0, 0, 40, 5), 0, 0, 3, 0.42, C.black)); put('steam', 26, 22, (s) => { const f = join([circle(-4, 2, 6), circle(5, 0, 7)], 2); s.fill(f, '#fffaf0'); key(s, f, 0.9, C.green); });

// ───────── The sash as a measure, small signs ─────────
const cloth = (s: Pic, w: number, h: number, c: string): void => { const p = rgb(c); s.fill(box(0, 0, w, h, 2), (x, y) => { const m = (Math.floor(x / 3) + Math.floor(y / 3)) % 2 ? 7 : -7, n = (noise(x * 0.4, y * 0.4) - 0.5) * 14; return [p[0] + m + n, p[1] + m + n, p[2] + m + n]; }); };
put('sash', 600, 52, (s) => { cloth(s, 596, 46, C.red); for (const y of [-19, 19]) s.fill(box(0, y, 596, 2), '#fbd9b8'); }); put('sash-pale', 600, 52, (s) => { cloth(s, 596, 46, '#f0c4ac'); for (const y of [-19, 19]) s.fill(box(0, y, 596, 2), '#fff3e2'); }); put('fringe', 40, 52, (s) => { for (let i = 0; i < 7; i++) stroke(s, [[-18, -21 + i * 7], [14 + ((i * 5) % 7), -21 + i * 7 + (i % 2 ? 2 : -2)]], 1.7, C.red); }); put('tick', 4, 60, (s) => s.fill(box(0, 0, 2.4, 58), C.black));
put('knot', 54, 54, (s) => { s.fill(line([[-4, 4], [-16, 20]], 5, 3.4), C.black); s.fill(line([[4, 4], [15, 21]], 5, 3.4), C.black); s.fill(line([[-4, 4], [-16, 20]], 3.6, 2.4), C.red); s.fill(line([[4, 4], [15, 21]], 3.6, 2.4), C.red); for (const d of [-1, 1]) both_(s, oval(d * 11, -6, 10, 8), C.red, 1.3); both_(s, circle(0, -2, 6.5), C.red, 1.3); }); put('knot-off', 54, 54, (s) => key(s, circle(0, 0, 9), 1.2, '#a59872'));
put('chair', 60, 60, (s) => { stroke(s, [[-16, 22], [12, -2]], 2.6); stroke(s, [[14, 22], [-14, -2]], 2.6); stroke(s, [[-14, -2], [-16, -24]], 2.6); both_(s, box(-1, -3, 32, 6, 1), C.leaf); });
for (const [k, c] of [['1', C.gold], ['2', '#c9c4b4'], ['3', '#b9743c']] as const) put('medal-' + k, 70, 80, (s) => { ink(s, poly([[-14, -38], [0, -38], [6, -8], [-8, -8]], 1), C.green, 0); ink(s, poly([[14, -38], [0, -38], [-6, -8], [8, -8]], 1), C.red, 0); both_(s, circle(0, 10, 23), c, 1.8); key(s, circle(0, 10, 17), 1); for (let i = 0; i < Number(k); i++) s.fill(box((i - (Number(k) - 1) / 2) * 7, 10, 3.4, 17), C.black); });
put('ours', 40, 34, (s) => { const f = poly([[-15, -12], [15, -12], [0, 13]], 2); both_(s, f, C.red, 1.6); }); put('ring', 70, 70, (s) => key(s, circle(0, 0, 24), 2, '#a59872')); put('star', 40, 40, (s) => both_(s, star(0, 1, 15), C.gold, 1.2)); put('lock', 60, 60, (s) => { key(s, both(circle(0, -8, 11), box(0, -20, 40, 24)), 2.8); s.fill(box(0, 9, 32, 25, 3), C.black); });
const I = (n: string, d: (s: Pic, c: string) => void): void => { put('i-' + n, 60, 60, (s) => d(s, C.cream)); put('k-' + n, 60, 60, (s) => d(s, C.black)); };
I('back', (s, c) => stroke(s, [[10, -15], [-9, 0], [10, 15]], 4.4, c)); I('next', (s, c) => stroke(s, [[-10, -15], [9, 0], [-10, 15]], 4.4, c)); I('pause', (s, c) => { s.fill(box(-9, 0, 9, 32, 2), c); s.fill(box(9, 0, 9, 32, 2), c); });
I('push', (s, c) => { for (const x of [-14, 6]) stroke(s, [[x - 5, -17], [x + 10, 0], [x - 5, 17]], 4.6, c); }); I('ease', (s, c) => { stroke(s, arc([[-20, 8], [-8, -4], [4, 8], [16, -4]]), 4.2, c); stroke(s, arc([[-16, -10], [-6, -18], [4, -10], [14, -18]]), 3, c); }); I('lane', (s, c) => { stroke(s, [[0, -18], [0, 18]], 4, c); for (const d of [-1, 1]) stroke(s, [[-9, d * 9], [0, d * 20], [9, d * 9]], 4, c); });
I('speed', (s, c) => { s.fill(ringed(circle(0, 2, 18), 2.6), c); stroke(s, [[0, 2], [9, -8]], 3, c); }); I('gas', (s, c) => { for (const [x, y, r] of [[-10, 8, 9], [6, 2, 12], [16, -14, 6]]) s.fill(ringed(circle(x, y, r), 2.4), c); }); I('up', (s, c) => { stroke(s, [[-21, 17], [19, -13]], 4.4, c); stroke(s, [[19, 17], [-21, 17]], 3, c); }); I('down', (s, c) => { stroke(s, [[-19, -13], [21, 17]], 4.4, c); stroke(s, [[-19, 17], [21, 17]], 3, c); }); I('pair', (s, c) => { for (const x of [-13, 9]) { s.fill(circle(x, -13, 6.6), c); stroke(s, [[x, -4], [x, 9], [x + 7, 20]], 4, c); stroke(s, [[x, 9], [x - 7, 19]], 4, c); } }); I('wind', (s, c) => { stroke(s, arc([[-20, -8], [4, -8], [14, -16], [6, -22]]), 3.4, c); stroke(s, arc([[-20, 4], [14, 4], [20, 12], [10, 17]]), 3.4, c); }); I('rest', (s, c) => { s.fill(cut(circle(-2, 0, 18), circle(8, -6, 15)), c); }); I('tired', (s, c) => { stroke(s, [[-14, -14], [4, -14], [-14, 6], [4, 6]], 3.6, c); stroke(s, [[8, 4], [18, 4], [8, 16], [18, 16]], 3, c); }); I('flat', (s, c) => stroke(s, [[-20, 6], [20, 6]], 4.4, c)); I('hill', (s, c) => { stroke(s, [[-22, 14], [-6, -10], [4, 4], [12, -6], [22, 14]], 3.6, c); });
put('finger', 70, 90, (s) => { const h = join([line([[-10, -34], [-8, 8]], 6.6), box(6, 16, 38, 30, 11), line([[-24, 4], [-12, 20]], 6)], 3); s.fill(grow(h, 2), C.black); s.fill(h, C.skin); for (const x of [3, 12, 20]) stroke(s, [[x, 4], [x, 14]], 1.4); }); put('sun', 460, 460, (s) => { for (let i = 0; i < 28; i++) { const a = (i * TAU) / 28; ink(s, poly([[Math.cos(a - 0.05) * 60, Math.sin(a - 0.05) * 60], [Math.cos(a - 0.09) * 222, Math.sin(a - 0.09) * 222], [Math.cos(a + 0.09) * 222, Math.sin(a + 0.09) * 222], [Math.cos(a + 0.05) * 60, Math.sin(a + 0.05) * 60]], 1), C.gold, 0); } }, 1);

// ───────── Label paper ─────────
const frame = (s: Pic, w: number, h: number, c: string, m = 14): void => { key(s, box(0, 0, w - m * 2, h - m * 2, 3), 2.4, c); key(s, box(0, 0, w - m * 2 - 16, h - m * 2 - 16, 1), 0.9, c); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const x = a * (w / 2 - m - 4), y = b * (h / 2 - m - 4); s.fill(circle(x, y, 11), c); s.fill(star(x, y, 9), C.cream); } };
const paper = (s: Pic, c: string, w = 1284, h = 724): void => { const p = rgb(c); s.fill(box(0, 0, w, h), (x, y) => { const n = (noise(x * 1.2, y * 1.2) - 0.5) * 12 + (noise(x * 0.04, y * 0.04) - 0.5) * 12 - 26 * cl(noise(x * 0.3 + 40, y * 0.3) * 6 - 5.1); return [p[0] + n, p[1] + n, p[2] + n]; }); };
// The three grounds of pages are wider and taller than the design: the frame stands inside them
put('desk', 1720, 960, (s) => { paper(s, C.cream, 1724, 964); frame(s, 1280, 720, C.green); }, 1); put('green', 1720, 960, (s) => { rays(s, 0, 60, '#1d4a3a', '#24563f', 30); frame(s, 1280, 720, C.gold); }, 1);
put('dawn', 1720, 960, (s) => { rays(s, 0, 40, C.cream, '#eebf62', 28); hills(s, (x) => 150 - per(x, 1.5, 1) * 26, C.leaf, 1730); hills(s, (x) => 210 - per(x, 2) * 14, C.green, 1730); frame(s, 1280, 720, C.green); }, 1);
put('cover', 1024, 1024, (s) => { rays(s, 0, 60, C.cream, '#eebf62', 28); hills(s, (x) => 250 - per(x, 1.5, 1) * 40, C.leaf, 1030); hills(s, (x) => 330, C.green, 1030); for (const [x, k] of [[-400, 2.2], [400, 2.6]]) pine(s, x, 340, k, C.leaf); s.fill(box(0, 400, 1030, 120), '#ead7ab'); s.fill(box(0, 342, 1030, 4), C.black); at(s, 'rival-0-4', 230, 220, 2); at(s, 'hatsu-0', -120, 210, 3); frame(s, 1024, 1024, C.red, 22); }, 1);
function at(s: Pic, name: string, x: number, y: number, k: number): void { const a = ART[name], t = new Pic(a.w, a.h, k * s.k); a.draw(t); const x0 = Math.round((x + s.w / 2) * s.k - t.width / 2), y0 = Math.round((y + s.h / 2) * s.k - t.height / 2); for (let j = 0; j < t.height; j++) for (let i = 0; i < t.width; i++) { const u = x0 + i, v = y0 + j, m = (j * t.width + i) * 4, al = t.px[m + 3]; if (al > 0 && u >= 0 && v >= 0 && u < s.width && v < s.height) s.put((v * s.width + u) * 4, t.px[m] / al, t.px[m + 1] / al, t.px[m + 2] / al, al); } }

// ───────── Drawn from numbers: the shape of a leg, the breath over a leg ─────────
/** A leg from the side; up to one and a half kilometres of climb fill the height. */
export function profile(l: { m: number; shape: { to: number; s: number }[] }, w: number, h: number): Art {
  const pts: [number, number][] = [[0, 0]]; let a = 0, y = 0; for (const q of l.shape) { y += (q.s * (q.to - a)) / 1000; a = q.to; pts.push([a, y]); } const lo = Math.min(...pts.map((p) => p[1])), hi = Math.max(...pts.map((p) => p[1])), flat = hi - lo < 0.01, tall = Math.max(0.7, hi - lo), k = (w - 30) / l.m;
  return { w, h, k: 2, draw: (s) => { const q = pts.map(([m, v]): [number, number] => [-w / 2 + 15 + m * k, h * 0.3 - ((flat ? 0 : v - lo) / tall) * h * 0.62]), b = h / 2 - 5; s.fill(poly([...q, [w / 2 - 15, b], [-w / 2 + 15, b]], 0), C.leaf); for (let i = 1; i < q.length; i++) s.fill(line([q[i - 1], q[i]], i && l.shape[i - 1].s > 0 ? 3.4 : 2.4), l.shape[i - 1].s > 0 ? C.black : C.green); } };
}
/** Breath left at every fiftieth of the way. */
export function curveOf(t: number[], w: number, h: number): Art {
  return { w, h, k: 2, draw: (s) => { const n = Math.max(1, t.length - 1), p = t.map((v, i): [number, number] => [-w / 2 + 4 + (i / n) * (w - 8), h / 2 - 5 - v * (h - 12)]); s.fill(box(0, 0, w - 4, h - 2, 1), '#e4d3a5'); if (p.length > 1) { s.fill(poly([...p, [w / 2 - 4, h / 2 - 4], [-w / 2 + 4, h / 2 - 4]], 0), C.red); s.fill(line(p, 1.6), C.black); } s.fill(box(0, h / 2 - 3, w - 4, 2), C.black); } };
}

// ───────── Buttons and sheets ─────────
export function plate(kind: string, w: number, h: number): Art {
  const c = ({ main: C.red, quiet: C.green, gold: C.gold, round: C.green, card: '#fbf0d6', on: C.gold, off: '#d8c79c', sheet: C.cream, tag: C.green, say: '#fbf5e4', pad: C.green } as Record<string, string>)[kind] ?? C.cream, m = 8, big = w * h > 200000, dark = ['main', 'quiet', 'round', 'tag', 'pad'].includes(kind);
  return { w: w + m * 2, h: h + m * 2, k: big ? 1 : 1.6, draw: (s) => {
    const r = kind === 'round' || kind === 'pad' ? 14 : 4, f = box(0, 0, w - 4, h - 4, r); s.shadow(f, 2, 4, 3, 0.35, '#1d1a17'); if (kind === 'sheet') { const p = rgb(c); s.fill(f, (x, y) => { const n = (noise(x * 1.2, y * 1.2) - 0.5) * 11 + (noise(x * 0.04, y * 0.04) - 0.5) * 10; return [p[0] + n, p[1] + n, p[2] + n]; }); } else ink(s, f, c, 1.4, 0.7);
    key(s, f, 1.7); if (kind !== 'tag' && w > 60 && h > 44) key(s, box(0, 0, w - 16, h - 16, Math.max(1, r - 4)), 1, dark ? C.cream : kind === 'sheet' ? C.green : '#a8935c');
  } };
}
// A screen wider or taller than the design sees more: the edge of these goes on as its own mirror image
for (const n in ART) { if (n.startsWith('sky-')) ART[n].grow = [220, 120, 0]; }
ART['road'].grow = [130, 0, 0];
