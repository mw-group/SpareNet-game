// Swap or Not, every picture: an old comic, thick ink, flat colours, rows of printing dots.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting.

import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, move, poly, type Path, type Pt } from './brush';
import { FILES } from './files';

export const INK = '#1d1a2e', CREAM = '#fff3da', TOMATO = '#ee4a3a', MINT = '#8edcc4', MUSTARD = '#f8bb3d', NAVY = '#2b4a8c', PINK = '#ff9db2', STEEL = '#dfe6ea';
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 2): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const bow = (...p: number[]): Pt[] => curve(seg(...p));
const lump = (...p: number[]): Path => blob(...seg(...p));
const flat = (...p: number[]): Path => poly(...seg(...p));
/** Filled and drawn round in ink. */
const ink = (b: Brush, p: Path, c: string, w = 5): void => { b.fill(p, c); for (const l of p) b.line([...l, l[0]], w, INK); };
const line = (b: Brush, l: Pt[], w = 5, c = INK): void => { b.line(l, w, c); };
/** Printing dots inside a shape: they grow from the upper left to the lower right. */
const dots = (b: Brush, p: Path, c: string, step: number, from: number, to: number, alpha = 1): void => {
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const l of p) for (const [x, y] of l) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  b.within(p, () => { for (let j = 0, y = y1; y > y0 - step; y -= step * 0.86, j++) for (let x = x0 + (j % 2 ? step / 2 : 0); x < x1 + step; x += step) { const k = ((x - x0) / (x1 - x0) + (y1 - y) / (y1 - y0)) / 2, r = step * (from + (to - from) * k); if (r > 0.5) b.fill(ell(x, y, r), c, { alpha: alpha }); } });
};

// ── Twelve kinds of socks. Shape, colour and pattern all differ. ──
export const COLOR = ['#ee4a3a', '#f8bb3d', '#63c3ee', '#5cb85a', '#c9b3f2', '#ff9db2', '#2b4a8c', '#fffaf0', '#ff8a33', '#1f6b4c', '#3a3550', '#8a4fc0'];
/** Paints pattern k into a shape that lies between x0 and x1 and is h high; u is the size of one step of the pattern. */
const pattern = (b: Brush, p: Path, k: number, x0: number, x1: number, h: number, u: number): void => {
  ink(b, p, COLOR[k], u * 0.3);
  b.within(p, () => {
    const all = (step: number, fn: (x: number, i: number) => void): void => { for (let x = x0 + step / 2, i = 0; x < x1 + step; x += step, i++) fn(x, i); };
    if (k === 0) all(u * 2, (x) => b.fill(box(x, 0, u * 0.9, h * 2), '#ffffff'));
    if (k === 1) { b.fill(ell(x1, h * 0.2, u * 2.4, h), '#a8571c'); b.fill(box(x0, 0, u * 2.4, h * 2), '#a8571c'); }
    if (k === 2) all(u * 1.5, (x, i) => { for (const s of [-1.1, 0, 1.1]) b.fill(ell(x, (s + (i % 2) * 0.55) * u * 1.1, u * 0.34), '#ffffff'); });
    if (k === 3) { all(u * 3, (x) => line(b, seg(x, h, x, -h), u * 0.3, '#2f7f3c')); }
    if (k === 4) { b.fill(ell(x0 + (x1 - x0) * 0.6, 0, u * 1.1, u * 0.85), INK); const q = box(x0 + (x1 - x0) * 0.27, 0, u * 2.2, u * 1.9); b.fill(q, '#f8bb3d'); b.line([...q[0], q[0][0]], u * 0.2, INK); }
    if (k === 5) all(u * 2.4, (x, i) => { const y = i % 2 ? u * 0.7 : -u * 0.6; b.fill(ell(x - u * 0.38, y + u * 0.2, u * 0.5), '#c7284f'); b.fill(ell(x + u * 0.38, y + u * 0.2, u * 0.5), '#c7284f'); b.fill(flat(x - u * 0.85, y + u * 0.02, x + u * 0.85, y + u * 0.02, x, y - u), '#c7284f'); });
    if (k === 6) all(u * 4.4, (x) => b.fill(box(x, 0, u * 2.1, h * 2), '#ffffff'));
    if (k === 7) { for (let x = x0 - h; x < x1 + h; x += u * 1.1) { b.line(seg(x, -h, x + h * 2, h), u * 0.13, '#8d86a8'); b.line(seg(x, h, x + h * 2, -h), u * 0.13, '#8d86a8'); } }
    if (k === 8) { b.fill(box((x0 + x1) / 2 - u, 0, u * 2.8, h * 2), '#fff36b'); for (const s of [-1, 1]) line(b, seg((x0 + x1) / 2 - u + s * u * 1.4, h, (x0 + x1) / 2 - u + s * u * 1.4, -h), u * 0.28); }
    if (k === 9) { const l: Pt[] = []; for (let x = x0, i = 0; x < x1 + u; x += u, i++) l.push([x, i % 2 ? u * 0.75 : -u * 0.75]); b.line(l, u * 0.6, '#ffffff'); b.fill(box(x0, 0, u * 2.6, h * 2), '#ee4a3a'); }
    if (k === 10) { b.fill(ell(x1, h * 0.2, u * 3, h * 1.1), '#ff9db2'); b.fill(box(x0, 0, u * 2.6, h * 2), '#ff9db2'); }
    if (k === 11) all(u * 2.6, (x, i) => { const y = i % 2 ? u * 0.5 : -u * 0.4, q: Pt[] = []; for (let n = 0; n < 10; n++) { const a = Math.PI / 2 + n * Math.PI / 5, r = n % 2 ? u * 0.38 : u * 0.9; q.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } b.fill([q], '#ffe14d'); });
    b.fill(box((x0 + x1) / 2, -h * 0.62, x1 - x0 + 20, h * 0.3), INK, { alpha: 0.13 });
  });
  for (const l of p) b.line([...l, l[0]], u * 0.36, INK);
};
/** A sock lying on its side, the toe to the right. */
const LONG = (cut: number): Path => [curve(seg(-112 + cut, 22, -60 + cut * 0.5, 23, 0, 22, 44, 27, 84, 31, 112, 18, 110, -6, 88, -16, 68, -28, 40, -30, 8, -23, -60 + cut * 0.5, -23, -112 + cut, -22), true, 6)];
for (let k = 0; k < 12; k++) add('sock-' + k, 256, 84, (b) => {
  const cut = [0, 34, 10, 0, 6, 40, 0, 16, 4, 0, 50, 0][k], p = LONG(cut);
  if (k === 2) { for (const y of [16, -14]) ink(b, ell(-106, y, 13), '#ffffff', 4.5); }
  if (k === 7) for (const y of [-17, 0, 17]) ink(b, ell(-98, y, 11), '#ffffff', 4);
  if (k === 3) for (const [x, y, r] of [[88, 28, 13], [103, 18, 12], [111, 4, 11], [108, -10, 10]]) ink(b, ell(x, y, r), COLOR[3], 5);
  pattern(b, p, k, -112 + cut, 112, 30, 16);
  if (k === 5) { for (const s of [-1, 1]) ink(b, flat(-68, 0, -88, s * 17, -92, s * 2), '#ffffff', 4); ink(b, ell(-70, 0, 6), '#ffffff', 4); }
});
/** The same sock standing, for the list of what comes next. */
const TALL = (top: number): Path => [curve(seg(-20, top, 14, top, 15, 6, 22, -8, 36, -20, 34, -34, 10, -38, -14, -34, -23, -18, -21, 4), true, 6)];
for (let k = 0; k < 12; k++) add('bud-' + k, 96, 96, (b) => { const top = [40, 28, 34, 40, 38, 22, 40, 34, 38, 40, 14, 40][k]; if (k === 2) for (const x of [-16, 12]) ink(b, ell(x, 36, 8), '#ffffff', 4); if (k === 3) for (const [x, y] of [[34, -16], [38, -26], [32, -36], [22, -40]]) ink(b, ell(x, y, 7), COLOR[3], 4); const p = TALL(top);
  // The pattern runs across the leg, so it is painted lying and stood up by turning the drawing plane.
  const turn = new Proxy(b, { get: (t, q) => { const r = (l: Path): Path => l.map((m) => m.map(([x, y]) => [y, -x] as Pt)); if (q === 'fill') return (l: Path, ...a: unknown[]) => (t.fill as (...z: unknown[]) => unknown).call(t, r(l), ...a); if (q === 'line') return (l: Pt[], ...a: unknown[]) => (t.line as (...z: unknown[]) => unknown).call(t, r([l])[0], ...a); if (q === 'within') return (l: Path, fn: () => void) => t.within(r(l), fn); const v = (t as unknown as Record<string | symbol, unknown>)[q]; return typeof v === 'function' ? v.bind(t) : v; } });
  pattern(turn as Brush, p.map((l) => l.map(([x, y]) => [-y, x] as Pt)), k, -top, 40, 34, 11); });
for (let k = 0; k < 12; k++) add('roll-' + k, 92, 84, (b) => { b.fill(ell(4, -8, 40, 32), INK, { alpha: 0.25 }); pattern(b, ell(0, 0, 38, 31), k, -38, 38, 31, 13); const q = lump(-34, 8, 0, 20, 34, 8, 30, 24, 0, 33, -30, 24); ink(b, q, blend(COLOR[k], '#ffffff', 0.35), 4.5); line(b, bow(-10, 24, 0, 27, 12, 24), 3.5); });

// ── People ──
interface Who { skin: string; hair: string; style: number; hat?: number; cloth: string; trim: string; extra?: number }
/** The woman of the shop first, then the fourteen who bring the loads. */
export const PEOPLE: Who[] = [
  { skin: '#ffd3ae', hair: '#8d86a8', style: 0, cloth: TOMATO, trim: '#ffffff', extra: 1 },
  { skin: '#ffd9b8', hair: '#5a3324', style: 1, cloth: '#63c3ee', trim: '#ffffff' }, { skin: '#c98a5e', hair: INK, style: 2, cloth: MUSTARD, trim: '#ffffff', extra: 2 }, { skin: '#ffe1c4', hair: '#2b4a8c', style: 3, hat: 1, cloth: '#f8bb3d', trim: '#ee4a3a' }, { skin: '#f3b98a', hair: '#a8571c', style: 2, hat: 2, cloth: '#ffffff', trim: '#ee4a3a' },
  { skin: '#ffd9b8', hair: INK, style: 4, cloth: '#2b4a8c', trim: '#c9b3f2', extra: 3 }, { skin: '#8d5a3a', hair: INK, style: 5, cloth: PINK, trim: '#ffffff', extra: 4 }, { skin: '#ffe6d2', hair: '#8a4fc0', style: 3, hat: 3, cloth: INK, trim: '#f8bb3d' }, { skin: '#f3b98a', hair: '#f0a03a', style: 1, cloth: '#a8571c', trim: MUSTARD, extra: 5 },
  { skin: '#c98a5e', hair: '#5a3324', style: 2, hat: 4, cloth: '#5cb85a', trim: '#ee4a3a' }, { skin: '#ffd9b8', hair: '#f0a03a', style: 6, cloth: '#8edcc4', trim: '#ffffff' }, { skin: '#8d5a3a', hair: INK, style: 1, cloth: '#8a4fc0', trim: '#ffffff', extra: 6 }, { skin: '#ffe1c4', hair: '#e9e4f0', style: 5, cloth: '#ffffff', trim: '#63c3ee', extra: 1 },
  { skin: '#ffd9b8', hair: '#ee4a3a', style: 0, hat: 5, cloth: '#f8bb3d', trim: '#ee4a3a', extra: 7 }, { skin: '#f3b98a', hair: '#ffffff', style: 7, cloth: '#1f6b4c', trim: '#ffffff', extra: 3 },
];
const person = (b: Brush, o: Who, mood: number): void => {
  const at = (p: Path): Path => p;
  ink(b, at([curve(seg(-104, -124, -92, -66, -46, -44, 46, -44, 92, -66, 104, -124), true, 6)]), o.cloth, 6);
  dots(b, [curve(seg(0, -124, 20, -46, 92, -66, 104, -124), true, 6)], INK, 12, 0.05, 0.3, 0.28);
  ink(b, flat(-34, -46, 0, -80, -10, -40), o.trim, 5); ink(b, flat(34, -46, 0, -80, 10, -40), o.trim, 5);
  if (o.style === 1 || o.style === 5 || o.style === 6) ink(b, o.style === 6 ? lump(-84, 0, -92, -60, -60, -78, -40, -20, 40, -20, 60, -78, 92, -60, 84, 0, 60, 60, -60, 60) : lump(-74, 20, -80, -30, -46, -46, 46, -46, 80, -30, 74, 20, 50, 70, -50, 70), o.hair, 6);
  if (o.style === 4) ink(b, ell(0, 92, 30, 26), o.hair, 6);
  ink(b, box(0, -46, 40, 34, 12), o.skin, 5); for (const s of [-1, 1]) ink(b, ell(s * 64, 6, 13, 16), o.skin, 5);
  const face = [curve(seg(-62, 30, -58, -14, -34, -46, 0, -54, 34, -46, 58, -14, 62, 30, 40, 68, 0, 76, -40, 68), true)] as Path; ink(b, face, o.skin, 6); dots(b, [curve(seg(20, -50, 40, 0, 62, 30, 58, -14, 34, -46), true)], '#d9534a', 11, 0.12, 0.34, 0.35);
  // Hair
  const h = o.hair;
  if (o.style === 0) { for (const [x, y] of [[-50, 52], [-24, 74], [8, 80], [38, 70], [58, 46]]) { ink(b, ell(x, y, 21, 19), h, 5); line(b, bow(x - 9, y, x, y + 7, x + 9, y), 3.5); } }
  if (o.style === 1 || o.style === 6) ink(b, lump(-66, 26, -60, 66, 0, 88, 60, 66, 66, 26, 40, 50, 6, 36, -36, 50), h, 6);
  if (o.style === 2) ink(b, lump(-64, 34, -52, 74, 0, 90, 54, 72, 64, 34, 30, 54, -30, 56), h, 6);
  if (o.style === 3) ink(b, lump(-66, 22, -58, 70, 0, 86, 58, 70, 66, 22, 52, 34, 0, 34, -52, 34), h, 6);
  if (o.style === 4) ink(b, lump(-64, 32, -46, 72, 0, 82, 46, 72, 64, 32, 0, 62), h, 6);
  if (o.style === 5) { for (const [x, y] of [[-62, 34], [-44, 64], [-14, 78], [18, 78], [46, 62], [62, 32]]) ink(b, ell(x, y, 24), h, 5); b.fill(ell(0, 62, 44, 20), h); }
  if (o.style === 7) for (const s of [-1, 1]) ink(b, lump(s * 62, 44, s * 80, 20, s * 70, -14, s * 58, 0), h, 5);
  // Hats
  if (o.hat === 1) { ink(b, lump(-70, 40, -56, 92, 0, 108, 56, 92, 70, 40), '#ffe14d', 6); ink(b, lump(-86, 44, 0, 34, 86, 44, 0, 56), '#ffe14d', 6); }
  if (o.hat === 2) { ink(b, lump(-62, 44, -50, 92, 0, 102, 50, 92, 62, 44), TOMATO, 6); ink(b, lump(20, 48, 96, 34, 60, 56), TOMATO, 6); ink(b, ell(0, 74, 14), '#ffffff', 4); }
  if (o.hat === 3) { ink(b, box(0, 96, 88, 66, 6), INK, 5); b.fill(box(0, 74, 84, 14), MUSTARD); ink(b, box(0, 62, 140, 14, 7), INK, 5); }
  if (o.hat === 4) { ink(b, lump(-64, 40, -44, 88, 0, 100, 44, 88, 64, 40), TOMATO, 6); ink(b, box(0, 46, 136, 24, 12), '#ffffff', 5); ink(b, ell(0, 106, 14), '#ffffff', 5); }
  if (o.hat === 5) { ink(b, flat(-34, 78, 34, 78, 0, 134), '#63c3ee', 5); for (const y of [90, 108]) b.fill(ell(0, y, 6), '#ffffff'); ink(b, ell(0, 132, 9), '#ffffff', 4); }
  // Face
  const look = mood === 1 ? 1 : 0;
  for (const s of [-1, 1]) { if (look) line(b, bow(s * 25 - 12, 14, s * 25, 23, s * 25 + 12, 14), 5.5); else { ink(b, ell(s * 25, 17, 12, 14), '#ffffff', 4); b.fill(ell(s * 25 + (mood === 2 ? 0 : 2), mood === 2 ? 10 : 16, 6, 7), INK); } line(b, mood === 2 ? seg(s * 40, 42, s * 14, 34) : bow(s * 40, 38, s * 27, 44, s * 13, 38), 5.5); }
  line(b, bow(-4, 8, 8, -6, -4, -8), 4.5);
  if (mood === 1) { ink(b, [curve(seg(-22, -18, 0, -22, 22, -18, 14, -38, -14, -38), true)], '#8f1f33', 4.5); b.fill(ell(0, -33, 9, 5), PINK); } else line(b, mood === 2 ? bow(-16, -32, 0, -23, 16, -32) : bow(-15, -26, 0, -32, 17, -23), 5);
  if (o.extra === 1) { for (const s of [-1, 1]) b.line([...ell(s * 25, 16, 19)[0], ell(s * 25, 16, 19)[0][0]], 4.5, '#ee4a3a'); line(b, seg(-6, 18, 6, 18), 4.5, '#ee4a3a'); }
  if (o.extra === 2) { b.fill(lump(-44, -20, 0, -12, 44, -20, 34, -50, 0, -56, -34, -50), INK); line(b, bow(-12, -30, 0, -34, 12, -30), 5, o.skin); }
  if (o.extra === 3) { ink(b, lump(-34, -14, 0, -10, 34, -14, 18, -24, 0, -18, -18, -24), h === '#ffffff' ? h : INK, 4); }
  if (o.extra === 4) for (const s of [-1, 1]) ink(b, ell(s * 66, -18, 8), '#ffe14d', 4);
  if (o.extra === 5) { ink(b, box(0, 52, 128, 16, 6), TOMATO, 4.5); }
  if (o.extra === 6) { ink(b, flat(-12, -52, -46, -40, -46, -68), '#ffffff', 4); ink(b, flat(12, -52, 46, -40, 46, -68), '#ffffff', 4); }
  if (o.extra === 7) { ink(b, ell(0, -4, 13), TOMATO, 4.5); for (const s of [-1, 1]) b.fill(ell(s * 42, -8, 10), PINK); }
};
PEOPLE.forEach((o, i) => ['', '-glad', '-sorry'].forEach((m, j) => { if (!j || !i || j === 1) add(`who-${i}${m}`, 236, 290, (b) => { person(b, o, j); }); }));

// ── The machine ──
const TINT: [string, string, string][] = [['#f6c46a', '#ee8a3a', '#e8603c'], ['#a9d8f0', '#5fa6dc', '#eef8ff'], ['#ffc4d2', '#ff8fab', '#fff0f4']];
const room = (b: Brush, n: number, title: boolean): void => {
  const [c, d, e] = TINT[n]; b.fill(box(0, 0, 760, 1440), c); dots(b, box(0, 0, 760, 1440), d, 22, 0.02, 0.4);
  // What the season throws about
  for (let i = 0; i < 22; i++) { const x = (i * 197) % 720 - 360, y = 690 - (i * 131) % 1380, a = i * 47; if (n === 0) ink(b, move(lump(-17, 0, -4, 11, 17, 0, -4, -11), x, y, 1, a), e, 3); else if (n === 1) for (const q of [0, 60, 120]) { const r = (q + a) * Math.PI / 180; b.line(seg(x - Math.cos(r) * 14, y - Math.sin(r) * 14, x + Math.cos(r) * 14, y + Math.sin(r) * 14), 4, '#ffffff'); } else for (let q = 0; q < 5; q++) { const r = (q * 72 + a) * Math.PI / 180; b.fill(ell(x + Math.cos(r) * 8, y + Math.sin(r) * 8, 7), e); } }
  if (title) return;
  const body = box(0, -30, 704, 1280, 34); b.fill(box(10, -42, 704, 1280, 34), INK); ink(b, body, CREAM, 7); dots(b, body, '#e9c98f', 18, 0, 0.32, 0.6);
  // Where the pairs come down
  const well = box(0, -194, 656, 838, 20); ink(b, well, '#3b3660', 7); b.within(well, () => { b.fill(box(0, -194, 10, 838), INK); for (const s of [-1, 1]) { b.fill(flat(s * 165 - 130, 225, s * 165 + 130, 225, s * 165 + 118, -160, s * 165 - 118, -160), '#4d4779'); } });
  // Drawers: eight shelves of glass
  for (const s of [-1, 1]) { const g = box(s * 165, -384, 300, 444, 12); ink(b, g, '#cfeef0', 7); b.within(g, () => { b.fill(flat(s * 165 - 150, -300, s * 165 - 40, -162, s * 165 + 30, -162, s * 165 - 150, -390), '#ffffff', { alpha: 0.55 }); for (let i = 1; i < 8; i++) b.fill(box(s * 165, -604 + i * 54, 300, 3), '#8fc4cb'); b.fill(box(s * 165, -604 + 6 * 54, 300, 5), TOMATO, { alpha: 0.7 }); }); b.line([...g[0], g[0][0]], 7, INK); ink(b, box(s * 165, -632, 110, 22, 11), MUSTARD, 5); }
  // The list of what comes next
  const list = box(246, 408, 176, 346, 18); ink(b, list, INK, 6); b.fill(box(246, 408, 160, 330, 12), '#fff9e8'); b.fill(box(246, 298, 160, 110, 12), '#ffe28a'); for (const y of [355, 463]) b.fill(box(246, y, 160, 5), INK);
  for (const [x, y] of [[-326, 586], [326, 586], [-326, -648], [326, -648]]) { ink(b, ell(x, y, 8), STEEL, 3.5); line(b, seg(x - 5, y - 4, x + 5, y + 4), 3); }
};
for (let n = 0; n < 3; n++) { add('bg-' + n, 740, 1420, (b) => room(b, n, false), 1); add('wall-' + n, 740, 1420, (b) => room(b, n, true), 1); }
add('drum', 400, 400, (b) => { ink(b, ell(0, 0, 178), STEEL, 8); dots(b, ell(0, 0, 178), '#8fa0ae', 14, 0.05, 0.36); ink(b, ell(0, 0, 146), '#26345e', 8); b.within(ell(0, 0, 144), () => { for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; b.line(seg(Math.cos(a) * 60, Math.sin(a) * 60, Math.cos(a) * 150, Math.sin(a) * 150), 12, '#3a4c84'); } }); });
add('glass', 400, 400, (b) => { b.line(bow(-104, 30, -84, 76, -34, 108), 17, '#ffffff', { alpha: 0.85 }); b.fill(ell(-4, 112, 9), '#ffffff', { alpha: 0.85 }); b.line([...ell(0, 0, 146)[0], ell(0, 0, 146)[0][0]], 8, INK); ink(b, box(160, 0, 26, 74, 12), MUSTARD, 5); });

// ── Small things ──
add('shut', 336, 120, (b) => { for (const s of [-1, 1]) ink(b, move(box(0, 0, 330, 30, 6), 0, 0, 1, s * 14), '#ffe14d', 5); });
add('bang', 300, 240, (b) => { const p: Pt[] = []; for (let i = 0; i < 28; i++) { const a = i * Math.PI / 14, r = i % 2 ? 0.66 : 0.92 + (i % 3) * 0.04; p.push([Math.cos(a) * 144 * r, Math.sin(a) * 112 * r]); } b.fill([p.map(([x, y]) => [x + 6, y - 7] as Pt)], INK); ink(b, [p], '#ffe14d', 6); dots(b, [p.map(([x, y]) => [x * 0.86, y * 0.86] as Pt)], '#ff8a33', 14, 0, 0.36); });
add('puff', 60, 60, (b) => ink(b, lump(-20, -8, -24, 8, -8, 20, 10, 20, 24, 6, 18, -14, 0, -20), '#ffffff', 5));
add('swap', 130, 80, (b) => { for (const s of [-1, 1]) { const f = (...p: number[]): Path => [seg(...p).map(([x, y]) => [x * s, y * s] as Pt)]; ink(b, f(-50, 10, 14, 10, 14, -2, 52, 18, 14, 38, 14, 26, -50, 26), s < 0 ? TOMATO : MINT, 5); } });
add('star', 60, 60, (b) => { const q: Pt[] = []; for (let n = 0; n < 10; n++) { const a = Math.PI / 2 + n * Math.PI / 5, r = n % 2 ? 11 : 25; q.push([Math.cos(a) * r, Math.sin(a) * r]); } ink(b, [q], '#ffe14d', 5); });
add('hand', 110, 90, (b) => { ink(b, [curve(seg(48, 8, 48, -6, 10, -10, 14, -30, -6, -38, -38, -30, -44, 6, -26, 24, 0, 14), true, 6)], '#ffffff', 5.5); line(b, seg(10, -10, -8, -10), 4); line(b, seg(8, -22, -8, -22), 4); });
add('eyes', 90, 50, (b) => { for (const s of [-1, 1]) { ink(b, ell(s * 17, 0, 15, 17), '#ffffff', 4.5); b.fill(ell(s * 17 + 5, 0, 7, 9), INK); } }); add('i-clock', 60, 60, (b) => { ink(b, ell(0, 0, 23), '#ffffff', 5); line(b, seg(0, 14, 0, 0, 10, -5), 5); });
add('i-pause', 60, 60, (b) => { for (const s of [-1, 1]) b.fill(box(s * 10, 0, 12, 38, 2), CREAM); }); add('i-dark', 60, 60, (b) => ink(b, flat(20, 0, -14, 22, -14, -22), MUSTARD, 5)); add('i-back', 60, 60, (b) => b.fill(flat(-20, 0, 12, 22, 12, -22), CREAM)); add('i-next', 60, 60, (b) => b.fill(flat(20, 0, -12, 22, -12, -22), CREAM));

const KINDS: Record<string, [string, string]> = { red: [TOMATO, '#b8261f'], green: ['#3aa884', '#1f7a5c'], lamp: ['#ef8f1f', '#c0640a'], dark: [NAVY, '#1c3266'], plain: ['#8a4fc0', '#623091'], off: ['#a9a4b8', '#8a859a'] };
const made = new Set<string>();
export class Art {
  private tool;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string {
    if (FILES.includes(name) || made.has(name)) return name;
    const b = new Brush(w, h, k); draw(b);
    this.tool.write(name, b.pixels(), { width: w, height: h }); made.add(name);
    return name;
  }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  /** A box of the comic with a hard shadow. */
  sheet(w: number, h: number, color = CREAM): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 28, h + 32, w * h > 160000 ? 1.3 : 2, (b) => { const p = box(0, 0, w, h, 8); b.fill(box(7, -9, w, h, 8), INK); ink(b, p, color, 5); if (h > 200) dots(b, box(w / 2 - 70, -h / 2 + 70, 136, 136), INK, 13, 0, 0.26, 0.12); }); }
  /** What somebody says; the tail points down to the left or right. */
  speech(w: number, h: number, tail: number): string { return this.make(`speech-${w}-${h}-${tail}`, w + 30, h + 90, 2, (b) => { const p = box(0, 22, w, h, 26), t = flat(tail - 20, 26 - h / 2, tail + 22, 26 - h / 2, tail - (tail > 0 ? -22 : 22), -h / 2 - 20); b.fill(move(p, 6, -8), INK); ink(b, p, '#ffffff', 5); ink(b, t, '#ffffff', 5); b.fill(box(0, 22, w - 6, h - 6, 24), '#ffffff'); }); }
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 28, h + 30, 2, (b) => { const [c, d] = KINDS[kind], p = box(0, 3, w, h - 4, 8); b.fill(box(7, -7, w, h - 4, 8), INK); ink(b, p, c, 5); dots(b, box(0, 3, w - 6, h - 10, 6), d, 13, 0, 0.42); b.fill(box(0, h / 2 - 8, w - 22, 5, 2), '#ffffff', { alpha: 0.55 }); }); }
}
