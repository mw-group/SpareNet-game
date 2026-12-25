// One Notch Round, every picture: a town of felt, cut out with scissors and sewn on at night. Thick soft patches, light stitches along the edges, buttons for eyes.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) replaces the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint, type PixelData } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, glow, grad, move, noise, poly, type Path, type Pt } from './brush';
import { FILES } from './files';
import { CELL, CX, CY, lineOf, RING, way } from './place';

export const INK = '#1d2247', CREAM = '#f7ecd4', PAPER = '#f1e2c3', RED = '#c9523f', CORAL = '#ee7f6b', GOLD = '#ecb549', SAGE = '#8fbf97', PLUM = '#9a6bb0', SKY = '#6f8fd0', NIGHT = '#232b57', FAINT = '#6b6a86', GREEN = '#3f7d5c';
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 1.7): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const bow = (...p: number[]): Pt[] => curve(seg(...p));
const lump = (...p: number[]): Path => blob(...seg(...p));
const flat = (...p: number[]): Path => poly(...seg(...p));
const both = (f: (s: number) => void): void => { f(-1); f(1); };
/** Stitches along a line: short, a little crooked, as from a hand. */
function sew(b: Brush, pts: Pt[], color = CREAM, w = 2.6, long = 9, closed = false, alpha = 0.95): void {
  const all = closed ? [...pts, pts[0]] : pts; let left = 0, on = true, from: Pt | null = null, n = 0;
  for (let i = 0; i + 1 < all.length; i++) {
    const [x0, y0] = all[i], [x1, y1] = all[i + 1], l = Math.hypot(x1 - x0, y1 - y0); if (l < 0.01) continue; let at = 0; if (on && !from) from = [x0, y0];
    while (l - at > long * (on ? 1 : 0.7) - left) { at += long * (on ? 1 : 0.7) - left; left = 0; const p: Pt = [x0 + (x1 - x0) * at / l, y0 + (y1 - y0) * at / l]; if (on && from) { const t = (noise(n * 1.7, w) - 0.5) * 1.6; b.line([[from[0] + 0.8, from[1] - 1.6 + t], [p[0] + 0.8, p[1] - 1.6 - t]], w, '#10132e', { alpha: 0.35 * alpha }); b.line([[from[0], from[1] + t], [p[0], p[1] - t]], w, color, { alpha: alpha }); n++; from = null; } else from = p; on = !on; } left += l - at;
  }
}
/** The same outline a little further in. */
function inner(l: Pt[], d: number): Pt[] { let area = 0; l.forEach(([x, y], i) => { const [u, v] = l[(i + 1) % l.length]; area += x * v - u * y; }); const s = area > 0 ? 1 : -1, n = l.length; return l.map(([x, y], i) => { const p = l[(i + n - 1) % n], q = l[(i + 1) % n], dx = q[0] - p[0], dy = q[1] - p[1], g = Math.hypot(dx, dy) || 1; return [x - dy / g * d * s, y + dx / g * d * s]; }); }
/** A patch of felt: thick, with a soft edge, a shadow below, and stitches if asked for. */
function felt(b: Brush, p: Path, c: string, stitch = '', d = 5, shadow = 0.4): void {
  if (shadow) b.fill(p, '#0c0f28', { alpha: shadow, blur: d, dy: -d * 0.7, dx: d * 0.2 });
  b.fill(p, blend(c, '#10132e', 0.32), { dy: -d * 0.4 }); b.fill(p, c);
  b.within(p, () => { for (const l of p) { b.line(l, d * 1.1, blend(c, '#ffffff', 0.6), { alpha: 0.5, blur: d * 0.6, dy: -d * 0.4 }, true); b.line(l, d * 1.1, blend(c, '#10132e', 0.6), { alpha: 0.35, blur: d * 0.6, dy: d * 0.5 }, true); } });
  if (stitch) for (const l of p) sew(b, inner(l, d * 1.25), stitch, Math.max(1.6, d * 0.42), d * 1.7, true);
}
/** Wool stands up from the felt everywhere. */
const wool = (b: Brush, k = 0.1): void => { b.grain(k, 1.1); b.grain(k * 0.7, 5); };
const eyes = (b: Brush, x: number, y: number, r = 5, look = 0): void => both((s) => { b.fill(ell(x + s * r * 1.9, y, r * 1.35), '#fff8e6'); b.fill(ell(x + s * r * 1.9 + look, y, r * 0.8), INK); b.fill(ell(x + s * r * 1.9 + look - r * 0.25, y + r * 0.3, r * 0.26), '#ffffff'); });

// ── The town ──
const AREAS: { ground: string; road: string; road2: string; roofs: string[]; tree: string }[] = [
  { ground: '#2b3768', road: '#5a6097', road2: '#4c5388', roofs: [CORAL, GOLD, '#d9a37a'], tree: '#3f6f6a' },
  { ground: '#28485a', road: '#5d8088', road2: '#4d7079', roofs: [SAGE, CORAL, '#e0c078'], tree: '#4f8a62' },
  { ground: '#3a3560', road: '#75689a', road2: '#655a8a', roofs: [PLUM, SKY, CORAL], tree: '#4c6a74' },
  { ground: '#263f63', road: '#4f7396', road2: '#436486', roofs: [SKY, GOLD, SAGE], tree: '#3c7070' },
  { ground: '#4a2f55', road: '#8a6487', road2: '#775477', roofs: [GOLD, CORAL, SAGE], tree: '#546a60' },
];
function house(b: Brush, x: number, y: number, c: string, k = 1, lit = true, seed = 0): void {
  const p = (q: Path): Path => move(q, x, y, k), w = 58 + noise(seed, 3) * 18;
  felt(b, p(box(0, -8, w, 52, 4)), '#e9d7b4', '', 5 * k, 0.45); felt(b, p(flat(-w / 2 - 12, 16, -w / 2 + 6, 48, w / 2 - 6, 48, w / 2 + 12, 16)), c, CREAM, 5 * k, 0.3);
  felt(b, p(box(-w * 0.2, -20, 16, 28, 3)), '#8a5a4a', '', 2.5 * k, 0); const g = lit ? '#ffd976' : '#3d4677'; b.fill(p(box(w * 0.18, -8, 20, 20, 3)), g); if (lit) b.fill(p(ell(w * 0.18, -8, 26)), glow(x + w * 0.18 * k, y - 8 * k, 26 * k, '#ffd97690', '#ffd97600')); b.line(p([seg(w * 0.18, 2, w * 0.18, -18)])[0], 2 * k, '#7b5a3c'); b.line(p([seg(w * 0.18 - 10, -8, w * 0.18 + 10, -8)])[0], 2 * k, '#7b5a3c');
}
function tree(b: Brush, x: number, y: number, c: string, k = 1): void { felt(b, move(box(0, -22, 10, 22, 2), x, y, k), '#7b5a3c', '', 3 * k, 0.3); felt(b, move(lump(-24, -10, -20, 14, 0, 28, 20, 14, 24, -10, 0, -18), x, y, k), c, blend(c, CREAM, 0.6), 4.5 * k, 0.35); }
const free = (x: number, y: number, r: number): boolean => { if (Math.hypot(x - CX, y - CY) < RING + r) return false; for (let i = 0; i < 8; i++) for (const [u, v] of lineOf(i)) if (Math.hypot(x - u, y - v) < 40 + r) return false; return true; };
const TW = 1080, TH = 1640;
const BIG = (day: boolean, n: number) => (b: Brush): void => {
  const a = AREAS[n], up = (c: string, k = 0.52): string => day ? blend(c, '#ffe9c0', k) : c, ground = day ? blend(a.ground, '#b9d7a0', 0.72) : a.ground;
  b.fill(box(0, 0, TW, TH), day ? grad(0, TH / 2, 0, -TH / 2, blend(ground, '#ffffff', 0.12), ground) : grad(0, TH / 2, 0, -TH / 2, blend(ground, '#10132e', 0.25), ground, blend(ground, '#10132e', 0.1)));
  for (let i = 0; i < 8; i++) { const l = lineOf(i).filter((_, j) => j % 4 === 0), c = up(i % 2 ? a.road : a.road2, 0.6); b.line(l, 72, '#0c0f28', { alpha: 0.35, blur: 7, dy: -5 }); b.line(l, 70, blend(c, '#10132e', 0.3), { dy: -2 }); b.line(l, 70, c); both((s) => sew(b, l.map((_, j): Pt => { const [x, y, h] = way(i, (j * 8 - 30) / CELL); return [x - Math.sin(h) * 27 * s, y + Math.cos(h) * 27 * s]; }), blend(c, CREAM, 0.55), 2.6, 11)); }
  const spots: [number, number][] = []; for (let i = 0; i < 2400 && spots.length < 62; i++) { const x = (noise(i * 1.31, n * 7.7 + 0.5) - 0.5) * 1500, y = (noise(i * 2.17, n * 3.3 + 9.5) - 0.5) * 2200, big = spots.length < 22; if (Math.abs(x) > TW / 2 || Math.abs(y) > TH / 2 || y < -430 && Math.abs(x) < 380) continue; if (free(x, y, big ? 40 : 20) && spots.every(([u, v]) => Math.hypot(x - u, y - v) > (big ? 108 : 58))) spots.push([x, y]); }
  spots.map((p, i): [number, number, number] => [p[0], p[1], i]).sort((p, q) => q[1] - p[1]).forEach(([x, y, i]) => { if (i < 22 && i % 4 < 3) house(b, x, y, up(a.roofs[i % 3], 0.25), 1.2, !day && noise(i, n) > 0.35, i); else if (i % 4 < 3) tree(b, x, y, up(a.tree, 0.25), i < 22 ? 1.4 : 0.85); else for (let j = 0; j < 3; j++) { const u = x + (j - 1) * 16, v = y + (j % 2) * 10; felt(b, ell(u, v, 6), up(a.roofs[(i + j) % 3], 0.3), '', 2, 0.25); } });
  // Stars are stitched too.
  if (!day) for (let i = 0; i < 40; i++) { const x = (noise(i * 3.7, 77) - 0.5) * 1500, y = (noise(i * 5.1, 31) - 0.5) * 2200; if (free(x, y, 8) && spots.every(([u, v]) => Math.hypot(x - u, y - v) > 48)) { b.line(seg(x - 6, y, x + 6, y), 2.4, '#fff3c8', { alpha: 0.55 }); b.line(seg(x, y - 6, x, y + 6), 2.4, '#fff3c8', { alpha: 0.55 }); } }
  b.grain(0.09, 1.6); b.grain(0.07, 9);
};
for (let n = 0; n < 5; n++) { add('night-' + n, TW, TH, BIG(false, n), 0.9); add('day-' + n, TW, TH, BIG(true, n), 0.9); }
add('ring', 372, 372, (b) => {
  const teeth: Pt[] = []; for (let i = 0; i < 64; i++) { const a = i / 64 * Math.PI * 2, r = i % 4 < 2 ? 171 : 160; teeth.push([Math.cos(a) * r, Math.sin(a) * r]); } felt(b, [teeth], '#8c5a3c', '', 8, 0.55); felt(b, ell(0, 0, 158), '#c98d4c', '', 6, 0.2);
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, w: Pt[] = [[Math.cos(a - 0.36) * 72, Math.sin(a - 0.36) * 72]]; for (let j = 0; j <= 10; j++) { const t = a - 0.365 + j * 0.073; w.push([Math.cos(t) * 151, Math.sin(t) * 151]); } w.push([Math.cos(a + 0.36) * 72, Math.sin(a + 0.36) * 72]); felt(b, [w], i % 2 ? '#e6b56a' : '#dba458', '#fff1d0', 4, 0.2); }
  felt(b, ell(0, 0, 70), '#a86a42', '#fff1d0', 5, 0.3); wool(b, 0.08);
}, 1.8);
add('seat', 112, 112, (b) => { const l = ell(0, 0, 42)[0]; b.fill([l], '#7a4c30', { alpha: 0.5 }); sew(b, l, CREAM, 3.4, 10, true); b.line(seg(-13, 0, 13, 0), 6, CREAM); b.line(seg(0, -13, 0, 13), 6, CREAM); }, 1.6);
add('plate', 150, 150, (b) => { felt(b, ell(0, 0, 66), CREAM, '#d98f7c', 5, 0.5); felt(b, ell(0, 0, 28), '#fff8e8', '', 3, 0.15); wool(b, 0.05); });
add('cake', 48, 48, (b) => { felt(b, flat(-11, -2, 11, -2, 8, -17, -8, -17), '#d9925a', '', 3, 0.4); felt(b, lump(-15, -3, -12, 8, 0, 14, 12, 8, 15, -3, 0, -6), '#ffb3b0', '', 3, 0.2); b.fill(ell(0, 14, 4.4), RED); }, 2.4);
// The lamp at the mouth of a road: the nearer a thief, the brighter.
add('lamp', 150, 80, (b) => { const l: Pt[] = []; for (let i = 0; i <= 16; i++) { const a = Math.PI / 2 - 0.3 + i / 16 * 0.6; l.push([Math.cos(a) * 184, Math.sin(a) * 184 - 180]); } b.line(l, 26, '#ff8a4c', { alpha: 0.55, blur: 14 }); b.line(l, 14, '#ffd976'); b.line(l, 6, '#fff8e0'); }, 1.4);

// ── Six towers, seen from above, their front upward ──
const TOWER: Record<string, (b: Brush) => void> = {
  bow: (b) => { felt(b, box(0, -6, 18, 66, 6), '#8a5a3c', '', 4); felt(b, [Brush.band(bow(-40, 2, -30, 20, 0, 30, 30, 20, 40, 2), 13)[0]], '#8a5a3c', '', 1, 0); const l = bow(-41, 2, -30, 21, 0, 31, 30, 21, 41, 2); b.line(l, 17, '#0c0f28', { alpha: 0.4, blur: 5, dy: -4 }); b.line(l, 15, '#c9523f'); sew(b, l, CREAM, 2.4, 8); b.line(seg(-41, 2, 0, -18, 41, 2), 3, CREAM); felt(b, flat(-9, 30, 0, 47, 9, 30), '#e6ecf5', '', 3); eyes(b, 0, -6, 5); },
  hammer: (b) => { felt(b, box(0, -16, 16, 56, 6), '#8a5a3c', '', 4); felt(b, box(0, 22, 82, 40, 11), '#7f8cb8', CREAM, 6); both((s) => felt(b, box(s * 35, 22, 13, 44, 5), '#aab6dc', '', 3, 0.15)); eyes(b, 0, 22, 5.4); },
  can: (b) => { b.line(bow(-28, -22, -46, -4, -28, 14), 9, '#3f8f8a'); felt(b, box(-2, -8, 58, 52, 14), '#5bb5ad', CREAM, 6); felt(b, flat(-8, 14, -13, 38, 13, 38, 8, 14), '#5bb5ad', '', 4); felt(b, box(0, 40, 42, 12, 6), '#e8f4ee', '', 3); for (let i = -1; i < 2; i++) b.fill(ell(i * 11, 40, 2.4), '#3f8f8a'); eyes(b, -2, -6, 5.4); },
  fan: (b) => { const l: Pt[] = [[0, -34]]; for (let i = 0; i <= 14; i++) { const a = Math.PI * (0.12 + 0.76 * i / 14); l.push([Math.cos(a) * 47, Math.sin(a) * 62 - 26]); } felt(b, [l], '#9a6bb0', CREAM, 5); for (let i = 1; i < 6; i++) { const a = Math.PI * (0.12 + 0.76 * i / 6); b.line(seg(0, -30, Math.cos(a) * 42, Math.sin(a) * 56 - 26), 2.4, '#d9bfe6', { alpha: 0.8 }); } felt(b, ell(0, -28, 13), '#ecb549', '', 4); eyes(b, 0, 2, 5.4); },
  whistle: (b) => { both((s) => { felt(b, move(box(0, 8, 17, 66, 7), s * 17, 0, 1, -s * 14), '#8fbf97', '', 4); b.fill(move(ell(0, 14, 4.4), s * 17, 0, 1, -s * 14), INK); felt(b, move(box(0, 40, 22, 9, 4), s * 17, 0, 1, -s * 14), '#f7ecd4', '', 2, 0.1); }); felt(b, lump(-26, -34, -28, -10, 0, 2, 28, -10, 26, -34, 0, -42), '#6fa57a', CREAM, 5); eyes(b, 0, -20, 5.4); },
  magnet: (b) => { const l = bow(-26, 34, -29, 4, -20, -24, 0, -33, 20, -24, 29, 4, 26, 34); b.line(l, 32, '#0c0f28', { alpha: 0.4, blur: 5, dy: -4 }); b.line(l, 30, '#8f3b30', { dy: -2 }); b.line(l, 28, '#e0604d'); sew(b, l, CREAM, 2.6, 9); both((s) => felt(b, box(s * 26, 36, 30, 18, 4), '#e6ecf5', '', 3, 0.2)); eyes(b, 0, -27, 5.4); },
};
export const T_COLOR: Record<string, string> = { bow: '#c9523f', hammer: '#7f8cb8', can: '#5bb5ad', fan: '#9a6bb0', whistle: '#6fa57a', magnet: '#e0604d' };
for (const [n, f] of Object.entries(TOWER)) add('t-' + n, 112, 112, (b) => { f(b); wool(b, 0.07); }, 2);

// ── Five thieves, two steps each. A light edge keeps them apart from the road ──
const edge = (b: Brush, p: Path): void => { b.fill(p, '#0c0f28', { alpha: 0.5, blur: 6, dy: -5 }); for (const l of p) b.line(l, 9, CREAM, {}, true); };
const feet = (b: Brush, y: number, w: number, step: number, c: string): void => both((s) => felt(b, ell(s * w, y + (s === (step ? 1 : -1) ? 6 : 0), 10, 7), c, '', 3, 0.3));
const grin = (b: Brush, x: number, y: number, w = 9): void => { b.line(bow(x - w, y + 2, x, y - w * 0.45, x + w, y + 3), 3, INK); };
/** The thief wears a strip of cloth over the eyes, as thieves do. */
const mask = (b: Brush, y: number, w: number, r = 5): void => { b.fill(lump(-w, y - 2, -w * 0.6, y + 11, 0, y + 7, w * 0.6, y + 11, w, y - 2, w * 0.55, y - 11, 0, y - 6, -w * 0.55, y - 11), INK); eyes(b, 0, y, r); };
const THIEF: Record<string, (b: Brush, s: number) => void> = {
  runner: (b, s) => { feet(b, -34, 13, s, '#b04a3c'); const p = lump(-27, -22, -30, 8, -16, 32, 16, 32, 30, 8, 27, -22, 0, -30); edge(b, p); felt(b, p, '#ee7f6b', '', 5, 0); both((q) => felt(b, lump(q * 10, 28, q * 14, 44, q * 26, 40, q * 24, 22), '#ee7f6b', '', 3, 0)); mask(b, 8, 27); grin(b, 0, -13); },
  shell: (b, s) => { feet(b, -32, 22, s, '#6fa57a'); const p = lump(-40, -18, -38, 10, -20, 30, 0, 35, 20, 30, 38, 10, 40, -18, 0, -28); edge(b, p); felt(b, p, '#6d7fc4', CREAM, 6, 0); [[-16, 14], [10, 22], [20, 2]].forEach(([x, y]) => felt(b, ell(x, y, 8, 7), '#9bacea', '', 2.5, 0)); felt(b, lump(-20, -26, -18, -4, 0, 2, 18, -4, 20, -26, 0, -32), '#a8d49a', '', 4, 0.2); eyes(b, 0, -11, 4.6); grin(b, 0, -22, 6); },
  swarm: (b, s) => { feet(b, -22, 8, s, '#b98a22'); const p = lump(-19, -14, -19, 8, 0, 21, 19, 8, 19, -14, 0, -21); edge(b, p); felt(b, p, '#f4cd57', '', 4, 0); b.line(bow(0, 18, 4, 28, 12, 30), 4, '#b98a22'); mask(b, 2, 18, 3.8); grin(b, 0, -10, 5); },
  boss: (b, s) => { feet(b, -56, 26, s, '#5f3f78'); const p = lump(-54, -42, -58, 2, -40, 46, 0, 56, 40, 46, 58, 2, 54, -42, 0, -56); edge(b, p); felt(b, p, '#9a6bb0', CREAM, 8, 0); both((q) => felt(b, lump(q * 34, 44, q * 46, 62, q * 56, 48, q * 48, 28), '#7d5294', '', 4, 0)); felt(b, lump(-30, -44, -34, -16, 0, -4, 34, -16, 30, -44, 0, -52), '#c8a2da', '', 4, 0); mask(b, 14, 48, 8.4); grin(b, 0, -22, 14); b.fill(flat(-8, -26, -4, -34, 0, -28), '#ffffff'); },
  jumper: (b, s) => { both((q) => { b.line(bow(q * 13, -18, q * 28, -26 + s * 3, q * 16, -38 + s * 7), 10, '#4f9c86'); }); const p = lump(-24, -18, -28, 6, 0, 26, 28, 6, 24, -18, 0, -26); edge(b, p); felt(b, p, '#7fd0b4', '', 5, 0); both((q) => { felt(b, lump(q * 8, 18, q * 10, 46, q * 20, 48, q * 22, 14), '#7fd0b4', '', 3, 0); b.fill(lump(q * 12, 22, q * 13, 40, q * 18, 40, q * 18, 20), '#ffc9c0'); }); mask(b, 5, 24, 4.6); grin(b, 0, -13, 8); },
};
export const M_COLOR: Record<string, string> = { runner: '#ee7f6b', shell: '#6d7fc4', swarm: '#f4cd57', boss: '#9a6bb0', jumper: '#7fd0b4' };
for (const [n, f] of Object.entries(THIEF)) for (const s of [0, 1]) { const z = n === 'boss' ? 150 : n === 'swarm' ? 74 : 104; add(`m-${n}-${s}`, z, z, (b) => { f(b, s); wool(b, 0.07); }, 1.9); }

// ── What flies ──
add('s-bow', 20, 44, (b) => { b.line(seg(0, -18, 0, 10), 5, CREAM); b.fill(flat(-7, 6, 0, 20, 7, 6), '#ffd976'); }, 1.6);
add('s-hammer', 150, 150, (b) => { b.line(ell(0, 0, 58)[0], 12, CREAM, { alpha: 0.85 }, true); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; b.line(seg(Math.cos(a) * 26, Math.sin(a) * 26, Math.cos(a) * 44, Math.sin(a) * 44), 8, GOLD); } }, 1.2);
add('s-can', 30, 36, (b) => { b.shape(lump(0, 14, 9, -2, 7, -12, 0, -14, -7, -12, -9, -2), '#bfeaf2', '#4fa6b8', 2.4); }, 1.6);
add('s-fan', 110, 60, (b) => { [-14, 2, 18].forEach((y, i) => b.line(bow(-44 + i * 8, y - 8, -14, y + 4, 14, y - 4, 40 - i * 6, y + 8), 6, '#f0e2ff', { alpha: 0.9 })); }, 1.4);
add('s-whistle', 40, 44, (b) => { b.fill(ell(-5, -11, 9, 7, 20), '#fff3c8'); b.line(seg(3, -9, 3, 16), 4, '#fff3c8'); b.line(bow(3, 16, 12, 12, 14, 4), 4, '#fff3c8'); }, 1.6);
add('s-magnet', 60, 60, (b) => { b.line(seg(-20, 6, -6, -6, 2, 8, 20, -6), 6, '#ffe9a0'); b.line(seg(-20, 6, -6, -6, 2, 8, 20, -6), 2.4, '#ffffff'); }, 1.6);
add('fluff', 40, 40, (b) => { const l = lump(-14, 0, -10, 11, 2, 14, 13, 8, 14, -4, 6, -13, -8, -12); b.fill(l, '#ffffff'); for (let i = 0; i < 7; i++) { const a = i * 0.9; b.line(seg(Math.cos(a) * 10, Math.sin(a) * 10, Math.cos(a) * 18, Math.sin(a) * 18), 1.6, '#ffffff'); } }, 1.4);

// ── The people ──
const body = (b: Brush, c: string): void => felt(b, lump(-62, -80, -56, -38, -26, -18, 26, -18, 56, -38, 62, -80), c, CREAM, 6);
const head = (b: Brush, c = '#f3c9a2', x = 0, y = 18, r = 40): void => felt(b, ell(x, y, r, r * 1.02), c, '', 6, 0.35);
const look = (b: Brush, x: number, y: number, smile = 1): void => { both((s) => { b.fill(ell(x + s * 15, y + 2, 4.6, 5.4), INK); b.fill(ell(x + s * 25, y - 11, 8, 5), '#ee7f6b', { alpha: 0.5, blur: 3 }); }); b.line(bow(x - 9, y - 13, x, y - 13 - 6 * smile, x + 9, y - 13), 3.4, '#8f3b30'); };
add('p-baker', 180, 180, (b) => { body(b, '#e9d7b4'); head(b); look(b, 0, 16); felt(b, lump(-34, 44, -46, 66, -24, 82, 0, 76, 24, 82, 46, 66, 34, 44), '#fff8e8', '#d9c39a', 5); felt(b, box(0, 48, 74, 13, 5), '#fff8e8', '', 3, 0.2); b.line(bow(-16, 6, -8, 2, 0, 6, 8, 2, 16, 6), 6, '#8a5a3c'); wool(b, 0.06); });
add('p-twins', 180, 180, (b) => { both((s) => { felt(b, lump(s * 40 - 38, -80, s * 40 - 30, -30, s * 40, -18, s * 40 + 30, -30, s * 40 + 38, -80), s < 0 ? '#6f8fd0' : '#8fbf97', CREAM, 5); head(b, '#f3c9a2', s * 38, 14, 32); felt(b, lump(s * 38 - 34, 20, s * 38 - 20, 48, s * 38 + 20, 48, s * 38 + 34, 20, s * 38, 34), '#c9733f', '', 4, 0.2); look(b, s * 38, 10, s < 0 ? 1 : -0.6); }); wool(b, 0.06); });
add('p-guard', 180, 180, (b) => { body(b, '#6d7fc4'); head(b, '#e8b48c'); look(b, 0, 16, 0.2); felt(b, lump(-44, 38, -38, 70, 0, 84, 38, 70, 44, 38, 0, 46), '#7f8cb8', CREAM, 5); b.line(seg(0, 84, 0, 94), 6, RED); felt(b, lump(-26, 4, -10, 8, 0, 2, 10, 8, 26, 4, 14, -8, 0, -4, -14, -8), '#e9e4da', '', 3, 0.15); wool(b, 0.06); });
add('p-flower', 180, 180, (b) => { felt(b, lump(-46, 20, -42, 56, 0, 70, 42, 56, 46, 20, 40, -26, -40, -26), '#5a3a4c', '', 5); body(b, '#8fbf97'); head(b); look(b, 0, 14); felt(b, lump(-40, 30, -30, 58, 8, 62, 38, 40, 10, 44, -14, 40), '#5a3a4c', '', 4, 0.1); for (const [x, y, c] of [[-34, 52, CORAL], [-14, 66, GOLD], [10, 68, PLUM]] as const) { for (let i = 0; i < 5; i++) b.fill(ell(x + Math.cos(i * 1.257) * 8, y + Math.sin(i * 1.257) * 8, 6), c); b.fill(ell(x, y, 5), '#fff3c8'); } wool(b, 0.06); });
add('p-granny', 180, 180, (b) => { body(b, '#9a6bb0'); felt(b, ell(0, 66, 20), '#e3e1ea', '', 4); felt(b, ell(0, 24, 46, 44), '#e3e1ea', '', 5); head(b, '#eebf98', 0, 12, 36); look(b, 0, 10, 0.8); both((s) => b.line(ell(s * 15, 12, 11)[0], 3, '#8a5a3c', {}, true)); b.line(seg(-4, 12, 4, 12), 3, '#8a5a3c'); b.line(bow(-26, 72, 0, 62, 26, 80), 4, GOLD); wool(b, 0.06); });

// ── Sweets on the table of the town ──
const SWEET: ((b: Brush) => void)[] = [
  (b) => { felt(b, lump(-40, -20, -44, 8, -20, 26, 20, 26, 44, 8, 40, -20), '#d9925a', '', 6); felt(b, lump(-36, 2, -22, 26, 22, 26, 36, 2, 18, 8, 0, 0, -18, 8), '#fff3dc', '', 4, 0.1); },
  (b) => { felt(b, ell(0, 0, 40), '#ee9fb0', CREAM, 6); felt(b, ell(0, 0, 15), PAPER, '', 3, 0.3); for (let i = 0; i < 9; i++) b.line(seg(Math.cos(i * 0.7) * 27, Math.sin(i * 0.7) * 27, Math.cos(i * 0.7 + 0.2) * 30, Math.sin(i * 0.7 + 0.2) * 30), 4, [GOLD, SAGE, SKY][i % 3]); },
  (b) => { felt(b, flat(-44, -24, 42, -24, 42, 14, -44, 26), '#f3cf7d', '', 6); felt(b, flat(-44, -4, 42, -8, 42, -14, -44, -12), '#ee7f6b', '', 2, 0); felt(b, ell(-10, 28, 9), RED, '', 3); },
  (b) => { for (const [x, y] of [[-22, -14], [22, -14], [0, 16]]) { felt(b, ell(x, y, 22), '#8a5a4a', '', 5); b.fill(ell(x - 6, y + 7, 5, 3, 30), '#ffffff', { alpha: 0.35 }); } },
  (b) => { b.line(seg(0, -44, 0, 0), 7, CREAM); const l: Pt[] = []; for (let i = 0; i < 44; i++) { const a = i * 0.4; l.push([Math.cos(a) * i * 0.7, 14 + Math.sin(a) * i * 0.7]); } felt(b, ell(0, 14, 34), '#8fbf97', '', 5); b.line(l, 5, CREAM, { alpha: 0.9 }); },
  (b) => { [[0, -28, 88, 24, '#d9925a'], [0, -4, 66, 24, '#ffb3b0'], [0, 18, 44, 22, '#fff3dc']].forEach(([x, y, w, h, c]) => felt(b, box(x as number, y as number, w as number, h as number, 8), c as string, CREAM, 4)); felt(b, ell(0, 36, 8), RED, '', 3); },
];
SWEET.forEach((f, i) => add('w-' + i, 116, 116, (b) => { f(b); wool(b, 0.06); }));
for (let n = 0; n < 5; n++) for (const lit of [0, 1, 2]) add(`house-${n}-${lit}`, 130, 130, (b) => { const c = AREAS[n].roofs[0], g = lit ? '#ffd976' : '#3d4677'; felt(b, box(0, -16, 84, 66, 5), lit ? '#f1e2c3' : '#8a8aa6', '', 6); felt(b, flat(-56, 12, -34, 52, 34, 52, 56, 12), lit ? c : blend(c, NIGHT, 0.55), CREAM, 6); for (const [x, y] of lit === 2 ? [[-24, -4], [0, -4], [24, -4], [-24, -30], [24, -30]] : [[-24, -4], [24, -4]]) { if (lit) b.fill(ell(x, y, 22), glow(x, y, 22, '#ffd976a0', '#ffd97600')); b.fill(box(x, y, 15, 17, 3), g); } felt(b, box(0, -34, 18, 28, 4), '#8a5a4a', '', 3, 0); wool(b, 0.07); });

// ── Small things ──
add('wood', 72, 60, (b) => { [[-10, -8], [12, -8], [0, 10]].forEach(([x, y]) => { felt(b, box(x, y, 34, 18, 9), '#a86a42', '', 3); b.fill(ell(x + 12, y, 7), '#e9c08a'); b.line(ell(x + 12, y, 3.4)[0], 1.6, '#a86a42', {}, true); }); }, 2);
add('tick', 56, 56, (b) => { felt(b, ell(0, 0, 23), GREEN, '', 4); b.line(seg(-10, 0, -3, -8, 12, 9), 6, CREAM); }, 2);
add('select', 132, 132, (b) => { b.line(ell(0, 0, 56)[0], 11, '#0c0f28', { alpha: 0.5 }, true); b.line(ell(0, 0, 56)[0], 8, '#fff3a8', {}, true); }, 1.5);
add('finger', 90, 104, (b) => { const p = lump(-11, 46, 5, 46, 7, 10, 28, 8, 32, -22, 16, -46, -16, -44, -32, -16, -23, -4, -11, 0); b.fill(p, '#0c0f28', { alpha: 0.5, blur: 6, dy: -4 }); felt(b, p, '#fff3dc', '#c9523f', 4, 0); }, 1.8);
for (const [n, s] of [['left', -1], ['right', 1]] as const) add('i-' + n, 130, 110, (b) => { const l: Pt[] = []; for (let i = 0; i <= 14; i++) { const a = Math.PI / 2 + s * (0.95 - i / 14 * 1.75); l.push([Math.cos(a) * 46, Math.sin(a) * 46 - 18]); } b.line(l, 15, CREAM); const [x, y] = l[14], a = Math.PI / 2 - s * 0.8; b.fill(move(flat(-24, -14, 24, -14, 0, 22), x + s * Math.sin(a) * 6, y - Math.abs(Math.cos(a)) * 6, 1, -s * 142), CREAM); }, 1.7);
add('i-pause', 44, 44, (b) => both((s) => b.fill(box(s * 9, 0, 10, 32, 4), CREAM)), 2);
add('i-back', 44, 44, (b) => b.fill(flat(-16, 0, 12, 18, 12, -18), CREAM), 2);
add('i-next', 44, 44, (b) => b.fill(flat(16, 0, -12, 18, -12, -18), CREAM), 2);
add('i-swap', 56, 56, (b) => { both((s) => { b.line(seg(-18, s * 10, 18, s * 10), 7, CREAM); b.fill(flat(s * 26, s * 10, s * 10, s * 10 + 12, s * 10, s * 10 - 12), CREAM); }); }, 2);
add('i-force', 56, 56, (b) => { b.fill(flat(-22, 0, 0, 24, 22, 0, 9, 0, 9, -22, -9, -22, -9, 0), CREAM); }, 2);
add('spark', 24, 24, (b) => b.fill(ell(0, 0, 10), glow(0, 0, 10, '#fff3a8', '#ffd97600')), 1.5);

const TINT: Record<string, string> = { red: '#d9604c', wood: '#7a5a86', blue: '#4f69ad', green: '#3f7d5c', off: '#75759a', night: '#323c74', gold: '#d99a34' };
export class Art {
  private tool: { write(name: string, p: PixelData, size?: { width: number; height: number }): string }; private made = new Set<string>();
  constructor(ctx: Ctx) { this.tool = paint(ctx) as unknown as Art['tool']; for (const f of FILES) this.made.add(f); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string { if (!this.made.has(name)) { const b = new Brush(w, h, k); draw(b); this.tool.write(name, b.pixels(), { width: w, height: h }); this.made.add(name); } return name; }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  /** A plain patch with a row of stitches. */
  sheet(w: number, h: number, color = PAPER): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 24, h + 24, w * h > 200000 ? 1 : 1.4, (b) => { const p = box(0, 0, w, h, Math.min(26, h / 2.6)), dark = parseInt(color.slice(1, 3), 16) < 120; b.fill(p, '#0c0f28', { alpha: 0.45, blur: 9, dy: -5 }); b.fill(p, blend(color, '#10132e', 0.3), { dy: -3 }); b.fill(p, color); if (h > 50) sew(b, box(0, 0, w - 18, h - 18, Math.min(19, h / 2.6))[0], dark ? '#8f9bd0' : '#d98f7c', 2.6, 11, true, 0.8); b.grain(0.045, 1.4); }); }
  /** A thick button of felt, sewn on all around. */
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 18, h + 22, 1.4, (b) => { const c = TINT[kind], p = box(0, 0, w, h, Math.min(30, h / 2.4)); b.fill(p, '#0c0f28', { alpha: 0.5, blur: 7, dy: -6 }); b.fill(p, blend(c, '#10132e', 0.42), { dy: -5 }); b.fill(p, grad(0, h / 2, 0, -h / 2, blend(c, '#ffffff', 0.14), c)); b.within(p, () => b.line(p[0], 7, '#ffffff', { alpha: 0.35, blur: 3, dy: -3 }, true)); sew(b, box(0, 0, w - 20, h - 20, Math.min(22, h / 2.6))[0], kind === 'off' ? '#a5a5c0' : '#fff1d0', 3, 11, true, 0.85); b.grain(0.07, 1.4); }); }
}
