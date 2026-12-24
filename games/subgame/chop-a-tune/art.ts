// Everything that is seen, one name and one function each. A drawn picture with the same name in PICTURES takes the
// place of the painted one, and nothing else in the game has to change.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, box, circle, curve, cut, join, line, mix, move, noise, oval, poly, rgb, ringed, soft, type RGB, type Shape } from './brush';

/** name → file in assets, filled in when drawn pictures arrive (list: art-tool/manifests/chop-a-tune.json). */
export const PICTURES: Record<string, string> = {};

export const PAL = {
  night: '#2e2238', plum: '#4a3350', wood: '#c98a56', pale: '#f0c890', cream: '#fdf0d8', ink: '#3a2430',
  radish: '#f7f5ea', leaf: '#8fbf5a', carrot: '#f2843a', tofu: '#fbf3dc', lotus: '#e6cfae', red: '#d8503e', teal: '#3f9d96', gold: '#f5c04e',
};

// ───────── People ─────────

/** skin, hair, clothes, then marks: what sits on the head and in the face. */
export interface Face { skin: string; hair: string; wear: string; marks: string }
const S = { a: '#f3c6a0', b: '#e5a97c', c: '#c98658', d: '#f8d8bc', e: '#a86a44' };
const f = (skin: string, hair: string, wear: string, marks: string): Face => ({ skin, hair, wear, marks });
export const FACES: Record<string, Face> = {
  ding: f(S.c, '#4a3a3a', '#5d7fa8', 'short towel stubble'), pupil: f(S.b, '#3a2a2a', '#6fa0c0', 'short towel2 small'), cat: f('#d9a05e', '#b87a3c', '#d9a05e', 'cat'),
  post: f(S.a, '#5a3a2a', '#3f8a5a', 'cap glasses'), twins: f(S.d, '#a8542e', '#e88aa0', 'buns small'), mother: f(S.d, '#8a4326', '#b85a78', 'bun'),
  runner: f(S.e, '#2a2024', '#e8653a', 'short band'), cobbler: f(S.b, '#c9c4bc', '#7a5a3e', 'bald glasses beard'), choir: f(S.a, '#d8d2c8', '#6a4a8a', 'long beard0 bow'),
  hiccup: f(S.a, '#6a3a24', '#d8a23a', 'curls'), watch: f(S.c, '#7a7a80', '#38507a', 'cap moustache'), brother: f(S.a, '#3a2a30', '#4aa0a0', 'short small'),
  uncle: f(S.b, '#8a8a88', '#8a9a5a', 'bald moustache'), umbrella: f(S.d, '#2e2a3a', '#c94f5a', 'long hat'), chess: f(S.a, '#b8b4ac', '#5a5a6a', 'short glasses beard'),
  rope: f(S.b, '#3a2620', '#f0b43c', 'buns small'), mate: f(S.a, '#7a4a2a', '#5aa6d8', 'curls small'), coach: f(S.c, '#2a2626', '#d8503e', 'short stubble band'),
  farmer: f(S.c, '#5a4636', '#7a9a4a', 'straw'), driver: f(S.b, '#6a4a34', '#a8643a', 'straw moustache'), donkey: f('#9a8f94', '#5a4e56', '#8a7f86', 'donkey'),
  boat: f(S.e, '#d8d4cc', '#2f6a8a', 'band beard'), pianist: f(S.d, '#3a3444', '#2f2a3a', 'long bow0'), tuner: f(S.a, '#c8843c', '#5a8a7a', 'short glasses'),
  troupe: f(S.d, '#7a2e3a', '#8a3a7a', 'hat bun'), clown: f('#fbeee0', '#e2583c', '#f0c23c', 'curls nose'), drum: f(S.e, '#241c20', '#d8703a', 'band curls'),
  typist: f(S.a, '#4a2c24', '#6a7ab0', 'bun glasses'), cashier: f(S.b, '#2e2428', '#e07a8a', 'long cap2'), lotus: f(S.c, '#4a4038', '#4f8f7a', 'straw beard0'),
  rain: f(S.d, '#3f4a5a', '#e8c23c', 'hood'), dancer: f(S.b, '#5a2430', '#d84a6a', 'bun bow0'), partner: f(S.c, '#2a2226', '#3a4a7a', 'short moustache bow0'),
  carpenter: f(S.b, '#9a6a3a', '#a87a4a', 'short pencil beard'), tofu: f(S.a, '#dcd8d0', '#f0ead8', 'towel beard0'), host: f(S.a, '#2e2630', '#8a2e3a', 'short bow'),
  tower: f(S.b, '#8a5a3a', '#6a6a8a', 'cap2 moustache'), quarrel: f(S.a, '#4a2e2a', '#c07a3a', 'bun'),
};

/** Head and shoulders. Mouth, brows and hands are pictures of their own, so that they can move. */
function person(id: string): Pic {
  const p = new Pic(170, 150, 1.6), v = FACES[id] ?? FACES.ding, has = (m: string): boolean => v.marks.split(' ').includes(m), y = 6;
  const dark = mix(v.hair, '#000000', 0.12);
  if (has('cat') || has('donkey')) {
    const cat = has('cat');
    p.clay(oval(0, 68, 62, 36), v.wear, { round: 22, shadow: 10 });
    if (cat) for (const s of [-1, 1]) { p.clay(poly([[s * 16, -34], [s * 46, -58], [s * 48, -14]], 5), v.skin, { round: 9 }); p.clay(poly([[s * 27, -34], [s * 41, -46], [s * 42, -24]], 2), '#f0b8a0', { round: 5 }); }
    else for (const s of [-1, 1]) { p.clay(move(oval(0, 0, 11, 34), s * 34, -38, s * 24), v.skin, { round: 11 }); p.clay(move(oval(0, 0, 5, 22), s * 34, -36, s * 24), '#d8b0b0', { round: 5 }); }
    p.clay(cat ? oval(0, y, 53, 42) : oval(0, y - 6, 38, 40), v.skin, { round: 26, shadow: 8 });
    if (cat) { for (const x of [-14, 0, 14]) p.clay(line([[x, -34], [x * 0.8, -20]], 3.4), v.hair, { round: 3 }); p.clay(oval(0, 24, 24, 15), '#f8e2c4', { round: 12 }); p.clay(oval(0, 15, 6, 4), '#c8605a', { round: 4, shine: 0.8 }); }
    else { p.clay(join([oval(0, -42, 12, 12), oval(0, -28, 9, 12)], 8), v.hair, { round: 8 }); p.clay(oval(0, 28, 34, 23), '#d8ccc8', { round: 16, shadow: 4 }); for (const s of [-1, 1]) p.fill(oval(s * 12, 22, 4, 5.5), '#6a5a60'); }
  } else {
    p.clay(join([oval(0, 74, 70, 34), oval(0, 50, 20, 16)], 14), v.wear, { round: 22, shadow: 10 });
    p.clay(poly([[-15, 44], [15, 44], [0, 62]], 3), mix(v.wear, '#ffffff', 0.55), { round: 6 });
    if (has('long')) p.clay(join([oval(0, -8, 51, 46), box(0, 24, 98, 46, 20)], 12), dark, { round: 16, shadow: 6 });
    if (has('bun')) p.clay(circle(0, -50, 19), dark, { round: 14, shadow: 4 });
    if (has('buns')) for (const s of [-1, 1]) p.clay(circle(s * 40, -34, 17), dark, { round: 13, shadow: 4 });
    if (has('curls')) for (let i = 0; i < 9; i++) { const a = Math.PI + (i / 8) * Math.PI; p.clay(circle(Math.cos(a) * 43, -4 + Math.sin(a) * 40, 16), v.hair, { round: 11 }); }
    if (has('hood')) p.clay(oval(0, 0, 58, 56), v.wear, { round: 18, shadow: 7 });
    for (const s of [-1, 1]) p.clay(circle(s * 43, y + 2, 9), v.skin, { round: 8 });
    const small = has('small');
    p.clay(small ? oval(0, y, 43, 39) : join([oval(0, y - 4, 43, 40), oval(0, y + 14, 38, 28)], 10), v.skin, { round: 26, shadow: 7, shine: 0.3 });
    for (const s of [-1, 1]) p.shadow(oval(s * 26, y + 14, 5, 4), 0, 0, 7, 0.45, '#e0604a');
    const top = (cap: Shape): Shape => ({ d: (a, b) => Math.max(oval(0, y - 5, 46, 43).d(a, b), cap.d(a, b)), box: [-48, -46, 48, 20] });
    if (!has('bald') && !has('hood') && !has('curls')) p.clay(top(cut(box(0, -30, 110, 48), oval(small ? 0 : 10, 4, 44, 26))), v.hair, { round: 9, shadow: 2 });
    if (has('curls')) for (const [a, b] of [[-26, -30], [-9, -37], [9, -37], [26, -30]]) p.clay(circle(a, b, 12), v.hair, { round: 9 });
    if (has('bald')) for (const s of [-1, 1]) p.clay(oval(s * 41, y - 8, 7, 13), v.hair, { round: 6 });
    if (has('beard')) p.clay(cut(join([oval(0, y + 30, 32, 21), box(0, y + 16, 74, 20, 10)], 8), oval(0, y + 6, 30, 17)), v.hair, { round: 9, shadow: 2 });
    if (has('stubble')) p.fill(oval(0, y + 26, 28, 13), '#5a4a4a', 0.16);
    p.clay(oval(0, y + 6, has('nose') ? 11 : 7.5, has('nose') ? 10 : 6), has('nose') ? '#e0483c' : mix(v.skin, '#e07050', 0.28), { round: 7, shine: 0.6, shadow: 2 });
    if (has('moustache')) for (const s of [-1, 1]) p.clay(line(curve([[s * 1, y + 15], [s * 11, y + 14], [s * 22, y + 19]], 5, false), 5, 2), v.hair, { round: 4 });
    const crown = (c: string, brim: string | null): void => { p.clay(both2(oval(0, -20, 47, 32), box(0, -36, 110, 34)), c, { round: 12, shadow: 3 }); if (brim) p.clay(oval(0, -18, 40, 8), brim, { round: 6, shadow: 4 }); };
    if (has('cap')) { crown(v.wear, mix(v.wear, '#000000', 0.35)); p.clay(circle(0, -34, 6), PAL.gold, { round: 5, shine: 0.7 }); }
    if (has('cap2')) crown(mix(v.wear, '#ffffff', 0.15), null);
    if (has('straw')) { p.clay(oval(0, -24, 66, 15), '#e8c470', { round: 9, shadow: 6, grain: 2 }); p.clay(both2(oval(0, -28, 38, 28), box(0, -46, 90, 40)), '#eecb7a', { round: 12, grain: 2 }); p.clay(line(curve([[-37, -30], [0, -24], [37, -30]], 6, false), 4), '#b85a3a', { round: 4 }); }
    if (has('hat')) { p.clay(oval(0, -26, 60, 12), v.wear, { round: 8, shadow: 6 }); p.clay(box(0, -46, 56, 38, 12), v.wear, { round: 11 }); p.clay(line([[-27, -32], [27, -32]], 4), PAL.cream, { round: 4 }); }
    if (has('towel') || has('towel2') || has('band')) { const c = has('band') ? PAL.cream : has('towel') ? '#f4f0e4' : '#cfe0ee'; p.clay(line(curve([[-44, -12], [-24, -24], [0, -28], [24, -24], [44, -12]], 5, false), has('band') ? 5 : 7.5), c, { round: 6, shadow: 3 }); if (!has('band')) p.clay(join([circle(38, -20, 8), oval(48, -26, 9, 5)], 5), c, { round: 6 }); }
    if (has('glasses')) { for (const s of [-1, 1]) { p.fill(circle(s * 17, y - 4, 12), '#ffffff', 0.22); p.clay(ringed(circle(s * 17, y - 4, 13), 1.8), '#4a3a40', { round: 2, shine: 0.6 }); } p.clay(line([[-5, y - 5], [5, y - 5]], 1.6), '#4a3a40', { round: 2 }); }
    if (has('bow') || has('bow0')) for (const s of [-1, 1]) p.clay(poly([[0, 52], [s * 17, 44], [s * 17, 62]], 3), PAL.red, { round: 6 });
    if (has('pencil')) p.clay(line([[36, -14], [58, -26]], 3), PAL.gold, { round: 3 });
  }
  // Eyes last: small, dark, with a light in them.
  const ey = has('donkey') ? -10 : y - 4, ex = has('cat') ? 21 : has('donkey') ? 17 : 17;
  for (const s of [-1, 1]) { p.fill(oval(s * ex, ey, 4.3, has('small') ? 5.6 : 5), '#2a1a24'); p.fill(circle(s * ex - 1.4, ey - 1.8, 1.4), '#ffffff'); }
  return p;
}
const both2 = (a: Shape, b: Shape): Shape => ({ d: (x, y) => Math.max(a.d(x, y), b.d(x, y)), box: a.box });
const hand = (skin: string): Pic => { const p = new Pic(50, 44, 1.6); p.clay(join([oval(0, 2, 17, 13), line([[-11, -4], [-13, -11]], 4.6), line([[-3, -6], [-4, -14]], 4.8), line([[5, -6], [6, -13]], 4.8), line([[13, 2], [17, -3]], 4.4)], 4), skin, { round: 9, shadow: 6 }); return p; };

// ───────── Food ─────────

export type Veg = 'r' | 't' | 'c' | 'l';
/**
 * One piece as it lies on the board: `w` long, half as thick at each end as `a` (left) and `b` (right).
 * `first` and `last` tell whether it still has the natural end of the root.
 */
export function food(kind: Veg, w: number, a: number, b: number, first: boolean, last: boolean, done = false): Pic {
  const m = 5, p = new Pic(w + m * 2, Math.max(a, b) * 2 + 20, w > 700 ? 1.3 : 1.7), W2 = w / 2;
  const half = (x: number): number => a + ((b - a) * (x + W2)) / w;
  const end = (x: number): number => { // round at a natural end, only a soft edge at a cut
    const l = x + W2, r = W2 - x, e = (v: number, nat: boolean): number => { const q = nat ? 13 : 2.5; return v >= q ? 1 : v <= 0 ? 0 : Math.sqrt(1 - (1 - v / q) ** 2); };
    return Math.min(e(l, first && kind !== 't'), e(r, last && kind !== 't'));
  };
  const body: Shape = { d: (x, y) => { const h = half(Math.max(-W2, Math.min(W2, x))) * end(Math.max(-W2, Math.min(W2, x))); return Math.max(Math.abs(y) - h, Math.abs(x) - W2); }, box: [-W2, -Math.max(a, b), W2, Math.max(a, b)] };
  p.shadow({ d: body.d, box: body.box }, 1, 6, 6, 0.4);
  const base: Record<Veg, string> = { r: PAL.radish, t: PAL.tofu, c: PAL.carrot, l: PAL.lotus }, col = rgb(base[kind]), L: RGB = [-0.3, -0.62, 0.72];
  p.fill(body, (x, y) => {
    const h = half(x) * Math.max(0.2, end(x)), v = Math.max(-1, Math.min(1, y / h));
    let ny = v, nx = 0, c: RGB = [col[0], col[1], col[2]];
    if (kind === 't') ny = Math.abs(v) > 0.8 ? Math.sign(v) * (Math.abs(v) - 0.8) * 4.2 : 0;
    const le = x + W2, re = W2 - x, lip = kind === 't' ? 5 : 3;
    if (le < lip) nx = -(1 - le / lip) * 0.8; else if (re < lip) nx = (1 - re / lip) * 0.8;
    nx += (soft(x * 0.05, y * 0.06) - 0.5) * 0.2; ny += (soft(x * 0.05 + 40, y * 0.07) - 0.5) * 0.2;
    if (kind === 'r' && first) { const g = Math.max(0, 1 - le / 90); c = [c[0] - 70 * g * g, c[1] - 14 * g * g, c[2] - 120 * g * g]; }
    if (kind === 'r' && noise(x * 0.35, y * 0.03 + 9) > 0.86) c = [c[0] - 12, c[1] - 10, c[2] - 16];
    if (kind === 'c' && noise(x * 0.5, y * 0.035 + 3) > 0.74) c = [c[0] - 26, c[1] - 26, c[2] - 16];
    if (kind === 't') { const g = Math.max(0, noise(x * 0.3, y * 0.3) - 0.72) * 60; c = [c[0] - g, c[1] - g, c[2] - g * 1.5]; }
    if (kind === 'l') { // cut lengthwise: hollow channels show
      const u = ((x + W2) / 46) % 1, row = v < -0.33 ? -0.56 : v > 0.33 ? 0.56 : 0, q = Math.hypot(((row ? u : (u + 0.5) % 1) - 0.5) * 2.5, (v - row) * 4.6);
      if (q < 1.1) { const g = Math.min(1, (1.1 - q) * 4); c = [c[0] - 92 * g, c[1] - 92 * g, c[2] - 84 * g]; ny = -(v - row) * 3 * g + ny * (1 - g); }
    }
    if (done) c = [c[0] * 0.98 + 4, c[1] * 0.9, c[2] * 0.72];
    const nz = Math.sqrt(Math.max(0.05, 1 - Math.min(0.95, nx * nx + ny * ny))), n = Math.hypot(nx, ny, nz), li = Math.max(0, (nx * L[0] + ny * L[1] + nz * L[2]) / n);
    const s = Math.pow(li, 30) * (kind === 'c' || kind === 'l' ? 40 : 8), k = (kind === 'r' ? 0.56 : 0.5) + (kind === 'r' ? 0.46 : 0.62) * li;
    return [c[0] * k + s + (1 - k) * 46, c[1] * k + s + (1 - k) * 14, c[2] * k + s + (1 - k) * 22];
  });
  return p;
}

// ───────── Things ─────────

const wood = (c: string, across: number, along: number): ((x: number, y: number) => RGB) => { const b = rgb(c); return (x, y) => { const g = noise(x * along, y * across + noise(x * 0.012, y * 0.05) * 5), v = (g - 0.5) * 34 + (noise(x * 0.5, y * 0.05) - 0.5) * 8; return [b[0] + v, b[1] + v * 0.9, b[2] + v * 0.7]; }; };

const MAKE: Record<string, () => Pic> = {
  // The stall's counter from above, lit by one lamp; the street lies dark at the upper edge.
  bg() {
    const p = new Pic(960, 540, 1);
    const w = wood('#7a4c3c', 0.05, 0.006), n = rgb(PAL.night);
    p.fill(box(0, 0, 962, 542), (x, y) => { const c = w(x, y), seam = Math.abs(((y + 270 + 20) % 90) - 45) > 43.6 ? 0.72 : 1, l = Math.max(0.42, 1.16 - Math.hypot(x / 640, (y - 10) / 430) * 0.62) * seam; return [c[0] * l, c[1] * l * 0.96, c[2] * l]; });
    // The street: a dark edge with a few far, soft lights.
    p.fill(box(0, -262, 962, 80), (x, y) => { const g = Math.min(1, Math.max(0, (y + 234) / 14)); return [n[0], n[1], n[2], 1 - g * g]; });
    for (const [x, c, r] of [[-430, '#f0a24a', 20], [-250, '#d8604a', 13], [-90, '#f5c04e', 10], [120, '#5aa0b0', 14], [300, '#f0a24a', 17], [440, '#d8604a', 11]] as const) p.shadow(circle(x, -258, r), 0, 0, 16, 0.55, c);
    return p;
  },
  board() {
    const p = new Pic(944, 214, 1.25), s = box(0, -3, 928, 194, 26);
    p.clay(s, PAL.pale, { round: 14, shadow: 12, shine: 0.12, tint: wood('#eebf84', 0.09, 0.008) });
    for (let i = 0; i < 46; i++) { const x = (noise(i * 3.1, 2) - 0.5) * 840, y = (noise(i * 5.3, 9) - 0.5) * 150, l = 10 + noise(i, 4) * 26; p.fill(line([[x, y - l / 2], [x + 2, y + l / 2]], 0.7), '#8a5a34', 0.28); }
    p.clay(ringed(circle(440, -76, 8), 3), '#a86a3c', { round: 3 }); p.fill(circle(440, -76, 6), '#5a3424');
    return p;
  },
  pan() {
    const p = new Pic(944, 164, 1.25), s = box(0, -2, 926, 142, 40);
    p.clay(s, '#5a5260', { round: 12, shadow: 12, shine: 0.7, grain: 0.6 });
    p.clay(box(0, 2, 900, 116, 30), '#3a333e', { round: 5, shine: 0, grain: 0.7 });
    p.fill(box(0, 2, 896, 112, 28), (x, y) => { const v = noise(x * 0.02, y * 0.05) * 16; return [54 + v, 46 + v, 54 + v, 0.75]; });
    p.shadow(oval(-160, -26, 200, 3), 0, 0, 12, 0.35, '#c8b0a0', box(0, 2, 880, 100, 26));
    return p;
  },
  knife() {
    const p = new Pic(60, 250, 1.6);
    p.clay(poly([[-7, -112], [7, -112], [9, 8], [-9, 8]], 3), '#d9dde2', { round: 5, shine: 1, shadow: 7, grain: 0.3 });
    p.fill(box(-5, -52, 2, 112), '#ffffff', 0.7); p.clay(box(0, 14, 26, 12, 5), '#b8923e', { round: 5, shine: 0.7 });
    p.clay(join([box(0, 62, 22, 88, 10), circle(0, 104, 12)], 6), '#8a3f34', { round: 10, shine: 0.5, shadow: 5 });
    for (const y of [40, 66, 92]) p.clay(circle(0, y, 3), PAL.gold, { round: 3, shine: 0.9 });
    return p;
  },
  knob() {
    const p = new Pic(104, 104, 1.8);
    p.clay(circle(0, 0, 44), '#c9c2c8', { round: 9, shine: 0.8, shadow: 7 }); p.clay(circle(0, 0, 35), PAL.red, { round: 15, shine: 0.6 });
    p.clay(line([[0, -6], [0, -29]], 5), PAL.cream, { round: 4 });
    return p;
  },
  flame() {
    const p = new Pic(60, 70, 1.8), s = (k: number): Shape => poly(curve([[0, -30 * k], [9 * k, -12 * k], [19 * k, 4 * k], [14 * k, 22 * k], [0, 28 * k], [-14 * k, 22 * k], [-18 * k, 5 * k], [-7 * k, -4 * k]], 7), 0);
    p.shadow(circle(0, 6, 12), 0, 0, 18, 0.5, '#ff8a3a'); p.clay(s(1), '#f2732c', { round: 12, shine: 0.2 }); p.clay(move(s(0.6), 0, 9), PAL.gold, { round: 8, shine: 0.2 });
    return p;
  },
  glow() { const p = new Pic(120, 120, 0.8); p.shadow(circle(0, 0, 14), 0, 0, 44, 0.9, '#ff9a3c'); return p; },
  shoe() { const p = new Pic(64, 40, 1.6); p.clay(join([oval(8, 6, 21, 10), oval(-14, 0, 12, 13)], 9), '#7a4a36', { round: 9, shadow: 5, shine: 0.6 }); p.clay(line([[-24, 15], [28, 15]], 2.6), '#3a2a2a', { round: 2 }); return p; },
  spoon() { const p = new Pic(56, 130, 1.6); p.clay(join([oval(0, -40, 17, 21), line([[0, -24], [0, 56]], 5, 6)], 8), '#c08a4e', { round: 9, shadow: 6 }); p.clay(oval(0, -42, 10, 14), '#9a6636', { round: 5 }); return p; },
  onion() { const p = new Pic(44, 44, 2); p.clay(ringed(circle(0, 0, 13), 4.4), '#7fbf4a', { round: 4, shadow: 5, shine: 0.6 }); p.clay(ringed(circle(0, 0, 6), 1.8), '#dff0b0', { round: 2 }); return p; },
  onion0() { const p = new Pic(44, 44, 2); p.fill(ringed(circle(0, 0, 13), 3.6), '#5a3a3a', 0.26); return p; },
  coin() { const p = new Pic(40, 40, 2); p.clay(circle(0, 0, 15), PAL.gold, { round: 5, shadow: 4, shine: 0.8 }); p.clay(ringed(circle(0, 0, 9), 1.4), '#c98a2a', { round: 2 }); return p; },
  mouth() { const p = new Pic(30, 26, 2); p.fill(oval(0, 0, 9, 8), '#6a2430'); p.fill(oval(0, 4, 6, 4), '#e07a74'); return p; },
  smile() { const p = new Pic(30, 26, 2); p.fill(line(curve([[-8, -2], [0, 3], [8, -2]], 6, false), 1.7), '#6a2430'); return p; },
  wry() { const p = new Pic(30, 26, 2); p.fill(line(curve([[-7, 2], [-1, -1], [7, 1]], 6, false), 1.7), '#6a2430'); return p; },
  brow() { const p = new Pic(24, 14, 2); p.fill(line(curve([[-8, 2], [0, -2], [8, 1]], 6, false), 2.5, 1), '#3a2630'); return p; },
  ear() { const p = new Pic(40, 40, 2); p.clay(circle(-6, 8, 7), PAL.cream, { round: 5 }); p.clay(line([[0, 8], [0, -13], [12, -9]], 2.6), PAL.cream, { round: 3 }); return p; },
  swap() { const p = new Pic(40, 40, 2); for (const s of [-1, 1]) { p.clay(line(curve([[s * -11, s * -2], [s * -6, s * -9], [s * 4, s * -9]], 6, false), 2.6), PAL.cream, { round: 3 }); p.clay(poly([[s * 3, s * -15], [s * 12, s * -8], [s * 3, s * -3]], 1), PAL.cream, { round: 3 }); } return p; },
  root: () => food('r', 116, 22, 20, true, true),
  jar() { const p = new Pic(70, 84, 1.6); p.clay(box(0, 6, 52, 60, 14), '#a8c8c0', { round: 12, shine: 1, shadow: 7 }); p.clay(box(0, -28, 44, 14, 5), PAL.red, { round: 6, shadow: 3 }); return p; },
  sign() { const p = new Pic(560, 170, 1.5); for (const x of [-190, 190]) p.clay(line([[x, -84], [x, -40]], 4), '#5a3a34', { round: 4 }); p.clay(box(0, 12, 530, 116, 30), '#a8503c', { round: 16, shadow: 12, shine: 0.3 }); p.clay(box(0, 12, 500, 90, 22), '#f6dfb2', { round: 6, shine: 0.1 }); return p; },
  plate() { const p = new Pic(170, 126, 1.6); p.clay(box(0, 0, 156, 112, 22), '#6a4652', { round: 10, shadow: 8, shine: 0.25 }); return p; },
};
const BOWLS = ['#f4ead6', '#5a8fc8', '#7fb06a', '#e0a03c', '#d86a7a', '#8a6ab0', '#3a3440'];
for (let i = 0; i < BOWLS.length; i++) MAKE['bowl' + i] = () => { const p = new Pic(80, 80, 1.8); p.clay(circle(0, 0, 33), BOWLS[i], { round: 9, shadow: 8, shine: 0.8 }); p.clay(circle(0, 0, 25), mix(BOWLS[i], '#3a2020', 0.3), { round: 4, shine: 0, grain: 0.5 }); p.clay(circle(0, 1, 23), '#c98a4a', { round: 3, shine: 0.6 }); return p; };
for (const id of Object.keys(FACES)) { MAKE['p.' + id] = () => person(id); MAKE['h.' + id] = () => hand(FACES[id].skin); }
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
let serial = 0;
/** A picture made for one occasion (a cut piece). Give it back with `forget`. */
export function once(ctx: Ctx, p: Pic): string { const id = 'cut.' + serial++; paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); return id; }
export function forget(ctx: Ctx, id: string): void { paint(ctx).drop(id); }
