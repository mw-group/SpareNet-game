// Every picture of the game: one name, one function. A file listed in FILES wins over the drawing of the same name,
// so finished pictures go into assets/ and into FILES, and nothing else has to change.
// Style: a paper theatre at night. Few big sheets in orange, plum and teal on deep blue; the player's beans are the brightest things.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { cut, dot, glow, line, mix, oval, type Pen, poly, rnd, slab, soft, sow, star, strip, TAU } from './cut';

/** Finished pictures: name to file. */
export const FILES: Record<string, string> = {};
export const PAL = { night: '#1c2447', deep: '#121735', cream: '#fff1d6', orange: '#f0803a', plum: '#b23a5e', teal: '#2f9c95', gold: '#ffc94d', red: '#ff5b3d', ink: '#1b1f3f', paper: '#f4dfb8', leaf: '#5fa65a' };
declare const document: { createElement(tag: 'canvas'): { width: number; height: number; getContext(kind: '2d', o?: unknown): Pen & { getImageData(x: number, y: number, w: number, h: number): { data: Uint8ClampedArray } } } };
type Draw = (c: Pen, w: number, h: number) => void;
export interface Picture { w: number; h: number; draw: Draw; scale?: number }

// ───────── The sky ─────────

const SKIES = [['#141a3d', '#22305f', '#2c3f78', '#3a5490'], ['#22143c', '#3b2258', '#54306f', '#704183'], ['#0c2438', '#123c50', '#1b5566', '#29707a']];
const sky = (k: number): Draw => (c, w, h) => {
  const s = SKIES[k], g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, s[0]); g.addColorStop(1, s[1]); c.fillStyle = g; c.fillRect(0, 0, w, h);
  // Sheets like clouds, one behind the other, stand in from the edges; the middle stays empty.
  const bank = (side: number, y: number, deep: number, color: string, n: number): void => { const p = [side < 0 ? -40 : w + 40, y - 40]; for (let i = 0; i <= n; i++) p.push(side < 0 ? deep * (0.45 + 0.55 * Math.abs(Math.sin(i * 1.9 + y))) : w - deep * (0.45 + 0.55 * Math.abs(Math.sin(i * 1.9 + y))), y + i * 62); p.push(side < 0 ? -40 : w + 40, y + n * 62 + 40); cut(c, soft(...p), color, { lift: 12, rim: 0.12, tone: 0.06, grain: 0.35 }); };
  bank(-1, -30, 210, s[1], 5); bank(1, 40, 240, s[1], 4); bank(1, -60, 150, s[2], 3); bank(-1, -80, 120, s[2], 3);
  bank(-1, 900, 230, s[1], 6); bank(1, 860, 260, s[1], 7);
  cut(c, soft(-60, 1130, 90, 1060, 220, 1110, 380, 1050, 520, 1108, 640, 1050, 780, 1100, 790, 1340, -60, 1340), s[2], { lift: 16, rim: 0.14, tone: 0.07, grain: 0.3 });
  cut(c, soft(-60, 1220, 120, 1160, 300, 1212, 470, 1160, 640, 1206, 790, 1160, 790, 1340, -60, 1340), s[3], { lift: 16, rim: 0.14, tone: 0.08, grain: 0.3 });
  for (let i = 0; i < 46; i++) { const x = rnd() * w, y = rnd() * h * 0.82, r = 2 + rnd() * 3; if (Math.hypot(x - 360, y - 560) < 340) { c.globalAlpha = 0.25; dot(c, x, y, r * 0.4, '#cfe0ff'); c.globalAlpha = 1; } else if (i % 4) { c.globalAlpha = 0.6; dot(c, x, y, r * 0.5, '#e6efff'); c.globalAlpha = 1; } else cut(c, star(x, y, r * 2.4, 0.42, 4), '#dfe8ff', { lift: 2, grain: 0 }); }
};
const crescent: Draw = (c) => { glow(c, 60, 60, 60, '#ffe6a8', '66'); cut(c, [...oval(60, 60, 40, 40, 0, 0.9, 5.4), ...oval(74, 54, 33, 33, 0, 1, 5.3).reverse()], '#ffdf94', { lift: 5 }); };

// ───────── Fruit ─────────

/** Peel, dark patches of the peel, flesh, seeds; `kind` is what the flesh looks like when it shows. */
const FRUIT: [string, string, string, string, 'wedge' | 'stone' | 'seeds' | 'nut' | 'star'][] = [
  ['#f0803a', '#d9622a', '#ffb765', '#fff0cf', 'wedge'], ['#7fae4e', '#5f8f3c', '#dbe6a0', '#8a6a3a', 'stone'], ['#d8433f', '#b02e38', '#ffb9a0', '#7a3a2c', 'seeds'], ['#e9b63d', '#cf9328', '#ffe7a0', '#fff6dc', 'wedge'],
  ['#9a5a34', '#7a4226', '#f2d6a2', '#d8a868', 'nut'], ['#c8354f', '#9f2442', '#ff8f8a', '#8d1230', 'seeds'], ['#7b4aa0', '#5e3484', '#c9e0a0', '#6d7f3a', 'stone'], ['#a8cbd8', '#86adc0', '#f2fbff', '#5b7f96', 'star'],
  ['#8b6a45', '#6c4f32', '#e8cf9e', '#a67c48', 'nut'], ['#f5a52c', '#dc8420', '#ffd98a', '#fff3cf', 'wedge'], ['#4a3a78', '#33285c', '#b06ab0', '#2a1c4c', 'seeds'], ['#ee6d3c', '#cf4f2c', '#ffb27a', '#7d3522', 'star'],
];
const RR = 223;
/** The whole fruit: a big disc of peel with a few broad patches, a leaf on a stalk. The stalk is on top. */
const fruit = (n: number): Draw => (c, w) => {
  const m = w / 2, [peel, dark] = FRUIT[n]; cut(c, oval(m, m, RR), peel, { lift: 0, tone: 0.1, grain: 0.5, rim: 0.22 });
  c.save(); c.beginPath(); c.arc(m, m, RR - 5, 0, TAU); c.clip();
  // Patches follow the round of the fruit, near the rim, so that the middle stays calm.
  for (let i = 0; i < 9; i++) { const a = (i * TAU) / 9 + rnd() * 0.4, r = 96 + rnd() * 60, x = m + Math.cos(a) * r, y = m + Math.sin(a) * r; cut(c, oval(x, y, 24 + rnd() * 26, 12 + rnd() * 9, a + Math.PI / 2), i % 3 ? dark : mix(peel, 0.2), { lift: 1.5, rim: 0.12, grain: 0.4 }); }
  cut(c, oval(m, m, 58), dark, { lift: 2, rim: 0.15 }); cut(c, star(m, m, 46, 0.5, 5 + (n % 3)), mix(PAL.leaf, n % 2 ? 0 : 0.15), { lift: 3 }); dot(c, m, m, 7, mix(dark, -0.3));
  c.restore();
};
const flesh = (n: number): Draw => (c, w) => {
  const m = w / 2, [, dark, meat, seedy, kind] = FRUIT[n], r = RR - 13; cut(c, oval(m, m, r), mix(meat, -0.12), { lift: 0, grain: 0.5, rim: 0.1 }); cut(c, oval(m, m, r - 9), meat, { lift: 0, grain: 0.5, rim: 0.2 });
  if (kind === 'wedge') for (let i = 0; i < 9; i++) { const a = (i * TAU) / 9, x = m + Math.cos(a) * 118, y = m + Math.sin(a) * 118; cut(c, soft(...[[-78, 0], [40, -42], [82, 0], [40, 42]].flatMap(([u, v]) => [x + u * Math.cos(a) - v * Math.sin(a), y + u * Math.sin(a) + v * Math.cos(a)])), mix(meat, -0.13), { lift: 1.5, rim: 0.25 }); }
  if (kind === 'stone' || kind === 'nut') { cut(c, oval(m, m, kind === 'nut' ? 128 : 74, kind === 'nut' ? 140 : 96, 0.3), seedy, { lift: 3 }); for (let i = -2; i <= 2; i++) line(c, 3, mix(seedy, -0.3), m + i * 22 - 12, m - 62, m + i * 30, m, m + i * 22 + 12, m + 62); }
  if (kind === 'seeds') for (let i = 0; i < 26; i++) { const a = i * 2.4, q = 34 + i * 6; cut(c, oval(m + Math.cos(a) * q, m + Math.sin(a) * q, 12, 8, a), seedy, { lift: 2 }); }
  if (kind === 'star') { cut(c, star(m, m, 150, 0.42, 5), mix(meat, -0.16), { lift: 1.5 }); for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + (i * TAU) / 5; cut(c, oval(m + Math.cos(a) * 72, m + Math.sin(a) * 72, 20, 9, a), seedy, { lift: 2 }); } }
  line(c, 2, dark + '55', m - r + 14, m, m - r + 15, m);
};

// ───────── Xiaoman ─────────

/** Coats: cloth, lining. One more for every six badges. */
export const COATS = [['#ffc94d', '#e0922c'], ['#ff7a5c', '#c94a3c'], ['#69c2b4', '#34887f'], ['#e886b0', '#b44f82'], ['#c9d7ff', '#8093cf'], ['#fff1d6', '#e5432f']];
type Pose = 'stand' | 'walk0' | 'walk1' | 'jump' | 'hurt' | 'glad';
export const POSES: Pose[] = ['stand', 'walk0', 'walk1', 'jump', 'hurt', 'glad'];
/** Small, ten years old, in a coat much too large, with a bean gun like a watering can. Looks to the right; the feet at the lower edge. */
const xiaoman = (coat: number, pose: Pose): Draw => (c) => {
  const [cloth, under] = COATS[coat], skin = '#f7c9a0', hair = '#3b2740', up = pose === 'jump' ? -4 : 0;
  c.save(); c.translate(0, up);
  const foot = (x: number, y: number, a: number): void => { cut(c, strip(12, 11, x, 86, x + a * 0.4, y - 6), '#4a5aa0', { lift: 2 }); cut(c, oval(x + a * 0.5 + 3, y - 4, 10, 6), PAL.red, { lift: 2 }); };
  const f: Record<Pose, [number, number, number, number, number, number]> = { stand: [40, 118, 0, 58, 118, 0], walk0: [40, 116, -14, 58, 118, 12], walk1: [42, 118, 12, 56, 115, -14], jump: [38, 104, -16, 60, 108, 6], hurt: [36, 112, -18, 62, 112, 18], glad: [40, 118, 0, 58, 118, 0] }; const q = f[pose];
  foot(q[0], q[1], q[2]); foot(q[3], q[4], q[5]);
  // The coat swings behind when walking and opens when jumping.
  const s = pose === 'walk0' ? 4 : pose === 'walk1' ? -3 : pose === 'jump' ? 9 : 0;
  cut(c, soft(36, 52, 60, 52, 72 + s * 0.3, 80, 76 + s * 0.5, 100, 48, 104, 20 - s, 100 - s * 0.7, 26 - s * 0.6, 76), under, { lift: 4 }); cut(c, soft(36, 50, 58, 50, 68, 76, 68, 96, 46, 99, 24 - s, 95 - s * 0.7, 28 - s * 0.6, 74), cloth, { lift: 2 });
  dot(c, 57, 70, 2.8, mix(under, -0.3)); dot(c, 59, 83, 2.8, mix(under, -0.3));
  // Head.
  cut(c, oval(46, 32, 25, 24), hair, { lift: 4 }); cut(c, soft(33, 24, 46, 16, 64, 22, 69, 34, 64, 46, 50, 51, 36, 45), skin, { lift: 1.5 }); cut(c, soft(26, 32, 28, 14, 46, 6, 64, 12, 70, 24, 58, 21, 48, 26, 40, 24, 36, 36), hair, { lift: 2 });
  cut(c, oval(24, 38, 9, 13, 0.5), hair, { lift: 3 }); cut(c, poly(30, 26, 22, 20, 20, 30), PAL.red, { lift: 1.5 });
  if (pose === 'hurt') { for (const x of [51, 64]) { line(c, 2.6, PAL.ink, x - 4, 30, x + 3, 36); line(c, 2.6, PAL.ink, x + 3, 30, x - 4, 36); } line(c, 2.6, PAL.ink, 54, 44, 58, 41, 62, 44); }
  else if (pose === 'glad') { for (const x of [52, 64]) line(c, 2.8, PAL.ink, x - 4, 34, x, 30, x + 4, 34); cut(c, oval(58, 42, 6, 4.5), '#b8353f', { lift: 0 }); }
  else { dot(c, 53, 33, 3.4, PAL.ink); dot(c, 64, 33, 3.2, PAL.ink); dot(c, 54.2, 31.8, 1.2, '#ffffff'); dot(c, 65, 31.8, 1.1, '#ffffff'); if (pose === 'jump') dot(c, 60, 43, 3, '#b8353f'); else line(c, 2.4, PAL.ink, 57, 42, 62, 42); }
  c.globalAlpha = 0.35; dot(c, 48, 41, 4, '#ff6d5c'); c.globalAlpha = 1;
  // The gun.
  if (pose === 'glad') { cut(c, strip(13, 11, 62, 62, 78, 46, 82, 30), cloth, { lift: 3 }); dot(c, 82, 28, 6.5, skin); }
  else { cut(c, soft(66, 60, 88, 60, 92, 68, 88, 77, 66, 77, 62, 68), PAL.teal, { lift: 3 }); cut(c, poly(88, 62, 106, 56, 106, 80, 88, 74), mix(PAL.teal, -0.2), { lift: 2 }); cut(c, oval(106, 68, 5, 13), '#8fe0d2', { lift: 1 }); cut(c, strip(13, 11, 44, 62, 60, 72, 72, 71), cloth, { lift: 3 }); dot(c, 73, 71, 6, skin); }
  c.restore();
};

// ───────── Bugs. All look to the right, feet at the lower edge. ─────────

const eye = (c: Pen, x: number, y: number, r: number, mad = true): void => { cut(c, oval(x, y, r), PAL.cream, { lift: 1.5, grain: 0 }); dot(c, x + r * 0.3, y + r * 0.1, r * 0.5, PAL.ink); if (mad) line(c, r * 0.45, PAL.ink, x - r * 0.9, y - r * 1.15, x + r, y - r * 0.6); };
const feet = (c: Pen, xs: number[], y: number, f: number, color: string): void => xs.forEach((x, i) => { const s = (i + f) % 2 ? 5 : -5; cut(c, strip(7, 5, x, y - 12, x + s * 0.4, y - 5, x + s, y - 1), color, { lift: 1.5 }); });
const fuzz = (f: number): Draw => (c) => { feet(c, [22, 34, 46], 58, f, '#4b2a55'); const p: number[] = []; for (let i = 0; i < 22; i++) { const a = (i * TAU) / 22, r = i % 2 ? 19 : 26; p.push(34 + Math.cos(a) * r * 1.08, 30 + Math.sin(a) * r); } cut(c, poly(...p), '#9a62b8', { lift: 4 }); cut(c, oval(34, 32, 18, 16), '#b883d2', { lift: 1.5 }); eye(c, 32, 26, 6); eye(c, 46, 26, 6); cut(c, poly(36, 38, 50, 38, 47, 45, 44, 39, 41, 45), PAL.cream, { lift: 1, grain: 0 }); };
const shield = (f: number): Draw => (c) => { feet(c, [20, 32, 44], 62, f, '#23404a'); cut(c, soft(10, 40, 18, 20, 38, 16, 54, 30, 54, 54, 14, 56), '#e58aa2', { lift: 4 }); cut(c, oval(24, 38, 9), '#f7b3c4', { lift: 1 }); eye(c, 40, 26, 5.5); cut(c, soft(54, 6, 74, 12, 80, 34, 74, 56, 54, 62, 48, 34), '#4f7f8c', { lift: 5 }); cut(c, soft(57, 14, 69, 19, 73, 34, 69, 50, 57, 54, 54, 34), '#7fb3bd', { lift: 1.5 }); cut(c, star(63, 34, 9, 0.5, 6), PAL.gold, { lift: 1.5 }); };
const flea = (f: number): Draw => (c) => { const y = f ? 0 : 6; cut(c, strip(6, 5, 24, 40 + y, f ? 10 : 6, f ? 52 : 40, f ? 4 : 14, f ? 64 : 62), '#2c5b40', { lift: 1.5 }); cut(c, strip(6, 5, 34, 42 + y, f ? 24 : 48, f ? 56 : 44, f ? 20 : 40, f ? 68 : 62), '#2c5b40', { lift: 1.5 }); cut(c, soft(10, 32 + y, 22, 14 + y, 42, 16 + y, 52, 30 + y, 40, 44 + y, 20, 44 + y), '#63b36a', { lift: 4 }); line(c, 3, '#3d8049', 24, 18 + y, 27, 42 + y); line(c, 3, '#3d8049', 33, 17 + y, 35, 43 + y); eye(c, 44, 24 + y, 7, false); line(c, 2.6, '#2c5b40', 42, 15 + y, 48, 4 + y, 54, 5 + y); };
const drill = (f: number): Draw => (c) => { if (f) { cut(c, soft(4, 62, 14, 48, 32, 42, 52, 48, 62, 62), '#6a4030', { lift: 3 }); cut(c, poly(26, 48, 33, 34, 40, 48), '#c9d0dc', { lift: 1.5 }); line(c, 2, '#7c879c', 28, 46, 38, 44); return; } cut(c, soft(14, 62, 10, 40, 20, 26, 46, 26, 56, 40, 52, 62), '#c98a3e', { lift: 4 }); for (const y of [42, 52]) line(c, 3, '#94602a', 14, y, 52, y); cut(c, poly(18, 28, 33, 2, 48, 28), '#c9d0dc', { lift: 3 }); line(c, 2.6, '#7c879c', 23, 22, 42, 18); line(c, 2.6, '#7c879c', 27, 13, 38, 11); eye(c, 30, 36, 5.5); eye(c, 43, 36, 5.5); cut(c, soft(2, 64, 12, 56, 54, 56, 64, 64), '#6a4030', { lift: 2 }); };
const lamp = (f: number): Draw => (c) => { glow(c, 40, 40, 40, '#ffe08a', '66'); for (const s of [-1, 1]) cut(c, oval(40 + s * 22, f ? 20 : 27, 17, 8, s * (f ? 0.7 : 0.1)), '#bcd9f4', { lift: 2 }); cut(c, soft(26, 24, 40, 16, 54, 24, 58, 42, 48, 58, 32, 58, 22, 42), '#ffb347', { lift: 4 }); cut(c, soft(32, 28, 40, 24, 48, 28, 50, 42, 40, 52, 30, 42), '#ffe9a6', { lift: 1 }); cut(c, slab(32, 56, 16, 9, 3), '#8c4a4a', { lift: 2 }); eye(c, 37, 38, 4.6, false); eye(c, 48, 38, 4.6, false); };
const clump = (f: number): Draw => (c) => { feet(c, [24, 38, 52, 66], 86, f, '#4b2a55'); const ball = (x: number, y: number, r: number, k: string): void => { const p: number[] = []; for (let i = 0; i < 20; i++) { const a = (i * TAU) / 20, q = i % 2 ? r * 0.76 : r; p.push(x + Math.cos(a) * q, y + Math.sin(a) * q); } cut(c, poly(...p), k, { lift: 4 }); }; ball(30, 54, 27, '#7d4f9c'); ball(60, 52, 27, '#9a62b8'); ball(46, 28, 24, '#b07bcc'); eye(c, 48, 24, 6); eye(c, 61, 25, 6); eye(c, 62, 52, 5); eye(c, 74, 52, 5); eye(c, 26, 52, 5); };
const sucker = (f: number): Draw => (c) => { feet(c, [22, 36, 50], 66, f, '#1f4d58'); cut(c, soft(8, 40, 14, 18, 36, 10, 56, 22, 58, 46, 40, 60, 16, 58), '#3f97a8', { lift: 4 }); cut(c, soft(14, 44, 22, 34, 44, 38, 50, 50, 36, 57, 18, 55), '#a5dbd8', { lift: 1 }); eye(c, 34, 24, 6.5, false); eye(c, 48, 25, 6.5, false); cut(c, strip(12, 17, 52, 38, 64, 36, 74, 28), '#3f97a8', { lift: 3 }); cut(c, oval(75, 27, 6, 11, 0.7), '#16323e', { lift: 1 }); };

/** The gnawer: a fat worm in three shells. The open shell shows a pink soft side with a target of rings. */
const gnaw = (f: number): Draw => (c) => { feet(c, [38, 58, 98, 118], 148, f, '#5d2a2a'); cut(c, soft(16, 110, 24, 60, 60, 34, 100, 34, 136, 60, 144, 110, 128, 140, 32, 140), '#e2694f', { lift: 6 }); cut(c, soft(34, 112, 48, 84, 80, 74, 112, 84, 126, 112, 110, 134, 50, 134), '#ffa27c', { lift: 1 }); eye(c, 64, 92, 11); eye(c, 98, 92, 11); cut(c, soft(52, 112, 80, 106, 108, 112, 100, 130, 80, 134, 60, 130), '#5d1c2c', { lift: 1 }); cut(c, poly(60, 111, 72, 109, 66, 122), PAL.cream, { lift: 1, grain: 0 }); cut(c, poly(88, 109, 100, 111, 94, 122), PAL.cream, { lift: 1, grain: 0 }); };
const shell = (open: boolean): Draw => (c) => { if (open) { cut(c, oval(38, 38, 30), '#ffb0b8', { lift: 3 }); cut(c, oval(38, 38, 20), '#ff7d8c', { lift: 1 }); cut(c, oval(38, 38, 10), PAL.cream, { lift: 1 }); } else { cut(c, soft(6, 44, 12, 18, 38, 6, 64, 18, 70, 44, 56, 66, 20, 66), '#7a3a3a', { lift: 5 }); for (const y of [24, 38, 52]) line(c, 4, '#5a2430', 16, y + 3, 38, y - 4, 60, y + 3); } };
const mirror = (f: number): Draw => (c) => { feet(c, [44, 64, 88, 108], 138, 0, '#3b3f66'); cut(c, soft(30, 100, 34, 50, 76, 22, 118, 50, 122, 100, 106, 130, 46, 130), '#6a6fb0', { lift: 6 }); cut(c, soft(48, 100, 52, 64, 76, 48, 100, 64, 104, 100, 90, 122, 62, 122), f ? '#ff9aa6' : '#8f95d6', { lift: 1.5 }); eye(c, 64, 78, 9, !f); eye(c, 90, 78, 9, !f); line(c, 4, PAL.ink, 66, 104, 76, f ? 98 : 102, 88, 104);
  for (const s of [-1, 1]) { const x = 76 + s * 60; if (!f) { cut(c, slab(x - 13, 34, 26, 96, 12), '#c9973a', { lift: 5 }); cut(c, slab(x - 7, 42, 14, 80, 7), '#d9f2ff', { lift: 1 }); line(c, 3, '#ffffff', x - 2, 56, x + 3, 74); } else { cut(c, poly(x - 13, 130, x + 13, 130, x + 13, 104, x + 4, 112, x - 4, 98, x - 13, 108), '#c9973a', { lift: 4 }); } } };
/** The moth, wings open or folded round the body. */
const moth = (f: number): Draw => (c) => { if (f) { cut(c, soft(58, 20, 92, 14, 122, 24, 128, 80, 90, 126, 54, 80), '#8a7bc8', { lift: 6 }); line(c, 4, '#5c4f9a', 90, 22, 90, 118); cut(c, oval(90, 30, 18, 15), '#efe3ff', { lift: 3 }); line(c, 3, PAL.ink, 80, 30, 86, 30); line(c, 3, PAL.ink, 94, 30, 100, 30); return; }
  for (const s of [-1, 1]) { const x = (v: number): number => 90 + s * v; cut(c, soft(x(8), 62, x(20), 20, x(58), 4, x(86), 26, x(80), 62, x(40), 74), '#b7a7ee', { lift: 6 }); cut(c, soft(x(8), 68, x(44), 72, x(66), 88, x(54), 118, x(26), 116), '#8a7bc8', { lift: 5 }); cut(c, oval(x(54), 38, 15, 13), '#fff0b8', { lift: 2 }); cut(c, oval(x(54), 38, 7, 6), '#4a3f86', { lift: 1 }); cut(c, oval(x(42), 94, 8, 8), '#fff0b8', { lift: 1.5 }); }
  cut(c, soft(80, 40, 90, 30, 100, 40, 102, 90, 90, 116, 78, 90), '#efe3ff', { lift: 4 }); for (const y of [66, 78, 90]) line(c, 3, '#b7a7ee', 82, y, 98, y); eye(c, 84, 46, 6, false); eye(c, 97, 46, 6, false); line(c, 3, '#efe3ff', 84, 34, 74, 16, 66, 14); line(c, 3, '#efe3ff', 96, 34, 106, 16, 114, 14); };

// ───────── Beans ─────────

const HOT = ['#ffffff', '#ffd23f', '#ff4a35'];
/** White is round, yellow has one tip, red has two: told apart without colour. They fly to the right. */
const bean = (h: number): Draw => (c) => { glow(c, 26, 26, 26, HOT[h], h ? 'aa' : '77'); const body = h === 0 ? oval(26, 26, 12.5) : h === 1 ? soft(38, 26, 30, 14, 20, 15, 6, 26, 20, 37, 30, 38) : soft(38, 26, 30, 13, 18, 12, 4, 14, 13, 26, 4, 38, 18, 40, 30, 39); c.lineWidth = 7; c.strokeStyle = PAL.ink; c.lineJoin = 'round'; c.beginPath(); body.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); c.stroke(); cut(c, body, HOT[h], { lift: 0, grain: 0.4, rim: 0 }); dot(c, 29, 21, 3.4, '#ffffff'); };
const tail = (h: number): Draw => (c) => { dot(c, 8, 8, 7, HOT[h]); };
const ringOf: Draw = (c) => { c.lineWidth = 4; c.strokeStyle = '#ffffff'; c.beginPath(); c.arc(32, 32, 27, 0, TAU); c.stroke(); };

// ───────── Signs, buttons, papers ─────────

const heart = (on: boolean): Draw => (c) => cut(c, soft(22, 38, 6, 22, 7, 9, 16, 6, 22, 13, 28, 6, 37, 9, 38, 22), on ? PAL.red : '#39406e', { lift: on ? 3 : 1, rim: on ? 0.4 : 0.1 });
const rind = (on: boolean): Draw => (c) => { cut(c, [...oval(22, 38, 30, 30, 0, Math.PI * 1.15, Math.PI * 1.85), ...oval(22, 38, 16, 16, 0, Math.PI * 1.1, Math.PI * 1.9).reverse()], on ? PAL.orange : '#39406e', { lift: on ? 3 : 1, rim: on ? 0.4 : 0.1 }); };
const core: Draw = (c) => { cut(c, soft(20, 4, 31, 20, 27, 34, 20, 37, 13, 34, 9, 20), '#8f5a30', { lift: 3 }); line(c, 2.4, '#5e3618', 20, 10, 18, 22, 20, 33); };
const MARKS = ['#f0803a', '#5fb3c9', '#ff5b3d'];
/** The three badges: whole peel, never struck by one's own bean, three red beans. */
const badge = (k: number, on: boolean): Draw => (c) => { const col = on ? MARKS[k] : '#39406e'; cut(c, star(32, 32, 30, 0.82, 10), col, { lift: on ? 4 : 1, rim: on ? 0.35 : 0.1 }); cut(c, oval(32, 32, 20), on ? PAL.cream : '#4a5284', { lift: 1 }); const p = on ? mix(MARKS[k], -0.15) : '#39406e'; if (k === 0) cut(c, [...oval(32, 40, 17, 17, 0, Math.PI * 1.1, Math.PI * 1.9), ...oval(32, 40, 8, 8, 0, Math.PI * 1.05, Math.PI * 1.95).reverse()], p, { lift: 0 }); if (k === 1) { cut(c, oval(32, 25, 6), p, { lift: 0 }); cut(c, soft(22, 44, 26, 34, 38, 34, 42, 44), p, { lift: 0 }); } if (k === 2) for (const [x, y] of [[32, 24], [25, 36], [39, 36]]) dot(c, x, y, 5.4, p); };
const button = (color: string, on: boolean): Draw => (c, w, h) => { cut(c, soft(10, 12, w * 0.3, 6, w * 0.7, 9, w - 10, 7, w - 6, h * 0.5, w - 11, h - 15, w * 0.6, h - 11, w * 0.25, h - 14, 8, h - 12, 6, h * 0.5), mix(color, -0.3), { lift: 6 }); cut(c, soft(12, 9, w * 0.3, 4, w * 0.7, 6, w - 13, 5, w - 9, h * 0.46, w - 13, h - 21, w * 0.6, h - 17, w * 0.25, h - 20, 11, h - 18, 9, h * 0.46), color, { lift: 0, rim: 0.35 }); if (on) { c.lineWidth = 4; c.strokeStyle = PAL.cream; c.beginPath(); slab(17, 13, w - 34, h - 38, 14).forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); c.stroke(); } };
/** Round pads for the thumbs. */
const pad = (color: string, icon: 'left' | 'right' | 'jump' | 'fire', on: boolean): Draw => (c) => {
  cut(c, oval(70, 72, 62), mix(color, -0.35), { lift: 7 }); cut(c, oval(70, on ? 72 : 66, 60), color, { lift: 0, rim: 0.35 }); const y = on ? 6 : 0, k = PAL.cream;
  if (icon === 'left' || icon === 'right') { const s = icon === 'left' ? -1 : 1, x = (v: number): number => 70 + s * v; cut(c, poly(x(34), 66 + y, x(2), 34 + y, x(2), 53 + y, x(-30), 53 + y, x(-30), 79 + y, x(2), 79 + y, x(2), 98 + y), k, { lift: 3 }); }
  if (icon === 'jump') { cut(c, poly(70, 28 + y, 102, 60 + y, 82, 60 + y, 82, 82 + y, 58, 82 + y, 58, 60 + y, 38, 60 + y), k, { lift: 3 }); cut(c, soft(40, 98 + y, 70, 90 + y, 100, 98 + y, 70, 103 + y), k, { lift: 2 }); }
  if (icon === 'fire') { cut(c, oval(92, 66 + y, 16), '#ffffff', { lift: 3 }); for (const [x, r] of [[66, 10], [46, 7], [31, 4.5]]) cut(c, oval(x, 66 + y, r), k, { lift: 2 }); }
};
const plate: Draw = (c, w, h) => { cut(c, slab(5, 4, w - 10, h - 13, Math.min(22, h / 2 - 8)), '#12173a', { lift: 5, rim: 0.16, tone: 0.05 }); };
const sheet: Draw = (c, w, h) => { cut(c, soft(12, 16, w * 0.3, 8, w * 0.7, 13, w - 14, 9, w - 9, h * 0.3, w - 13, h * 0.7, w - 10, h - 20, w * 0.7, h - 15, w * 0.3, h - 20, 11, h - 16, 14, h * 0.7, 9, h * 0.3), PAL.paper, { lift: 9, rim: 0.4, tone: 0.07, grain: 0.7 }); };
const pause: Draw = (c) => { for (const x of [12, 27]) cut(c, slab(x, 8, 9, 30, 3), PAL.cream, { lift: 2 }); };
const lock: Draw = (c) => { c.lineWidth = 6; c.strokeStyle = '#8b94c4'; c.beginPath(); c.arc(22, 18, 9, Math.PI, TAU); c.stroke(); cut(c, slab(8, 18, 28, 22, 5), '#6d77ad', { lift: 3 }); dot(c, 22, 28, 3.4, PAL.ink); };
const upArrow: Draw = (c) => cut(c, poly(32, 4, 58, 34, 42, 34, 42, 58, 22, 58, 22, 34, 6, 34), PAL.gold, { lift: 4, rim: 0.5 });
const mark: Draw = (c) => { c.globalAlpha = 0.8; for (const s of [-1, 1]) { cut(c, poly(40 + s * 34, 6, 40 + s * 14, 14, 40 + s * 30, 26), PAL.red, { lift: 2 }); } c.globalAlpha = 1; };
const hand: Draw = (c) => { cut(c, soft(22, 60, 21, 14, 30, 5, 39, 14, 40, 40, 55, 40, 68, 46, 76, 56, 73, 80, 34, 82, 12, 62, 8, 50, 16, 48), '#ffe9cc', { lift: 5 }); line(c, 2.6, '#c98f66', 41, 44, 41, 56); line(c, 2.6, '#c98f66', 55, 46, 55, 57); cut(c, slab(30, 78, 48, 20, 6), PAL.plum, { lift: 3 }); };
/** Old Scale: a hanging scale with a face, hard mouth, soft heart. */
const steelyard = (mood: number): Draw => (c) => { line(c, 5, '#c9973a', 90, 2, 90, 30); cut(c, strip(12, 9, 14, 52, 90, 40, 168, 26), '#a5683a', { lift: 4 }); for (let i = 0; i < 7; i++) line(c, 3, '#ffe9b0', 34 + i * 18, 45 - i * 2.8, 35 + i * 18, 53 - i * 2.8); cut(c, oval(90, 78, 42, 40), '#d9a441', { lift: 6 }); cut(c, oval(90, 78, 33, 31), PAL.cream, { lift: 1.5 }); const lid = mood ? 0 : 5; for (const x of [77, 103]) { dot(c, x, 74, 5, PAL.ink); if (lid) cut(c, slab(x - 9, 64, 18, 8, 3), '#d9a441', { lift: 1 }); } cut(c, soft(70, 88, 90, 82, 110, 88, 104, 95, 90, 90, 76, 95), '#8c8fa8', { lift: 2 }); if (mood) line(c, 3, PAL.ink, 82, 99, 90, 103, 98, 99); else line(c, 3, PAL.ink, 84, 101, 96, 101);
  for (const s of [-1, 1]) line(c, 3, '#c9973a', 90 + s * 26, 108, 90 + s * 46, 140); cut(c, soft(34, 140, 146, 140, 130, 160, 90, 166, 50, 160), '#c9973a', { lift: 5 }); };
const icon = (k: string): Draw => (c) => {
  const ball = (x: number, y: number, r: number, col: string): void => cut(c, oval(x, y, r), col, { lift: 3 });
  if (k === 'chain') { ball(22, 58, 12, '#ffffff'); ball(45, 45, 14, '#ffe08a'); ball(70, 30, 16, PAL.gold); }
  if (k === 'soles') { cut(c, soft(18, 22, 44, 20, 48, 42, 74, 50, 76, 64, 18, 64), PAL.plum, { lift: 4 }); cut(c, slab(14, 62, 64, 13, 6), PAL.cream, { lift: 3 }); for (const x of [26, 46, 66]) line(c, 4, '#8fe0d2', x, 80, x, 87); }
  if (k === 'laps') { c.lineWidth = 9; c.strokeStyle = PAL.teal; c.beginPath(); c.arc(45, 46, 28, -0.4, 4.6); c.stroke(); cut(c, poly(38, 6, 62, 18, 40, 32), PAL.teal, { lift: 3 }); ball(45, 46, 11, PAL.gold); }
  if (k === 'peel') { cut(c, [...oval(45, 74, 40, 46, 0, Math.PI, TAU), ...oval(45, 74, 20, 24, 0, Math.PI, TAU).reverse()], PAL.orange, { lift: 4 }); cut(c, [...oval(45, 74, 28, 33, 0, Math.PI, TAU), ...oval(45, 74, 20, 24, 0, Math.PI, TAU).reverse()], '#ffcf8a', { lift: 1 }); }
  if (k === 'glove') { cut(c, soft(20, 50, 16, 26, 26, 16, 34, 26, 38, 12, 48, 12, 52, 24, 62, 16, 70, 26, 70, 56, 60, 72, 32, 72), '#a5683a', { lift: 5 }); ball(46, 46, 13, PAL.red); cut(c, slab(30, 70, 34, 12, 4), '#7a4226', { lift: 2 }); }
  if (k === 'back') { cut(c, poly(6, 45, 30, 24, 30, 38, 42, 38, 42, 52, 30, 52, 30, 66), PAL.plum, { lift: 4 }); cut(c, poly(84, 45, 60, 24, 60, 38, 48, 38, 48, 52, 60, 52, 60, 66), PAL.teal, { lift: 4 }); }
  if (k === 'fork') { cut(c, strip(10, 9, 12, 66, 40, 58, 74, 60), '#ffcf8a', { lift: 2 }); cut(c, strip(10, 9, 12, 66, 40, 44, 70, 24), '#ffcf8a', { lift: 2 }); ball(74, 60, 11, PAL.gold); ball(70, 24, 11, PAL.gold); }
};
/** A tag for one part, with a string. */
const tag = (color: string): Draw => (c, w, h) => { cut(c, soft(20, 26, w * 0.5, 14, w - 20, 26, w - 10, h * 0.5, w - 13, h - 18, w * 0.5, h - 13, 13, h - 18, 10, h * 0.5), color, { lift: 6, rim: 0.35 }); };
const shadowOf: Draw = (c) => { for (let i = 0; i < 6; i++) { c.globalAlpha = 0.09; dot(c, 0, 0, 0.1, '#000'); c.save(); c.translate(50, 9); c.scale(1, 0.16); dot(c, 0, 0, 46 - i * 6, '#0a0d2a'); c.restore(); } c.globalAlpha = 1; };
const powder: Draw = (c) => { for (let i = 0; i < 70; i++) { const a = rnd() * TAU, r = Math.sqrt(rnd()) * 66; c.globalAlpha = 0.25 + rnd() * 0.4; dot(c, 80 + Math.cos(a) * r, 80 + Math.sin(a) * r, 3 + rnd() * 9, rnd() < 0.5 ? '#efe3ff' : '#b7a7ee'); } c.globalAlpha = 1; };

/** The cover: a girl fires away from the shield bug, and her bean has come all the way round. */
export const cover: Draw = (c, w, h) => {
  c.save(); c.scale(w / 1280, h / 720); sow(3); const g = c.createLinearGradient(0, 0, 0, 720); g.addColorStop(0, '#141a3d'); g.addColorStop(1, '#2c3f78'); c.fillStyle = g; c.fillRect(0, 0, 1280, 720);
  cut(c, soft(-60, 300, 120, 250, 260, 330, 200, 520, 340, 640, 200, 800, -60, 800), '#22305f', { lift: 16, rim: 0.12 }); cut(c, soft(1340, 160, 1180, 200, 1080, 340, 1150, 520, 1010, 660, 1100, 800, 1340, 800), '#22305f', { lift: 16, rim: 0.12 });
  for (let i = 0; i < 26; i++) { const x = rnd() * 1280, y = rnd() * 420; if (Math.hypot(x - 640, y - 800) > 560) cut(c, star(x, y, 4 + rnd() * 9, 0.42, 4), '#dfe8ff', { lift: 2, grain: 0 }); }
  const at = (d: Draw, x: number, y: number, pw: number, ph: number, k: number, turn = 0, flip = 1): void => { c.save(); c.translate(x, y); c.rotate(turn); c.scale(k * flip, k); c.translate(-pw / 2, -ph / 2); d(c, pw, ph); c.restore(); };
  at(fruit(0), 640, 940, 460, 460, 2.45);
  for (let i = 0; i < 13; i++) { const a = -0.98 + i * 0.075, r = 640; c.globalAlpha = 0.15 + i * 0.06; dot(c, 640 + Math.sin(a) * r, 940 - Math.cos(a) * r, 6 + i * 1.6, i < 5 ? '#ffd23f' : '#ff4a35'); } c.globalAlpha = 1;
  at(bean(2), 640 + Math.sin(-0.02) * 640 - 40, 300, 52, 52, 3.2, 0.02);
  at(xiaoman(0, 'jump'), 690, 176, 116, 124, 2.5, 0.05); at(shield(0), 330, 392, 86, 66, 2.6, -0.5, 1); at(fuzz(0), 1010, 440, 68, 62, 2.5, 0.62, -1); at(bean(0), 936, 300, 52, 52, 2, 0.5);
  c.restore();
};

// ───────── The list ─────────

const P: Record<string, Picture> = {};
const add = (name: string, w: number, h: number, draw: Draw, scale?: number): void => { P[name] = { w, h, draw, scale }; };
for (const k of [0, 1, 2]) add(`sky${k}`, 720, 1280, sky(k), 1);
for (let n = 0; n < 12; n++) { add(`fruit${n}`, 460, 460, fruit(n), 1.5); add(`flesh${n}`, 460, 460, flesh(n), 1.5); }
for (let k = 0; k < 6; k++) for (const p of POSES) add(`xiaoman${k}_${p}`, 116, 124, xiaoman(k, p));
for (const f of [0, 1]) { add(`fuzz${f}`, 68, 62, fuzz(f)); add(`shield${f}`, 86, 66, shield(f)); add(`flea${f}`, 60, 70, flea(f)); add(`drill${f}`, 66, 68, drill(f)); add(`lamp${f}`, 80, 80, lamp(f)); add(`clump${f}`, 92, 90, clump(f)); add(`sucker${f}`, 88, 70, sucker(f)); add(`gnaw${f}`, 160, 152, gnaw(f)); add(`mirror${f}`, 152, 142, mirror(f)); add(`moth${f}`, 180, 134, moth(f)); }
add('shell_shut', 76, 74, shell(false)); add('shell_open', 76, 76, shell(true));
for (const h of [0, 1, 2]) { add(`bean${h + 1}`, 52, 52, bean(h)); add(`tail${h + 1}`, 16, 16, tail(h)); add(`badge${h}`, 64, 64, badge(h, true)); add(`badge${h}_off`, 64, 64, badge(h, false)); }
add('ring', 64, 64, ringOf); add('heart', 44, 46, heart(true)); add('heart_off', 44, 46, heart(false)); add('rind', 44, 46, rind(true)); add('rind_off', 44, 46, rind(false)); add('core', 40, 42, core); add('moon', 120, 120, crescent);
for (const [n, k] of [['main', PAL.red], ['side', '#4b5aa3'], ['good', PAL.teal]]) { add(`btn_${n}`, 320, 92, button(k, false)); add(`btn_${n}_on`, 320, 92, button(k, true)); }
for (const [n, k] of [['left', '#4b5aa3'], ['right', '#4b5aa3'], ['jump', PAL.teal], ['fire', PAL.red]] as const) { add(`pad_${n}`, 140, 142, pad(k, n, false)); add(`pad_${n}_on`, 140, 142, pad(k, n, true)); }
add('plate', 420, 62, plate); add('plate_l', 660, 66, plate); add('plate_s', 170, 58, plate); add('plate_t', 660, 104, plate); add('sheet', 620, 700, sheet, 1.5); add('sheet_s', 620, 240, sheet, 1.5); add('pause', 48, 48, pause); add('lock', 44, 46, lock); add('up', 64, 64, upArrow); add('mark', 80, 34, mark); add('hand', 84, 102, hand);
add('scale0', 182, 172, steelyard(0)); add('scale1', 182, 172, steelyard(1)); add('shadow', 100, 20, shadowOf, 1); add('powder', 160, 160, powder, 1);
for (const k of ['chain', 'soles', 'laps', 'peel', 'glove', 'back', 'fork']) add(`part_${k}`, 90, 92, icon(k));
add('tag', 156, 170, tag(PAL.paper)); add('tag_on', 156, 170, tag('#ffd27a')); add('tag_shut', 156, 170, tag('#4b5486'));
export const PICTURES = P;
export const SMALL = Object.keys(P).filter((n) => !/^(sky|fruit|flesh|sheet|xiaoman|gnaw|mirror|moth|shell|powder)/.test(n));

/** The pixels of a picture, before it goes to the engine; `k` is pixels for each unit. */
export function draw(name: string): { width: number; height: number; data: Uint8ClampedArray } {
  const p = P[name], k = p.scale ?? 2, e = document.createElement('canvas'), w = Math.ceil(p.w * k), h = Math.ceil(p.h * k); e.width = w; e.height = h; const c = e.getContext('2d', { willReadFrequently: true });
  let n = 0; for (const ch of name) n = (n * 31 + ch.charCodeAt(0)) % 9973; sow(n); c.scale(w / p.w, h / p.h); p.draw(c, p.w, p.h); return { width: w, height: h, data: c.getImageData(0, 0, w, h).data };
}
const made = new Set<string>();
/** Makes sure these pictures exist. Files come from assets.images, the rest is drawn once and kept. */
export function ready(ctx: Ctx, names: string[]): void { for (const n of names) if (!FILES[n] && P[n] && !made.has(n)) { made.add(n); paint(ctx).write(n, draw(n), { width: P[n].w, height: P[n].h }); } }
