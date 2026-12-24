// Every picture of the game: one name, one function. A file listed in IMAGES under the same name takes its place.
// Manner: a house cut from coloured paper and set up in layers, like a pop-up book: flat colours, white cut edges, soft
// shadows of one sheet on the next, wallpaper patterns. Colours: ink blue, cream, coral, mustard, sea green, sky, lilac.
// Here y runs DOWN (see brush.ts).

import { both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, Pic, poly, rgb, ringed, type RGB, type Shape } from './brush';

/** Pictures from files, once they exist: name → file. */
export const IMAGES: Record<string, string> = {};
export interface Art { w: number; h: number; k?: number; draw: (s: Pic) => void }

export const C = { ink: '#22305a', night: '#18224a', cream: '#fbf1de', card: '#f3e2c2', coral: '#ee6a56', mustard: '#f2b43a', sea: '#3d9a8b', sky: '#8cc6dc', lilac: '#b7a0d6', leaf: '#6fae5e', brown: '#8a5a44', rose: '#f3a6a0', white: '#fffaf0', grey: '#9aa3b8' };
const WALLS = ['#f7cfa8', '#a9d8cf', '#f6b9ae', '#c9c0ea', '#f7dd92', '#b5dbef', '#d8e2a4', '#f2c3d6'];

export const STYLE = {
  ink: C.ink, dim: '#141c3ecc', ring: '#ffffff', digits: false, least: 24, broad: 1,
  buttons: {
    main: { ink: '#fffaf0', font: 'sign', lift: 3 }, quiet: { ink: C.ink, font: 'sign', lift: 3 }, on: { ink: C.ink, font: 'sign', lift: 3 }, round: { ink: C.ink, font: 'sign', lift: 3 }, note: { ink: C.ink, font: 'sign' }, sea: { ink: '#fffaf0', font: 'sign', lift: 3 },
  } as Record<string, { ink: string; font?: string; outline?: string; lift?: number }>,
};

type P2 = [number, number];
const hash = (i: number, j = 0): number => { const v = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return v - Math.floor(v); };
const blob = (pts: P2[], r = 0): Shape => poly(curve(pts, 6), r);
const step = (a: number, b: number, v: number): number => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** One piece of coloured paper: its shadow on what lies below, a white cut edge, a little fibre. */
const paper = (s: Pic, f: Shape, color: string, o: { lift?: number; edge?: number; pattern?: (x: number, y: number) => string | null; inside?: Shape } = {}): Pic => {
  const lift = o.lift ?? 3, edge = o.edge ?? 1.1, c = rgb(color), w = rgb(mix(color, '#ffffff', 0.62)), cache = new Map<string, RGB>();
  if (lift) s.shadow(f, lift * 0.5, lift, lift * 1.3, 0.34, '#141c3e', o.inside);
  return s.fill(f, (x, y, d) => {
    let q: RGB = c; const p = o.pattern?.(x, y); if (p) { q = cache.get(p) ?? rgb(p); cache.set(p, q); }
    const e = edge ? step(-edge * 1.5, -edge * 0.5, d) * 0.85 : 0, g = (noise(x * 1.1, y * 1.1) - 0.5) * 9 + (noise(x * 0.16 + 9, y * 0.16) - 0.5) * 8;
    return [q[0] * (1 - e) + w[0] * e + g, q[1] * (1 - e) + w[1] * e + g, q[2] * (1 - e) + w[2] * e + g];
  }, 1, o.inside);
};
const ink = (s: Pic, f: Shape, c: string = C.ink, a = 1, only?: Shape): Pic => s.fill(f, c, a, only);

// ───────── People ─────────
type Hair = 'none' | 'short' | 'long' | 'bun' | 'bunches' | 'curly' | 'cap' | 'side' | 'veil' | 'tall' | 'hood';
interface Look { skin: string; hair: Hair; hc: string; top: string; legs: string; small?: boolean; beard?: string; glasses?: boolean; extra?: (s: Pic, x: number, y: number) => void }
const SK = ['#f6cda8', '#e2a87c', '#a86f4c', '#fadcc0'];
const LOOK: Record<string, Look> = {
  porter: { skin: SK[0], hair: 'cap', hc: '#2f5f73', top: '#2f5f73', legs: '#33405f', beard: '#eceaf0' },
  girl: { skin: SK[3], hair: 'bunches', hc: '#7a4030', top: C.coral, legs: C.white, small: true },
  nurse: { skin: SK[2], hair: 'bun', hc: '#33243a', top: '#a5dbe0', legs: '#7fc1c9', extra: (s, x, y) => { paper(s, poly([[x - 13, y - 13], [x - 10, y - 24], [x + 10, y - 24], [x + 13, y - 13]], 1), C.white, { lift: 1.5 }); ink(s, circle(x, y - 18, 2.6), C.coral); } },
  baker: { skin: SK[0], hair: 'tall', hc: C.white, top: C.white, legs: '#7e8aa8', beard: '#a5603c' },
  parrot: { skin: SK[3], hair: 'curly', hc: '#d9743f', top: '#7f5fae', legs: '#7f5fae' },
  brush: { skin: SK[0], hair: 'bun', hc: '#d6d8e2', top: '#4a5472', legs: '#4a5472', beard: '#d6d8e2' },
  fixer: { skin: SK[1], hair: 'side', hc: '#2c2a3e', top: '#5a9a62', legs: '#5a4a3e', glasses: true },
  sailor: { skin: SK[1], hair: 'none', hc: '#ffffff', top: '#f5f3ea', legs: '#2b3c70', beard: '#f3f0ea', extra: (s, x, y) => { for (let i = 0; i < 4; i++) ink(s, box(x, y + 22 + i * 8, 26, 3.2), '#3b5aa0'); } },
  tapper: { skin: SK[2], hair: 'short', hc: '#2a2233', top: '#33335a', legs: '#33335a', extra: (s, x, y) => { paper(s, box(x, y - 23, 22, 18, 2), '#23233f', { lift: 1.5 }); paper(s, box(x, y - 14, 34, 5, 2), '#23233f', { lift: 1 }); ink(s, box(x, y - 18, 22, 3.6), C.coral); } },
  student: { skin: SK[3], hair: 'short', hc: '#30304a', top: '#e7c25a', legs: '#4a5472', glasses: true },
  joiner: { skin: SK[1], hair: 'short', hc: '#8a4a2c', top: '#c94f3c', legs: '#3b5a86', beard: '#8a4a2c' },
  voice: { skin: SK[2], hair: 'long', hc: '#3a2740', top: C.mustard, legs: '#a3524e' },
  cricket: { skin: SK[0], hair: 'side', hc: '#8d93a5', top: '#7c9a52', legs: '#5a4a3e', glasses: true },
  cello: { skin: SK[3], hair: 'long', hc: '#c8743a', top: '#28344f', legs: '#28344f' },
  runner: { skin: SK[1], hair: 'short', hc: '#2c2a3e', top: '#ff9250', legs: '#3d9a8b', extra: (s, x, y) => { ink(s, box(x, y - 8, 27, 4.4), C.white); } },
  lady: { skin: SK[3], hair: 'curly', hc: '#e9e6ee', top: '#d6608a', legs: '#a8426a', glasses: true },
  silent: { skin: '#c9c4d4', hair: 'hood', hc: '#4c4a6a', top: '#4c4a6a', legs: '#3a3856' },
  twin: { skin: SK[1], hair: 'short', hc: '#d08a3a', top: '#54a7b8', legs: '#365a86', small: true }, twin2: { skin: SK[1], hair: 'bunches', hc: '#d08a3a', top: '#ef8f5a', legs: '#a3524e', small: true },
  bride: { skin: SK[0], hair: 'long', hc: '#4a2f36', top: '#f2a0a8', legs: '#f2a0a8' }, groom: { skin: SK[2], hair: 'short', hc: '#2a2233', top: '#6a8fcb', legs: '#3b4a78' },
  mother: { skin: SK[0], hair: 'bun', hc: '#6a3b30', top: '#7fb58a', legs: '#4a7a66' }, infant: { skin: SK[3], hair: 'none', hc: '#a5603c', top: '#f7dd92', legs: '#f7dd92', small: true },
};
type Eyes = 'open' | 'shut' | 'wide' | 'sing';
/** A head, its middle at x, y. */
const head = (s: Pic, l: Look, x: number, y: number, eyes: Eyes, r = 15): void => {
  const z = r / 15, h = l.hair, hc = l.hc;
  if (h === 'long') paper(s, blob([[x - 18 * z, y - 6 * z], [x, y - 19 * z], [x + 18 * z, y - 6 * z], [x + 19 * z, y + 24 * z], [x, y + 20 * z], [x - 19 * z, y + 24 * z]]), hc, { lift: 2 });
  if (h === 'bun') paper(s, circle(x + 3 * z, y - 18 * z, 7.5 * z), hc, { lift: 1.5 });
  if (h === 'bunches') for (const e of [-1, 1]) { paper(s, oval(x + e * 18 * z, y - 1 * z, 6.5 * z, 9 * z), hc, { lift: 1.5 }); ink(s, circle(x + e * 14 * z, y - 7 * z, 2.4 * z), C.mustard); }
  if (h === 'curly') paper(s, join([0, 1, 2, 3, 4, 5, 6].map((i) => circle(x + Math.cos(Math.PI + i * 0.524) * 15 * z, y - 3 * z + Math.sin(Math.PI + i * 0.524) * 14 * z, 8 * z)), 3), hc, { lift: 2 });
  if (h === 'hood') paper(s, blob([[x - 20 * z, y + 20 * z], [x - 18 * z, y - 10 * z], [x, y - 21 * z], [x + 18 * z, y - 10 * z], [x + 20 * z, y + 20 * z]]), hc, { lift: 2 });
  paper(s, oval(x, y, 14 * z, r), l.skin, { lift: 1.6, edge: 0.7 });
  const brow = both(oval(x, y, 14.8 * z, 15.8 * z), box(x, y - 13 * z, 40 * z, 14 * z));
  if (['short', 'long', 'bun', 'bunches'].includes(h)) paper(s, h === 'short' ? join([brow, oval(x + 5 * z, y - 13 * z, 9 * z, 5 * z)]) : brow, hc, { lift: 1, edge: 0.6 });
  if (h === 'side') paper(s, join([both(oval(x, y, 15.4 * z, 16 * z), box(x - 13 * z, y - 5 * z, 7 * z, 16 * z)), both(oval(x, y, 15.4 * z, 16 * z), box(x + 13 * z, y - 5 * z, 7 * z, 16 * z)), both(oval(x, y, 15 * z, 16 * z), box(x, y - 14 * z, 30 * z, 5 * z))]), hc, { lift: 1, edge: 0.5 });
  if (h === 'cap') { paper(s, both(oval(x, y - 6 * z, 16 * z, 13 * z), box(x, y - 14 * z, 40 * z, 14 * z)), hc, { lift: 1.6 }); paper(s, box(x + 6 * z, y - 7.5 * z, 28 * z, 4.6 * z, 2), mix(hc, '#101830', 0.4), { lift: 1 }); ink(s, circle(x, y - 13 * z, 2.4 * z), C.mustard); }
  if (h === 'tall') { paper(s, join([circle(x - 8 * z, y - 21 * z, 8 * z), circle(x + 8 * z, y - 21 * z, 8 * z), circle(x, y - 25 * z, 9 * z), box(x, y - 14 * z, 24 * z, 12 * z)], 2), hc, { lift: 2 }); }
  if (l.beard) { paper(s, both(oval(x, y + 1 * z, 14.6 * z, 16.5 * z), poly([[x - 16 * z, y + 4 * z], [x - 6 * z, y + 6 * z], [x, y + 4.5 * z], [x + 6 * z, y + 6 * z], [x + 16 * z, y + 4 * z], [x + 16 * z, y + 20 * z], [x - 16 * z, y + 20 * z]])), l.beard, { lift: 0.8, edge: 0.5 }); }
  const ey = y + 0.5 * z;
  for (const e of [-1, 1]) {
    if (eyes === 'shut' || eyes === 'sing') ink(s, line([[x + e * 5.6 * z - 2.6 * z, ey], [x + e * 5.6 * z, ey + (eyes === 'sing' ? -1.8 : 1.6) * z], [x + e * 5.6 * z + 2.6 * z, ey]], 0.95 * z), '#33284a');
    else { if (eyes === 'wide') { ink(s, circle(x + e * 5.8 * z, ey, 4.2 * z), '#ffffff'); ink(s, circle(x + e * 5.8 * z, ey, 1.7 * z), '#33284a'); } else ink(s, oval(x + e * 5.6 * z, ey, 1.6 * z, 2.1 * z), '#33284a'); }
    ink(s, circle(x + e * 9 * z, y + 5 * z, 2.6 * z), '#ee6a56', 0.3);
  }
  if (l.glasses) { for (const e of [-1, 1]) ink(s, ringed(circle(x + e * 5.8 * z, ey, 4.6 * z), 0.7 * z), '#33284a'); ink(s, box(x, ey, 3 * z, 1.3 * z), '#33284a'); }
  const my = y + 7.6 * z; if (eyes === 'wide') ink(s, line([[x - 3 * z, my + 1.5 * z], [x, my], [x + 3 * z, my + 1.5 * z]], 0.9 * z), '#33284a'); else if (eyes === 'sing') ink(s, oval(x, my + 0.6 * z, 2.6 * z, 3 * z), '#a33a44'); else ink(s, line([[x - 3 * z, my - 0.8 * z], [x, my + 0.8 * z], [x + 3 * z, my - 0.8 * z]], 0.85 * z), '#33284a');
  if (h === 'none' && l === LOOK.infant) ink(s, line([[x, y - 15 * z], [x + 3 * z, y - 19 * z], [x + 6 * z, y - 17 * z]], 1 * z), hc);
  l.extra?.(s, x, y);
};
/** A whole person standing at x, feet at 48; arms go to the two hands. */
const person = (s: Pic, who: string, x: number, eyes: Eyes = 'open', hands: P2[] = [[x - 15, 26], [x + 15, 26]], sit = 0): void => {
  const l = LOOK[who], z = l.small ? 0.78 : 1, foot = 48 - sit, top = foot - 52 * z, hy = top - 11 * z;
  for (const e of [-1, 1]) { paper(s, line([[x + e * 5 * z, foot - 22 * z], [x + e * 5.5 * z, foot - 3]], 4.4 * z), l.legs, { lift: 1.2, edge: 0.5 }); paper(s, oval(x + e * 7 * z, foot - 1.5, 6 * z, 3), '#33284a', { lift: 0.8, edge: 0.4 }); }
  paper(s, poly([[x - 9 * z, top], [x + 9 * z, top], [x + 14 * z, foot - 17 * z], [x - 14 * z, foot - 17 * z]], 3), l.top, { lift: 2 });
  hands.forEach(([hx, hy2], i) => { const e = i ? 1 : -1, sh: P2 = [x + e * 10 * z, top + 5 * z]; paper(s, line([sh, [(sh[0] + hx) / 2 + e * 4 * z, (sh[1] + hy2) / 2 + 3], [hx, hy2]], 3.8 * z), mix(l.top, '#000000', 0.08), { lift: 1.2, edge: 0.5 }); ink(s, circle(hx, hy2, 3.5 * z), l.skin); });
  head(s, l, x, hy, eyes, 15 * (l.small ? 0.92 : 1));
};

// ───────── What stands in their rooms ─────────
const table = (s: Pic, x: number, y: number, w: number, c: string = C.brown): void => { for (const e of [-1, 1]) paper(s, box(x + e * (w / 2 - 6), (y + 48) / 2 + 2, 6, 48 - y, 1), mix(c, '#000000', 0.18), { lift: 1 }); paper(s, box(x, y, w, 7, 2), c, { lift: 2 }); };
const radio = (s: Pic, x: number, y: number, z = 1): void => { paper(s, box(x, y, 34 * z, 22 * z, 4), '#c9573f', { lift: 2 }); ink(s, circle(x - 7 * z, y, 6.5 * z), '#f7dd92'); ink(s, ringed(circle(x - 7 * z, y, 3.6 * z), 0.7), '#c9573f'); ink(s, box(x + 9 * z, y - 3 * z, 9 * z, 5 * z, 1), C.cream); ink(s, circle(x + 9 * z, y + 5 * z, 2 * z), C.cream); };
const lamp = (s: Pic, x: number, y: number): void => { paper(s, box(x, y + 7, 3, 16), '#7a5a4a', { lift: 0 }); paper(s, poly([[x - 11, y + 2], [x - 6, y - 10], [x + 6, y - 10], [x + 11, y + 2]], 1), C.mustard, { lift: 1.5 }); };
const ROOM: Record<string, (s: Pic) => void> = {
  porter: (s) => { paper(s, join([box(-34, 12, 44, 48, 9), box(-34, 30, 58, 26, 7)]), '#7d9e58', { lift: 3 }); person(s, 'porter', -30, 'open', [[-46, 24], [-14, 24]], 6); table(s, 38, 22, 46); radio(s, 38, 8); },
  girl: (s) => { paper(s, box(30, 14, 62, 68, 3), '#3a2f4e', { lift: 3 }); ink(s, box(30, -10, 48, 12, 2), '#f7ecd2'); for (let i = 0; i < 4; i++) ink(s, box(14 + i * 11, -10, 1.6, 7), C.ink); paper(s, box(24, 14, 66, 9, 1), C.white, { lift: 2 }); for (let i = 0; i < 9; i++) if (i % 3 !== 2) ink(s, box(-3 + i * 6.6, 12, 3, 5), '#2a2233'); paper(s, box(-24, 36, 26, 6, 2), C.brown, { lift: 1.5 }); person(s, 'girl', -24, 'sing', [[-6, 10], [0, 14]], 8); },
  nurse: (s) => { paper(s, box(42, 16, 38, 62, 3), '#cfe6ea', { lift: 3 }); ink(s, box(42, 2, 28, 2), '#8bb7c2'); ink(s, box(42, 18, 28, 2), '#8bb7c2'); for (let i = 0; i < 3; i++) paper(s, oval(32 + i * 10, 42, 6, 3.4), i % 2 ? C.white : C.coral, { lift: 1 }); paper(s, blob([[-52, 48], [-50, 28], [-38, 28], [-36, 48]]), C.coral, { lift: 2 }); ink(s, line([[-50, 28], [-44, 16], [-38, 28]], 1.4), C.brown); person(s, 'nurse', -4, 'open', [[-24, 24], [14, 24]]); },
  baker: (s) => { table(s, 28, 20, 76, '#b98a5c'); paper(s, blob([[4, 14], [16, 2], [34, 4], [40, 15], [22, 18]]), '#fbeacb', { lift: 2 }); for (let i = 0; i < 2; i++) paper(s, oval(50, 12 - i * 8, 13, 6), '#d58a45', { lift: 1.5 }); person(s, 'baker', -26, 'open', [[4, 12], [12, 12]]); },
  parrot: (s) => { paper(s, box(40, 22, 3, 52), C.brown, { lift: 1 }); const cage = join([box(40, -6, 42, 34, 2), both(circle(40, -22, 21), box(40, -34, 44, 24))]); ink(s, cage, C.white, 0.4); paper(s, blob([[34, 8], [30, -6], [36, -18], [46, -18], [48, -6], [42, 10]]), '#4fae5e', { lift: 1.5 }); ink(s, circle(41, -13, 2), '#ffffff'); ink(s, circle(41.6, -13, 1), C.ink); paper(s, poly([[34, -14], [27, -9], [35, -8]], 0.6), C.mustard, { lift: 0.5 }); paper(s, poly([[42, 6], [50, 8], [46, 22]], 0.6), C.coral, { lift: 0.8 }); ink(s, ringed(cage, 1), '#b58a3a'); for (let i = -1; i < 2; i++) ink(s, box(40 + i * 11, -8, 1.3, 42), '#b58a3a', 0.8); person(s, 'parrot', -18, 'open', [[-36, 22], [14, 4]]); },
  brush: (s) => { paper(s, box(46, -14, 30, 66, 1), C.white, { lift: 2 }); ink(s, line([[42, 10], [46, -8], [44, -34]], 2, 1), '#33405f'); ink(s, blob([[46, -8], [56, -16], [58, -12]]), '#33405f'); ink(s, blob([[44, -22], [34, -30], [33, -26]]), '#33405f'); table(s, 12, 28, 62, '#6a4a3c'); paper(s, box(14, 23, 34, 3, 1), C.white, { lift: 1 }); person(s, 'brush', -30, 'shut', [[-44, 26], [2, 14]]); ink(s, line([[2, 4], [4, 22]], 1.6, 1), C.brown); },
  twins: (s) => { paper(s, circle(50, 36, 12), C.coral, { lift: 2 }); ink(s, both(circle(50, 36, 12), box(50, 36, 6, 30)), C.white); person(s, 'twin', -28, 'sing', [[-48, 2], [-10, 6]]); person(s, 'twin2', 14, 'sing', [[-4, 6], [32, 0]]); },
  fixer: (s) => { table(s, 26, 18, 78, '#6a5a50'); radio(s, 18, 4, 0.9); ink(s, line([[30, -8], [46, -32]], 1), '#8d93a5'); ink(s, circle(46, -32, 2.4), C.coral); lamp(s, 54, -4); paper(s, box(44, 13, 12, 4), C.sea, { lift: 1 }); person(s, 'fixer', -26, 'open', [[-4, 10], [2, 6]]); },
  sailor: (s) => { paper(s, ringed(circle(44, -10, 21), 4), '#9a6a44', { lift: 2 }); for (let i = 0; i < 4; i++) ink(s, move(box(0, 0, 52, 3), 44, -10, i * 45), '#9a6a44'); paper(s, box(44, 38, 40, 20, 2), '#5a7a9c', { lift: 2 }); ink(s, box(44, 38, 40, 2.4), C.mustard); person(s, 'sailor', -16, 'open'); },
  tapper: (s) => { paper(s, box(4, 47, 124, 7, 2), '#c58a56', { lift: 2 }); paper(s, box(50, 4, 30, 78, 2), '#c9e4ee', { lift: 2 }); ink(s, poly([[40, 20], [58, -30], [62, -30], [44, 20]]), '#ffffff', 0.6); person(s, 'tapper', -14, 'sing', [[-42, 6], [14, 0]]); ink(s, line([[14, 0], [28, 32]], 1.4), '#2a2233'); },
  couple: (s) => { paper(s, join([box(6, 30, 116, 30, 8), box(6, 14, 96, 34, 10)]), '#e08a94', { lift: 3 }); person(s, 'groom', -22, 'open', [[-38, 24], [-4, 20]], 7); person(s, 'bride', 20, 'sing', [[2, 20], [38, 24]], 7); paper(s, join([circle(-5, -34, 5), circle(3, -34, 5), poly([[-9, -31], [7, -31], [-1, -22]], 1)]), C.coral, { lift: 1 }); },
  student: (s) => { table(s, 24, 18, 84, '#a87a4e'); for (let i = 0; i < 5; i++) paper(s, box(48, 11 - i * 6.5, 30 - (i % 2) * 5, 6, 1), [C.coral, C.sea, C.mustard, C.lilac, C.sky][i], { lift: 0.8 }); paper(s, poly([[2, 15], [14, 11], [26, 15], [26, 6], [14, 3], [2, 6]], 0.5), C.white, { lift: 1.2 }); lamp(s, -4, -6); person(s, 'student', -30, 'open', [[-44, 26], [4, 12]]); },
  joiner: (s) => { paper(s, box(46, 24, 26, 5, 1), '#d9a066', { lift: 1.5 }); for (const x of [36, 56]) paper(s, box(x, 37, 4, 22), '#c58a56', { lift: 1 }); paper(s, box(57, 6, 5, 40, 1), '#d9a066', { lift: 1.5 }); paper(s, box(57, -8, 7, 12, 1), '#c58a56', { lift: 1 }); person(s, 'joiner', -10, 'open', [[-30, 22], [18, -10]]); ink(s, line([[18, -10], [32, -20]], 1.8), C.brown); paper(s, move(box(0, 0, 9, 18, 2), 34, -22, 35), '#6e7890', { lift: 1.5 }); },
  baby: (s) => { person(s, 'mother', -26, 'open', [[-40, 20], [4, 14]]); paper(s, blob([[8, 14], [12, 38], [54, 38], [60, 14]]), '#9cc7e0', { lift: 2 }); ink(s, line([[12, 44], [33, 50], [56, 44]], 2.4), '#6a93b0'); head(s, LOOK.infant, 32, 6, 'sing', 13); paper(s, blob([[10, 18], [32, 14], [58, 18], [56, 26], [12, 26]]), C.white, { lift: 1.5 }); },
  voice: (s) => { paper(s, box(38, 24, 3, 48), '#5a6480', { lift: 1 }); paper(s, oval(38, 47, 14, 4), '#5a6480', { lift: 1 }); paper(s, box(38, -10, 16, 26, 8), '#8d93a5', { lift: 2 }); for (let i = 0; i < 3; i++) ink(s, box(38, -16 + i * 6, 12, 1.6), '#5a6480'); person(s, 'voice', -14, 'sing', [[-36, 4], [12, 14]]); paper(s, move(box(0, 0, 20, 26, 1), -42, 0, -10), C.white, { lift: 1.5 }); for (let i = 0; i < 4; i++) ink(s, move(box(0, -8 + i * 5, 13, 1.3), -42, 0, -10), C.grey); },
  cricket: (s) => { table(s, 30, 18, 60, '#7a5a42'); const c = box(30, 0, 44, 28, 3); ink(s, c, '#f7ecd2', 0.75); for (const [x, y] of [[20, 6], [38, 4], [30, -4]] as P2[]) { paper(s, oval(x, y, 7, 3.6), '#5a8a44', { lift: 0.8, edge: 0.4 }); ink(s, line([[x - 5, y + 3], [x - 9, y - 3], [x - 11, y + 5]], 0.8), '#3f6a34'); } for (let i = 0; i < 6; i++) ink(s, box(12 + i * 7.2, 0, 1.6, 28), '#a87a4e'); ink(s, ringed(c, 1.5), '#a87a4e'); person(s, 'cricket', -24, 'open', [[-40, 26], [6, 8]]); },
  cello: (s) => { person(s, 'cello', -20, 'shut', [[-2, -12], [2, 22]], 6); const b = blob([[14, 46], [2, 40], [2, 26], [9, 18], [5, 8], [14, 2], [23, 8], [19, 18], [26, 26], [26, 40]]); paper(s, box(14, -18, 5, 44, 1), '#4a2a22', { lift: 1.5 }); paper(s, b, '#b9602f', { lift: 2.5 }); ink(s, line([[8, 22], [9, 32]], 1), '#5a2a1c'); ink(s, line([[20, 22], [19, 32]], 1), '#5a2a1c'); ink(s, box(14, 10, 1.4, 56), '#f3e2c2'); paper(s, circle(14, -42, 5), '#4a2a22', { lift: 1 }); ink(s, line([[-10, 24], [44, 16]], 1.2), '#f7ecd2'); ink(s, line([[-10, 26], [44, 18]], 0.7), '#6a3b30'); },
  runner: (s) => { paper(s, box(46, -14, 34, 26, 2), '#fbf1de', { lift: 1.5 }); ink(s, line([[34, -6], [42, -18], [48, -10], [58, -20]], 1.6), C.sea); for (const [x, c] of [[36, C.mustard], [46, C.grey], [56, '#c98a56']] as [number, string][]) { ink(s, box(x, 8, 2.6, 10), C.coral); ink(s, circle(x, 16, 4.2), c); } paper(s, blob([[34, 48], [34, 40], [44, 38], [58, 44], [58, 48]]), C.coral, { lift: 1.5 }); person(s, 'runner', -14, 'open', [[-30, 14], [6, 10]]); },
  lady: (s) => { ink(s, line(curve([[-52, 42], [-26, 51], [8, 42]], 6, false), 2.6), C.brown); paper(s, join([box(-26, 8, 42, 52, 8), box(-22, 32, 52, 16, 5)]), '#a5704c', { lift: 3 }); person(s, 'lady', -22, 'open', [[-40, 22], [-2, 20]], 8); paper(s, box(42, 10, 26, 74, 3), '#7a4a3a', { lift: 3 }); ink(s, circle(42, -12, 9.5), C.cream); ink(s, line([[42, -18], [42, -12], [47, -10]], 0.9), C.ink); ink(s, box(42, 22, 14, 34, 2), '#f7dd92', 0.6); ink(s, circle(42, 26, 5), C.mustard); },
  silent: (s) => { person(s, 'silent', -8, 'shut'); paper(s, box(38, 33, 36, 28, 4), '#8a5a44', { lift: 2.5 }); ink(s, line([[31, 19], [31, 14], [45, 14], [45, 19]], 1.6), '#5a3a2e'); ink(s, box(38, 33, 36, 3), '#5a3a2e'); paper(s, blob([[-46, 48], [-48, 34], [-34, 34], [-36, 48]]), '#c98a56', { lift: 1.5 }); ink(s, line([[-41, 34], [-42, 14]], 1.2), C.leaf); ink(s, circle(-42, 11, 5), C.lilac); },
};
export const SLEEPERS: Record<string, string[]> = { twins: ['twin', 'twin2'], couple: ['groom', 'bride'], baby: ['infant'] };
const bed = (s: Pic, id: string, up: boolean): void => {
  const who = SLEEPERS[id] ?? [id], l = LOOK[who[0]], c = ['silent', 'cello', 'tapper', 'brush'].includes(id) ? C.lilac : l.top === C.white || l.top === '#f5f3ea' ? '#6a8fcb' : l.top;
  for (const x of [-56, 56]) paper(s, box(x, 38, 6, 20, 1), C.brown, { lift: 1 }); paper(s, box(-60, 16, 8, 60, 3), '#a5704c', { lift: 2 }); paper(s, box(0, 34, 120, 13, 3), C.white, { lift: 2 }); paper(s, blob([[-56, 24], [-52, 12], [-24, 12], [-20, 26], [-50, 29]]), C.cream, { lift: 1.5 });
  who.forEach((w, i) => { const x = up ? -34 + i * 32 : -37 + i * 26, y = up ? -6 : 13 - i * 2, q = LOOK[w]; if (up) paper(s, box(x, 18, 22, 26, 8), q.top, { lift: 1.5 }); head(s, { ...q, hair: ['cap', 'tall', 'hood'].includes(q.hair) ? 'side' : q.hair, hc: ['cap', 'tall'].includes(q.hair) ? (q.beard ?? q.hc) : q.hc, extra: undefined }, x, y, up ? 'wide' : 'shut', q.small ? 13.5 : 15); if (up) for (const e of [-1, 0, 1]) ink(s, line([[x + e * 5, y - 14], [x + e * 9, y - 23]], 1.6, 0.6), q.hair === 'none' ? '#8d93a5' : q.hc === C.white ? '#a5603c' : q.hc); });
  const top = up ? 27 : 18; paper(s, blob([[up ? -52 : who.length > 1 ? -2 : -18, top + 3], [4, top], [44, top + 3], [62, top + 9], [62, 42], [up ? -54 : -20, 42]]), c, { lift: 3, pattern: (x, y) => (Math.abs(((x + y * 0.4 + 200) % 20) - 10) < 2.2 ? mix(c, '#ffffff', 0.35) : null) });
};

// ───────── Little signs ─────────
const ico = (f: (s: Pic) => void, k = 2): Art => ({ w: 72, h: 72, k, draw: f });
const KIND: Record<string, (s: Pic) => void> = {
  radio: (s) => { ink(s, line([[10, -14], [22, -30]], 1.8), '#6e7890'); radio(s, 0, 4, 1.55); },
  piano: (s) => { paper(s, box(0, 0, 52, 44, 4), C.white, { lift: 2.5 }); for (const x of [-13, 0, 13]) ink(s, box(x, 6, 1.4, 32), C.grey); for (const x of [-13, 0, 13]) ink(s, box(x, -9, 8, 26, 1), C.ink); },
  steps: (s) => { for (const [x, y, a] of [[-11, 8, -8], [12, -8, 8]] as [number, number, number][]) { paper(s, move(join([oval(0, -6, 8.5, 13), oval(0, 13, 6.5, 7)], 3), x, y, a), C.brown, { lift: 2 }); } },
  knead: (s) => { paper(s, blob([[-28, 14], [-18, -8], [4, -14], [24, -4], [28, 14], [0, 20]]), '#fbe3b8', { lift: 3 }); ink(s, line([[-10, 0], [2, 4], [14, 0]], 1.8), '#d9a865'); paper(s, move(box(0, 0, 50, 9, 4), 2, -18, -18), '#b98a5c', { lift: 2 }); },
  bird: (s) => { paper(s, blob([[-24, 6], [-14, -14], [6, -18], [16, -4], [6, 16], [-12, 18]]), '#4fae5e', { lift: 2.5 }); paper(s, blob([[-16, 2], [2, -2], [-2, 12], [-22, 14]]), '#2f8a5a', { lift: 1.5 }); paper(s, poly([[13, -12], [27, -6], [14, -1]], 1), C.mustard, { lift: 1 }); ink(s, circle(6, -9, 2.4), C.ink); },
  laugh: (s) => { paper(s, circle(0, 0, 26), C.mustard, { lift: 2.5 }); for (const e of [-1, 1]) ink(s, line([[e * 10 - 5, -5], [e * 10, -10], [e * 10 + 5, -5]], 1.9), C.ink); ink(s, both(circle(0, 2, 15), box(0, 12, 40, 20)), '#a33a44'); ink(s, both(circle(0, 2, 15), box(0, 5, 40, 5)), '#ffffff'); },
  page: (s) => { for (const e of [-1, 1]) paper(s, poly([[0, 20], [0, -14], [e * 28, -20], [e * 28, 14]], 1), C.white, { lift: 2 }); for (const e of [-1, 1]) for (let i = 0; i < 4; i++) ink(s, move(box(0, 0, 18, 1.8), e * 14, -9 + i * 7, -e * 12), C.grey); },
  snore: (s) => { for (const [x, y, z] of [[-14, 14, 0.7], [2, 0, 1], [18, -16, 0.75]] as [number, number, number][]) ink(s, line([[x - 8 * z, y - 9 * z], [x + 8 * z, y - 9 * z], [x - 8 * z, y + 9 * z], [x + 8 * z, y + 9 * z]], 2.8 * z), '#5a6fb0'); },
  hammer: (s) => { paper(s, move(box(0, 6, 8, 52, 3), 0, 0, 38), '#b98a5c', { lift: 2 }); paper(s, move(box(0, -20, 34, 15, 3), 0, 0, 38), '#6e7890', { lift: 2 }); },
  cry: (s) => { paper(s, circle(0, 0, 25), '#fbd3b0', { lift: 2.5 }); for (const e of [-1, 1]) { ink(s, line([[e * 10 - 5, -8], [e * 10 + 5, -5]], 1.9), C.ink); ink(s, oval(e * 13, 4, 3.6, 7), '#63a7dc'); } ink(s, oval(0, 11, 8, 7), '#a33a44'); },
  talk: (s) => { paper(s, join([oval(0, -5, 28, 20), poly([[-14, 8], [-20, 27], [2, 12]], 1)]), C.white, { lift: 2.5 }); for (const x of [-12, 0, 12]) ink(s, circle(x, -5, 3.2), C.ink); },
  cricket: (s) => { paper(s, oval(-2, 4, 20, 9), '#5a8a44', { lift: 2 }); ink(s, circle(17, 0, 7), '#3f6a34'); ink(s, line([[-10, 8], [-20, -14], [-28, 16]], 2), '#3f6a34'); ink(s, line([[19, -5], [14, -22], [2, -28]], 1.1), '#3f6a34'); ink(s, circle(19, -1, 1.6), '#ffffff'); },
};
const sunny = (s: Pic, r = 20): void => { for (let i = 0; i < 12; i++) paper(s, move(poly([[-5, -r - 3], [5, -r - 3], [0, -r - 15]], 1), 0, 0, i * 30), i % 2 ? '#f79a4a' : C.mustard, { lift: 1.5 }); paper(s, circle(0, 0, r), C.mustard, { lift: 2 }); ink(s, circle(0, 0, r * 0.68), '#ffd672'); };
const moonShape = (r: number): Shape => cut(circle(0, 0, r), circle(r * 0.5, -r * 0.24, r * 0.86));
/** Arcs of sound: they travel to the right. */
const arc = (r: number, spread: number): Shape => line(Array.from({ length: 11 }, (_, i): P2 => { const a = (-spread + (2 * spread * i) / 10); return [Math.cos(a) * r - r + 6, Math.sin(a) * r]; }), 2.1);

// ───────── Plates ─────────
/** Wallpaper patterns: what shows at x, y besides the ground colour. */
const pattern = (i: number): ((x: number, y: number) => string | null) => {
  const c = WALLS[i % 8], a = mix(c, '#ffffff', 0.42), b = mix(c, C.ink, 0.1), m = (v: number, n: number): number => ((v % n) + n) % n;
  return [
    (x: number) => (m(x, 22) < 9 ? a : null),
    (x: number, y: number) => { const o = Math.floor(y / 17) % 2 ? 11 : 0; return Math.hypot(m(x + o, 22) - 11, m(y, 17) - 8.5) < 3.6 ? a : null; },
    (x: number, y: number) => (Math.abs(m(y + Math.abs(m(x, 24) - 12), 16) - 8) < 2.3 ? a : null),
    (x: number, y: number) => (m(x, 26) < 2.4 || m(y, 26) < 2.4 ? a : m(x - 13, 26) < 2 && m(y - 13, 26) < 2 ? b : null),
    (x: number, y: number) => { const u = m(x + (Math.floor(y / 22) % 2 ? 13 : 0), 26) - 13, v = m(y, 22) - 11; return Math.abs(u) + Math.abs(v) * 0.7 < 5 ? a : null; },
    (x: number, y: number) => { const u = m(x + (Math.floor(y / 14) % 2 ? 14 : 0), 28) - 14, v = m(y, 14); return Math.abs(Math.hypot(u, v) - 12) < 1.5 ? a : null; },
    (x: number, y: number) => { const u = m(x, 24) - 12, v = m(y + (Math.floor(x / 24) % 2 ? 12 : 0), 24) - 12; return Math.hypot(u * 0.8 - v * 0.5, u * 0.9 + v) < 5 || Math.hypot(u * 0.8 + v * 0.5, -u * 0.9 + v + 7) < 4 ? a : null; },
    (x: number, y: number) => (m(x + y, 26) < 6 ? a : m(x - y, 26) < 2 ? b : null),
  ][i % 8];
};
export function plate(kind: string, w: number, h: number): Art {
  const base = { w: w + 16, h: h + 18, k: w > 460 ? 1.2 : w > 260 ? 1.5 : 1.9 };
  if (kind.startsWith('room')) {
    const i = +kind.slice(4); return { ...base, draw: (s) => {
      const f = box(0, 0, w, h, 3), floor = both(f, box(0, h / 2 - h * 0.045, w, h * 0.09)); paper(s, f, WALLS[i % 8], { lift: 0, edge: 0, pattern: pattern(i) }); ink(s, floor, mix(WALLS[i % 8], '#7a4a34', 0.62)); ink(s, both(f, box(0, h / 2 - h * 0.1, w, 2.4)), C.white, 0.7);
      // The room is a box: the sheet above and to the left throws its shadow in.
      s.shadow(ringed(box(0, 0, w + 10, h + 10, 6), 5), 4, 8, 9, 0.5, '#141c3e', f);
    } };
  }
  if (kind === 'house') return { ...base, k: 1.2, draw: (s) => { paper(s, box(0, 0, w, h, 6), '#f5e6cb', { lift: 6, edge: 1.6 }); } };
  if (kind === 'dark') return { ...base, k: 1, draw: (s) => { s.fill(box(0, 0, w, h, 3), '#18224a', 0.5); } };
  if (kind === 'glow') return { ...base, k: 1, draw: (s) => { const q = rgb('#fff3b8'); s.fill(box(0, 0, w, h, 3), (_, __, d) => [q[0], q[1], q[2], 0.35 + 0.6 * step(-12, -2, d)]); } };
  if (kind === 'empty') return { ...base, k: 1.2, draw: (s) => { const f = box(0, 0, w - 26, h - 24, 12); ink(s, f, C.white, 0.45); s.fill(ringed(f, 1.8), (x, y) => { const q = rgb(C.ink); return [q[0], q[1], q[2], Math.floor((x + y + 900) / 9) % 2 ? 0.55 : 0]; }); } };
  if (kind === 'tag') return { ...base, draw: (s) => { paper(s, box(0, 0, w, h, Math.min(14, h / 2)), C.night, { lift: 2, edge: 0.8 }); } };
  if (kind === 'good' || kind === 'bad' || kind === 'even') return { ...base, k: 2, draw: (s) => { paper(s, box(0, 0, w, h, Math.min(h / 2, 16)), kind === 'good' ? C.sea : kind === 'bad' ? C.coral : '#7c87a6', { lift: 3 }); } };
  return { ...base, draw: (s) => {
    const r = kind === 'round' ? Math.min(w, h) / 2 : kind === 'sheet' ? 10 : 12, col: Record<string, string> = { main: C.coral, sea: C.sea, quiet: '#f9e6bd', on: C.mustard, round: C.cream, sheet: C.cream, card: '#f1dfbd', note: C.white };
    // Buttons are two sheets glued together; the lower one shows as an edge.
    if (kind === 'main' || kind === 'quiet' || kind === 'on' || kind === 'round' || kind === 'sea') paper(s, box(0, 3, w, h - 2, r), mix(col[kind], C.ink, 0.38), { lift: 4 });
    const f = kind === 'note' ? poly([[-w / 2, -h / 2 + 2], [w / 2 - 3, -h / 2], [w / 2, h / 2 - 2], [-w / 2 + 2, h / 2]], 1) : box(0, kind === 'sheet' || kind === 'card' ? 0 : -3, w, h - 6, r);
    paper(s, f, col[kind] ?? C.cream, { lift: kind === 'sheet' ? 8 : kind === 'card' ? 1.5 : kind === 'note' ? 4 : 0, edge: 1.3 });
    if (kind === 'sheet') { ink(s, ringed(box(0, 0, w - 26, h - 26, 6), 1), C.mustard, 0.8); for (const [x, y] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as P2[]) paper(s, move(box(0, 0, 9, 9, 1), x * (w / 2 - 13), y * (h / 2 - 13), 45), C.coral, { lift: 1 }); }
  } };
}

// ───────── The street behind the house, four times a day ─────────
const SKY = [['#f7c9a8', '#fbe6c4', '#e9a99a', '#d58c8c', '#a5667e'], ['#8cc6dc', '#c9e6e6', '#9ccfc0', '#6fb39a', '#4d907f'], ['#5a5796', '#e98f7a', '#7a5a92', '#54457e', '#3a3468'], ['#18224a', '#2c3a70', '#26336a', '#1f2a58', '#172048']];
const street = (hour: number) => (s: Pic): void => {
  const c = SKY[hour], w = s.w, h = s.h; s.fill(box(0, 0, w, h), (x, y) => { const t = step(-h * 0.5, h * 0.2, y), p = rgb(c[0]), q = rgb(c[1]), g = (noise(x * 0.9, y * 0.9) - 0.5) * 7; return [p[0] + (q[0] - p[0]) * t + g, p[1] + (q[1] - p[1]) * t + g, p[2] + (q[2] - p[2]) * t + g]; });
  if (hour === 3) { for (let i = 0; i < 40; i++) ink(s, circle((hash(i, 1) - 0.5) * w, -h * 0.5 + hash(i, 2) * h * 0.6, 1.2 + hash(i, 3) * 1.8), '#f7ecd2', 0.85); paper(s, move(moonShape(46), w * 0.3, -h * 0.4), '#fbeec2', { lift: 3 }); }
  else paper(s, circle(hour === 0 ? -w * 0.32 : hour === 1 ? w * 0.3 : -w * 0.3, hour === 1 ? -h * 0.42 : -h * 0.3, hour === 1 ? 44 : 56), hour === 1 ? '#fff0b8' : hour === 0 ? '#fff0c4' : '#ffc27a', { lift: 3 });
  if (hour !== 3) for (const [x, y, z] of [[w * 0.22, -h * 0.33, 1], [-w * 0.2, -h * 0.44, 0.8], [w * 0.4, -h * 0.2, 0.7]] as [number, number, number][]) paper(s, join([circle(x - 34 * z, y, 22 * z), circle(x, y - 12 * z, 30 * z), circle(x + 36 * z, y, 24 * z), box(x, y + 10 * z, 100 * z, 24 * z, 12 * z)]), hour === 2 ? '#f7b49a' : '#fffaf0', { lift: 3 });
  // Neighbouring roofs in three sheets
  for (let l = 0; l < 3; l++) { const pts: P2[] = [[-w / 2 - 20, h / 2 + 20]]; let x = -w / 2 - 20, i = 0; const y0 = h * (0.02 + l * 0.11); while (x < w / 2 + 20) { const ww = 60 + hash(i, l + 7) * 60, y = y0 - hash(i, l + 3) * 90; pts.push([x, y]); if (hash(i, l) > 0.45) pts.push([x + ww / 2, y - 34 - hash(i, 9) * 16]); pts.push([x + ww, y]); x += ww; i++; } pts.push([x, h / 2 + 20]); paper(s, poly(pts, 0), c[2 + l], { lift: 5 }); for (let k = 0; k < 16; k++) { const u = (hash(k, l + 20) - 0.5) * w, v = y0 + 20 + hash(k, l + 30) * 60; ink(s, box(u, v, 12, 17, 1), hour >= 2 ? '#ffd672' : mix(c[2 + l], '#ffffff', 0.4), hour >= 2 ? 0.8 : 0.5); } }
};

export const ART: Record<string, Art> = {
  'sky-0': { w: 760, h: 1300, k: 0.8, draw: street(0) }, 'sky-1': { w: 760, h: 1300, k: 0.8, draw: street(1) }, 'sky-2': { w: 760, h: 1300, k: 0.8, draw: street(2) }, 'sky-3': { w: 760, h: 1300, k: 0.8, draw: street(3) },
  ground: { w: 760, h: 420, k: 1, draw: (s) => { paper(s, poly([[-390, -150], [-120, -162], [140, -154], [390, -164], [390, 230], [-390, 230]]), '#33507a', { lift: 6 }); paper(s, box(0, -96, 720, 74, 4), '#d9c6a4', { lift: 3, pattern: (x) => ((x + 720) % 60 < 2 ? '#bda684' : null) }); for (const x of [-338, 344]) { paper(s, circle(x, -150, 24), C.sea, { lift: 3 }); paper(s, circle(x + 20, -138, 19), '#56b09a', { lift: 2 }); } } },
  roof: { w: 760, h: 130, k: 1.1, draw: (s) => { paper(s, box(210, -10, 46, 80, 2), '#c9573f', { lift: 3, pattern: (x, y) => ((y + 100) % 14 < 1.8 || (x + (Math.floor((y + 100) / 14) % 2 ? 0 : 8)) % 16 < 1.6 ? '#e08a70' : null) }); paper(s, box(210, -50, 58, 12, 2), '#7a3a34', { lift: 2 }); const f = poly([[-368, 58], [-270, -34], [270, -34], [368, 58]], 3); paper(s, f, C.coral, { lift: 6, edge: 1.8, pattern: (x, y) => { const r = Math.floor((y + 60) / 22), u = (((x + (r % 2 ? 18 : 0)) % 36) + 36) % 36 - 18, v = (y + 60) - r * 22; return Math.abs(Math.hypot(u, v) - 19) < 1.7 ? '#c84a3e' : null; } }); } },
  door: { w: 90, h: 100, k: 1.6, draw: (s) => { paper(s, join([box(0, 14, 66, 72, 2), circle(0, -20, 33)]), '#2f7f78', { lift: 3 }); ink(s, circle(20, 18, 4), C.mustard); for (const y of [-10, 26]) ink(s, ringed(box(0, y, 40, 26, 4), 1.4), '#7fc9bb'); } },
  'win-0': win(0), 'win-1': win(1), 'win-2': win(2), 'win-3': win(3),
  rug: { w: 150, h: 26, k: 2, draw: (s) => { paper(s, box(0, 0, 138, 15, 6), C.coral, { lift: 2, pattern: (x) => ((x + 140) % 22 < 7 ? C.mustard : (x + 140) % 22 < 9 ? C.white : null) }); for (const e of [-1, 1]) for (let i = -2; i < 3; i++) ink(s, box(e * 71, i * 3, 6, 1.3), C.cream); } },
  shelf: { w: 46, h: 120, k: 2, draw: (s) => { paper(s, box(0, 0, 32, 112, 2), '#8a5a44', { lift: 3 }); for (let r = 0; r < 4; r++) { ink(s, box(0, -40 + r * 27, 25, 21), '#4a2f2a'); for (let i = 0; i < 4; i++) paper(s, box(-9 + i * 6, -39 + r * 27 + (i % 3), 5, 17 - (i % 3) * 3), [C.coral, C.mustard, C.sea, C.sky, C.lilac, C.cream][(r * 3 + i) % 6], { lift: 0, edge: 0.4 }); } } },
  frame: { w: 72, h: 72, k: 2, draw: (s) => { paper(s, box(0, 0, 58, 58, 2), '#b58a3a', { lift: 3 }); ink(s, box(0, 0, 46, 46), C.white); } },
  'arc-like': { w: 34, h: 54, k: 2, draw: (s) => { ink(s, grow(arc(26, 0.85), 1.6), '#ffffff', 0.9); ink(s, arc(26, 0.85), '#e5962a'); } },
  'arc-fine': { w: 34, h: 54, k: 2, draw: (s) => { ink(s, arc(26, 0.85), '#ffffff', 0.9); } },
  'arc-bad': { w: 34, h: 54, k: 2, draw: (s) => { const z = line([[-3, -21], [7, -14], [-3, -7], [7, 0], [-3, 7], [7, 14], [-3, 21]], 2.4); ink(s, grow(z, 1.7), '#ffffff', 0.95); ink(s, z, '#d8362e'); } },
  flower: { w: 40, h: 40, k: 2, draw: (s) => { for (let i = 0; i < 5; i++) paper(s, circle(Math.cos(i * 1.257 - 1.57) * 9, Math.sin(i * 1.257 - 1.57) * 9, 7), C.rose, { lift: 1.2, edge: 0.7 }); paper(s, circle(0, 0, 5), C.mustard, { lift: 1 }); } },
  spike: { w: 48, h: 48, k: 2, draw: (s) => { paper(s, poly(Array.from({ length: 16 }, (_, i): P2 => { const r = i % 2 ? 11 : 21, a = i * 0.3927; return [Math.cos(a) * r, Math.sin(a) * r]; }), 1), '#d8362e', { lift: 2 }); ink(s, box(0, -3, 4, 11, 2), '#ffffff'); ink(s, circle(0, 7, 2.3), '#ffffff'); } },
  zz: { w: 30, h: 30, k: 2, draw: (s) => { const z = line([[-7, -8], [7, -8], [-7, 8], [7, 8]], 2.2); ink(s, grow(z, 1.4), C.ink, 0.7); ink(s, z, '#ffffff'); } },
  bean: { w: 34, h: 40, k: 2, draw: (s) => { paper(s, move(blob([[0, -13], [9, -8], [7, 2], [9, 10], [0, 14], [-9, 7], [-8, -8]]), 0, 0, 14), '#2a2038', { lift: 2 }); ink(s, oval(-3, -5, 2, 4), '#ffffff', 0.5); } },
  'bean-bad': { w: 34, h: 40, k: 2, draw: (s) => { paper(s, move(blob([[0, -13], [9, -8], [7, 2], [9, 10], [0, 14], [-9, 7], [-8, -8]]), 0, 0, 14), '#d8362e', { lift: 2 }); ink(s, oval(-3, -5, 2, 4), '#ffffff', 0.5); } },
  'bean-none': { w: 34, h: 40, k: 2, draw: (s) => { ink(s, ringed(circle(0, 0, 9), 1.6), C.ink, 0.4); } },
  hand: { w: 90, h: 110, k: 2, draw: (s) => { const f = join([line([[0, -40], [0, 4]], 9.5), box(4, 18, 46, 38, 15), line([[-16, 8], [-25, 20]], 8)], 5); paper(s, f, '#fbd9b8', { lift: 4, edge: 1.6 }); paper(s, box(5, 43, 44, 18, 3), C.sea, { lift: 2 }); } },
  sun: { w: 90, h: 90, k: 2, draw: (s) => sunny(s, 26) },
  moon: { w: 72, h: 72, k: 2, draw: (s) => { paper(s, circle(0, 0, 30), C.ink, { lift: 2 }); paper(s, move(moonShape(20), 0, 0), '#fbe08a', { lift: 1.5 }); } }, 'moon-off': { w: 72, h: 72, k: 2, draw: (s) => { ink(s, ringed(circle(0, 0, 27), 1.8), C.ink, 0.3); } },
  'i-h0': ico((s) => { paper(s, both(circle(0, 12, 24), box(0, 0, 60, 24)), C.mustard, { lift: 2 }); for (const a of [-60, -20, 20, 60]) ink(s, move(box(0, -26, 4, 11, 2), 0, 12, a), '#f79a4a'); paper(s, box(0, 17, 60, 9, 2), '#e08a70', { lift: 1 }); }),
  'i-h1': ico((s) => sunny(s, 16)), 'i-h2': ico((s) => { paper(s, both(circle(0, 10, 22), box(0, -4, 60, 26)), '#ee6a56', { lift: 2 }); paper(s, poly([[-30, 26], [-30, 6], [-18, -2], [-6, 6], [-6, 14], [8, 14], [8, 2], [28, 2], [28, 26]], 1), '#54457e', { lift: 2 }); ink(s, box(-18, 14, 7, 8), '#ffd672'); ink(s, box(18, 13, 7, 8), '#ffd672'); }),
  'i-h3': ico((s) => { paper(s, moonShape(24), '#f2cf62', { lift: 2.5 }); ink(s, circle(16, -12, 3), C.mustard); ink(s, circle(22, 6, 2.2), C.mustard); }), 'i-moon': ico((s) => { paper(s, moonShape(24), '#f2cf62', { lift: 2.5 }); }),
  'i-menu': ico((s) => { for (const [y, c] of [[-14, C.coral], [0, C.mustard], [14, C.sea]] as [number, string][]) paper(s, box(0, y, 42, 9, 3), c, { lift: 1.5 }); }),
  'i-coin': ico((s) => { paper(s, circle(0, 0, 27), C.mustard, { lift: 2.5 }); ink(s, ringed(circle(0, 0, 19), 1.6), '#c98a1e'); ink(s, line([[-7, -9], [0, 0], [7, -9]], 2.4), '#9a6410'); ink(s, box(0, 6, 4.6, 15), '#9a6410'); ink(s, box(0, 3, 15, 3), '#9a6410'); ink(s, box(0, 9, 15, 3), '#9a6410'); }),
  'i-rug': ico((s) => { paper(s, move(box(0, 0, 54, 32, 4), 0, 2, -8), C.coral, { lift: 2.5, pattern: (x) => (((x + 60) % 15) + 15) % 15 < 5 ? C.mustard : null }); }),
  'i-shelf': ico((s) => { paper(s, box(0, 0, 44, 56, 3), '#8a5a44', { lift: 2.5 }); for (let r = 0; r < 3; r++) for (let i = 0; i < 4; i++) paper(s, box(-13.5 + i * 9, -17 + r * 17.5, 7.5, 13 - (i % 2) * 3), [C.coral, C.mustard, C.sea, C.sky][(r + i) % 4], { lift: 0, edge: 0.4 }); }),
  'i-tip': ico((s) => { head(s, LOOK.porter, 0, 4, 'open', 24); }), 'i-lock': ico((s) => { ink(s, ringed(circle(0, -10, 13), 3.4), C.grey); paper(s, box(0, 11, 42, 32, 5), '#c4b08c', { lift: 2 }); ink(s, circle(0, 10, 4), C.ink); }),
  'i-left': ico((s) => { paper(s, poly([[12, -20], [12, 20], [-18, 0]], 3), C.coral, { lift: 2 }); }), 'i-right': ico((s) => { paper(s, poly([[-12, -20], [-12, 20], [18, 0]], 3), C.coral, { lift: 2 }); }),
  cover: { w: 1024, h: 1024, k: 1, draw: (s) => { s.fill(box(0, 0, 1024, 1024), '#22305a'); } },
};
delete ART.cover;
function win(hour: number): Art { return { w: 46, h: 52, k: 2, draw: (s) => { const f = box(0, 0, 32, 38, 2); paper(s, grow(f, 3), C.white, { lift: 2 }); ink(s, f, hour === 3 ? '#26336a' : SKY[hour][hour === 2 ? 1 : 0]); if (hour === 3) ink(s, move(moonShape(6), 5, -7), '#fbeec2'); else if (hour === 1) ink(s, join([circle(-4, 4, 5), circle(4, 3, 6), box(0, 7, 20, 5, 2)]), '#ffffff', 0.9); else ink(s, both(circle(0, 14, 10), f), hour ? '#ffc27a' : '#fff0c4'); ink(s, box(0, 0, 2.2, 38), C.white); ink(s, box(0, 0, 32, 2.2), C.white); } }; }
for (const id of Object.keys(ROOM)) { ART['t-' + id] = { w: 150, h: 110, k: 2, draw: ROOM[id] }; ART['z-' + id] = { w: 150, h: 110, k: 2, draw: (s) => bed(s, id, false) }; ART['w-' + id] = { w: 150, h: 110, k: 2, draw: (s) => bed(s, id, true) }; ART['h-' + id] = { w: 72, h: 72, k: 2, draw: (s) => { const l = SLEEPERS[id] ?? [id]; if (l.length > 1) l.forEach((q, i) => head(s, LOOK[q], -14 + i * 27, 5 + i * 2, 'open', 17)); else head(s, LOOK[l[0]], 0, 6, 'open', LOOK[l[0]].hair === 'tall' || id === 'tapper' ? 19 : 22); } }; }
for (const k of Object.keys(KIND)) ART['k-' + k] = ico(KIND[k]);
