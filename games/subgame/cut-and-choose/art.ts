// You Cut, I Choose, every picture: soft modelling clay on a powder blue cloth, lit from the upper left, with thumb marks; guests as small busts.
// A file of the same name in assets/ (listed in files.ts, see files.mjs) takes the place of the painting. The cake itself is modelled by cake.ts.

import type { Ctx } from '../../../engine/api/core';
import { paint, type PixelData } from '../../../engine/api/paint';
import { blend, blob, box, Brush, curve, ell, move, noise, poly, type Path, type Pt } from './brush';
import { FILES } from './files';

export const PLUM = '#53304c', CLOTH = '#a9c4de', BUTTER = '#f7d67e', CHERRY = '#dc4440', COCOA = '#7a4a30', CREAM = '#fff3dd', LEAF = '#7fae5b', PINK = '#f3a3ad', MILK = '#fffaf0';
/** Colour of each kind: strawberry, chocolate, cream rose, walnut, sugar star. */
export const KIND = [CHERRY, COCOA, '#f7b3c2', '#c98d52', '#8d7bd0'];
interface Item { w: number; h: number; k: number; draw: (b: Brush) => void }
export const ART: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: (b: Brush) => void, k = 2): void => { ART[name] = { w: w, h: h, k: k, draw: draw }; };
const seg = (...p: number[]): Pt[] => { const o: Pt[] = []; for (let i = 0; i < p.length; i += 2) o.push([p[i], p[i + 1]]); return o; };
const bow = (...p: number[]): Pt[] => curve(seg(...p));
const lump = (...p: number[]): Path => blob(...seg(...p));
const flat = (...p: number[]): Path => poly(...seg(...p));
const star = (r: number, x = 0, y = 0, n = 5, deep = 0.5): Path => { const q: Pt[] = []; for (let i = 0; i < n * 2; i++) { const a = Math.PI / 2 + i * Math.PI / n, u = i % 2 ? r * deep : r; q.push([x + Math.cos(a) * u, y + Math.sin(a) * u]); } return [curve(q, true, 3)]; };

/** A lump of clay: soft shadow below, dark at the lower right, light at the upper left, a gloss and a few thumb lines. `d` is about how thick it is. */
export function clay(b: Brush, p: Path, color: string, d = 10, how: { shadow?: boolean; marks?: boolean } = {}): void {
  if (how.shadow !== false) b.fill(p, '#3a2350', { dx: d * 0.35, dy: -d * 0.55, blur: d * 0.8, alpha: 0.36 });
  b.fill(p, blend(color, '#4a1f3f', 0.36));
  b.within(p, () => {
    b.fill(p, color, { dx: -d * 0.22, dy: d * 0.3, blur: d * 0.55 });
    b.fill(p, blend(color, '#ffffff', 0.5), { dx: -d * 0.95, dy: d * 1.05, blur: d * 0.9, alpha: 0.16 });
    let x0 = 1e9, x1 = -1e9, y1 = -1e9, y0 = 1e9; for (const l of p) for (const [x, y] of l) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const w = x1 - x0, h = y1 - y0, m = Math.min(w, h);
    b.fill(ell(x0 + w * 0.32, y1 - h * 0.24, m * 0.17, m * 0.085, 32), '#ffffff', { alpha: 0.42, blur: Math.max(1.5, m * 0.05) });
    if (how.marks !== false && m > 40) for (let i = 0; i < 4; i++) b.line(bow(x0 + w * 0.56 + i * 3, y0 + h * 0.2 + i * 5, x0 + w * 0.68, y0 + h * 0.27 + i * 5.2, x0 + w * 0.8 - i * 3, y0 + h * 0.2 + i * 5), 1.3, blend(color, '#4a1f3f', 0.4), { alpha: 0.22 });
  });
}

// ── What lies on a cake, from above ──
const BIT: ((b: Brush) => void)[] = [
  (b) => { clay(b, lump(0, -37, 27, -12, 31, 14, 14, 27, -14, 27, -31, 14, -27, -12), CHERRY, 13); for (const [x, y] of [[-13, 7], [3, 11], [17, 5], [-17, -7], [-3, -5], [11, -9], [-6, -20], [5, -23]]) b.fill(ell(x, y, 2.1, 3), '#ffe08a'); clay(b, star(17, 0, 24, 5, 0.42), LEAF, 5, { marks: false }); },
  (b) => { const p = box(0, 0, 58, 58, 9); clay(b, move(p, 0, 0, 1, 9), COCOA, 13); for (const [x, y] of [[-12, 13], [14, 10], [-14, -12], [11, -15]]) { const q = move(box(0, 0, 19, 19, 4), x, y, 1, 9); b.fill(q, '#4c2a1c', { dx: 1.5, dy: -2, alpha: 0.55 }); b.fill(q, '#8f5a3b'); b.fill(move(q, 0, 0), '#ffffff', { alpha: 0.08 }); } },
  (b) => { clay(b, star(37, 0, 0, 8, 0.8), '#fbc3cf', 11); for (let i = 0; i < 3; i++) { const r = 25 - i * 9; b.line(bow(-r, -2, -r * 0.4, r * 0.9, r * 0.8, r * 0.5, r * 0.7, -r * 0.6, -r * 0.2, -r * 0.9), 5, '#d9788d', { alpha: 0.6 }); b.line(bow(-r - 1, 1, -r * 0.4 - 1, r * 0.9 + 2, r * 0.8 - 1, r * 0.5 + 2), 3, '#ffffff', { alpha: 0.65 }); } },
  (b) => { clay(b, lump(-7, 34, -28, 28, -36, 4, -28, -24, -7, -34, 0, -28, 7, -34, 28, -24, 36, 4, 28, 28, 7, 34, 0, 28), '#d09a5e', 12, { marks: false }); for (const s of [-1, 1]) { b.line(bow(s * 9, 22, s * 20, 15, s * 11, 5, s * 24, -3, s * 11, -11, s * 18, -21), 5.5, '#85552c', { alpha: 0.75 }); b.line(bow(s * 9 - 1, 24, s * 20 - 1, 17, s * 11 - 1, 7, s * 24 - 1, -1), 2, '#ffe2b0', { alpha: 0.7 }); } b.line(seg(0, 26, 0, -26), 4.5, '#6d421f'); },
  (b) => { clay(b, star(36, 0, 0, 8, 0.62), '#9c89e2', 10, { marks: false }); clay(b, star(20, -2, 3, 8, 0.66), '#c4b6fa', 6, { shadow: false, marks: false }); b.fill(ell(-7, 9, 5), '#ffffff', { alpha: 0.8 }); },
];
BIT.forEach((f, i) => add('bit-' + i, 96, 96, f));
add('house', 190, 190, (b) => { clay(b, box(0, -12, 124, 112, 8), '#8f5a3b', 18); clay(b, flat(-78, 26, 0, 84, 78, 26, 70, 8, -70, 8), COCOA, 13); for (let i = 0; i < 5; i++) b.fill(ell(-58 + i * 29, 12, 15, 9), CREAM); clay(b, box(0, -38, 34, 58, 12), CREAM, 5); clay(b, box(-40, -20, 24, 24, 5), BUTTER, 4, { marks: false }); clay(b, box(40, -20, 24, 24, 5), BUTTER, 4, { marks: false }); clay(b, ell(0, 52, 9), CHERRY, 4, { marks: false }); });

// ── Table ware ──
add('plate', 380, 180, (b) => { clay(b, ell(0, 0, 176, 74), MILK, 16, { marks: false }); b.fill(ell(0, 2, 132, 50), '#e6ddec', { alpha: 0.8 }); b.fill(ell(2, -1, 130, 49), '#fdf6ee'); b.line(ell(0, 0, 160, 64)[0], 4, PINK, { alpha: 0.9 }, true); });
add('knife', 86, 420, (b) => { clay(b, lump(-17, -14, -21, 60, -18, 140, 2, 200, 14, 150, 16, 60, 15, -14), '#e8e6f2', 9, { marks: false }); b.line(bow(10, -8, 11, 60, 9, 140, 3, 186), 3, '#ffffff', { alpha: 0.9 }); clay(b, box(0, -34, 46, 30, 8), BUTTER, 8, { marks: false }); clay(b, lump(-17, -46, -21, -110, -20, -180, 0, -202, 20, -180, 21, -110, 17, -46), CHERRY, 13); });
add('knob', 104, 104, (b) => { b.fill(ell(0, 0, 47), '#ffffff', { alpha: 0.35 }); clay(b, ell(0, 0, 33), BUTTER, 12, { marks: false }); b.fill(ell(0, 0, 10), '#d79a35'); });
add('dot', 20, 20, (b) => { b.fill(ell(0, 0, 8), PLUM, { alpha: 0.35, dx: 1, dy: -2 }); b.fill(ell(0, 0, 7), '#ffffff'); });
add('tail', 60, 60, (b) => { b.fill(flat(-24, 26, 24, 26, -20, -26), MILK); });
add('ring', 120, 120, (b) => { b.line(ell(0, 0, 50)[0], 9, '#ffffff', {}, true); b.line(ell(0, 0, 50)[0], 4, CHERRY, {}, true); });

// ── Small signs ──
const icon = (n: string, f: (b: Brush) => void, s = 72): void => add(n, s, s, f);
icon('i-pause', (b) => { for (const s of [-1, 1]) clay(b, box(s * 11, 0, 14, 42, 6), MILK, 4, { marks: false }); });
icon('i-back', (b) => clay(b, lump(-24, 0, 10, 24, 18, 18, 18, -18, 10, -24), MILK, 4, { marks: false }));
icon('i-next', (b) => clay(b, lump(24, 0, -10, 24, -18, 18, -18, -18, -10, -24), MILK, 4, { marks: false }));
icon('i-lock', (b) => { b.line(bow(-12, 4, -12, 20, 0, 28, 12, 20, 12, 4), 8, '#8a7a9a'); clay(b, box(0, -10, 42, 34, 9), '#b9a9c9', 7, { marks: false }); b.fill(ell(0, -8, 5), PLUM); });
icon('heart', (b) => clay(b, lump(0, -27, 26, -2, 27, 17, 13, 26, 0, 15, -13, 26, -27, 17, -26, -2), CHERRY, 8, { marks: false }));
icon('rim', (b) => { b.line(ell(0, 0, 24)[0], 7, '#9d8fae', {}, true); b.line(seg(-15, -15, 15, 15), 7, '#9d8fae'); });
icon('candy', (b) => { clay(b, flat(-34, 16, -14, 6, -14, -6, -34, -16), PINK, 5, { marks: false }); clay(b, flat(34, 16, 14, 6, 14, -6, 34, -16), PINK, 5, { marks: false }); clay(b, ell(0, 0, 20, 18), '#e8688a', 7, { marks: false }); b.line(bow(-8, 14, -2, 0, -8, -14), 4, MILK, { alpha: 0.8 }); b.line(bow(7, 15, 12, 0, 7, -15), 4, MILK, { alpha: 0.8 }); });
icon('both', (b) => { clay(b, move(lump(0, -27, 26, -2, 27, 17, 13, 26, 0, 15, -13, 26, -27, 17, -26, -2), 9, 6, 0.72), PINK, 6, { marks: false }); clay(b, move(lump(0, -27, 26, -2, 27, 17, 13, 26, 0, 15, -13, 26, -27, 17, -26, -2), -8, -5, 0.78), CHERRY, 6, { marks: false }); });
icon('fork', (b) => { for (const x of [-10, 0, 10]) b.line(seg(x, 28, x, 6), 5, PLUM); b.line(bow(-10, 7, 0, -2, 10, 7), 6, PLUM); b.line(seg(0, 0, 0, -28), 8, PLUM); });
icon('ask', (b) => { b.line(bow(-12, 12, -8, 24, 8, 24, 12, 12, 2, 2, 0, -8), 9, '#a493b8'); b.fill(ell(0, -22, 6), '#a493b8'); });
add('cake-no', 48, 48, (b) => clay(b, ell(0, 0, 16), '#cdd9ea', 5, { marks: false })); add('cake-you', 48, 48, (b) => clay(b, ell(0, 0, 16), CHERRY, 6, { marks: false })); add('cake-they', 48, 48, (b) => clay(b, ell(0, 0, 16), '#5f86bd', 6, { marks: false }));
add('hand', 110, 120, (b) => clay(b, [curve(seg(-9, 52, 9, 52, 13, 14, 34, 8, 41, -18, 28, -48, -18, -48, -34, -20, -30, -2, -14, 2), true, 6)], '#ffe0c4', 11));
add('recipe', 220, 260, (b) => { clay(b, box(0, 0, 180, 220, 12), CREAM, 14); clay(b, box(-80, 0, 20, 220, 8), CHERRY, 8, { marks: false }); clay(b, ell(14, 26, 50), BUTTER, 10, { marks: false }); clay(b, move(lump(0, -37, 27, -12, 31, 14, 14, 27, -14, 27, -31, 14, -27, -12), 14, 28, 0.8), CHERRY, 7, { marks: false }); for (let i = 0; i < 3; i++) b.line(seg(-36, -52 - i * 16, 62 - i * 14, -52 - i * 16), 5, '#d9c3a6'); });
// Tools, each on its small board
const TOOL: ((b: Brush) => void)[] = [
  (b) => { b.line(seg(26, -30, -2, 4), 10, '#c9c4dc'); clay(b, ell(-13, 17, 20, 16, 42), '#e8e6f2', 7, { marks: false }); for (const [x, y, c] of [[-20, 20, CHERRY], [-8, 22, '#8d7bd0'], [-12, 11, LEAF]] as [number, number, string][]) b.fill(ell(x, y, 5), c); },
  (b) => { b.line(seg(22, -34, -6, 4), 9, '#b9804a'); b.line(bow(-20, 8, -8, 0, 0, 14), 6, '#e8e6f2'); b.line(seg(-20, 8, -30, 24), 5, '#e8e6f2'); b.line(seg(-10, 5, -20, 28), 5, '#e8e6f2'); b.line(seg(0, 14, -9, 34), 5, '#e8e6f2'); },
  (b) => { clay(b, [curve(seg(-30, -26, -14, -12, -18, 2, -2, 8, -4, 22, 14, 26, 32, 32, 20, 4, -4, -22, -20, -34), true, 6)], '#e8e6f2', 7, { marks: false }); clay(b, ell(-26, -28, 11, 8, 42), CHERRY, 5, { marks: false }); },
  (b) => { clay(b, lump(-36, -20, -30, 8, -12, 28, 12, 28, 30, 8, 36, -20, 20, -14, 8, -22, -6, -14, -20, -22), PINK, 9); for (const [x, y] of [[-14, 6], [8, 14], [16, -4]]) b.fill(ell(x, y, 4), MILK); },
  (b) => { clay(b, ell(0, -4, 36, 30), BUTTER, 8, { marks: false }); for (const s of [1, -1]) { b.line(bow(s * -18, -2 + s * 8, 0, s * 20, s * 18, s * 9), 6, PLUM); b.fill(flat(s * 26, s * 2, s * 25, s * 18, s * 11, s * 7), PLUM); } },
  (b) => { clay(b, box(0, 0, 52, 62, 6), '#7ea5cf', 8, { marks: false }); clay(b, box(-23, 0, 10, 62, 4), '#4f77a8', 4, { marks: false }); for (let i = 0; i < 3; i++) b.line(seg(-8, 16 - i * 13, 17, 16 - i * 13), 4, MILK); },
  (b) => { clay(b, ell(0, -2, 34), '#ead3a2', 9, { marks: false }); b.fill(ell(0, -2, 11), '#c4b2d8'); clay(b, box(-21, 20, 24, 24, 5), BUTTER, 6, { marks: false }); },
];
TOOL.forEach((f, i) => add('tool-' + i, 116, 116, (b) => { clay(b, ell(0, 0, 50), ['#cfe2c0', '#f6cfc2', '#d8d1ee', '#cfe2f4', '#f3c4cc', '#fbe6b8', '#cfe2c0'][i], 9, { marks: false }); f(b); }));

// ── Guests ──
interface Look { skin?: string; coat: string; hair: string; draw?: (b: Brush, front: boolean) => void; eyes?: number; glasses?: string; blush?: number }
const hair = (b: Brush, c: string, ...p: number[]): void => clay(b, lump(...p), c, 11);
const cap = (b: Brush, c: string): void => { clay(b, lump(-72, 62, -62, 108, -20, 134, 30, 132, 66, 104, 72, 62, 0, 74), c, 14); };
export const LOOK: Look[] = [
  { coat: BUTTER, hair: '#4a2f35', draw: (b, f) => { if (!f) { for (const s of [-1, 1]) clay(b, ell(s * 74, 92, 30), '#4a2f35', 13); return; } hair(b, '#4a2f35', -74, 30, -70, 90, -24, 118, 26, 118, 70, 90, 74, 30, 50, 66, 10, 60, -20, 72, -50, 60); for (const s of [-1, 1]) clay(b, ell(s * 56, 76, 9), CHERRY, 5, { marks: false }); }, blush: 1.4 },
  { coat: '#6fa0d8', hair: '#7b4a2c', draw: (b, f) => { if (!f) return; hair(b, '#7b4a2c', -76, 40, -72, 74, 72, 74, 76, 40, 58, 56, -58, 56); cap(b, LEAF); clay(b, lump(-20, 66, 40, 60, 96, 52, 90, 74, 40, 82, -20, 84), '#5f8f42', 9, { marks: false }); for (const [x, y] of [[-42, -4], [-32, -12], [-46, -16], [42, -4], [32, -12], [46, -16]]) b.fill(ell(x, y, 3), '#c9784a'); } },
  { coat: '#8d5f98', hair: '#6d5a78', glasses: '#b8860b', draw: (b, f) => { if (!f) { clay(b, ell(0, 132, 34, 28), '#6d5a78', 13); return; } hair(b, '#6d5a78', -78, 20, -76, 84, -30, 120, 30, 120, 76, 84, 78, 20, 62, 58, 30, 84, 0, 88, -30, 84, -62, 58); b.line(bow(-44, -96, -34, -122, -30, -152), 13, BUTTER); b.line(bow(44, -96, 34, -122, 30, -152), 13, BUTTER); for (let i = 0; i < 4; i++) for (const s of [-1, 1]) b.line(seg(s * 41, -106 - i * 12, s * 33, -108 - i * 12), 2.5, PLUM); } },
  { coat: '#5b7d8a', hair: '#59453c', skin: '#e2ab81', draw: (b, f) => { if (!f) return; hair(b, '#59453c', -60, -24, -70, 14, -50, 0, -26, -14, 0, -10, 26, -14, 50, 0, 70, 14, 60, -24, 40, -78, 0, -94, -40, -78); hair(b, '#59453c', -74, 40, -66, 100, 0, 124, 66, 100, 74, 40, 50, 70, -50, 70); clay(b, lump(-76, 52, -72, 80, 0, 92, 72, 80, 76, 52, 0, 64), MILK, 8, { marks: false }); b.line(seg(66, 66, 104, 96), 10, BUTTER); b.fill(ell(105, 97, 5), PLUM); } },
  { coat: CHERRY, hair: '#3a4a78', draw: (b, f) => { if (!f) return; hair(b, '#3a4a78', -74, 30, -68, 88, -26, 114, -34, 144, 6, 118, 60, 98, 74, 30, 44, 70, 0, 58, -44, 72); }, blush: 1.2 },
  { coat: '#4f86d0', hair: '#3a4a78', draw: (b, f) => { if (!f) return; hair(b, '#3a4a78', 74, 30, 68, 88, 26, 114, 34, 144, -6, 118, -60, 98, -74, 30, -44, 70, 0, 58, 44, 72); }, blush: 1.2 },
  { coat: MILK, hair: '#a9a4b4', draw: (b, f) => { if (!f) return; for (const s of [-1, 1]) hair(b, '#a9a4b4', s * 58, 26, s * 84, 20, s * 82, 60, s * 62, 74); clay(b, box(0, 92, 150, 15, 7), '#6d7894', 5, { marks: false }); clay(b, ell(0, 98, 26), '#dfe6f2', 9, { marks: false }); b.fill(ell(-6, 104, 9), '#ffffff', { alpha: 0.9 }); clay(b, lump(-14, -104, 14, -104, 22, -152, -22, -152), '#86c5bd', 7, { marks: false }); } },
  { coat: '#e8904a', hair: '#6b4230', skin: '#e8a878', draw: (b, f) => { if (!f) return; hair(b, '#6b4230', -76, 24, -74, 66, 74, 66, 76, 24, 60, 50, -60, 50); clay(b, lump(-78, 54, -70, 110, -20, 142, 20, 142, 70, 110, 78, 54, 0, 62), CHERRY, 14); clay(b, lump(-82, 48, -80, 72, 0, 82, 80, 72, 82, 48, 0, 58), MILK, 8, { marks: false }); clay(b, ell(0, 146, 17), MILK, 8, { marks: false }); b.line(bow(-70, -104, -20, -140, 60, -108), 11, BUTTER); }, blush: 2 },
  { coat: LEAF, hair: '#c07a42', draw: (b, f) => { if (!f) { hair(b, '#c07a42', -84, 40, -70, 104, 0, 128, 70, 104, 84, 40, 96, -40, 78, -112, 50, -90, -50, -90, -78, -112, -96, -40); return; } hair(b, '#c07a42', -76, 20, -72, 90, -20, 122, 30, 120, 72, 90, 76, 20, 60, 62, 20, 86, -30, 80, -60, 50); clay(b, star(27, 54, 88, 6, 0.6), PINK, 8, { marks: false }); clay(b, ell(54, 88, 8), BUTTER, 4, { marks: false }); }, blush: 1.3 },
  { coat: '#34507e', hair: '#f2eee6', skin: '#e5ab86', draw: (b, f) => { if (!f) return; hair(b, '#f2eee6', -74, 10, -62, -4, -24, -22, 0, -16, 24, -22, 62, -4, 74, 10, 66, -60, 30, -104, 0, -112, -30, -104, -66, -60); clay(b, lump(-84, 60, -92, 98, -40, 126, 40, 126, 92, 98, 84, 60, 0, 74), MILK, 14); clay(b, lump(-78, 52, -78, 72, 0, 84, 78, 72, 78, 52, 0, 60), '#26385c', 8, { marks: false }); clay(b, star(15, 0, 98, 5, 0.5), BUTTER, 5, { marks: false }); } },
  { coat: '#b58ad8', hair: '#f08a34', skin: '#fbe8da', draw: (b, f) => { if (!f) { for (const s of [-1, 1]) { clay(b, ell(s * 82, 40, 40, 44), '#f08a34', 15); clay(b, ell(s * 70, 82, 28), '#f08a34', 11); } return; } clay(b, flat(-24, 96, 24, 96, 14, 150, -14, 150), '#4f86d0', 9, { marks: false }); clay(b, ell(0, 96, 42, 11), '#4f86d0', 7, { marks: false }); clay(b, ell(0, -10, 19), CHERRY, 9, { marks: false }); for (const s of [-1, 1]) clay(b, lump(0, -112, s * 46, -92, s * 50, -138), BUTTER, 8, { marks: false }); } },
  { coat: '#4d4358', hair: '#2f2a38', draw: (b, f) => { if (!f) return; hair(b, '#2f2a38', -74, 34, -70, 90, -10, 116, 40, 112, 72, 84, 74, 34, 58, 72, 10, 74, -40, 92); b.line(bow(-6, -26, -28, -36, -46, -22), 9, '#2f2a38'); b.line(bow(6, -26, 28, -36, 46, -22), 9, '#2f2a38'); b.line(ell(30, 16, 24)[0], 5, '#d9a53a', {}, true); b.line(bow(52, 4, 62, -40, 50, -86), 3, '#d9a53a'); for (const s of [-1, 1]) clay(b, lump(0, -114, s * 32, -98, s * 34, -132), CHERRY, 7, { marks: false }); } },
  { coat: '#4f9c97', hair: '#e0bd6a', draw: (b, f) => { if (!f) { hair(b, '#e0bd6a', -84, 60, 84, 60, 88, -40, 60, -62, -60, -62, -88, -40); return; } hair(b, '#e0bd6a', -78, 10, -72, 80, 72, 80, 78, 10, 56, 54, -56, 54); clay(b, lump(-88, 72, -70, 122, 10, 138, 84, 110, 82, 72, 0, 70), '#7a3f68', 14); clay(b, ell(14, 138, 8, 12), '#7a3f68', 5, { marks: false }); b.line(bow(-58, -14, -44, -8, -32, -16), 9, '#5f86bd', { alpha: 0.9 }); b.fill(ell(50, -20, 7), BUTTER); } },
  { coat: '#a9603d', hair: '#4a342c', draw: (b, f) => { if (!f) return; hair(b, '#4a342c', -74, 34, -70, 92, -20, 118, 40, 116, 72, 86, 74, 34, 54, 68, -20, 78, -56, 62); clay(b, lump(0, -22, 34, -28, 46, -40, 20, -42, 0, -34, -20, -42, -46, -40, -34, -28), '#4a342c', 6, { marks: false }); } },
  { coat: '#e58aa0', hair: '#8a4a34', draw: (b, f) => { const c = '#8a4a34'; if (!f) { for (const [x, y] of [[-78, 60], [-88, 14], [-78, -34], [78, 60], [88, 14], [78, -34]]) clay(b, ell(x, y, 31), c, 12); return; } for (const [x, y] of [[-56, 88], [-20, 106], [20, 106], [56, 88]]) clay(b, ell(x, y, 30), c, 12); }, blush: 1.2 },
  { coat: '#8fc7a5', hair: '#8a4a34', draw: (b, f) => { if (!f) return; hair(b, '#8a4a34', -20, 94, -8, 132, 26, 128, 12, 112, 30, 98); }, eyes: 1.25, blush: 1.8 },
  { coat: MILK, hair: '#5a3a55', draw: (b, f) => { if (!f) { hair(b, '#5a3a55', -80, 50, 80, 50, 84, -20, 56, -50, -56, -50, -84, -20); return; } hair(b, '#5a3a55', -76, 20, -70, 74, 70, 74, 76, 20, 50, 58, 0, 48, -50, 58); clay(b, box(0, 100, 118, 52, 12), '#ffffff', 9, { marks: false }); for (const [x, y] of [[-46, 142], [46, 142], [0, 152]]) clay(b, ell(x, y, 38, 30), '#ffffff', 11, { marks: false }); clay(b, lump(-30, -106, 30, -106, 0, -146), CHERRY, 8, { marks: false }); }, blush: 1.3 },
  { coat: '#9a5a78', hair: '#f0ebf2', glasses: '#7a4a30', draw: (b, f) => { if (!f) { clay(b, ell(0, 128, 40, 33), '#f0ebf2', 14); return; } hair(b, '#f0ebf2', -78, 18, -74, 84, -26, 116, 0, 100, 26, 116, 74, 84, 78, 18, 60, 60, 24, 84, 0, 78, -24, 84, -60, 60); clay(b, lump(-112, -112, -60, -84, 0, -126, 60, -84, 112, -112, 100, -170, 0, -150, -100, -170), '#d9a5c4', 10); }, blush: 1.5 },
];
export type Mood = 'calm' | 'yum' | 'meh';
LOOK.forEach((l, i) => { for (const m of ['calm', 'yum', 'meh'] as Mood[]) add(`who-${i}-${m}`, 260, 350, (q) => {
  const b = q, skin = l.skin ?? '#f8cda6', small = i === 15 ? 0.9 : 1; void small;
  l.draw?.(b, false); clay(b, lump(-112, -172, -100, -112, -46, -88, 46, -88, 100, -112, 112, -172), l.coat, 17); clay(b, box(0, -84, 44, 40, 14), blend(skin, '#a05038', 0.16), 7, { marks: false });
  for (const s of [-1, 1]) clay(b, ell(s * 76, 6, 15, 18), skin, 8, { marks: false });
  clay(b, lump(0, 98, 58, 80, 78, 20, 62, -44, 0, -78, -62, -44, -78, 20, -58, 80), skin, 18, { marks: false });
  const e = l.eyes ?? 1, u = (l.blush ?? 0.8); for (const s of [-1, 1]) b.fill(ell(s * 46, -14, 15, 10), '#ef7f7a', { alpha: Math.min(0.62, 0.3 * u), blur: 7 });
  for (const s of [-1, 1]) {
    if (m === 'yum') b.line(bow(s * 30 - 13, 10, s * 30, 24, s * 30 + 13, 10), 6.5, PLUM);
    else { b.fill(ell(s * 30, 15, 9 * e, (m === 'meh' ? 7 : 11.5) * e), PLUM); b.fill(ell(s * 30 - 3, 19, 3.4 * e), '#ffffff'); if (m === 'meh') b.line(seg(s * 30 - 13, 23, s * 30 + 13, 23), 6, PLUM); }
    b.line(m === 'meh' ? bow(s * 44, 38, s * 30, 42, s * 18, 46) : bow(s * 44, 41, s * 30, 48, s * 18, 43), 5, l.hair === '#f2eee6' || l.hair === '#f0ebf2' ? '#b8aebc' : blend(l.hair, PLUM, 0.2));
  }
  if (i !== 10) clay(b, ell(0, -4, 9, 8), blend(skin, '#d86a50', 0.24), 4, { marks: false });
  l.draw?.(b, true);
  const y = [3, 9, 11, 13].includes(i) ? -46 : -36;
  if (m === 'yum') { b.fill(lump(-24, y + 8, 0, y + 4, 24, y + 8, 14, y - 15, -14, y - 15), '#8a2a3c'); b.fill(ell(0, y - 9, 10, 6), '#f0808a'); }
  else if (m === 'meh') b.line(bow(-17, y - 5, -6, y + 2, 5, y - 5, 17, y + 1), 5.5, '#8a3a44'); else b.line(bow(-15, y + 1, 0, y - 7, 15, y + 1), 5.5, '#8a3a44');
  if (l.glasses) { for (const s of [-1, 1]) { b.line(ell(s * 30, 15, 22)[0], 4.5, l.glasses, {}, true); b.fill(ell(s * 30 - 7, 22, 7, 4, 30), '#ffffff', { alpha: 0.5 }); } b.line(bow(-9, 17, 0, 21, 9, 17), 4.5, l.glasses); }
}, 1.5); });
/** Pictures of a guest: twins and families are several people. */
export const PEOPLE: number[][] = [[0], [1], [2], [3], [4, 5], [6], [7], [8], [9], [10], [11], [12], [13, 14, 15], [16], [17]];

const KINDS: Record<string, string> = { red: CHERRY, green: '#6d9d4a', blue: '#5f86bd', dark: '#7d5a86', gold: '#e09a2e', off: '#b3a9bd' };
const made = new Set<string>();
export class Art {
  readonly tool;
  constructor(ctx: Ctx) { this.tool = paint(ctx); }
  make(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string { if (FILES.includes(name) || made.has(name)) return name; const b = new Brush(w, h, k); draw(b); this.tool.write(name, b.pixels(), { width: w, height: h }); made.add(name); return name; }
  /** A picture that is painted anew every time. */
  fresh(name: string, w: number, h: number, k: number, draw: (b: Brush) => void): string { made.delete(name); return this.make(name, w, h, k, draw); }
  raw(name: string, p: PixelData, w: number, h: number): string { this.tool.write(name, p, { width: w, height: h }); made.add(name); return name; }
  need(name: string): string { const a = ART[name]; if (!a) throw new Error('no picture ' + name); return this.make(name, a.w, a.h, a.k, a.draw); }
  /** Rolled out clay with a soft edge. */
  sheet(w: number, h: number, color = CREAM): string { return this.make(`sheet-${w}-${h}-${color.slice(1)}`, w + 40, h + 46, w * h > 160000 ? 1 : 1.6, (b) => { const r = Math.min(34, h / 2.6), p = box(0, 4, w, h, r); b.fill(p, '#3a2350', { dx: 4, dy: -9, blur: 11, alpha: 0.4 }); b.fill(p, blend(color, '#4a1f3f', 0.26)); b.within(p, () => { b.fill(box(-1.5, 7, w - 5, h - 6, r - 2), color, { blur: 4 }); b.fill(box(-3, h / 2 - 3, w - r, 6, 3), '#ffffff', { alpha: 0.5, blur: 4 }); b.grain(0.03, 60); }); }); }
  /** A lozenge of clay, pressed flat. */
  button(w: number, h: number, kind: string): string { return this.make(`button-${kind}-${w}-${h}`, w + 34, h + 38, 1.6, (b) => { const c = KINDS[kind], r = h * 0.44, p = box(0, 5, w, h - 4, r); clay(b, p, c, 13, { marks: false }); b.fill(box(-w * 0.04, h * 0.36, w - r * 2, 5, 2.5), '#ffffff', { alpha: 0.45, blur: 3 }); for (let i = 0; i < 4; i++) b.line(bow(w / 2 - r - 18 + i * 3, -h * 0.26 + i * 4, w / 2 - r, -h * 0.2 + i * 4.4, w / 2 - r + 18 - i * 3, -h * 0.26 + i * 4), 1.4, blend(c, '#4a1f3f', 0.4), { alpha: 0.3 }); }); }
  /** The cloth on the table: clay slab with a woven border; `tint` for the guest. */
  cloth(no: number): string { const c = [CLOTH, '#e9b9a6', '#b9cf9f', '#c9b5dc'][no % 4]; return this.make('cloth-' + no % 4, 760, 1480, 0.75, (b) => {
    b.fill(box(0, 0, 760, 1480), c); const d = blend(c, '#4a3a70', 0.16), l = blend(c, '#ffffff', 0.3);
    for (let y = -720; y <= 280; y += 92) for (let x = -370 + ((y / 92) & 1) * 46; x <= 380; x += 92) { b.fill(ell(x, y, 7), d, { dx: 1, dy: -1 }); b.fill(ell(x - 1, y + 1.5, 5.5), l); }
    // The wall behind the guest and the edge of the table
    const wall = blend(c, '#fff3dd', 0.72); b.fill(box(0, 520, 760, 460), wall); for (let i = 0; i < 6; i++) b.fill(box(-317 + i * 127, 520, 60, 460), blend(wall, c, 0.24)); clay(b, box(0, 287, 800, 34, 15), blend(c, '#ffffff', 0.42), 12, { marks: false }); b.grain(0.045, 90); b.grain(0.03, 14);
  }); }
}
/** Uneven light of thumbs on a large lump. */
export const dent = (x: number, y: number): number => noise(x / 46, y / 46) * 0.7 + noise(x / 17 + 9, y / 17) * 0.3;
