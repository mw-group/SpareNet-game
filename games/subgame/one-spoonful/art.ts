// Everything that is seen, one name and one function each: a print in few flat inks, grain and dots, colours a little
// out of register. A drawn picture with the same name in PICTURES takes the place of the painted one.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, poly, rgb, ringed, soft, type Shape } from './brush';

/** name → file in assets, filled in when drawn pictures arrive (list: art-tool/manifests/one-spoonful.json). */
export const PICTURES: Record<string, string> = {};
export const PAL = { ink: '#1d2b4f', paper: '#f4f6f2', tomato: '#f04e37', sun: '#ffbe2e', mint: '#3fb59a', pink: '#ff9db4', sky: '#5aa9e6', wood: '#e08a4a', white: '#ffffff', night: '#16203c' };
type P2 = [number, number];
const arc = (x: number, y: number, rx: number, ry: number, a: number, b: number, n = 16): P2[] => Array.from({ length: n + 1 }, (_, i) => { const t = ((a + ((b - a) * i) / n) * Math.PI) / 180; return [x + Math.cos(t) * rx, y + Math.sin(t) * ry]; });
/** Ink pressed on paper: even, with small spots the roller missed. */
const ink = (p: Pic, s: Shape, color: string, alpha = 1, inside?: Shape): Pic => { const c = rgb(color); return p.fill(s, (x, y) => { const g = noise(x * 1.3 + 9, y * 1.3), big = soft(x * 0.02, y * 0.02) - 0.5; return [c[0] + big * 12, c[1] + big * 12, c[2] + big * 12, g > 0.86 ? 0.72 : 1]; }, alpha, inside); };
/** Shade made of dots, denser toward one side. */
const dots = (p: Pic, s: Shape, color: string, at: (x: number, y: number) => number, step = 11, alpha = 0.55): Pic => { const c = rgb(color); return p.fill(s, (x, y) => { const u = x * 0.8 + y * 0.6, v = y * 0.8 - x * 0.6, i = Math.round(u / step), j = Math.round(v / step), r = Math.sqrt(Math.max(0, Math.min(1, at(x, y)))) * step * 0.62; return [c[0], c[1], c[2], Math.min(1, Math.max(0, 0.5 + (r - Math.hypot(u - i * step, v - j * step)) * p.k))]; }, alpha); };
/** The outline, printed last and a little beside the colour. */
const edge = (p: Pic, s: Shape, r = 2.4, color = PAL.ink, dx = 1.6, dy = 1.2): Pic => p.fill(move(ringed(s, r), dx, dy), color, 0.94);

// ───────── What is in the pots ─────────

type Bean = (p: Pic) => void;
const plain = (s: Shape, c: string, more?: Bean): Bean => (p) => { ink(p, s, c); p.fill(both(s, move(cut(s, move(s, -3, -4)), 0, 0)), mix(c, PAL.ink, 0.45), 0.5); edge(p, s, 1.7); more?.(p); };
const fish = (tail: string): Bean => (p) => { const body = oval(-3, 0, 14, 8.5), fin = poly([[8, 0], [19, -9], [16, 0], [19, 9]], 1.5); ink(p, fin, tail); edge(p, fin, 1.5); ink(p, body, '#ffd9a8'); edge(p, body, 1.6); p.fill(circle(-10, -2, 1.9), PAL.ink); };
const mail = (home: boolean): Bean => (p) => { const s = box(0, 0, 33, 23, 2); ink(p, s, home ? PAL.sun : PAL.sky); edge(p, s, 1.7); if (home) { p.fill(join([poly([[0, -8], [9, -1], [-9, -1]], 0.5), box(0, 3, 12, 9)]), PAL.ink); } else { p.fill(line([[-9, 0], [6, 0]], 2), PAL.ink); p.fill(poly([[11, 0], [4, -6], [4, 6]], 0.6), PAL.ink); } };
const leaf = (c: string, turn: number): Bean => (p) => { const s = move(both(circle(0, -9, 18), circle(0, 9, 18)), 0, 0, turn); ink(p, s, c); edge(p, s, 1.7); p.fill(move(line([[-13, 0], [13, 0]], 1.1), 0, 0, turn), PAL.ink, 0.8); };
const BEANS: [Bean, Bean][] = [
  [plain(move(oval(0, 0, 14, 10), 0, 0, -20), PAL.tomato, (p) => p.fill(move(box(0, 0, 8, 2.6, 1.3), 0, -2, -20), PAL.white, 0.85)), plain(circle(0, 0, 11.5), PAL.paper)],
  [plain(circle(0, 0, 12), '#ff8a2b', (p) => p.fill(ringed(circle(0, 0, 6), 1.5), PAL.white, 0.9)), plain(box(0, 0, 22, 22, 5), '#35b06f', (p) => p.fill(line([[-6, 6], [6, -6]], 1.7), PAL.white, 0.9))],
  [plain(circle(0, 0, 12.5), '#58b947'), plain(poly([[-8, -10], [8, -10], [11, 3], [0, 12], [-11, 3]], 1.5), PAL.sun)],
  [plain(move(oval(0, 0, 14.5, 6.5), 0, 0, 35), PAL.paper), plain(move(oval(0, 0, 15, 8), 0, 0, -30), '#b9742e', (p) => p.fill(move(line([[-10, 0], [10, 0]], 1.2), 0, 0, -30), PAL.ink, 0.8))],
  [plain(poly([[-11, -3], [-4, -11], [8, -9], [12, 2], [4, 11], [-8, 9]], 1.5), '#59657f'), plain(circle(0, 0, 12.5), PAL.pink, (p) => p.fill(ringed(circle(0, 0, 5.5), 1.4), PAL.white))],
  [plain(circle(0, 0, 13), PAL.tomato, (p) => { for (const [x, y] of [[-3.6, -3.6], [3.6, -3.6], [-3.6, 3.6], [3.6, 3.6]]) p.fill(circle(x, y, 1.9), PAL.ink); }), plain(box(0, 0, 24, 24, 3), PAL.mint, (p) => { for (const x of [-4, 4]) p.fill(circle(x, 0, 2), PAL.ink); })],
  [leaf('#3f86dc', -35), leaf(PAL.sun, 40)],
  [plain(cut(circle(0, 2, 14), circle(0, -8, 14)), '#ff9a3a'), plain(circle(0, 0, 12), '#c2407c', (p) => p.fill(circle(-4, -4, 2.6), PAL.white, 0.9))],
  [plain(poly(curve([[0, -14], [8, 2], [5, 11], [-5, 11], [-8, 2]], 5), 0), '#4a5470', (p) => { for (const x of [-3, 3]) p.fill(line([[x * 0.4, -9], [x, 8]], 1.1), PAL.white, 0.9); }), plain(poly(curve([[0, -13], [10, 1], [7, 11], [-7, 11], [-10, 1]], 5), 0), '#ffe3a3')],
  [fish('#2f6fe0'), fish('#ffd9a8')], [mail(true), mail(false)],
  [plain(poly(curve([[-13, -7], [-4, -6], [6, 0], [14, 9], [3, 9], [-8, 3]], 5), 0), PAL.tomato, (p) => p.fill(line([[-13, -8], [-16, -12]], 2), '#35b06f')), plain(poly(curve([[0, -15], [9, 1], [7, 11], [-7, 11], [-9, 1]], 5), 0), PAL.sun)],
];
const bean = (no: number, kind: number): Pic => { const p = new Pic(42, 42, 1.7); BEANS[no][kind](p); return p; };
/** The colour a kind is remembered by: columns, wall, cards. */
export const KIND: [string, string][] = [[PAL.tomato, '#b8c0c8'], ['#ff8a2b', '#35b06f'], ['#58b947', PAL.sun], ['#c9d2d8', '#b9742e'], ['#59657f', PAL.pink], [PAL.tomato, PAL.mint], ['#3f86dc', PAL.sun], ['#ff9a3a', '#c2407c'], ['#4a5470', '#f0c46a'], ['#2f6fe0', '#f0b27a'], [PAL.sun, PAL.sky], [PAL.tomato, PAL.sun]];

// ───────── Pots, 640 × 460, the mouth at the top ─────────

type Kind = 'pot' | 'tub' | 'tin' | 'sack' | 'pond' | 'kettle' | 'store';
export const LOOK: { wall: string; low: string; kind: Kind; body: string; trim: string; soup: string }[] = [
  { wall: '#ffd3da', low: '#f28d9f', kind: 'pot', body: '#3f7fd0', trim: PAL.paper, soup: '#a5423a' }, { wall: '#bfe8dc', low: '#5cbfa5', kind: 'tin', body: PAL.tomato, trim: PAL.sun, soup: '#fff0c8' },
  { wall: '#ffe08a', low: '#f4a72c', kind: 'pot', body: PAL.mint, trim: PAL.paper, soup: '#d9d24a' }, { wall: '#cfe3f7', low: '#7db3e4', kind: 'tub', body: '#d98a44', trim: PAL.ink, soup: '#f6efd8' },
  { wall: '#e2d6f5', low: '#a48fd6', kind: 'pot', body: '#34405f', trim: PAL.sun, soup: '#8a6a8f' }, { wall: '#ffc9a8', low: '#f08650', kind: 'tub', body: '#8a5ac0', trim: PAL.sun, soup: '#f0d8c8' },
  { wall: '#c6dbe4', low: '#6f9db4', kind: 'store', body: '#4f8f8a', trim: PAL.paper, soup: '#7cc4e0' }, { wall: '#ffd9e6', low: '#e98ab0', kind: 'kettle', body: '#d06a34', trim: PAL.sun, soup: '#ffb84a' },
  { wall: '#f4e3b0', low: '#d8ac4a', kind: 'store', body: '#c0503a', trim: PAL.paper, soup: '#c9a468' }, { wall: '#c8efe6', low: '#69c7b4', kind: 'pond', body: '#58a05a', trim: '#8fd070', soup: '#3f9fd0' },
  { wall: '#ffe6a6', low: '#f0b63c', kind: 'sack', body: '#7a8fb8', trim: PAL.tomato, soup: '#e8edf4' }, { wall: '#3a4a86', low: '#26325f', kind: 'kettle', body: '#f0a02c', trim: PAL.tomato, soup: '#e0603a' },
];
const MY = -164;
const MOUTH: Record<Kind, [number, number]> = { pot: [270, 48], tub: [276, 50], tin: [264, 46], sack: [250, 44], pond: [318, 118], kettle: [262, 46], store: [268, 48] };
/** Half width and half height of the opening, and where its middle lies, in the pot's own units (y up). */
export const mouth = (no: number): { rx: number; ry: number; y: number } => { const m = MOUTH[LOOK[no].kind]; return { rx: m[0], ry: m[1], y: LOOK[no].kind === 'pond' ? 40 : -MY }; };
function vessel(no: number): Pic {
  const p = new Pic(660, 470, 1.1), L = LOOK[no], [rx, ry] = MOUTH[L.kind], pond = L.kind === 'pond', y = pond ? -40 : MY, rim = oval(0, y, rx, ry); let body: Shape;
  const dark = mix(L.body, PAL.ink, 0.55);
  if (L.kind === 'pot') body = poly([[-rx - 6, y], ...curve([[-rx - 8, y + 90], [-rx + 4, y + 250], [-190, 196], [0, 214], [190, 196], [rx - 4, y + 250], [rx + 8, y + 90]], 6, false), [rx + 6, y]], 0);
  else if (L.kind === 'tub') body = poly([[-rx - 8, y], [-236, 206], [236, 206], [rx + 8, y]], 6);
  else if (L.kind === 'tin') body = box(0, 22, rx * 2 + 14, 374, 26);
  else if (L.kind === 'sack') body = poly(curve([[-rx - 8, y], [-rx - 34, y + 110], [-rx - 40, 120], [-230, 206], [0, 214], [230, 206], [rx + 40, 120], [rx + 34, y + 110], [rx + 8, y], [0, y + 20]], 6), 4);
  else if (L.kind === 'kettle') body = poly(curve([[-rx - 6, y], [-rx - 44, y + 130], [-rx - 20, 90], [-150, 206], [150, 206], [rx + 20, 90], [rx + 44, y + 130], [rx + 6, y], [0, y + 20]], 6), 0);
  else if (L.kind === 'store') body = poly([[-rx - 10, y], [-rx - 10, 90], [-130, 212], [130, 212], [rx + 10, 90], [rx + 10, y]], 8);
  else body = poly(curve([[-326, -40], [-250, -160], [0, -190], [250, -160], [326, -40], [300, 120], [0, 190], [-300, 120]], 8), 0);
  if (L.kind === 'pot' || L.kind === 'kettle') for (const s of [-1, 1]) { const h = ringed(oval(s * (rx + (L.kind === 'pot' ? 8 : 18)), y + 92, 28, 36), 10); ink(p, h, L.trim === PAL.paper ? L.body : L.trim); edge(p, h, 2.2); }
  ink(p, body, L.body); const [x0, , x1] = body.box; dots(p, body, dark, (x, yy) => (pond ? (yy + 40) / 260 : Math.max(0, (x - x0) / (x1 - x0) - 0.42) * 1.5), 12, 0.6);
  if (L.kind === 'tub') { for (let i = -3; i <= 3; i++) p.fill(line([[i * 78, y + 40], [i * 66, 206]], 1.8), PAL.ink, 0.6, body); for (const yy of [-50, 120]) { const b = both(body, box(0, yy, 700, 26)); ink(p, b, L.trim); } }
  if (L.kind === 'tin') { const b = both(body, box(0, 60, 700, 120)); ink(p, b, L.trim); for (let i = -4; i <= 4; i++) p.fill(circle(i * 62, 60, 20), i % 2 ? PAL.mint : PAL.pink, 1, b); }
  if (L.kind === 'pot') { const b = both(body, box(0, 40, 700, 34)); ink(p, b, L.trim, 0.95); }
  if (L.kind === 'kettle') { const b = both(body, box(0, 20, 800, 26)); ink(p, b, L.trim); for (let i = -4; i <= 4; i++) p.fill(circle(i * 70, 20, 6), PAL.ink, 0.8, b); }
  if (L.kind === 'store') { for (const s of [-1, 0, 1]) p.fill(line([[s * 150, y + 40], [s * 150, 96], [s * 70, 208]], 2), PAL.ink, 0.6, body); const g = box(0, 60, 96, 60, 8); ink(p, g, L.trim); edge(p, g, 2); for (let i = 0; i < 4; i++) p.fill(line([[-28, 42 + i * 12], [-28 + 18 + i * 12, 42 + i * 12]], 2), PAL.ink, 0.8); }
  if (L.kind === 'sack') { const r = line(arc(0, y + 44, rx + 14, 26, 178, 2), 8); ink(p, r, L.trim); const s = circle(0, 70, 62); p.fill(ringed(s, 4), PAL.paper); p.fill(ringed(circle(0, 70, 48), 2), PAL.paper); const e = box(0, 70, 54, 36, 3); ink(p, e, PAL.paper); p.fill(line([[-24, 56], [0, 74], [24, 56]], 2.4), PAL.ink); }
  if (pond) for (let i = 0; i < 16; i++) { const a = (i / 16) * 6.283 + 0.2, gx = Math.cos(a) * 316, gy = -20 + Math.sin(a) * 172; for (const d of [-14, 0, 14]) p.fill(line([[gx, gy + 12], [gx + d, gy - 16 - noise(i, d + 20) * 12]], 3), mix(L.trim, PAL.ink, 0.15 + 0.3 * noise(i, 3)), 1); }
  edge(p, body, 3);
  // The opening: what floats there tells nothing, both kinds the same.
  if (!pond) { ink(p, grow(rim, 12), L.trim === PAL.ink ? '#efb277' : L.trim); edge(p, grow(rim, 12), 2.6); }
  ink(p, rim, L.soup); dots(p, rim, PAL.ink, (_x, yy) => (y + ry * 0.5 - yy) / (ry * 2.4), 10, 0.45);
  if (pond) for (let i = 0; i < 7; i++) p.fill(line(arc(-210 + 70 * i, -70 + 90 * noise(i, 7), 30, 7, 200, 340), 2.4), PAL.white, 0.75);
  else for (let i = 0; i < 22; i++) { const a = i * 2.4, q = Math.sqrt((i + 0.5) / 22) * 0.86, u = bean(no, i % 2).done(), cx = Math.cos(a) * q * rx, cy = y + 5 + Math.sin(a) * q * ry * 0.8; stampIn(p, u, cx, cy, 0.86); }
  edge(p, rim, 2.6); return p;
}
/** Lays a small finished picture into a larger one. */
function stampIn(p: Pic, u: { width: number; height: number; data: Uint8ClampedArray }, x: number, y: number, s: number): void {
  const w = Math.round((u.width / 1.7) * s * p.k), h = Math.round((u.height / 1.7) * s * p.k), x0 = Math.round((x + p.w / 2) * p.k - w / 2), y0 = Math.round((y + p.h / 2) * p.k - h / 2);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const a = x0 + i, b = y0 + j; if (a < 0 || b < 0 || a >= p.width || b >= p.height) continue; const q = (Math.floor(((j + 0.5) / h) * u.height) * u.width + Math.floor(((i + 0.5) / w) * u.width)) * 4; p.put((b * p.width + a) * 4, u.data[q], u.data[q + 1], u.data[q + 2], u.data[q + 3] / 255); }
}

// ───────── Spoons, 110 × 430: seen from the side, the bowl below ─────────

/** The pot without its opening: what goes into the pot disappears behind this. */
function front(no: number): Pic {
  const p = vessel(no), [rx, ry] = MOUTH[LOOK[no].kind], y0 = LOOK[no].kind === 'pond' ? -40 : MY;
  for (let j = 0; j < p.height; j++) for (let i = 0; i < p.width; i++) { const x = (i + 0.5) / p.k - p.w / 2, y = (j + 0.5) / p.k - p.h / 2, lip = Math.abs(x) < rx ? y0 + ry * Math.sqrt(1 - (x / rx) ** 2) : y0; if (y < lip) { const q = (j * p.width + i) * 4; p.px[q] = p.px[q + 1] = p.px[q + 2] = p.px[q + 3] = 0; } }
  return p;
}
function net(): Pic { const p = new Pic(170, 430, 1.4), h = line([[0, -206], [0, 90]], 6), hoop = ringed(oval(0, 116, 70, 28), 5), bag = poly(curve([[-66, 116], [-50, 170], [0, 198], [50, 170], [66, 116], [0, 128]], 6), 0); p.fill(bag, PAL.white, 0.4); for (let i = -4; i <= 4; i++) { p.fill(line([[i * 16, 110], [i * 9, 198]], 1.4), PAL.ink, 0.7, bag); p.fill(line([[-70, 130 + i * 14 + 20], [70, 130 + i * 14 + 20]], 1.2), PAL.ink, 0.6, bag); } ink(p, h, PAL.wood); edge(p, h, 2.4); ink(p, hoop, PAL.tomato); edge(p, bag, 2); return p; }
function spoon(i: number): Pic {
  const p = new Pic(170, 430, 1.4), wood = [false, false, true, false, false, true][i], c = wood ? PAL.wood : i === 1 ? '#9fb4c8' : i === 3 ? '#cfd8e0' : i === 4 ? '#ffbe2e' : '#b8c8d8', r = [26, 32, 38, 46, 52, 58][i], by = 196 - r;
  const handle = line([[0, -206], [0, by]], wood ? 8 : 5.5, wood ? 9 : 6.5), bowl = i === 5 ? poly(curve([[-30, by - 70], [30, by - 70], [40, by + 10], [24, by + r - 6], [-24, by + r - 6], [-40, by + 10]], 6), 2) : join([oval(0, by, r * 1.12, r * 0.95)], 0), s = join([handle, bowl], 10);
  ink(p, s, c); dots(p, s, PAL.ink, (x) => (x + 8) / 90, 9, 0.4); if (i === 3) for (const [x, y] of [[-20, -8], [0, -14], [20, -8], [-11, 8], [11, 8], [0, 22]]) p.fill(circle(x, by + y, 4.4), PAL.ink); else p.fill(oval(0, by - (i === 5 ? 16 : 4), r * 0.76, r * 0.56), mix(c, PAL.ink, 0.34)); edge(p, s, 2.6); return p;
}

// ───────── Guests, head and shoulders ─────────

export type Face = { skin: string; wear: string; hair: string; do: string; has: string };
const GUEST: Face[] = [
  { skin: '#ffd0a8', wear: '#8a5ac0', hair: '#eef1f4', do: 'bun', has: 'glasses cheeks' }, { skin: '#ffc79c', wear: PAL.sun, hair: '#e0562e', do: 'tails', has: 'cheeks freckles' }, { skin: '#f0b083', wear: PAL.white, hair: PAL.ink, do: 'chef', has: 'moustache' }, { skin: '#e6a878', wear: '#d9e4ec', hair: '#8a7a68', do: 'cap', has: 'beard' },
  { skin: '#ffdcc0', wear: PAL.ink, hair: '#34405f', do: 'slick', has: 'brows tape' }, { skin: '#c98a5e', wear: PAL.mint, hair: PAL.ink, do: 'hat', has: 'buttons' }, { skin: '#ffcfa6', wear: PAL.sky, hair: '#f2c14a', do: 'mop', has: 'cheeks scarf' }, { skin: '#a8694a', wear: PAL.pink, hair: PAL.ink, do: 'band', has: 'smile' },
  { skin: '#ffd0a8', wear: '#5f8f4a', hair: '#c9cfd6', do: 'cap', has: 'glasses brows' }, { skin: '#ffc79c', wear: PAL.tomato, hair: '#7a4a2a', do: 'straw', has: 'cheeks freckles' }, { skin: '#d99a6c', wear: '#2f5fc0', hair: '#5a2f4a', do: 'post', has: 'smile' }, { skin: '#ffcaa2', wear: PAL.ink, hair: '#d8dee4', do: 'top', has: 'moustache chain' },
];
/** `mood` 0 asks, 1 pleased, 2 not. */
function guest(i: number, mood: number): Pic {
  const p = new Pic(240, 260, 1.4), g = GUEST[i], h = g.hair, has = (w: string): boolean => g.has.includes(w), put = (s: Shape, c: string): void => { ink(p, s, c); edge(p, s, 2.2); };
  if (g.do === 'tails') for (const s of [-1, 1]) put(move(oval(0, 0, 18, 34), s * 74, 6, s * -20), h);
  const coat = poly(curve([[-92, 140], [-84, 78], [-30, 52], [30, 52], [84, 78], [92, 140]], 6, false), 4); put(coat, g.wear); dots(p, coat, PAL.ink, (x) => (x - 10) / 130, 9, 0.35);
  put(box(0, 48, 34, 34, 8), g.skin); const head = join([oval(0, -10, 54, 60)], 0); for (const s of [-1, 1]) put(circle(s * 54, -4, 11), g.skin); put(head, g.skin); dots(p, both(head, box(40, 0, 60, 130)), '#d0603a', (x) => (x - 14) / 60, 8, 0.4);
  const top = (y: number, more = 6): Shape => both(grow(head, more), box(0, y - 60, 200, 120));
  if (g.do === 'bun') { put(circle(0, -84, 22), h); put(cut(top(-34), oval(0, 4, 44, 46)), h); } else if (g.do === 'tails') put(cut(top(-22), oval(0, 10, 44, 48)), h); else if (g.do === 'mop') { put(join([top(-32), circle(-34, -54, 20), circle(-8, -66, 22), circle(24, -60, 22), circle(44, -42, 16)], 8), h); }
  else if (g.do === 'slick') { put(cut(top(-30), oval(14, 4, 50, 42)), h); } else if (g.do === 'chef') { put(join([circle(-28, -92, 24), circle(0, -100, 28), circle(28, -92, 24), box(0, -72, 88, 26, 4)], 6), PAL.white); } else if (g.do === 'cap') { put(both(grow(head, 8), box(0, -90, 200, 116)), i === 3 ? PAL.white : '#5f8f4a'); put(box(26, -34, 84, 11, 5), i === 3 ? '#d9e4ec' : '#46703a'); }
  else if (g.do === 'hat') { put(cut(top(-20, 8), oval(0, 8, 46, 50)), h); put(oval(0, -56, 78, 14), PAL.tomato); put(box(0, -84, 80, 50, 14), PAL.tomato); p.fill(box(0, -66, 80, 10), PAL.sun); } else if (g.do === 'band') { put(join([top(-26, 10), circle(-46, -40, 16), circle(46, -40, 16), circle(0, -76, 20)], 10), h); ink(p, both(grow(head, 10), box(0, -38, 200, 16)), PAL.sun); }
  else if (g.do === 'straw') { put(cut(top(-22, 8), oval(0, 8, 46, 50)), h); put(oval(0, -48, 92, 17), PAL.sun); put(both(circle(0, -50, 42), box(0, -86, 100, 70)), PAL.sun); p.fill(box(0, -56, 82, 9), PAL.tomato); } else if (g.do === 'post') { put(cut(join([top(-10, 10), box(0, 14, 120, 70, 24)], 6), oval(0, 8, 46, 54)), h); put(both(grow(head, 12), box(0, -92, 200, 100)), '#2f5fc0'); put(box(0, -44, 92, 11, 5), PAL.ink); p.fill(circle(0, -66, 8), PAL.sun); }
  else if (g.do === 'top') { put(cut(top(-14, 6), oval(0, 6, 44, 50)), h); put(box(0, -100, 76, 72, 6), PAL.ink); p.fill(box(0, -74, 76, 11), PAL.tomato); put(oval(0, -62, 66, 11), PAL.ink); }
  const ey = -6; if (mood === 1) for (const s of [-1, 1]) p.fill(line(arc(s * 20, ey + 4, 9, 8, 200, 340), 2.8), PAL.ink); else for (const s of [-1, 1]) p.fill(oval(s * 20 + (mood ? 3 : 0), ey, 4.6, 6.4), PAL.ink);
  if (has('brows') || mood === 2) for (const s of [-1, 1]) p.fill(line([[s * 30, ey - 17 - (mood === 2 ? -3 : 0)], [s * 11, ey - (mood === 2 ? 20 : 13)]], 3), h === '#eef1f4' ? '#8a93a4' : PAL.ink);
  if (has('glasses')) { for (const s of [-1, 1]) p.fill(ringed(circle(s * 20, ey, 14), 2.2), PAL.ink); p.fill(line([[-6, ey], [6, ey]], 2), PAL.ink); }
  if (has('cheeks')) for (const s of [-1, 1]) p.fill(circle(s * 34, 16, 9), PAL.tomato, 0.45); if (has('freckles')) for (const s of [-1, 1]) for (const d of [-6, 0, 6]) p.fill(circle(s * 27 + d, 9 + (d ? 0 : 4), 1.6), '#a04a2a');
  p.fill(line(curve([[2, 2], [-6, 13], [3, 15]], 5, false), 2.2), PAL.ink, 0.85);
  if (has('beard')) put(cut(both(grow(head, 5), box(0, 50, 200, 66)), oval(0, 24, 18, 6)), h); if (has('moustache')) put(join([move(oval(0, 0, 17, 7), -13, 23, 14), move(oval(0, 0, 17, 7), 13, 23, -14)], 4), h);
  if (mood === 1) { const m = both(circle(0, 26, 15), box(0, 36, 60, 20)); p.fill(m, PAL.ink); p.fill(both(circle(0, 42, 9), m), PAL.tomato); } else if (!has('beard')) p.fill(line(mood === 2 ? arc(0, 40, 11, 7, 200, 340) : arc(0, 28, 11, 6, 20, 160), 2.6), PAL.ink);
  if (has('tape')) p.fill(line(curve([[-44, 66], [-30, 104], [-40, 138]], 5, false), 5), PAL.sun); if (has('buttons')) for (let k = 0; k < 6; k++) p.fill(circle(-50 + (k % 3) * 22, 92 + Math.floor(k / 3) * 24, 7), [PAL.tomato, PAL.sun, PAL.paper][k % 3]); if (has('scarf')) { ink(p, box(0, 58, 92, 22, 10), PAL.tomato); ink(p, box(28, 88, 20, 52, 6), PAL.tomato); } if (has('chain')) p.fill(line(arc(0, 62, 60, 46, 20, 160), 4), PAL.sun);
  return p;
}

// ───────── Room, plate, small things ─────────

function room(no: number): Pic {
  const p = new Pic(720, 1280, 0.62), L = LOOK[no]; ink(p, box(0, 0, 730, 1290), L.wall); dots(p, box(0, 0, 730, 1290), mix(L.low, L.wall, 0.3), (_x, y) => (y + 620) / 1900, 19, 0.55);
  if (LOOK[no].kind === 'pond') { ink(p, poly(curve([[-400, -150], [-200, -210], [0, -170], [220, -220], [400, -160], [400, 700], [-400, 700]], 6), 0), '#8fd07a'); return p; }
  // A table for the pot to stand on.
  ink(p, box(0, 560, 740, 260), L.low); p.fill(box(0, 432, 740, 6), PAL.ink); return p;
}
function tray(): Pic { const p = new Pic(690, 380, 1.1), s = box(0, 0, 676, 366, 34), q = box(0, 0, 640, 330, 22); p.shadow(s, 0, 8, 10, 0.25, PAL.ink); ink(p, s, PAL.wood); edge(p, s, 2.8); ink(p, q, PAL.paper); p.fill(ringed(q, 1.6), PAL.ink, 0.8); for (let y = -150; y < 160; y += 20) p.fill(box(0, y, 4, 9, 2), PAL.ink, 0.5); return p; }
const small = (w: number, h: number, draw: (p: Pic) => void): (() => Pic) => () => { const p = new Pic(w, h, 2); draw(p); return p; };
const MAKE: Record<string, () => Pic> = {
  tray, net,
  coin: small(56, 56, (p) => { const s = circle(0, 0, 23); ink(p, s, PAL.sun); p.fill(ringed(circle(0, 0, 14), 2), PAL.ink, 0.7); edge(p, s, 2.2); }),
  stone: small(70, 76, (p) => { const s = poly(curve([[-25, 8], [-18, -20], [6, -28], [26, -10], [22, 18], [0, 28]], 6), 0); p.shadow(s, 0, 5, 5, 0.35, PAL.ink); ink(p, s, '#5b6b8c'); dots(p, s, PAL.ink, (x, y) => (x + y) / 60, 8, 0.5); p.fill(oval(-8, -13, 7, 4), PAL.white, 0.8); edge(p, s, 2.4); }),
  stir: small(76, 76, (p) => { p.fill(line(arc(0, 0, 24, 18, -30, 250, 24), 4.6), PAL.ink); p.fill(poly([[8, 24], [-12, 12], [-10, 30]], 1), PAL.ink); }), scrape: small(76, 76, (p) => { p.fill(line([[-22, -26], [-22, 26]], 5), PAL.ink); p.fill(line([[4, -26], [4, 12]], 4.4), PAL.ink); p.fill(poly([[4, 27], [-8, 10], [16, 10]], 1), PAL.ink); }),
  stamp: small(150, 150, (p) => { const c = PAL.tomato; p.fill(ringed(circle(0, 0, 62), 4), c); p.fill(ringed(circle(0, 0, 50), 2), c); p.fill(join([oval(0, 16, 21, 17), line([[0, -36], [0, 6]], 5)], 6), c); for (let i = 0; i < 10; i++) { const a = i * 0.628; p.fill(circle(Math.cos(a) * 41, Math.sin(a) * 41, 3), c); } }),
  dot: small(60, 60, (p) => { p.fill(ringed(circle(0, 0, 22), 2.4), PAL.ink, 0.4); }), tick: small(60, 60, (p) => { p.fill(line([[-16, 0], [-5, 12], [17, -13]], 5), '#1f9f6a'); }), lock: small(60, 60, (p) => { p.fill(ringed(oval(0, -8, 11, 13), 3), PAL.ink, 0.5); p.fill(box(0, 9, 34, 26, 5), PAL.ink, 0.5); }),
  hand: small(100, 120, (p) => { const h = join([line([[0, -44], [0, 6]], 12), box(8, 24, 46, 48, 18), line([[-15, 18], [-24, 4]], 9), circle(16, 4, 10), circle(28, 10, 9)], 6); p.shadow(h, 0, 5, 6, 0.35, PAL.ink); p.fill(h, PAL.white); edge(p, h, 2.6); }),
  h0: small(150, 110, (p) => { const s = box(0, 0, 138, 98, 16); ink(p, s, '#ffd9b0'); p.fill(both(circle(0, 34, 34), box(0, 8, 130, 52)), PAL.tomato); p.fill(box(0, 38, 130, 8), PAL.ink); edge(p, s, 2.6); }), h1: small(150, 110, (p) => { const s = box(0, 0, 138, 98, 16); ink(p, s, '#a9dcff'); p.fill(circle(0, 0, 21), PAL.sun); for (let i = 0; i < 8; i++) { const a = i * 0.785; p.fill(line([[Math.cos(a) * 28, Math.sin(a) * 28], [Math.cos(a) * 38, Math.sin(a) * 38]], 3), PAL.sun); } edge(p, s, 2.6); }), h2: small(150, 110, (p) => { const s = box(0, 0, 138, 98, 16); ink(p, s, '#33427a'); p.fill(cut(circle(0, 0, 24), circle(12, -7, 21)), PAL.sun); for (const [x, y] of [[-44, -22], [38, 24], [44, -28], [-34, 24]]) p.fill(circle(x, y, 3), PAL.white); edge(p, s, 2.6); }),
  // One thing to throw in the air when an answer was right.
};
for (let i = 0; i < 12; i++) { MAKE['pot.' + i] = () => vessel(i); MAKE['front.' + i] = () => front(i); MAKE['bg.' + i] = () => room(i); for (const k of [0, 1]) MAKE[`b.${i}.${k}`] = () => bean(i, k); for (const m of [0, 1, 2]) MAKE[`g.${i}.${m}`] = () => guest(i, m); }
for (const [i, c] of [PAL.tomato, PAL.sun, PAL.mint, PAL.pink, PAL.sky].entries()) MAKE['bit.' + i] = small(20, 20, (p) => p.fill(box(0, 0, 12, 12, 2), c));
for (let i = 0; i < 6; i++) MAKE['spoon.' + i] = () => spoon(i);
export { MAKE };

/** The whole pot laid out as a wall: `share` of the width is kind 0. As many things as the pot holds, up to 3,000. */
export function wall(no: number, share: number, count: number): Pic {
  const w = 640, h = 330, p = new Pic(w, h, 1.25), a = [0, 1].map((k) => bean(no, k).done()), area = (w * h) / count, s = Math.sqrt(area), cols = Math.max(2, Math.round(w / s)), rows = Math.max(1, Math.round(count / cols)), dx = w / cols, dy = h / rows, z = Math.max(0.3, Math.min(1.25, (s / 30) * 1.18));
  p.fill(box(-w / 2 + (w * share) / 2, 0, w * share, h), mix(KIND[no][0], PAL.white, 0.45)); p.fill(box(w / 2 - (w * (1 - share)) / 2, 0, w * (1 - share), h), mix(KIND[no][1], PAL.white, 0.45));
  count = cols * rows; const first = Math.round(share * count); let n = 0; for (let c = 0; c < cols; c++) for (let r = rows - 1; r >= 0 && n < count; r--, n++) stampIn(p, a[n < first ? 0 : 1], -w / 2 + (c + 0.5) * dx + (noise(c * 3.1, r * 1.7) - 0.5) * dx * 0.3, -h / 2 + (r + 0.5) * dy + (noise(r * 2.3, c * 1.9) - 0.5) * dy * 0.3, z);
  return p;
}

// ───────── Getting a picture ─────────

const made = new Set<string>();
/** The name to use as `image`: the drawn file when there is one, else painted now (once) under a name of its own. */
export function pic(ctx: Ctx, name: string): string { if (PICTURES[name]) return name; const id = 'art.' + name; if (!made.has(id)) { live(ctx, id, MAKE[name]()); made.add(id); } return id; }
/** A picture that changes: painted again under the same name. */
export function live(ctx: Ctx, id: string, p: Pic): string { paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); return id; }
