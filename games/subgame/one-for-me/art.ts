// Every picture of the shop, painted here unless a file of the same name lies in assets/. Sweets of coloured glass, a striped wall, big round heads.

import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { both, Brush, circle, fbm, grow, hex, join, lit, melt, mix, noise, oval, poly, rect, rim, shift, step, stick, turn, without, type RGB, type Shape } from './brush';
import { FILES } from './pictures';
import { JARS, type Kind } from './rules';

interface Pic { size: [number, number]; sharp?: number; draw: (b: Brush) => void }
export const PICS: Record<string, Pic> = {};
const at = (w: number, h: number, draw: (b: Brush) => void, sharp?: number): Pic => ({ size: [w, h], sharp: sharp, draw: draw });
export const TINT: Record<Kind, string> = { R: '#e3203c', O: '#ff8419', Y: '#ffcf1f', G: '#23b06c', B: '#2d8fe6', P: '#8a3fc4', H: '#fbf1df', N: '#3a2a2c' };
const DARK = '#5a1430', WOOD = '#fff6ea';

/** Cast glass: dark at the edge, light where the sun leaves it below, one clear gleam above. */
function glass(b: Brush, s: Shape, c: string, o: { gleam?: [number, number, number, number]; deep?: number } = {}): void {
  const base = hex(c), dark = lit(base, -0.42), light = lit(base, 0.5), deep = o.deep ?? 15;
  b.fill(shift(s, 0, -4), '#3a0a20', { alpha: 0.2, soft: 6 });
  b.fill(s, (x, y) => { const d = Math.min(1, Math.max(0, -s(x, y) / deep)), low = Math.max(0, Math.min(1, (-y - x * -0.35 + 6) / 52)); return mix(mix(dark, base, step(0, 1, d)), light, low * 0.75 * step(0.15, 1, d)); }, { soft: 1.2 });
  b.fill(both(grow(s, -5), (x, y) => 6 - y - x * 0.3), '#ffffff', { alpha: 0.13, soft: 12 });
  const g = o.gleam ?? [-15, 20, 14, 7]; b.fill(turn(oval(g[0], g[1], g[2], g[3]), 28, g[0], g[1]), '#ffffff', { alpha: 0.88, soft: 2.5 }); b.fill(circle(g[0] + 22, g[1] + 5, 3.2), '#ffffff', { alpha: 0.8, soft: 1.5 });
}
const SWEET: Record<Kind, (b: Brush) => void> = {
  R: (b) => { glass(b, circle(0, -3, 41), TINT.R); b.fill(join(stick(0, 32, 10, 50, 3.4, 2.6), oval(20, 47, 11, 5)), '#2f8f4c', { soft: 1.2 }); },
  O: (b) => { const s = both(circle(0, 22, 58), rect(0, -14, 120, 74, 16)); glass(b, s, TINT.O, { gleam: [-26, 12, 15, 5.5] }); for (const a of [-52, -18, 18, 52]) b.fill(both(grow(s, -9), turn(stick(0, 14, 0, -60, 1.8), a, 0, 24)), '#fff1c4', { alpha: 0.75, soft: 1.4 }); b.fill(both(both(s, without(circle(0, 22, 58), circle(0, 22, 50))), (_x, y) => y - 10), '#fff1c4', { alpha: 0.5, soft: 2 }); },
  Y: (b) => { glass(b, grow(poly([0, 40, 37, 0, 0, -40, -37, 0]), 10), TINT.Y, { gleam: [-13, 14, 13, 6] }); for (const [x, y] of [[0, 47], [47, 0], [0, -47], [-47, 0]]) b.fill(circle(x * 0.92, y * 0.92, 6), '#ffe77a', { soft: 3, alpha: 0.7 }); },
  G: (b) => { const s = turn(both(circle(-26, 0, 54), circle(26, 0, 54)), -40, 0, 0); glass(b, s, TINT.G, { gleam: [-10, 24, 13, 5.5] }); b.fill(both(grow(s, -6), turn(join(stick(0, -48, 0, 40, 1.8), join(stick(0, -12, 15, 8, 1.4), stick(0, -12, -15, 8, 1.4)), join(stick(0, 8, 12, 25, 1.4), stick(0, 8, -12, 25, 1.4))), -40, 0, 0)), '#d8ffe4', { alpha: 0.7, soft: 1.2 }); },
  B: (b) => { const s = rect(0, 0, 78, 78, 17); glass(b, s, TINT.B, { gleam: [-17, 22, 14, 6] }); for (let i = 0; i < 26; i++) { const x = (noise(i * 3.7, 1) - 0.5) * 100, y = (noise(i * 5.3, 9) - 0.5) * 100; if (grow(s, -7)(x, y) < 0) b.fill(rect(x, y, 4, 4, 1), '#ffffff', { alpha: 0.75, soft: 0.8 }); } },
  P: (b) => { b.fill(join(stick(2, 34, -4, 50, 3.4, 2.6), oval(12, 46, 13, 6)), '#2f8f4c', { soft: 1.2 }); for (const [x, y] of [[0, -32], [-15, -10], [16, -10], [-29, 14], [0, 13], [30, 14]]) glass(b, circle(x, y, 17.5), TINT.P, { gleam: [x - 5, y + 7, 6, 3.4], deep: 9 }); },
  H: (b) => { const s = rect(0, 0, 84, 70, 9); b.fill(shift(s, 0, -4), '#3a0a20', { alpha: 0.24, soft: 6 }); b.fill(s, (x, y) => lit(hex('#fff3dd'), (y / 35) * 0.1 - 0.06 + (fbm(x / 9, y / 9, 3) - 0.5) * 0.12), { soft: 1.4 }); b.fill(both(s, (_x, y) => y + 23), '#dcc09a', { alpha: 0.6, soft: 3 }); for (const [x, y, a] of [[-24, 13, 20], [8, 17, 80], [28, 3, 130], [-9, -8, 40], [-28, -14, 100], [17, -17, 10]]) { b.fill(turn(oval(x, y, 11, 6.5), a, x, y), '#a4632e', { soft: 1.4 }); b.fill(turn(oval(x - 1, y + 1.4, 7, 2.6), a, x, y), '#d89a56', { soft: 2 }); } b.fill(rim(s, 1.6), '#b99a72', { alpha: 0.7, soft: 1 }); },
  N: (b) => { const s: Shape = (x, y) => Math.hypot(x, y) - 40 - 3 * Math.sin(Math.atan2(y, x) * 11); glass(b, s, TINT.N, { gleam: [-16, 19, 11, 4.5] }); for (let i = 0; i < 11; i++) b.fill(both(grow(s, -6), turn(stick(0, 14, 0, 40, 1.8, 1), i * 32.7, 0, 0)), '#a07c6c', { alpha: 0.7, soft: 1.4 }); b.fill(circle(0, 0, 9), '#a07c6c', { alpha: 0.55, soft: 3 }); },
};
for (const k of Object.keys(SWEET) as Kind[]) PICS['s-' + k] = at(108, 108, SWEET[k], 1.7);

// ───────── the shop from opening to closing time ─────────
export const HOURS: [string, string, string][] = [['#d9f2ea', '#f3fbf7', '#ffffff'], ['#cfeadf', '#fff4cf', '#fffbe0'], ['#ffd9c2', '#fff0dd', '#fff2c4'], ['#ffc0b4', '#ffe3cf', '#ffe09a'], ['#e59a9c', '#f8c4a4', '#ffc46a']];
HOURS.forEach(([a, c, sun], i) => {
  PICS['wall' + i] = at(720, 1280, (b) => {
    const A = hex(a), C = hex(c), L = hex(sun);
    b.fill(rect(0, 0, 760, 1320), (x, y) => { const s = Math.abs((((x + 720) / 72) % 1) - 0.5) * 72 - 18, k = Math.max(0, Math.min(1, s + 0.5)), beam = Math.max(0, Math.sin((x * 0.8 + y * 0.62) / 118 + 0.6)) ** 2 * step(-700, 640, y); return mix(mix(A, C, k), L, beam * (0.35 + i * 0.07)); });
  }, 1);
});
/** The counter in front: enamel with a red edge. */
PICS.counter = at(720, 240, (b) => { b.fill(rect(0, -14, 760, 210, 0), (x, y) => lit(hex('#e8344f'), (y + 110) / 900 + (fbm(x / 60, y / 60, 2) - 0.5) * 0.04)); for (let i = -5; i < 6; i++) b.fill(both(rect(0, -14, 760, 210, 0), circle(i * 72, 88, 30)), '#fff6ea', { soft: 1 }); b.fill(rect(0, 100, 760, 34, 4), (_x, y) => lit(hex(WOOD), (y - 100) / 220), { soft: 1 }); b.fill(rect(0, 82, 760, 5), '#5a1430', { alpha: 0.25, soft: 4 }); }, 1);
PICS.shelf = at(700, 40, (b) => { b.fill(rect(0, -10, 690, 16, 6), '#5a1430', { alpha: 0.22, soft: 8 }); b.fill(rect(0, 4, 694, 24, 7), (_x, y) => lit(hex('#fff6ea'), (y - 4) / 160), { soft: 1 }); b.fill(both(rect(0, 4, 694, 24, 7), (_x, y) => y + 1), '#e8344f', { soft: 1 }); });

// ───────── jars ─────────
/** How large a sweet is drawn in a jar of this size. */
export const cellOf = (cols: number, rows: number): number => Math.min(112, 610 / cols, 730 / rows);
for (let c = 4; c <= 7; c++) for (let r = 5; r <= 9; r++) {
  const s = cellOf(c, r), w = c * s + 26, h = r * s + 34, body = melt(20, rect(0, 0, w, h, 34), rect(0, h / 2 + 14, w - 34, 40, 8));
  PICS[`jar-${c}x${r}`] = at(w + 40, h + 90, (b) => { const q = shift(body, 0, -14); b.fill(shift(q, 0, -8), '#5a1430', { alpha: 0.25, soft: 16 }); b.fill(q, (x, y) => mix(hex('#ffffff'), hex('#bfe3e6'), Math.min(1, Math.max(0, 0.5 + q(x, y) / 60 + 0.3))), { alpha: 0.72, soft: 1.5 }); b.fill(rim(q, 5), '#7fb8c4', { alpha: 0.75, soft: 1.5 }); }, 1);
  PICS[`front-${c}x${r}`] = at(w + 40, h + 90, (b) => { const q = shift(body, 0, -14); b.fill(both(rect(-w / 2 + 15, 0, 9, h * 0.72, 5), q), '#ffffff', { alpha: 0.62, soft: 4 }); b.fill(both(rect(w / 2 - 12, -h * 0.1, 5, h * 0.5, 3), q), '#ffffff', { alpha: 0.5, soft: 3 }); b.fill(rect(0, h / 2 + 18, w + 2, 20, 10), '#eefcff', { alpha: 0.9, soft: 1.2 }); b.fill(rim(rect(0, h / 2 + 18, w + 2, 20, 10), 2.4), '#7fb8c4', { alpha: 0.8, soft: 1 }); b.fill(rect(-w * 0.2, h / 2 + 21, w * 0.42, 5, 3), '#ffffff', { soft: 1.5 }); }, 1);
}
const lid = (b: Brush, y: number, w: number, c: string): void => { const s = join(rect(0, y, w, 20, 6), circle(0, y + 17, 9)); b.fill(s, (_x, v) => lit(hex(c), (v - y) / 60), { soft: 1 }); b.fill(rect(-w * 0.2, y + 4, w * 0.36, 4, 2), '#ffffff', { alpha: 0.6, soft: 1.4 }); };
const small = (b: Brush, rows: string[] | null, dress: string): void => {
  const s = melt(8, rect(0, -14, 92, 96, 18), rect(0, 36, 74, 14, 4)); b.fill(shift(s, 0, -4), '#5a1430', { alpha: 0.25, soft: 8 }); b.fill(s, '#e8f8f8', { alpha: 0.9, soft: 1.2 });
  if (rows) { const w = rows[0].length, d = Math.min(84 / w, 84 / rows.length); rows.forEach((l, r) => [...l].forEach((k, c) => { const x = (c - (w - 1) / 2) * d, y = -58 + d / 2 + (rows.length - 1 - r) * d; b.fill(k === 'H' ? rect(x, y, d * 0.9, d * 0.8, 1) : circle(x, y, d * 0.47), TINT[k as Kind], { soft: 1 }); b.fill(circle(x - d * 0.14, y + d * 0.16, d * 0.1), '#ffffff', { alpha: 0.8, soft: 1 }); })); }
  b.fill(rim(s, 3), '#7fb8c4', { alpha: 0.85, soft: 1 }); b.fill(rect(-38, -10, 5, 66, 3), '#ffffff', { alpha: 0.8, soft: 2 }); lid(b, 48, 84, dress);
};
const rowsOf = (i: number): string[] => { const t = JARS[i], out: string[] = []; for (let r = t.rows - 1; r >= 0; r--) out.push(t.jar.map((c) => c[r]).join('')); return out; };
for (let i = 0; i < 30; i++) { PICS['mini' + (i + 1)] = at(116, 150, (b) => small(b, rowsOf(i), '#e8344f'), 2); }
PICS.shut = at(116, 150, (b) => { const s = melt(8, rect(0, -14, 92, 96, 18), rect(0, 36, 74, 14, 4)); b.fill(s, '#c9a9a8', { alpha: 0.75, soft: 1.5 }); lid(b, 48, 84, '#a98386'); b.fill(join(rect(0, -20, 30, 24, 5), rim(circle(0, -6, 10), 4)), '#fff6ea', { soft: 1 }); }, 2);
PICS.empty = at(116, 150, (b) => small(b, null, '#2d8fe6'), 2);

// ───────── bags ─────────
const PAPERS: [string, string][] = [['#fff6ea', '#e8344f'], ['#cdeee2', '#23a06c'], ['#ffe08a', '#e8344f'], ['#cfe2ff', '#2d6fd0'], ['#ecd6ff', '#8a3fc4'], ['#ffd0d8', '#5a1430']];
function bag(b: Brush, [a, c]: [string, string], kind: number, tied: boolean, gold: boolean): void {
  const s = melt(6, poly([-54, 38, 54, 38, 62, -66, -62, -66]), rect(0, -62, 122, 16, 8)), A = gold ? '#ffc93c' : a, C = gold ? '#fff2b0' : c; b.fill(shift(s, 0, -4), '#5a1430', { alpha: 0.28, soft: 8 });
  b.fill(s, (x, y) => lit(hex(A), gold ? 0.35 * Math.sin((x + y) / 17) : x / 600 + (y + 14) / 500), { soft: 1.2 }); const q = grow(s, -4);
  const deco: Shape = kind === 0 ? (x) => Math.abs((((x + 200) / 26) % 1) - 0.5) * 26 - 3 : kind === 1 ? (x, y) => { const u = ((x + 300) % 28) - 14, v = ((y + 300 + (Math.floor((x + 300) / 28) % 2) * 14) % 28) - 14; return Math.hypot(u, v) - 6; } : kind === 2 ? (x, y) => Math.abs((((x + y + 400) / 24) % 1) - 0.5) * 17 - 3 : kind === 3 ? (_x, y) => Math.abs((((y + 200) / 22) % 1) - 0.5) * 22 - 3.4 : kind === 4 ? (x, y) => Math.min(Math.abs((((x + 200) / 30) % 1) - 0.5) * 30, Math.abs((((y + 200) / 30) % 1) - 0.5) * 30) - 2 : (x, y) => { const u = Math.abs(((x + 315) % 30) - 15), v = ((y + 300) % 30) - 15; return Math.hypot(u - 4, v - Math.sqrt(Math.max(0, u)) * 1.4 + 2) - 6; };
  if (!gold) b.fill(both(q, deco), C, { alpha: 0.85, soft: 1 }); b.fill(both(s, (x) => 26 - x), '#5a1430', { alpha: 0.07, soft: 10 });
  if (tied) { const z: number[] = [-50, 40]; for (let i = 0; i <= 8; i++) z.push(-50 + i * 12.5, i % 2 ? 78 : 68); z.push(50, 40, 20, 34, -20, 34); b.fill(poly(z), lit(hex(A), -0.04), { soft: 1.2 }); const r = gold ? '#e8344f' : c; b.fill(rect(0, 36, 62, 9, 4), r, { soft: 1 }); for (const q2 of [-1, 1]) { b.fill(turn(oval(q2 * 23, 42, 20, 10), q2 * 18, 0, 38), (_x, y) => lit(hex(r), (y - 36) / 60), { soft: 1 }); b.fill(stick(q2 * 4, 34, q2 * 22, 8, 5, 3), r, { soft: 1 }); } b.fill(circle(0, 37, 8), lit(hex(r), 0.14), { soft: 1 }); }
  else { b.fill(oval(0, 38, 55, 9), '#5a1430', { alpha: 0.55, soft: 1.2 }); b.fill(both(rim(oval(0, 38, 55, 10), 3), (_x, y) => 40 - y), lit(hex(A), 0.1), { soft: 1 }); }
}
PAPERS.forEach((p, i) => { PICS['bag' + i] = at(150, 170, (b) => bag(b, p, i, false, false), 2); PICS['tied' + i] = at(150, 170, (b) => bag(b, p, i, true, false), 2); });
PICS.gold = at(150, 170, (b) => bag(b, PAPERS[0], 0, true, true), 2);

// ───────── people ─────────
interface Look { skin: string; hair: string; coat: string; mood?: 'calm' | 'glad' | 'full' | 'oops'; old?: boolean; cut: (b: Brush, front: boolean) => void; more?: (b: Brush) => void }
const flat = (b: Brush, s: Shape, c: string | RGB, k = 0.12): void => { const v = typeof c === 'string' ? hex(c) : c; b.fill(s, (_x, y) => lit(v, (y / 90) * k), { soft: 1.2 }); };
const both2 = (f: (q: number) => void): void => { f(-1); f(1); };
function person(b: Brush, o: Look): void {
  const m = o.mood ?? 'calm'; o.cut(b, false); flat(b, melt(16, rect(0, -94, 112, 40, 20), oval(0, -72, 34, 22)), o.coat); flat(b, rect(0, -58, 30, 26, 8), lit(hex(o.skin), -0.12));
  const face = m === 'full' ? melt(14, circle(0, 4, 54), join(circle(-40, -16, 24), circle(40, -16, 24))) : melt(12, circle(0, 6, 54), oval(0, -20, 44, 34)); both2((q) => flat(b, circle(q * 54, -2, 11), o.skin)); b.fill(face, (x, y) => lit(hex(o.skin), y / 700 - (x > 0 ? x / 900 : 0)), { soft: 1.2 });
  both2((q) => b.fill(oval(q * 34, -16, 13, 9), '#ff6f6f', { alpha: 0.42, soft: 9 }));
  const eye = '#38202a'; if (m === 'glad') both2((q) => b.fill(both(rim(circle(q * 21, 0, 9), 4.6), (_x, y) => 1 - y), eye, { soft: 1 })); else if (m === 'oops') both2((q) => { b.fill(circle(q * 21, 4, 9), '#ffffff', { soft: 1 }); b.fill(circle(q * 21 + 3, 3, 5), eye, { soft: 1 }); }); else both2((q) => { b.fill(oval(q * 21, 3, 6, 8), eye, { soft: 1 }); b.fill(circle(q * 21 - 2, 6, 2.2), '#ffffff', { soft: 0.8 }); });
  if (m === 'full') b.fill(oval(0, -20, 6, 4), '#a8323e', { soft: 1 }); else if (m === 'glad') { const q = both(circle(0, -14, 15), (_x, y) => y + 14); b.fill(q, '#a8323e', { soft: 1 }); b.fill(both(q, circle(0, -32, 11)), '#ff8d86', { soft: 1 }); } else if (m === 'oops') b.fill(rim(both(oval(0, -25, 11, 6), (_x, y) => -25 - y), 3), eye, { soft: 1 }); else b.fill(both(rim(circle(0, -13, 11), 3.4), (_x, y) => y + 17), '#a8323e', { soft: 1 });
  b.fill(oval(0, -7, 5, 3.4), lit(hex(o.skin), -0.18), { soft: 2 }); if (o.old) both2((q) => b.fill(both(rim(circle(q * 40, -4, 12), 1.8), (x) => 40 - q * x), '#8a5a4a', { alpha: 0.6, soft: 1 }));
  o.cut(b, true); o.more?.(b);
}
const cap = (y: number, r = 57): Shape => both(circle(0, 8, r), (_x, v) => y - v);
const glasses = (b: Brush, c: string, r = 14): void => { both2((q) => { b.fill(circle(q * 21, 3, r), '#ffffff', { alpha: 0.28, soft: 1 }); b.fill(rim(circle(q * 21, 3, r), 3.6), c, { soft: 1 }); }); b.fill(rect(0, 5, 14, 3.4, 1), c, { soft: 1 }); };
const child = (mood: Look['mood']): Look => ({ skin: '#ffd9b8', hair: '#3b2430', coat: '#23a06c', mood: mood, cut: (b, f) => { if (!f) { flat(b, melt(14, circle(0, 12, 64), rect(0, -26, 116, 56, 24)), '#3b2430'); return; } flat(b, melt(5, cap(30, 60), poly([-58, 34, -58, -2, -40, 22, -26, 14, -6, 28, 14, 14, 30, 26, 46, 8, 58, 0, 58, 34])), '#3b2430', 0.3); b.fill(turn(rect(38, 38, 30, 9, 4), -24, 38, 38), '#ffc93c', { soft: 1 }); }, more: (b) => { flat(b, melt(4, rect(0, -96, 62, 40, 8), rect(-24, -72, 8, 24, 3), rect(24, -72, 8, 24, 3)), '#fff6ea'); b.fill(circle(0, -90, 7), '#e8344f', { soft: 1 }); if (mood === 'full') b.fill(circle(52, -46, 5), '#e8344f', { soft: 1 }); } });
for (const m of ['calm', 'glad', 'full', 'oops'] as const) PICS['xm-' + m] = at(220, 230, (b) => person(b, child(m)), 2);
const GUEST: Look[] = [
  { skin: '#ffd2ae', hair: '#8a4a2a', coat: '#e2663a', mood: 'glad', cut: (b, f) => { if (!f) { flat(b, circle(0, 74, 28), '#8a4a2a'); flat(b, circle(0, 10, 62), '#8a4a2a'); return; } flat(b, melt(4, cap(38, 60), oval(-34, 36, 24, 14), oval(34, 36, 24, 14)), '#8a4a2a', 0.3); b.fill(rect(0, 58, 40, 7, 3), '#ffc93c', { soft: 1 }); } },
  { skin: '#ffdcc0', hair: '#d8842c', coat: '#2d8fe6', mood: 'glad', cut: () => undefined },
  { skin: '#f0c49c', hair: '#4a4452', coat: '#ffffff', mood: 'oops', cut: (b, f) => { if (!f) return; flat(b, melt(4, cap(40, 58), oval(-48, 20, 12, 20), oval(48, 20, 12, 20)), '#4a4452', 0.3); }, more: (b) => { b.fill(rect(0, 44, 116, 9, 3), '#38202a', { soft: 1 }); glass(b, circle(24, 52, 18), '#b8d8e6', { gleam: [18, 58, 7, 4], deep: 8 }); flat(b, melt(5, oval(0, -26, 22, 5)), '#4a4452'); b.fill(poly([-14, -72, 14, -72, 0, -92]), '#2d8fe6', { soft: 1 }); } },
  { skin: '#c98a5e', hair: '#241a26', coat: '#8a3fc4', mood: 'glad', cut: (b, f) => { if (!f) { flat(b, melt(16, circle(0, 40, 62), circle(-44, 20, 34), circle(44, 20, 34)), '#241a26'); return; } flat(b, melt(8, cap(34, 60), circle(-24, 46, 24), circle(14, 52, 26)), '#241a26', 0.35); both2((q) => b.fill(circle(q * 54, -18, 7), '#ffc93c', { soft: 1 })); }, more: (b) => { flat(b, join(poly([0, -74, -26, -62, -26, -88]), poly([0, -74, 26, -62, 26, -88])), '#ffc93c'); } },
  { skin: '#ffd6b8', hair: '#b8b0b4', coat: '#e9f6ee', old: true, cut: (b, f) => { if (!f) return; both2((q) => flat(b, circle(q * 52, 12, 17), '#b8b0b4')); flat(b, melt(6, oval(-12, -22, 16, 6), oval(12, -22, 16, 6)), '#b8b0b4'); }, more: (b) => { glasses(b, '#23a06c', 15); flat(b, rect(0, 52, 84, 26, 10), '#ffffff'); b.fill(join(rect(0, 53, 18, 6), rect(0, 53, 6, 18)), '#23a06c', { soft: 1 }); } },
  { skin: '#d99a6c', hair: '#7a3f22', coat: '#1f3f78', cut: (b, f) => { if (!f) { flat(b, melt(14, circle(0, -26, 54), circle(-30, -40, 26), circle(30, -40, 26)), '#7a3f22'); return; } const beard = without(melt(10, oval(0, -36, 50, 30), circle(-42, -14, 14), circle(42, -14, 14)), oval(0, -22, 15, 9)); flat(b, beard, '#7a3f22', 0.3); }, more: (b) => { flat(b, melt(6, rect(0, 48, 116, 24, 10), oval(0, 64, 60, 22)), '#1f3f78'); flat(b, oval(0, 36, 50, 9), '#12264a'); b.fill(join(stick(0, 50, 0, 68, 3), both(rim(circle(0, 56, 10), 4), (_x, y) => y - 55), rect(0, 65, 16, 4)), '#ffc93c', { soft: 1 }); } },
  { skin: '#ffd9b8', hair: '#2e2432', coat: '#ff8419', mood: 'glad', cut: (b, f) => { if (!f) { both2((q) => flat(b, melt(6, oval(q * 66, -22, 14, 32), circle(q * 60, 8, 12)), '#2e2432')); return; } flat(b, melt(4, cap(30, 57), rect(0, 28, 92, 14, 5)), '#2e2432', 0.3); }, more: (b) => { flat(b, melt(8, oval(0, 60, 54, 30), oval(0, 42, 74, 10)), '#ffcf1f'); b.fill(rect(0, 48, 102, 8, 3), '#e8344f', { soft: 1 }); } },
  { skin: '#a8683e', hair: '#1c1620', coat: '#38202a', cut: (b, f) => { if (!f) { flat(b, circle(0, 4, 62), '#1c1620'); return; } flat(b, melt(4, cap(34, 58), oval(-40, 24, 20, 16)), '#1c1620', 0.3); }, more: (b) => { flat(b, turn(melt(8, oval(0, 58, 62, 22), oval(10, 68, 40, 16)), 10, 0, 50), '#e8344f'); b.fill(stick(14, 80, 18, 92, 4), '#e8344f', { soft: 1 }); flat(b, rect(0, -92, 56, 36, 6), '#5a5562'); glass(b, circle(0, -92, 14), '#7fb8c4', { gleam: [-4, -87, 5, 3], deep: 7 }); b.fill(circle(20, -80, 3.4), '#ffc93c', { soft: 1 }); } },
  { skin: '#ffd9c0', hair: '#6a3420', coat: '#ffffff', mood: 'glad', cut: (b, f) => { if (!f) { b.fill(melt(18, circle(0, 16, 80), rect(0, -60, 176, 110, 30)), '#ffffff', { alpha: 0.85, soft: 3 }); flat(b, melt(10, circle(0, 12, 62), rect(0, -30, 112, 60, 26)), '#6a3420'); return; } flat(b, melt(4, both(cap(30, 60), without(rect(0, 0, 200, 200), oval(8, -4, 48, 44)))), '#6a3420', 0.3); for (let i = -3; i < 4; i++) { const x = i * 15, y = 56 - Math.abs(i) * 4.5; flat(b, circle(x, y, 9), i % 2 ? '#ffd0d8' : '#ffffff'); b.fill(circle(x, y, 3), '#ffc93c', { soft: 1 }); } } },
  { skin: '#ffd2b0', hair: '#f4efe8', coat: '#5a7fae', old: true, mood: 'glad', cut: (b, f) => { if (!f) { both2((q) => flat(b, circle(q * 50, 14, 22), '#f4efe8')); return; } flat(b, melt(7, oval(-14, -23, 18, 7), oval(14, -23, 18, 7)), '#ffffff'); both2((q) => flat(b, oval(q * 21, 22, 11, 4), '#ffffff')); }, more: (b) => { glasses(b, '#8a4a2a', 15); for (let i = -1; i < 2; i++) b.fill(circle(0, -80 - i * 13, 3.4), '#ffffff', { soft: 1 }); } },
];
GUEST.forEach((g, i) => { PICS['c' + i] = at(220, 230, (b) => { if (i !== 1) { person(b, g); return; } const twin = (c: string): Look => ({ ...g, coat: c, cut: (q, f) => { if (!f) { flat(q, circle(0, 10, 62), g.hair); return; } flat(q, melt(4, cap(30, 60), oval(0, 34, 50, 13)), g.hair, 0.3); flat(q, melt(4, circle(0, 70, 10), stick(0, 64, 10, 84, 5, 3)), g.hair); } }); for (const q of [-1, 1]) { const half = new Brush(220, 230, b.sharp); person(half, twin(q < 0 ? '#2d8fe6' : '#e8344f')); b.stamp(half, q * 47, -16 - q * 6, 0.62); } }, 2); });

// ───────── small things ─────────
const starShape = (r: number): Shape => { const p: number[] = []; for (let i = 0; i < 10; i++) { const q = i % 2 ? r * 0.5 : r, a = (i / 10) * Math.PI * 2; p.push(Math.sin(a) * q, Math.cos(a) * q); } return grow(poly(p), 3); };
PICS.star = at(72, 72, (b) => glass(b, starShape(26), '#ffc21f', { gleam: [-7, 9, 6, 3.4], deep: 9 }), 2);
PICS['star-off'] = at(72, 72, (b) => { b.fill(starShape(26), '#5a1430', { alpha: 0.18, soft: 1.5 }); }, 2);
PICS.sugar = at(56, 56, (b) => { flat(b, join(poly([-10, 0, -26, 13, -26, -13]), poly([10, 0, 26, 13, 26, -13])), '#ff9fae'); glass(b, circle(0, 0, 15), '#e3203c', { gleam: [-5, 6, 5, 3], deep: 7 }); }, 2);
/** One bite: a wrapper that is still full, and one already eaten. */
PICS.bite = at(60, 60, (b) => { flat(b, join(poly([-12, 0, -28, 14, -28, -14]), poly([12, 0, 28, 14, 28, -14])), '#ffc21f'); flat(b, circle(0, 0, 17), '#ffc21f'); b.fill(both(circle(0, 0, 17), (x, y) => Math.abs((((x + y + 200) / 11) % 1) - 0.5) * 8 - 1.8), '#e8344f', { soft: 1 }); b.fill(oval(-6, 8, 6, 3), '#ffffff', { alpha: 0.85, soft: 1.4 }); }, 2);
PICS.bitten = at(60, 60, (b) => { b.fill(turn(melt(4, rect(0, 0, 34, 22, 5), poly([-12, 0, -27, 11, -24, -12]), poly([12, 0, 26, 12, 27, -9])), 12, 0, 0), '#7d1029', { alpha: 0.75, soft: 1.2 }); }, 2);
PICS.ring = at(108, 108, (b) => { b.fill(rim(circle(0, 0, 47), 13), '#ffffff', { soft: 1.4 }); b.fill(rim(circle(0, 0, 47), 8), '#e8344f', { soft: 1 }); }, 1.5);
PICS.aim = at(108, 108, (b) => { b.fill(rim(rect(0, 0, 98, 98, 26), 9), '#ffffff', { soft: 1.4 }); b.fill(rim(rect(0, 0, 98, 98, 26), 5), '#5a1430', { soft: 1 }); }, 1.5);
PICS.glow = at(200, 200, (b) => { b.fill(circle(0, 0, 40), '#ffffff', { alpha: 0.9, soft: 110 }); }, 0.5);
PICS.bit = at(24, 24, (b) => { b.fill(rect(0, 0, 13, 11, 3), '#ffffff', { soft: 1.5 }); });
PICS.hand = at(90, 110, (b) => { const s = melt(8, stick(-8, 44, -8, 0, 10), rect(4, -24, 50, 42, 16), stick(10, 4, 10, -14, 9), stick(26, -2, 26, -18, 8), stick(-24, -16, -14, -30, 9)); b.fill(shift(s, 2, -4), '#5a1430', { alpha: 0.35, soft: 7 }); b.fill(grow(s, 3), '#5a1430', { soft: 1 }); b.fill(s, '#ffffff', { soft: 1 }); }, 2);
const icon = (f: (b: Brush) => void): Pic => at(92, 92, f, 2), INKY = '#5a1430';
PICS['g-pencil'] = icon((b) => { b.fill(turn(join(rect(0, 6, 18, 50, 2)), -40, 0, 0), '#ffc21f', { soft: 1 }); b.fill(turn(rect(0, 34, 18, 12, 4), -40, 0, 0), '#e8344f', { soft: 1 }); b.fill(turn(poly([-9, -19, 9, -19, 0, -38]), -40, 0, 0), '#ffe3c0', { soft: 1 }); b.fill(turn(poly([-4, -30, 4, -30, 0, -38]), -40, 0, 0), INKY, { soft: 1 }); });
PICS['g-loupe'] = icon((b) => { b.fill(stick(14, -14, 32, -32, 7), '#a4632e', { soft: 1 }); glass(b, circle(-7, 8, 25), '#bfe3e6', { gleam: [-15, 16, 8, 4], deep: 7 }); b.fill(rim(circle(-7, 8, 27), 7), '#e8344f', { soft: 1 }); });
PICS['g-tea'] = icon((b) => { b.fill(rim(oval(28, -4, 12, 13), 6), '#2d8fe6', { soft: 1 }); flat(b, melt(6, rect(-4, -4, 50, 34, 8), oval(-4, -18, 20, 9)), '#2d8fe6', 0.5); b.fill(oval(-4, 13, 25, 7), '#ffffff', { soft: 1 }); b.fill(oval(-4, 13, 20, 4.6), '#a4632e', { soft: 1 }); b.fill(oval(-4, -28, 34, 5), '#ffffff', { soft: 1 }); for (const x of [-12, 5]) b.fill(both(rim(circle(x, 30, 7), 3.4), (q) => q - x), '#8a5a4a', { alpha: 0.6, soft: 1.5 }); });
PICS['g-board'] = icon((b) => { flat(b, rect(0, 2, 72, 56, 5), '#a4632e'); b.fill(rect(0, 2, 58, 42, 2), '#28463c', { soft: 1 }); for (const [x, y, c] of [[-16, 10, 'R'], [0, 10, 'Y'], [16, 10, 'B'], [-16, -7, 'G'], [0, -7, 'P']] as [number, number, Kind][]) b.fill(circle(x, y, 6), TINT[c], { soft: 1 }); });
PICS['g-empty'] = icon((b) => { const s = melt(6, rect(0, -10, 56, 52, 12), rect(0, 20, 44, 10, 3)); b.fill(s, '#dff4f6', { soft: 1 }); b.fill(rim(s, 4), '#5fa4b4', { soft: 1 }); lid(b, 27, 52, '#e8344f'); });
PICS['g-redo'] = icon((b) => { b.fill(without(rim(circle(0, 0, 26), 8), turn(poly([0, 0, 46, 22, 46, -14]), 0, 0, 0)), INKY, { soft: 1 }); b.fill(poly([12, 8, 40, 8, 27, -12]), INKY, { soft: 1 }); });
PICS['g-tie'] = icon((b) => { both2((q) => { glass(b, turn(oval(q * 21, 8, 19, 11), q * 16, 0, 0), '#e3203c', { gleam: [q * 21 - 4, 14, 7, 3], deep: 7 }); b.fill(stick(q * 4, -2, q * 17, -28, 5, 4), '#e3203c', { soft: 1 }); }); glass(b, circle(0, 4, 9), '#e3203c', { gleam: [-2, 8, 3, 2], deep: 5 }); });
PICS['g-photo'] = icon((b) => { flat(b, join(rect(0, -4, 66, 44, 9), rect(-8, 20, 28, 14, 5)), '#5a5562'); glass(b, circle(0, -5, 16), '#7fb8c4', { gleam: [-5, 1, 6, 3], deep: 7 }); b.fill(circle(24, 10, 4), '#ffc21f', { soft: 1 }); });
PICS['g-lock'] = icon((b) => { b.fill(join(rect(0, -10, 44, 34, 8), rim(circle(0, 12, 14), 7)), INKY, { alpha: 0.8, soft: 1 }); });

export const IMAGES = FILES;
const made: Record<string, boolean> = {};
export const look = (n: string): Brush => { const p = PICS[n], b = new Brush(p.size[0], p.size[1], p.sharp ?? 2); p.draw(b); return b; };
export const pale = (_b: Brush): void => undefined;
export function ready(ctx: Ctx, name: string): string { if (FILES[name] || made[name]) return name; const b = look(name), s = PICS[name].size; paint(ctx).write(name, b.done(), { width: s[0], height: s[1] }); made[name] = true; return name; }
export function pic(ctx: Ctx, name: string, x: number, y: number, layer: number, scale = 1): Actor { const s = PICS[name].size; return ctx.world.spawn({ x: x, y: y, image: ready(ctx, name), size: { width: s[0] * scale, height: s[1] * scale }, layer: layer }); }
