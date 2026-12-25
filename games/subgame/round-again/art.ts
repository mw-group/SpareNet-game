// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// A turned wooden toy village: painted beech, visible grain, a soft streak of lacquer, no outlines.
import { both, box, circle, curve, cut, grow, join, line, mix, noise, oval, Pic, poly, rgb, ringed, type RGB, type Shape } from './brush';

export const C = { ink: '#4a2c1a', cream: '#fff3d9', wood: '#dfb27a', pale: '#f0d3a4', jump: '#f08a24', slide: '#2f7fc2', roof: '#c93f2c', leaf: '#6f9f4d', moss: '#3f7a63', sun: '#f7c948', milk: '#fdfaf0' };
/** Files that take the place of a painted picture: name → path under assets/. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Pic) => void; /** How much the picture is carried on beyond its size: at each side, above, below. */ grow?: [number, number, number] }

export const STYLE = {
  ink: C.ink, dim: '#3a2012a8', ring: '#ffffff', digits: false, least: 25, broad: 1.42,
  buttons: {
    main: { ink: C.cream, font: 'sign', lift: 3 }, quiet: { ink: C.ink, font: 'sign', lift: 3 }, gold: { ink: C.ink, font: 'sign', lift: 3 }, round: { ink: C.ink, font: 'sign', lift: 3 }, card: { ink: C.ink, font: 'sign' }, on: { ink: C.ink, font: 'sign' }, jump: { ink: C.cream, font: 'sign', lift: 3 }, slide: { ink: C.cream, font: 'sign', lift: 3 },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};

// ───────── Painted wood ─────────
const cl = (v: number): number => Math.max(0, Math.min(1, v));
interface Wood { round?: number; /** Grain along x (0) or y (1). */ way?: 0 | 1; grain?: number; shadow?: number; tint?: (x: number, y: number) => RGB; shine?: number }
export function wood(s: Pic, f: Shape, c: string, o: Wood = {}): void {
  const round = o.round ?? 9, base = rgb(c), e = 0.6, g = o.grain ?? 1, b = f.box, seed = b[0] * 0.37 + b[1] * 0.71;
  if (o.shadow) s.shadow(f, o.shadow * 0.3, o.shadow * 0.8, o.shadow, 0.3, '#3a1c0a');
  s.fill(f, (x, y, d) => {
    const q = 1 - cl(-d / round); let nx = 0, ny = 0;
    if (q > 0) { const gx = f.d(x + e, y) - d, gy = f.d(x, y + e) - d, l = Math.hypot(gx, gy) || 1; nx = (gx / l) * q; ny = (gy / l) * q; }
    const u = o.way ? y : x, v = o.way ? x : y, n = noise(u * 0.035 + seed, v * 0.55 + seed * 3) - 0.5, fine = noise(u * 0.12, v * 1.7 + seed) - 0.5;
    const p = o.tint ? o.tint(x, y) : base, light = -0.55 * nx - 0.7 * ny, m = 0.97 + light * 0.27 + (n * 0.11 + fine * 0.05) * g;
    const sp = Math.pow(cl(1 - Math.hypot(nx + 0.42, ny + 0.5) * 1.5), 2) * (o.shine ?? 0.55);
    const sh = cl(1 - m) * 60;
    return [p[0] * m + (255 - p[0] * m) * sp + sh * 0.5, p[1] * m + (252 - p[1] * m) * sp, p[2] * m + (240 - p[2] * m) * sp];
  });
}
const flat = (s: Pic, f: Shape, c: string, a = 1, only?: Shape): void => { s.fill(f, c, a, only); };
const dot = (s: Pic, x: number, y: number, r: number, c: string = C.ink): void => { s.fill(circle(x, y, r), c); };
const ground = (s: Pic, x: number, y: number, rx: number, ry = rx * 0.3): void => { s.shadow(oval(x, y, rx * 0.8, ry * 0.7), 0, 0, rx * 0.22, 0.34, '#4a2408'); };
const roof = (s: Pic, x: number, y: number, w: number, h: number, c: string = C.roof): void => {
  const f = poly([[x - w / 2, y], [x - w * 0.3, y - h], [x + w * 0.3, y - h], [x + w / 2, y]], 3); wood(s, f, c, { round: 7 });
  for (let i = 1; i < 3; i++) flat(s, line([[x - w / 2, y - (h * i) / 3], [x + w / 2, y - (h * i) / 3]], 0.9), mix(c, '#3a0c04', 0.45), 0.6, grow(f, -1));
};
const door = (s: Pic, x: number, y: number, w: number, h: number, c: string): void => { const f = join([box(x, y - h * 0.38, w, h * 0.76, 1), circle(x, y - h * 0.76, w / 2)]); wood(s, f, c, { round: 4, way: 1 }); dot(s, x + w * 0.26, y - h * 0.36, 1.6, C.sun); };
const pane = (s: Pic, x: number, y: number, r: number): void => { wood(s, box(x, y, r * 2 + 5, r * 2 + 5, 3), C.cream, { round: 3 }); flat(s, box(x, y, r * 2, r * 2, 1.5), '#8fc4d8'); flat(s, line([[x, y - r], [x, y + r]], 0.9), C.cream); flat(s, line([[x - r, y], [x + r, y]], 0.9), C.cream); };
const bottle = (s: Pic, x: number, y: number, k = 1): void => { wood(s, join([box(x, y - 9 * k, 11 * k, 18 * k, 3 * k), box(x, y - 20 * k, 6 * k, 9 * k, 2 * k)], 3 * k), C.milk, { round: 4 * k, grain: 0.4 }); wood(s, box(x, y - 25 * k, 7.4 * k, 4 * k, 1.5 * k), C.roof, { round: 2 }); };

// ───────── People: turned pegs with ball heads, looking right ─────────
type Pose = { lean: number; lift: number; legs: [number, number][]; arm: [number, number]; low?: boolean; eye?: 'open' | 'shut' | 'oh'; mouth?: 'flat' | 'smile' | 'oh' };
function nico(s: Pic, p: Pose): void {
  const y0 = 64 - p.lift, hipY = y0 - 30, at = (h: number): [number, number] => [p.lean * h, hipY - h];
  if (!p.low) for (const [i, [fx, fy]] of p.legs.entries()) { const c = i ? '#b98a55' : C.wood; wood(s, line([[at(0)[0], hipY], [(at(0)[0] + fx) / 2 + 5, (hipY + 64 - fy) / 2 + 2], [fx, 60 - fy]], 5.5, 4.5), c, { round: 5 }); wood(s, oval(fx + 5, 61 - fy, 10, 5.6), C.ink, { round: 4 }); }
  else { wood(s, line([[-34, 52], [0, 50], [40, 56]], 7, 5), C.wood); wood(s, oval(48, 56, 10, 6), C.ink, { round: 4 }); wood(s, oval(40, 50, 10, 6), C.ink, { round: 4 }); }
  // The crate with bottles on the back
  const b = p.low ? [-46, 34] : [at(24)[0] - 31, at(24)[1]];
  for (const dx of [-9, 4]) bottle(s, b[0] + dx, b[1] - 8, 0.82); wood(s, box(b[0], b[1] + 4, 36, 26, 4), C.pale, { round: 5 }); flat(s, box(b[0], b[1] + 4, 32, 3), mix(C.pale, C.ink, 0.35)); flat(s, box(b[0], b[1] + 11, 32, 2), mix(C.pale, C.ink, 0.35));
  const a = p.low ? [-28, 46] : at(-4), z = p.low ? [16, 36] : at(38), body = p.low ? line([[a[0], a[1]], [z[0], z[1]]], 17, 14) : line([[a[0], a[1]], [z[0], z[1]]], 21, 13);
  wood(s, body, C.moss, { round: 13, way: 1 }); const m = [(a[0] + z[0]) / 2, (a[1] + z[1]) / 2]; for (const q of [-0.25, 0.1, 0.45]) dot(s, m[0] + (z[0] - a[0]) * q + 9, m[1] + (z[1] - a[1]) * q + 1, 2.4, C.sun);
  const sh = p.low ? [12, 38] : at(32); wood(s, line([[sh[0], sh[1]], [sh[0] + p.arm[0] * 0.5 + 3, sh[1] + p.arm[1] * 0.5 + 5], [sh[0] + p.arm[0], sh[1] + p.arm[1]]], 5.5, 4.6), mix(C.moss, '#ffffff', 0.1), { round: 5 }); wood(s, circle(sh[0] + p.arm[0], sh[1] + p.arm[1], 5.4), C.pale, { round: 5 });
  const h = p.low ? [38, 22] : [at(58)[0] + 3, at(58)[1]]; wood(s, line([[h[0] - 13, h[1] + 17], [h[0] + 9, h[1] + 18]], 6.4), C.sun, { round: 6 });
  wood(s, circle(h[0], h[1], 21), C.pale, { round: 17, grain: 0.7 }); const hair = join([both(circle(h[0] - 1, h[1], 23), box(h[0] - 14, h[1] + 2, 24, 40)), both(circle(h[0], h[1], 22.5), box(h[0], h[1] - 16, 50, 18))]); wood(s, hair, '#8a4b22', { round: 8, way: 1 });
  wood(s, join([both(oval(h[0] - 2, h[1] - 12, 24, 17), box(h[0] - 2, h[1] - 23, 60, 24)), box(h[0] + 14, h[1] - 12, 26, 6, 3)], 4), C.cream, { round: 7 }); wood(s, circle(h[0] - 2, h[1] - 29, 4), C.roof, { round: 4 });
  const ex = h[0] + 9, ey = h[1] + 1; if (p.eye === 'shut') { s.fill(line([[ex - 4, ey], [ex, ey + 2.4], [ex + 4, ey]], 1.3), C.ink); } else { dot(s, ex, ey, p.eye === 'oh' ? 4 : 3.2); dot(s, ex - 1, ey - 1.2, 1.1, '#ffffff'); }
  flat(s, oval(h[0] + 7, h[1] + 9, 4.6, 3), '#e98a6a', 0.55); if (p.mouth === 'oh') flat(s, oval(h[0] + 15, h[1] + 10, 3, 4), C.ink); else s.fill(line([[h[0] + 11, h[1] + 9], [h[0] + 14.5, h[1] + (p.mouth === 'smile' ? 11.4 : 9.6)], [h[0] + 18, h[1] + 8]], 1.2), C.ink);
}
const RUN: Pose[] = [
  { lean: 0.16, lift: 3, legs: [[-24, 16], [26, 4]], arm: [18, 6], mouth: 'flat' }, { lean: 0.18, lift: 0, legs: [[-6, 20], [12, 0]], arm: [8, 18], mouth: 'flat' },
  { lean: 0.16, lift: 3, legs: [[26, 4], [-24, 16]], arm: [-8, 16], mouth: 'flat' }, { lean: 0.18, lift: 0, legs: [[12, 0], [-6, 20]], arm: [4, 20], mouth: 'flat' },
];
const face = (s: Pic, x: number, y: number, r: number, hair: string): void => { wood(s, circle(x, y, r), C.pale, { round: r * 0.8 }); wood(s, both(circle(x, y, r + 1.6), box(x, y - r * 0.9, r * 3, r * 1.1)), hair, { round: 6 }); for (const d of [-1, 1]) dot(s, x + d * r * 0.36, y + r * 0.12, r * 0.13); flat(s, oval(x - r * 0.56, y + r * 0.42, r * 0.2, r * 0.13), '#e98a6a', 0.6); flat(s, oval(x + r * 0.56, y + r * 0.42, r * 0.2, r * 0.13), '#e98a6a', 0.6); s.fill(line([[x - r * 0.2, y + r * 0.42], [x, y + r * 0.54], [x + r * 0.2, y + r * 0.42]], r * 0.055), C.ink); };

const dog = (s: Pic, run: number): void => {
  for (const [i, x] of [-20, -10, 12, 22].entries()) { const d = run ? ((i + run) % 2 ? 9 : -9) : 0; wood(s, line([[x, 14], [x + d, 30]], 4.4, 3.8), '#8f5a30', { round: 4 }); }
  wood(s, line([[-26, 2], [-38, run === 1 ? -14 : -8]], 4, 2.6), '#a86a38', { round: 3 }); wood(s, oval(0, 6, 30, 15), '#b87a42', { round: 11 }); wood(s, both(oval(0, 6, 30, 15), box(-4, 4, 17, 40)), C.jump, { round: 11 });
  wood(s, circle(28, -10, 15), '#b87a42', { round: 11 }); wood(s, oval(40, -5, 9, 7), C.pale, { round: 6 }); dot(s, 47, -8, 3.2); wood(s, line([[20, -18], [15, -3]], 5.4, 4.4), '#7a4a26', { round: 5 }); dot(s, 32, -13, 2.6);
};
const house = (s: Pic, w: number, h: number, wall: string, top: string): void => { ground(s, 0, 50, w * 0.56); wood(s, box(0, 50 - h / 2, w, h, 4), wall, { round: 8, way: 1 }); roof(s, 0, 52 - h, w + 22, h * 0.62, top); };

type Draw = [number, number, (s: Pic) => void, number?];
const thing: Record<string, Draw> = {
  // On the road, to be jumped: low and orange
  'p-wall': [64, 60, (s) => { ground(s, 0, 24, 30); wood(s, box(0, 14, 48, 24, 6), mix(C.jump, '#a8480a', 0.25), { round: 7 }); wood(s, box(0, -7, 52, 22, 7), C.jump, { round: 8 }); flat(s, line([[-6, 6], [-6, 24]], 1), '#8a3c06', 0.6); flat(s, line([[8, -14], [8, 1]], 1), '#8a3c06', 0.5); }],
  'p-puddle': [130, 60, (s) => { wood(s, oval(0, 2, 60, 24), C.jump, { round: 6 }); flat(s, oval(0, 3, 53, 19), '#2f6f94'); s.fill(oval(0, 4, 53, 18.4), (x, y) => { const t = cl((y + 14) / 34); return [120 + t * 70, 190 + t * 30, 214 + t * 14]; }); for (const [x, y, w] of [[-22, -2, 14], [16, 8, 18], [6, -7, 9]]) flat(s, line([[x - w, y], [x + w, y]], 1.4), '#ffffff', 0.75); }],
  'p-dog': [110, 60, (s) => { ground(s, 0, 24, 44); wood(s, oval(-6, 12, 34, 14), '#b87a42', { round: 11 }); wood(s, both(oval(-6, 12, 34, 14), box(-12, 8, 24, 40)), C.jump, { round: 11 }); wood(s, line([[-36, 16], [-44, 20], [-34, 24]], 4, 3), '#a86a38', { round: 3 }); wood(s, circle(28, 9, 14), '#b87a42', { round: 11 }); wood(s, oval(39, 15, 9, 6.6), C.pale, { round: 6 }); dot(s, 46, 12, 3); wood(s, line([[20, 2], [14, 17]], 5.4, 4.4), '#7a4a26', { round: 5 }); s.fill(line([[27, 7], [31, 9], [35, 7]], 1.3), C.ink); }],
  'dog-0': [100, 70, (s) => dog(s, 1)], 'dog-1': [100, 70, (s) => dog(s, 2)],
  'p-goose': [84, 100, (s) => { ground(s, 0, 42, 26); for (const x of [-6, 8]) wood(s, line([[x, 28], [x, 41], [x + 7, 42]], 2.6), C.jump, { round: 2 }); wood(s, join([oval(-4, 16, 27, 17), line([[-24, 10], [-36, 0]], 6, 2)], 6), C.milk, { round: 13, grain: 0.6 }); wood(s, oval(-6, 14, 17, 10), '#e9e0cc', { round: 7 }); wood(s, line([[14, 8], [20, -14], [18, -30]], 7.4, 6), C.milk, { round: 6, grain: 0.6 }); wood(s, circle(20, -34, 10), C.milk, { round: 8, grain: 0.6 }); wood(s, poly([[27, -38], [40, -32], [27, -28]], 2), C.jump, { round: 3 }); dot(s, 23, -36, 2.2); wood(s, line([[12, -8], [25, -7]], 4), C.jump, { round: 4 }); }],
  // Over the road, to be slid under: high and blue
  'p-pole': [30, 160, (s) => { ground(s, 0, 72, 12); wood(s, line([[0, -62], [0, 70]], 5.6), C.slide, { round: 6, way: 1 }); wood(s, circle(0, -66, 8.6), C.cream, { round: 7 }); }],
  'p-cloth-0': [58, 74, (s) => { wood(s, poly([[-24, -30], [24, -30], [20, 26], [-22, 22]], 3), C.slide, { round: 7, way: 1 }); for (const x of [-12, 0, 12]) flat(s, line([[x, -28], [x - 1, 22]], 1.6), '#cfe6f6', 0.7); for (const x of [-16, 16]) wood(s, box(x, -31, 5, 12, 2), C.pale, { round: 3 }); }],
  'p-cloth-1': [58, 74, (s) => { wood(s, join([poly([[-14, -30], [14, -30], [16, 26], [-16, 26]], 3), poly([[-14, -30], [-27, -12], [-19, -6], [-10, -16]], 2), poly([[14, -30], [27, -12], [19, -6], [10, -16]], 2)]), '#5aa3da', { round: 7, way: 1 }); dot(s, 0, -10, 2, C.cream); dot(s, 0, 4, 2, C.cream); for (const x of [-10, 10]) wood(s, box(x, -31, 5, 12, 2), C.pale, { round: 3 }); }],
  // Beside the road
  crate: [100, 110, (s) => { house(s, 60, 46, C.pale, C.roof); flat(s, box(0, 28, 44, 32, 3), '#7a4a26'); bottle(s, -13, 44); bottle(s, 0, 44); bottle(s, 13, 44); }],
  tea: [130, 140, (s) => { ground(s, 0, 60, 50); for (const x of [-38, 38]) wood(s, line([[x, -8], [x, 58]], 5), C.wood, { way: 1, round: 5 }); wood(s, box(0, 42, 84, 26, 5), C.leaf, { round: 7 }); wood(s, join([oval(0, 20, 15, 11), box(0, 14, 30, 8, 2), line([[14, 18], [22, 12]], 3, 2)], 2), C.cream, { round: 7 }); for (let i = 0; i < 5; i++) wood(s, both(poly([[-58, -4], [-42, -42], [42, -42], [58, -4]], 4), box(-46 + i * 23, -20, 22.6, 60)), i % 2 ? C.cream : C.leaf, { round: 7, way: 1 }); wood(s, circle(0, -48, 7), C.sun, { round: 6 }); }],
  flower: [120, 90, (s) => { ground(s, 0, 34, 48); wood(s, oval(0, 24, 50, 15), '#8a5a30', { round: 6 }); wood(s, oval(0, 20, 44, 11), C.leaf, { round: 7 }); const f: [number, number, string][] = [[-30, -2, '#e77f9b'], [-11, -14, '#f4b8c6'], [10, -6, '#e77f9b'], [30, -10, '#f4b8c6'], [-20, 10, '#fff3d9'], [20, 12, '#e77f9b'], [0, 8, '#f7c948']]; for (const [x, y, c] of f) { wood(s, line([[x, y], [x * 0.94, 22]], 2.2), C.moss, { round: 2 }); wood(s, join([circle(x - 5, y - 4, 6), circle(x + 5, y - 4, 6), circle(x, y + 1, 7)], 3), c, { round: 6 }); } }],
  school: [150, 160, (s) => { ground(s, 0, 70, 58); wood(s, box(0, 44, 104, 52, 4), C.cream, { round: 8, way: 1 }); roof(s, 0, 18, 122, 32); wood(s, box(0, -24, 30, 30, 3), C.cream, { round: 5 }); wood(s, poly([[-22, -38], [0, -66], [22, -38]], 3), C.roof, { round: 6 }); wood(s, join([circle(0, -24, 7), box(0, -18, 18, 5, 2)], 3), C.sun, { round: 5 }); door(s, 0, 70, 22, 34, C.moss); pane(s, -34, 46, 8); pane(s, 34, 46, 8); bottle(s, -20, 70, 0.8); bottle(s, 22, 70, 0.8); }],
  kennel: [110, 110, (s) => { house(s, 66, 50, C.wood, C.jump); flat(s, join([circle(0, 26, 17), box(0, 38, 34, 24)]), '#4a2814'); wood(s, box(0, 2, 34, 9, 3), C.cream, { round: 3 }); }],
  'mill-jump': [150, 200, (s) => mill(s, true)], 'mill-slide': [150, 200, (s) => mill(s, false)],
  bakery: [150, 160, (s) => bake(s, true)], 'bakery-shut': [150, 160, (s) => bake(s, false)],
  spring: [120, 60, (s) => { wood(s, oval(0, 6, 54, 21), '#7a5aa0', { round: 7 }); wood(s, oval(0, 1, 44, 15), '#a184c8', { round: 6 }); s.fill(line(curve([[-20, 6], [-8, -2], [4, 6], [16, -2], [24, 2]], 6, false), 2.6), C.cream); s.fill(line([[0, -12], [0, -22]], 2.6), C.cream); s.fill(poly([[-8, -20], [8, -20], [0, -30]], 1), C.cream); }],
  clock: [100, 200, (s) => { ground(s, 0, 90, 34); wood(s, box(0, 34, 54, 112, 4), C.wood, { round: 8, way: 1 }); wood(s, box(0, -34, 66, 48, 5), C.pale, { round: 7 }); wood(s, poly([[-40, -58], [0, -92], [40, -58]], 3), C.moss, { round: 7 }); wood(s, circle(0, -34, 19), C.sun, { round: 5 }); flat(s, circle(0, -34, 14.6), C.cream); s.fill(line([[0, -34], [0, -44]], 1.8), C.ink); s.fill(line([[0, -34], [7, -30]], 1.8), C.ink); door(s, 0, 90, 22, 36, C.moss); }],
  barn: [180, 140, (s) => { ground(s, 0, 60, 74); wood(s, box(0, 34, 124, 52, 4), C.sun, { round: 8, way: 1, grain: 1.6 }); wood(s, poly([[-78, 10], [-52, -30], [0, -48], [52, -30], [78, 10]], 4), C.roof, { round: 8 }); flat(s, box(0, 40, 54, 42, 3), '#6a3a18'); for (const [x, y] of [[-14, 50], [14, 50], [0, 34]]) { wood(s, oval(x, y, 15, 10), '#f2d06a', { round: 8, grain: 3 }); } }],
  // The middle
  'home-0': [140, 140, (s) => { s.w; house(s, 86, 56, C.cream, '#a8583a'); door(s, -18, 50, 22, 38, C.slide); pane(s, 20, 24, 9); }],
  'home-1': [140, 150, (s) => { house(s, 74, 72, '#f4c9a0', '#6d7f95'); door(s, 0, 50, 22, 38, C.moss); pane(s, -18, 4, 8); pane(s, 18, 4, 8); }],
  'home-per': [150, 160, (s) => { house(s, 92, 74, '#e9b0a0', '#8a5a8a'); wood(s, box(8, 10, 54, 40, 4), C.cream, { round: 4 }); flat(s, box(8, 10, 44, 32, 2), '#5a3418'); face(s, 8, 14, 13, '#d9d3cc'); wood(s, box(8, 32, 60, 7, 3), C.leaf, { round: 3 }); for (const x of [-14, 0, 14, 28]) dot(s, x, 27, 4, x % 28 ? '#e77f9b' : C.sun); }],
  tree: [130, 170, (s) => { ground(s, 0, 76, 34); wood(s, line([[0, 20], [0, 74]], 9, 11), '#8a5a30', { way: 1 }); wood(s, join([circle(-22, 0, 30), circle(24, -2, 30), circle(0, -30, 36), circle(0, 10, 28)], 12), C.leaf, { round: 26, grain: 1.4 }); for (const [x, y] of [[-26, -4], [6, -34], [28, 4], [-4, 14], [-14, -48]]) wood(s, circle(x, y, 6.4), C.roof, { round: 5 }); }],
  bush: [70, 50, (s) => { ground(s, 0, 20, 22); wood(s, join([circle(-11, 6, 12), circle(11, 7, 11), circle(0, -3, 14)], 6), C.leaf, { round: 11 }); }],
  daisy: [30, 44, (s) => { wood(s, line([[0, 18], [0, -6]], 2), C.moss, { round: 2 }); for (let i = 0; i < 6; i++) flat(s, circle(Math.cos(i * 1.05) * 6, -9 + Math.sin(i * 1.05) * 6, 4), C.milk); dot(s, 0, -9, 3.6, C.sun); }],
  // Small things and signs
  bottle: [30, 50, (s) => bottle(s, 0, 20, 1.5)], bead: [22, 22, (s) => wood(s, circle(0, 0, 9), C.sun, { round: 8 })], 'bead-red': [22, 22, (s) => wood(s, circle(0, 0, 9), '#ef9a3a', { round: 8 })],
  button: [54, 54, (s) => { wood(s, circle(0, 0, 23), C.roof, { round: 7, shadow: 4 }); flat(s, ringed(circle(0, 0, 15), 0.9), '#7a1c10', 0.6); for (const [x, y] of [[-5, -5], [5, -5], [-5, 5], [5, 5]]) dot(s, x, y, 2.8, '#5a1208'); }],
  'button-off': [54, 54, (s) => { flat(s, circle(0, 0, 22), '#6a4a30', 0.35); flat(s, ringed(circle(0, 0, 21), 1.4), '#fff3d9', 0.6); }],
  peg: [84, 50, (s) => { flat(s, oval(0, 0, 36, 17), '#ffffff', 0.5); flat(s, ringed(oval(0, 0, 34, 15), 2.2), '#ffffff', 0.95); flat(s, oval(0, 2, 13, 6), '#7a4a26'); }],
  'peg-on': [104, 64, (s) => { flat(s, oval(0, 0, 46, 23), C.sun, 0.75); flat(s, ringed(oval(0, 0, 44, 21), 3.4), '#ffffff'); }],
  shoe: [54, 40, (s) => { wood(s, join([box(-8, 2, 20, 22, 6), oval(8, 8, 16, 8)], 6), C.ink, { round: 6 }); s.fill(line([[-14, -8], [0, -10]], 2), C.cream); }],
  sun: [130, 260, (s) => { wood(s, line([[0, -30], [0, 128]], 5), C.wood, { way: 1 }); for (let i = 0; i < 12; i++) { const a = (i * Math.PI) / 6; wood(s, line([[Math.cos(a) * 40, -66 + Math.sin(a) * 40], [Math.cos(a) * 54, -66 + Math.sin(a) * 54]], 5, 3), C.jump, { round: 4 }); } wood(s, circle(0, -66, 38), C.sun, { round: 20 }); dot(s, -11, -70, 3.6); dot(s, 11, -70, 3.6); s.fill(line([[-10, -58], [0, -52], [10, -58]], 2), C.ink); }],
  cloud: [180, 80, (s) => wood(s, join([oval(-44, 10, 38, 22), oval(40, 12, 42, 20), oval(-4, -4, 42, 30)], 10), C.milk, { round: 20, grain: 0.8 })],
  rope: [100, 8, (s) => s.fill(box(0, 0, 100, 4, 2), C.cream)], shade: [130, 50, (s) => { s.shadow(oval(0, 0, 44, 14), 0, 0, 9, 0.42, '#4a2408'); }],
  'sail-jump': [120, 34, (s) => { wood(s, box(0, 0, 118, 26, 7), C.jump, { round: 7 }); for (const x of [-40, -12, 16, 44]) flat(s, line([[x - 5, 8], [x + 5, -8]], 2.6), C.cream, 0.9); }], 'sail-slide': [120, 40, (s) => { wood(s, box(0, 0, 118, 32, 7), C.slide, { round: 7 }); for (const x of [-40, -12, 16, 44]) flat(s, line([[x - 6, 10], [x + 6, -10]], 2.6), C.cream, 0.9); }],
  mini: [190, 120, (s) => { s.shadow(oval(0, 16, 80, 34), 0, 6, 9, 0.35, '#3a1c0a'); wood(s, oval(0, 10, 88, 40), '#a06a38', { round: 6 }); wood(s, oval(0, 0, 88, 40), '#d9a566', { round: 5 }); wood(s, oval(0, 0, 80, 35), '#f3dcb2', { round: 3 }); wood(s, oval(0, 0, 56, 23), '#a9c37c', { round: 3 }); }],
  seam: [100, 6, (s) => s.fill(box(0, 0, 100, 2.6, 1), '#a87844', 0.55)],
  cap: [60, 60, (s) => flat(s, circle(0, 0, 22), '#7a4a26', 0.28)],
  'cap-silver': [60, 60, (s) => capof(s, '#c9d1d8')], 'cap-gold': [60, 60, (s) => capof(s, '#f2b92e')], 'cap-done': [60, 60, (s) => capof(s, C.milk)],
  'i-lap': [60, 60, (s) => { s.fill(ringed(oval(0, 2, 22, 13), 3.4), C.ink); s.fill(poly([[10, 3], [30, 3], [19, 18]], 1), C.ink); }],
  'i-jump': [80, 80, (s) => { s.fill(line(curve([[-26, 22], [-12, -10], [10, -16], [22, 6]], 6, false), 5), C.cream); s.fill(poly([[10, 4], [34, 2], [24, 24]], 2), C.cream); s.fill(box(-2, 20, 16, 10, 3), C.cream, 0.7); }],
  'i-slide': [80, 80, (s) => { s.fill(line([[-26, 16], [14, 16]], 5), C.cream); s.fill(poly([[10, 4], [32, 16], [10, 28]], 2), C.cream); s.fill(box(2, -14, 34, 9, 3), C.cream, 0.7); }],
  'i-pause': [60, 60, (s) => { s.fill(box(-9, 0, 9, 32, 3), C.ink); s.fill(box(9, 0, 9, 32, 3), C.ink); }], 'i-back': [60, 60, (s) => { s.fill(line([[10, -14], [-8, 0], [10, 14]], 4.4), C.ink); }], 'i-next': [60, 60, (s) => { s.fill(line([[-8, -14], [10, 0], [-8, 14]], 4.4), C.ink); }], 'i-help': [60, 60, (s) => { s.fill(line(curve([[-9, -9], [-2, -18], [9, -13], [8, -4], [0, 3], [0, 8]], 5, false), 3.6), C.ink); dot(s, 0, 18, 4); }],
  'i-hand': [70, 80, (s) => { const f = join([line([[-4, -26], [-4, 10]], 7), box(6, 14, 32, 26, 9), line([[9, -2], [9, 10]], 6), line([[19, 2], [19, 12]], 5.6), line([[-20, 8], [-10, 20]], 6)], 3); s.shadow(f, 1, 4, 5, 0.4); flat(s, grow(f, 2.6), C.ink); wood(s, f, C.pale, { round: 8 }); }],
  'i-mark': [60, 60, (s) => { wood(s, box(0, 0, 40, 40, 6), C.slide, { round: 6 }); s.fill(ringed(circle(0, 0, 11), 2.4), C.cream); s.fill(poly([[-3, -5], [6, 0], [-3, 5]], 1), C.cream); }],
  'i-book': [60, 60, (s) => { wood(s, box(0, 0, 44, 34, 4), C.moss, { round: 6 }); s.fill(ringed(oval(0, 0, 13, 8), 2), C.cream); }], 'i-shop': [60, 60, (s) => { wood(s, line([[-16, -4], [-10, -20], [10, -20], [16, -4]], 3), C.ink, { round: 3 }); wood(s, box(0, 8, 44, 26, 6), C.jump, { round: 7 }); }],
  'w-shoes': [90, 80, (s) => { boot(s, -8, 6, '#c98d56', 0); boot(s, 12, 14, '#dba46c', 0); }], 'w-spikes': [90, 80, (s) => { boot(s, -8, 2, '#5a6d85', 1); boot(s, 12, 10, '#7488a2', 1); }], 'w-boots': [90, 80, (s) => { boot(s, -10, 8, '#6a4a30', 2); boot(s, 12, 14, '#8a6040', 2); }],
  'w-button4': [90, 80, (s) => { wood(s, circle(0, 0, 28), C.roof, { round: 9, shadow: 5 }); for (const [x, y] of [[-6, -6], [6, -6], [-6, 6], [6, 6]]) dot(s, x, y, 3.6, '#5a1208'); }], 'w-button5': [90, 80, (s) => { wood(s, circle(0, 0, 28), C.sun, { round: 9, shadow: 5 }); for (const [x, y] of [[-6, -6], [6, -6], [-6, 6], [6, 6]]) dot(s, x, y, 3.6, '#8a5a10'); }],
  'w-drawer4': [90, 80, (s) => drawer(s, 1)], 'w-drawer5': [90, 80, (s) => drawer(s, 2)], 'w-pads': [90, 80, (s) => { for (const [x, y] of [[-14, -4], [16, 8]]) { wood(s, oval(x, y, 20, 24), C.moss, { round: 10, shadow: 4 }); wood(s, oval(x, y, 11, 14), C.sun, { round: 6 }); } }],
  per: [150, 160, (s) => { wood(s, line([[0, 74], [0, 30]], 44, 24), '#8a5a8a', { round: 20, way: 1 }); wood(s, both(line([[0, 74], [0, 30]], 44, 24), box(0, 60, 44, 60, 8)), C.cream, { round: 8 }); face(s, 0, -18, 36, '#d9d3cc'); wood(s, circle(0, -62, 14), '#d9d3cc', { round: 10 }); s.fill(ringed(circle(-13, -14, 9), 1.4), C.ink); s.fill(ringed(circle(13, -14, 9), 1.4), C.ink); s.fill(line([[-4, -14], [4, -14]], 1.2), C.ink); }],
};
const capof = (s: Pic, c: string): void => { const f = Array.from({ length: 28 }, (_, i): [number, number] => { const a = (i / 28) * Math.PI * 2, r = i % 2 ? 22 : 25; return [Math.cos(a) * r, Math.sin(a) * r]; }); wood(s, poly(f, 1), c, { round: 6, shadow: 3 }); s.fill(ringed(circle(0, 0, 14), 1), mix(c, C.ink, 0.35)); s.fill(oval(0, 0, 8, 5), mix(c, C.ink, 0.25)); s.fill(oval(0, 0, 5, 2.6), c); };
const boot = (s: Pic, x: number, y: number, c: string, k: number): void => { const top = k === 2 ? -36 : -16; wood(s, join([box(x - 8, y + top / 2, 20, 12 - top, 5), oval(x + 6, y + 6, 20, 10)], 8), c, { round: 9, shadow: 3 }); if (k === 1) for (const d of [-12, 0, 12]) wood(s, poly([[x + d, y + 15], [x + d + 6, y + 15], [x + d + 3, y + 23]], 1), '#d8dde2', { round: 2 }); if (k === 0) s.fill(line([[x - 6, y - 12], [x + 6, y - 6]], 1.8), C.cream); };
const drawer = (s: Pic, n: number): void => { wood(s, box(0, 0, 66, 60, 5), C.wood, { round: 6, shadow: 4 }); for (let i = 0; i <= n; i++) { const h = 52 / (n + 1), y = -26 + h * (i + 0.5); wood(s, box(0, y, 56, h - 4, 3), i === n ? C.sun : C.pale, { round: 4 }); dot(s, 0, y, 3); } };
/** The sail says what to do: low and orange to jump, high and blue to slide. It does not turn. */
function mill(s: Pic, low: boolean): void {
  ground(s, 0, 90, 44); wood(s, poly([[-36, 88], [-24, -30], [24, -30], [36, 88]], 4), C.cream, { round: 12, way: 1 }); wood(s, both(circle(0, -30, 29), box(0, -48, 80, 40)), '#6d7f95', { round: 10 }); door(s, 0, 88, 22, 36, C.moss); pane(s, 0, 16, 8);
  for (const a of low ? [90, 210, 330] : [270, 30, 150]) { const q = (a * Math.PI) / 180, x = Math.cos(q), y = Math.sin(q), main = a === 90 || a === 270, c = main ? (low ? C.jump : C.slide) : C.pale; wood(s, line([[0, -30], [x * 62, -30 + y * 62]], 3), C.wood, { round: 3 }); wood(s, poly([[x * 18 - y * 3, -30 + y * 18 + x * 3], [x * 64 - y * 3, -30 + y * 64 + x * 3], [x * 64 - y * 20, -30 + y * 64 + x * 20], [x * 18 - y * 20, -30 + y * 18 + x * 20]], 2), c, { round: 4 }); }
  wood(s, circle(0, -30, 8), C.sun, { round: 6 });
}
function bake(s: Pic, on: boolean): void {
  ground(s, 0, 70, 58); if (on) for (const [x, y, r] of [[40, -56, 9], [48, -68, 7]]) wood(s, circle(x, y, r), C.milk, { round: r }); wood(s, box(38, -26, 16, 40, 3), '#a8583a', { round: 5 }); wood(s, box(0, 40, 100, 60, 4), on ? '#f7dca8' : '#c9b490', { round: 8, way: 1 }); roof(s, 0, 12, 122, 36, on ? C.roof : '#9a5a4a');
  if (on) { flat(s, box(0, 40, 68, 26, 3), '#ffb84a'); for (const x of [-20, 0, 20]) wood(s, oval(x, 46, 11, 7), '#b5702c', { round: 6 }); for (let i = 0; i < 5; i++) wood(s, box(-32 + i * 16, 25, 15.6, 13, 3), i % 2 ? C.cream : C.roof, { round: 4 }); wood(s, box(0, 58, 78, 9, 3), C.wood, { round: 3 }); } else { for (let i = 0; i < 4; i++) wood(s, box(0, 27 + i * 9.4, 72, 8.6, 2), '#8a6a48', { round: 3 }); wood(s, box(0, 41, 26, 16, 3), C.cream, { round: 3 }); s.fill(line([[-7, 41], [7, 41]], 2), C.ink); }
}

export const ART: Record<string, Art> = {};
for (const [k, [w, h, draw, q]] of Object.entries(thing)) ART[k] = { w, h, k: q ?? 2, draw };
RUN.forEach((p, i) => { ART['nico-' + i] = { w: 150, h: 160, draw: (s) => nico(s, p) }; });
const POSE: Record<string, Pose> = { jump: { lean: 0.1, lift: 6, legs: [[-22, 22], [24, 16]], arm: [20, -14], mouth: 'smile' }, slide: { lean: 0, lift: 0, legs: [], arm: [-20, 12], low: true, mouth: 'flat' }, trip: { lean: 0.42, lift: 0, legs: [[-16, 4], [2, 0]], arm: [24, 10], eye: 'oh', mouth: 'oh' }, stand: { lean: 0, lift: 0, legs: [[-9, 0], [9, 0]], arm: [6, 22], mouth: 'smile' }, cheer: { lean: 0, lift: 4, legs: [[-12, 4], [12, 4]], arm: [18, -28], eye: 'shut', mouth: 'smile' } };
for (const [k, p] of Object.entries(POSE)) ART['nico-' + k] = { w: 150, h: 160, draw: (s) => nico(s, p) };

// ───────── The table and the sky ─────────
/** The round seen from outside and above: angle in degrees, distance (1 is the middle of the road), height. y up. */
export const EYE = { cx: 0, cy: 22, rx: 520, ry: 214, p: 0.2 };
export function spot(deg: number, r: number, up = 0): { x: number; y: number; s: number } { const a = (deg * Math.PI) / 180, v = Math.sin(a) * r, s = 1 / (1 + EYE.p * v); return { x: EYE.cx + EYE.rx * Math.cos(a) * r * s, y: EYE.cy + EYE.ry * v * s + up * s, s }; }
ART.disc = { w: 1560, h: 720, k: 1.5, draw: (s) => {
  const dirt = rgb('#f3dcb2'), grass = rgb('#a9c37c'), rim = rgb('#d9a566'), dark = rgb('#a06a38'), far = (x: number, y: number): number => { const v = (-y - EYE.cy) / EYE.ry, w = v / (1 - EYE.p * v), q = 1 / (1 + EYE.p * w); return Math.hypot((x - EYE.cx) / EYE.rx / q, w); };
  s.shadow(oval(0, 40, 700, 300), 0, 20, 60, 0.4, '#5a2c10');
  // The edge of the board, straight down
  s.fill({ d: (x, y) => { let b = 9; for (let i = 0; i <= 3; i++) b = Math.min(b, far(x, y - i * 12)); return (b - 1.2) * 300; }, box: [-780, -360, 780, 360] }, (x, y) => { const n = noise(x * 0.03, y * 0.6) * 0.16 + 0.86, u = 1 - Math.abs(x) / 1100; return [dark[0] * n * u, dark[1] * n * u, dark[2] * n * u]; });
  s.fill({ d: (x, y) => (far(x, y) - 1.2) * 300, box: [-780, -360, 780, 360] }, (x, y) => {
    const r = far(x, y), road = r > 0.86 && r < 1.14, c = road ? dirt : r >= 1.14 ? rim : grass, n = noise(x * 0.022 + r * 3, r * 90) * 0.07 + noise(x * 0.4, y * 0.4) * 0.03, turn = Math.sin(r * 130) * 0.018, e = Math.min(Math.abs(r - 0.86), Math.abs(r - 1.14)); let m = 0.95 + n + turn; if (e < 0.012) m *= 0.8; if (r > 1.18) m *= 1.1; if (r < 0.86 && r > 0.8) m *= 0.94;
    return [c[0] * m, c[1] * m, c[2] * m];
  });
} };
const SKY: [string, string, string][] = [['#6f7fb0', '#f3b48e', '#e7a37e'], ['#7fb2d6', '#fbe3b8', '#efc98c'], ['#5f9fce', '#d8eee6', '#cfe0b0'], ['#e08a62', '#f9cf86', '#d98f5c'], ['#46548e', '#a88fc0', '#6d6a9c']];
SKY.forEach(([a, b, h], i) => { ART['sky-' + i] = { w: 1280, h: 720, k: 1, draw: (s) => {
  const p = rgb(a), q = rgb(b); s.fill(box(0, 0, 1282, 722), (x, y) => { const t = cl((y + 360) / 420), n = (noise(x * 0.008, y * 0.35) - 0.5) * 9 + (noise(x * 0.03, y * 1.4) - 0.5) * 5; return [p[0] + (q[0] - p[0]) * t + n, p[1] + (q[1] - p[1]) * t + n, p[2] + (q[2] - p[2]) * t + n]; });
  const hill = (top: (x: number) => number, c: string): void => wood(s, { d: (x, y) => (top(x) - y) * 0.86, box: [-641, -300, 641, 361] }, c, { round: 14, grain: 1.4, shine: 0.1 }); hill((x) => -140 - Math.sin(x / 118 + 1.2) * 46 - Math.sin(x / 61) * 9, mix(h, a, 0.42)); hill((x) => -52 - Math.sin(x / 96 + 3) * 34 - Math.sin(x / 210) * 16, h); hill((x) => 36 + Math.sin(x / 190) * 20, mix(h, '#7a5a30', 0.3));
} }; });
ART.table = { w: 1280, h: 720, k: 1, draw: (s) => { for (let i = 0; i < 4; i++) wood(s, box(0, -270 + i * 180, 1300, 177, 3), i % 2 ? '#e3b983' : '#dcae76', { round: 5, grain: 2.2, shine: 0.1 }); } };
ART.cover = { w: 720, h: 960, k: 1, draw: (s) => {
  ART['sky-1'].draw(s as Pic); s.fill(box(0, 0, 722, 962), (x, y) => { const t = cl((y + 480) / 620), n = (noise(x * 0.008, y * 0.35) - 0.5) * 9; return [127 + 124 * t + n, 178 + 49 * t + n, 214 - 30 * t + n]; });
  const big = (name: string, x: number, y: number, k: number): void => put(s, name, x, y, k); big('sun', -190, -190, 1.3); big('cloud', 170, -330, 1.3);
  const g = (x: number, y: number): number => Math.hypot(x / 420, (y - 330) / 230); s.fill({ d: (x, y) => (g(x, y - 40) - 1.12) * 260, box: [-360, -480, 360, 480] }, '#a06a38'); s.fill({ d: (x, y) => (g(x, y) - 1.12) * 260, box: [-360, -480, 360, 480] }, (x, y) => { const r = g(x, y), c = rgb(r > 1.04 ? '#d9a566' : r > 0.66 ? '#f3dcb2' : '#a9c37c'), m = 0.95 + noise(x * 0.02, r * 90) * 0.08 + Math.sin(r * 110) * 0.02; return [c[0] * m, c[1] * m, c[2] * m]; });
  big('home-1', 60, 170, 1.7); big('tree', -110, 150, 1.6); big('home-per', 150, 260, 1.6); big('mill-slide', 285, 60, 1.3); big('crate', -230, 270, 1.6); big('p-wall', 180, 400, 1.9); big('p-wall', 240, 430, 1.9); big('nico-jump', -20, 290, 2.5);
} };
/** Paints one picture into another, a little coarse, for the cover. */
function put(s: Pic, name: string, x: number, y: number, k: number): void { const a = ART[name], t = new Pic(a.w, a.h, k * s.k); a.draw(t); const x0 = Math.round((x + s.w / 2) * s.k - t.width / 2), y0 = Math.round((y + s.h / 2) * s.k - t.height / 2); for (let j = 0; j < t.height; j++) for (let i = 0; i < t.width; i++) { const u = x0 + i, v = y0 + j, m = (j * t.width + i) * 4, al = t.px[m + 3]; if (al > 0 && u >= 0 && v >= 0 && u < s.width && v < s.height) s.put((v * s.width + u) * 4, t.px[m] / al, t.px[m + 1] / al, t.px[m + 2] / al, al); } }

// ───────── Buttons and sheets ─────────
export function plate(kind: string, w: number, h: number): Art {
  const c = ({ main: C.roof, quiet: C.pale, gold: C.sun, round: C.pale, card: '#f7e2bd', on: C.sun, jump: C.jump, slide: C.slide, sheet: '#f3d9ac', tag: '#5a3520', say: C.cream, soft: '#fff8e8' } as Record<string, string>)[kind] ?? C.pale, press = ['main', 'quiet', 'gold', 'round', 'jump', 'slide'].includes(kind), m = 10;
  return { w: w + m * 2, h: h + m * 2, k: w * h > 200000 ? 1.2 : 2, draw: (s) => {
    const r = kind === 'sheet' ? 26 : Math.min(h / 2, kind === 'card' || kind === 'on' || kind === 'soft' ? 18 : 30), f = box(0, press ? -3 : 0, w, press ? h - 6 : h, r);
    s.shadow(f, 1, press ? 8 : 5, 7, 0.32, '#3a1c0a'); if (press) wood(s, box(0, 3, w, h - 6, r), mix(c, '#3a1408', 0.42), { round: 5 });
    if (kind === 'tag') { s.fill(f, c, 0.93); s.fill(cut(grow(f, -3), grow(f, -4.6)), C.sun, 0.55); return; }
    wood(s, f, c, { round: press ? 9 : kind === 'sheet' ? 12 : 6, grain: kind === 'sheet' ? 1.8 : 1.1, shine: press ? 0.6 : 0.3 }); if (kind === 'sheet') s.fill(ringed(grow(f, -16), 1.2), '#b9834a', 0.6);
  } };
}
// A screen wider or taller than the design sees more: the edge of these goes on as its own mirror image
for (const n of [0, 1, 2, 3, 4].map((i) => 'sky-' + i).concat('table')) ART[n].grow = [220, 120, 120];
