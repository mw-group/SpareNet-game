// Every fixed picture of the game. As long as there is no file for a name, it is drawn here by program. To use a file, name it in FILES: { attic: 'art/attic.webp' }.
// The dancers and the skirt are not here: figure.ts draws them anew for every moment, from the numbers.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { type Cam, FEEL, legs, LOOKS, partner, shadow, skirt, torso, wanted } from './figure';
import { box, CORAL, dash, fill, GREY, INK, LEMON, limb, line, MINT, PAPER, patch, type Path, type Pen, ring, rnd, SEA, SKIN, smooth, swipe, TAU } from './marker';
import { frame } from './motion';
import type { Move, Skirt } from './rules';

export const FILES: Record<string, string> = {};
export interface Picture { w: number; h: number; draw: (c: Pen, w: number, h: number) => void; scale: number }
export const PICTURES: Record<string, Picture> = {};
const add = (name: string, w: number, h: number, draw: Picture['draw'], scale = 1.5): void => { PICTURES[name] = { w, h, draw, scale }; };

// ───────── Rooms ─────────

/** The rehearsal room under the roof: high windows, light that falls in at a slant, wooden floor, and most of it left white. */
function attic(c: Pen, empty = false): void {
  fill(c, box(0, 0, 1600, 900), PAPER); for (const [x, s] of [[190, 1], [470, 5], [1130, 9], [1400, 13]] as number[][]) { patch(c, x, 60, 190, 420, '#cfe3ee', 0.5, 62, s); fill(c, [x - 10, 60, x + 200, 60, x + 200, 480, x - 10, 480], PAPER, 0.12); dash(c, x, 52, x, 486, 2.4, 0.4); dash(c, x + 190, 52, x + 190, 486, 2, 0.4); dash(c, x, 56, x + 190, 56, 2, 0.4); dash(c, x, 482, x + 194, 482, 3, 0.45); dash(c, x + 95, 60, x + 95, 480, 1.6, 0.3); for (const y of [165, 270, 375]) dash(c, x, y, x + 190, y + 1, 1.4, 0.26); }
  for (const [x, w] of [[250, 210], [540, 180], [1190, 220]] as number[][]) { fill(c, [x, 480, x + w, 480, x + w + 260, 900, x + 200, 900], LEMON, 0.16); fill(c, [x + 30, 560, x + w - 10, 560, x + w + 240, 900, x + 260, 900], LEMON, 0.14); }
  patch(c, -40, 640, 1680, 250, '#e8c9a6', 0.3, 60, 21); for (let i = 0; i < 6; i++) dash(c, -20, 648 + i * i * 9, 1620, 650 + i * i * 9, 1.4, 0.35, '#8a6a4a'); dash(c, 0, 634, 1600, 634, 2.4, 0.8);
  // The barre along the wall, and the old piano at the very edge.
  dash(c, 30, 560, 1570, 556, 5, 0.75, '#8a6a4a'); for (const x of [90, 420, 700, 1090, 1360]) dash(c, x, 558, x, 636, 3, 0.6, '#8a6a4a');
  if (!empty) { swipe(c, 30, 600, 150, 600, 150, '#5a6072', 0.75, 3); fill(c, box(20, 640, 150, 12), PAPER); for (let i = 0; i < 11; i++) dash(c, 24 + i * 13, 640, 24 + i * 13, 650, 1.2, 0.7); dash(c, 18, 524, 160, 522, 3); dash(c, 160, 522, 160, 700, 3); dash(c, 14, 654, 172, 654, 3); dash(c, 24, 654, 24, 704, 2.6); dash(c, 60, 505, 110, 505, 5, 0.8, CORAL); }
}
add('attic', 1600, 900, (c) => attic(c), 1); add('attic2', 1600, 900, (c) => { attic(c, true); fill(c, box(0, 0, 1600, 900), PAPER, 0.62); }, 1);
/** The stage in the evening: dark blue strokes all round, and the light simply is the paper that was left white. */
add('theatre', 1600, 900, (c) => {
  fill(c, box(0, 0, 1600, 900), PAPER); const N = '#2a3263', beam: Path = [650, -10, 950, -10, 1250, 760, 350, 760]; for (let i = 0; i < 19; i++) { const y = 20 + i * 48, q = Math.min(1, y / 760), l = 650 - 300 * q, r = 950 + 300 * q; if (y < 760) { swipe(c, -30, y, l - 14 + rnd(i) * 20, y, 56, N, 0.88, i); swipe(c, r + 14 - rnd(i + 5) * 20, y, 1640, y, 56, N, 0.88, i + 30); } else swipe(c, -30, y, 1640, y, 56, N, 0.88, i); } fill(c, beam, LEMON, 0.12);
  fill(c, ring(800, 752, 470, 84, 60), PAPER); fill(c, ring(800, 752, 470, 84, 60), LEMON, 0.2); line(c, ring(800, 752, 474, 86, 60), 2, LEMON, 0.7, true);
  for (const s of [0, 1]) for (let i = 0; i < 6; i++) { const x = s ? 1600 - i * 44 : i * 44; fill(c, limb([x, -20, x + (s ? -10 : 10), 420, x + (s ? 14 : -14), 780], 54, 62), CORAL, 0.55); line(c, [x + 18, 0, x + (s ? 10 : 24), 420, x + 6, 770], 5, '#a83c4e', 0.7); } for (let i = 0; i < 16; i++) { const x = i * 107; fill(c, ring(x + 50, -6, 66, 74, 24), CORAL, 0.75); line(c, ring(x + 50, -6, 60, 68, 20, 0.2, Math.PI - 0.2), 4, '#a83c4e', 0.7); }
  for (let i = 0; i < 26; i++) { const x = i * 66 - 20 + rnd(i) * 20, y = 868 + rnd(i * 3) * 16; fill(c, [...ring(x, y, 24, 27, 16)], '#171b3a'); fill(c, ring(x, y + 58, 46, 36, 20), '#171b3a'); }
}, 1);
add('foyer', 1600, 900, (c) => { fill(c, box(0, 0, 1600, 900), PAPER); patch(c, 60, 60, 420, 200, CORAL, 0.13, 70, 2, -14); patch(c, 1060, 600, 480, 240, MINT, 0.18, 74, 7, -16); patch(c, 1100, 40, 360, 120, LEMON, 0.22, 62, 12, -10); const z = smooth([80, 860, 260, 700, 420, 780, 600, 640, 560, 560, 500, 640, 640, 740, 900, 700], 9, false); line(c, z, 3, INK, 0.22); }, 1);
add('rod', 1560, 30, (c) => { swipe(c, 14, 14, 1546, 14, 13, '#8d93a3', 0.85, 4); dash(c, 10, 20, 1548, 21, 2.2); }, 1); add('hook', 60, 60, (c) => { line(c, ring(30, 18, 11, 11, 16, -Math.PI, Math.PI * 0.45), 3, INK, 0.8); line(c, [32, 29, 30, 38], 3, INK, 0.8); line(c, [4, 54, 30, 38, 56, 54], 3, INK, 0.8); }, 2);

// ───────── Plates and buttons ─────────

for (const [name, w, h] of [['btn', 360, 100], ['small', 220, 84]] as [string, number, number][]) { add(name, w, h, (c) => { swipe(c, 16, h / 2, w - 22, h / 2, h * 0.78, LEMON, 0.85, 3); dash(c, 18, h - 12, w - 26, h - 14, 2.4, 0.85); }); add(name + '_on', w, h, (c) => { swipe(c, 16, h / 2, w - 22, h / 2, h * 0.84, SEA, 1, 3); dash(c, 18, h - 9, w - 26, h - 11, 3, 0.9); }); }
const sheet = (name: string, w: number, h: number, tint = '#eef0f3', on = SEA): void => { add(name, w, h, (c) => { fill(c, box(5, 5, w - 10, h - 10), PAPER); swipe(c, 8, h - 14, w - 12, h - 14, 14, tint, 1, 2); dash(c, 6, 6, w - 6, 6, 1.6, 0.4); dash(c, 6, h - 6, w - 6, h - 6, 1.6, 0.4); dash(c, 6, 6, 6, h - 6, 1.6, 0.4); dash(c, w - 6, 6, w - 6, h - 6, 1.6, 0.4); }); add(name + '_on', w, h, (c) => { fill(c, box(5, 5, w - 10, h - 10), PAPER); patch(c, 10, 10, w - 24, h - 20, LEMON, 0.35, 44, 5); line(c, box(6, 6, w - 12, h - 12), 5, on, 1, true); }); };
sheet('tile', 190, 206); sheet('card', 100, 116); sheet('row', 590, 86, '#f4f5f7'); sheet('tag', 74, 88);
add('plate', 600, 84, (c) => { fill(c, box(6, 6, 588, 72), PAPER, 0.96); swipe(c, 10, 42, 26, 42, 66, CORAL, 0.9, 2); dash(c, 30, 78, 592, 77, 2, 0.6); }); add('panel', 760, 470, (c) => { fill(c, box(6, 6, 748, 458), PAPER, 0.97); patch(c, 24, 24, 700, 60, LEMON, 0.28, 60, 3); dash(c, 8, 8, 752, 8, 2.6); dash(c, 8, 462, 752, 462, 2.6); dash(c, 8, 8, 8, 462, 2.6); dash(c, 752, 8, 752, 462, 2.6); });
const round = (name: string, sign: (c: Pen, color: string) => void): void => { add('k_' + name, 84, 84, (c) => { fill(c, ring(42, 42, 37, 37, 36), PAPER, 0.96); line(c, ring(42, 42, 37, 36, 36), 2.4, INK, 0.7, true); sign(c, INK); }, 2); add('k_' + name + '_on', 84, 84, (c) => { fill(c, ring(42, 42, 38, 38, 36), SEA); sign(c, '#ffffff'); }, 2); };
round('pause', (c, k) => { for (const x of [34, 51]) line(c, [x, 27, x, 57], 7, k); }); round('back', (c, k) => line(c, [50, 25, 32, 42, 50, 59], 7, k)); round('view', (c, k) => { line(c, ring(42, 44, 22, 11, 24, -0.6, Math.PI * 1.55), 5, k); fill(c, [40, 22, 56, 32, 38, 42], k); }); round('last', (c, k) => { line(c, ring(44, 44, 15, 15, 20, -Math.PI * 0.75, Math.PI * 0.6), 6, k); fill(c, [22, 36, 40, 22, 42, 42], k); });

// ───────── Signs ─────────

add('ok', 44, 40, (c) => line(c, [8, 21, 18, 32, 37, 7], 7, '#2f8a78'), 2); const arrow = (name: string, n: number, up: boolean): void => add(name, 44, 40, (c) => { for (let i = 0; i < n; i++) { const y = (n === 1 ? 26 : 18 + i * 14), s = up ? 1 : -1; line(c, [9, y, 22, y - 11 * s, 35, y].map((v, k) => (k % 2 ? v - (up ? 0 : 6) : v)), 6.5, n === 1 ? '#d18a17' : '#d8474f'); } }, 2); arrow('up1', 1, true); arrow('up2', 2, true); arrow('dn1', 1, false); arrow('dn2', 2, false);
add('coin', 44, 44, (c) => { fill(c, ring(22, 22, 17, 17), LEMON); line(c, ring(22, 22, 17, 17), 2.4, INK, 0.8, true); line(c, ring(22, 22, 9, 9), 2.4, '#b08a2a', 0.9, true); }, 2); add('lock', 50, 56, (c) => { line(c, ring(25, 23, 10, 12, 16, Math.PI, TAU), 4.5, '#8d93a3'); fill(c, box(10, 24, 30, 25), '#8d93a3'); }, 2); add('knob', 56, 56, (c) => { fill(c, ring(28, 28, 21, 21, 28), CORAL); line(c, ring(28, 28, 21, 21, 28), 3, INK, 0.85, true); fill(c, ring(22, 21, 6, 5, 12), '#ffffff', 0.7); }, 2);
add('finger', 80, 100, (c) => { const p = smooth([30, 6, 40, 4, 45, 12, 47, 44, 66, 52, 70, 72, 60, 94, 34, 94, 18, 74, 11, 58, 20, 54, 30, 62], 5); fill(c, p, PAPER); fill(c, p, SKIN, 0.9); line(c, p, 2.6, INK, 0.9, true); }, 2);
/** Move signs: one little figure of five strokes, and what the skirt does. */
const man = (c: Pen, x0: number, y0: number, arms: Path, legsTo: Path, sk: Path, color: string): void => { c.save(); c.translate(5, 9); c.scale(0.86, 0.86); const x = x0, y = y0; fill(c, sk.map((v, i) => v + (i % 2 ? y : x)), color, 0.85); line(c, [x, y - 20, x, y], 5, INK); line(c, arms.map((v, i) => v + (i % 2 ? y : x)), 3.4, INK); line(c, legsTo.map((v, i) => v + (i % 2 ? y : x)), 3.4, INK); fill(c, ring(x, y - 28, 6.5, 7.5, 14), INK); line(c, sk.map((v, i) => v + (i % 2 ? y : x)), 2, INK, 0.7, true); c.restore(); };
add('m_spin', 72, 72, (c) => { man(c, 36, 38, [-8, -38, -11, -26, 0, -18, 11, -26, 8, -38], [0, 2, 0, 28], [-4, -2, 4, -2, 27, 13, 0, 19, -27, 13], CORAL); line(c, ring(36, 62, 17, 5, 18, 0.3, Math.PI * 1.7), 2.6, SEA); }, 2); add('m_stop', 72, 72, (c) => { man(c, 36, 36, [-20, -20, 0, -17, 20, -16], [-3, 20, -3, 30, 3, 30, 3, 20], [-4, -2, 4, -2, 9, 12, 5, 24, -8, 22, -4, 10], CORAL); line(c, ring(36, 60, 24, 7, 22, -0.2, Math.PI * 1.4), 3, SEA); fill(c, [24, 48, 9, 54, 22, 60], SEA); }, 2);
add('m_leap', 72, 72, (c) => { man(c, 36, 34, [-18, -30, 0, -17, 18, -26], [-26, 12, 0, 3, 26, 14], [-4, -2, 4, -2, 20, 9, 0, 15, -20, 9], CORAL); line(c, [22, 66, 50, 66], 2.4, GREY); for (const x of [16, 56]) line(c, [x, 62, x, 52], 2.6, SEA); }, 2); add('m_kneel', 72, 72, (c) => { man(c, 36, 46, [-16, -8, 0, -16, 16, -8], [0, 0, 0, 4], [-4, -2, 4, -2, 30, 14, 14, 20, -14, 20, -30, 14], CORAL); }, 2); add('m_lift', 72, 72, (c) => { man(c, 36, 32, [-15, -30, 0, -17, 15, -30], [0, 14, 3, 24], [-4, -2, 4, -2, 9, 15, -9, 15], CORAL); fill(c, ring(36, 56, 6, 6, 14), SEA); line(c, [24, 38, 25, 60, 36, 66, 47, 60, 48, 38], 3.2, SEA); }, 2);

// ───────── What can be changed ─────────

/** A swatch over a rod: every cloth falls in its own way. */
for (let k = 0; k < 6; k++) add('w_' + k, 76, 72, (c) => { const e = FEEL[k], stiff = [0, 0.1, 0.45, 0.3, 0.8, 0.65][k], n = [7, 6, 4, 4, 3, 3][k], y0 = 8, y1 = 64, p: Path = [8 + stiff * 4, y0]; for (let i = 0; i <= n * 6; i++) { const u = i / (n * 6); p.push(6 + u * 64, y1 - 5 + Math.cos(u * n * TAU) * (5 - stiff * 3) * (k === 0 ? 1.2 : 1)); } p.push(68 - stiff * 4, y0); fill(c, p, PAPER); for (let l = 0; l < (k ? 1 : 3); l++) fill(c, p, e.tone, k ? e.body : 0.34); c.save(); c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); c.clip(); for (let i = 0; i < n; i++) { const x = 6 + ((i + 0.5) / n) * 64; fill(c, [x - 1, y0, x + 1.5, y0, x + 6 - stiff * 2, 70, x - 5 + stiff * 2, 70], e.dark, 0.3 + e.deep * 0.45); if (e.shine > 0) fill(c, [x + 5, y0, x + 6, y0, x + 12, 70, x + 6, 70], e.light, Math.min(0.95, e.shine * 0.8)); } if (k === 4) for (let i = 0; i < 40; i++) line(c, [8 + rnd(i) * 60, 8 + rnd(i * 3) * 54, 12 + rnd(i) * 60, 6 + rnd(i * 3) * 54], 1.4, i % 2 ? '#ffffff' : e.dark, 0.6); if (e.shine < 0) { line(c, p, 12, INK, 0.3, true); line(c, p, 4, e.light, 0.8, true); } c.restore(); line(c, p, k === 0 ? 1.2 : 2, INK, k ? 0.8 : 0.5, true); dash(c, 4, y0, 72, y0, 4, 0.85, '#8a6a4a'); }, 2);
/** The pattern piece as it lies on the table: a part of a ring. */
for (let k = 0; k < 5; k++) add('f_' + k, 76, 72, (c) => { const part = [0.5, 0.75, 1, 1, 1][k], seg = (x: number, y: number, R: number, q: number): void => { const a0 = -Math.PI / 2 - q * Math.PI, a1 = -Math.PI / 2 + q * Math.PI, o = ring(x, y, R, R, 34, a0, a1 - 0.0001), i = ring(x, y, R * 0.24, R * 0.24, 20, a1 - 0.0001, a0), p = [...o, ...i]; fill(c, p, '#dfe3ea'); fill(c, p, SEA, 0.18); line(c, p, 2.2, INK, 0.8, true); }; if (k < 3) seg(38, k === 0 ? 50 : 40, k === 0 ? 32 : 28, part); else { seg(48, 30, 22, k === 3 ? 0.5 : 1); seg(30, 42, 24, 1); } }, 2);
for (let k = 0; k < 4; k++) add('c_' + k, 100, 64, (c) => { const p: Path = smooth([4, 20, 26, 28, 50, 30, 74, 28, 96, 20], 6, false); fill(c, [...p, 90, 4, 10, 4], '#e4e7ec'); line(c, p, 2.2, INK, 0.8); for (let h = 0; h < k; h++) for (let i = 0; i < 17; i++) { const u = i / 16; c.save(); c.translate(6 + u * 88, 27 + Math.sin(u * Math.PI) * 10 + h * 9); fill(c, ring(0, 0, 3.6, 2.8, 8), i % 2 ? '#d9b54a' : '#a98530'); c.restore(); } if (!k) line(c, [38, 50, 62, 50], 4, GREY); }, 2);
/** One skirt, standing in the air. */
const still = (c: Pen, s: Skirt, dye: number | null, x: number, y: number, k: number, open = 0.5, turn = 0.4): void => { const f = frame([{ k: 'spin', a: 1, t: 1, lo: 0, hi: 0 }], s, 0); f.open = open; f.yaw = turn; f.waist = 0; skirt(c, { x, y, k, tilt: 0.22 }, s, f, dye); };
for (let k = 0; k < 12; k++) add('d_' + k, 150, 110, (c) => still(c, { cloth: 2, flare: 2, length: 2, chain: 0 }, k, 75, 14, 128, 0.78), 2);

// ───────── Title and cover ─────────

const SHOW: Move = { k: 'spin', a: 1.4, t: 1.5, lo: 48, hi: 66 };
const girl = (c: Pen, cam: Cam, who: string, s: Skirt, dye: number | null, m: Move, t: number, yaw: number, open?: number): void => { const f = frame([m], s, t); f.yaw = yaw; if (open !== undefined) f.open = open; shadow(c, cam, f, 0.8); if (f.lift) partner(c, cam, f, LOOKS.an); legs(c, cam, f.body, f, LOOKS[who]); skirt(c, cam, s, f, dye); torso(c, cam, f.body, f, LOOKS[who], 1); };
add('star', 760, 760, (c) => { swipe(c, 60, 640, 700, 610, 120, LEMON, 0.35, 4); swipe(c, 20, 300, 420, 270, 150, MINT, 0.22, 9); girl(c, { x: 380, y: 690, k: 345, tilt: 0.22 }, 'wei', { cloth: 1, flare: 3, length: 7, chain: 1 }, 0, SHOW, 1.9, 0.35, 1.05); }, 1);
export function cover(c: Pen): void {
  fill(c, box(0, 0, 1280, 720), PAPER); patch(c, -20, 40, 520, 250, MINT, 0.2, 80, 3, -30); patch(c, 760, 60, 560, 210, LEMON, 0.28, 80, 8, -34); patch(c, -40, 560, 1380, 170, '#e8c9a6', 0.32, 60, 14); dash(c, 0, 566, 1280, 560, 2.4, 0.7);
  girl(c, { x: 215, y: 640, k: 230, tilt: 0.22 }, 'qing', { cloth: 5, flare: 2, length: 6, chain: 0 }, 6, { k: 'leap', a: 2.2, t: 0, lo: 20, hi: 40 }, 0.98, 1.0, 0.62); girl(c, { x: 1070, y: 650, k: 240, tilt: 0.3 }, 'luo', { cloth: 2, flare: 3, length: 9, chain: 0 }, 10, { k: 'kneel', a: 0, t: 0, lo: 150, hi: 170 }, 1.7, 0.2);
  wanted(c, { x: 640, y: 676, k: 318, tilt: 0.2 }, SHOW, frame([SHOW], { cloth: 1, flare: 3, length: 8, chain: 0 }, 1.9), 0.85, false, 0.7); girl(c, { x: 640, y: 676, k: 318, tilt: 0.2 }, 'wei', { cloth: 1, flare: 3, length: 8, chain: 1 }, 0, SHOW, 1.9, 0.35, 1.0);
}
add('cover', 1280, 720, (c) => cover(c), 1);

// ───────── Bringing pictures into the engine ─────────

declare const document: { createElement(tag: 'canvas'): { width: number; height: number; getContext(kind: '2d', o?: unknown): Pen & { getImageData(x: number, y: number, w: number, h: number): { data: Uint8ClampedArray }; clearRect(x: number, y: number, w: number, h: number): void } } };
/** An empty sheet to draw on. */
export function blank(w: number, h: number): Pen & { getImageData(x: number, y: number, w: number, h: number): { data: Uint8ClampedArray }; clearRect(x: number, y: number, w: number, h: number): void } { const e = document.createElement('canvas'); e.width = w; e.height = h; return e.getContext('2d', { willReadFrequently: true }); }
export function draw(p: Picture): { width: number; height: number; data: Uint8ClampedArray } { const k = p.scale, w = Math.ceil(p.w * k), h = Math.ceil(p.h * k), c = blank(w, h); c.scale(w / p.w, h / p.h); p.draw(c, p.w, p.h); return { width: w, height: h, data: c.getImageData(0, 0, w, h).data }; }
const made = new Set<string>();
/** Makes sure these pictures exist. Files come from assets.images, the rest is drawn once and kept. */
export function ready(ctx: Ctx, names: string[]): void { for (const n of names) { if (FILES[n] || made.has(n)) continue; const p = PICTURES[n]; if (!p) continue; made.add(n); paint(ctx).write(n, draw(p), { width: p.w, height: p.h }); } }
/** One skirt as a picture of its own: for the rail and the tags. */
export function hanging(ctx: Ctx, s: Skirt, dye: number | null, w = 120, h = 150): string { const n = `s${s.cloth}${s.flare}_${s.length}_${s.chain}_${dye ?? 'x'}_${w}`; if (!made.has(n)) { made.add(n); const L = 0.45 + s.length * 0.05; paint(ctx).write(n, draw({ w, h, scale: 1.6, draw: (c) => still(c, s, dye, w / 2, h * 0.08, Math.min((h * 0.86) / L / 1.02, (w * 0.46) / (0.12 + L * 0.36)), 0.36) }), { width: w, height: h }); } return n; }
