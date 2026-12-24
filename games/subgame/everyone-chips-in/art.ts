// Every picture of the game. Each has a name: if FILES holds a picture of that name it is used, otherwise it is cut out of felt here (felt.ts):
// woolly pieces with a soft edge, laid on each other and sewn down with visible stitches. The village is one large quilt.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { both, box, circle, curve, cut, join, line, mix, move, oval, Pic, poly, type Shape } from './felt';

/** Finished picture files by name, e.g. { ground0: 'pics/ground0.jpg' }. Empty for now: everything is painted. */
export const FILES: Record<string, string> = {};

export const NAVY = '#26345c', CORAL = '#e8664f', SUN = '#f5bb48', TEAL = '#2f9a94', CREAM = '#fbf1dc', LILAC = '#a38fce', INK = '#26304f', ROSE = '#f2a3a0';
export const W = 720, H = 1280;

const rim = (c: string, w = 3): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#fbf1dc', color2: '#f3e3c2', radius: 26, edge: 7, gloss: 0, highlight: 0, border: rim('#ffffff', 3), text: { size: 30, color: INK } },
  buttons: {
    primary: { color: '#ee7159', color2: '#e25d46', border: rim('#ffc9b8', 3), text: { color: '#fff8ea' } },
    teal: { color: '#38a8a1', color2: '#2b918b', border: rim('#a9e4dc', 3), text: { color: '#fffaf0' } },
    dull: { color: '#4a5880', color2: '#435076', edge: 3, border: rim('#7583aa', 2), text: { color: '#c3cbe2' } },
  },
  panel: { color: '#fbf1dcf6', color2: '#f3e3c2f6', radius: 24, edge: 0, highlight: 0 },
  panels: {
    card: { color: '#fbf1dc', color2: '#f5e6c8', radius: 24, highlight: 0, edge: 5, border: rim('#e2c893', 2) },
    picked: { color: '#ffe08a', color2: '#f9cf66', radius: 24, highlight: 0, edge: 5, border: rim(CORAL, 5) },
    asked: { color: '#bfe8e0', color2: '#a3dad0', radius: 24, highlight: 0, edge: 5, border: rim(TEAL, 5) },
    dark: { color: '#1b2747ea', color2: '#1b2747ea', radius: 22, highlight: 0, edge: 0 },
    chip: { color: '#fbf1dcf0', color2: '#fbf1dcf0', radius: 16, highlight: 0, edge: 0 },
    veil: { color: '#1b2747ee', color2: '#26345cee', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: INK }, text: { color: INK } },
};

type Draw = (p: Pic) => void;
const PICS: Record<string, { size: [number, number]; draw: Draw; k: number }> = {};
/** The middle of a picture is 0, 0; y runs down. */
const add = (name: string, w: number, h: number, draw: Draw, k = 2): void => { PICS[name] = { size: [w, h], draw: draw, k: k }; };
const rnd = (seed: number): (() => number) => { let a = seed * 7919 + 13; return () => { a = (a * 48271) % 2147483647; return a / 2147483647; }; };

/** Middle of the three strips of the village, y upwards: river, slope, sea. */
export const STRIP = [282, 458, 106];
/** Where the n-th house of a strip stands. */
export const spot = (zone: number, n: number): [number, number] => [-254 + (n % 7) * 75 + (n > 6 ? 24 : 0), STRIP[zone] + (n > 6 ? -22 : 44)];

// ───────── The quilt ─────────

const HILL = ['#a5cc78', '#7db45f', '#e2a350', '#e3eaf2'], MEAD = ['#c2dc90', '#9fc86f', '#dcb760', '#d3ddea'], SAND = ['#f3dda6', '#f6d790', '#eac584', '#dedcd9'], RIVER = '#4f9fce', SEA = '#2f7fb4';
const wavy = (x0: number, x1: number, y: number, h: number, seed: number, amp = 5): Shape => { const r = rnd(seed), top: [number, number][] = [], low: [number, number][] = []; for (let i = 0; i <= 12; i++) { const x = x0 + ((x1 - x0) * i) / 12; top.push([x, y - h / 2 + Math.sin(i * 1.3 + seed) * amp + (r() - 0.5) * 3]); low.unshift([x, y + h / 2 + Math.sin(i * 1.3 + seed) * amp]); } return poly([...curve(top, 4, false), ...curve(low, 4, false)]); };
function quilt(p: Pic, season: number, w: number, top: number, k = 1): void {
  const strip = (y: number, h: number, c: string, seed: number): void => { const n = 4, r = rnd(seed); for (let i = 0; i < n; i++) p.felt(box((i - (n - 1) / 2) * (w / n), y, w / n - 3, h - 3, 14), mix(c, i % 2 ? '#ffffff' : '#7a6a3a', 0.05 + r() * 0.07), { lift: 3, stitch: '#ffffff', inset: 9, dash: 13 }); };
  strip(top + 90 * k, 180 * k, HILL[season], 3); strip(top + 266 * k, 172 * k, MEAD[season], 5); strip(top + 442 * k, 180 * k, SAND[season], 7);
  // Far hills behind the upper houses, the river below the middle ones, the sea below the lower ones.
  for (const [x, rx, c] of [[-250, 170, 0.12], [40, 210, 0.2], [290, 150, 0.1]] as const) p.felt(both(oval(x * k, top + 78 * k, rx * k, 74 * k), box(0, top + 40 * k, w - 6, 78 * k)), mix(HILL[season], season === 3 ? '#a9bbd6' : '#2f6a4a', c as number + 0.08), { lift: 3, stitch: '#ffffff', inset: 7, dash: 9 });
  p.felt(wavy(-w / 2 - 6, w / 2 + 6, top + 330 * k, 30 * k, 2), season === 3 ? '#9cc6e0' : RIVER, { lift: 4, stitch: '#dff3ff', inset: 8, dash: 15 });
  p.felt(wavy(-w / 2 - 6, w / 2 + 6, top + 514 * k, 44 * k, 6), SEA, { lift: 4, stitch: '#dff3ff', inset: 8, dash: 15 });
}
for (let s = 0; s < 4; s++) add('ground' + s, W, H, (p) => {
  p.fill(box(0, 0, W + 9, H + 9), (x, y) => { const t = Math.sin((x + y) * 1.5) * 0.5 + 0.5, u = p.wool(x, y); const v = 0.86 + t * 0.12 + u * 0.16; return [38 * v, 52 * v, 92 * v]; });
  quilt(p, s, W, -540); p.felt(box(0, -592, W + 30, 96), '#33447a', { lift: 0, stitch: '#8ea2d8', inset: 10, dash: 13 });
}, 1);

// ───────── Houses, people, animals ─────────

const WALL = ['#f7e3bd', '#f2a98f', '#a9d6cd', '#f6cf6c', '#c9b7e4', '#f7f1e4'], ROOF = ['#d7563f', '#2f7f8c', '#6a5aa8', '#c98a2c', '#44659c', '#b5495f'];
export const HOUSES = 18;
for (let i = 0; i < HOUSES; i++) add('house' + i, 82, 84, (p) => {
  const c = WALL[i % 6], r = ROOF[(i * 5 + Math.floor(i / 6)) % 6], kind = i % 3;
  p.felt(box(0, 15, 50, 40, 9), c, { lift: 4, stitch: mix(c, '#ffffff', 0.7), inset: 4.5, dash: 6 });
  p.felt(kind === 0 ? poly([[-31, 0], [0, -30], [31, 0]], 5) : kind === 1 ? both(oval(0, 0, 35, 31), box(0, -17, 80, 38)) : poly([[-33, 1], [-22, -22], [22, -22], [33, 1]], 5), r, { lift: 3, stitch: '#ffffff', inset: 5, dash: 6 });
  if (i % 2) p.felt(box(17, -27, 9, 17, 2), mix(r, '#26304f', 0.35), { lift: 1 }); p.felt(box(13, 22, 13, 25, 6), mix(r, '#26304f', 0.25), { lift: 0 }); p.felt(box(-11, 14, 16, 16, 4), '#5a6480', { lift: 0 });
});
add('glow', 82, 84, (p) => { p.fill(circle(-11, 14, 34), (x, y) => [255, 214, 110, 0.62 * Math.max(0, 1 - Math.hypot(x + 11, y - 14) / 34) ** 1.5]); p.felt(box(-11, 14, 16, 16, 4), '#ffe48a', { lift: 0 }); p.fill(join([box(-11, 14, 16, 1.6), box(-11, 14, 1.6, 16)]), '#c98a2c'); });
const SKINS = ['#f3c9a2', '#e0a878', '#c98a5c', '#f7d8b8', '#a86c46'], HAIR = ['#4a3428', '#c0622c', '#e9c25a', '#8a8f9c', '#2c2a38', '#f2ede2', '#7a4630'], COAT = [CORAL, TEAL, SUN, LILAC, '#5b86c4', '#7fae5a', ROSE, '#d98a3a'];
/** `purse` shows in the coat: patched, plain, or with a brooch. */
export const FACES = 40;
for (let i = 0; i < FACES; i++) for (let purse = 0; purse < 3; purse++) add('face' + i + '-' + purse, 104, 112, (p) => {
  const r = rnd(i + 11), skin = SKINS[Math.floor(r() * 5)], hair = i === 9 || i === 34 ? HAIR[5] : HAIR[Math.floor(r() * 7)], coat = COAT[(i * 3 + 1) % 8], style = i % 5, small = i === 18 || i === 11;
  if (style === 1) p.felt(oval(0, -6, 36, 40), hair, { lift: 2 });
  p.felt(poly([[-40, 54], [-28, 22], [28, 22], [40, 54]], 8), coat, { lift: 3, stitch: '#ffffff', inset: 6, dash: 7 });
  p.felt(circle(-30, -6, 7), skin, { lift: 0 }); p.felt(circle(30, -6, 7), skin, { lift: 0 }); p.felt(oval(0, -7, 30, 31), skin, { lift: 3 });
  const top = both(oval(0, -9, 33, 33), poly([[-50, -60], [50, -60], [50, -20], [16, -26], [-10, -18], [-50, -8]]));
  if (style === 2) { p.felt(oval(0, -28, 46, 9), '#e8c46a', { lift: 2 }); p.felt(both(oval(0, -26, 27, 26), box(0, -42, 80, 32)), '#f0d17c', { lift: 1, stitch: '#c08a3a', inset: 5, dash: 6 }); }
  else if (style === 3) { p.felt(both(oval(0, -10, 35, 36), poly([[-50, -60], [50, -60], [50, 4], [26, -14], [-26, -14], [-50, 4]])), mix(coat, '#ffffff', 0.35), { lift: 2, stitch: '#ffffff', inset: 5, dash: 6 }); }
  else { p.felt(top, hair, { lift: 1 }); if (style === 4) p.felt(circle(0, -44, 11), hair, { lift: 1 }); if (style === 0 && !small) p.felt(both(oval(0, 10, 24, 20), box(0, 22, 60, 26)), hair, { lift: 1 }); }
  for (const a of [-1, 1]) { p.fill(oval(a * 11, -4, 2.9, 3.8), '#2a2436'); p.fill(circle(a * 18, 5, 5.5), '#f08a7a', 0.5); }
  p.fill(line(curve([[-7, 9], [0, 13], [7, 9]], 5, false), 1.5), style === 0 && !small ? '#f9e6d0' : '#8a3f36');
  if (purse === 0) p.felt(move(box(0, 0, 17, 15, 2), 17, 44, 12), mix(coat, '#6a5a48', 0.55), { lift: 0, stitch: '#fff6dc', inset: 3, dash: 4 });
  if (purse === 2) { p.felt(circle(0, 34, 7), SUN, { lift: 1 }); p.fill(circle(0, 34, 3), '#fff4c8'); }
});
const beast = (name: string, body: string, more: Draw): void => add(name, 64, 56, (p) => { p.felt(oval(-3, 6, 21, 14), body, { lift: 3, stitch: mix(body, '#ffffff', 0.6), inset: 4, dash: 5 }); for (const x of [-15, 8]) p.felt(box(x, 20, 6, 13, 3), mix(body, '#3a2c2c', 0.25), { lift: 0 }); more(p); });
const eye = (p: Pic, x: number, y: number): void => { p.fill(circle(x, y, 2.1), '#2a2436'); };
beast('pet0', '#fbf3e4', (p) => { p.felt(oval(-8, 2, 8, 7), '#7a5a4a', { lift: 0 }); p.felt(oval(19, -7, 11, 12), '#fbf3e4', { lift: 2 }); p.felt(oval(21, 0, 8, 5.5), ROSE, { lift: 0 }); for (const a of [-1, 1]) p.felt(oval(19 + a * 11, -13, 5, 3.4), '#7a5a4a', { lift: 0 }); eye(p, 15, -8); eye(p, 24, -8); });
beast('pet1', '#d9d2c6', (p) => { p.felt(oval(19, -7, 9, 10), '#d9d2c6', { lift: 2 }); p.fill(line([[14, -15], [9, -24]], 2.4, 1), '#8a7a68').fill(line([[22, -16], [21, -26]], 2.4, 1), '#8a7a68'); p.fill(line([[21, 3], [22, 11]], 2, 0.8), '#f4efe6'); eye(p, 16, -8); eye(p, 23, -8); });
beast('pet2', '#ffffff', (p) => { p.felt(join([line([[12, 2], [16, -12]], 6), circle(17, -14, 8)], 4), '#ffffff', { lift: 1 }); p.felt(poly([[24, -16], [33, -12], [24, -10]], 1.5), '#f0913a', { lift: 0 }); eye(p, 19, -16); });
beast('pet3', '#e79a4e', (p) => { p.felt(join([circle(18, -8, 11), poly([[9, -14], [11, -25], [18, -18]], 1), poly([[27, -14], [26, -25], [19, -18]], 1)], 2), '#e79a4e', { lift: 2 }); p.fill(line(curve([[-22, 4], [-31, -4], [-27, -15]], 5, false), 3, 2), '#e79a4e'); eye(p, 14, -9); eye(p, 22, -9); });
beast('pet4', '#a9744c', (p) => { p.felt(oval(19, -8, 11, 10), '#a9744c', { lift: 2 }); p.felt(oval(10, -5, 4.5, 10), '#6a452e', { lift: 0 }); p.felt(oval(26, -4, 6, 4.5), '#e6c6a0', { lift: 0 }); p.fill(circle(30, -6, 2.4), '#2a2436'); eye(p, 20, -11); });
beast('pet5', '#c4613e', (p) => { p.felt(circle(16, -10, 8.5), '#c4613e', { lift: 1 }); p.felt(join([circle(13, -20, 3.6), circle(18, -20, 3.6)]), '#e2402e', { lift: 0 }); p.felt(poly([[23, -12], [31, -9], [23, -6]], 1), SUN, { lift: 0 }); eye(p, 18, -12); });
beast('pet6', '#9a94a2', (p) => { p.felt(oval(20, -6, 9, 12), '#9a94a2', { lift: 2 }); p.felt(oval(22, 2, 7, 6), '#e6e0dc', { lift: 0 }); for (const a of [13, 23]) p.felt(oval(a, -22, 3.6, 10), '#9a94a2', { lift: 0 }); eye(p, 18, -8); });
beast('pet7', '#f2a9a6', (p) => { p.felt(circle(18, -4, 12), '#f2a9a6', { lift: 2 }); p.felt(oval(23, -1, 6, 4.6), '#e07f80', { lift: 0 }); p.felt(poly([[8, -10], [9, -20], [17, -14]], 1), '#e07f80', { lift: 0 }); eye(p, 15, -7); eye(p, 24, -8); });

// ───────── What stands in the village ─────────

const thing = (name: string, w: number, h: number, draw: Draw): void => add(name, w, h, draw, 1.8);
thing('thing0', 620, 30, (p) => { for (let i = 0; i < 17; i++) p.felt(box((i - 8) * 36, (i % 2) * 2, 34, 19, 7), ['#a59c94', '#b9b0a4', '#8f8a8a'][i % 3], { lift: 2, stitch: '#f2ece0', inset: 4, dash: 5 }); });
thing('thing1', 620, 44, (p) => { for (let i = 0; i < 7; i++) { const x = (i - 3) * 90; p.felt(join([oval(x + 4, -9, 12, 6), oval(x - 5, -15, 9, 5)], 3), '#d9d4e2', { lift: 1 }); p.felt(poly([[x - 9, 16], [x, 0], [x + 9, 16]], 2), '#8a5a3a', { lift: 1 }); p.felt(oval(x, 7, 5, 6), CORAL, { lift: 0 }); } });
thing('thing2', 620, 48, (p) => { for (let i = 0; i < 12; i++) { const x = (i - 5.5) * 52; p.felt(box(x, 14, 6, 14, 2), '#7a5236', { lift: 0 }); p.felt(poly([[x - 14, 9], [x, -20], [x + 14, 9]], 4), i % 2 ? '#3f8a5a' : '#58a06a', { lift: 2, stitch: '#d6f0cf', inset: 5, dash: 5 }); } });
thing('thing3', 84, 88, (p) => { p.felt(box(0, 24, 54, 30, 9), '#a59c94', { lift: 3, stitch: '#f2ece0', inset: 5, dash: 6 }); p.felt(oval(0, 10, 25, 7), RIVER, { lift: 0 }); for (const a of [-1, 1]) p.felt(box(a * 22, -8, 6, 40, 2), '#8a5a3a', { lift: 0 }); p.felt(poly([[-34, -18], [0, -38], [34, -18]], 4), CORAL, { lift: 2, stitch: '#ffffff', inset: 5, dash: 6 }); });
thing('thing4', 100, 100, (p) => { p.felt(box(0, 16, 72, 54, 9), '#f7f1e4', { lift: 4, stitch: TEAL, inset: 6, dash: 7 }); p.felt(poly([[-44, -8], [0, -40], [44, -8]], 5), TEAL, { lift: 3, stitch: '#ffffff', inset: 6, dash: 7 }); p.felt(join([box(0, 10, 9, 26, 2), box(0, 10, 26, 9, 2)]), CORAL, { lift: 1 }); p.felt(box(0, 34, 16, 18, 4), '#8a5a3a', { lift: 0 }); });
thing('thing5', 110, 90, (p) => { p.felt(wavy(-60, 60, 28, 26, 4), RIVER, { lift: 0, stitch: '#dff3ff', inset: 7, dash: 9 }); p.felt(cut(oval(0, 26, 52, 42), oval(0, 40, 31, 34)), '#c9803a', { lift: 4, stitch: '#ffe7b8', inset: 6, dash: 7 }); for (const x of [-34, 0, 34]) p.felt(box(x, x ? -4 : -18, 6, 20, 2), '#8a5a3a', { lift: 0 }); });
thing('thing6', 110, 108, (p) => { p.felt(box(0, 22, 88, 50, 9), '#f6cf6c', { lift: 4, stitch: '#ffffff', inset: 6, dash: 7 }); p.felt(poly([[-52, 0], [0, -30], [52, 0]], 5), CORAL, { lift: 3, stitch: '#ffffff', inset: 6, dash: 7 }); p.felt(box(0, -36, 18, 20, 4), '#f7f1e4', { lift: 1 }); p.felt(circle(0, -34, 5), SUN, { lift: 0 }); for (const x of [-26, 26]) p.felt(box(x, 20, 16, 16, 4), '#5a86b8', { lift: 0 }); p.felt(box(0, 30, 16, 26, 7), '#8a5a3a', { lift: 0 }); });
for (let i = 0; i < 4; i++) thing('field' + i, 76, 96, (p) => { p.felt(box(0, 8, 66, 74, 10), i === 3 ? '#8cc06a' : '#c79a52', { lift: 2, stitch: '#ffffff', inset: 5, dash: 7 }); const n = i === 3 ? 6 : [2, 4, 8][i]; for (let q = 0; q < n; q++) { const x = -16 + (q % 3) * 16, y = -12 + Math.floor(q / 3) * 21; if (i === 3) p.felt(oval(x, y, 4, 7), '#4f9150', { lift: 1 }); else { p.felt(oval(x, y, 7, 10), SUN, { lift: 1 }); p.fill(box(x, y + 2, 13, 2.4), '#a9682a'); } } });
thing('tree', 50, 66, (p) => { p.felt(box(0, 22, 7, 20, 2), '#8a5a3a', { lift: 0 }); p.felt(circle(0, -6, 21), '#6aa85a', { lift: 3, stitch: '#e2f4d4', inset: 6, dash: 6 }); });
// What comes to a whole place at once.
thing('sky0', 720, 128, (p) => { const top = curve(Array.from({ length: 13 }, (_v, i) => [-366 + i * 61, -36 + Math.sin(i * 1.7) * 9] as [number, number]), 5, false); p.felt(poly([...top, [370, 70], [-370, 70]]), RIVER, { lift: 0, stitch: '#e6f7ff', inset: 10, dash: 16 }); for (let q = 0; q < 3; q++) p.fill(line(curve(Array.from({ length: 13 }, (_v, i) => [-366 + i * 61, -4 + q * 22 + Math.sin(i * 1.7 + q) * 7] as [number, number]), 5, false), 2), '#bfe4f6', 0.7); });
thing('sky1', 720, 150, (p) => { const r = rnd(5); for (let i = 0; i < 26; i++) { const x = -330 + (i % 9) * 82 + r() * 30, y = -46 + Math.floor(i / 9) * 46 + (r() - 0.5) * 26, q = 9 + r() * 11; for (let a = 0; a < 3; a++) p.fill(line([[x - Math.cos(a * 1.05) * q, y - Math.sin(a * 1.05) * q], [x + Math.cos(a * 1.05) * q, y + Math.sin(a * 1.05) * q]], 1.8), '#f4fbff', 0.95); p.fill(circle(x, y, 3.2), '#bcdcf2'); } });
thing('sky2', 720, 150, (p) => { for (let i = 0; i < 6; i++) { const x = -300 + i * 118, y = (i % 2) * 44 - 24, pts: [number, number][] = []; for (let a = 0; a < 22; a++) { const q = a * 0.42; pts.push(a < 9 ? [x - 70 + a * 9, y + Math.sin(a * 0.5) * 6] : [x + 16 + Math.sin((a - 9) * 0.42) * (24 - (a - 9) * 1.3), y - 16 + Math.cos((a - 9) * 0.42) * (22 - (a - 9) * 1.3) + q * 0]); } p.fill(line(curve(pts, 3, false), 4.4, 2), '#ffffff', 0.92); } });

// ───────── The box, coins, signs ─────────

add('box', 316, 226, (p) => {
  p.felt(cut(box(0, 10, 304, 196, 20), box(0, 4, 256, 150, 10)), '#b9743c', { lift: 5, stitch: '#ffe2b0', inset: 7, dash: 10 }); p.fill(box(0, 4, 256, 150, 10), '#1b2747', 0.62);
  for (const x of [-134, 134]) for (const y of [-70, 90]) p.felt(circle(x, y, 9), SUN, { lift: 1 });
});
add('lid', 330, 60, (p) => { p.felt(box(0, 0, 318, 42, 16), '#c98548', { lift: 5, stitch: '#ffe2b0', inset: 7, dash: 10 }); p.felt(box(0, 14, 40, 24, 8), SUN, { lift: 2 }); });
add('coin', 30, 17, (p) => { p.felt(oval(0, 1, 13, 6.4), '#c8862a', { lift: 0 }); p.felt(oval(0, -1.6, 13, 5.6), SUN, { lift: 0 }); p.fill(oval(-3, -3, 5, 1.6), '#ffeaa8', 0.9); }, 2.4);
const icon = (name: string, draw: Draw): void => add(name, 64, 64, draw, 2);
icon('money', (p) => { p.felt(circle(0, 0, 24), SUN, { lift: 3, stitch: '#fff4c8', inset: 6, dash: 7 }); p.felt(box(0, 0, 12, 12, 2), '#b9762a', { lift: 0 }); });
icon('zone0', (p) => { for (let q = 0; q < 3; q++) p.felt(line(curve([[-24, -13 + q * 14], [-10, -20 + q * 14], [6, -8 + q * 14], [24, -15 + q * 14]], 5, false), 5), RIVER, { lift: 2 }); });
icon('zone1', (p) => { p.felt(poly([[-28, 20], [-8, -18], [6, 6], [14, -6], [28, 20]], 4), '#6aa85a', { lift: 3, stitch: '#ffffff', inset: 6, dash: 6 }); });
icon('zone2', (p) => { p.felt(both(oval(0, 6, 25, 20), box(0, 18, 60, 24)), '#b9743c', { lift: 3, stitch: '#ffe2b0', inset: 5, dash: 6 }); p.felt(poly([[-2, 4], [-2, -26], [20, 4]], 2), '#ffffff', { lift: 2 }); p.fill(line([[-5, 6], [-5, -28]], 2), '#7a4a2a'); });
icon('says0', (p) => { p.felt(circle(0, 0, 15), SUN, { lift: 2 }); for (let i = 0; i < 8; i++) p.felt(move(box(0, 0, 11, 6, 3), Math.cos(i * 0.785) * 24, Math.sin(i * 0.785) * 24, i * 45), SUN, { lift: 1 }); });
icon('says1', (p) => { p.felt(circle(12, -11, 12), SUN, { lift: 1 }); p.felt(join([circle(-12, 6, 14), circle(6, 0, 16), circle(18, 10, 10), box(2, 14, 40, 14, 7)], 3), '#e8edf6', { lift: 3, stitch: '#8ea2c8', inset: 5, dash: 6 }); });
icon('says2', (p) => { p.felt(join([circle(-13, -6, 14), circle(5, -12, 16), circle(18, -2, 11), box(2, 2, 42, 14, 7)], 3), '#5c6a94', { lift: 3, stitch: '#c8d2ee', inset: 5, dash: 6 }); for (const x of [-14, 2, 17]) p.felt(oval(x, 20, 3.4, 7), '#7fc0ea', { lift: 0 }); });
icon('boat', (p) => { p.felt(both(oval(0, 4, 28, 20), box(0, 18, 64, 26)), CORAL, { lift: 3, stitch: '#ffffff', inset: 5, dash: 6 }); p.felt(box(0, -6, 26, 16, 4), '#f7f1e4', { lift: 1 }); p.fill(line([[0, -14], [0, -28]], 2), '#7a4a2a'); p.felt(poly([[1, -28], [17, -23], [1, -17]], 1), SUN, { lift: 0 }); });
icon('pocket', (p) => { p.felt(poly([[-22, -18], [22, -18], [20, 12], [0, 25], [-20, 12]], 5), '#5b86c4', { lift: 3, stitch: '#ffffff', inset: 6, dash: 6 }); p.felt(join([line([[-6, -34], [-5, -14]], 5), line([[5, -34], [6, -14]], 5)], 2), '#f3c9a2', { lift: 1 }); p.felt(box(0, -15, 46, 8, 3), '#4a72ac', { lift: 1 }); });
icon('lamp', (p) => { p.fill(circle(0, 2, 31), (x, y) => [255, 214, 110, 0.6 * Math.max(0, 1 - Math.hypot(x, y - 2) / 31)]); p.felt(poly([[-14, -12], [14, -12], [17, 18], [-17, 18]], 5), '#ffe07a', { lift: 2, stitch: '#c98a2c', inset: 4, dash: 5 }); p.felt(box(0, -20, 26, 9, 3), '#7a4a2a', { lift: 1 }); p.felt(box(0, 23, 30, 7, 3), '#7a4a2a', { lift: 1 }); });
icon('menu', (p) => { for (const y of [-15, 0, 15]) p.felt(box(0, y, 40, 8, 4), INK, { lift: 0 }); }); icon('back', (p) => { p.felt(line([[9, -18], [-11, 0], [9, 18]], 5), INK, { lift: 0 }); });
icon('minus', (p) => { p.felt(box(0, 0, 38, 11, 5), INK, { lift: 0 }); }); icon('plus', (p) => { p.felt(join([box(0, 0, 38, 11, 5), box(0, 0, 11, 38, 5)]), INK, { lift: 0 }); });
icon('tick', (p) => { p.felt(line([[-17, 2], [-5, 15], [18, -14]], 6), '#4f9a5a', { lift: 1 }); }); icon('cross', (p) => { p.felt(join([line([[-13, -13], [13, 13]], 6), line([[13, -13], [-13, 13]], 6)]), CORAL, { lift: 1 }); });
icon('star', (p) => { p.felt(poly(Array.from({ length: 10 }, (_v, i) => { const q = i % 2 ? 11 : 25, a = i * 0.628 - 1.57; return [Math.cos(a) * q, Math.sin(a) * q] as [number, number]; }), 3), SUN, { lift: 3, stitch: '#fff4c8', inset: 5, dash: 6 }); });
icon('noStar', (p) => { p.felt(poly(Array.from({ length: 10 }, (_v, i) => { const q = i % 2 ? 11 : 25, a = i * 0.628 - 1.57; return [Math.cos(a) * q, Math.sin(a) * q] as [number, number]; }), 3), '#6a78a2', { lift: 0 }); });
add('oldman', 104, 112, (p) => { p.felt(poly([[-40, 54], [-28, 22], [28, 22], [40, 54]], 8), '#5c6a94', { lift: 3, stitch: '#ffffff', inset: 6, dash: 7 }); p.felt(oval(0, -7, 30, 31), '#e0a878', { lift: 3 }); p.felt(both(oval(0, 14, 29, 30), box(0, 26, 70, 40)), '#f2ede2', { lift: 2 }); p.felt(both(oval(0, -20, 34, 28), box(0, -40, 80, 38)), '#44659c', { lift: 2, stitch: '#ffffff', inset: 5, dash: 6 }); for (const a of [-1, 1]) { p.fill(oval(a * 11, -5, 2.9, 3.4), '#2a2436'); p.felt(move(box(0, 0, 15, 5, 2), a * 12, -13, a * -10), '#f2ede2', { lift: 0 }); } p.felt(oval(0, 4, 6, 5), '#d08a68', { lift: 0 }); });
add('clerk', 104, 112, (p) => { p.felt(poly([[-40, 54], [-28, 22], [28, 22], [40, 54]], 8), '#3a4668', { lift: 3, stitch: SUN, inset: 6, dash: 7 }); p.felt(oval(0, -7, 28, 32), '#f3c9a2', { lift: 3 }); p.felt(both(oval(0, -9, 31, 33), box(0, -36, 80, 32)), '#2c2a38', { lift: 1 }); for (const a of [-1, 1]) { p.fill(cut(circle(a * 11, -4, 9), circle(a * 11, -4, 6.6)), '#8a5a2a'); p.fill(circle(a * 11, -4, 2.6), '#2a2436'); } p.fill(line([[-6, 12], [6, 12]], 1.5), '#8a3f36'); p.felt(poly([[-7, 24], [7, 24], [0, 44]], 2), CORAL, { lift: 1 }); });
add('finger', 84, 100, (p) => { p.felt(join([line([[-4, -36], [-2, 10]], 10), oval(8, 24, 27, 23), line([[-26, 6], [-10, 30]], 9)], 10), '#fff6e4', { lift: 5, stitch: '#e0a878', inset: 6, dash: 6 }); }, 1.6);

// ───────── Title, map, cover ─────────

const PATCH = [CORAL, TEAL, SUN, LILAC, '#5b86c4', '#7fae5a', ROSE, '#d98a3a'];
/** A square of felt for one letter or word of the title. */
for (let i = 0; i < 8; i++) for (const [n, w] of [['tile', 150], ['wide', 420]] as const) add(n + i, w + 14, 164, (p) => { p.felt(box(0, 0, w, 150, 22), PATCH[i], { lift: 6, stitch: '#ffffff', inset: 10, dash: 12 }); });
add('title', W, H, (p) => {
  p.fill(box(0, 0, W + 9, H + 9), (x, y) => { const t = Math.sin((x + y) * 1.5) * 0.5 + 0.5, v = 0.86 + t * 0.12 + p.wool(x, y) * 0.16; return [38 * v, 52 * v, 92 * v]; });
  const r = rnd(12); for (let i = 0; i < 46; i++) { const x = (r() - 0.5) * 700, y = -620 + r() * 560; p.felt(circle(x, y, 2.4 + r() * 3), '#f6e6b0', { lift: 0 }); }
  p.felt(oval(-190, 330, 420, 210), HILL[1], { lift: 5, stitch: '#ffffff', inset: 10, dash: 13 }); p.felt(oval(240, 390, 420, 220), MEAD[0], { lift: 5, stitch: '#ffffff', inset: 10, dash: 13 }); p.felt(box(0, 560, W + 40, 240, 20), SAND[1], { lift: 5, stitch: '#ffffff', inset: 10, dash: 13 }); p.felt(wavy(-380, 380, 636, 60, 6), SEA, { lift: 4, stitch: '#dff3ff', inset: 9, dash: 15 });
}, 1);
add('cover', 1260, 1000, (p) => {
  p.fill(box(0, 0, 1280, 1020), (x, y) => { const t = Math.sin((x + y) * 1.5) * 0.5 + 0.5, v = 0.86 + t * 0.12 + p.wool(x, y) * 0.16; return [38 * v, 52 * v, 92 * v]; });
  const r = rnd(3); for (let i = 0; i < 40; i++) p.felt(circle((r() - 0.5) * 1230, -480 + r() * 300, 3 + r() * 4), '#f6e6b0', { lift: 0 });
  p.felt(oval(-330, 260, 640, 400), HILL[1], { lift: 6, stitch: '#ffffff', inset: 13, dash: 17 }); p.felt(oval(420, 330, 600, 400), MEAD[0], { lift: 6, stitch: '#ffffff', inset: 13, dash: 17 }); p.felt(wavy(-660, 660, 440, 130, 6, 14), SEA, { lift: 5, stitch: '#dff3ff', inset: 13, dash: 19 });
  const home = (x: number, y: number, s: number, i: number): void => { const c = WALL[i % 6], q = ROOF[(i * 5 + 1) % 6]; p.fill(circle(x, y, 90 * s), (a, b) => [255, 214, 110, 0.4 * Math.max(0, 1 - Math.hypot(a - x, b - y) / (90 * s))]); p.felt(box(x, y + 15 * s, 50 * s, 40 * s, 9 * s), c, { lift: 5, stitch: '#ffffff', inset: 7, dash: 9 }); p.felt(poly([[x - 31 * s, y], [x, y - 30 * s], [x + 31 * s, y]], 6 * s), q, { lift: 5, stitch: '#ffffff', inset: 8, dash: 10 }); p.felt(box(x - 11 * s, y + 14 * s, 16 * s, 16 * s, 4 * s), '#ffe48a', { lift: 0 }); p.felt(box(x + 13 * s, y + 22 * s, 13 * s, 25 * s, 6 * s), mix(q, INK, 0.25), { lift: 0 }); };
  [[-480, -60, 2.1], [-250, -170, 1.8], [330, -120, 1.9], [520, 30, 2.2], [-520, 190, 2.4], [470, 270, 2.3]].forEach(([x, y, s], i) => home(x, y, s, i));
  p.felt(cut(box(0, 130, 520, 340, 34), box(0, 110, 430, 240, 18)), '#b9743c', { lift: 9, stitch: '#ffe2b0', inset: 13, dash: 17 }); p.fill(box(0, 110, 430, 240, 18), '#1b2747', 0.72);
  for (let y = 0; y < 5; y++) for (let x = 0; x < 9 - (y === 4 ? 4 : 0); x++) { p.felt(oval(-184 + x * 46 + (y % 2) * 6, 206 - y * 32, 24, 13), '#c8862a', { lift: 1 }); p.felt(oval(-184 + x * 46 + (y % 2) * 6, 201 - y * 32, 24, 11), SUN, { lift: 0 }); }
  for (const [x, y] of [[-60, -170], [40, -230], [120, -150]]) p.felt(circle(x, y, 30), SUN, { lift: 6, stitch: '#fff4c8', inset: 8, dash: 9 });
}, 1);

// ─────────

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
/** For the cover and the contact sheets. */
export function drawn(name: string): Pic { const q = PICS[name], p = new Pic(q.size[0], q.size[1], q.k); q.draw(p); return p; }

const ready = new Set<string>();
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  const size = SIZES[name];
  if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).done(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Gives the memory of large pictures back, all but those named. */
export function clear(ctx: Ctx, ...keep: string[]): void { for (const n of [...ready]) if (SIZES[n][0] * SIZES[n][1] > 200000 && !keep.includes(n)) { ready.delete(n); paint(ctx).drop(n); } }
