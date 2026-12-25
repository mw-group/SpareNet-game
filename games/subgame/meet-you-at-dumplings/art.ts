// Every picture of the game. As long as there is no file for a name, it is drawn here by program. To use a file, name it in FILES: { b_wang_up: 'art/b_wang_up.webp' }.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { bloom, box, curl, drop, fill, flake, GOLD, INK, inside, limb, line, moon, NIGHT, type Path, type Pen, RED, RICE, ring, rnd, sheet, smooth, SNOW, soft, TAU, teeth, wavy, WINE } from './cut';
import type { Who } from './rules';
export { GOLD, INK, NIGHT, RED, RICE, SNOW, WINE };

export const FILES: Record<string, string> = {};
export interface Picture { w: number; h: number; draw: (c: Pen, w: number, h: number) => void; scale: number }
export const PICTURES: Record<string, Picture> = {};
const add = (name: string, w: number, h: number, draw: Picture['draw'], scale = 1.5): void => { PICTURES[name] = { w, h, draw, scale }; };
const at = (c: Pen, x: number, y: number, k: number, fn: () => void, turn = 0, flip = 1): void => { c.save(); c.translate(x, y); c.rotate(turn); c.scale(k * flip, k); fn(); c.restore(); };

// ───────── People: feet at (0, 0), about 150 high. A face is 50 wide. ─────────

interface Look { coat: string; wide: number; long?: boolean; hair?: string; back?: (c: Pen) => void; head: (c: Pen) => void; print: (c: Pen) => void; beard?: (c: Pen) => void; specs?: boolean; k?: number }
const H = WINE, cap = (c: Pen, p: Path, color = H): void => { line(c, p, 5, RICE, 1, true); fill(c, p, color); };
const fringe: Path = smooth([-27, -2, -28, -18, -16, -31, 0, -34, 16, -31, 28, -18, 27, -2, 21, -13, 8, -18, -8, -18, -21, -13], 5);
/** Heads are drawn around the middle of the face. */
export const LOOKS: Record<string, Look> = {
  wang: { coat: RED, wide: 43, back: (c) => { cap(c, ring(0, -34, 15, 13)); }, head: (c) => { cap(c, fringe); for (const s of [-1, 1]) fill(c, moon(s * 14, -22, 7, s > 0 ? 0 : Math.PI), RICE); bloom(c, 17, -30, 9, 5, GOLD); }, print: (c) => { sheet(c, smooth([-22, -72, 22, -72, 30, -20, 0, -13, -30, -20], 5), RICE, 2); at(c, 0, -44, 1, () => { fill(c, smooth([-18, 0, -4, -12, 12, -2, 22, -11, 20, 10, 12, 2, -4, 12], 5), RED); fill(c, ring(-9, -2, 2.4), RICE); for (let i = 0; i < 3; i++) fill(c, moon(1 + i * 5, 0, 5, Math.PI), RICE); }); } },
  liu: { coat: '#a81c26', wide: 31, long: true, head: (c) => { cap(c, smooth([-27, -8, -24, -28, 0, -38, 24, -28, 27, -8, 0, -13], 5)); fill(c, ring(0, -38, 5), GOLD); teeth(c, -23, -13, 23, -13, 7, 6, RICE); }, beard: (c) => { for (const s of [-1, 1]) line(c, smooth([0, 9, s * 9, 10, s * 17, 17], 5, false), 3.6, INK); }, print: (c) => { for (let i = 0; i < 4; i++) for (const s of [-1, 1]) fill(c, moon(s * 11, -74 + i * 18, 8, s > 0 ? 0 : Math.PI), RICE); for (let i = 0; i < 4; i++) fill(c, ring(0, -78 + i * 18, 2.6), GOLD); } },
  ding: { coat: RED, wide: 33, k: 0.86, head: (c) => { line(c, ring(0, -28, 11, 8, 14), 4, RICE, 1, true); fill(c, smooth([-12, -24, -13, -34, 0, -42, 13, -34, 12, -24, 0, -20], 5), H); }, print: (c) => { fill(c, ring(0, -52, 21, 21), GOLD); fill(c, box(-7, -59, 14, 14), RED); for (let i = 0; i < 4; i++) { const a = (i / 4) * TAU + 0.78; fill(c, drop(Math.cos(a) * 10, -52 + Math.sin(a) * 10, 9, 5, a), RED); } } },
  ding2: { coat: '#a81c26', wide: 33, k: 0.86, head: (c) => { for (const s of [-1, 1]) { line(c, ring(s * 16, -26, 8, 8, 14), 4, RICE, 1, true); fill(c, ring(s * 16, -26, 8, 8), H); fill(c, ring(s * 19, -36, 4, 6), H); } }, print: (c) => { fill(c, ring(0, -52, 21, 21), SNOW); fill(c, box(-7, -59, 14, 14), RED); for (let i = 0; i < 4; i++) { const a = (i / 4) * TAU; fill(c, drop(Math.cos(a) * 10, -52 + Math.sin(a) * 10, 9, 5, a), RED); } } },
  fu: { coat: WINE, wide: 50, back: (c) => { for (const s of [-1, 1]) sheet(c, ring(s * 29, 4, 9, 13), RICE, 1); }, head: (c) => { cap(c, smooth([-26, -10, -22, -28, 0, -34, 22, -28, 26, -10, 12, -22, -12, -22], 5), INK); }, print: (c) => { curl(c, -17, -50, 13, RICE, 4); curl(c, 17, -50, 13, RICE, 4, -1); bloom(c, 0, -28, 12, 6, GOLD); line(c, [-16, -80, 0, -73, 16, -80], 4, GOLD); } },
  ling: { coat: '#dd4a3c', wide: 35, k: 0.92, back: (c) => { for (const s of [-1, 1]) cap(c, ring(s * 22, -27, 12, 12)); }, head: (c) => { cap(c, fringe); for (const s of [-1, 1]) { fill(c, ring(s * 22, -27, 4), RICE); line(c, [s * 25, -14, s * 28, 6], 3, GOLD); fill(c, ring(s * 28, 11, 6, 6), GOLD); } }, print: (c) => { for (const [x, y] of [[-15, -62], [15, -62], [0, -44], [-20, -30], [20, -30]]) bloom(c, x, y, 9, 5, RICE); } },
  boss: { coat: WINE, wide: 52, long: true, head: (c) => { cap(c, soft(-33, -36, 66, 22, 10), INK); for (let i = 0; i < 6; i++) fill(c, moon(-25 + i * 10, -25, 6, -Math.PI / 2), GOLD); }, beard: (c) => { fill(c, smooth([-22, 8, 0, 14, 22, 8, 16, 30, 0, 36, -16, 30], 5), INK); fill(c, moon(0, 12, 7, Math.PI / 2), RICE); }, print: (c) => { fill(c, soft(-28, -64, 56, 36, 4), GOLD); fill(c, box(-24, -60, 48, 28), WINE); for (let i = 0; i < 4; i++) { const x = -17 + i * 11; line(c, [x, -60, x, -32], 2, GOLD); fill(c, ring(x, -54 + (i % 2) * 5, 4.4, 3.2, 10), RICE); fill(c, ring(x, -40 + (i % 3) * 2, 4.4, 3.2, 10), RICE); } } },
  mei: { coat: RED, wide: 29, long: true, back: (c) => { cap(c, smooth([-28, 14, -31, -20, -14, -46, 14, -46, 31, -20, 28, 14], 5)); }, head: (c) => { cap(c, smooth([-27, 0, -26, -20, 0, -30, 26, -20, 27, 0, 20, -14, 0, -21, -20, -14], 5)); bloom(c, -20, -30, 13, 6, RICE); bloom(c, -20, -30, 7, 6, GOLD); }, print: (c) => { line(c, smooth([-6, -84, 10, -64, -8, -42, 12, -14], 6, false), 3.4, RICE); for (const [x, y, a] of [[9, -66, 0.3], [-7, -45, 2.8], [8, -30, 0.4], [2, -76, 3]]) fill(c, drop(x, y, 13, 8, a), RICE); bloom(c, -11, -58, 9, 5, RICE); bloom(c, 13, -46, 8, 5, RICE); } },
  shu: { coat: '#b22a34', wide: 33, long: true, specs: true, head: (c) => { for (const s of [-1, 1]) { const p = smooth([s * 20, -24, s * 40, -31, s * 50, -25, s * 40, -19], 4); cap(c, p, INK); } cap(c, smooth([-26, -10, -24, -26, -14, -30, -12, -42, 12, -42, 14, -30, 24, -26, 26, -10, 0, -15], 4), INK); fill(c, soft(-6, -30, 12, 9, 2), GOLD); }, print: (c) => { sheet(c, [-20, -56, 0, -51, 20, -56, 20, -28, 0, -23, -20, -28], RICE, 2); line(c, [0, -51, 0, -23], 2.4, WINE); for (let i = 0; i < 3; i++) for (const s of [-1, 1]) line(c, [s * 15, -48 + i * 7, s * 5, -45.5 + i * 7], 2, WINE); } },
};
const BLUE = '#2b6ca3', COATS = [BLUE, '#1f8a80', '#d18a1e', '#7a5aa0', '#4f7f3c', '#5a6a78'];
const HATS: ((c: Pen) => void)[] = [
  (c) => { cap(c, smooth([-28, -8, -26, -28, 0, -38, 26, -28, 28, -8, 0, -13], 5), NIGHT); teeth(c, -24, -14, 24, -14, 8, 8, RICE); line(c, ring(0, -42, 8), 4, RICE, 1, true); fill(c, ring(0, -42, 8), GOLD); },
  (c) => { cap(c, smooth([-27, -8, -24, -28, 0, -34, 24, -28, 27, -10, 42, -8, 40, -2, 0, -12], 4), NIGHT); fill(c, moon(0, -22, 8, -1.57), RICE); },
  (c) => { cap(c, fringe, INK); for (const s of [-1, 1]) { cap(c, limb([s * 26, -10, s * 34, 8, s * 30, 26], 11, 5), INK); fill(c, ring(s * 27, -7, 5), GOLD); } },
  (c) => { cap(c, soft(-32, -34, 64, 20, 9), INK); for (const s of [-1, 1]) cap(c, ring(s * 29, -2, 7, 13), INK); },
  (c) => { cap(c, [-28, -8, -30, -24, -20, -24, -18, -38, -8, -30, 0, -44, 8, -30, 18, -38, 20, -24, 30, -24, 28, -8, 14, -17, 0, -13, -14, -17], INK); },
  (c) => { cap(c, smooth([-40, -14, -20, -20, -16, -38, 16, -38, 20, -20, 40, -14, 0, -9], 5), INK); line(c, [-17, -22, 17, -22], 4, GOLD); },
];
COATS.forEach((coat, i) => { LOOKS['p' + i] = { coat, wide: 34, head: HATS[i], print: (c) => { flake(c, 0, -46, 21, RICE); } }; });

const eyes = (c: Pen, side: number, sly: boolean): void => {
  for (const s of [-1, 1]) { if (sly) { fill(c, ring(s * 11 + side * 3, 0, 5.4, 4.4, 14), INK); fill(c, ring(s * 11 + side * 5, -1, 1.8), RICE); line(c, [s * 17, -7, s * 6, -12], 2.6, INK); } else { fill(c, moon(s * 11, 3, 7, -Math.PI / 2, 0.5), INK); } bloom(c, s * 18, 11, 5.4, 5, RED); }
};
/** up: head high, a word was kept. low: hunched, eyes to the side, somebody has changed his mind. */
function person(c: Pen, q: Look, low: boolean): void {
  const k = q.k ?? 1; c.save(); c.scale(k, k * (low ? 0.94 : 1)); const w = q.wide, top = low ? -84 : -92, hem = q.long ? 1.12 : 0.92, leg = q.long ? -8 : -18;
  for (const s of [-1, 1]) sheet(c, smooth([s * 6, leg - 8, s * 24, leg - 8, s * 27, -7, s * 34, 0, s * 5, 0], 3), INK, 1);
  const arm = (s: number): Path => (low ? limb(smooth([s * (w - 6), top + 10, s * (w + 9), top + 30, s * 13, top + 24], 5, false), 20, 14) : limb(smooth([s * (w - 7), top + 10, s * (w + 11), top + 34, s * (w + 5), top + 58], 5, false), 20, 15));
  const body = smooth([-w * 0.55, top, w * 0.55, top, w, top + 14, w * 1.02, top + 44, w * hem, leg - 2, 0, leg + 4, -w * hem, leg - 2, -w * 1.02, top + 44, -w, top + 14], 5);
  for (const s of [-1, 1]) { line(c, arm(s), 5, RICE, 1, true); } line(c, body, 5, RICE, 1, true); if (!low) for (const s of [-1, 1]) fill(c, arm(s), q.coat); sheet(c, body, q.coat, 0); c.save(); if (low) c.translate(0, 6); if (w > 40) c.translate(0, 0); q.print(c); c.restore();
  teeth(c, -w * hem + 4, leg - 4, w * hem - 4, leg - 4, Math.round(w / 5), 9, RICE); if (low) for (const s of [-1, 1]) { line(c, arm(s), 3, RICE, 1, true); fill(c, arm(s), q.coat); }
  c.translate(low ? 7 : 0, low ? -102 : -117); if (low) c.rotate(0.1); q.back?.(c); const f = smooth([-25, -8, -18, -24, 0, -28, 18, -24, 25, -8, 22, 12, 10, 23, -10, 23, -22, 12], 6); line(c, f, 5, q.coat, 1, true); fill(c, f, RICE); eyes(c, low ? 1 : 0, low); q.beard?.(c); if (q.specs) for (const s of [-1, 1]) line(c, ring(s * 11, 1, 9.5, 9, 18), 2.4, INK, 1, true);
  if (!q.beard) { if (low) line(c, [-3, 14, 8, 13], 3, RED); else fill(c, moon(0, 9, 9, Math.PI / 2, 0.6), RED); } q.head(c); c.restore();
}
const names = Object.keys(LOOKS);
for (const n of names) { for (const p of ['up', 'low']) add(`b_${n}_${p}`, 156, 180, (c) => { c.translate(78, 174); person(c, LOOKS[n], p === 'low'); }, 1.6); add('h_' + n, 110, 110, (c) => { sheet(c, wavy(55, 53, 47, 16, 5), n[0] === 'p' && n.length === 2 ? SNOW : GOLD, 3); fill(c, ring(55, 53, 43, 43, 32), RICE); inside(c, ring(55, 53, 43, 43, 32), () => { const k = LOOKS[n].k ?? 1; c.translate(55, 58 + 117 * 0.94); c.scale(0.94 / k, 0.94 / k); person(c, LOOKS[n], false); }); }, 1.6); }
export const nameOf = (who: Who | number, twin = false): string => (typeof who === 'number' ? 'p' + who : twin ? 'ding2' : who);

// ───────── Lanterns: every stall has its own shape ─────────

const glow = (c: Pen, x: number, y: number, r: number): void => { for (const k of [1, 0.8, 0.6]) fill(c, ring(x, y, r * k, r * k, 28), GOLD, 0.13); };
function lantern(c: Pen, k: number, lit = true): void {
  const paper = lit ? RED : '#8d7f86', cutc = lit ? GOLD : RICE, tail = (x: number, y: number, n = 3): void => { for (let i = 0; i < n; i++) line(c, [x + (i - (n - 1) / 2) * 6, y, x + (i - (n - 1) / 2) * 7, y + 17], 3, cutc); };
  line(c, [0, -58, 0, -38], 3.4, INK); if (k === 0) { fill(c, box(-13, -41, 26, 8), INK); sheet(c, ring(0, -4, 36, 31, 28), paper, 2); for (const r of [12, 26]) for (const s of [-1, 1]) line(c, ring(0, -4, r, 30, 12, s > 0 ? -1.3 : 1.84, s > 0 ? 1.3 : 4.44), 2.4, cutc, 0.8); bloom(c, 0, -4, 13, 6, cutc); fill(c, box(-13, 25, 26, 8), INK); tail(0, 34); }
  else if (k === 1) { fill(c, box(-10, -41, 20, 7), INK); sheet(c, soft(-20, -36, 40, 66, 14), paper, 2); for (let i = 0; i < 5; i++) fill(c, moon(0, -22 + i * 11, 12, Math.PI / 2, 0.45), cutc); fill(c, box(-10, 28, 20, 7), INK); tail(0, 36, 2); }
  else if (k === 2) { fill(c, box(-30, -42, 60, 7), INK); sheet(c, box(-27, -36, 54, 58), paper, 2); line(c, box(-20, -29, 40, 44), 3, cutc, 1, true); flake(c, 0, -7, 17, cutc); fill(c, box(-30, 21, 60, 7), INK); tail(-20, 29, 2); tail(20, 29, 2); }
  else if (k === 3) { for (let i = 0; i < 3; i++) { sheet(c, ring(0, -28 + i * 25, 23 - i * 2, 12, 20), paper, 2); teeth(c, -13, -24 + i * 25, 13, -24 + i * 25, 4, 8, cutc); } tail(0, 34); }
  else { const o: number[] = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i / 10) * TAU, r = i % 2 ? 18 : 40; o.push(Math.cos(a) * r, -4 + Math.sin(a) * r); } sheet(c, o, paper, 2); bloom(c, 0, -4, 17, 5, cutc, -Math.PI / 2); tail(-19, 32, 2); tail(19, 32, 2); }
}
for (let k = 0; k < 5; k++) { add('l_' + k, 100, 130, (c) => { c.translate(50, 66); glow(c, 0, -4, 48); lantern(c, k); }, 1.6); add('l_' + k + '_off', 100, 130, (c) => { c.translate(50, 66); lantern(c, k, false); }, 1.6); }

// ───────── What there is to eat ─────────

const ITEM: ((c: Pen) => void)[] = [
  (c) => { sheet(c, smooth([-14, 6, -9, -6, 0, -10, 9, -6, 14, 6, 0, 10], 5), '#fffaf0', 2); line(c, smooth([-12, 4, -8, -4, 0, -7, 8, -4, 12, 4], 4, false), 1.8, WINE, 0.8); for (const x of [-6, 0, 6]) line(c, [x, -6 + Math.abs(x) * 0.35, x * 0.8, 0], 1.6, WINE, 0.7); },
  (c) => { for (let i = 0; i < 3; i++) line(c, smooth([-9, -4 - i * 2, -3, -8 - i, 3, -4 - i * 2, 9, -7 - i], 4, false), 2.4, GOLD); fill(c, smooth([-13, -3, 13, -3, 9, 9, -9, 9], 3), RED); teeth(c, -9, 5, 9, 5, 4, 5, RICE); },
  (c) => { for (const x of [-6, 0, 6]) fill(c, ring(x, -5, 4.2, 4.2, 12), '#fffaf0'); fill(c, smooth([-13, -3, 13, -3, 9, 9, -9, 9], 3), '#3f78a3'); fill(c, moon(0, 1, 6, Math.PI / 2), RICE); },
  (c) => { fill(c, ring(0, -4, 11, 4, 16), GOLD); fill(c, smooth([-13, -4, 13, -4, 11, 9, -11, 9], 3), WINE); for (const s of [-1, 1]) line(c, [s * 12, -1, s * 16, 1], 3, WINE); teeth(c, -8, 6, 8, 6, 3, 6, GOLD); },
  (c) => { sheet(c, smooth([-14, 3, -8, -6, 4, -8, 14, -2, 8, 7, -6, 8], 5), '#b5432f', 1); fill(c, smooth([1, -7, 13, -2, 8, 5, 3, 2], 4), GOLD); },
];
ITEM.forEach((f, k) => add('i_' + k, 36, 28, (c) => { c.translate(18, 15); f(c); }, 2));

// ───────── Stalls: one row each, 690 by 150 ─────────

const AWN = [RED, WINE, '#2f6690', '#a81c26', '#3c7ca8'];
function stall(c: Pen, k: number, on: boolean): void {
  const p = soft(8, 14, 674, 126, 14); if (on) { line(c, p, 14, GOLD, 1, true); } sheet(c, p, RICE, 5); fill(c, soft(16, 60, 658, 72, 10), on ? '#ffe6ae' : '#f3e2c2');
  // The roof: a strip with a scalloped rim and holes of its own.
  const roof: number[] = [2, 4, 688, 4, 688, 40], n = 14; for (let i = 0; i < n; i++) for (let j = 0; j <= 6; j++) { const a = (j / 6) * Math.PI, w = 686 / n; roof.push(688 - i * w - w / 2 + (Math.cos(a) * w) / 2, 40 + Math.sin(a) * 15); } sheet(c, roof, AWN[k], 4);
  for (let i = 0; i < n; i++) { const x = 2 + (686 / n) * (i + 0.5); if (k === 0) fill(c, moon(x, 36, 13, Math.PI / 2), RICE); else if (k === 1) { line(c, smooth([x - 14, 34, x - 5, 28, x + 5, 38, x + 14, 32], 4, false), 3.4, RICE); } else if (k === 2) flake(c, x, 34, 12, RICE); else if (k === 3) { for (const d of [-8, 0, 8]) fill(c, drop(x + d, 46, 18, 7, -Math.PI / 2 + d * 0.02), RICE); } else bloom(c, x, 35, 12, 5, RICE, -1.57); }
  fill(c, box(2, 10, 686, 4), GOLD); line(c, [156, 66, 156, 128], 2.6, AWN[k], 0.35);
}
for (let k = 0; k < 5; k++) { add('s_' + k, 690, 150, (c) => stall(c, k, false)); add('s_' + k + '_on', 690, 150, (c) => stall(c, k, true)); }
/** How a stall shares: shared, three together, one alone. */
const man = (c: Pen, x: number, y: number, k: number, color: string): void => at(c, x, y, k, () => { fill(c, ring(0, -22, 7.5, 7.5, 16), color); fill(c, smooth([-11, 0, -9, -12, 0, -15, 9, -12, 11, 0], 4), color); });
add('g_split', 96, 40, (c) => { man(c, 16, 36, 1, WINE); man(c, 40, 36, 1, WINE); line(c, [58, 32, 68, 8], 3.4, WINE); at(c, 82, 24, 0.8, () => ITEM[0](c)); }, 2); add('g_three', 96, 40, (c) => { for (const x of [16, 40, 64]) man(c, x, 36, 1, WINE); fill(c, [78, 20, 90, 8, 92, 11, 80, 32, 72, 24, 75, 21], '#3f7a45'); }, 2); add('g_one', 96, 40, (c) => { man(c, 24, 36, 1.05, WINE); line(c, ring(24, 20, 19, 19, 24), 3, RED, 1, true); fill(c, [48, 20, 58, 8, 60, 11, 51, 32, 43, 24, 45, 21], '#3f7a45'); man(c, 80, 36, 0.8, '#c9b9a0'); line(c, [70, 8, 92, 36], 3.6, RED); }, 2);

// ───────── The market around the stalls ─────────

const house = (c: Pen, x: number, y: number, w: number, h: number, color: string, seed: number): void => {
  fill(c, box(x, y - h, w, h), color); const e = 26; fill(c, smooth([x - e, y - h + 6, x - e * 0.4, y - h - 6, x + w * 0.2, y - h - 44, x + w * 0.8, y - h - 44, x + w + e * 0.4, y - h - 6, x + w + e, y - h + 6], 5), color); fill(c, smooth([x - e, y - h + 2, x - e * 0.4, y - h - 10, x + w * 0.2, y - h - 48, x + w * 0.8, y - h - 48, x + w + e * 0.4, y - h - 10, x + w + e, y - h + 2, x + w * 0.76, y - h - 32, x + w * 0.24, y - h - 32], 5), RICE, 0.85);
  const n = Math.max(1, Math.floor(w / 90)); for (let i = 0; i < n; i++) for (let j = 0; j < Math.floor(h / 130); j++) { const a = x + (w / n) * (i + 0.5) - 24, b = y - h + 34 + j * 122; const lit = rnd(seed + i * 3 + j * 7) > 0.35; fill(c, box(a, b, 48, 62), lit ? GOLD : '#16304a', lit ? 0.85 : 1); line(c, [a + 24, b, a + 24, b + 62], 4, color); line(c, [a, b + 31, a + 48, b + 31], 4, color); if (lit) bloom(c, a + 24, b + 31, 14, 6, color); }
};
function market(c: Pen, w: number, h: number): void {
  const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#1b3550'); g.addColorStop(0.7, '#35607f'); g.addColorStop(1, '#5d8aa6'); fill(c, box(0, 0, w, h), g); fill(c, ring(w * 0.8, 130, 58, 58, 40), RICE, 0.9); fill(c, ring(w * 0.8 + 18, 118, 50, 50, 40), '#223f5c');
  for (let i = 0; i < 9; i++) house(c, i * 190 - 50, h - 60, 130 + rnd(i) * 40, 300 + rnd(i + 9) * 240, '#1a3049', i * 5); for (let i = 0; i < 8; i++) house(c, i * 220 - 90, h - 20, 160, 170 + rnd(i + 30) * 120, '#142640', i * 11 + 3);
  for (let i = 0; i < 46; i++) flake(c, rnd(i * 3.1) * w, rnd(i * 5.3) * h, 8 + rnd(i * 7.7) * 17, RICE, 0.22 + rnd(i) * 0.35, rnd(i * 2) * 2);
  const snow: number[] = [0, h, 0, h - 70]; for (let i = 0; i <= 16; i++) snow.push((w * i) / 16, h - 66 - Math.sin(i * 1.3) * 16); snow.push(w, h); fill(c, snow, SNOW); fill(c, snow.map((v, i) => (i % 2 ? v + 26 : v)), RICE);
}
add('market', 1600, 900, market, 1); add('wall', 1600, 900, (c, w, h) => { fill(c, box(0, 0, w, h), WINE); for (let j = 0; j < 6; j++) for (let i = 0; i < 10; i++) { const x = i * 170 + (j % 2 ? 85 : 0), y = j * 170 + 30; bloom(c, x, y, 40, 8, '#a11d29', i + j); for (let k = 0; k < 4; k++) fill(c, moon(x, y, 58, k * 1.57 + 0.78, 0.18), '#a11d29'); } }, 1);

// ───────── Paper things ─────────

const plate = (w: number, h: number, on: boolean) => (c: Pen): void => { const p = soft(5, 4, w - 11, h - 13, 16); if (on) { fill(c, soft(0, 0, w - 1, h - 5, 19), GOLD); } sheet(c, p, on ? RED : RICE, 5); const f = on ? RICE : RED, q = soft(13, 12, w - 27, h - 29, 10); line(c, q, 2.6, f, 0.55, true); for (const [x, y, a] of [[22, 20, 0.78], [w - 24, 20, 2.36], [22, h - 26, -0.78], [w - 24, h - 26, -2.36]]) fill(c, moon(x, y, 7, a + Math.PI), f); };
for (const [n, w, h] of [['btn', 320, 92], ['small', 110, 90], ['tile', 210, 200], ['card', 640, 190]] as [string, number, number][]) { add(n, w, h, n === 'tile' || n === 'card' ? plate(w, h, false) : plate(w, h, false)); add(n + '_on', w, h, n === 'tile' || n === 'card' ? (c: Pen): void => { fill(c, soft(0, 0, w - 1, h - 5, 19), RED); sheet(c, soft(9, 8, w - 19, h - 21, 12), '#ffe9b8', 1); } : plate(w, h, true)); }
add('panel', 660, 760, (c, w, h) => { sheet(c, soft(6, 6, w - 14, h - 18, 24), RICE, 7); line(c, soft(20, 20, w - 42, h - 46, 16), 4, RED, 1, true); for (const [x, y, a] of [[44, 44, 0], [w - 46, 44, 1.57], [w - 46, h - 52, 3.14], [44, h - 52, -1.57]]) { bloom(c, x, y, 18, 6, RED, a); } teeth(c, 80, 21, w - 80, 21, 26, -9, RED); teeth(c, w - 80, h - 27, 80, h - 27, 26, -9, RED); });
add('strip', 680, 104, (c, w, h) => { const p: number[] = []; for (let i = 0; i <= 20; i++) p.push(6 + ((w - 14) * i) / 20, i % 2 ? 6 : 10); for (let i = 20; i >= 0; i--) p.push(6 + ((w - 14) * i) / 20, i % 2 ? h - 10 : h - 14); sheet(c, p, RICE, 4); });
add('head', 700, 128, (c, w) => { const p: number[] = [4, 4, w - 4, 4, w - 4, 96]; for (let i = 14; i > 0; i--) { const s = (w - 8) / 14; p.push(4 + s * (i - 0.5), 118, 4 + s * (i - 1), 96); } sheet(c, p, RED, 4); teeth(c, 20, 100, w - 20, 100, 28, 7, GOLD); });
add('bubble', 92, 96, (c) => { const p = smooth([12, 10, 46, 5, 80, 10, 87, 38, 80, 66, 54, 71, 46, 90, 36, 71, 12, 66, 5, 38], 5); line(c, p, 5, INK, 0.4, true); fill(c, p, RICE); line(c, p, 2.6, RED, 0.7, true); }, 1.6);
add('flower', 60, 60, (c) => { sheet(c, wavy(30, 29, 21, 8, 6), RED, 2); bloom(c, 30, 29, 18, 8, GOLD); }, 2); add('knot', 110, 130, (c) => { line(c, [55, 4, 55, 24], 5, GOLD); for (const [x, y] of [[55, 34], [34, 55], [76, 55], [55, 76]]) line(c, [x, y - 17, x + 17, y, x, y + 17, x - 17, y], 7, RED, 1, true); fill(c, [55, 46, 64, 55, 55, 64, 46, 55], GOLD); for (let i = -2; i <= 2; i++) line(c, [55 + i * 3, 94, 55 + i * 5, 124], 4, RED); }, 2);
add('full', 140, 130, (c) => { for (let i = 0; i < 3; i++) line(c, smooth([44 + i * 26, 46, 38 + i * 26, 34, 50 + i * 26, 22, 44 + i * 26, 8], 5, false), 5, RICE); fill(c, ring(70, 56, 54, 14, 30), '#fffaf0'); for (const x of [-26, 0, 26]) at(c, 70 + x, 52 - (x ? 0 : 6), 1.1, () => ITEM[0](c)); sheet(c, smooth([14, 58, 126, 58, 104, 108, 90, 116, 50, 116, 36, 108], 4), RED, 3); for (let i = 0; i < 4; i++) fill(c, moon(38 + i * 21, 78, 11, Math.PI / 2), GOLD); }, 1.6);
add('rice', 60, 50, (c) => { fill(c, smooth([10, 24, 20, 10, 30, 6, 40, 10, 50, 24], 5), '#fffaf0'); fill(c, smooth([6, 22, 54, 22, 44, 44, 16, 44], 4), '#3f78a3'); fill(c, moon(30, 28, 9, Math.PI / 2), RICE); }, 2);
add('t_book', 130, 110, (c) => { at(c, 66, 54, 1, () => { sheet(c, soft(-40, -42, 80, 86, 5), WINE, 4); fill(c, soft(-30, -34, 62, 70, 3), RICE); for (let i = 0; i < 4; i++) { line(c, [-20, -22 + i * 15, 4, -22 + i * 15], 4, RED); line(c, [12, -22 + i * 15, 22, -22 + i * 15], 4, NIGHT); } for (let i = 0; i < 4; i++) line(c, [-42, -30 + i * 20, -34, -30 + i * 20], 3, GOLD); }, -0.1); }, 1.6);
add('t_bowl', 130, 110, (c) => { fill(c, ring(65, 38, 50, 13, 30), '#fffaf0'); for (const x of [-22, 0, 22]) at(c, 65 + x, 35, 1, () => ITEM[0](c)); sheet(c, smooth([12, 40, 118, 40, 96, 88, 82, 98, 48, 98, 34, 88], 4), '#2f6690', 3); flake(c, 65, 68, 19, RICE); }, 1.6);
add('t_stool', 130, 110, (c) => { for (const s of [-1, 1]) sheet(c, [65 + s * 28, 40, 65 + s * 42, 40, 65 + s * 52, 102, 65 + s * 40, 102], WINE, 2); sheet(c, soft(12, 26, 106, 20, 9), RED, 3); line(c, [34, 76, 96, 76], 7, WINE); for (let i = 0; i < 6; i++) fill(c, moon(26 + i * 16, 33, 6, Math.PI / 2), GOLD); }, 1.6);
const knob = (name: string, sign: (c: Pen) => void): void => { for (const on of [false, true]) add('k_' + name + (on ? '_on' : ''), 110, 110, (c) => { sheet(c, wavy(55, 53, 44, 14, 5), on ? RED : RICE, 4); line(c, ring(55, 53, 38, 38, 30), 2.6, on ? GOLD : RED, 0.7, true); c.translate(55, 53); c.fillStyle = on ? RICE : WINE; sign(c); }); };
const sign = (c: Pen): string => c.fillStyle as string;
knob('pause', (c) => { const f = sign(c); fill(c, soft(-14, -17, 10, 34, 3), f); fill(c, soft(4, -17, 10, 34, 3), f); }); knob('book', (c) => { const f = sign(c); line(c, [-22, -13, 0, -7, 22, -13, 22, 13, 0, 19, -22, 13], 4, f, 1, true); line(c, [0, -7, 0, 19], 4, f); }); knob('back', (c) => { const f = sign(c); line(c, [8, -16, -10, 0, 8, 16], 7, f); });
add('finger', 100, 124, (c) => { const p = smooth([38, 10, 50, 6, 58, 14, 60, 56, 84, 66, 88, 92, 74, 118, 40, 118, 22, 92, 14, 74, 26, 68, 38, 78], 5); line(c, p, 10, RED, 1, true); fill(c, p, '#fffaf0'); fill(c, moon(49, 16, 7, -1.57), RED); line(c, [60, 60, 60, 74], 3, RED, 0.6); line(c, [72, 64, 72, 76], 3, RED, 0.6); }, 2);
add('lock', 60, 60, (c) => { line(c, ring(30, 24, 11, 13, 16, Math.PI, Math.PI * 2), 6, WINE); fill(c, soft(13, 25, 34, 26, 6), WINE); fill(c, ring(30, 37, 4, 4), RICE); }, 2); add('tick', 60, 60, (c) => { fill(c, [8, 32, 16, 24, 26, 34, 46, 10, 54, 16, 27, 50], '#3f7a45'); }, 2); add('cross', 60, 60, (c) => { line(c, [16, 16, 44, 44], 9, RED); line(c, [44, 16, 16, 44], 9, RED); }, 2);
add('here', 60, 46, (c) => { fill(c, [4, 4, 56, 4, 30, 42], RICE); fill(c, [13, 9, 47, 9, 30, 34], '#2b6ca3'); }, 2); add('shade', 120, 30, (c) => { fill(c, ring(60, 15, 56, 12, 30), INK, 0.25); }); add('peanut', 40, 30, (c) => { fill(c, smooth([4, 16, 10, 5, 20, 10, 30, 5, 36, 16, 30, 26, 20, 20, 10, 26], 5), '#d9a05a'); for (const x of [11, 29]) line(c, [x - 3, 12, x + 3, 18], 2, WINE, 0.6); }, 2); add('note', 300, 96, (c, w, h) => { sheet(c, soft(4, 4, w - 10, h - 12, 12), '#fff7e6', 3); line(c, soft(4, 4, w - 10, h - 12, 12), 2.4, RED, 0.35, true); }); add('lit', 40, 50, (c) => { fill(c, ring(20, 24, 16, 14, 20), GOLD); fill(c, moon(20, 22, 8, 1.57), RED); line(c, [20, 2, 20, 11], 3, GOLD); line(c, [20, 38, 20, 47], 3, GOLD); }, 2); add('unlit', 40, 50, (c) => { line(c, ring(20, 24, 14, 12, 20), 3, RICE, 0.7, true); line(c, [20, 2, 20, 11], 3, RICE, 0.7); }, 2);

// ───────── The big window flower of the title, the last picture, the cover ─────────

const put = (c: Pen, n: string, x: number, y: number, k: number, low = false, flip = 1): void => at(c, x, y, k, () => person(c, LOOKS[n], low), 0, flip);
function rose(c: Pen, x: number, y: number, r: number): void { at(c, x, y, r / 200, () => { sheet(c, wavy(0, 0, 184, 24, 14), RED, 6); for (let i = 0; i < 24; i++) { const a = (i / 24) * TAU; fill(c, drop(Math.cos(a) * 152, Math.sin(a) * 152, 26, 18, a), RICE); } line(c, ring(0, 0, 140, 140, 60), 5, RICE, 1, true); for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU + 0.13; fill(c, moon(Math.cos(a) * 118, Math.sin(a) * 118, 18, a, 0.5), RICE); fill(c, ring(Math.cos(a + 0.26) * 124, Math.sin(a + 0.26) * 124, 4), RICE); } fill(c, ring(0, 0, 96, 96, 48), RICE); }); }
export function dumplings(c: Pen, x: number, y: number, k: number): void { at(c, x, y, k, () => { fill(c, ring(0, 14, 78, 20, 40), INK, 0.2); fill(c, ring(0, 8, 78, 22, 40), '#fffaf0'); line(c, ring(0, 8, 78, 22, 40), 4, '#2f6690', 1, true); for (const [a, b] of [[-40, 0], [0, 4], [40, 0], [-22, -18], [22, -18], [0, -34]]) at(c, a, b, 2, () => ITEM[0](c)); }); }
add('rose', 420, 420, (c) => { rose(c, 210, 208, 195); dumplings(c, 210, 226, 1.02); for (const s of [-1, 1]) line(c, smooth([210 + s * 34, 150, 210 + s * 28, 136, 210 + s * 40, 126], 5, false), 5, GOLD); });
/** Everybody at one table; the wall of the dumpling stall. */
export const GROUP: [string, number, number][] = [['boss', 120, 0], ['mei', 224, -14], ['shu', 324, -16], ['liu', 420, -14], ['fu', 524, 0], ['wang', 176, 34], ['ding', 272, 38], ['p0', 366, 40], ['ling', 460, 36]];
add('group', 650, 330, (c) => { for (const [n, x, y] of GROUP) put(c, n, x, 266 + y, 1.18); });
export function cover(c: Pen): void {
  market(c, 1600, 900); fill(c, box(0, 0, 1280, 720), NIGHT, 0.25); rose(c, 640, 330, 300); const g = [['mei', 330, 560, 0], ['shu', 965, 560, 0], ['boss', 180, 640, 0], ['liu', 1110, 630, 1], ['fu', 1200, 700, 0]] as [string, number, number, number][];
  dumplings(c, 640, 380, 2.3); for (const [n, x, y, l] of g) put(c, n, x, y, 1.9, !!l); put(c, 'wang', 420, 700, 2.1); put(c, 'ding', 560, 712, 2); put(c, 'p0', 720, 712, 2.15, true); put(c, 'ling', 880, 706, 2.05); for (const [k, x, y, s] of [[0, 90, 150, 1.6], [2, 250, 110, 1.2], [4, 1050, 110, 1.3], [3, 1200, 160, 1.6]]) at(c, x, y, s, () => { glow(c, 0, -4, 60); lantern(c, k); });
}
add('cover', 1280, 720, (c) => cover(c), 1);

// ───────── Bringing pictures into the engine ─────────

declare const document: { createElement(tag: 'canvas'): { width: number; height: number; getContext(kind: '2d', o?: unknown): Pen & { getImageData(x: number, y: number, w: number, h: number): { data: Uint8ClampedArray } } } };
/** The pixels of a picture, before it goes to the engine. */
export function draw(p: Picture): { width: number; height: number; data: Uint8ClampedArray } { const k = p.scale, e = document.createElement('canvas'), w = Math.ceil(p.w * k), h = Math.ceil(p.h * k); e.width = w; e.height = h; const c = e.getContext('2d', { willReadFrequently: true }); c.scale(w / p.w, h / p.h); p.draw(c, p.w, p.h); return { width: w, height: h, data: c.getImageData(0, 0, w, h).data }; }
const made = new Set<string>();
export const isMade = (n: string): boolean => !!FILES[n] || made.has(n);
/** Makes sure these pictures exist. Files come from assets.images, the rest is drawn once and kept. */
export function ready(ctx: Ctx, list: string[]): void { for (const n of list) { if (isMade(n)) continue; const p = PICTURES[n]; if (!p) continue; made.add(n); paint(ctx).write(n, draw(p), { width: p.w, height: p.h }); } }
