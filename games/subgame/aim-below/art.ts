// Everything that is seen in Aim Below. Each thing has one name; `art.get(name)` gives a picture for it: the file of that
// name if there is one (have.ts), otherwise the painting below. Look: pencil and watercolour on rough paper, early spring dusk.

import type { Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { box, dice, mix, oval, rgb, run, shaky, Sheet, smooth, type Pt, type Tone } from './brush';
import { HAVE } from './have';
import type { Water } from './rules';

/** Pencil, paper, dusk, lamp light, coral, moss. */
export const C = { pencil: '#39414f', paper: '#f5ecd8', cream: '#fffaf0', dusk: '#e6b9a6', light: '#ffd27a', coral: '#c9604a', moss: '#6f8567', wood: '#a9805a', slate: '#5b6678' };
/** Surface, middle and deep of each water, and the tone of its sign. */
export const WATERS: Record<Water, [string, string, string, string]> = {
  clear: ['#a9c4b8', '#5f8d89', '#29474f', '#7da39a'], sugar: ['#ecc98c', '#b98548', '#553423', '#d9a354'], moon: ['#c9d6ec', '#7487b8', '#2a3158', '#93a5d3'], hollow: ['#f3cfd2', '#b88196', '#4f3350', '#d79aa9'],
};
/** The surface of the water on the screen, and where the seven houses of the far bank have their windows. */
export const SURFACE = 130;
export const WINDOWS: Pt[] = [[-392, 168], [-262, 174], [-128, 166], [42, 176], [186, 168], [322, 173], [458, 167]];

const line = (s: Sheet, p: Pt[], w = 1.7, tone = C.pencil, closed = false, seed = 1): void => { s.pencil(p, tone, w, { closed: closed, seed: seed }); };
/** A painted shape with its pencil line round it. */
function form(s: Sheet, p: Pt[], tone: Tone | string, w = 1.7, seed = 1): void { s.fill(p, tone, { rim: 0.3, reach: 5, cloud: 0.35, tooth: 0.35 }); line(s, p, w, C.pencil, true, seed); }

function house(s: Sheet, x: number, y: number, w: number, h: number, wall: string, roof: string, seed: number): void {
  const b = SURFACE - 2, t = y + h * 0.5;
  s.fill([[x - w / 2, b], [x + w / 2, b], [x + w / 2 - 1, t], [x - w / 2 + 2, t]], wall, { rim: 0.2, cloud: 0.4, tooth: 0.3 });
  s.fill([[x - w / 2 - 6, t - 2], [x + w / 2 + 6, t - 1], [x + w * 0.28, t + h * 0.62], [x - w * 0.25, t + h * 0.66]], roof, { rim: 0.35, cloud: 0.5, tooth: 0.3 });
  s.pencil([[x - w / 2 - 6, t - 2], [x - w * 0.25, t + h * 0.66], [x + w * 0.28, t + h * 0.62], [x + w / 2 + 6, t - 1], [x - w / 2 - 6, t - 2]], C.pencil, 1.3, { alpha: 0.55, seed: seed });
  s.pencil([[x - w / 2 + 2, t], [x - w / 2, b]], C.pencil, 1.2, { alpha: 0.5, seed: seed + 1 }); s.pencil([[x + w / 2 - 1, t], [x + w / 2, b]], C.pencil, 1.2, { alpha: 0.5, seed: seed + 2 });
  s.fill(box(x + w * 0.2, t + h * 0.62, 7, 16), mix(rgb(roof), rgb('#2b3038'), 0.25), { rim: 0.3 });
  // The window: dark until its lamp burns (`window` is laid over it).
  s.fill(box(x, y, 17, 19, 2), '#4b566b', { rim: 0.3 }); s.pencil([[x, y - 9], [x, y + 9]], C.paper, 1.3, { alpha: 0.7 }); s.pencil([[x - 8, y], [x + 8, y]], C.paper, 1.3, { alpha: 0.7 });
}
function birch(s: Sheet, x: number, y: number, h: number, r: () => number): void {
  s.lay(s.line([[x, y], [x + 2, y + h * 0.5], [x - 1, y + h]], (t) => 5.5 - 4 * t), '#efe7dc', { rim: 0.3 });
  for (let i = 0; i < 7; i++) { const v = y + h * (0.08 + 0.1 * i); s.pencil([[x - 2, v], [x + 2, v + 1]], C.pencil, 1.4, { alpha: 0.6, seed: i }); }
  for (let i = 0; i < 9; i++) { const v = y + h * (0.4 + 0.065 * i), d = (i % 2 ? 1 : -1) * (10 + r() * 22) * (1.1 - i * 0.07); s.pencil([[x, v], [x + d * 0.6, v + 12], [x + d, v + 26]], C.pencil, 1.2, { alpha: 0.5, seed: i + 3 }); s.fill(oval(x + d, v + 24, 9 + r() * 9, 6 + r() * 6), i % 3 ? '#c9b87c' : '#d79b86', { alpha: 0.32, rim: 0.4, reach: 3 }); }
}
function lake(s: Sheet, w: Water): void {
  const r = dice(11), [top, mid, deep] = WATERS[w], sky: Tone = run([[130, w === 'moon' ? '#d9cfdc' : '#f4d3b8'], [205, w === 'moon' ? '#b7b9d6' : '#ecc4b4'], [300, w === 'moon' ? '#7d88b4' : '#b9b8cc'], [360, w === 'moon' ? '#5d6a9c' : '#93a3c0']]);
  s.lay(s.all(), sky, { cloud: 0.16, tooth: 0.3 });
  for (let i = 0; i < 6; i++) { const x = -600 + r() * 1200, y = 235 + r() * 90; s.lay(s.soft(s.area(smooth([[x - 130, y], [x - 60, y + 12], [x + 30, y + 9], [x + 140, y + 1], [x + 40, y - 8], [x - 60, y - 7]])), 14), i % 2 ? '#fbe6d2' : '#d9c3cc', { alpha: 0.55 }); }
  if (w === 'moon') { s.glow(300, 306, 110, '#fff3d6', 0.4); s.fill(oval(300, 306, 25), '#fff5dc', { cloud: 0.25, rim: 0.12 }); }
  const hills = (base: number, high: number, tone: string, seed: number): void => { const q = dice(seed), p: Pt[] = []; for (let x = -680; x <= 680; x += 85) p.push([x, base + q() * high]); s.fill([...smooth(p, false), [680, 100], [-680, 100]], tone, { rim: 0.25, reach: 8, cloud: 0.5, tooth: 0.3 }); };
  hills(196, 62, w === 'moon' ? '#8f95b9' : '#c4a9b4', 3); hills(164, 36, w === 'moon' ? '#6d7698' : '#a08f98', 8);
  s.fill([...smooth([[-680, 150], [-430, 146], [-150, 141], [120, 147], [420, 142], [680, 150]], false), [680, 110], [-680, 110]], w === 'moon' ? '#565f7c' : '#857f72', { rim: 0.3, cloud: 0.6, tooth: 0.4 });
  for (const [x, h] of [[-560, 120], [-330, 105], [-62, 96], [120, 110], [262, 90], [540, 128], [600, 100]] as Pt[]) birch(s, x, 134, h, r);
  const walls = ['#e9d8bd', '#d9c0a6', '#efe2cc', '#d8cabd', '#e7cfae', '#ddd3c2', '#e6d1bb'], roofs = ['#a86a55', '#7d7f8c', '#96705a', '#6f7f86', '#b07a58', '#87717c', '#a3695a'];
  WINDOWS.forEach(([x, y], i) => house(s, x, y, 58 + (i * 17) % 22, 44 + (i * 11) % 14, walls[i], roofs[i], i * 5 + 1));
  // Water: light above, dark below, uneven like a wash that dried slowly.
  const water = s.area([[-660, SURFACE], [660, SURFACE], [660, -380], [-660, -380]]);
  s.lay(water, run([[SURFACE, top], [10, mid], [-230, deep], [-360, deep]]), { cloud: 0.42, tooth: 0.35 });
  for (const [i, [x]] of WINDOWS.entries()) s.lay(s.soft(s.area(smooth([[x - 24, 128], [x + 24, 128], [x + 17, 82], [x + 4, 54], [x - 16, 78]])), 12), walls[i], { alpha: 0.2 });
  for (let i = 0; i < 7; i++) { const x = -640 + i * 190 + r() * 80, a = 26 + r() * 40; s.lay(s.soft(s.area([[x, 128], [x + a, 128], [x + a + 150, -330], [x + 100, -330]]), 26), (_x, y) => [255, 246, 220, Math.max(0, (y + 300) / 430)], { alpha: 0.13 }); }
  // The mud, stones and weed of the bottom.
  s.lay(s.soft(s.area([...smooth([[-680, -322], [-450, -338], [-200, -326], [60, -340], [300, -328], [500, -338], [680, -322]], false), [680, -400], [-680, -400]]), 8), mix(rgb(deep), rgb('#15161c'), 0.45), { cloud: 0.7 });
  for (let i = 0; i < 30; i++) { const x = -640 + r() * 1280, y = -350 + r() * 18; s.fill(oval(x, y, 7 + r() * 16, 4 + r() * 7), mix(rgb(deep), rgb('#0f1117'), 0.3 + r() * 0.3), { rim: 0.4, reach: 3, cloud: 0.4 }); }
  for (let i = 0; i < 26; i++) { const x = -640 + r() * 1280, h = 26 + r() * 66, b = (r() - 0.5) * 26; s.lay(s.line(smooth([[x, -356], [x + b, -356 + h * 0.5], [x + b * 0.3 + (r() - 0.5) * 16, -356 + h]], false, 6), (t) => 4.4 * (1 - t) + 0.8), mix(rgb(deep), rgb(mid), 0.35 + r() * 0.3), { alpha: 0.8 }); }
  // The surface itself: one clear line.
  s.lay(s.soft(s.area(box(0, SURFACE - 5, 1320, 10)), 6), C.cream, { alpha: 0.42 });
  s.lay(s.line(shaky(Array.from({ length: 60 }, (_, i) => [-660 + i * 22.4, SURFACE] as Pt), 0.7, 4, 60), 2.6), C.cream, { alpha: 0.95 });
  s.lay(s.soft(s.area([[-660, -400], [660, -400], [660, 400], [-660, 400]], smooth([[-600, 330], [600, 330], [650, 0], [600, -330], [-600, -330], [-650, 0]])), 60), '#1d2233', { alpha: 0.16 });
}

// Seven lamps, all different: the flame is always in the middle of the picture.
function lamp(s: Sheet, kind: number, on: boolean): void {
  const glass: Tone = on ? run([[-14, '#ffb648'], [2, '#fff0bd'], [16, '#ffcf6e']]) : run([[-14, '#5c6f7a'], [16, '#8ea3a8']]), metal = on ? '#9a6b3f' : '#56565e';
  if (on) s.glow(0, 0, 33, C.light, 0.55);
  const cap = (y: number, w: number): void => { form(s, smooth([[-w, y], [-w * 0.45, y + 7], [0, y + 10], [w * 0.45, y + 7], [w, y], [0, y - 1.5]]), metal, 1.5, kind); line(s, oval(0, y + 14, 4.5), 1.7); };
  const foot = (y: number, w: number): void => form(s, box(0, y, w * 2, 6, 2), metal, 1.5, kind + 3);
  if (kind === 0) { form(s, box(0, 0, 25, 28, 5), glass); cap(14, 17); foot(-17, 15); line(s, [[-4.5, 14], [-4.5, -14]], 1.2); line(s, [[5, 14], [5, -14]], 1.2); }
  else if (kind === 1) { form(s, smooth([[-15, 2], [-9, 14], [9, 14], [15, 2], [10, -13], [-10, -13]]), glass); cap(14, 12); foot(-16, 11); for (const y of [-6, 1, 8]) line(s, [[-14, y], [0, y - 2], [14, y]], 1.1); }
  else if (kind === 2) { form(s, [[-9, 14], [9, 14], [15, -13], [-15, -13]], glass); cap(14, 12); foot(-16, 17); line(s, [[0, 14], [0, -13]], 1.2); }
  else if (kind === 3) { form(s, oval(0, 0, 15.5, 15), glass); cap(14, 9); foot(-17, 9); line(s, oval(0, 0, 7, 15), 1.1); }
  else if (kind === 4) { form(s, smooth([[0, 17], [12, 7], [13, -7], [0, -15], [-13, -7], [-12, 7]]), glass); cap(15, 7); foot(-17, 10); line(s, [[-13, 1], [13, 1]], 1.2); }
  else if (kind === 5) { form(s, [[-14, 11], [0, 16], [14, 11], [14, -11], [0, -15], [-14, -11]], glass); cap(15, 8); foot(-18, 11); line(s, [[0, 16], [0, -15]], 1.1); line(s, [[-14, 0], [0, 2], [14, 0]], 1.1); }
  else { form(s, box(0, 1, 18, 32, 9), glass); cap(17, 11); foot(-18, 13); for (const y of [-8, 0, 8]) line(s, [[-9, y], [9, y + 3]], 1.1); }
  if (on) s.fill(smooth([[0, 9], [4.5, -1], [2.5, -7], [-2.5, -7], [-4.5, -1]]), '#fffdf0', { alpha: 0.95 });
  else { s.pencil([[0, -7], [0, -2]], '#2a2d36', 1.8); s.lay(s.line([[-7, 8], [-9, 0], [-8, -6]], 2), C.cream, { alpha: 0.35 }); }
}

function boat(s: Sheet): void {
  // The hand of the thrower is at 0, 44 above the water line, which is at y -44 of the picture; the boat lies behind it.
  s.shade(smooth([[-124, -46], [22, -46], [0, -58], [-104, -58]]), 10, 0, -4, 0.35);
  form(s, smooth([[-138, -14], [-122, -24], [-60, -30], [0, -26], [30, -8], [34, -10], [20, -40], [-8, -52], [-104, -52], [-128, -38]]), run([[-54, '#7d5138'], [-30, '#b07a4f'], [-8, '#cf9a68']]), 2, 2);
  for (const d of [0, 9]) line(s, smooth([[-130, -25 - d], [-60, -36 - d], [0, -32 - d], [26 - d, -20 - d]], false), 1.2, C.pencil, false, d + 4);
  s.fill(smooth([[-134, -16], [-60, -27], [0, -23], [30, -8], [0, -28], [-60, -33], [-122, -26]]), '#e9c79a', { alpha: 0.75 });
  // Grandfather at the stern: round back, cap, moustache, the oar in his hands.
  form(s, smooth([[-112, -26], [-116, -4], [-106, 14], [-90, 16], [-76, 4], [-70, -26]]), '#5f7381', 1.9, 3);
  s.fill(smooth([[-98, 12], [-88, 14], [-78, 6], [-84, 2]]), C.coral, { rim: 0.3 });
  form(s, oval(-89, 26, 12.5, 12), '#e9c4a4', 1.7, 5);
  form(s, smooth([[-104, 30], [-99, 41], [-85, 43], [-75, 35], [-69, 31], [-80, 31]]), '#4e5866', 1.7, 6);
  s.fill(smooth([[-86, 21], [-79, 23], [-73, 18], [-79, 17], [-88, 17]]), '#f5efe4', { rim: 0.2, reach: 2 }); s.pencil([[-82, 28], [-79, 29]], C.pencil, 2.4); line(s, [[-94, 28], [-96, 24], [-93, 22]], 1.3);
  form(s, smooth([[-98, 4], [-84, -4], [-70, -10], [-68, -4], [-82, 6], [-92, 11]]), '#6d8290', 1.6, 7); s.fill(oval(-67, -7, 4.5), '#e9c4a4', { rim: 0.3 });
  s.lay(s.line([[-52, 18], [-84, -34], [-100, -60]], 4.2), C.wood, { rim: 0.35 }); line(s, [[-50, 18], [-82, -34], [-98, -60]], 1.2);
  // A lantern on the bow, a coil of rope.
  form(s, oval(-36, -26, 11, 4.5), '#cbb487', 1.4, 8); line(s, oval(-36, -25, 7, 2.6), 1.1);
}
function girl(s: Sheet): void {
  // Liao, thirteen, standing at the bow; her shoulder is at 0, 0 and the arm is a picture of its own.
  form(s, smooth([[-14, -36], [-12, -64], [-3, -64], [-1, -42], [2, -42], [4, -64], [13, -64], [12, -36]]), '#4d5a6e', 1.7, 2);
  for (const x of [-8, 8]) form(s, smooth([[x - 6, -62], [x - 6, -69], [x + 9, -69], [x + 6, -62]]), '#7b4a37', 1.5, 3);
  form(s, smooth([[-13, 4], [-17, -20], [-18, -42], [0, -45], [18, -42], [14, -18], [10, 5], [0, 8]]), run([[-46, '#b14f3c'], [8, '#de7a5d']]), 1.9, 4);
  s.fill(smooth([[-12, 7], [0, 1], [11, 7], [9, 12], [-10, 12]]), '#f2dfb4', { rim: 0.3 }); line(s, smooth([[-13, 6], [0, 0], [12, 6]], false), 1.4);
  form(s, smooth([[-14, 22], [-20, 6], [-19, -14], [-12, -12], [-10, 8]]), '#3d3431', 1.4, 5);
  form(s, oval(1, 23, 13, 13.5), '#f2cdae', 1.7, 6);
  form(s, smooth([[-14, 22], [-13, 35], [-1, 40], [12, 35], [15, 25], [9, 29], [0, 31], [-6, 27], [-9, 18]]), '#3d3431', 1.5, 7);
  s.pencil([[5, 24], [5, 21]], C.pencil, 2.8); s.pencil([[11, 24], [11, 21]], C.pencil, 2.6); s.pencil([[3.5, 28], [7, 28.5]], C.pencil, 1.6); s.pencil([[5, 16], [8, 14.8], [11, 16.4]], C.pencil, 1.5); s.fill(oval(1, 18, 3.4, 2.2), '#e58f77', { alpha: 0.6 });
}

function flagSign(s: Sheet, kind: string): void {
  const p = '#fffaf0', d = (q: Pt[], tone = p): void => { s.fill(q, tone, { rim: 0.2, reach: 2 }); };
  if (kind === 'fish') { d(smooth([[-11, 0], [-3, 6], [7, 1], [13, 6], [13, -6], [7, -1], [-3, -6]])); s.fill(oval(-6, 1, 1.3), C.pencil); }
  if (kind === 'pod') { d(smooth([[-13, 3], [0, -3], [13, 4], [4, -7], [-7, -5]])); for (const x of [-6, 0, 6]) s.fill(oval(x, -3.6 + Math.abs(x) * 0.15, 2.2), C.moss); }
  if (kind === 'moon') d(smooth([[3, 9], [-7, 5], [-8, -5], [3, -9], [-2, -3], [-2, 4]]));
  if (kind === 'glove') d(smooth([[-6, -9], [6, -9], [6, 0], [11, 4], [8, 7], [4, 4], [4, 9], [-6, 9]]));
  if (kind === 'boat') { d([[-12, -2], [12, -2], [6, -9], [-6, -9]]); d([[-1, 0], [-1, 11], [9, 0]]); }
  if (kind === 'pot') { d(smooth([[-7, 4], [7, 4], [8, -5], [0, -9], [-8, -5]])); d(box(0, 7, 5, 3, 1)); s.lay(s.line([[7, 0], [12, 4]], 2.6), p); s.lay(s.line(oval(-10, -1, 4, 4), 1.8), p); }
}
const FLAG_TONES: Record<string, string> = { fish: '#5a7f9a', pod: '#b9843f', moon: '#5c5f92', glove: '#c9604a', boat: '#5b8a72', pot: '#a35f7c' };

const icon = (s: Sheet, p: Pt[], tone = C.pencil): void => { s.fill(p, tone, { tooth: 0.4 }); };

/** Name: width, height, pixels per unit, and how it is painted. */
type Made = [w: number, h: number, k: number, how: (s: Sheet) => void];
export const PAINTINGS: Record<string, Made> = {
  boat: [300, 130, 2, boat], girl: [54, 150, 2.4, girl],
  // Turns round its left end, which is the shoulder.
  arm: [72, 20, 2.4, (s) => { form(s, smooth([[-5, 0], [0, 6], [14, 5], [27, 3], [27, -3], [14, -5], [0, -6]]), '#cf6a50', 1.6, 2); form(s, oval(30, 0, 4.6), '#f2cdae', 1.4, 3); }],
  tip: [26, 26, 3, (s) => { s.fill(smooth([[-6, -4], [-4, 5], [0, 9], [5, 4], [6, -4], [0, -8]]), '#d9a066', { rim: 0.4 }); line(s, smooth([[-6, -4], [-4, 5], [0, 9], [5, 4], [6, -4], [0, -8]]), 1.4); line(s, [[-5, -1], [5, 1]], 1.3); }],
  flame: [30, 44, 3, (s) => { s.glow(0, -4, 14, C.light, 0.8); s.fill(smooth([[0, 18], [7, 4], [8, -7], [0, -13], [-8, -7], [-5, 5]]), run([[-13, '#ffdf8c'], [16, '#f08a45']]), {}); s.fill(smooth([[0, 5], [4, -4], [0, -10], [-4, -4]]), '#fffbe6', {}); }],
  glow: [300, 300, 0.7, (s) => s.glow(0, 0, 148, '#ffc866', 0.95)], halo: [120, 120, 1, (s) => s.glow(0, 0, 58, '#fff0c4', 0.9)],
  // The water that has become clear round a burning lamp.
  clear: [110, 110, 1, (s) => { const m = s.soft(s.area(oval(0, 0, 44)), 14); s.lay(m, '#ffe3a6', { alpha: 0.34 }); }],
  post: [14, 300, 1.4, (s) => { s.lay(s.line([[0, 150], [1, 0], [0, -150]], 5), (_x, y) => [44, 44, 52, Math.min(1, (y + 150) / 240)], { cloud: 0.4 }); }],
  window: [22, 24, 3, (s) => { s.glow(0, 0, 12, C.light, 0.7); s.fill(box(0, 0, 17, 19, 2), run([[-9, '#ffbf57'], [9, '#ffe9a8']]), { rim: 0.12 }); s.pencil([[0, -9], [0, 9]], '#8a5a34', 1.6); s.pencil([[-8, 0], [8, 0]], '#8a5a34', 1.6); }],
  neighbour: [18, 16, 3, (s) => { s.fill(smooth([[-6, -8], [-6, 2], [0, 7], [6, 2], [6, -8]]), '#5d4238', { rim: 0.2 }); s.fill(oval(0, -1, 4.6, 5), '#e9c0a0', {}); s.fill(oval(-1.7, 0, 0.8), C.pencil); s.fill(oval(1.9, 0, 0.8), C.pencil); }],
  glint: [90, 8, 1.6, (s) => { s.lay(s.line([[-42, 0], [0, 1], [42, 0]], (t) => 2.6 * Math.sin(t * Math.PI)), C.cream, { alpha: 0.6 }); }],
  fish: [70, 26, 1.6, (s) => { s.lay(s.soft(s.area(smooth([[-30, 0], [-12, 8], [10, 5], [22, 1], [32, 9], [29, 0], [32, -8], [22, -1], [8, -6], [-14, -7]])), 3), '#1b2836', { alpha: 0.42 }); }],
  bubble: [14, 14, 3, (s) => { s.lay(s.line(oval(0, 0, 5), 1.3), C.cream, { alpha: 0.8 }); s.fill(oval(-1.8, 1.8, 1.2), C.cream, { alpha: 0.9 }); }],
  arrow: [34, 40, 2.4, (s) => { s.lay(s.line([[-8, 12], [8, 0], [-8, -12]], 6), C.cream, {}); }],
  cross: [24, 24, 2.4, (s) => { s.lay(s.line([[-7, -7], [7, 7]], 4), C.coral, {}); s.lay(s.line([[-7, 7], [7, -7]], 4), C.coral, {}); }],
  mark: [20, 20, 2.4, (s) => { line(s, [[-7, 0], [7, 0]], 2, C.cream); line(s, [[0, -7], [0, 7]], 2, C.cream); }],
  medal: [70, 70, 3, (s) => { s.shade(oval(0, 0, 26), 6, 0, -3, 0.25); form(s, smooth(Array.from({ length: 24 }, (_, i) => { const a = i * Math.PI / 12, q = i % 2 ? 24 : 29; return [Math.cos(a) * q, Math.sin(a) * q] as Pt; })), run([[-28, '#c98f3a'], [28, '#f4cf74']]), 1.8); line(s, oval(0, 0, 18), 1.4); s.lay(s.line([[-11, -11], [11, 11]], 4), '#7a4b2c', {}); s.fill(smooth([[7, 6], [15, 15], [16, 7], [12, 3]]), C.coral, { rim: 0.3 }); }],
  blank: [70, 70, 3, (s) => { line(s, oval(0, 0, 25), 1.6, '#8b8577'); line(s, [[-9, -9], [9, 9]], 1.6, '#8b8577'); }],
  drop: [40, 40, 3, (s) => { form(s, smooth([[0, 16], [10, -1], [8, -11], [0, -14], [-8, -11], [-10, -1]]), run([[-14, '#d68a2c'], [14, '#ffd879']]), 1.7); s.lay(s.line([[-4, -2], [-4, -8]], 2.2), C.cream, { alpha: 0.8 }); }],
  polebit: [16, 44, 3, (s) => { s.lay(s.line([[0, -20], [0, 12]], 4), C.wood, { rim: 0.4 }); s.fill(smooth([[0, 21], [4.5, 13], [0, 8], [-4.5, 13]]), '#ef9a4c', { rim: 0.25, reach: 2 }); }],
  lead: [64, 64, 3, (s) => { line(s, smooth([[-18, 24], [-4, 18], [4, 25], [2, 6], [2, -8]], false), 2.2); form(s, smooth([[2, -8], [9, -16], [7, -27], [-3, -27], [-5, -16]]), '#7e8896', 1.8); }],
  spare: [64, 64, 3, (s) => { for (const [a, x] of [[0.3, -8], [0.1, 1], [-0.12, 10]]) { s.lay(s.line([[x - 24 * a, -24], [x + 18 * a, 18]], 4.4), C.wood, { rim: 0.4 }); s.fill(oval(x + 20 * a, 22, 4.4, 6), '#ef9a4c', { rim: 0.3 }); } line(s, [[-12, -4], [12, -6]], 3, '#7a4b2c'); }],
  bigflame: [64, 64, 3, (s) => { s.glow(0, 0, 30, C.light, 0.7); form(s, smooth([[0, 27], [6, 13], [15, 4], [12, -13], [0, -20], [-12, -13], [-14, 3], [-6, 9]]), run([[-20, '#ffd97e'], [26, '#e8743b']]), 1.8); s.fill(smooth([[0, 6], [6, -6], [0, -15], [-6, -6]]), '#fffbe6', {}); }],
  pause: [40, 40, 3, (s) => { icon(s, box(-6, 0, 6, 22, 2)); icon(s, box(6, 0, 6, 22, 2)); }],
  again: [40, 40, 3, (s) => { s.lay(s.line(oval(0, 0, 11, 11, 0, 50, 340), 4), C.pencil, {}); icon(s, [[3, 15], [15, 13], [9, 3]]); }],
  back: [40, 40, 3, (s) => { s.lay(s.line([[5, 11], [-7, 0], [5, -11]], 5), C.pencil, {}); }],
  drain: [44, 44, 3, (s) => { line(s, [[-14, 8], [-14, -14], [14, -14], [14, 8]], 2.4); s.lay(s.line(smooth([[-13, 0], [-6, 3], [0, 0], [6, 3], [13, 0]], false), 2.6), '#5f8d89', {}); s.lay(s.line([[0, 17], [0, 8]], 3), C.pencil, {}); icon(s, [[-5, 10], [5, 10], [0, 3]]); }],
  lock: [40, 40, 3, (s) => { s.lay(s.line(oval(0, 3, 6.5, 8, 0, 0, 180), 3), '#8b8577', {}); icon(s, box(0, -4, 19, 15, 3), '#8b8577'); }],
  board: [230, 86, 2, (s) => { for (const x of [-86, 86]) { s.lay(s.line([[x, 40], [x, -42]], 8), '#8b6545', { rim: 0.4 }); } s.shade(box(0, 6, 216, 58, 6), 6, 1, -4, 0.25); form(s, shaky(box(0, 8, 216, 58, 7), 1.6, 3), run([[-22, '#caa274'], [36, '#e6c899']]), 1.9, 3); s.pencil([[-96, 0], [-20, 2], [60, -1]], '#9a7448', 1.1, { alpha: 0.5 }); s.pencil([[-60, 22], [20, 24], [98, 21]], '#9a7448', 1.1, { alpha: 0.5, seed: 3 }); }],
  map: [1280, 720, 0.75, (s) => {
    const r = dice(4);
    s.lay(s.all(), run([[-360, '#e6d4b2'], [360, '#f3e7cd']]), { cloud: 0.3, tooth: 0.4 });
    for (let i = 0; i < 46; i++) { const x = -620 + r() * 1240, y = -330 + r() * 660; s.lay(s.soft(s.area(smooth([[x - 70, y], [x, y + 34], [x + 80, y + 6], [x + 10, y - 30]])), 26), ['#b9c08f', '#c7b98a', '#d8b79a', '#a9b795'][i % 4], { alpha: 0.28 }); }
    // The river that joins all the lakes, from the upper left to the lower right.
    const way = smooth(PLACES, false, 10);
    s.lay(s.soft(s.line(way, 62), 10), '#8fb0a6', { alpha: 0.35 }); s.lay(s.line(shaky(way, 5, 2, 40), 34), (x) => mix(rgb('#8fb7ad'), rgb('#7f93bb'), Math.max(0, Math.min(1, (x + 600) / 1200))), { rim: 0.35, reach: 6, cloud: 0.6, tooth: 0.3 });
    for (let i = 0; i < 60; i++) { const x = -620 + r() * 1240, y = -330 + r() * 640; if (PLACES.some(([p, q]) => Math.abs(p - x) < 62 && Math.abs(q - y) < 56)) continue; const h = 14 + r() * 14; s.pencil([[x, y], [x, y + h]], C.pencil, 1.3, { alpha: 0.45 }); s.fill(oval(x, y + h, 6 + r() * 4, 8 + r() * 5), ['#8fa074', '#b9a565', '#c98f74'][i % 3], { alpha: 0.5, rim: 0.35, reach: 3 }); }
    s.lay(s.soft(s.area([[-660, -400], [660, -400], [660, 400], [-660, 400]], box(0, 0, 1230, 670, 40)), 40), '#8a6a45', { alpha: 0.4 });
  }],
};
/** Where the eighteen lakes lie on the map. */
export const PLACES: Pt[] = [[-548, 176], [-440, 226], [-322, 186], [-206, 220], [-88, 176], [28, 214], [142, 168], [94, 62], [-32, 44], [-156, 76], [-282, 38], [-408, 72], [-520, 8], [-470, -112], [-340, -86], [-212, -124], [-84, -82], [42, -122]];
for (const w of Object.keys(WATERS) as Water[]) {
  PAINTINGS['lake-' + w] = [1280, 720, 0.8, (s) => lake(s, w)];
  PAINTINGS['spot-' + w] = [84, 66, 2.4, (s) => { s.shade(oval(0, 0, 32, 22), 6, 0, -4, 0.22); form(s, shaky(oval(0, 0, 33, 23), 3, 5, 22), run([[-22, WATERS[w][1]], [22, WATERS[w][0]]]), 1.8); s.lay(s.line([[-16, 9], [-4, 11]], 2), C.cream, { alpha: 0.7 }); }];
}
for (let i = 0; i < 7; i++) { PAINTINGS['lamp-' + i] = [68, 72, 2.4, (s) => lamp(s, i, false)]; PAINTINGS['lit-' + i] = [68, 72, 2.4, (s) => lamp(s, i, true)]; }
for (const k of Object.keys(FLAG_TONES)) PAINTINGS['flag-' + k] = [48, 40, 3, (s) => { form(s, smooth([[-22, 15], [-8, 17], [8, 13], [22, 15], [20, 0], [22, -14], [8, -16], [-8, -12], [-22, -14]]), FLAG_TONES[k], 1.7, 2); flagSign(s, k); }];
/** Ice, as wide as it is asked for, in units. */
function ice(s: Sheet, w: number): void {
  const r = dice(Math.round(w)), a: Pt[] = [], b: Pt[] = [];
  for (let x = -w / 2; x <= w / 2 + 1; x += w / 8) { a.push([x, 9 + r() * 7]); b.unshift([x + (r() - 0.5) * 10, -8 - r() * 11]); }
  a[0][1] = a[8][1] = 2; b[0][1] = b[8][1] = -4;
  const p = [...smooth(a, false, 5), ...smooth(b, false, 5)];
  s.shade(p, 8, 0, -8, 0.3); form(s, p, run([[-18, '#9fc3d2'], [2, '#dff0f3'], [14, '#ffffff']]), 1.8, 3);
  for (let i = 0; i < w / 40; i++) { const x = -w / 2 + 20 + r() * (w - 40); s.pencil([[x, 9], [x + 5, 1], [x - 4, -5], [x + 3, -12]], '#7ea7b8', 1.3, { alpha: 0.7, seed: i }); }
}
/** A stone in upright slices, so that it can be bent the way the water bends it. */
export const SLICES = 14;
function stone(s: Sheet): void {
  const r = dice(9);
  s.lay(s.all(), run([[-23, '#4f5560'], [10, '#8a8f98'], [23, '#b3b5b4']]), { cloud: 0.9, tooth: 0.6 });
  for (let i = 0; i < 7; i++) { const x = -36 + r() * 72, y = -20 + r() * 40; s.pencil([[x, y], [x + 8, y - 5], [x + 13, y - 12]], '#3a3f4a', 1.4, { alpha: 0.6, seed: i }); s.fill(oval(x - 8, y + 6, 4 + r() * 6, 2 + r() * 3), '#7f9273', { alpha: 0.5 }); }
}
function plate(s: Sheet, kind: string, w: number, h: number): void {
  const p = shaky(box(0, 1, w - 12, h - 14, Math.min(18, h / 3)), 1.3, Math.round(w + h), 34);
  s.shade(p, 7, 0, -4, kind === 'sheet' ? 0.35 : 0.28);
  const tone = kind === 'main' ? run([[-h / 2, '#b9523d'], [h / 2, '#df7d5f']]) : kind === 'on' ? run([[-h / 2, '#f0b95c'], [h / 2, '#ffe09a']]) : kind === 'dark' ? '#3c4656' : run([[-h / 2, '#eaddbf'], [h / 2, '#fdf6e6']]);
  s.fill(p, tone, { rim: 0.16, reach: 7, cloud: 0.22, tooth: 0.3 });
  s.pencil(p, kind === 'main' ? '#6e2f26' : C.pencil, kind === 'sheet' ? 2 : 1.7, { closed: true, seed: Math.round(w) % 17, alpha: 0.8 });
}

/** Paintings stay for the whole game once they are made. */
const done = new Set<string>();
export class Art {
  private tool: Paint;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  private make(name: string, w: number, h: number, k: number, how: (s: Sheet) => void): string {
    if (HAVE[name]) return name;
    if (!done.has(name)) { const s = new Sheet(w, h, k); how(s); this.tool.write(name, s.pixels(), { width: w, height: h }); done.add(name); }
    return name;
  }
  get(name: string): string { const p = PAINTINGS[name]; if (!p) throw new Error('art.ts has no ' + name); return this.make(name, ...p); }
  has(name: string): boolean { return done.has(name) || !!HAVE[name]; }
  plate(kind: string, w: number, h: number): string { return this.make(`plate-${kind}-${Math.round(w)}x${Math.round(h)}`, w, h, Math.min(2, 2000 / w), (s) => plate(s, kind, w, h)); }
  ice(w: number): string { return this.make('ice-' + Math.round(w), w + 16, 44, 2, (s) => ice(s, w)); }
  /** Slice i of the stone, 70 x 44 units as a whole. */
  slice(i: number): string {
    const name = 'stone-' + i;
    if (HAVE[name]) return name;
    if (!done.has(name)) {
      const s = new Sheet(70, 44, 2.4); stone(s);
      const all = s.pixels(), w = all.width / SLICES;
      for (let n = 0; n < SLICES; n++) { const out = new Uint8ClampedArray(w * all.height * 4); for (let y = 0; y < all.height; y++) out.set(all.data.subarray((y * all.width + n * w) * 4, (y * all.width + n * w + w) * 4), y * w * 4); this.tool.write('stone-' + n, { width: w, height: all.height, data: out }, { width: 70 / SLICES, height: 44 }); done.add('stone-' + n); }
    }
    return name;
  }
}
