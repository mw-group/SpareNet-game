// Every picture of One Longer, One Shorter, one name and one function each: a summer poster printed in a few flat inks,
// with coarse dots for shadows. A picture of the same name in PICTURES (made later by a painter) takes the place of the
// drawn one. The strips (one letter a cell) are not pictures but data; they are always drawn here.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, blob, box, curve, oval } from './draw';
import type { River } from './river';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};
export const C = { ink: '#17302f', cream: '#fdf3dc', lemon: '#ffd02e', tomato: '#ff5a36', teal: '#0e8f96', aqua: '#9bdcd2', green: '#3c9a4e', skin: '#ffb98a', deep: '#0a5f69' };

type Draw = { width: number; height: number; k?: number; draw: (p: Pic) => void };
const list: Record<string, Draw> = {};
const add = (name: string, width: number, height: number, draw: (p: Pic) => void, k = 2): void => { list[name] = { width, height, draw, k }; };
type P2 = [number, number];
let seed = 5; const rnd = (): number => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };

/** Printer's dots inside a shape; `size` says how big a dot is at a place, 0 to 1. */
function dots(p: Pic, d: string, c: string, x0: number, y0: number, x1: number, y1: number, size: (x: number, y: number) => number, step = 8): void {
  let o = ''; for (let j = 0, y = y0; y <= y1; y += step / 2, j++) for (let x = x0 + (j % 2 ? step / 2 : 0); x <= x1; x += step) { const r = Math.max(0, Math.min(1, size(x, y))) * step * 0.52; if (r < 0.5) continue; for (let n = 0; n < 8; n++) o += `${n ? 'L' : 'M'}${(x + Math.cos(n * 0.785) * r).toFixed(1)} ${(y + Math.sin(n * 0.785) * r).toFixed(1)}`; o += 'Z'; }
  if (o) p.within(d, () => p.fill(o, c));
}
/** A flat shape with a thick dark contour. */
const cut = (p: Pic, d: string, c: string, w = 3.4): void => { p.line(d, C.ink, w * 2); p.fill(d, c); };
/** The same picture three times, so that the left edge fits the right one. */
const round = (p: Pic, w: number, fn: () => void): void => { const s = seed; for (const x of [-w, 0, w]) { seed = s; p.at(x, 0, 0, 1, 1, fn); } };

// ───────── Four times of the day ─────────
const SKY = [[C.lemon, C.cream, C.tomato], [C.aqua, C.lemon, C.cream], [C.tomato, C.lemon, C.lemon], [C.deep, C.cream, C.teal]] as const;
SKY.forEach(([ground, sun, print], n) => add('sky-' + n, 1000, 560, (p) => {
  p.fill(box(0, 0, 1000, 560), ground); const [x, y, r] = [[-250, -70, 118], [230, -130, 74], [120, -10, 170], [-190, -140, 58]][n];
  dots(p, box(0, 0, 1000, 560), print, -500, -160, 500, 200, (_, v) => (n === 1 ? 0 : (v + 60) / 330), 11);
  p.fill(oval(x, y, r), sun); if (n === 2) dots(p, oval(x, y, r), C.tomato, x - r, y - r, x + r, y + r, (_, v) => (v - y + 30) / 260, 11);
  if (n === 1) for (const [a, b, k] of [[-300, -110, 1.2], [-20, -60, 0.8], [380, -40, 1]] as const) { const d = blob([[a - 90 * k, b + 18 * k], [a - 60 * k, b - 18 * k], [a - 14 * k, b - 40 * k], [a + 40 * k, b - 26 * k], [a + 92 * k, b + 14 * k], [a + 50 * k, b + 24 * k], [a - 40 * k, b + 26 * k]]); p.fill(d, C.cream); dots(p, d, C.teal, a - 100 * k, b - 10 * k, a + 100 * k, b + 30 * k, (_, v) => (v - b) / (90 * k), 8); }
  if (n === 3) { seed = 9; for (let i = 0; i < 40; i++) p.fill(oval(-490 + rnd() * 980, -270 + rnd() * 270, 1.6 + rnd() * 2.2), C.cream); }
}, 1));
const HILL = [[C.tomato, C.green], [C.teal, C.green], [C.deep, C.ink], [C.teal, C.ink]] as const;
// Far things: one tile is 960 wide and closes on itself.
HILL.forEach(([a, b], n) => add('far-' + n, 960, 220, (p) => {
  const wave = (h: number, k: number, y: number, ph: number): string => { const l: P2[] = []; for (let x = -520; x <= 520; x += 20) l.push([x, y - h * (0.5 + 0.5 * Math.sin((x / 960) * 6.2832 * k + ph)) - h * 0.3 * Math.sin((x / 960) * 6.2832 * (k + 2) + ph * 2)]); return curve(l) + 'L520 120L-520 120Z'; };
  const back = wave(70, 2, 20, n * 1.3 + 0.4), front = wave(46, 3, 56, n * 2.1 + 1); p.fill(back, a); dots(p, back, SKY[n][0], -480, -110, 480, 60, (x, y) => 0.55 - (y + 100) / 190 + 0.0 * x, 9); p.fill(front, b); dots(p, front, C.ink, -480, 20, 480, 110, (_, y) => (y - 20) / 150, 9);
  if (n === 0) { for (const [x, y] of [[-330, 40], [-262, 34], [200, 44]] as P2[]) { p.fill(box(x, y, 40, 26), C.cream); p.fill(`M${x - 28} ${y - 12}L${x} ${y - 34}L${x + 28} ${y - 12}Z`, C.ink); } p.line(oval(330, 34, 26), C.ink, 5); for (let i = 0; i < 4; i++) p.line(`M${330 + Math.cos(i * 0.785) * 26} ${34 + Math.sin(i * 0.785) * 26}L${330 - Math.cos(i * 0.785) * 26} ${34 - Math.sin(i * 0.785) * 26}`, C.ink, 3); }
  if (n === 1) for (const [x, k] of [[-300, 1], [-240, 0.8], [120, 1.1], [330, 0.8]] as P2[]) { p.line(`M${x} 80L${x} ${70 - 40 * k}`, C.ink, 5); p.fill(blob([[x - 34 * k, 40], [x - 26 * k, 4 - 20 * k], [x, -10 - 24 * k], [x + 28 * k, 2 - 18 * k], [x + 34 * k, 40], [x, 46]]), C.teal); }
  if (n === 2) for (const x of [-360, -60, 260]) { p.line(`M${x} 80L${x} -20M${x - 20} -8L${x + 20} -8M${x - 14} 8L${x + 14} 8`, C.ink, 4); }
  if (n === 3) for (const x of [-300, 60, 380]) { p.fill(box(x, 50, 26, 20), C.lemon); p.fill(`M${x - 24} 42L${x} 20L${x + 24} 42Z`, C.ink); }
}, 1));
// The reeds and trees of the other bank; also 960 wide.
HILL.forEach(([, b], n) => add('near-' + n, 960, 130, (p) => { seed = 20 + n; const c = n > 1 ? C.ink : b === C.green ? C.deep : b; round(p, 960, () => {
  p.fill('M-490 70L-490 34Q-240 20 0 32Q240 44 490 34L490 70Z', c); for (let i = 0; i < 46; i++) { const x = -480 + i * 21 + rnd() * 14, h = 16 + rnd() * 44 * (0.4 + Math.abs(Math.sin(i * 0.37 + n))), t = (rnd() - 0.5) * 22; p.line(`M${x} 44Q${x + t * 0.2} ${40 - h * 0.6} ${x + t} ${40 - h}`, c, 5, { thin: 0.5 }); if (i % 6 === 1) p.fill(oval(x + t, 34 - h, 4, 10), n > 1 ? C.lemon : C.tomato); } }); }, 1.2));
// Water: 960 wide.
[C.teal, C.teal, C.teal, C.deep].forEach((c, n) => add('water-' + n, 960, 210, (p) => { p.fill(box(0, 0, 962, 210), c); dots(p, box(0, 0, 962, 210), C.ink, -480, 0, 480, 105, (_, y) => (y - 10) / 210, 12); const h = n === 2 ? C.lemon : C.aqua; p.fill(box(0, -103, 962, 5), h); seed = 40 + n; round(p, 960, () => { for (let i = 0; i < 40; i++) { const y = -88 + (i % 8) * 24 + rnd() * 8, x = -480 + rnd() * 960, l = 26 + rnd() * 44; p.line(`M${x} ${y}q${l / 4} -7 ${l / 2} 0q${l / 4} 7 ${l / 2} 0`, h, 3.4, { thin: 0.35, a: 0.85 }); } }); }, 1.2));

// ───────── What one stands on. The top is 14 above the middle of the picture ─────────
const RIPPLE = 'M-30 16Q-16 22 0 20Q18 22 31 15';
for (const n of [0, 1, 2]) {
  const body = [blob([[-24, -8], [-18, -20], [2, -22], [20, -18], [26, -4], [22, 16], [-20, 17]]), blob([[-25, -4], [-20, -18], [-4, -20], [18, -22], [25, -10], [24, 15], [-22, 17]]), blob([[-22, -10], [-14, -21], [6, -21], [21, -19], [25, 0], [19, 17], [-23, 16]])][n];
  const stone = (p: Pic, c: string, low: string): void => { cut(p, body, c); dots(p, body, low, -28, -14, 28, 20, (x, y) => (x * 0.7 + y + 12) / 46, 6); p.line(['M-14 -12Q0 -17 12 -13', 'M-12 -11Q4 -14 15 -14', 'M-11 -12Q2 -16 14 -12'][n], C.ink, 2.4, { thin: 0.4, a: 0.55 }); p.line(RIPPLE, C.aqua, 3.4, { thin: 0.4 }); };
  add('stone-' + n, 64, 60, (p) => stone(p, C.cream, C.teal)); if (!n) { add('mine', 64, 60, (p) => { stone(p, C.lemon, C.tomato); p.line('M-8 -2L-1 5L11 -8', C.ink, 4.4); }); }
}
add('lily', 64, 60, (p) => { const d = 'M4 -13L27 -19C32 -10 20 -3 0 -3C-22 -3 -30 -9 -28 -15C-26 -22 -8 -25 4 -24C12 -24 20 -23 24 -21Z'; p.line('M0 -4Q4 10 -3 26', C.green, 4, { thin: 0.4 }); cut(p, d, C.green, 3); p.line('M2 -13L-20 -17M2 -13L-14 -7M2 -13L6 -21M2 -13L12 -6', C.lemon, 2, { thin: 0.4 }); p.line('M-30 4Q0 12 30 3', C.aqua, 3, { thin: 0.4 }); });
add('lily-low', 64, 60, (p) => { p.fill(oval(0, 6, 28, 9), C.green, { a: 0.55 }); p.line(oval(0, 4, 30, 11), C.aqua, 3); });
add('moss', 64, 60, (p) => { list['stone-0'].draw(p); const l: P2[] = []; for (let i = 0; i <= 22; i++) { const a = Math.PI + (i / 22) * Math.PI, r = i % 2 ? 1 : 0.84; l.push([Math.cos(a) * 26 * r, -13 + Math.sin(a) * 17 * r]); } const d = 'M' + l.map((q) => q.map((v) => v.toFixed(1)).join(' ')).join('L') + 'L25 -8L18 -3L12 -8L5 -1L-3 -8L-10 -2L-17 -8L-24 -4Z'; cut(p, d, C.green, 3); dots(p, d, C.ink, -28, -32, 28, 0, (x) => (x + 14) / 60, 6); });
add('bank', 300, 130, (p) => { const d = blob([[-140, 10], [-90, -8], [0, -14], [92, -8], [140, 10], [60, 20], [-60, 20]]); p.fill(d, C.lemon); dots(p, d, C.tomato, -145, -4, 145, 24, (_, y) => (y + 6) / 60, 7); p.line('M-146 14Q-60 30 0 26Q80 30 146 13', C.aqua, 4, { thin: 0.3 }); p.line('M104 -4L104 -52', C.ink, 5); cut(p, 'M106 -52L136 -44L106 -34Z', C.tomato, 2.4); });
add('shore', 560, 360, (p) => { const d = 'M-240 130C-244 60 -262 0 -226 -26C-190 -50 -60 -56 290 -54L290 180L-240 180Z'; p.fill(d, C.tomato); dots(p, d, C.ink, -260, -10, 280, 180, (x, y) => (y + 10) / 220 - x * 0.0004, 9); const g = 'M-240 -14C-200 -56 -60 -66 290 -64L290 -34L250 -22L214 -36L170 -20L120 -36L70 -20L20 -34L-40 -18L-90 -34L-140 -14L-190 -26Z'; cut(p, g, C.green); p.line('M150 -60L150 -150M210 -60L210 -132', C.ink, 7); cut(p, 'M110 -150L196 -150L212 -132L196 -114L110 -114Z', C.lemon); p.line('M126 -132L170 -132', C.ink, 6); });

// ───────── People ─────────
/** A limb: a dark line, a coloured one on it. */
const limb = (p: Pic, d: string, c: string, w = 9): void => { p.line(d, C.ink, w + 6); p.line(d, c, w); };
type Pose = { legs: [string, string]; arms: [string, string]; feet: [P2, P2]; bag: P2; tilt: number; y: number; mouth: string; drops?: boolean };
const POSE: Record<string, Pose> = {
  'boy-0': { legs: ['M-3 18Q-18 30 -36 26', 'M4 18Q22 18 32 34'], feet: [[-42, 24], [39, 36]], arms: ['M-4 -8Q-22 0 -34 -12', 'M4 -8Q20 -4 32 -18'], bag: [-20, 2], tilt: 8, y: -4, mouth: 'open' },
  'boy-1': { legs: ['M-3 18Q-10 36 -26 40', 'M4 18Q24 24 18 40'], feet: [[-32, 44], [24, 44]], arms: ['M-4 -8Q-16 8 -30 4', 'M4 -8Q18 4 30 -4'], bag: [-20, -6], tilt: 4, y: -4, mouth: 'open' },
  'boy-land': { legs: ['M-3 24Q-20 34 -10 52', 'M4 24Q22 32 8 52'], feet: [[-6, 55], [12, 55]], arms: ['M-4 0Q-22 2 -32 16', 'M4 0Q20 6 32 -2'], bag: [-20, 14], tilt: 6, y: 6, mouth: 'line' },
  'boy-stand': { legs: ['M-6 18L-7 52', 'M6 18L7 52'], feet: [[-4, 55], [11, 55]], arms: ['M-6 -8Q-16 4 -10 18', 'M8 -8Q16 4 14 18'], bag: [-20, 4], tilt: 0, y: 0, mouth: 'smile' },
  'boy-cheer': { legs: ['M-6 18L-12 52', 'M6 18L14 52'], feet: [[-10, 55], [18, 55]], arms: ['M-6 -8Q-24 -18 -28 -40', 'M8 -8Q24 -18 28 -40'], bag: [-20, 4], tilt: -4, y: 0, mouth: 'open' },
};
function head(p: Pic, mouth: string, wet = false): void {
  cut(p, blob([[2, -58], [20, -50], [24, -34], [16, -20], [0, -17], [-16, -22], [-20, -38], [-14, -52]]), C.skin); p.fill('M-20 -30C-28 -56 -8 -68 8 -64C22 -62 28 -50 25 -42C14 -48 4 -48 -6 -46C-6 -38 -10 -30 -13 -24Z', C.ink); if (!wet) { cut(p, 'M-19 -46C-18 -70 18 -74 22 -50Z', C.lemon, 3); cut(p, 'M4 -50L36 -48Q40 -42 32 -42L6 -45Z', C.lemon, 2.6); } else p.line('M-14 -62L-18 -72M-4 -66L-4 -76M8 -65L13 -74', C.ink, 5);
  p.fill(oval(13, -36, 2.8, 3.6), C.ink); p.fill(oval(6, -28, 4.4, 3), C.tomato, { a: 0.6 }); p.fill(oval(-8, -34, 4, 5), C.skin); p.line(oval(-8, -34, 4, 5), C.ink, 2); if (mouth === 'open') { p.fill('M11 -28L21 -29Q20 -20 14 -21Z', C.ink); } else p.line(mouth === 'smile' ? 'M10 -27Q15 -22 20 -27' : 'M12 -25L19 -26', C.ink, 3);
}
/** Adu, seen from the side, going right. His feet are 58 below the middle. */
function boy(p: Pic, o: Pose): void {
  p.at(0, o.y, o.tilt, 1, 1, () => { limb(p, o.arms[1], C.skin); limb(p, o.legs[0], C.skin, 11); limb(p, o.legs[1], C.skin, 11); for (const [x, y] of o.feet) cut(p, `M${x - 9} ${y - 5}L${x + 6} ${y - 5}Q${x + 13} ${y} ${x + 11} ${y + 4}L${x - 9} ${y + 4}Z`, C.cream, 2.6);
    p.at(0, o.feet[0][1] === 55 && o.y ? 6 : 0, 0, 1, 1, () => { cut(p, 'M-15 10L15 10L20 28L2 28L0 22L-4 28L-20 28Z', C.tomato, 3); cut(p, 'M-13 -18Q0 -24 13 -18L16 14L-16 14Z', C.cream, 3); p.line('M-12 -14L10 12', C.ink, 3); cut(p, box(o.bag[0], o.bag[1], 26, 30, 5), C.lemon, 3); p.line(`M${o.bag[0] - 12} ${o.bag[1] - 2}L${o.bag[0] + 12} ${o.bag[1] - 2}`, C.ink, 3); limb(p, o.arms[0], C.skin); head(p, o.mouth); }); });
  void o.drops;
}
for (const n of Object.keys(POSE)) add(n, 120, 150, (p) => boy(p, POSE[n]));
/** Only his head and arms look out of the water, whose surface is in the middle. */
add('boy-wet', 120, 150, (p) => { p.at(0, 26, 0, 1, 1, () => { limb(p, 'M-16 -8Q-32 -20 -38 -38', C.skin); limb(p, 'M20 -8Q34 -20 40 -36', C.skin); head(p, 'line', true); }); p.at(-34, -4, -14, 1, 1, () => cut(p, box(0, 0, 26, 24, 5), C.lemon, 3)); const d = 'M-56 12Q-40 2 -28 10Q-12 0 2 10Q18 0 30 10Q44 2 56 12C52 34 30 44 0 44C-30 44 -52 34 -56 12Z'; p.fill(d, C.teal); p.line('M-56 12Q-40 2 -28 10Q-12 0 2 10Q18 0 30 10Q44 2 56 12', C.aqua, 4); }, 2);
add('po', 170, 170, (p) => { // Grandmother Seven, squatting over the washing, looking up
  cut(p, 'M-40 70C-64 40 -50 -4 -14 -14L20 -14C40 0 50 40 46 70Z', C.teal, 3.6); dots(p, 'M-40 70C-64 40 -50 -4 -14 -14L20 -14C40 0 50 40 46 70Z', C.ink, -60, 0, 50, 72, (_, y) => y / 110, 8); limb(p, 'M4 6Q-24 26 -44 50', C.teal, 13); p.fill(oval(-48, 52, 7), C.skin); cut(p, box(-52, 66, 60, 12, 3), C.lemon, 3); cut(p, 'M-74 58Q-60 44 -44 56Q-32 50 -26 60Z', C.cream, 3);
  cut(p, blob([[0, -64], [22, -56], [26, -36], [14, -18], [-8, -16], [-24, -28], [-24, -50]]), C.skin); cut(p, 'M-26 -38C-32 -70 -4 -80 14 -72C32 -66 32 -44 26 -30C16 -50 -8 -54 -26 -38Z', C.tomato); cut(p, 'M22 -42L42 -50L38 -34Z', C.tomato, 2.6); for (const x of [-15, 2]) p.line(`M${x - 4} -36Q${x} -41 ${x + 4} -36`, C.ink, 3); p.line('M-14 -25Q-7 -20 2 -26', C.ink, 3); p.fill(oval(-20, -30, 4, 3), C.tomato, { a: 0.6 }); p.fill(oval(9, -30, 4, 3), C.tomato, { a: 0.6 }); });

// ───────── Marks ─────────
add('ring', 60, 34, (p) => { p.line(oval(0, 0, 22, 9), C.ink, 9); p.line(oval(0, 0, 22, 9), C.cream, 4.6); });
add('ring-no', 60, 34, (p) => { for (let i = 0; i < 9; i++) { const a = i * 0.698, b = a + 0.4; p.line(`M${Math.cos(a) * 22} ${Math.sin(a) * 9}L${Math.cos(b) * 22} ${Math.sin(b) * 9}`, C.ink, 7); p.line(`M${Math.cos(a) * 22} ${Math.sin(a) * 9}L${Math.cos(b) * 22} ${Math.sin(b) * 9}`, C.aqua, 3); } });
add('aim', 70, 90, (p) => { p.at(0, 0, 0, 1, 1, () => { const d = 'M0 42L-20 14L-9 14L-9 0L9 0L9 14L20 14Z'; cut(p, oval(0, -14, 25), C.tomato, 3.6); cut(p, d, C.tomato, 3.6); p.fill(oval(0, -14, 25), C.tomato); }); });
add('aim-no', 70, 90, (p) => { const d = 'M0 42L-20 14L-9 14L-9 0L9 0L9 14L20 14Z'; p.line(oval(0, -14, 25), C.cream, 6); p.line(d, C.cream, 6); p.fill(d, C.ink); p.fill(oval(0, -14, 25), C.ink); });
add('dot', 16, 16, (p) => { p.fill(oval(0, 0, 7), C.ink); p.fill(oval(0, 0, 4.4), C.cream); }); add('dot-red', 20, 20, (p) => { p.fill(oval(0, 0, 9), C.ink); p.fill(oval(0, 0, 6), C.tomato); }); add('dot-good', 20, 20, (p) => { p.fill(oval(0, 0, 9), C.ink); p.fill(oval(0, 0, 6), C.lemon); });
add('drop', 26, 34, (p) => cut(p, 'M0 -13C8 -2 9 2 9 6A0 0 0 0 0 0 0C9 14 -9 14 -9 6C-9 2 -8 -2 0 -13Z'.replace('A0 0 0 0 0 0 0', ''), C.aqua, 2.4)); add('wave', 120, 30, (p) => { p.line(oval(0, 0, 50, 10), C.cream, 4); });
const sock = (p: Pic, on: boolean): void => { const d = 'M-11 -22L9 -22L9 2C16 6 22 10 20 18C14 24 0 22 -8 14C-13 9 -11 0 -11 -8Z'; if (on) { cut(p, d, C.cream, 3); p.within(d, () => { p.fill(box(0, -18, 40, 7), C.tomato); p.fill(box(0, -4, 40, 6), C.tomato); p.fill(oval(18, 16, 8), C.tomato); }); } else { p.fill(d, C.deep); p.line(d, C.aqua, 3); p.line('M-2 26L-2 30M8 25L8 29', C.aqua, 3.4); } };
add('sock', 54, 64, (p) => sock(p, true)); add('sock-wet', 54, 64, (p) => sock(p, false));
add('pebble', 48, 44, (p) => { const d = blob([[-16, 2], [-8, -12], [8, -13], [17, 0], [10, 12], [-10, 13]]); cut(p, d, C.cream, 3); dots(p, d, C.teal, -18, -6, 18, 14, (x, y) => (x + y) / 40, 5); });
const badge = (p: Pic, c: string, inner: () => void): void => { const l: string[] = []; for (let i = 0; i < 32; i++) { const a = (i / 32) * 6.2832, r = i % 2 ? 40 : 35; l.push(`${(Math.cos(a) * r).toFixed(1)} ${(Math.sin(a) * r).toFixed(1)}`); } cut(p, 'M' + l.join('L') + 'Z', c); inner(); };
add('dry', 96, 96, (p) => badge(p, C.lemon, () => p.at(-3, 0, 0, 1, 1, () => sock(p, true)))); add('short', 96, 96, (p) => badge(p, C.aqua, () => { p.line('M-22 10Q-10 -22 2 10Q12 -14 22 4', C.ink, 6); p.line('M13 4L23 6L25 -5', C.ink, 5); }));
add('print', 26, 34, (p) => { p.fill('M-8 -12C-2 -18 8 -14 7 -4C6 4 4 8 4 12C4 18 -6 17 -6 11C-6 6 -10 0 -8 -12Z', C.teal); });
const knob = (p: Pic, c: string): void => { p.fill(oval(3, 4, 27), C.ink); cut(p, oval(0, 0, 25), c, 3); };
add('b-pause', 66, 66, (p) => { knob(p, C.cream); p.fill(box(-7, 0, 7, 21), C.ink); p.fill(box(7, 0, 7, 21), C.ink); }); add('b-back', 66, 66, (p) => { knob(p, C.cream); p.line('M6 -11L-7 0L6 11', C.ink, 6.4); });
for (const [n, s] of [['b-long', 1], ['b-short', -1]] as const) add(n, 120, 120, (p) => { p.fill(oval(4, 6, 50), C.ink); cut(p, oval(0, 0, 48), s > 0 ? C.lemon : C.aqua, 4); p.at(0, 0, 0, 1, s, () => { p.fill('M0 -26L24 4L10 4L10 24L-10 24L-10 4L-24 4Z', C.ink); }); });
add('finger', 84, 96, (p) => cut(p, 'M-10 -40C-10 -48 4 -48 4 -40L5 -10C9 -14 17 -12 17 -5C22 -7 28 -3 27 3C32 3 34 8 33 14L29 32C26 40 20 43 10 43L-2 43C-10 43 -14 38 -19 30L-31 12C-35 4 -26 -2 -20 4L-10 14Z', C.cream, 4));
// ───────── Whole pages ─────────
add('board', 1000, 560, (p) => { p.fill(box(0, 0, 1000, 560), C.aqua); dots(p, box(0, 0, 1000, 560), C.cream, -500, -280, 500, 280, (x, y) => 0.75 - Math.hypot(x + 300, y + 200) / 800, 13); dots(p, box(0, 0, 1000, 560), C.teal, -500, 0, 500, 280, (x, y) => (y + x * 0.2 - 60) / 520, 13); }, 1);
add('end-dry', 1000, 560, (p) => { p.fill(box(0, 0, 1000, 560), C.lemon); let o = ''; for (let i = 0; i < 22; i++) { const a = (i / 22) * 6.2832, b = a + 0.143; o += `M-300 60L${-300 + Math.cos(a) * 1000} ${60 + Math.sin(a) * 1000}L${-300 + Math.cos(b) * 1000} ${60 + Math.sin(b) * 1000}Z`; } p.fill(o, C.cream, { a: 0.55 }); dots(p, box(0, 0, 1000, 560), C.tomato, -500, 60, 500, 280, (_, y) => (y - 60) / 340, 12); }, 1);
add('end-wet', 1000, 560, (p) => { p.fill(box(0, 0, 1000, 560), C.teal); dots(p, box(0, 0, 1000, 560), C.ink, -500, -280, 500, 280, (_, y) => (y + 60) / 460, 12); for (let r = 0; r < 7; r++) p.line(oval(-300, 90, 90 + r * 74, 26 + r * 24), C.aqua, 5, { a: 0.75 - r * 0.1 }); }, 1);
add('cover', 836, 470.5, (p) => {
  p.at(0, 0, 0, 1, 1, () => { p.fill(box(0, 0, 840, 480), C.lemon); dots(p, box(0, 0, 840, 480), C.tomato, -420, -150, 420, 150, (_, y) => (y + 60) / 280, 11); p.fill(oval(150, -40, 150), C.cream); }); p.at(-20, 10, 0, 1, 1, () => list['far-0'].draw(p)); p.at(0, 62, 0, 1, 1, () => list['near-0'].draw(p)); p.at(0, 206, 0, 1, 1, () => list['water-0'].draw(p));
  [[-350, 0], [-270, 1], [-150, 2], [30, 0], [268, 1]].forEach(([x, n]) => p.at(x, 142, 0, 1.7, 1.7, () => list['stone-' + n].draw(p))); p.at(150, 150, 0, 1.6, 1.6, () => list.lily.draw(p)); p.at(368, 146, 0, 1.6, 1.6, () => list.moss.draw(p));
  let o = ''; for (let i = 1; i < 9; i++) { const t = i / 9; if (t > 0.38 && t < 0.72) continue; o += oval(30 + 238 * t, 110 - 4 * 190 * t * (1 - t), 6); } p.fill(o, C.ink); p.at(152, -60, 0, 1.9, 1.9, () => boy(p, POSE['boy-0']));
}, 2);

export const PICTURE_NAMES = Object.keys(list);
export function drawing(name: string): Pic { const l = list[name], p = new Pic(l.width, l.height, l.k); l.draw(p); return p; }
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });
const made = new Set<string>();
/** Makes sure that these pictures exist; draws the ones that no painter has made. */
export function need(ctx: Ctx, names: string[]): void { const tool = paint(ctx); for (const n of names) if (list[n] && !PICTURES[n] && !made.has(n)) { tool.write(n, drawing(n).bytes(), sizeOf(n)); made.add(n); } }

/** A river as a strip, 800 by 24: water, cream for stones, green for lily pads, a dark cap for moss, yellow for own stones. */
export function strip(ctx: Ctx, key: string, r: River, own: readonly number[] = []): string {
  const name = `strip-${key}-${own.join('.')}`; if (made.has(name)) return name; const p = new Pic(800, 24, 1.5), n = r.cells.length, w = 780 / n;
  p.fill(box(0, 0, 800, 24, 7), C.ink); p.fill(box(0, 0, 794, 18, 5), C.teal); [...r.cells].forEach((c, i) => { const x = -390 + (i + 0.5) * w, g = Math.max(w * 0.8, 1.1); if (own.includes(i)) p.fill(box(x, 0, Math.max(g, 2.4), 18), C.lemon); else if (c === '#') p.fill(box(x, 1, g, 12), C.cream); else if (c === 'o') p.fill(box(x, 3, g, 7), '#6fd06f'); else if (c === '=') { p.fill(box(x, 1, g, 12), C.cream); p.fill(box(x, -4, g, 7), '#1f6b34'); } });
  paint(ctx).write(name, p.bytes(), { width: 800, height: 24 }); made.add(name); return name;
}
/** Where cell `i` of a river of `n` cells lies on a strip that is `width` wide. */
export const onStrip = (i: number, n: number, width: number): number => ((-390 + (Math.min(i, n) + 0.5) * (780 / n)) * width) / 800;
