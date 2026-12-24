// Every picture of the game has a name and a function here. When a picture of the same name lies in assets/img, write its
// name into FILES: it is then shown instead of the painted one, and nothing else has to change.
//
// The look is cut paper: large flat pieces in a few strong colours, no outlines, the edge of the scissors never quite straight.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blob, box, Brush, disc, flow, hash, line, mix, noise, path, poly, rgba, type Path } from './brush';
import { THINGS, type Kind, type Name } from './yard';

/** Pictures that exist as files (assets/img/<name>.png). */
export const FILES: string[] = [];
export const PAL = { ink: '#1d2b5a', cream: '#fff8e8', ground: '#ffd873', shade: '#2d5fc9', sky: '#a5e5dd', red: '#ee4e34', leaf: '#1f9470', pink: '#ffa3b1', sun: '#ffb81f' };
/** Pixels to a step of the yard. */
export const STEP = 88;
export const NAMES: Name[] = ['sesame', 'persimmon', 'tofu'];
export const POSES = 8;
type Draw = (b: Brush) => void;
interface Picture { w: number; h: number; k?: number; draw: Draw }

/** Cut with scissors: every corner a little off, long edges a little bent. */
function cut(p: Path, by = 1.4, seed = 1): Path {
  p.parts.forEach((q, n) => {
    const out: [number, number][] = [], m = q.length;
    q.forEach(([x, y], i) => { const [X, Y] = q[(i + 1) % m], l = Math.hypot(X - x, Y - y), k = i + 1 < m || p.shut[n] ? Math.max(1, Math.ceil(l / 14)) : 1; for (let j = 0; j < k; j++) { const u = x + ((X - x) * j) / k, v = y + ((Y - y) * j) / k; out.push([u + (noise(u / 23, v / 23, seed) - 0.5) * 2 * by, v + (noise(u / 23, v / 23, seed + 5) - 0.5) * 2 * by]); } });
    p.parts[n] = out;
  });
  return p;
}
/** A piece of coloured paper lying on what is there already. */
const piece = (b: Brush, p: Path, c: string, lift = 0): void => { if (lift) b.shade(p, '#1d2b5a40', lift, lift * 0.5, lift * 0.8); b.fill(p, c); };
/** A leaf form cut in one go, as from folded paper. */
function frond(b: Brush, x: number, y: number, size: number, turn: number, c: string, n = 5): void {
  b.at(x, y, size / 100, turn, () => { const p = path().move(0, 0); for (let i = 0; i < n; i++) { const v = -14 - i * 17, r = 34 - Math.abs(i - 1.4) * 6; p.bend(-r * 0.7, v - 2, -r, v - 16).bend(-r * 0.4, v - 4, -5, v - 15); } p.bend(-4, -112, 0, -118).bend(4, -112, 5, -14 - (n - 1) * 17 - 15); for (let i = n - 1; i >= 0; i--) { const v = -14 - i * 17, r = 34 - Math.abs(i - 1.4) * 6; p.bend(r * 0.4, v - 4, r, v - 16).bend(r * 0.7, v - 2, i ? 5 : 0, i ? v + 2 : 0); } b.fill(p.close(), c); });
}
const px = (n: number): number => Math.round(n * STEP);

// ───────── The yard ─────────
const SKY: Record<string, [string, string, string]> = { morning: ['#a5e5dd', '#bfeee0', '#4fb7c9'], noon: ['#7fd6ea', '#a4e4ee', '#2f9fd0'], evening: ['#ffb27a', '#ffd08a', '#e2707a'] };
/** Sky, sun-lit bands and the sea; the sun itself is a picture of its own. */
const sky = (n: string): Draw => (b) => { const [a, l, sea] = SKY[n]; b.flood(a); piece(b, cut(poly(-10, 230, 320, 196, 760, 224, 1290, 186, 1290, 420, -10, 420), 4, 3), l); piece(b, cut(poly(-10, 300, 1290, 292, 1290, 420, -10, 420), 2, 4), sea); for (let i = 0; i < 9; i++) b.fill(cut(box(60 + i * 140 + hash(i, 1) * 60, 312 + (i % 3) * 12, 60 + hash(i, 2) * 50, 4), 1, i), l, 0.8); };
/** 0 a back yard with a blue door, 1 the lane behind the market, 2 a roof terrace. */
const yard = (n: number): Draw => (b) => {
  const G = 500, top = [318, 300, 372][n], wall = [PAL.cream, '#ffe3d2', '#eaf3ff'][n], side = mix(wall, PAL.ink, 0.12);
  // Houses beyond the wall.
  const far: [number, number, number, string][] = [[-10, 236, 150, '#ffe7c9'], [128, 270, 110, PAL.pink], [1010, 262, 130, '#ffe7c9'], [1128, 226, 170, PAL.red]];
  for (const [x, y, w, c] of n === 2 ? far.map(([x, y, w, c]) => [x, y + 60, w, c] as [number, number, number, string]) : far) { b.fill(cut(box(x, y, w, 260), 2, x), c); for (let i = 0; i < 2; i++) b.fill(cut(box(x + w * (0.2 + i * 0.4), y + 26, w * 0.16, 30), 1, i), mix(c, PAL.ink, 0.55)); }
  if (n !== 1) { for (const [x, h] of [[300, 150], [344, 120], [960, 140]]) b.fill(cut(blob(x, top + 40, x - 17, top - h * 0.4, x, top - h * 0.8, x + 17, top - h * 0.4), 1.4, x), x === 344 ? '#167259' : PAL.leaf); }
  // The wall with its ledge.
  b.fill(cut(poly(-10, top, 1290, top - 4, 1290, G + 20, -10, G + 20), 2, 8), wall); b.fill(cut(poly(-10, top - 14, 1290, top - 18, 1290, top + 5, -10, top + 9), 1.6, 9), [PAL.red, PAL.leaf, PAL.ink][n]);
  if (n === 2) for (let x = 20; x < 1280; x += 46) b.fill(cut(box(x, top + 24, 22, G - top - 60), 1.2, x), '#d3e4fa'); else for (let i = 0; i < 26; i++) { const x = hash(i, 3, n) * 1240, y = top + 26 + hash(i, 4, n) * (G - top - 60); b.fill(cut(box(x, y, 26 + hash(i, 5) * 24, 9), 1.5, i), side, 0.6); }
  if (n === 0) {
    b.fill(cut(box(1080, 344, 108, 160, 40), 1.6, 2), PAL.shade); b.fill(cut(box(1092, 360, 38, 138, 14), 1.2, 3), mix(PAL.shade, '#ffffff', 0.2)); b.fill(cut(box(1138, 360, 38, 138, 14), 1.2, 4), mix(PAL.shade, '#ffffff', 0.2)); b.fill(disc(1128, 438, 5), PAL.sun);
    b.fill(cut(box(66, 356, 96, 78, 6), 1.4, 5), PAL.leaf); b.fill(cut(box(78, 366, 34, 58), 1, 6), PAL.ink); b.fill(cut(box(118, 366, 34, 58), 1, 7), PAL.ink); for (let i = 0; i < 5; i++) b.fill(disc(72 + i * 21, 438 - (i % 2) * 8, 13, 11), i % 2 ? PAL.red : PAL.pink);
  } else if (n === 1) {
    for (const [x, c] of [[70, PAL.red], [1040, PAL.shade]] as [number, string][]) { for (let i = 0; i < 6; i++) b.fill(cut(poly(x + i * 30, 336, x + 30 + i * 30, 336, x + 34 + i * 31, 382, x + 2 + i * 31, 382), 0.8, i), i % 2 ? PAL.cream : c); b.fill(cut(box(x + 14, 382, 156, 122), 1.4, x), mix(c, PAL.ink, 0.45)); for (let i = 0; i < 4; i++) { const u = x + 40 + i * 36; b.fill(blob(u - 14, 440, u, 432, u + 13, 440, u, 448), i % 2 ? PAL.sky : PAL.pink); b.fill(poly(u + 10, 440, u + 20, 433, u + 20, 447), i % 2 ? PAL.sky : PAL.pink); } b.fill(cut(box(x + 8, 454, 170, 14), 1, 4), '#ffe7c9'); }
  } else { b.fill(cut(box(1090, 250, 110, 126, 8), 1.6, 3), PAL.leaf); b.fill(cut(poly(1080, 254, 1145, 214, 1210, 254), 1.6, 4), PAL.red); b.fill(line(1104, 376, 1104, 440), PAL.ink); for (const x of [1104, 1186]) b.stroke(line(x, 372, x, 504), 8, PAL.ink); }
  // The ground, as light as it can be: the shadows live here.
  b.fill(cut(poly(-10, G, 1290, G - 3, 1290, 730, -10, 730), 1.6, 11), PAL.ground); b.fill(cut(poly(-10, G, 1290, G - 3, 1290, G + 9, -10, G + 9), 1, 12), '#f3bd4c');
  for (let i = 0; i < 16; i++) b.fill(cut(blob(...[0, 1, 2, 3, 4].flatMap((q) => [hash(i, 7) * 1280 + Math.cos(q * 1.26) * (9 + hash(i, q) * 14), 520 + hash(i, 8) * 100 + Math.sin(q * 1.26) * 4])), 0.6, i), '#f8c95a', 0.7);
  // Leaves in the corners.
  if (n !== 2) { frond(b, 6, 510, 120, 24, PAL.leaf); frond(b, 34, 516, 84, -10, '#35b588'); frond(b, 1272, 510, 130, -26, PAL.leaf); frond(b, 1240, 516, 80, 8, '#35b588'); }
  else for (const [x, c] of [[40, PAL.red], [1246, PAL.pink]] as [number, string][]) { frond(b, x, 472, 86, -14, PAL.leaf); frond(b, x + 6, 472, 80, 18, '#35b588'); b.fill(cut(poly(x - 26, 466, x + 32, 466, x + 24, 516, x - 18, 516), 1, 3), c); }
};
const sun: Draw = (b) => { const c = b.w / 2; for (let i = 0; i < 12; i++) b.at(c, c, 1, i * 30 + 6, () => b.fill(cut(poly(-9, -c * 0.62, 0, -c * 0.98, 9, -c * 0.62), 0.7, i), PAL.sun)); b.fill(cut(disc(c, c, c * 0.56), 1.4, 2), PAL.sun); b.fill(cut(disc(c - 1, c - 2, c * 0.42), 1, 3), '#ffd54f'); };
const cloud: Draw = (b) => { b.fill(cut(blob(10, 78, 26, 44, 66, 46, 92, 14, 140, 18, 164, 44, 208, 46, 226, 74, 190, 92, 60, 94), 1.4, 2), '#ffffff'); b.fill(cut(blob(40, 82, 90, 66, 150, 76, 206, 72, 188, 90, 62, 92), 1, 3), '#d5e8f6'); };

// ───────── What the neighbours lend ─────────
const WOOD = '#c4682c', WOOD2 = '#9c4a22', LIGHT = '#e8974e';
const thing = (k: Kind): Draw => (b) => {
  const { w, h } = b;
  if (k === 'stool') { b.fill(cut(poly(12, 14, 24, 14, 17, h, 5, h), 0.8, 1), PAL.red); b.fill(cut(poly(w - 24, 14, w - 12, 14, w - 5, h, w - 17, h), 0.8, 2), mix(PAL.red, PAL.ink, 0.25)); b.fill(cut(box(14, h * 0.56, w - 28, 9), 0.8, 3), mix(PAL.red, PAL.ink, 0.25)); b.fill(cut(box(0, 0, w, 17, 5), 0.8, 4), PAL.red); b.fill(cut(box(4, 2, w * 0.6, 5, 2), 0.5, 5), '#ff8465'); }
  else if (k === 'crate') { b.fill(cut(box(0, 0, w, h, 3), 1, 1), WOOD2); for (let i = 0; i < 4; i++) b.fill(cut(box(3, 3 + (i * (h - 4)) / 4, w - 6, (h - 4) / 4 - 5, 2), 1, 2 + i), i % 2 ? LIGHT : mix(LIGHT, WOOD, 0.35)); for (const x of [7, w - 21]) b.fill(cut(box(x, 0, 14, h), 0.8, x), WOOD); b.fill(cut(disc(w / 2, h / 2, 17), 1, 8), PAL.sun); frond(b, w / 2 + 2, h / 2 - 12, 20, 30, PAL.leaf, 3); }
  else if (k === 'tub') { b.fill(cut(poly(0, 0, w, 0, w - 13, h, 13, h), 0.9, 1), PAL.leaf); b.fill(cut(poly(w * 0.72, 4, w, 2, w - 13, h, w * 0.7, h), 0.8, 2), mix(PAL.leaf, PAL.ink, 0.28)); b.fill(cut(box(-1, 0, w + 2, 9, 3), 0.7, 3), '#5fcaa0'); b.fill(cut(box(9, h * 0.62, w - 19, 6), 0.6, 4), '#5fcaa0'); }
  else if (k === 'plank') { b.fill(cut(box(0, 0, w, h, 2), 0.7, 1), LIGHT); b.fill(cut(box(1, h * 0.62, w - 2, h * 0.36), 0.6, 2), WOOD); for (let i = 0; i < 5; i++) b.fill(box(16 + i * 52, h * 0.28, 26, 2), WOOD); }
  else if (k === 'broom') { b.fill(cut(box(w / 2 - 4.5, 0, 9, h * 0.72, 3), 0.6, 1), LIGHT); b.fill(cut(poly(w / 2 - 7, h * 0.66, w / 2 + 7, h * 0.66, w, h, 0, h), 0.8, 2), PAL.sun); for (let i = 0; i < 3; i++) b.stroke(line(w / 2 - 3 + i * 3, h * 0.72, 5 + i * 8, h - 3), 1.6, WOOD); b.fill(cut(box(w / 2 - 9, h * 0.65, 18, 9), 0.6, 3), PAL.red); }
  else { b.fill(cut(box(0, 0, w, h, 4), 1, 1), '#f7dca0'); for (let i = 0; i < 5; i++) b.fill(cut(box(3, 5 + i * ((h - 6) / 5), w - 6, 7), 0.8, i), '#e2b45f'); for (const x of [0, w - 14]) b.fill(cut(box(x, 0, 14, h, 3), 0.8, x), PAL.shade); }
};
/** The same thing, folded flat after it slid off. */
const fallen = (k: Kind): Draw => (b) => {
  const { w, h } = b;
  if (k === 'broom') { b.at(0, h, 1, -90, () => { const p = b as { w: number; h: number }; const W = p.w, H = p.h; Object.assign(p, { w: H, h: W }); thing('broom')(b); Object.assign(p, { w: W, h: H }); }); return; }
  const c = { stool: PAL.red, crate: LIGHT, tub: PAL.leaf, plank: LIGHT, mat: '#e2b45f', broom: '' }[k]; b.fill(cut(box(0, h * 0.5, w, h * 0.5, 4), 0.8, 1), mix(c, PAL.ink, 0.25)); b.at(w / 2, h * 0.42, 1, -3, () => b.fill(cut(box(-w * 0.46, -h * 0.3, w * 0.92, h * 0.46, 4), 0.8, 2), c));
};
const sheet: Draw = (b) => { const w = px(1.7), h = px(1.5), x = 60, y = 16; b.stroke(path().move(0, 4).bend(x + w / 2, 30, b.w, 2), 4, PAL.ink); b.fill(cut(blob(x, y, x + w * 0.5, y + 7, x + w, y, x + w - 2, y + h * 0.5, x + w, y + h, x + w * 0.5, y + h - 6, x, y + h, x + 3, y + h * 0.5), 1, 2), '#ffffff'); b.inside(box(x, y, w, h), () => { for (let i = 0; i < 3; i++) b.fill(cut(box(x + 16 + i * 46, y - 4, 20, h + 10), 1.4, i), PAL.pink); }); for (const u of [x + 14, x + w - 22]) b.fill(box(u, y - 8, 9, 20, 2), PAL.red); };
const parasol: Draw = (b) => { const w = b.w, h = b.h, c = w / 2; b.fill(cut(box(c - 5, 20, 10, h - 22), 0.7, 1), PAL.ink); b.fill(cut(box(c - 34, h - 14, 68, 14, 5), 0.8, 2), PAL.ink); const H = px(0.7); for (let i = 0; i < 6; i++) { const u = (i / 6) * w, v = ((i + 1) / 6) * w; b.fill(cut(path().move(c, 0).bend((u + c) / 2 - (c - u) * 0.12, H * 0.2, u, H - 6).bend((u + v) / 2, H + 8, v, H - 6).bend((v + c) / 2 + (v - c) * 0.12, H * 0.2, c, 0).close(), 0.8, i), i % 2 ? PAL.cream : PAL.red); } };
/** Somebody who carries chairs home, seen from the side; two steps. */
const walker = (n: number): Draw => (b) => {
  const w = b.w, h = b.h, c = w / 2, s = n ? 1 : -1; for (const q of [-1, 1]) b.stroke(path().move(c, h - 74).bend(c + q * s * 6, h - 40, c + q * s * 20, h - 8), 17, q > 0 ? PAL.shade : mix(PAL.shade, PAL.ink, 0.4)); for (const q of [-1, 1]) b.fill(disc(c + q * s * 20 + 5, h - 6, 12, 6), PAL.ink);
  b.fill(cut(blob(c - 22, h - 128, c + 20, h - 128, c + 24, h - 68, c - 24, h - 68), 1, 2), PAL.pink); b.fill(disc(c + 6, h - 142, 16), '#e9a673'); b.fill(cut(blob(c - 24, h - 150, c + 6, h - 170, c + 34, h - 148, c + 4, h - 146), 0.8, 3), PAL.sun);
  b.stroke(path().move(c - 8, h - 116).bend(c - 26, h - 134, c - 16, h - 160), 11, '#e9a673'); b.stroke(path().move(c + 12, h - 116).bend(c + 36, h - 130, c + 26, h - 160), 11, '#e9a673'); b.fill(cut(box(2, 6, w - 4, 12, 3), 0.8, 4), PAL.red); for (const x of [6, w - 14]) b.fill(cut(box(x, 0, 8, 34), 0.6, x), mix(PAL.red, PAL.ink, 0.25)); b.fill(cut(box(8, 24, w - 16, 7), 0.6, 6), mix(PAL.red, PAL.ink, 0.25));
};
export const SLEEVES = [PAL.red, PAL.shade, PAL.leaf, PAL.pink, '#8a5bc7', PAL.sun];
/** An arm that reaches down over the wall; every household has its own sleeve. */
const arm = (n: number): Draw => (b) => { const c = b.w / 2, h = b.h, s = SLEEVES[n]; b.fill(cut(poly(c - 24, 0, c + 24, 0, c + 17, h - 78, c - 17, h - 78), 1.2, 1), s); for (let i = 0; i < 7; i++) if (n % 2) b.fill(cut(box(c - 23, 16 + i * 40, 46, 12), 1, i), PAL.cream, 0.85); else b.fill(disc(c + (i % 2 ? 7 : -8), 26 + i * 38, 5), PAL.cream, 0.9); b.fill(cut(box(c - 21, h - 90, 42, 17, 4), 0.8, 2), mix(s, PAL.ink, 0.3)); b.fill(cut(poly(c - 11, h - 76, c + 11, h - 76, c + 12, h - 40, c - 12, h - 40), 0.6, 3), '#e9a673'); b.fill(blob(c - 17, h - 44, c, h - 50, c + 17, h - 44, c + 18, h - 20, c, h - 16, c - 18, h - 22), '#e9a673'); for (let i = 0; i < 4; i++) b.stroke(path().move(c - 13 + i * 9, h - 26).line(c - 14 + i * 9.6, h - 6 - (i === 3 ? 4 : 0)), 8, i % 2 ? '#dd9562' : '#e9a673'); };

// ───────── Cats ─────────
const FUR: Record<Name, [string, string, string]> = { sesame: ['#2c2a48', '#4a4772', '#f6c945'], persimmon: ['#f4872a', '#c9561a', '#fff0d2'], tofu: ['#fffdf5', '#ccd3e6', '#f2a6a6'] };
type Eyes = 'shut' | 'cross' | 'glad';
export const CATW = 176, CATH = 118;
/** A head of radius r, turned by some degrees. */
function head(b: Brush, n: Name, x: number, y: number, r: number, turn: number, eyes: Eyes): void {
  const [c, d, e] = FUR[n], line1 = n === 'sesame' ? '#c9c5ea' : PAL.ink;
  b.at(x, y, r / 24, turn, () => {
    for (const s of [-1, 1]) { b.fill(cut(poly(s * 23, -4, s * 21, -35, s * 3, -20), 0.6, 1), c); b.fill(poly(s * 18, -14, s * 18, -27, s * 9, -19), n === 'sesame' ? d : PAL.pink); }
    b.fill(cut(blob(-24, 2, -17, -18, 0, -21, 17, -18, 24, 2, 14, 17, 0, 20, -14, 17), 0.5, 2), c);
    if (n === 'persimmon') { for (const q of [-7, 0, 7]) b.stroke(line(q, -20, q * 0.8, -11), 3, d); b.fill(blob(-11, 9, 0, 5, 11, 9, 7, 18, -7, 18), e); } else if (n === 'tofu') b.fill(blob(4, -21, 20, -16, 21, -3, 10, -8), d);
    for (const s of [-1, 1]) { if (eyes === 'shut') b.stroke(path().arc(s * 10, -1, 5.4, 4.6, 20, 160), 2.6, line1); else if (eyes === 'glad') b.stroke(path().arc(s * 10, 2, 5.4, 5, 200, 340), 2.8, line1); else { b.fill(path().arc(s * 10, 0, 6.6, 6.6, 0, 180).close(), n === 'sesame' ? e : '#ffffff'); b.fill(disc(s * 9, 2, 2.6, 3), PAL.ink); b.stroke(line(s * 17, -5, s * 4, 0), 3.2, line1); } b.stroke(line(s * 13, 8, s * 27, 5), 1.3, line1, 0.7); b.stroke(line(s * 13, 11, s * 26, 12), 1.3, line1, 0.7); }
    b.fill(poly(-3.4, 5, 3.4, 5, 0, 8.6), n === 'sesame' ? PAL.pink : PAL.red); if (eyes === 'glad') b.stroke(path().arc(0, 9, 5, 4, 15, 165), 2, line1); else b.stroke(line(0, 8, 0, 11), 1.8, line1);
  });
}
const limb = (b: Brush, xy: number[], w: number, c: string): void => { b.stroke(flow(xy), w, c); };
/** A cat asleep in one of eight ways, head on the left; `up`: awake and cross, `arch`: stretching in the evening. */
const cat = (n: Name, pose: number | 'up' | 'arch'): Draw => (b) => {
  const [c, d, e] = FUR[n], G = 112, belly = n === 'persimmon' ? e : n === 'tofu' ? '#ffffff' : d, bands = (xs: number[], y0: number, y1: number, lean = 4): void => { if (n === 'persimmon') for (const x of xs) b.stroke(path().move(x, y0).bend(x + lean, (y0 + y1) / 2, x + lean * 0.4, y1), (t) => 7 * (1 - t * 0.7), d); };
  const spot = (x: number, y: number, rx: number, ry: number): void => { if (n === 'tofu') b.fill(disc(x, y, rx, ry, -8), d); };
  if (pose === 0) { limb(b, [146, 100, 164, 104, 158, 111, 128, 109], 13, d); const p = cut(blob(36, G, 34, 78, 62, 56, 104, 52, 140, 66, 152, 96, 146, G), 0.8, 1); b.fill(p, c); b.inside(p, () => { spot(118, 66, 24, 15); bands([88, 106, 124], 50, 82); b.fill(blob(40, G + 4, 60, 98, 140, 100, 150, G + 4), mix(c, d, 0.5)); }); head(b, n, 40, 78, 25, -6, 'shut'); b.fill(disc(62, 108, 13, 6), belly); }
  else if (pose === 1) { const p = cut(blob(30, 90, 44, 58, 88, 46, 132, 58, 148, 86, 128, G, 52, G), 0.8, 2); b.fill(p, c); b.inside(p, () => { spot(100, 58, 28, 15); bands([84, 104, 124], 44, 78, 8); }); limb(b, [146, 84, 146, 108, 100, 110, 62, 106], 15, d); head(b, n, 48, 88, 24, -26, 'shut'); }
  else if (pose === 2) { limb(b, [138, 96, 160, 88, 172, 98], 11, d); limb(b, [122, 96, 146, 106, 166, 108], 13, mix(c, d, 0.5)); limb(b, [62, 100, 40, 108, 14, 109], 12, mix(c, d, 0.5)); const p = cut(blob(44, G - 2, 48, 82, 84, 74, 128, 72, 148, 90, 138, G, 90, G), 0.8, 3); b.fill(p, c); b.inside(p, () => { b.fill(blob(60, G + 6, 70, 98, 120, 96, 130, G + 6), belly); spot(116, 76, 22, 11); bands([82, 100, 118], 70, 94); }); limb(b, [66, 94, 46, 100, 24, 98], 12, c); limb(b, [128, 92, 148, 98, 164, 96], 13, c); head(b, n, 38, 88, 23, -62, 'shut'); }
  else if (pose === 3) { limb(b, [140, 104, 160, 108, 172, 98], 11, d); const p = cut(blob(40, G, 42, 82, 86, 70, 134, 76, 150, 98, 138, G), 0.8, 4); b.fill(p, c); b.inside(p, () => { b.fill(blob(54, 92, 90, 68, 134, 78, 126, 98, 84, 100), belly); }); for (const [x, u] of [[64, 54], [82, 74], [116, 124], [134, 146]]) { limb(b, [x, 84, (x + u) / 2, 66, u, 56], 12, c); b.fill(disc(u, 55, 7, 6), n === 'sesame' ? d : PAL.pink); } head(b, n, 32, 92, 23, -152, 'shut'); }
  else if (pose === 4) { limb(b, [146, 100, 168, 96, 172, 78], 11, d); const p = cut(blob(48, G, 50, 84, 80, 66, 116, 62, 146, 74, 152, 100, 146, G), 0.8, 5); b.fill(p, c); b.inside(p, () => { spot(124, 70, 22, 13); bands([92, 110, 128], 58, 88); }); for (const x of [16, 30]) limb(b, [70, 104, 46, 109, x, 108], 12, x > 20 ? c : mix(c, d, 0.5)); head(b, n, 40, 90, 24, -4, 'shut'); }
  else if (pose === 5) { const p = cut(blob(34, 96, 42, 66, 84, 52, 130, 58, 150, 86, 134, G, 48, G), 0.8, 6); b.fill(p, c); b.inside(p, () => { spot(108, 62, 26, 14); bands([88, 108, 126], 50, 82, -7); }); head(b, n, 50, 82, 24, 14, 'shut'); limb(b, [148, 90, 142, 110, 96, 108, 54, 100, 34, 92], 16, d); b.fill(disc(35, 92, 9), n === 'persimmon' ? e : d); }
  else if (pose === 6) { limb(b, [136, 100, 158, 92, 166, 76], 11, d); for (const y of [106, 109]) limb(b, [126, 102, 148, y, 170, y], 14, y > 107 ? c : mix(c, d, 0.5)); limb(b, [60, 104, 34, 109, 12, 108], 12, c); const p = cut(blob(46, G, 48, 90, 80, 80, 122, 78, 142, 92, 140, G), 0.8, 7); b.fill(p, c); b.inside(p, () => { spot(110, 82, 22, 10); bands([82, 100, 118], 74, 98); }); head(b, n, 42, 90, 24, 4, 'shut'); }
  else if (pose === 7) { limb(b, [142, 104, 162, 110, 172, 100], 11, d); const p = cut(blob(44, G, 44, 86, 78, 78, 112, 68, 146, 82, 150, 104, 138, G), 0.8, 8); b.fill(p, c); b.inside(p, () => { b.fill(blob(88, 92, 112, 66, 146, 82, 130, 102), belly); bands([66, 80], 76, 98); spot(74, 82, 16, 9); }); limb(b, [116, 86, 122, 62, 134, 50], 13, c); limb(b, [136, 90, 150, 74, 164, 74], 13, c); for (const [x, y] of [[135, 49], [166, 74]]) b.fill(disc(x, y, 7), n === 'sesame' ? d : PAL.pink); limb(b, [66, 100, 44, 109, 20, 108], 12, c); head(b, n, 38, 86, 23, -40, 'shut'); }
  else if (pose === 'up') { limb(b, [140, 98, 166, 92, 168, 66], 12, d); const p = cut(blob(44, G, 42, 74, 62, 58, 104, 62, 146, 78, 152, G), 0.8, 9); b.fill(p, c); b.inside(p, () => { spot(118, 74, 24, 12); bands([92, 110, 128], 58, 88); }); for (const x of [48, 66]) limb(b, [x + 4, 84, x, 109, x - 8, 109], 12, x > 50 ? c : mix(c, d, 0.5)); head(b, n, 48, 46, 26, -4, 'cross'); }
  else { limb(b, [140, 62, 160, 40, 150, 14], 12, d); for (const x of [128, 146]) limb(b, [136, 66, x, 90, x, 110], 14, x > 130 ? c : mix(c, d, 0.5)); for (const x of [18, 34]) limb(b, [58, 88, 40, 106, x, 109], 12, x > 20 ? c : mix(c, d, 0.5)); const p = cut(blob(44, 100, 52, 78, 92, 62, 134, 44, 156, 62, 146, 82, 100, 92, 60, 106), 0.8, 10); b.fill(p, c); b.inside(p, () => { spot(118, 56, 20, 11); bands([88, 106, 124], 50, 78); }); head(b, n, 40, 76, 24, -8, 'glad'); }
};
/** One third of a cat as it looks in the shade. */
const cool = (draw: Draw, part: number): Draw => (b) => { const e = [0, 62, 114, CATW], c = rgba(PAL.shade); b.inside(box(e[part], 0, e[part + 1] - e[part], b.h), () => draw(b)); const p = b.px; for (let i = 0; i < p.length; i += 4) for (let q = 0; q < 3; q++) p[i + q] = p[i + q] * 0.66 + c[q] * 0.3 * p[i + 3]; };

// ───────── Signs and pages ─────────
const fish: Draw = (b) => { b.at(0, 0, b.w / 60, 0, () => { b.fill(cut(blob(4, 18, 18, 7, 36, 10, 46, 18, 36, 27, 18, 29), 0.5, 1), PAL.shade); b.fill(cut(poly(43, 18, 58, 7, 55, 18, 58, 30), 0.5, 2), PAL.shade); b.fill(blob(8, 21, 22, 25, 38, 23, 26, 28, 14, 26), '#a9c6ff'); b.fill(disc(14, 16, 2.6), PAL.cream); }); };
const paw = (on: string, dim: string | null): Draw => (b) => { const c = dim ?? on; b.at(0, 0, b.w / 40, 0, () => { b.fill(blob(9, 29, 14, 20, 20, 18, 26, 20, 31, 29, 26, 35, 20, 33, 14, 35), c); for (const [x, y] of [[7, 17], [15, 9], [25, 9], [33, 17]]) b.fill(disc(x, y, 4.4, 5.6), c); }); };
const nap: Draw = (b) => { b.fill(disc(20, 20, 18), PAL.shade); b.fill(blob(12, 12, 17, 8, 14, 20, 22, 28, 31, 25, 24, 33, 12, 31, 7, 21), PAL.cream); };
const pause: Draw = (b) => { b.fill(cut(box(9, 7, 9, 26, 2), 0.6, 1), PAL.ink); b.fill(cut(box(23, 7, 9, 26, 2), 0.6, 2), PAL.ink); };
const fast: Draw = (b) => { for (const x of [5, 19]) b.fill(cut(poly(x, 8, x + 16, 20, x, 32), 0.6, x), PAL.ink); };
const no: Draw = (b) => { b.stroke(line(12, 12, 48, 48), 11, PAL.cream); b.stroke(line(48, 12, 12, 48), 11, PAL.cream); b.stroke(line(12, 12, 48, 48), 7, PAL.red); b.stroke(line(48, 12, 12, 48), 7, PAL.red); };
const turn: Draw = (b) => { b.fill(cut(blob(4, 30, 30, 6, 60, 28, 34, 50, 18, 48, 8, 58, 12, 44), 0.6, 1), PAL.cream); b.stroke(path().arc(32, 32, 14, 13, 190, 340), 5, PAL.red); b.fill(poly(38, 26, 53, 26, 45, 38), PAL.red); };
const gust: Draw = (b) => { for (const [x, y, w] of [[10, 20, 190], [50, 46, 220], [0, 74, 160]]) b.stroke(path().move(x, y).curve(x + w * 0.4, y - 14, x + w * 0.6, y + 14, x + w, y).bend(x + w + 24, y - 8, x + w + 12, y - 20), (t) => 7 * Math.sin(Math.PI * (0.1 + t * 0.85)), '#ffffff'); };
const hand: Draw = (b) => { b.shade(blob(30, 20, 44, 20, 46, 50, 72, 56, 74, 84, 58, 100, 36, 96, 16, 66, 30, 62), '#1d2b5a60', 5, 2, 4); const p = cut(blob(28, 16, 38, 10, 46, 18, 46, 48, 66, 52, 78, 62, 74, 88, 58, 100, 38, 96, 14, 68, 20, 60, 30, 66), 0.6, 1); b.fill(p, '#ffffff'); b.fill(blob(44, 60, 62, 60, 70, 72, 62, 90, 46, 88), '#dbe6ff'); };
/** Twelve pieces of washing: one for each day. */
const wash = (n: number, open: boolean): Draw => (b) => {
  const w = b.w, h = b.h, C = [PAL.red, PAL.shade, PAL.leaf, PAL.pink, PAL.sun, '#8a5bc7'], c = open ? C[(n * 5 + (n >> 2)) % 6] : '#c6d3dc', l = open ? PAL.cream : '#dbe4ea', kind = n % 4, sh = '#1d2b5a30';
  const p = kind === 0 ? cut(poly(16, 14, w - 16, 14, w - 18, h - 14, 18, h - 10), 1.6, n + 1) : kind === 1 ? cut(poly(38, 14, w - 38, 14, w - 6, 40, w - 20, 66, w - 34, 56, w - 34, h - 12, 34, h - 12, 34, 56, 20, 66, 6, 40), 1.4, n + 1) : kind === 2 ? cut(poly(24, 14, w - 24, 14, w - 18, h - 12, w / 2 + 8, h - 12, w / 2, 60, w / 2 - 8, h - 12, 18, h - 12), 1.4, n + 1) : cut(blob(28, 14, w / 2, 20, w - 28, 14, w - 10, h - 22, w / 2, h - 8, 10, h - 22), 1.2, n + 1);
  b.shade(p, sh, 6, 3, 6); b.fill(p, c); b.inside(p, () => { if (kind === 0) for (const y of [26, h - 32]) b.fill(cut(box(0, y, w, 9), 1, y), l); else if (kind === 1) { b.fill(disc(w / 2, 12, 17, 12), l); } else if (kind === 2) b.fill(cut(box(0, 14, w, 13), 1, 2), l); else for (let i = 0; i < 9; i++) b.fill(disc(16 + ((i * 37) % (w - 30)), 30 + ((i * 53) % (h - 50)), 5), l, 0.8); });
  for (const x of [kind === 1 ? 46 : 32, w - (kind === 1 ? 46 : 32)]) b.fill(box(x - 4, 2, 8, 20, 2), open ? PAL.ink : '#8fa0ad');
};
const neighbour = (n: number): Draw => (b) => {
  // 0 the old man with the broom, 1 the pupil next door, 2 the fishwife; each at the own window.
  const w = b.w, h = b.h, c = w / 2; const f = cut(box(3, 3, w - 6, h - 6, 10), 1.4, n); b.fill(f, [PAL.sky, PAL.sun, PAL.pink][n]);
  b.inside(f, () => { b.fill(cut(blob(c - 46, h + 10, c - 36, h - 40, c, h - 50, c + 36, h - 40, c + 46, h + 10), 1, n), [PAL.shade, PAL.cream, PAL.leaf][n]); b.fill(disc(c, h - 70, 27, 29), ['#e2a06c', '#f0b585', '#d98f5c'][n]);
    if (n === 0) { b.fill(blob(c - 22, h - 62, c, h - 58, c + 22, h - 62, c + 13, h - 34, c, h - 28, c - 13, h - 34), '#ffffff'); b.fill(blob(c - 31, h - 78, c - 24, h - 98, c - 18, h - 84, c - 24, h - 66), '#ffffff'); b.fill(blob(c + 31, h - 78, c + 24, h - 98, c + 18, h - 84, c + 24, h - 66), '#ffffff'); } else if (n === 1) { b.fill(path().arc(c, h - 74, 31, 30, 180, 360).bend(c + 20, h - 84, c - 4, h - 88).bend(c - 24, h - 82, c - 31, h - 70).close(), PAL.ink); for (const s of [-1, 1]) b.fill(blob(c + s * 28, h - 74, c + s * 42, h - 62, c + s * 38, h - 40, c + s * 30, h - 52), PAL.ink); b.fill(poly(c - 14, h - 44, c + 14, h - 44, c, h - 26), PAL.shade); } else { b.fill(path().arc(c, h - 78, 32, 26, 178, 362).close(), PAL.red); for (let i = 0; i < 4; i++) b.fill(disc(c - 20 + i * 13, h - 90 + (i % 2) * 5, 3.4), PAL.cream); b.fill(cut(poly(c - 22, h - 38, c + 22, h - 38, c + 26, h + 4, c - 26, h + 4), 1, 2), PAL.cream); }
    for (const s of [-1, 1]) b.stroke(path().arc(c + s * 10, h - 72, 4.4, 4.4, 200, 340), 3, PAL.ink); if (n) { b.stroke(path().arc(c, h - 64, 8, 7, 20, 160), 3, PAL.ink); for (const s of [-1, 1]) b.fill(disc(c + s * 17, h - 63, 5, 3.6), PAL.red, 0.45); } });
};
const wallpaper = (c: string, d: string): Draw => (b) => { b.flood(c); for (let i = 0; i < 26; i++) frond(b, hash(i, 1) * 1300, hash(i, 2) * 800, 70 + hash(i, 3) * 70, hash(i, 4) * 360, d); };

/** The names of all pictures with their sizes. */
export const ART: Record<string, Picture> = {
  ...Object.fromEntries(Object.keys(SKY).map((n) => [`sky-${n}`, { w: 1280, h: 420, k: 1, draw: sky(n) }])), ...Object.fromEntries([0, 1, 2].map((n) => [`yard${n}`, { w: 1280, h: 720, k: 1.5, draw: yard(n) }])),
  sun: { w: 130, h: 130, draw: sun }, cloud: { w: 236, h: 104, draw: cloud }, sheet: { w: px(1.7) + 120, h: px(1.5) + 24, draw: sheet }, parasol: { w: px(2.4), h: px(3), draw: parasol }, walker0: { w: 88, h: px(2.1), draw: walker(0) }, walker1: { w: 88, h: px(2.1), draw: walker(1) },
  ...Object.fromEntries((Object.keys(THINGS) as Kind[]).flatMap((k) => { const { w, h } = THINGS[k]; return [[k, { w: px(w), h: px(h), draw: thing(k) }], [`${k}-down`, { w: px(Math.max(w, h)), h: px(0.3), draw: fallen(k) }]]; })),
  ...Object.fromEntries(SLEEVES.map((_, n) => [`arm${n}`, { w: 60, h: 420, draw: arm(n) }])),
  ...Object.fromEntries(NAMES.flatMap((n) => ([0, 1, 2, 3, 4, 5, 6, 7, 'up', 'arch'] as const).flatMap((p) => [[`${n}-${p}`, { w: CATW, h: CATH, draw: cat(n, p) }], ...(p === 'arch' ? [] : [0, 1, 2].map((q) => [`${n}-${p}-cool${q}`, { w: CATW, h: CATH, draw: cool(cat(n, p), q) }]))]))),
  ...Object.fromEntries(NAMES.map((n) => [`face-${n}`, { w: 56, h: 56, draw: (b: Brush) => head(b, n, 28, 33, 22, 0, 'shut') }])),
  ...Object.fromEntries(Array.from({ length: 12 }, (_, n) => n).flatMap((n) => [[`wash${n}`, { w: 170, h: 124, draw: wash(n, true) }], [`wash${n}-shut`, { w: 170, h: 124, draw: wash(n, false) }]])),
  neighbour0: { w: 124, h: 124, draw: neighbour(0) }, neighbour1: { w: 124, h: 124, draw: neighbour(1) }, neighbour2: { w: 124, h: 124, draw: neighbour(2) },
  fish: { w: 60, h: 36, draw: fish }, paw: { w: 40, h: 40, draw: paw(PAL.red, null) }, 'paw-light': { w: 40, h: 40, draw: paw('#ffffff', null) }, 'paw-dark': { w: 40, h: 40, draw: paw(PAL.ink, null) }, 'paw-off': { w: 40, h: 40, draw: paw(PAL.red, '#1d2b5a30') }, nap: { w: 40, h: 40, draw: nap }, pause: { w: 40, h: 40, draw: pause }, fast: { w: 40, h: 40, draw: fast }, no: { w: 60, h: 60, draw: no }, turn: { w: 64, h: 64, draw: turn }, gust: { w: 300, h: 92, draw: gust }, hand: { w: 90, h: 108, draw: hand },
  leaves: { w: 1280, h: 720, k: 1, draw: wallpaper('#7fd6ea', '#6bc9e0') }, 'leaves-pink': { w: 1280, h: 720, k: 1, draw: wallpaper(PAL.pink, '#ff92a4') }, 'leaves-blue': { w: 1280, h: 720, k: 1, draw: wallpaper(PAL.shade, '#3a6bd4') },
};
const ready = new Set<string>();
/** Paints the named pictures that are not there yet. */
export function prepare(ctx: Ctx, names: string[]): void { for (const n of names) if (!ready.has(n) && !FILES.includes(n)) { const p = ART[n], b = new Brush(p.w, p.h, p.k ?? 2); p.draw(b); paint(ctx).write(n, b.done(), { width: p.w, height: p.h }); ready.add(n); } }
