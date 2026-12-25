// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// A floor of small stones: lime white, terracotta, olive and sea blue, a little ochre, the joints between them in sight.
import { both, box, circle, curve, cut, grow, join, line, mix, move, oval, Pic, poly, rgb, ringed, soft, type Fill, type Shape } from './brush';

export const C = { ink: '#2c2520', lime: '#f1ead9', clay: '#c4532c', olive: '#7c8636', sea: '#1d5f88', ochre: '#e3a432', skin: '#e4b48f' };
/** Files that take the place of a painted picture: name → path under assets/. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Pic) => void; /** How much the picture is carried on beyond its size: at each side, above, below. */ grow?: [number, number, number] }
export const STYLE = {
  ink: C.ink, dim: '#2c2520a8', ring: C.ochre, digits: false, least: 25, broad: 1.3,
  buttons: {
    main: { ink: C.lime, font: 'sign', lift: 0 }, quiet: { ink: C.ink, font: 'sign', lift: 0 }, blue: { ink: C.lime, font: 'sign', lift: 0 }, off: { ink: '#857b6c', font: 'sign', lift: 0 }, round: { ink: C.ink, font: 'sign' }, card: { ink: C.ink, font: 'body' }, on: { ink: C.ink, font: 'body' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};
type P2 = [number, number];
export const ART: Record<string, Art> = {};
const put = (n: string, w: number, h: number, draw: (s: Pic) => void, k = 2): void => { ART[n] = { w, h, k, draw }; };
const hh = (a: number, b: number): number => { let q = Math.imul(a + 11, 374761393) + Math.imul(b + 5, 668265263); q = Math.imul(q ^ (q >>> 13), 1274126177); return ((q ^ (q >>> 16)) >>> 0) / 4294967296; };
const ln = (s: Pic, p: P2[], r: number, c: string | Fill, a = 1): void => { for (let i = 1; i < p.length; i++) s.fill(line([p[i - 1], p[i]], r), c, a); };
const JOINT = rgb('#b3a58c');
type Paint = string | ((x: number, y: number) => string);
const tones = new Map<string, [number, number, number]>(), tone = (n: string): [number, number, number] => { let v = tones.get(n); if (!v) { v = rgb(n) as [number, number, number]; tones.set(n, v); } return v; };
/** Small stones of a colour, laid almost in rows; every stone a little different. `joint` 0 to 1: how plain the joints are to see. */
const stones = (c: Paint, cell = 9, seed = 1, joint = 1, loose = 0.34, vary = 0.26): Fill => (x, y) => {
  const j = Math.floor(y / cell), i = Math.floor(x / cell); let a = 1e9, b = 1e9, ci = 0, cj = 0, sx = 0, sy = 0;
  for (let v = j - 1; v <= j + 1; v++) for (let u = i - 1; u <= i + 1; u++) { const px = (u + 0.5 + (v & 1 ? 0.22 : -0.22) + (hh(u + seed * 31, v) - 0.5) * loose) * cell, py = (v + 0.5 + (hh(u, v + seed * 57) - 0.5) * loose) * cell, d = Math.max(Math.abs(px - x), Math.abs(py - y)) * 0.75 + Math.hypot(px - x, py - y) * 0.25; if (d < a) { b = a; a = d; ci = u; cj = v; sx = px; sy = py; } else if (d < b) b = d; }
  const e = (b - a) / 2, q = tone(typeof c === 'string' ? c : c(sx, sy)), r = hh(ci + 7, cj + seed), m = 1 - vary / 2 + r * vary + (soft(x / 9, y / 9) - 0.5) * 0.08 + (e < cell * 0.17 && y < sy && joint > 0.3 ? 0.07 : 0), w = Math.max(0, m - 1) * 0.8, n = Math.min(1, m);
  const t = e < cell * 0.055 ? joint : e < cell * 0.1 ? joint * 0.5 : 0; return [0, 1, 2].map((k) => { const p = Math.min(255, q[k] * n + (255 - q[k]) * w); return p + (JOINT[k] - p) * t * 0.85; }) as [number, number, number];
};
/** A shape of stones with one row of dark stones round it. */
const g = (s: Pic, q: Shape, c: Paint, o: { cell?: number; seed?: number; rim?: string | null; r?: number } = {}): void => { const { cell = 7, seed = 2, rim = C.ink, r = 3 } = o; if (rim) s.fill(grow(q, r), stones(rim, 6, seed + 3, 0.7, 0.2)); s.fill(q, stones(c, cell, seed)); };
const star = (x: number, y: number, r: number, n = 5, deep = 0.45): Shape => { const p: P2[] = []; for (let i = 0; i < n * 2; i++) { const a = -1.5708 + (i * 3.14159) / n, q = i % 2 ? r * deep : r; p.push([x + Math.cos(a) * q, y + Math.sin(a) * q]); } return poly(p); };
const pale = (c: string, t = 0.5): string => mix(c, C.lime, t), deep = (c: string, t = 0.35): string => mix(c, C.ink, t);

// ───────── The pieces ─────────
/** Six shapes nobody mistakes for another, each about 60 by 66. */
const SHAPE: ((s: Pic, c: string) => void)[] = [
  () => undefined,
  // Soldier: round helmet, round shoulders
  (s, c) => { g(s, poly(curve([[-25, 28], [-22, 8], [-8, 0], [8, 0], [22, 8], [25, 28]], 5)), c); g(s, circle(0, -12, 14), C.skin, { cell: 6 }); g(s, both(circle(0, -14, 17), box(0, -26, 50, 22)), c); ln(s, [[-5, -9], [-5, -7]], 1.8, C.ink); ln(s, [[5, -9], [5, -7]], 1.8, C.ink); },
  // Horse: neck and head to the left
  (s, c) => { g(s, poly(curve([[-20, 30], [-10, 6], [-14, -4], [-28, 2], [-32, -8], [-14, -26], [-2, -34], [2, -25], [18, -14], [25, 8], [24, 30]], 5)), c); ln(s, curve([[6, -24], [17, -10], [20, 8], [18, 24]], 5, false), 3.4, C.ochre); s.fill(circle(-10, -14, 2.8), C.lime); s.fill(circle(-10, -14, 1.5), C.ink); },
  // Elephant: two great ears, a trunk
  (s, c) => { for (const d of [-1, 1]) g(s, oval(d * 22, -8, 14, 19), pale(c, 0.25)); g(s, join([circle(0, -8, 18), line([[0, 0], [-1, 18], [8, 28]], 7, 5)], 10), c); for (const d of [-1, 1]) { s.fill(circle(d * 8, -12, 2.6), C.lime); s.fill(circle(d * 8, -12, 1.4), C.ink); ln(s, [[d * 9, 8], [d * 14, 17]], 2.6, C.lime); } },
  // Tower: battlements and a gate
  (s, c) => { g(s, poly([[-24, 30], [-18, -12], [-24, -14], [-24, -34], [-13, -34], [-13, -25], [-5, -25], [-5, -34], [5, -34], [5, -25], [13, -25], [13, -34], [24, -34], [24, -14], [18, -12], [24, 30]]), c); g(s, both(join([circle(0, 14, 8), box(0, 24, 16, 20)]), box(0, 10, 40, 40)), C.ink, { rim: null, cell: 6 }); ln(s, [[-15, -9], [15, -9]], 1.8, C.ochre); },
  // Cow: wide horns, a pale muzzle
  (s, c) => { for (const d of [-1, 1]) { g(s, poly(curve([[d * 12, -16], [d * 27, -18], [d * 31, -36], [d * 35, -18], [d * 24, -6], [d * 12, -6]], 4)), C.lime, { cell: 6 }); g(s, oval(d * 22, -1, 9, 5), c); } g(s, poly(curve([[-16, -16], [16, -16], [17, 4], [11, 24], [-11, 24], [-17, 4]], 5)), c); g(s, oval(0, 19, 15, 10), C.lime, { cell: 6, r: 2 }); for (const d of [-1, 1]) { s.fill(circle(d * 8, -3, 2.4), C.lime); s.fill(circle(d * 8, -3, 1.4), C.ink); s.fill(circle(d * 5, 19, 1.8), C.ink); } },
  // Clown: a pointed hat with a ball, a wide smile
  (s, c) => { g(s, circle(0, 10, 18), C.skin, { cell: 6 }); g(s, poly([[-22, 2], [5, -36], [22, 2]], 2), (x, y) => ((x * 0.6 + y + 60) % 16 < 8 ? c : C.ochre)); g(s, circle(6, -34, 5), C.lime, { cell: 5, r: 2 }); for (const d of [-1, 1]) { s.fill(circle(d * 7, 10, 2), C.ink); g(s, circle(d * 20, 22, 6), c, { cell: 5, r: 2 }); } ln(s, curve([[-9, 17], [0, 23], [9, 17]], 4, false), 1.8, C.ink); },
];
const PRICES = [0, 1, 3, 3, 4, 5, 0], baseOf = (blue: boolean, r: number): Shape => (blue ? circle(0, 0, r) : box(0, 0, r * 1.82, r * 1.82, 7));
for (const [side, c] of [['b', C.sea], ['r', C.clay]] as [string, string][]) for (let k = 1; k < 7; k++) put(`p-${side}-${k}`, 106, 106, (s) => {
  const b = baseOf(side === 'b', 48); s.shadow(b, 1, 3, 5, 0.4, '#2c2520'); s.fill(b, stones(deep(c, 0.12), 7.5, k, 0.8)); s.fill(grow(b, -7), stones(pale(c, 0.86), 6.5, k + 9, 0.55, 0.3, 0.1)); const t = shifted(s, 0, -2); SHAPE[k](t, c);
  const n = PRICES[k]; for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * 12; s.fill(circle(x, 41, 5), C.ink); s.fill(circle(x, 41, 3.6), C.ochre); }
}, 2.2);
/** The same picture, drawn moved. */
function shifted(s: Pic, dx: number, dy: number): Pic { return Object.assign(Object.create(s) as Pic, { fill: (q: Shape, f: Fill, a?: number) => s.fill(move(q, dx, dy), typeof f === 'string' ? f : (x: number, y: number, d: number) => f(x - dx, y - dy, d), a) }); }
for (const [n, blue] of [['halo-b', true], ['halo-r', false]] as [string, boolean][]) put(n, 124, 124, (s) => { const b = baseOf(blue, 52); s.shadow(b, 0, 0, 9, 0.75, C.ochre); s.fill(grow(b, 4.5), C.ink); s.fill(grow(b, 3), stones('#ffc74a', 7, 4, 0.5)); });
put('gilt', 106, 106, (s) => { for (const [x, y, r] of [[-36, -34, 13], [38, -26, 10], [32, 36, 9]] as [number, number, number][]) { s.fill(star(x, y, r + 3, 4, 0.36), C.ink); s.fill(star(x, y, r, 4, 0.36), '#ffcb4d'); } s.fill(circle(-34, 34, 17), C.ink); s.fill(circle(-34, 34, 14.5), stones(C.ochre, 6, 3, 0.5)); ln(s, [[-40, 29], [-28, 40]], 1.8, C.ink); ln(s, [[-28, 29], [-40, 40]], 1.8, C.ink); });
put('mine', 108, 108, (s) => { s.fill(box(0, 0, 104, 104, 4), stones((x, y) => (Math.abs(x) > 41 || Math.abs(y) > 41 ? deep(C.ochre, 0.15) : pale(C.ochre, 0.45)), 10, 5, 0.9)); g(s, circle(0, 0, 26), deep(C.ochre, 0.62), { cell: 7 }); for (const [x, y] of [[-8, 5], [7, 8], [1, -7]]) g(s, circle(x, y, 6), C.ochre, { cell: 5, r: 1.6 }); });
put('mine-on', 124, 124, (s) => { const b = box(0, 0, 104, 104, 4); s.shadow(b, 0, 0, 9, 0.8, '#ffb52b'); s.fill(cut(grow(b, 5), grow(b, -6)), stones('#ffc74a', 9, 3, 0.6)); });
put('rock', 108, 108, (s) => { const b = poly(curve([[-40, 26], [-44, -4], [-26, -34], [2, -40], [30, -30], [44, 0], [38, 28], [0, 38]], 5)); s.shadow(b, 2, 5, 6, 0.45, '#2c2520'); g(s, b, (x, y) => (y < -10 + x * 0.2 ? mix(C.lime, C.ink, 0.28) : y < 16 ? mix(C.lime, C.ink, 0.42) : mix(C.lime, C.ink, 0.55)), { cell: 11 }); });
put('dot', 60, 60, (s) => { s.fill(circle(0, 0, 18), C.ink, 0.85); s.fill(circle(0, 0, 14.5), stones('#9fb03c', 7, 2, 0.5)); });
put('take', 120, 120, (s) => { for (const d of [0, 90, 180, 270]) { const q = move(poly([[-54, -54], [-22, -54], [-30, -44], [-44, -44], [-44, -30], [-54, -22]], 2), 0, 0, d); s.fill(grow(q, 2), C.ink); s.fill(q, stones('#d8411d', 7, 2, 0.4)); } });
put('threat', 60, 60, (s) => { s.fill(circle(0, 0, 15), C.ink, 0.8); s.fill(circle(0, 0, 12), stones(C.clay, 7, 2, 0.5)); s.fill(box(0, 0, 13, 4), C.lime); });
put('cursor', 124, 124, (s) => { const b = box(0, 0, 106, 106, 6); s.fill(ringed(b, 6), C.ink); s.fill(ringed(b, 3.8), C.lime); });
put('dash', 22, 14, (s) => { s.fill(box(0, 0, 20, 12, 3), C.ink); s.fill(box(0, 0, 15, 7, 2), C.lime); }); put('dash-good', 22, 14, (s) => { s.fill(box(0, 0, 20, 12, 3), C.ink); s.fill(box(0, 0, 15, 7, 2), '#b9cc4a'); });
put('head', 44, 44, (s) => { const p = poly([[-13, -15], [17, 0], [-13, 15]], 2); s.fill(grow(p, 3), C.ink); s.fill(p, C.lime); }); put('head-good', 44, 44, (s) => { const p = poly([[-13, -15], [17, 0], [-13, 15]], 2); s.fill(grow(p, 3), C.ink); s.fill(p, '#b9cc4a'); });

// ───────── The board: five floors ─────────
export const FLOORS: [string, string, string][] = [[C.lime, mix(C.lime, C.olive, 0.24), C.olive], [mix(C.lime, C.clay, 0.08), mix(C.lime, C.clay, 0.3), C.clay], [mix(C.lime, C.sea, 0.05), mix(C.lime, C.sea, 0.27), C.sea], [mix(C.lime, C.ochre, 0.1), mix(C.lime, C.ochre, 0.42), deep(C.ochre, 0.3)], [mix(C.lime, C.ink, 0.04), mix(C.lime, C.ink, 0.23), deep(C.ink, 0)]];
FLOORS.forEach(([a, b, e], n) => put('board-' + n, 708, 708, (s) => {
  s.fill(box(0, 0, 708, 708, 6), stones(C.ink, 9, 2, 0.6)); s.fill(box(0, 0, 696, 696, 3), stones((x, y) => { const q = Math.max(Math.abs(x), Math.abs(y)), t = Math.abs(x) > Math.abs(y) ? y : x; return q > 339 ? C.lime : Math.floor((t + 756) / 27) % 2 ? e : C.lime; }, 7, 6, 0.8, 0.16)); s.fill(box(0, 0, 654, 654), C.ink);
  s.fill(box(0, 0, 648, 648), stones((x, y) => ((Math.floor((x + 324) / 108) + Math.floor((y + 324) / 108)) % 2 ? a : b), 12, 3, 0.62, 0.26, 0.12)); for (let i = 1; i < 6; i++) { s.fill(box(-324 + i * 108, 0, 2.6, 648), C.ink, 0.42); s.fill(box(0, -324 + i * 108, 648, 2.6), C.ink, 0.42); }
}, 1.5));

// ───────── People: you, eight opponents, the second player ─────────
type Look = { skin: string; coat: string; hair?: string; back?: (s: Pic) => void; hat?: (s: Pic) => void; over?: (s: Pic) => void; beard?: string; brow?: number; ground: string };
const hair = (c: string, long = 0): ((s: Pic) => void) => (s) => { g(s, join([circle(0, -10, 34), ...(long ? [box(0, 14, 66, long, 12)] : [])]), c, { cell: 7 }); };
const wrap = (c: string): ((s: Pic) => void) => (s) => g(s, both(circle(0, -10, 34), box(0, -34, 90, 28)), c);
const brim = (c: string, w: number, top: P2[], band = C.clay): ((s: Pic) => void) => (s) => { g(s, poly(top, 3), c); g(s, oval(0, -27, w, 8), c); s.fill(box(0, -34, 40, 5), band); };
const plume = (c: string): ((s: Pic) => void) => (s) => { g(s, poly(curve([[-30, -30], [-26, -52], [0, -62], [26, -52], [30, -30], [16, -40], [-16, -40]], 5)), c); g(s, both(circle(0, -8, 33), box(0, -32, 90, 34)), C.ochre); g(s, box(0, -16, 7, 24, 2), C.ochre, { cell: 6 }); };
export const PEOPLE: Look[] = [
  { skin: C.skin, coat: C.olive, hat: plume(C.olive), ground: pale(C.ochre, 0.55) },
  { skin: C.skin, coat: C.ochre, hair: C.clay, hat: wrap(C.lime), over: (s) => { ln(s, [[36, 58], [36, 6]], 2.4, C.ink); g(s, circle(36, -4, 12), (x, y) => ((Math.atan2(y + 4, x - 36) * 2.4 + 20) % 2 < 1 ? C.clay : C.lime), { cell: 5 }); }, ground: pale(C.sea, 0.55) },
  { skin: deep(C.skin, 0.22), coat: C.sea, beard: deep(C.ink, 0), hat: brim(mix(C.ochre, C.lime, 0.35), 47, [[-20, -30], [0, -58], [20, -30]]), ground: pale(C.olive, 0.5) },
  { skin: deep(C.skin, 0.12), coat: mix(C.clay, C.ink, 0.35), hat: (s) => { g(s, both(circle(0, -12, 35), box(0, -36, 90, 32)), C.olive); g(s, circle(0, -36, 9), '#ffd873', { cell: 5 }); }, brow: 1, ground: pale(C.ink, 0.66) },
  { skin: C.skin, coat: mix(C.lime, C.ink, 0.35), hair: mix(C.lime, C.ink, 0.5), back: hair(mix(C.lime, C.ink, 0.5), 44), hat: wrap(C.clay), brow: 1, ground: pale(C.olive, 0.3) },
  { skin: deep(C.skin, 0.36), coat: C.clay, hat: (s) => { g(s, oval(0, -36, 38, 20), C.lime); g(s, oval(8, -44, 26, 12), C.lime, { cell: 6 }); g(s, circle(0, -32, 7), C.clay, { cell: 5 }); }, beard: C.ink, ground: pale(C.ochre, 0.3) },
  { skin: C.skin, coat: C.lime, hair: C.ink, back: hair(C.ink, 40), hat: (s) => { g(s, both(circle(0, -10, 34), box(0, -36, 90, 26)), C.ink, { rim: null }); for (const [x, y] of [[-24, -34], [-9, -42], [9, -42], [24, -34]]) g(s, circle(x, y, 8), x % 2 ? C.clay : C.ochre, { cell: 5, r: 1.6 }); }, ground: pale(C.sea, 0.35) },
  { skin: deep(C.skin, 0.16), coat: mix(C.ochre, C.ink, 0.4), beard: C.lime, hat: (s) => { g(s, poly(curve([[-38, -14], [-26, -46], [0, -58], [26, -46], [38, -14], [0, -26]], 5)), mix(C.lime, C.ochre, 0.3)); }, ground: pale(C.sea, 0.7) },
  { skin: C.skin, coat: C.ink, hair: C.lime, back: hair(C.lime), over: (s) => { for (const d of [-12, 12]) s.fill(ringed(circle(d, -4, 10), 1.8), C.ink); ln(s, [[-3, -4], [3, -4]], 1.8, C.ink); ln(s, [[22, -26], [50, -44]], 3.4, C.ink); ln(s, [[24, -27], [48, -43]], 1.8, C.lime); }, brow: 1, ground: pale(C.clay, 0.45) },
  { skin: deep(C.skin, 0.1), coat: C.clay, hat: plume(C.lime), ground: pale(C.olive, 0.55) },
];
/** n quiet, y pleased, x cross. */
export type Face = 'n' | 'y' | 'x';
const person = (s: Pic, i: number, f: Face): void => {
  const q = PEOPLE[i], disc = circle(0, 0, 62); s.fill(circle(0, 0, 67), stones(C.ink, 8, 2, 0.7)); s.fill(disc, stones(q.ground, 10, i, 0.7)); const t = Object.assign(Object.create(s) as Pic, { fill: (a: Shape, c: Fill, al?: number) => s.fill(a, c, al, disc) }); if (q.back) q.back(t);
  g(t, poly(curve([[-50, 70], [-44, 44], [-14, 30], [14, 30], [44, 44], [50, 70]], 5)), q.coat, { cell: 8 }); if (!q.back && q.hair) hair(q.hair)(t); g(t, oval(0, -1, 27, 30), q.skin, { cell: 7, seed: i }); if (q.beard) g(t, poly(curve([[-27, 0], [-20, 10], [0, 13], [20, 10], [27, 0], [22, 30], [0, 44], [-22, 30]], 5)), q.beard, { cell: 7 });
  const e = f === 'x' ? -2 : 0; for (const d of [-1, 1]) { const x = d * 11; if (f === 'y') ln(t, curve([[x - 6, -3], [x, -9], [x + 6, -3]], 4, false), 2.4, C.ink); else { t.fill(circle(x, -4, 4.6), C.lime); t.fill(circle(x + e, -4 + (f === 'x' ? 1 : 0), 2.8), C.ink); } if (f === 'x') ln(t, [[x + d * 7, -15], [x - d * 5, -10]], 2.2, C.ink); else if (q.brow) ln(t, [[x - 7, -13], [x + 7, -13]], 2.2, q.hair ?? C.ink); }
  ln(t, [[0, 0], [-2, 7], [2, 8]], 1.4, deep(q.skin, 0.4)); if (f === 'y') { t.fill(both(circle(0, 12, 10), box(0, 19, 30, 14)), C.ink); t.fill(both(circle(0, 12, 7), box(0, 19, 30, 10)), C.lime); } else if (f === 'x') ln(t, curve([[-8, 19], [0, 15], [8, 19]], 4, false), 2.2, C.ink); else ln(t, curve([[-8, 16], [0, 18], [8, 16]], 4, false), 2.2, C.ink); if (q.hat) q.hat(t); if (q.over) q.over(t);
};
PEOPLE.forEach((_, i) => { for (const f of ['n', 'y', 'x'] as Face[]) put(`f-${i}-${f}`, 136, 136, (s) => person(s, i, f), 1.8); });

// ───────── Signs ─────────
const icon = (n: string, draw: (s: Pic) => void, w = 64, h = 64): void => put(n, w, h, draw);
const arrow = (d: number): ((s: Pic) => void) => (s) => ln(s, [[-d * 6, -13], [d * 7, 0], [-d * 6, 13]], 3.6, C.ink);
icon('i-back', (s) => { ln(s, [[14, 0], [-14, 0]], 3.6, C.ink); ln(s, [[-3, -12], [-15, 0], [-3, 12]], 3.6, C.ink); }); icon('k-next', arrow(1)); icon('k-prev', arrow(-1)); icon('tick', (s) => { ln(s, [[-15, 0], [-4, 12], [16, -12]], 6.4, C.ink); ln(s, [[-15, 0], [-4, 12], [16, -12]], 3.6, '#9fb03c'); });
icon('coin', (s) => { g(s, circle(0, 0, 22), C.ochre, { cell: 7 }); s.fill(ringed(circle(0, 0, 13), 1.6), C.ink); s.fill(box(0, 0, 6, 12, 2), C.ink); }); icon('purse', (s) => { g(s, poly(curve([[-11, -12], [-24, 8], [-20, 25], [20, 25], [24, 8], [11, -12]], 5)), C.clay); g(s, poly([[-14, -25], [14, -25], [8, -13], [-8, -13]], 2), deep(C.clay, 0.2)); ln(s, [[-11, -12], [11, -12]], 2.6, C.ochre); g(s, circle(0, 9, 8), C.ochre, { cell: 5, r: 1.8 }); });
const foot = (s: Pic, c: string): void => { for (const [x, y, r] of [[-9, 6, -8], [10, -6, 8]]) { const q = move(join([oval(0, 6, 7, 10), oval(0, -9, 8, 7)], 4), x, y, r); s.fill(grow(q, 2.4), C.ink); s.fill(q, stones(c, 6, 2, 0.4)); } }; icon('foot', (s) => foot(s, '#ffc74a')); icon('foot-off', (s) => foot(s, mix(C.lime, C.ink, 0.4)));
icon('spade', (s) => { ln(s, [[14, -24], [-4, 4]], 4.6, C.ink); ln(s, [[14, -24], [-4, 4]], 2.6, C.ochre); ln(s, [[7, -27], [21, -19]], 4, C.ink); g(s, move(poly([[-11, -10], [11, -10], [11, 6], [0, 18], [-11, 6]], 2), -9, 12, 33), mix(C.lime, C.ink, 0.35)); }); icon('gilt-i', (s) => { g(s, move(box(0, 0, 34, 34, 3), 0, 0, 10), C.ochre); s.fill(star(0, 0, 13, 4, 0.36), C.lime); }); icon('extra', (s) => { g(s, box(0, 0, 32, 46, 3), C.lime, { cell: 8 }); for (const y of [-13, -5]) ln(s, [[-9, y], [9, y]], 1.6, C.ink); g(s, circle(4, 11, 8), C.clay, { cell: 5, r: 1.6 }); ln(s, [[4, 7], [4, 15]], 1.6, C.lime); ln(s, [[0, 11], [8, 11]], 1.6, C.lime); });
icon('none', (s) => { s.fill(ringed(circle(0, 0, 18), 3.2), mix(C.lime, C.ink, 0.45)); ln(s, [[-12, 12], [12, -12]], 3.2, mix(C.lime, C.ink, 0.45)); }); icon('i-duo', (s) => { for (const [x, c] of [[-13, C.sea], [13, C.clay]] as [number, string][]) { g(s, poly(curve([[x - 13, 24], [x - 10, 6], [x + 10, 6], [x + 13, 24]], 4)), c, { cell: 6, r: 2 }); g(s, circle(x, -7, 9), C.skin, { cell: 5, r: 2 }); } }); icon('i-shop', (s) => { g(s, box(0, 10, 40, 28), C.lime, { r: 2 }); g(s, poly([[-25, -4], [-19, -22], [19, -22], [25, -4]]), (x) => (Math.floor((x + 30) / 10) % 2 ? C.clay : C.lime), { cell: 6, r: 2 }); }); icon('i-week', (s) => { g(s, box(0, 2, 44, 40, 3), C.lime, { cell: 8, r: 2.4 }); s.fill(box(0, -13, 44, 11), stones(C.clay, 6, 2, 0.5)); for (const x of [-11, 11]) ln(s, [[x, -24], [x, -14]], 2.6, C.ink); g(s, star(0, 8, 11), C.ochre, { cell: 5, r: 1.6 }); }); icon('lock', (s) => { s.fill(ringed(both(circle(0, -8, 11), box(0, -16, 40, 18)), 3.4), C.ink); g(s, box(0, 8, 32, 24, 3), C.ochre); s.fill(circle(0, 8, 4), C.ink); }); icon('iou', (s) => { g(s, poly([[-19, -24], [19, -24], [19, 24], [10, 18], [0, 24], [-10, 18], [-19, 24]], 1), C.lime, { cell: 9, r: 2.2 }); for (const y of [-12, -3]) ln(s, [[-11, y], [11, y]], 1.6, C.ink); s.fill(circle(5, 9, 5), C.clay); }); icon('star', (s) => g(s, star(0, 2, 22), C.ochre)); icon('swap', (s) => { for (const d of [-1, 1]) { ln(s, curve([[-d * 20, d * 4], [-d * 14, -d * 14], [d * 4, -d * 18], [d * 16, -d * 8]], 5, false), 3.4, C.ink); s.fill(poly([[d * 22, -d * 14], [d * 20, d * 4], [d * 6, -d * 4]], 1), C.ink); } }); icon('tea', (s) => { g(s, poly(curve([[-20, -2], [16, -2], [11, 20], [-14, 20]], 3)), C.sea); s.fill(ringed(circle(18, 7, 7), 2.4), C.ink); for (const x of [-10, 0, 10]) ln(s, curve([[x, -10], [x + 3, -16], [x, -23]], 4, false), 1.8, C.ink); });

// ───────── Pages ─────────
/** Draws other pictures into this one, `k` times as large. */
const stamp = (s: Pic, n: string, x: number, y: number, k: number, deg = 0): void => { const a = ART[n], q = new Pic(a.w, a.h, 1.6 * k * s.k / 1.5); a.draw(q); const f = Math.cos(deg * 0.01745), e = Math.sin(deg * 0.01745); s.fill(move(box(0, 0, a.w * k, a.h * k), x, y, deg), (u, v) => { const X = ((u - x) * f + (v - y) * e) / k, Y = ((v - y) * f - (u - x) * e) / k, i = Math.floor((X + a.w / 2) * q.k), j = Math.floor((Y + a.h / 2) * q.k); if (i < 0 || j < 0 || i >= q.width || j >= q.height) return [0, 0, 0, 0]; const o = (j * q.width + i) * 4, al = q.px[o + 3]; return al > 0 ? [q.px[o] / al, q.px[o + 1] / al, q.px[o + 2] / al, al] : [0, 0, 0, 0]; }); };
/** The ground of all upright pages: lime stones in a border of points. It goes on beyond the border, for screens that see more than the design. */
const ground = (s: Pic, a: string, b: string, edge = true): void => { s.fill(box(0, 0, 964, 1684), stones((x, y) => { if (!edge) return hh(Math.round(x / 60), Math.round(y / 60)) > 0.86 ? b : a; const q = Math.abs(y), u = Math.abs(x); if (q > 648 || u > 368) return hh(Math.round(x / 90) + 4, Math.round(y / 90)) > 0.84 ? b : a; if (q > 632 || u > 352) return C.clay; if (q > 586 && q < 628) return Math.abs((((x + 720) % 60) / 60) * 2 - 1) * 42 > q - 586 ? C.sea : C.lime; return hh(Math.round(x / 90) + 4, Math.round(y / 90)) > 0.84 ? b : a; }, 14, 4, 0.75, 0.32, 0.13)); };
put('hall', 960, 1680, (s) => { s.fill(box(0, 0, 964, 1684), stones((x, y) => (Math.abs(Math.abs(x) - 361) < 7 ? C.ink : hh(Math.round(x / 70), Math.round(y / 70)) > 0.8 ? mix(C.olive, C.ink, 0.5) : mix(C.olive, C.ink, 0.42)), 15, 4, 0.5, 0.3, 0.14)); }, 1.1);
put('page', 960, 1680, (s) => ground(s, C.lime, mix(C.lime, C.ochre, 0.25)), 1.1);
put('front', 960, 1680, (s) => { ground(s, mix(C.sea, C.lime, 0.1), mix(C.sea, C.lime, 0.24)); const t = circle(0, 60, 236); s.fill(grow(t, 10), stones(C.ink, 10, 3, 0.6)); s.fill(t, stones((x, y) => { const r = Math.hypot(x, y - 60); return r > 214 ? C.ochre : r > 200 ? C.ink : ((Math.floor((x + 600) / 66) + Math.floor((y + 600 - 60) / 66)) % 2 ? C.lime : mix(C.lime, C.olive, 0.3)); }, 12, 3, 0.7)); for (const [n, x, y] of [['p-r-4', -66, 0], ['p-r-1', 66, -40], ['p-b-2', 66, 90], ['p-b-1', -80, 128], ['p-r-5', 0, -90]] as [string, number, number][]) stamp(s, n, x, y, 1.12); stamp(s, 'f-0-y', -214, 296, 1.55); stamp(s, 'f-8-x', 214, -178, 1.55); for (const d of [-1, 1]) { const a: P2[] = []; for (let i = 0; i < 9; i++) { const w = (d > 0 ? 0.35 : 3.5) + i * 0.13; a.push([Math.cos(w) * 292, 60 + Math.sin(w) * 292]); } ln(s, a, 8, C.ink); ln(s, a, 5, stones('#ffc74a', 8, 2, 0.5)); const [x, y] = a[d > 0 ? 8 : 8]; s.fill(circle(x, y, 12), C.ink); s.fill(circle(x, y, 9), '#ffc74a'); } }, 1.1);
/** The road of the eight, y downward as in pictures. */
export const ROAD: P2[] = [[-240, 70], [-70, 14], [110, 60], [250, -104], [90, -200], [-110, -172], [-240, -336], [-40, -400], [190, -424]];
put('road', 960, 1680, (s) => { const way: P2[] = curve(ROAD, 8, false); const p = line(way, 27); s.fill(box(0, 0, 964, 1684), stones((x, y) => { if (Math.abs(Math.abs(x) - 359) < 9) return C.clay; const d = p.d(x, y); return d < 0 ? (Math.abs(d + 27) < 8 ? mix(C.lime, C.ochre, 0.5) : C.lime) : d < 9 ? C.ink : hh(Math.round(x / 80) + 2, Math.round(y / 80)) > 0.8 ? mix(C.olive, C.lime, 0.32) : mix(C.olive, C.lime, 0.18); }, 14, 4, 0.7, 0.32, 0.14)); for (const [x, y, c] of [[-262, -520, C.olive], [40, -452, C.olive], [290, -300, C.olive], [-90, -262, C.olive], [280, 40, C.olive], [-290, -60, C.olive]] as [number, number, string][]) { s.fill(line([[x, y + 34], [x, y]], 6), stones(mix(C.ochre, C.ink, 0.5), 8, 2)); g(s, poly(curve([[x, y - 44], [x + 24, y + 4], [x, y + 16], [x - 24, y + 4]], 5)), deep(c, 0.32), { cell: 9 }); } }, 1.1);
put('end', 960, 1680, (s) => { ground(s, mix(C.lime, C.sea, 0.12), mix(C.lime, C.sea, 0.24)); const y0 = 90; s.fill(box(0, y0, 560, 44, 6), C.ink); s.fill(box(0, y0, 550, 34, 4), stones(mix(C.ochre, C.ink, 0.4), 11, 3)); for (const x of [-230, 230]) { s.fill(box(x, y0 + 100, 34, 170), C.ink); s.fill(box(x, y0 + 98, 26, 164), stones(mix(C.ochre, C.ink, 0.5), 10, 3)); } stamp(s, 'f-8-y', 150, y0 - 130, 1.5); stamp(s, 'f-0-y', -150, y0 - 130, 1.5); stamp(s, 'tea', -40, y0 - 48, 1); stamp(s, 'tea', 40, y0 - 48, 1); }, 1.1);
put('cover', 1024, 1024, (s) => { s.fill(box(0, 0, 1026, 1026), stones((x, y) => { const q = Math.max(Math.abs(x), Math.abs(y)); return q > 488 ? C.clay : q > 470 ? C.lime : hh(Math.round(x / 90), Math.round(y / 90)) > 0.8 ? mix(C.sea, C.lime, 0.2) : mix(C.sea, C.lime, 0.08); }, 17, 4, 0.75)); const t = circle(0, 70, 330); s.fill(grow(t, 14), stones(C.ink, 13, 3)); s.fill(t, stones((x, y) => { const r = Math.hypot(x, y - 70); return r > 298 ? C.ochre : r > 280 ? C.ink : (Math.floor((x + 960) / 96) + Math.floor((y + 890) / 96)) % 2 ? C.lime : mix(C.lime, C.olive, 0.3); }, 16, 3, 0.7)); for (const [n, x, y] of [['p-r-4', -90, 0], ['p-r-1', 100, -40], ['p-b-2', 96, 150], ['p-b-1', -110, 190], ['p-r-5', 0, -130]] as [string, number, number][]) stamp(s, n, x, y, 1.6); stamp(s, 'f-0-y', -320, 340, 1.9); stamp(s, 'f-8-x', 320, -210, 1.9); }, 1);

export function plate(kind: string, w: number, h: number): Art {
  const q: Record<string, [string, string]> = { main: [C.clay, C.ink], blue: [C.sea, C.ink], quiet: [C.lime, C.ink], off: [mix(C.lime, C.ink, 0.22), mix(C.lime, C.ink, 0.5)], round: [C.lime, C.ink], card: [C.lime, C.ink], on: [mix(C.lime, C.ochre, 0.45), C.ink], sheet: [C.lime, C.sea], tag: [C.ink, C.ink], say: [C.lime, C.ink], band: [mix(C.lime, C.ochre, 0.16), C.ink], 'seat-b': [C.sea, C.ink], 'seat-r': [C.clay, C.ink] }, [face, rim] = q[kind] ?? q.quiet, big = w * h > 160000, W = w - 4, H = h - 4;
  // Buttons are a slab with a row of stones round it; what is written on stays plain
  return { w, h, k: big ? 1.25 : w > 700 ? 1.5 : 2, draw: (s) => {
    if (kind === 'round') { const c = circle(0, 0, Math.min(W, H) / 2); s.fill(c, stones(C.ink, 8, 2, 0.6)); s.fill(grow(c, -6), stones(face, 10, 3, 0.2, 0.3, 0.07)); return; }
    if (kind === 'tag') { s.fill(box(0, 0, W, H, 6), C.ink, 0.9); return; }
    const b = box(0, 0, W, H, kind === 'say' ? 14 : 6), sheet = kind === 'sheet', edge = sheet ? 26 : kind === 'card' || kind === 'on' || kind === 'say' || kind === 'band' ? 5 : 9; s.fill(b, C.ink); s.fill(grow(b, -2.5), stones(sheet ? (x, y) => { const m = Math.max(Math.abs(x) - W / 2, Math.abs(y) - H / 2) + 26, t = Math.abs(x) - W / 2 > Math.abs(y) - H / 2 ? y : x; return m > 19 || m < 6 ? rim : ((Math.floor((t + 2000) / 13) % 4) < 2 ? C.lime : C.clay); } : edge > 5 ? mix(face, C.ochre, kind.startsWith('seat') ? 0.35 : 0.7) : rim, sheet ? 9 : 8, 3, 0.8, 0.2)); s.fill(grow(b, -edge), C.ink); s.fill(grow(b, -edge - 1.5), stones(face, 13, 5, 0.16, 0.3, 0.07));
  } };
}
