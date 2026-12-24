// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// Manner: a poster printed in a few flat inks. No outlines; shade is made of dots; the ink has tiny holes.
// Only the dominoes are vermilion. 40 units are one step of the street.

import { all, blob, box, both, circle, fbm, hash, join, line, lum, minus, mix, move, noise, oval, poly, rgba, Sheet, smooth, type Form, type Ink, type P, type PutOptions } from './brush';

/** Pictures from files, once they exist: name → file. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Sheet) => void }

export const C = { paper: '#f6ecd6', sand: '#e6d3ae', mist: '#bccfd4', slate: '#6d8fa1', navy: '#22395a', red: '#ea4a2b', dark: '#b52f1b', sun: '#f4bd45', skin: '#efbf95' };

export const STYLE = {
  ink: C.navy, dim: '#1a2b45a8', ring: '#f4bd45', digits: false, least: 24,
  /** The sign font is this much wider than usual in English. */
  broad: 1.3,
  buttons: {
    main: { ink: C.paper, font: 'sign', lift: 4 },
    quiet: { ink: C.navy, font: 'sign', lift: 4 },
    gold: { ink: C.navy, font: 'sign', lift: 4 },
    round: { ink: C.navy, font: 'sign' },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};

// ───────── The press: flat ink, and dots for shade ─────────
const ink = (c: string, seed = 0): Ink => { const b = rgba(c); return (x, y) => { const n = fbm(x / 26, y / 26, seed); return hash(Math.round(x * 1.7), Math.round(y * 1.7), seed) > 0.992 ? lum(b, 1.1) : lum(b, 0.965 + n * 0.07); }; };
const flat = (s: Sheet, f: Form, c: string, o?: PutOptions): Sheet => s.put(f, ink(c, 3), o);
/** Shade of dots inside a shape; `t` says how strong at each place, 0 to 1. */
const dots = (s: Sheet, f: Form, c: string, t: (x: number, y: number) => number, pitch = 5, alpha = 0.55): Sheet => s.put({
  ...f, d: (x, y) => {
    const d = f.d(x, y); if (d > 1) return d;
    const u = (x + y) * 0.7071 / pitch, v = (x - y) * 0.7071 / pitch, a = (u - Math.round(u)) * pitch, b = (v - Math.round(v)) * pitch;
    return Math.max(d, Math.hypot(a, b) - Math.sqrt(Math.max(0, Math.min(1, t(x, y)))) * pitch * 0.72);
  },
}, c, { alpha });
const up = (a: number, b: number) => (_: number, y: number): number => (y - a) / (b - a);
const across = (a: number, b: number) => (x: number): number => (x - a) / (b - a);
const paperish = (s: Sheet): Sheet => s.grain(0.03, 1.1);

// ───────── The domino ─────────
export const TALL = 132, THICK = 24;
const domino = (n: number, bad = false): Art => ({
  w: THICK + 4, h: TALL + 4, k: 2.2, draw: (s) => {
    const f = box(0, 0, THICK, TALL, 5);
    flat(s, f, bad ? C.sun : C.red);
    s.put(both(f, box(-THICK / 2, 0, 10, TALL)), bad ? '#d8961f' : C.dark, { alpha: 0.9 });
    dots(s, f, bad ? '#b97713' : C.dark, up(20, -66), 4.4, 0.6);
    s.put(both(f, box(6, 62, 18, 5, 2)), '#ff8b67', { alpha: bad ? 0 : 0.9 });
    for (let i = 0; i < n; i++) s.put(circle(3, 46 - i * 19, 6.4), C.paper);
  },
});

// ───────── Pim, Ode and the cat ─────────
const eye = (s: Sheet, x: number, y: number, r = 2.6): void => { s.put(oval(x, y, r, r * 1.35), C.navy); };
/** Pim's head, looking right, middle of the neck at 0, 0. */
const head = (s: Sheet, mood: 0 | 1 | 2): void => {
  s.put(blob([[-17, 34], [-27, 42], [-21, 45], [-12, 41], [-2, 41]]), C.navy);
  s.put(box(-2, 2, 11, 12, 3), '#dba679');
  flat(s, blob([[-16, 12], [-17, 28], [-6, 39], [10, 37], [18, 24], [16, 9], [4, 4], [-10, 5]]), C.skin);
  flat(s, join(blob([[-19, 14], [-22, 30], [-10, 44], [8, 44], [19, 34], [14, 31], [2, 34], [-7, 27], [-9, 14]]), blob([[-2, 41], [4, 55], [15, 57], [9, 50], [8, 42]])), C.navy);
  s.put(oval(-6, 19, 4, 5), C.skin); s.put(circle(11, 13, 3.6), '#e48f73', { alpha: 0.7 });
  if (mood === 1) { s.put(circle(11, 24, 5.6), C.paper); eye(s, 12, 24, 2); s.put(oval(14, 11, 3, 3.6), '#8c3a2a'); s.put(line([[6, 32], [14, 33]], 1.8), C.navy); }
  else if (mood === 2) { s.put(line([[7, 24], [11, 27], [15, 24]], 2.2), C.navy); s.put(both(circle(11, 14, 6), box(11, 10, 14, 8)), '#8c3a2a'); }
  else { eye(s, 11, 24); s.put(line([[8, 12], [13, 11.5], [16, 13.5]], [1.6, 2.2, 1.4]), '#8c3a2a'); }
};
/** Body with bag; hips at 0, -20; neck at 2, 22. */
const torso = (s: Sheet): void => {
  // The bag, nearly as big as she is, dominoes looking out of it.
  s.push(-23, 8, 1, 8);
  for (let i = 0; i < 4; i++) { s.put(box(-10 + i * 7.4, 33 + hash(i, 3) * 7, 6, 26, 1.5), i % 2 ? C.red : '#d63f22'); s.put(circle(-10 + i * 7.4, 41 + hash(i, 3) * 7, 1.5), C.paper); }
  const bag = blob([[-17, 26], [-20, -8], [-14, -26], [10, -27], [17, -10], [15, 26]]);
  flat(s, bag, C.sand); dots(s, bag, '#a37b45', (x, y) => 0.55 - (x + y) / 60, 4, 0.6);
  s.put(both(bag, box(0, 24, 40, 7)), '#c9a466'); s.put(box(-3, -6, 17, 15, 3), '#d2b078'); s.pop();
  const coat = blob([[-13, 20], [-15, -4], [-18, -25], [16, -25], [15, -2], [12, 20], [0, 25]]);
  flat(s, coat, '#2f5580'); dots(s, coat, C.navy, (x, y) => 0.5 - (y + x) / 50, 4, 0.75);
  s.put(line([[-9, 21], [-2, 4], [-8, -14]], 4.5), '#c9a466'); s.put(circle(8, 8, 2.1), C.sun); s.put(circle(9, -3, 2.1), C.sun);
  s.put(both(coat, box(0, -23, 50, 5)), C.navy);
};
const limb = (w: number, h: number, a: number, b: number, c: string, end?: (s: Sheet) => void): Art => ({ w, h, k: 2.4, draw: (s) => { const f = line([[0, h / 2 - w / 2], [0, -h / 2 + w / 2 + 2]], [a, b]); flat(s, f, c); dots(s, f, C.navy, across(w / 2, -w / 2), 3.4, 0.35); end?.(s); } });

const ode = (s: Sheet, push: boolean): void => {
  s.push(0, 0, 1, push ? -13 : 0);
  s.put(line([[-9, -26], [push ? -20 : -10, -44], [push ? -30 : -10, -62]], [13, 11]), C.navy); s.put(line([[8, -26], [push ? 14 : 9, -44], [9, -62]], [13, 11]), '#2b4668');
  s.put(box(push ? -28 : -6, -63, 19, 9, 4), '#8a5a34'); s.put(box(13, -63, 19, 9, 4), '#8a5a34');
  const b = blob([[-14, 22], [-17, -6], [-16, -30], [16, -30], [16, -4], [13, 22]]);
  flat(s, b, C.sun); dots(s, b, '#c07a1d', (x, y) => 0.45 - (x + y) / 50, 4, 0.7);
  s.put(join(line([[9, 16], [push ? 26 : 16, push ? 17 : 0], [push ? 46 : 14, push ? 18 : -14]], [10, 8])), '#d89a2a'); s.put(circle(push ? 47 : 14, push ? 18 : -16, 5.5), C.skin);
  s.push(0, 18, 1.02, 0);
  s.put(box(-2, 2, 11, 12, 3), '#dba679');
  flat(s, blob([[-16, 12], [-17, 28], [-6, 38], [10, 37], [17, 24], [16, 9], [4, 4], [-10, 5]]), C.skin);
  flat(s, blob([[-19, 16], [-20, 34], [-6, 46], [14, 43], [22, 33], [10, 33], [-6, 31], [-10, 17]]), '#7a4a2a');
  eye(s, 10, 24); s.put(push ? oval(11, 12, 4, 3.4) : line([[6, 13], [11, 10.5], [15, 13]], 2), '#8c3a2a'); s.put(circle(8, 14, 0.1), C.navy);
  s.pop(); s.pop();
};
const cat = (s: Sheet, swat: boolean): void => {
  s.put(line([[-18, -26], [-30, -20], [-31, -4], [-25, 2]], [7, 5]), '#40566e');
  const b = blob([[-16, -28], [-19, -12], [-8, 4], [8, 4], [14, -12], [13, -29], [0, -31]]);
  flat(s, b, '#52697f'); dots(s, b, C.navy, up(6, -34), 4, 0.6);
  flat(s, blob([[-13, 8], [-14, 27], [-6, 22], [6, 22], [14, 28], [14, 8], [2, 0]]), '#52697f');
  s.put(blob([[-4, -10], [-6, -27], [7, -27], [6, -8]]), C.paper); s.put(blob([[-5, 7], [2, 11], [9, 7], [2, 2]]), C.paper);
  for (const x of [-3, 8]) { s.put(circle(x, 13, 3.6), C.sun); s.put(oval(x, 13, 1.3, 3), C.navy); }
  s.put(poly([[1, 9], [4, 9], [2.5, 7]]), C.navy);
  if (swat) { s.put(line([[8, -8], [22, 2], [30, 12]], [9, 8]), '#52697f'); s.put(circle(31, 13, 5.4), C.paper); } else s.put(join(oval(-5, -29, 7, 4), oval(8, -29, 7, 4)), C.paper);
};

// ───────── What stands in the way ─────────
const weight = (s: Sheet, n: number, x: number, y: number, col = false): void => { for (let i = 0; i < n; i++) s.put(circle(x + (col ? 0 : (i - (n - 1) / 2) * 19), y - (col ? i * 19 : 0), 6.6), C.paper); };
const wood = (s: Sheet, f: Form, c: string, d: string): void => { flat(s, f, c); dots(s, f, d, (x, y) => 0.35 + (noise(x / 5, y / 60) - 0.5) * 0.8 - y / 300, 4, 0.6); };
const THING: Record<string, Art> = {
  box: { w: 92, h: 90, k: 1.8, draw: (s) => { const f = box(0, 0, 84, 82, 3); flat(s, f, '#d6ab70'); dots(s, f, '#96672f', (x, y) => 0.4 - (x * -0.6 + y) / 110, 4.6, 0.6); s.put(box(0, 33, 84, 16, 2), '#c1935a'); s.put(box(0, 26, 15, 30), C.sand); s.put(line([[-42, 24], [42, 24]], 2), '#8a5f2d'); weight(s, 1, 0, -14); } },
  door: { w: 74, h: 176, k: 1.8, draw: (s) => { const f = box(0, 0, 66, 168, 5); wood(s, f, '#8f6040', '#4f3020'); s.put(minus(box(0, 0, 66, 168, 5), box(0, -4, 48, 152, 3)), '#6d452c'); s.put(box(0, 44, 38, 40, 3), '#6d452c'); s.put(box(0, -44, 38, 46, 3), '#7c5136'); s.put(circle(20, -4, 5), C.sun); weight(s, 2, 0, 44); } },
  tub: { w: 100, h: 118, k: 1.8, draw: (s) => { const f = poly([[-46, 46], [-37, -54], [37, -54], [46, 46]], 4); wood(s, f, '#a67a4d', '#5a3a20'); for (const x of [-26, -9, 9, 26]) s.put(line([[x * 1.14, 46], [x, -54]], 1.6), '#5a3a20', { alpha: 0.6 }); for (const y of [26, -36]) s.put(both(f, box(0, y, 110, 9)), C.slate); s.put(oval(0, 48, 49, 8), '#7d5836'); s.put(oval(0, 48, 43, 5.4), C.mist); weight(s, 3, 0, -4); } },
  gate: { w: 74, h: 194, k: 1.8, draw: (s) => { const bars: Form[] = []; for (const x of [-26, -9, 9, 26]) bars.push(line([[x, -88], [x, 78]], 8), poly([[x - 6, 76], [x, 94], [x + 6, 76]])); flat(s, join(...bars), '#33465c'); for (const y of [62, -4, -72]) s.put(box(0, y, 68, 13, 3), '#48607a'); const p = box(0, 22, 40, 88, 6); flat(s, p, '#33465c'); dots(s, p, C.navy, up(60, -40), 4, 0.8); weight(s, 4, 0, 50, true); } },
};

// ───────── The street ─────────
/** Paving of eight steps, the wall under it; ground level is 150 above the middle. */
const road = (s: Sheet): void => {
  flat(s, box(0, -20, 324, 340), '#7f9dac'); dots(s, box(0, -20, 324, 340), C.navy, up(140, -190), 6, 0.6);
  for (let r = 0; r < 7; r++) for (let i = 0; i < 5; i++) { const w = 64, x = -160 + (i + 0.5) * w + (r % 2 ? 32 : 0); const f = box(x > 160 ? x - 320 : x, 96 - r * 40, 58, 34, 6); if (hash(i, r) > 0.35) s.put(f, hash(i, r, 2) > 0.5 ? '#8fabb8' : '#7391a1', { alpha: 0.55 }); }
  s.put(box(0, 134, 324, 32), ink(C.paper, 5)); s.put(box(0, 121, 324, 7), '#c7b48c'); s.put(box(0, 115, 324, 6), C.navy, { alpha: 0.3 });
  for (let i = 0; i < 8; i++) s.put(line([[-160 + i * 40 + 20, 148], [-160 + i * 40 + 16, 126]], 1.8), '#c7b48c');
};
const EMBLEM: ((s: Sheet) => void)[] = [
  (s) => { flat(s, blob([[-24, -8], [-20, 10], [0, 16], [20, 10], [24, -8], [0, -14]]), '#c98a45'); for (const x of [-10, 2, 14]) s.put(line([[x - 5, -2], [x + 1, 10]], 3.4), C.paper); },
  (s) => { s.put(join(line([[-13, -8], [15, 22]], [5, 2.4]), line([[13, -8], [-15, 22]], [5, 2.4])), C.navy); s.put(minus(circle(-15, -14, 9), circle(-15, -14, 4.6)), C.slate); s.put(minus(circle(15, -14, 9), circle(15, -14, 4.6)), C.slate); },
  (s) => { s.put(minus(both(circle(0, -14, 27), box(0, 4, 60, 34)), circle(0, -16, 14)), ink(C.slate)); s.put(join(line([[-26, -17], [-13, -13], [0, -17], [13, -13], [26, -17]], 4)), C.navy); },
  (s) => { s.put(poly([[-24, -20], [-24, -8], [-8, -8], [-8, 4], [8, 4], [8, 16], [24, 16], [24, -20]], 1), ink(C.slate)); s.put(join(box(-16, -7, 16, 4), box(0, 5, 16, 4), box(16, 17, 16, 4)), C.navy); },
  (s) => { s.put(join(oval(-3, 0, 20, 11), poly([[14, 0], [26, 11], [26, -11]], 1)), ink(C.slate)); s.put(circle(-13, 3, 2.6), C.paper); s.put(line([[-5, 8], [-2, 0], [-5, -8]], 2), C.paper); },
  (s) => { s.put(both(circle(0, -2, 22), box(0, -13, 50, 22)), ink('#a67a4d')); for (const x of [-11, 0, 11]) s.put(line([[x, 2], [x + 5, 9], [x - 3, 15], [x + 3, 23]], [4, 2]), C.slate); },
  (s) => { s.push(0, 4, 0.72); cat(s, false); s.pop(); },
  (s) => { s.put(circle(0, 0, 5), C.navy); for (let i = 0; i < 4; i++) { s.push(0, 0, 1, i * 90 + 20); s.put(line([[0, 0], [0, 25]], 2.6), C.navy); s.put(box(6, 15, 9, 18, 1), i % 2 ? C.sun : C.slate); s.pop(); } },
  (s) => { s.put(blob([[-26, 12], [-14, 6], [20, 8], [22, 16], [-14, 16]]), C.navy); s.put(poly([[-8, 8], [10, 8], [7, -6], [16, -18], [-14, -18], [-6, -6]], 1), ink('#33465c')); },
  (s) => { s.put(line([[-26, 18], [26, 18]], 3.4), C.navy); s.put(blob([[-20, 18], [-20, -18], [-10, -14], [0, -19], [0, 18]]), ink(C.slate)); s.put(blob([[4, 18], [4, -10], [13, -6], [22, -11], [22, 18]]), ink(C.sun)); },
  (s) => { s.put(poly([[-26, 14], [26, -14], [26, -20], [-26, -20]], 1), ink(C.slate)); s.push(0, 8, 1, -28); s.put(box(0, 4, 5, 15, 1), C.red); s.put(box(11, 4, 5, 15, 1), C.red); s.pop(); },
  (s) => { bell(s, 0.66); },
];
const bell = (s: Sheet, z: number): void => { s.push(0, 0, z); s.put(circle(0, -26, 7), C.navy); const f = blob([[0, 32], [-15, 24], [-19, 0], [-30, -20], [0, -25], [30, -20], [19, 0], [15, 24]]); flat(s, f, C.sun); dots(s, f, '#b8741c', across(-6, 34), 4.4, 0.75); s.put(both(f, box(0, -14, 80, 5)), '#c98a26'); s.put(line([[-9, 18], [-12, 0]], 5), '#fbe2a0'); s.put(circle(0, 34, 5), C.navy); s.pop(); };
const pane = (s: Sheet, x: number, y: number, w: number, h: number, lit: boolean): void => { s.put(box(x, y, w + 9, h + 9, 2), C.paper); s.put(box(x, y, w, h), lit ? ink(C.sun) : ink('#47627c')); if (lit) dots(s, box(x, y, w, h), '#d58a22', up(y + h / 2, y - h / 2), 4, 0.5); else s.put(poly([[x - w / 2, y + h / 2], [x, y + h / 2], [x - w / 2, y - h * 0.2]]), '#6d8fa1', { alpha: 0.6 }); s.put(join(line([[x, y - h / 2], [x, y + h / 2]], 3), line([[x - w / 2, y], [x + w / 2, y]], 3)), C.paper); s.put(box(x, y - h / 2 - 7, w + 18, 6, 1), C.navy, { alpha: 0.55 }); };
/** A house of the street; its foot is at the lower edge. */
const HOUSE = [[0, 330, 380], [1, 300, 440], [2, 350, 350], [4, 320, 410], [5, 370, 390], [8, 340, 360], [9, 320, 430], [7, 330, 450]] as const;
const house = (n: number): Art => {
  const [sign, w, h] = HOUSE[n];
  return {
    w: w + 30, h: h + 70, k: 1.35, draw: (s) => {
      const y0 = -(h + 70) / 2, top = y0 + h * 0.74, wall = [C.mist, C.paper, '#a9c0c8', C.sand, '#d5dedc', '#93adb9', '#efdfbd', C.mist][n], roof = ['#3b5674', C.slate, C.navy, '#4d6c84', '#3b5674', C.navy, C.slate, '#4d6c84'][n];
      const b = box(0, (y0 + top) / 2, w, top - y0);
      flat(s, b, wall); dots(s, b, C.slate, (x, y) => (x / w + 0.5) * 0.45 - (y - y0) / h * 0.15, 6, 0.55);
      const r = n % 3 === 0 ? poly([[-w / 2 - 13, top], [-w * 0.3, y0 + h], [w * 0.3, y0 + h], [w / 2 + 13, top]]) : n % 3 === 1 ? poly([[-w / 2 - 13, top], [0, y0 + h + 24], [w / 2 + 13, top]]) : poly([[-w / 2 - 13, top], [-w / 2 - 6, top + 62], [w / 2 + 6, top + 62], [w / 2 + 13, top]]);
      s.put(box(w * 0.27, y0 + h + 4, 26, 84), ink('#8aa3ad')); s.put(box(w * 0.27, y0 + h + 44, 36, 10), C.navy);
      flat(s, r, roof); dots(s, r, C.navy, (x, y) => 0.2 + (x / w) * 0.6 + (Math.floor((y - top) / 13) % 2 ? 0.18 : 0), 5, 0.7);
      s.put(both(box(0, top - 7, w, 14), b), C.navy, { alpha: 0.32 });
      const cols = w > 330 ? 4 : 3, y2 = y0 + h * 0.56;
      for (let i = 0; i < cols; i++) pane(s, (i - (cols - 1) / 2) * (w / cols) * 0.94, y2, 36, 48, hash(i, n) > 0.42);
      // The shop below: awning, window, door.
      const aw = w * 0.56, ax = -w * 0.17, ay = y0 + 142;
      s.put(box(ax, y0 + 72, aw - 14, 92, 3), C.paper); s.put(box(ax, y0 + 72, aw - 26, 80, 2), ink(C.sun)); dots(s, box(ax, y0 + 72, aw - 26, 80, 2), '#d58a22', up(y0 + 112, y0 + 30), 5, 0.6);
      for (let i = 0; i < 4; i++) s.put(blob([[ax - aw * 0.36 + i * aw * 0.23, y0 + 34], [ax - aw * 0.38 + i * aw * 0.23, y0 + 54 + (i % 2) * 14], [ax - aw * 0.27 + i * aw * 0.23, y0 + 52 + (i % 2) * 14], [ax - aw * 0.27 + i * aw * 0.23, y0 + 34]]), '#9a6426', { alpha: 0.75 });
      const n5 = 6; for (let i = 0; i < n5; i++) { const q = aw / n5, x = ax - aw / 2 + (i + 0.5) * q; s.put(join(poly([[x - q / 2, ay], [x + q / 2, ay], [x + q / 2 + (x - ax) * 0.08, ay - 34], [x - q / 2 + (x - ax) * 0.08, ay - 34]]), circle(x + (x - ax) * 0.08, ay - 34, q * 0.52)), ink(i % 2 ? C.paper : roof)); }
      s.put(box(w * 0.31, y0 + 62, 66, 124, 4), C.paper); s.put(box(w * 0.31, y0 + 58, 54, 116, 3), ink('#3b5674')); s.put(box(w * 0.31, y0 + 88, 36, 40, 2), ink(C.sun)); s.put(circle(w * 0.31 + 19, y0 + 52, 4), C.sun);
      // The sign on its arm.
      s.put(circle(w * 0.31, y0 + 164, 31), C.navy); s.put(circle(w * 0.31, y0 + 164, 27.5), ink(C.paper)); s.push(w * 0.31, y0 + 164, 0.74); EMBLEM[sign](s); s.pop();
      s.put(box(0, y0 + 5, w, 10), C.navy, { alpha: 0.35 });
    },
  };
};
const sky = (n: number): Art => ({
  w: 1280, h: 720, k: 1, draw: (s) => {
    const [a, b, d, sun] = [['#f0a95c', '#fbe6b8', '#f7cf86', '#fff3cf'], ['#dd8a6a', '#f8d3a2', '#efae83', '#fff0c4'], ['#5d7391', '#e6b79c', '#a78f98', '#f8dcae'], ['#1b2c4a', '#5b7690', '#33496a', '#f6ecd6']][n];
    s.put(all(1280, 720), (x, y) => mix(b, a, smooth((y + 200) / 560) + (fbm(x / 200, y / 90) - 0.5) * 0.06));
    dots(s, all(1280, 720), a, (_, y) => smooth((y + 60) / 420) * 0.8, 9, 0.5);
    s.put(circle(330, 150, 74), sun); dots(s, circle(330, 150, 74), d, up(180, 60), 8, 0.7);
    if (n === 3) for (let i = 0; i < 60; i++) s.put(circle((hash(i, 1) - 0.5) * 1280, 60 + hash(i, 2) * 290, 1 + hash(i, 3) * 2), C.paper, { alpha: 0.8 });
    for (let i = 0; i < 6; i++) { const x = -560 + i * 230 + hash(i, 5) * 80, y = 120 + hash(i, 6) * 170, w = 90 + hash(i, 7) * 90; const f = join(box(x, y, w * 1.7, 20, 10), box(x + w * 0.2, y + 17, w, 20, 10), box(x - w * 0.1, y - 15, w * 1.1, 14, 7)); s.put(f, ink(n === 3 ? '#3d5575' : '#fff4da'), { alpha: n === 3 ? 0.9 : 0.75 }); dots(s, f, d, up(y + 24, y - 24), 7, 0.6); }
  },
});
const far = (s: Sheet): void => {
  let x = -640, i = 0;
  while (x < 640) { const w = Math.min(640 - x, 60 + hash(i, 2) * 80), use = 640 - x - w < 50 ? 640 - x : w, h = 90 + hash(i, 3) * 130, c = hash(i, 4) > 0.5 ? '#9db6c0' : '#8ba8b5'; const f = hash(i, 5) > 0.5 ? poly([[x, -160], [x, h - 160], [x + use / 2, h - 122], [x + use, h - 160], [x + use, -160]]) : poly([[x, -160], [x, h - 150], [x + use, h - 150], [x + use, -160]]); flat(s, f, c); dots(s, f, C.slate, (a, y) => 0.7 - (y + 160) / 190, 6, 0.5); if (hash(i, 6) > 0.4) for (let q = 0; q < 2; q++) s.put(box(x + use * (0.32 + q * 0.34), h - 190, 10, 16), C.sun, { alpha: 0.85 }); x += use; i++; }
};
const tower = (s: Sheet): void => {
  const b = box(0, -40, 170, 560); flat(s, b, C.sand); dots(s, b, C.slate, (x) => 0.2 + x / 200, 6, 0.6);
  s.put(box(0, 236, 200, 18, 2), C.navy); s.put(box(0, 120, 190, 14, 2), C.slate);
  s.put(both(join(circle(0, 200, 46), box(0, 166, 92, 68)), box(0, 180, 120, 130)), C.navy); s.push(0, 184, 0.9); bell(s, 1); s.pop();
  const r = poly([[-108, 244], [0, 330], [108, 244]]); flat(s, r, '#3b5674'); dots(s, r, C.navy, across(-80, 110), 5, 0.7);
  s.put(circle(0, 40, 52), C.navy); s.put(circle(0, 40, 46), ink(C.paper)); for (let i = 0; i < 12; i++) s.put(circle(Math.sin(i * 0.5236) * 37, 40 + Math.cos(i * 0.5236) * 37, i % 3 ? 2 : 3.6), C.navy); s.put(join(line([[0, 40], [0, 68]], 5), line([[0, 40], [18, 30]], 5)), C.navy);
  pane(s, 0, -90, 36, 60, true); s.put(both(join(circle(0, -230, 34), box(0, -280, 68, 100)), box(0, -260, 90, 122)), ink('#3b5674'));
};

// ───────── The fan on which the stamps are collected ─────────
const wedge = (half: number, r0: number, r1: number): Form => ({ d: (x, y) => { const r = Math.hypot(x, y + 380), a = Math.abs(Math.atan2(x, y + 380)); return Math.max(r0 - r, r - r1, (a - half) * r); }, x0: -80, y0: -200, x1: 80, y1: 200 });
const leaf = (kind: 0 | 1 | 2): Art => ({
  w: 156, h: 400, k: 1.6, draw: (s) => {
    const f = wedge(0.1306, 188, 576), c = [['#8aa3b0', '#7893a2'], [C.paper, '#e9dcc0'], ['#fbe3a4', '#f2cd74']][kind];
    s.put(f, (x, y) => lum(rgba(x < 0 ? c[0] : c[1]), 0.97 + fbm(x / 20, y / 20) * 0.06));
    if (kind === 2) for (let i = 0; i < 5; i++) s.put(both(f, { ...minus(circle(0, -380, 560 - i * 78), circle(0, -380, 556 - i * 78)), x0: -80, x1: 80, y0: -200, y1: 200 }), C.sun);
    dots(s, f, C.slate, (x) => (x > 0 ? 0.35 - x / 260 : 0.05), 5, kind ? 0.4 : 0.6);
    s.put(both(f, { ...minus(circle(0, -380, 580), circle(0, -380, 566)), x0: -80, x1: 80, y0: 100, y1: 200 }), kind ? '#3b5674' : '#5e7a8a');
    s.put(line([[0, -192], [0, -170]], 4), C.navy, { alpha: 0.4 });
  },
});
const stamp = (n: number, c: string): Art => ({
  w: 66, h: 66, k: 2.4, draw: (s) => {
    const r = circle(0, 0, 31);
    s.put(r, ink(c)); s.put(minus(circle(0, 0, 28.5), circle(0, 0, 26.6)), C.paper);
    if (n === 0) { s.put(blob([[0, 17], [-9, 12], [-11, 0], [-17, -9], [0, -12], [17, -9], [11, 0], [9, 12]]), C.paper); s.put(circle(0, -15, 4), C.paper); }
    else if (n === 1) { s.push(-9, 0, 1, -24); s.put(box(0, 0, 9, 32, 2), C.paper); s.pop(); s.put(join(circle(13, 8, 5.4), line([[12, 2], [9, -8], [15, -17]], [6, 4]), line([[10, -6], [3, -12]], 4)), C.paper); }
    else { s.put(blob([[-13, 8], [-15, -12], [0, -17], [15, -12], [13, 8]]), C.paper); for (const x of [-8, 0, 8]) s.put(box(x, 12, 5.4, 12, 1), C.paper); }
    for (let i = 0; i < 26; i++) s.put(circle((hash(i, n) - 0.5) * 60, (hash(i, n + 5) - 0.5) * 60, 0.6 + hash(i, 9)), C.paper, { alpha: 0.35 });
  },
});

const ico = (f: (s: Sheet) => void): Art => ({ w: 64, h: 64, k: 2, draw: f });
export function plate(kind: string, w: number, h: number): Art {
  return {
    w: w + 8, h: h + 12, k: w > 500 ? 1.3 : 2, draw: (s) => {
      const c: Record<string, [string, string]> = { main: ['#2f5580', C.navy], quiet: [C.paper, '#a9bcc2'], gold: [C.sun, '#c98a26'], round: [C.paper, '#a9bcc2'], sheet: [C.paper, C.slate], tag: [C.navy, C.navy], card: ['#fdf6e4', '#c7b48c'], shut: ['#c9d4d3', '#a9bcc2'] };
      const [a, b] = c[kind] ?? c['quiet'], r = kind === 'round' ? h / 2 : Math.min(kind === 'sheet' ? 26 : 16, h / 2), low = kind === 'tag' ? 0 : 7;
      if (low) s.put(box(0, -low / 2, w, h, r), kind === 'sheet' ? C.navy : b);
      const f = box(0, low / 2, w, h - low, r); flat(s, f, a);
      if (kind !== 'tag') dots(s, f, b, (x, y) => 0.5 - (y + h / 2) / h * 1.1 + x / w * 0.15, 5, kind === 'main' ? 0.75 : 0.45);
      if (kind === 'sheet') s.put(minus(box(0, low / 2, w - 22, h - low - 22, 16), box(0, low / 2, w - 27, h - low - 27, 14)), C.slate, { alpha: 0.6 });
      if (kind === 'main') s.put(minus(box(0, low / 2, w - 10, h - low - 10, r - 5), box(0, low / 2, w - 14, h - low - 14, r - 7)), C.mist, { alpha: 0.45 });
    },
  };
}

export const ART: Record<string, Art> = {
  'sky-0': sky(0), 'sky-1': sky(1), 'sky-2': sky(2), 'sky-3': sky(3),
  far: { w: 1280, h: 320, k: 1, draw: far },
  road: { w: 324, h: 380, k: 1.5, draw: road },
  tower: { w: 220, h: 680, k: 1.3, draw: tower },
  bunting: { w: 360, h: 74, k: 1.6, draw: (s) => { const y = (x: number): number => 26 - (1 - (x / 180) ** 2) * 34; const p: P[] = []; for (let x = -180; x <= 180; x += 30) p.push([x, y(x)]); s.put(line(p, 2.4), C.navy); for (let i = 0; i < 10; i++) { const x = -162 + i * 36; s.put(poly([[x - 12, y(x - 12)], [x + 12, y(x + 12)], [x, y(x) - 28]], 1), ink([C.sun, C.paper, C.slate][i % 3])); } } },
  'domino-bad': domino(0, true),
  'pim-body': { w: 84, h: 128, k: 2.4, draw: (s) => { s.push(12, -26); torso(s); s.push(2, 22, 1.04); head(s, 0); s.pop(); s.pop(); } },
  'pim-hurry': { w: 84, h: 128, k: 2.4, draw: (s) => { s.push(12, -26); torso(s); s.push(2, 22, 1.04); head(s, 1); s.pop(); s.pop(); } },
  'pim-glad': { w: 84, h: 128, k: 2.4, draw: (s) => { s.push(12, -26); torso(s); s.push(2, 22, 1.04); head(s, 2); s.pop(); s.pop(); } },
  'pim-arm': limb(12, 36, 9, 7, '#2f5580', (s) => { s.put(circle(0, -13, 4.8), C.skin); }),
  'pim-thigh': limb(16, 32, 13, 10, C.slate),
  'pim-shin': limb(26, 34, 9.5, 8, C.sun, (s) => { s.put(blob([[-6, -8], [-6, -17], [12, -17], [11, -11], [3, -8]]), '#8a5a34'); }),
  'pim-flat': { w: 150, h: 60, k: 2, draw: (s) => { s.put(oval(0, -22, 62, 12), '#2f5580'); s.push(42, -30, 0.95, -22); head(s, 1); s.pop(); s.put(line([[8, -16], [16, 8], [12, 24]], [9, 7]), '#2f5580'); s.put(circle(12, 25, 5.6), C.skin); s.put(box(-60, -24, 20, 9, 4), '#8a5a34'); } },
  'ode-stand': { w: 90, h: 140, k: 2, draw: (s) => ode(s, false) }, 'ode-push': { w: 130, h: 150, k: 2, draw: (s) => ode(s, true) },
  cat: { w: 72, h: 68, k: 2.2, draw: (s) => cat(s, false) }, 'cat-swat': { w: 72, h: 68, k: 2.2, draw: (s) => cat(s, true) },
  ...THING,
  ditch: { w: 130, h: 340, k: 1.4, draw: (s) => { const f = box(0, 0, 108, 340); flat(s, f, '#38506a'); dots(s, f, C.navy, up(170, -30), 5, 0.9); for (const x of [-57, 57]) for (let i = 0; i < 9; i++) s.put(box(x, 158 - i * 38, 15, 34, 3), ink(i ? '#8fabb8' : C.paper)); s.put(box(0, -120, 108, 120), ink('#7fb0c0')); s.put(line([[-54, -60], [-27, -55], [0, -60], [27, -55], [54, -60]], 5), C.paper); s.put(line([[-40, -80], [-20, -77], [-4, -80]], 3), C.paper, { alpha: 0.6 }); } },
  stair: { w: 44, h: 38, k: 2, draw: (s) => { s.put(poly([[-20, -17], [-20, -1], [0, -1], [0, 15], [20, 15], [20, -17]], 1), ink('#8fabb8')); s.put(join(box(-10, -1, 22, 5, 1), box(10, 15, 22, 5, 1)), C.paper); dots(s, box(6, -8, 28, 20), C.slate, () => 0.35, 4, 0.7); } },
  puddle: { w: 150, h: 22, k: 1.6, draw: (s) => { s.put(oval(0, 0, 72, 8), ink('#7fb0c0')); s.put(oval(-14, 2, 28, 2.4), C.paper, { alpha: 0.7 }); } },
  post: { w: 120, h: 300, k: 1.6, draw: (s) => { s.put(box(30, -10, 16, 280, 3), ink('#6d452c')); s.put(box(6, 116, 76, 14, 4), ink('#6d452c')); s.put(line([[30, 78], [4, 112]], 8), '#6d452c'); s.put(box(30, -142, 60, 16, 3), C.navy); s.put(line([[22, -34], [-16, -30]], [10, 14]), ink('#8f6040')); s.put(line([[-14, -26], [-22, 20], [-22, 74]], 3), C.navy); } },
  bell: { w: 74, h: 80, k: 2.4, draw: (s) => bell(s, 1) },
  bag: { w: 60, h: 62, k: 2, draw: (s) => { for (let i = 0; i < 4; i++) s.put(box(-14 + i * 9.4, 15, 7.6, 28, 2), i % 2 ? C.red : C.dark); const f = blob([[-24, 12], [-27, -16], [0, -28], [27, -16], [24, 12]]); flat(s, f, C.sand); dots(s, f, '#a37b45', up(10, -34), 4, 0.6); s.put(both(f, box(0, 9, 60, 7)), '#c9a466'); } },
  foot: { w: 34, h: 16, k: 2, draw: (s) => { s.put(join(oval(-7, 0, 9, 5), oval(9, 0, 5, 4)), C.slate, { alpha: 0.75 }); } },
  hand: { w: 90, h: 110, k: 2, draw: (s) => { const f = join(line([[0, 40], [0, 0]], 18), box(3, -14, 44, 36, 14), line([[-14, -8], [-26, 8]], 14)); s.put(move(f, 4, -5), C.navy, { alpha: 0.3 }); s.put({ ...f, d: (x, y) => f.d(x, y) - 3, x0: f.x0 - 3, y0: f.y0 - 3, x1: f.x1 + 3, y1: f.y1 + 3 }, C.navy); flat(s, f, C.skin); for (const x of [10, 19]) s.put(line([[x, -2], [x, -14]], 2.4), '#c98a62'); s.put(box(3, -42, 40, 18, 5), C.sun); } },
  arc: { w: 136, h: 136, k: 1.8, draw: (s) => { for (let i = 0; i < 15; i += 1.5) { const a = i / 15 * 1.5708, b = (i + 0.8) / 15 * 1.5708, r = 129; s.put(line([[-66 + Math.sin(a) * r, -66 + Math.cos(a) * r], [-66 + Math.sin(b) * r, -66 + Math.cos(b) * r]], 4.6), '#f2907a'); } } },
  limit: { w: 22, h: 30, k: 2.4, draw: (s) => { s.put(poly([[0, -12], [-9, 8], [9, 8]], 2), '#f2907a'); } },
  'dot-pim': { w: 44, h: 44, k: 2.4, draw: (s) => { s.put(circle(0, 0, 21), C.paper); s.push(-1, -16, 0.78); head(s, 0); s.pop(); } },
  'dot-red': { w: 30, h: 44, k: 2.4, draw: (s) => { s.push(0, 0, 1, -18); s.put(box(0, 0, 14, 36, 3), C.red); s.put(circle(0, 9, 3), C.paper); s.put(circle(0, -4, 3), C.paper); s.pop(); } },
  sack: { w: 46, h: 46, k: 2, draw: (s) => { s.push(0, 0, 0.74); s.put(join(box(-10, 15, 9, 24, 2), box(3, 17, 9, 24, 2)), C.red); flat(s, blob([[-22, 10], [-25, -16], [0, -26], [25, -16], [22, 10]]), C.sand); s.pop(); } },
  'leaf-shut': leaf(0), 'leaf-open': leaf(1), 'leaf-full': leaf(2),
  'fan-ribs': { w: 460, h: 260, k: 1.5, draw: (s) => { for (let i = 0; i <= 12; i++) { const a = i * Math.PI / 12; s.put(line([[0, -110], [Math.cos(a) * 200, -110 + Math.sin(a) * 200]], [5, 8]), i % 12 ? '#a67a4d' : '#6d452c'); } s.put(circle(0, -110, 13), C.navy); s.put(circle(0, -110, 6), C.sun); } },
  'case-sunk': ico((s) => { wood(s, box(0, 0, 52, 40, 4), '#7c5136', '#4f3020'); s.put(box(0, -14, 52, 12), '#33465c'); weight(s, 2, 0, 6); }),
  'case-light': ico((s) => { wood(s, box(0, 0, 52, 40, 4), '#e0c08a', '#a37b45'); s.put(join(line([[-14, 6], [0, 14], [14, 6]], 5), line([[-14, -6], [0, 2], [14, -6]], 5)), C.paper); }),
  'case-slow': ico((s) => { wood(s, box(0, 0, 52, 40, 4), '#8fabb8', C.slate); s.put(minus(circle(0, 0, 14), circle(0, 0, 10)), C.paper); s.put(line([[0, 7], [0, 0], [6, -3]], 3.4), C.paper); }),
  'i-coin': ico((s) => { s.put(circle(0, -2, 26), '#b8741c'); flat(s, circle(0, 1, 26), C.sun); s.put(minus(circle(0, 1, 21), circle(0, 1, 18.5)), '#c98a26'); s.push(0, 2, 0.42); s.put(blob([[0, 32], [-15, 24], [-19, 0], [-30, -20], [0, -25], [30, -20], [19, 0], [15, 24]]), '#a8691a'); s.put(circle(0, -28, 7), '#a8691a'); s.pop(); }),
  'i-pause': ico((s) => { s.put(join(box(-10, 0, 11, 38, 3), box(10, 0, 11, 38, 3)), C.navy); }),
  'i-again': ico((s) => { s.put({ ...circle(0, 0, 25), d: (x, y) => Math.max(Math.abs(Math.hypot(x, y) - 19) - 4, x > 0 && y > 0 && y > x * 0.35 ? 4 : -9) }, C.navy); s.push(17, 10, 1, 125); s.put(poly([[13, 0], [-8, 12], [-8, -12]], 2), C.navy); s.pop(); }),
  'i-hand': ico((s) => { s.push(-4, -6, 0.62, 20); s.put(join(line([[0, 40], [0, 0]], 16), box(3, -14, 44, 36, 14), line([[-14, -8], [-26, 8]], 14)), C.navy); s.pop(); s.push(20, 12, 1, 20); s.put(box(0, 0, 10, 28, 2), C.red); s.pop(); }),
  'i-back': ico((s) => { s.put(join(line([[8, 20], [-12, 0], [8, -20]], 8, 1), circle(8, 20, 0.1)), C.navy); }),
  'i-shop': ico((s) => { s.put(box(0, -10, 44, 30, 2), C.slate); s.put(box(6, -12, 14, 26, 1), C.navy); for (let i = 0; i < 4; i++) s.put(join(box(-19.5 + i * 13, 14, 13, 18), circle(-19.5 + i * 13, 6, 6.6)), i % 2 ? C.sand : C.navy); }),
  'i-home': ico((s) => { s.put(join(poly([[-26, 2], [0, 26], [26, 2]], 2), box(0, -10, 36, 28, 2)), C.navy); s.put(box(0, -14, 11, 20), C.sun); }),
  'i-road': ico((s) => { s.put(poly([[-24, -26], [-6, 26], [6, 26], [24, -26]], 2), C.navy); for (const [y, h] of [[-18, 12], [0, 9], [15, 6]]) s.put(box(0, y, 4, h, 1), C.sun); }),
  'i-lock': ico((s) => { s.put(minus(circle(0, 8, 15), circle(0, 8, 9)), C.navy); s.put(box(0, -9, 40, 30, 5), C.navy); s.put(circle(0, -8, 5), C.sun); }),
  'i-play': ico((s) => { s.put(poly([[-12, 20], [-12, -20], [22, 0]], 3), C.navy); }),
  'i-bag1': ico((s) => { s.push(0, 0, 0.9); ART['bag'].draw(s); s.pop(); }), 'i-bag2': ico((s) => { s.push(-6, -2, 0.86); ART['bag'].draw(s); s.pop(); s.put(circle(20, 18, 11), C.navy); s.put(join(box(20, 18, 13, 4), box(20, 18, 4, 13)), C.paper); }),
  'i-heavy': ico((s) => { s.put(box(0, 6, 18, 44, 3), C.red); s.put(box(0, -20, 34, 12, 3), '#33465c'); s.put(circle(0, 14, 4), C.paper); }),
  'i-tall': ico((s) => { s.put(box(-12, -6, 16, 40, 3), C.dark); s.put(box(10, 1, 16, 54, 3), C.red); s.put(circle(10, 16, 4), C.paper); }),
  'i-wedge': ico((s) => { s.put(poly([[-26, -14], [26, -14], [26, 14]], 2), '#a67a4d'); s.put(line([[-14, -10], [22, -10]], 2.4), '#6d452c'); }),
  'i-lead': ico((s) => { s.put(box(0, 10, 18, 38, 3), C.red); s.put(poly([[-20, -28], [-14, -10], [14, -10], [20, -28]], 2), '#33465c'); weight(s, 1, 0, -19); }),
};
for (let i = 0; i <= 4; i++) ART['domino-' + i] = domino(i);
for (let i = 0; i < HOUSE.length; i++) ART['house-' + i] = house(i);
for (let i = 0; i < 12; i++) ART['emblem-' + i] = ico(EMBLEM[i]);
for (let i = 0; i < 3; i++) { ART['stamp-' + i] = stamp(i, C.red); ART['blue-' + i] = { w: 66, h: 66, k: 2.4, draw: (s) => { s.put(circle(0, 0, 31), ink('#2f5580')); s.put(minus(circle(0, 0, 28.5), circle(0, 0, 26.6)), C.paper); s.push(0, 0, 0.72); ART[['case-sunk', 'case-light', 'case-slow'][i]].draw(s); s.pop(); } }; }
ART['stamp-none'] = { w: 66, h: 66, k: 2, draw: (s) => { for (let i = 0; i < 16; i++) { const a = i * 0.3927; s.put(line([[Math.cos(a) * 28, Math.sin(a) * 28], [Math.cos(a + 0.22) * 28, Math.sin(a + 0.22) * 28]], 2.6), C.slate, { alpha: 0.7 }); } } };
for (const a of Object.values(ART)) { const d = a.draw; a.draw = (s) => { d(s); paperish(s); }; }
