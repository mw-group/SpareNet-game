// Every picture of Ice to Share, one name and one function each: smooth clay animals in the light of a polar night. A
// picture of the same name in PICTURES (made later by a painter) takes the place of the drawn one. Nothing else in the
// game draws; the ice itself changes with every cut and is always painted here, by `Floe`.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { Pic, blob, box, cloud, curve, mix, noise, oval } from './draw';
import { floe, middle, moved, part, scaled, type Cut, type Kind, type Poly } from './ice';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};

export const C = { night: '#0e1a3c', deep: '#143a5c', teal: '#1f6f86', ice: '#dff5ff', shade: '#8fc7e6', ink: '#14264a', glow: '#ffd36b', aurora: '#6ff0bd', violet: '#8d7cf0', coral: '#ff8a72', pale: '#eaf6ff' };

type Draw = { width: number; height: number; k?: number; draw: (p: Pic) => void };
const list: Record<string, Draw> = {};
const add = (name: string, width: number, height: number, draw: (p: Pic) => void, k = 2): void => { list[name] = { width, height, draw, k }; };
type P2 = [number, number];

/** A smooth lump: warm light from the upper left, a line of northern light down the right side. */
function lump(p: Pic, path: string, c: string, x: number, y: number, r: number, o: { rim?: number } = {}): void {
  p.fill(path, { at: [x - r * 0.35, y - r * 0.45], r: r * 1.7, stops: [[0, mix(c, '#fff6e0', 0.42)], [0.45, c], [1, mix(c, '#0e1a3c', 0.5)]] }, { grain: 0.05, patch: 9, rim: 0.14, reach: r * 0.12 });
  if (o.rim !== 0) p.within(path, () => p.line(path, C.aurora, r * 0.1, { a: 0.32, blur: r * 0.08, dx: r * -0.05 }));
}
const eye = (p: Pic, x: number, y: number, r: number, glad: boolean, c = '#14182c'): void => { if (glad) p.line(`M${x - r * 1.5} ${y + r * 0.5}Q${x} ${y - r * 1.7} ${x + r * 1.5} ${y + r * 0.5}`, c, r * 0.85); else { p.fill(oval(x, y, r, r * 1.15), c); p.fill(oval(x - r * 0.3, y - r * 0.4, r * 0.34), '#ffffff'); } };

// ───────── The animals. Every one stands with its feet at y = 56 ─────────
export const BODY = { width: 124, height: 132 };
interface Bird { coat: string; belly: string; beak: string; tall?: number; fat?: number; more?: (p: Pic, glad: boolean) => void; mask?: string }
function bird(p: Pic, b: Bird, glad: boolean): void {
  const t = b.tall ?? 1, f = b.fat ?? 1, top = 56 - 96 * t;
  p.fill(oval(0, 57, 34 * f, 7), '#06122c', { a: 0.35, blur: 4 });
  for (const s of [-1, 1]) lump(p, blob([[s * 6, 54], [s * 20, 50], [s * 24, 58], [s * 8, 60]]), b.beak, s * 14, 55, 10, { rim: 0 });
  for (const s of [-1, 1]) p.at(s * 30 * f, 4 + (1 - t) * 30, s * (glad ? -118 : 16), 1, 1, () => lump(p, blob([[-8, -10], [6, -10], [10, 14], [2, 32], [-8, 16]]), mix(b.coat, '#0e1a3c', 0.12), 0, 8, 20));
  const body = blob([[0, top], [24 * f, top + 12], [33 * f, top + 48 * t], [36 * f, 34], [20 * f, 55], [-20 * f, 55], [-36 * f, 34], [-33 * f, top + 48 * t], [-24 * f, top + 12]]); lump(p, body, b.coat, 0, 8, 50);
  p.within(body, () => { const g = blob([[0, top + 36 * t], [20 * f, top + 30 * t], [27 * f, 24], [16 * f, 54], [-16 * f, 54], [-27 * f, 24], [-20 * f, top + 30 * t]]); p.fill(g, { at: [-8, 4], r: 60, stops: [[0, '#ffffff'], [0.6, b.belly], [1, mix(b.belly, '#2a4a78', 0.35)]] }, { grain: 0.04 }); if (b.mask) for (const s of [-1, 1]) p.fill(oval(s * 11 * f, top + 27, 12 * f, 13), b.mask); });
  eye(p, -11 * f, top + 27, 3.8, glad, b.mask ? '#14182c' : glad ? '#ffffff' : '#0a0e20'); eye(p, 11 * f, top + 27, 3.8, glad, b.mask ? '#14182c' : glad ? '#ffffff' : '#0a0e20'); if (!b.mask && !glad) for (const s of [-1, 1]) p.line(oval(s * 11 * f, top + 27, 5.4), '#ffffff', 1.4, { a: 0.5 });
  lump(p, glad ? `M-8 ${top + 34}L8 ${top + 34}Q3 ${top + 38} 0 ${top + 49}Q-3 ${top + 38} -8 ${top + 34}Z` : `M-7 ${top + 34}Q0 ${top + 30} 7 ${top + 34}Q3 ${top + 43} 0 ${top + 44}Q-3 ${top + 43} -7 ${top + 34}Z`, b.beak, 0, top + 37, 9, { rim: 0 });
  for (const s of [-1, 1]) p.fill(oval(s * 20 * f, top + 38, 5, 3.4), C.coral, { a: 0.4, blur: 2 });
  b.more?.(p, glad);
}
const BIRDS: Record<string, Bird> = {
  hero: { coat: '#3f6fb0', belly: '#f3f7ff', beak: '#ffb64a', tall: 0.86, fat: 1.05, mask: '#f3f7ff', more: (p) => { lump(p, 'M-31 4C-16 13 16 13 31 4L32 14C16 24 -16 24 -32 14Z', C.coral, 0, 12, 24, { rim: 0 }); lump(p, 'M14 14L28 16L30 38L18 36Z', C.coral, 22, 24, 14, { rim: 0 }); for (const x of [-20, -8, 4]) p.line(`M${x} 10L${x + 3} 19`, '#fff0dc', 3, { a: 0.8 }); } },
  emperor: { coat: '#27304f', belly: '#fff6e4', beak: '#ff9a4a', tall: 1.12, more: (p) => { for (const s of [-1, 1]) p.fill(blob([[s * 22, -22], [s * 30, -12], [s * 25, 2], [s * 19, -8]]), '#ffc64a', { blur: 1.5 }); } },
  rock: { coat: '#33405f', belly: '#f6f2ea', beak: '#ff6b4d', tall: 0.88, more: (p) => { for (const s of [-1, 1]) for (const a of [0, 1, 2]) p.line(curve([[s * 5, -13], [s * 17, -20 - a * 5], [s * (31 + a * 3), -20 - a * 9]]), '#ffd84a', 4.4, { thin: 0.5 }); for (const x of [-7, 0, 7]) p.line(`M${x * 0.6} -24L${x} -38`, '#20283e', 5, { thin: 0.7 }); } },
  blue: { coat: '#4aa3d8', belly: '#ffffff', beak: '#5a6a8c', tall: 0.74, fat: 0.96 },
  choir: { coat: '#4b3f78', belly: '#fff3ea', beak: '#ffb64a', tall: 0.94, more: (p) => { for (const s of [-1, 1]) lump(p, `M0 8L${s * 17} -1L${s * 17} 17Z`, C.coral, s * 10, 8, 12, { rim: 0 }); lump(p, oval(0, 8, 5), '#ffd84a', 0, 8, 5, { rim: 0 }); } },
};
for (const n of Object.keys(BIRDS)) { add(n, BODY.width, BODY.height, (p) => bird(p, BIRDS[n], false)); add(n + '-glad', BODY.width, BODY.height, (p) => bird(p, BIRDS[n], true)); }
add('egg', 60, 66, (p) => { p.fill(oval(0, 26, 18, 5), '#06122c', { a: 0.35, blur: 3 }); lump(p, blob([[0, -22], [15, -4], [16, 14], [0, 27], [-16, 14], [-15, -4]]), '#fff0d8', 0, 4, 22); p.line('M-14 6L-7 1L0 7L7 1L14 6', C.coral, 3, { a: 0.7 }); });
function seal(p: Pic, c: string, k: number, glad: boolean): void {
  p.fill(oval(6, 54, 56 * k, 8), '#06122c', { a: 0.35, blur: 4 });
  p.at(0, 56, 0, k, k, () => { lump(p, blob([[30, -20], [58, -14], [66, -30], [70, -12], [66, 0], [44, 2]]), mix(c, '#0e1a3c', 0.12), 56, -8, 16); const b = blob([[-52, -6], [-46, -40], [-24, -54], [0, -44], [30, -32], [54, -12], [44, 1], [0, 2], [-40, 1]]); lump(p, b, c, -4, -20, 46); p.within(b, () => { p.fill(blob([[-46, -8], [-20, -16], [20, -10], [40, 2], [-40, 4]]), '#ffffff', { a: 0.32, blur: 5 }); for (const [x, y] of [[4, -34], [18, -26], [30, -20], [10, -24]] as P2[]) p.fill(oval(x, y, 3), '#0e1a3c', { a: 0.18 }); });
    lump(p, blob([[-20, -6], [-6, -8], [-2, 3], [-22, 4]]), mix(c, '#0e1a3c', 0.16), -12, -2, 10); for (const s of [-1, 1]) lump(p, oval(-34 + s * 7, -25, 9, 8), mix(c, '#ffffff', 0.55), -34 + s * 7, -25, 9, { rim: 0 }); lump(p, oval(-34, -31, 6, 4.4), '#2a2f48', -34, -31, 6, { rim: 0 }); eye(p, -47, -38, 4.4, glad); eye(p, -20, -38, 4.4, glad); for (const s of [-1, 1]) p.line(`M${-34 + s * 12} -24L${-34 + s * 25} -27M${-34 + s * 12} -21L${-34 + s * 24} -19`, '#ffffff', 1.2, { a: 0.7 }); if (glad) p.line('M-41 -17Q-34 -11 -27 -17', '#2a2f48', 2.4); });
}
for (const g of ['', '-glad']) {
  add('seal' + g, 150, BODY.height, (p) => seal(p, '#8fa3c4', 1.02, !!g)); add('pup' + g, 124, BODY.height, (p) => seal(p, '#e9eef8', 0.72, !!g));
  add('walrus' + g, 150, BODY.height, (p) => { p.fill(oval(0, 56, 62, 8), '#06122c', { a: 0.35, blur: 4 }); const b = blob([[0, -58], [34, -44], [52, 0], [60, 40], [36, 56], [-36, 56], [-60, 40], [-52, 0], [-34, -44]]); lump(p, b, '#b87a62', 0, 4, 60); p.within(b, () => { for (const y of [22, 36]) p.line(curve([[-46, y], [0, y + 9], [46, y]]), '#5a2f3a', 2.6, { a: 0.3 }); }); for (const s of [-1, 1]) p.at(s * 48, 34, s * (g ? -60 : 24), 1, 1, () => lump(p, blob([[-10, -14], [10, -14], [14, 14], [-6, 22]]), '#a3664f', 0, 4, 18)); for (const s of [-1, 1]) lump(p, `M${s * 7} -2L${s * 19} -2L${s * 15} 32Q${s * 11} 36 ${s * 9} 30Z`, '#fff6e2', s * 12, 10, 18, { rim: 0 }); for (const s of [-1, 1]) { lump(p, oval(s * 14, -10, 17, 14), '#e0a98c', s * 14, -10, 17, { rim: 0 }); for (const [x, y] of [[10, -12], [18, -7], [20, -14]] as P2[]) p.fill(oval(s * x, y, 1.6), '#5a2f3a', { a: 0.6 }); } lump(p, oval(0, -21, 9, 6), '#4a2a3a', 0, -21, 9, { rim: 0 }); eye(p, -19, -32, 4.2, !!g); eye(p, 19, -32, 4.2, !!g); });
  add('bear' + g, 150, BODY.height, (p) => { p.fill(oval(0, 57, 52, 8), '#06122c', { a: 0.35, blur: 4 }); for (const s of [-1, 1]) lump(p, oval(s * 22, 48, 18, 11), '#dfe6f2', s * 22, 48, 16); const b = blob([[0, -22], [34, -10], [46, 26], [30, 54], [-30, 54], [-46, 26], [-34, -10]]); lump(p, b, '#f2f5fb', 0, 16, 48); for (const s of [-1, 1]) lump(p, oval(s * 25, -52, 10), '#dfe6f2', s * 25, -52, 10); lump(p, blob([[0, -62], [28, -50], [34, -26], [18, -8], [-18, -8], [-34, -26], [-28, -50]]), '#f8faff', 0, -34, 34); lump(p, oval(0, -21, 15, 11), '#ffffff', 0, -21, 14, { rim: 0 }); lump(p, oval(0, -27, 6.4, 4.6), '#2a2f48', 0, -27, 6, { rim: 0 }); p.line(g ? 'M-7 -18Q0 -9 7 -18' : 'M-5 -15Q0 -18 5 -15', '#2a2f48', 2.4); eye(p, -15, -36, 4, !!g); eye(p, 15, -36, 4, !!g); lump(p, 'M-26 6L-8 2L10 7L27 2L26 34L9 38L-9 33L-27 38Z', '#f0d79a', 0, 20, 30, { rim: 0 }); p.line('M-18 28C-10 14 0 30 8 16C12 10 18 14 20 10', C.coral, 2.6); p.line('M-8 4L-9 32M10 8L9 37', '#a98a4a', 1.4, { a: 0.6 }); for (const s of [-1, 1]) lump(p, oval(s * 30, 20, 10, 12), '#f2f5fb', s * 30, 20, 11); });
}
add('whale', 420, 250, (p) => { p.fill(oval(0, 84, 190, 18), '#06122c', { a: 0.4, blur: 8 }); lump(p, blob([[150, -10], [178, -66], [206, -84], [196, -46], [204, -14], [176, -14], [160, 30]]), '#2f5f94', 170, -20, 60); const b = blob([[-180, 20], [-168, -50], [-90, -86], [10, -80], [100, -40], [166, 6], [130, 60], [0, 90], [-120, 84]]); lump(p, b, '#3f7fb8', -20, 0, 150); p.within(b, () => { p.fill(blob([[-184, 30], [-100, 34], [20, 50], [120, 60], [0, 110], [-150, 104]]), '#dcefff', { blur: 3 }); for (let i = 0; i < 6; i++) p.line(curve([[-150 + i * 16, 48 + i * 2], [-90 + i * 18, 70], [0 + i * 20, 82]]), '#5f8fb8', 2, { a: 0.4 }); }); eye(p, -112, 4, 8, true, '#0a1730'); p.line('M-164 30Q-140 46 -108 34', '#1c3f66', 4); lump(p, blob([[-40, 40], [10, 46], [30, 92], [0, 96], [-34, 66]]), '#2f5f94', -4, 66, 36); for (const [x, y, r] of [[-60, -112, 9], [-46, -104, 6], [-76, -102, 6]]) p.fill(oval(x, y, r), '#dff5ff', { a: 0.75 }); });

// ───────── The sea at night ─────────
function lights(p: Pic, W: number, y: number, a: number, seed: number): void { for (let i = 0; i < 4; i++) { const c = [C.aurora, '#4fd0e0', C.violet, C.aurora][i], pts: P2[] = []; for (let k = 0; k <= 6; k++) pts.push([-W / 2 - 40 + (k * (W + 80)) / 6, y + i * 46 + (noise(k * 0.9 + seed + i * 3, i) - 0.5) * 190]); p.line(curve(pts), c, 74 - i * 9, { a: a * (1 - i * 0.14), blur: 40 }); } }
add('sea', 600, 1000, (p) => {
  p.fill(box(0, 0, 604, 1004), { from: [0, -500], to: [0, 500], stops: [[0, '#17305e'], [0.45, '#15507a'], [1, '#0d2448']] }); lights(p, 600, -330, 0.3, 2); lights(p, 600, 120, 0.13, 9);
  for (let i = 0; i < 70; i++) { const x = (noise(i * 3.1, 1) - 0.5) * 760, y = (noise(i * 1.7, 8) - 0.5) * 1250, l = 16 + noise(i, 4) * 40; p.line(curve([[x - l, y], [x - l * 0.3, y - 4], [x + l * 0.3, y + 3], [x + l, y - 1]]), i % 3 ? '#8fe0ea' : '#0a1c3e', 2.4, { a: i % 3 ? 0.2 : 0.35, thin: 0.45 }); }
}, 1);
add('fog', 460, 300, (p) => { for (let i = 0; i < 12; i++) { const x = (noise(i * 2.3, 1) - 0.5) * 230, y = (noise(i, 6) - 0.5) * 110; p.fill(oval(x, y, 60 + noise(i, 3) * 50, 28 + noise(i, 9) * 24), '#c9dcea', { a: 0.3, blur: 22 }); } }, 0.5);
add('warm', 600, 1000, (p) => { for (let i = 0; i < 9; i++) { const y = -440 + i * 110; p.line(curve([[-320, y], [-140, y + 40], [40, y - 30], [320, y + 26]]), '#ff9a72', 56, { a: 0.2, blur: 26 }); } }, 0.5);
add('night', 600, 1000, (p) => {
  p.fill(box(0, 0, 604, 1004), { from: [0, -500], to: [0, 120], stops: [[0, '#0b1334'], [0.6, '#1d3a78'], [1, '#3f7fa8']] }); for (let i = 0; i < 90; i++) { const x = (noise(i * 5.1, 2) - 0.5) * 800, y = -500 + noise(i * 2.9, 5) * 520; p.fill(oval(x, y, 0.8 + noise(i, 7) * 1.6), '#ffffff', { a: 0.35 + noise(i, 1) * 0.6 }); }
  lights(p, 600, -390, 0.6, 5); p.fill('M-304 60L-250 8L-190 44L-120 -26L-60 36L10 -8L70 40L150 -40L220 30L304 -4L304 130L-304 130Z', { from: [0, -40], to: [0, 120], stops: [[0, '#9fc9e6'], [1, '#4f86b4']] }, { a: 0.9 }); p.line('M-250 8L-232 60M-120 -26L-96 50M10 -8L28 50M150 -40L172 50', '#e6f6ff', 5, { a: 0.4, thin: 0.4 });
  p.fill(box(0, 310, 604, 384), { from: [0, 116], to: [0, 500], stops: [[0, '#2f7f9c'], [0.3, '#1c4f7a'], [1, '#0d2146']] }); lights(p, 600, 170, 0.16, 4);
  for (let i = 0; i < 40; i++) { const x = (noise(i * 3.1, 1) - 0.5) * 760, y = 130 + noise(i * 1.7, 8) * 360, l = 14 + (y - 100) * 0.12; p.line(curve([[x - l, y], [x, y - 3], [x + l, y]]), '#a9eef0', 2.2, { a: 0.26, thin: 0.45 }); }
}, 1);
add('shore', 600, 260, (p) => { const d = 'M-304 -134L304 -134L304 52C220 74 170 44 90 78C20 106 -60 96 -120 72C-180 50 -240 84 -304 60Z'; p.fill(d, '#2f6f9c', { dy: 20 }); p.fill(d, { from: [0, -130], to: [0, 100], stops: [[0, '#9fcbe8'], [0.6, '#e6f5ff'], [1, '#ffffff']] }); p.line('M304 52C220 74 170 44 90 78C20 106 -60 96 -120 72C-180 50 -240 84 -304 60', '#ffffff', 6); for (const [x, y, s] of [[-150, -28, 1], [60, -40, 1.3], [200, -24, 0.9]]) p.at(x, y, 0, s, s, () => { const d = 'M-44 22C-46 -30 46 -30 44 22Z'; lump(p, d, '#e9f6ff', 0, 0, 44, { rim: 0 }); for (const yy of [-2, 10]) p.line(`M-40 ${yy}L40 ${yy}`, '#8fc0de', 2, { a: 0.7 }); p.fill('M-13 22C-13 0 13 0 13 22Z', C.glow); p.fill('M-30 40L30 40L14 22L-14 22Z', C.glow, { a: 0.35, blur: 6 }); }); });

// ───────── Small things ─────────
const BUTTON = (p: Pic): void => { p.fill(oval(0, 3, 32), '#06122c', { a: 0.4, blur: 5 }); lump(p, oval(0, 0, 30), '#dff1fb', 0, 0, 30, { rim: 0 }); };
add('b-pause', 74, 74, (p) => { BUTTON(p); p.fill(box(-8, 0, 8, 24, 3), C.ink); p.fill(box(8, 0, 8, 24, 3), C.ink); });
add('b-back', 74, 74, (p) => { BUTTON(p); p.line('M7 -12L-7 0L7 12', C.ink, 6.5); });
add('bubble', 190, 96, (p) => { const d = 'M-66 -40L66 -40Q86 -40 86 -20L86 6Q86 26 66 26L16 26L0 44L-14 26L-66 26Q-86 26 -86 6L-86 -20Q-86 -40 -66 -40Z'; p.fill(d, '#06122c', { a: 0.4, blur: 6, dy: 4 }); p.fill(d, { from: [0, -40], to: [0, 30], stops: [[0, '#ffffff'], [1, '#d9ecfa']] }); });
add('raft', 280, 90, (p) => { p.fill(blob([[-130, 6], [-80, -20], [20, -26], [110, -14], [132, 8], [90, 32], [-40, 38], [-116, 26]]), '#2f6f9c', { dy: 9 }); p.fill(blob([[-130, 6], [-80, -20], [20, -26], [110, -14], [132, 8], [90, 32], [-40, 38], [-116, 26]]), { from: [0, -26], to: [0, 38], stops: [[0, '#f4fcff'], [1, '#a8d6ee']] }, { rim: 0.12, reach: 6 }); p.line(blob([[-126, 6], [-78, -17], [20, -23], [107, -12], [128, 8], [88, 28], [-40, 34], [-112, 23]]), '#ffffff', 3, { a: 0.7 }); });
add('bag', 56, 56, (p) => { lump(p, box(0, 6, 42, 32, 8), '#a9603f', 0, 6, 24); p.line('M-9 -9C-9 -20 9 -20 9 -9', '#5a2f28', 4); p.fill(box(-11, 6, 5, 32), '#f0d79a'); p.fill(box(11, 6, 5, 32), '#f0d79a'); });
add('print', 80, 80, (p) => { for (const s of [-1, 1]) p.at(s * 14, 0, s * 8, 1, 1, () => { p.fill(oval(0, 8, 9, 11), '#2f6f9c', { a: 0.75 }); for (const x of [-8, 0, 8]) p.line(`M${x * 0.5} 0L${x} -14`, '#2f6f9c', 6, { a: 0.75 }); }); });
add('shadow', 80, 80, (p) => { p.fill(blob([[0, -34], [17, -22], [25, 14], [14, 33], [-14, 33], [-25, 14], [-17, -22]]), '#123a66', { a: 0.6 }); p.line(box(0, 0, 76, 76, 12), '#123a66', 3, { a: 0.55 }); });
add('cut', 520, 18, (p) => { p.line('M-256 0L256 0', C.glow, 10, { a: 0.5, blur: 4 }); p.line('M-256 0L256 0', '#fff8df', 3.6); });
add('shard', 44, 44, (p) => { const d = 'M-14 8L-4 -16L15 -4L8 15Z'; p.fill(d, '#dff5ff'); p.fill('M-14 8L-4 -16L2 2Z', '#ffffff'); p.fill('M8 15L15 -4L2 2Z', '#8fc7e6'); });
add('spot', 100, 80, (p) => p.fill(oval(0, 0, 49, 39), '#2f6f9c', { a: 0.42 })); add('dot', 40, 32, (p) => { p.fill(oval(0, 0, 15, 11), '#2d5688'); p.line(oval(0, 0, 15, 11), '#6fa6cf', 2.4); }); add('dot-on', 40, 32, (p) => { p.fill(oval(0, 2, 16, 12), '#4f9fd0'); p.fill(oval(0, -1, 16, 11), '#f4fcff'); }); add('plate', 520, 50, (p) => { p.fill(box(0, 0, 516, 44, 22), '#0c1f48', { a: 0.72 }); p.line('M-216 0L216 0', '#3f78ac', 3, { a: 0.8 }); });
add('ring', 160, 80, (p) => p.line(oval(0, 0, 74, 34), '#dff5ff', 4, { a: 0.6 }));
add('hand', 84, 96, (p) => { const d = 'M-10 -40C-10 -48 4 -48 4 -40L5 -10C9 -14 17 -12 17 -5C22 -7 28 -3 27 3C32 3 34 8 33 14L29 32C26 40 20 43 10 43L-2 43C-10 43 -14 38 -19 30L-31 12C-35 4 -26 -2 -20 4L-10 14Z'; p.fill(d, '#06122c', { a: 0.45, blur: 5, dy: 4 }); lump(p, d, '#ffe4c8', 0, 4, 40, { rim: 0 }); });
const fish = (p: Pic, c: string): void => { lump(p, 'M20 0L38 -14L34 0L38 14Z', mix(c, '#0e1a3c', 0.15), 32, 0, 14, { rim: 0 }); lump(p, blob([[-34, 0], [-14, -14], [12, -10], [24, 0], [12, 10], [-14, 14]]), c, -4, 0, 26); p.line('M-15 -9Q-9 0 -15 9', mix(c, '#0e1a3c', 0.4), 2); p.fill(oval(-23, -2, 2.8), '#14182c'); };
add('fish', 86, 50, (p) => fish(p, '#6fc8e8')); add('coin', 86, 50, (p) => { fish(p, '#f0b45a'); for (const x of [-4, 5, 13]) p.line(`M${x} -8L${x} 8`, '#a9652a', 2.6, { a: 0.6 }); });
add('star', 60, 60, (p) => { let d = ''; for (let i = 0; i < 10; i++) { const a = ((i * 36 - 90) * Math.PI) / 180, r = i % 2 ? 11 : 25; d += `${i ? 'L' : 'M'}${Math.cos(a) * r} ${Math.sin(a) * r}`; } p.line(d + 'Z', C.glow, 9, { a: 0.4, blur: 5 }); lump(p, d + 'Z', C.glow, 0, 0, 24, { rim: 0 }); p.line(d + 'Z', '#fff2c0', 2.4); });
add('floe', 104, 84, (p) => { const o = blob([[-44, 2], [-24, -26], [16, -30], [44, -8], [34, 18], [-10, 26], [-38, 18]]); p.fill(o, '#2f6f9c', { dy: 9 }); p.fill(o, { from: [0, -30], to: [0, 26], stops: [[0, '#ffffff'], [1, '#a8d6ee']] }, { rim: 0.12, reach: 5 }); });
add('floe-off', 104, 84, (p) => { const o = blob([[-44, 2], [-24, -26], [16, -30], [44, -8], [34, 18], [-10, 26], [-38, 18]]); p.fill(o, '#5f9fc4', { a: 0.35 }); p.line(o, '#a8d6ee', 2.4, { a: 0.5 }); });
add('floe-now', 124, 104, (p) => { const o = blob([[-50, 2], [-27, -30], [18, -34], [50, -9], [38, 20], [-11, 29], [-43, 20]]); p.fill(o, C.glow, { a: 0.7, blur: 10 }); p.fill(o, '#c98a2f', { dy: 9 }); p.fill(o, { from: [0, -34], to: [0, 29], stops: [[0, '#fffbe6'], [1, '#ffd98a']] }, { rim: 0.12, reach: 5 }); });
const mat = (p: Pic, n: number): void => { for (let k = 0; k < n; k++) p.at(0, 12 - k * 16, 0, 1, 1, () => { const d = 'M-40 8L-24 -16L40 -16L26 8Z'; p.fill(d, '#06122c', { a: 0.3, blur: 4, dy: 5 }); p.fill(d, '#e2b85c'); p.within(d, () => { for (let i = -8; i < 9; i++) p.line(`M${i * 7 - 8} 10L${i * 7 + 10} -18`, '#a97a2c', 2, { a: 0.7 }); for (const y of [-10, 2]) p.line(`M-44 ${y}L44 ${y}`, C.coral, 3); }); }); };
add('mat', 92, 80, (p) => mat(p, 1)); add('mat2', 92, 80, (p) => mat(p, 3));
add('step', 92, 80, (p) => p.at(0, 0, 0, 0.85, 0.85, () => { p.fill(oval(0, 0, 44), '#a8d6ee'); list.shadow.draw(p); })); add('steps', 92, 80, (p) => { p.fill(oval(0, 0, 38), '#a8d6ee'); for (const [x, y] of [[-14, -13], [14, -13], [-14, 15], [14, 15]] as P2[]) p.at(x, y, 0, 0.36, 0.36, () => list.shadow.draw(p)); });
add('squeeze', 92, 80, (p) => { p.at(-15, 4, 5, 0.52, 0.52, () => bird(p, BIRDS.rock, true)); p.at(15, 4, -5, 0.52, 0.52, () => bird(p, BIRDS.blue, true)); }); add('squeeze2', 92, 80, (p) => { p.at(-22, 2, 7, 0.48, 0.48, () => bird(p, BIRDS.emperor, true)); p.at(22, 4, -7, 0.48, 0.48, () => bird(p, BIRDS.choir, true)); p.at(0, 8, 0, 0.48, 0.48, () => bird(p, BIRDS.blue, true)); });
/** A piece of ice as a flat picture, filling about `r` from the middle. */
function chip(p: Pic, poly: Poly, r: number, c = '#dff5ff'): void { const m = middle(poly), q = moved(poly, -m[0], -m[1]), far = Math.max(...q.map(([x, y]) => Math.hypot(x, y))), s = scaled(q, r / far), d = s.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(2)} ${(-y).toFixed(2)}`).join('') + 'Z'; p.fill(d, '#2f6f9c', { dy: r * 0.14 }); p.fill(d, { from: [0, -r], to: [0, r], stops: [[0, '#ffffff'], [0.4, c], [1, mix(c, '#4f9fd0', 0.45)]] }, { rim: 0.1, reach: 3 }); p.line(d, '#ffffff', Math.max(1.4, r * 0.05), { a: 0.8 }); }
/** Makes a picture of a cut piece for the result and the album. */
export function chipPicture(ctx: Ctx, name: string, poly: Poly, c?: string): void { const p = new Pic(80, 80, 2); chip(p, poly, 33, c); paint(ctx).write(name, p.bytes(), { width: 80, height: 80 }); }
add('cover', 836, 470.5, (p) => {
  p.fill(box(0, 0, 840, 474), { from: [0, -236], to: [0, 236], stops: [[0, '#0d1a44'], [0.4, '#1c4f82'], [1, '#0e2a50']] }); lights(p, 840, -230, 0.55, 3); for (let i = 0; i < 40; i++) { const x = (noise(i * 3.1, 1) - 0.5) * 1000, y = (noise(i * 1.7, 8) - 0.3) * 460, l = 20 + noise(i, 4) * 40; p.line(curve([[x - l, y], [x, y - 4], [x + l, y]]), '#a9eef0', 2.4, { a: 0.22, thin: 0.45 }); }
  const all = scaled(floe(40, 5), 52), q: Cut = { nx: 0.93, ny: 0.36, c: 40 }, one = part(all, q, -1), two = part(all, q, 1), at = (poly: Poly, x: number, y: number, c: string): void => { const d = moved(poly, x, y).map(([a, b], i) => `${i ? 'L' : 'M'}${a} ${b * 0.8}`).join('') + 'Z'; p.fill(d, '#0a1c3e', { a: 0.4, blur: 12, dy: 30 }); p.fill(d, '#3f86b4', { dy: 24 }); p.fill(d, { from: [-200, -150], to: [200, 170], stops: [[0, '#ffffff'], [1, c]] }, { rim: 0.1, reach: 10 }); p.line(d, '#ffffff', 4, { a: 0.8 }); };
  at(one, -60, 40, '#a8d6ee'); at(two, 22, 66, '#ffe0a0');
  const put = (n: string, x: number, y: number, s: number, t = 0): void => { p.at(x, y, t, s, s, () => list[n].draw(p)); };
  put('hero', -170, -18, 1.9); put('rock-glad', 122, -52, 1.05, -4); put('rock-glad', 200, -40, 1.05, 5); put('rock-glad', 110, 60, 1.05, 3); put('rock', 196, 66, 1.05, 14); put('bear', -350, -128, 0.86); put('walrus', 356, -140, 0.86);
});

export const PICTURE_NAMES = Object.keys(list);
export function drawing(name: string): Pic { const l = list[name], p = new Pic(l.width, l.height, l.k); l.draw(p); return p; }
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });
const made = new Set<string>();
/** Makes sure that these pictures exist; draws the ones that no painter has made. */
export function need(ctx: Ctx, names: string[]): void {
  const tool = paint(ctx);
  for (const n of names) if (!PICTURES[n] && !made.has(n)) { tool.write(n, drawing(n).bytes(), sizeOf(n)); made.add(n); }
}

// ───────── The ice ─────────
const CELLS = 236, SIDE = 520, STEP = SIDE / CELLS, THICK = 15;
/** One piece of ice on the water, painted from its outline. y goes up here, as in the game. */
export class Floe {
  readonly p: Pixels; private near = new Float32Array(CELLS * CELLS); private solid = new Uint8Array(CELLS * CELLS); private grain = new Float32Array(CELLS * CELLS);
  constructor(ctx: Ctx, layer: number) { this.p = pixels(ctx, { x: 0, y: 0, width: SIDE, height: SIDE, cols: CELLS, rows: CELLS, layer, smooth: true }); for (let i = 0; i < CELLS * CELLS; i++) this.grain[i] = cloud((i % CELLS) * 0.045, Math.floor(i / CELLS) * 0.045) - 0.5; }
  /** Takes the outline; `at` is what stands in the middle of the picture, `u` pixels a unit. */
  shape(poly: Poly, at: [number, number], u: number): void {
    const { near, solid } = this; near.fill(99); solid.fill(0); const n = poly.length, q = poly.map(([x, y]) => [((x - at[0]) * u) / STEP + CELLS / 2, (-(y - at[1]) * u) / STEP + CELLS / 2]);
    for (let r = 0; r < CELLS; r++) { const y = r + 0.5, xs: number[] = []; for (let i = 0; i < n; i++) { const a = q[i], b = q[(i + 1) % n]; if (a[1] > y !== b[1] > y) xs.push(((b[0] - a[0]) * (y - a[1])) / (b[1] - a[1]) + a[0]); } xs.sort((a, b) => a - b); for (let i = 0; i + 1 < xs.length; i += 2) for (let c = Math.max(0, Math.ceil(xs[i] - 0.5)); c <= Math.min(CELLS - 1, xs[i + 1] - 0.5); c++) solid[r * CELLS + c] = 1; }
    const R = 9; for (let i = 0; i < n; i++) { const a = q[i], b = q[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], l = dx * dx + dy * dy || 1; if (l < 1e-6) continue; for (let r = Math.max(0, Math.floor(Math.min(a[1], b[1]) - R)); r <= Math.min(CELLS - 1, Math.max(a[1], b[1]) + R); r++) for (let c = Math.max(0, Math.floor(Math.min(a[0], b[0]) - R)); c <= Math.min(CELLS - 1, Math.max(a[0], b[0]) + R); c++) { const px = c + 0.5 - a[0], py = r + 0.5 - a[1], t = Math.max(0, Math.min(1, (px * dx + py * dy) / l)), d = Math.hypot(px - dx * t, py - dy * t), o = r * CELLS + c; if (d < near[o]) near[o] = d; } }
    this.at = at; this.u = u;
  }
  private at: [number, number] = [0, 0]; private u = 1;
  /** Paints it; the part of `cut` on `side` glows. `warm` 0 to 1 lights the whole piece. */
  paint(cut: Cut | null = null, side: 1 | -1 = 1, crack: Cut | null = null, warm = 0): void {
    const { near, solid, grain } = this, { data } = this.p, T = Math.round(THICK / STEP), k = STEP / this.u;
    for (let r = 0; r < CELLS; r++) for (let c = 0; c < CELLS; c++) {
      const o = r * CELLS + c, i = o * 4, d = near[o], s = solid[o]; let a = s ? 1 : Math.max(0, 1 - d), R = 0, G = 0, B = 0;
      if (a < 1) { let w = 0; for (let t = 1; t <= T && w < 1; t++) { const q = o - t * CELLS; if (q < 0) break; w = Math.max(w, solid[q] ? 1 : Math.max(0, 1 - near[q])); } if (w > 0) { const f = r / CELLS; R = 47 + f * 14; G = 116 + f * 20; B = 168 + f * 14; if (a > 0) { R += (240 - R) * a; G += (250 - G) * a; B += (255 - B) * a; } a = Math.max(a, w); data[i] = R; data[i + 1] = G; data[i + 2] = B; data[i + 3] = a * 255; continue; } }
      if (a <= 0) { data[i + 3] = 0; continue; }
      const f = (r + c * 0.4) / (CELLS * 1.4), g = grain[o] * 26, e = d < 1.6 ? 1 : d < 7 ? 0.34 * (1 - (d - 1.6) / 5.4) : 0; R = 226 - f * 58 + g; G = 246 - f * 34 + g * 0.8; B = 255 - f * 8 + g * 0.4; R += (255 - R) * e; G += (255 - G) * e; B += (255 - B) * e;
      const x = (c + 0.5 - CELLS / 2) * k + this.at[0], y = -(r + 0.5 - CELLS / 2) * k + this.at[1];
      let glow = warm; if (cut) { const v = (x * cut.nx + y * cut.ny - cut.c) * side; if (v > 0) glow = 0.75; else { R *= 0.86; G *= 0.9; B *= 0.95; } }
      if (glow) { R += (255 - R) * glow; G += (226 - G) * glow * 0.8; B += (142 - B) * glow * 0.72; }
      if (crack) { const v = Math.abs(x * crack.nx + y * crack.ny - crack.c + (noise(x * 2.4 + 9, y * 2.4 + 5) - 0.5) * 0.24) * this.u; if (v < 3.2) { const m = v < 1.8 ? 0.75 : 0.3; R += (58 - R) * m; G += (120 - G) * m; B += (170 - B) * m; } }
      data[i] = Math.max(0, Math.min(255, R)); data[i + 1] = Math.max(0, Math.min(255, G)); data[i + 2] = Math.max(0, Math.min(255, B)); data[i + 3] = a * 255;
    }
    this.p.paint();
  }
}
export const FOLK: Record<Kind, { name: string; units: number }[]> = {
  emperor: [{ name: 'emperor', units: 1.25 }, { name: 'emperor', units: 1.25 }, { name: 'egg', units: 0.5 }], rock: Array.from({ length: 4 }, () => ({ name: 'rock', units: 1 })), blue: Array.from({ length: 5 }, () => ({ name: 'blue', units: 1 })), choir: Array.from({ length: 6 }, () => ({ name: 'choir', units: 1 })),
  seal: [{ name: 'seal', units: 5 }, { name: 'pup', units: 2 }], walrus: [{ name: 'walrus', units: 8 }], bear: [{ name: 'bear', units: 9 }],
};
