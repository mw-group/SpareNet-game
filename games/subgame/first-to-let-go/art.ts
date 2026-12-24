// Every picture of the game: one name, one function. A file listed in FILES wins over the drawing of the same name,
// so finished pictures go into assets/ and into FILES, and nothing else has to change.
// Style: a loud old comic. Flat pink, mint, lemon and tomato, thick dark blue lines, printed dots in the shade.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { blob, bow, circ, flat, INK, ink, line, type Pen, poly, slab, TAU } from './pop';

/** Finished pictures: name to file. */
export const FILES: Record<string, string> = {};
export { INK };
export const CREAM = '#fffbe8', PINK = '#ff8fb0', MINT = '#6fd3bd', LEMON = '#ffd52e', RED = '#ee3f34', SKY = '#4aa8f0', GRAPE = '#8a5bd1', LEAF = '#4fb457';
/** One colour for each of six people at the table. */
export const TEAM = [RED, SKY, LEMON, LEAF, GRAPE, '#ff8a2b'];
declare const document: { createElement(tag: 'canvas'): { width: number; height: number; getContext(kind: '2d', o?: unknown): Pen & { getImageData(x: number, y: number, w: number, h: number): { data: Uint8ClampedArray } } } };
type Draw = (c: Pen, w: number, h: number) => void;
export interface Picture { w: number; h: number; draw: Draw; scale?: number }
export const PICTURES: Record<string, Picture> = {};
const add = (name: string, w: number, h: number, draw: Draw, scale?: number): void => { PICTURES[name] = { w, h, draw, scale }; };
const DARK: Record<string, string> = { [PINK]: '#e8668f', [MINT]: '#41ad98', [LEMON]: '#f0a81e', [RED]: '#b82440', [SKY]: '#2878c8', [GRAPE]: '#5f38a4', [LEAF]: '#2d8648', [CREAM]: '#e9d9b4', '#ff8a2b': '#d65a14', '#ffffff': '#c9d4ee' };
const shade = (color: string): string => DARK[color] ?? '#00000030';

// ───────── The kitchen ─────────

const room = (k: number): Draw => (c, w, h) => {
  const wall = [PINK, '#ffb84d', '#8f7fe0'][k], low = ['#ffb3c8', '#ffd488', '#b0a4ee'][k]; c.fillStyle = wall; c.fillRect(0, 0, w, h);
  // A field of printed dots thickens towards the corners.
  c.fillStyle = shade(wall) === '#00000030' ? ['', '#f39a22', '#6d5cc9'][k] : shade(wall); for (let j = 0; j < 34; j++) for (let i = 0; i < 84; i++) { const x = (i + (j % 2) / 2) * 16, y = j * 14, d = Math.abs(x - w / 2) / (w / 2) + (1 - y / 420) * 0.35 - 0.62; if (d > 0) { c.beginPath(); c.arc(x, y, Math.min(6.4, d * 9), 0, TAU); c.closePath(); c.fill(); } }
  // Tiles above the table.
  for (let j = 0; j < 3; j++) for (let i = -1; i < 17; i++) ink(c, slab(i * 84 + (j % 2) * 42, 268 + j * 58, 84, 58, 4), (i * 7 + j * 5) % 9 === 0 ? CREAM : low, { w: 3 });
  // The window: always night outside, somebody ought to be asleep.
  ink(c, slab(78, 96, 210, 158, 10), CREAM, { w: 6 }); ink(c, slab(92, 110, 182, 130, 4), ['#2c3a8c', '#4553b0', '#232a66'][k], { w: 4 }); flat(c, circ(228, 150, 20), LEMON); flat(c, circ(219, 144, 17), ['#2c3a8c', '#4553b0', '#232a66'][k]); for (const [x, y] of [[118, 134], [150, 200], [178, 140], [250, 210], [206, 190]]) flat(c, circ(x, y, 3), CREAM); line(c, 5, INK, 183, 110, 183, 240); ink(c, slab(70, 246, 226, 16, 6), CREAM, { w: 5 }); ink(c, blob(96, 246, 92, 206, 118, 214, 128, 190, 142, 214, 164, 208, 158, 246), LEAF, { w: 4 }); ink(c, slab(104, 226, 46, 24, 4), RED, { w: 4 });
  // Shelf with jars, a clock, a lamp.
  ink(c, slab(960, 206, 250, 16, 6), CREAM, { w: 5 }); for (const [x, hh, col] of [[982, 56, MINT], [1034, 40, LEMON], [1078, 66, RED], [1134, 48, SKY]] as const) { ink(c, slab(x, 206 - hh, 40, hh, 8), col, { w: 4, dots: shade(col) }); ink(c, slab(x + 4, 198 - hh, 32, 11, 4), CREAM, { w: 4 }); }
  // Table: a big sheet of oilcloth.
  ink(c, poly(-10, 420, w + 10, 420, w + 10, h + 10, -10, h + 10), [MINT, '#57b9f2', '#ff9a6b'][k], { w: 7 }); c.fillStyle = ['#58c0a9', '#3c9fdd', '#f07c49'][k]; for (let i = -8; i < 20; i++) { poly(640 + (i * 90 - 540) * 0.9, 424, 640 + (i * 90 - 495) * 0.9, 424, 640 + (i * 90 - 495) * 1.55, h, 640 + (i * 90 - 540) * 1.55, h).path(c); c.fill(); }
  c.fillStyle = CREAM; c.fillRect(0, 420, w, 13); line(c, 5, INK, 0, 420, w, 420); line(c, 5, INK, 0, 434, w, 434);
};

// ───────── People ─────────

type Face = 'calm' | 'tell' | 'sigh' | 'glad';
interface Look { skin: string; hair: string; top: string; do: (c: Pen, part: 'back' | 'front', o: Look) => void; more?: (c: Pen, f: Face) => void; wide?: number; tell?: 'up' | 'shut' | 'sweat' | 'side' | 'sniff' }
const bun = (c: Pen, part: string, o: Look, two = false): void => { if (part === 'back') { for (const x of two ? [62, 158] : [110]) ink(c, circ(x, two ? 52 : 28, 24), o.hair, { dots: '#00000033' }); ink(c, blob(46, 60, 110, 18, 174, 60, 180, 140, 110, 150, 40, 140), o.hair); } else ink(c, blob(52, 96, 60, 44, 110, 34, 160, 44, 168, 96, 140, 72, 96, 76), o.hair); };
const LOOKS: Record<string, Look> = {
  tim: { skin: '#ffd9b0', hair: '#c9742c', top: SKY, wide: 0.86, tell: 'sweat', do: (c, p, o) => { if (p === 'front') ink(c, blob(54, 92, 52, 50, 92, 42, 104, 26, 122, 40, 168, 48, 166, 94, 146, 74, 74, 74), o.hair); }, more: (c) => { ink(c, circ(86, 112, 17), '#ffffff55', { w: 4 }); ink(c, circ(134, 112, 17), '#ffffff55', { w: 4 }); line(c, 4, INK, 103, 110, 117, 110); } },
  bro: { skin: '#ffd9b0', hair: '#c9742c', top: LEAF, wide: 0.78, tell: 'sweat', do: (c, p, o) => { if (p === 'back') ink(c, slab(56, 44, 108, 40, 18), o.top); else { ink(c, blob(50, 88, 56, 36, 110, 24, 164, 36, 170, 88), LEMON, { dots: shade(LEMON) }); ink(c, slab(44, 76, 132, 16, 8), RED); } } },
  zhou: { skin: '#f6bd8d', hair: '#6b7184', top: '#ff8a2b', wide: 1.08, tell: 'side', do: (c, p, o) => { if (p === 'back') { ink(c, circ(50, 104, 15), o.hair); ink(c, circ(170, 104, 15), o.hair); } }, more: (c, f) => { ink(c, blob(68, 140, 92, 126, 110, 134, 128, 126, 152, 140, 134, 154, 110, 144, 86, 154), '#6b7184', { w: 4 }); if (f === 'tell') { ink(c, slab(140, 138, 46, 60, 18), '#f6bd8d'); line(c, 4, INK, 142, 152, 156, 152); line(c, 4, INK, 142, 166, 156, 166); } } },
  min: { skin: '#e9a877', hair: '#2b2340', top: GRAPE, tell: 'up', do: (c, p, o) => { if (p === 'back') ink(c, blob(40, 70, 60, 26, 110, 18, 160, 26, 180, 70, 182, 190, 150, 196, 70, 196, 38, 190), o.hair, { dots: '#ffffff22' }); else ink(c, blob(50, 100, 54, 42, 110, 28, 166, 42, 170, 100, 150, 82, 128, 82, 124, 60, 90, 84, 70, 82), o.hair); } },
  yue: { skin: '#ffe0c0', hair: '#e24a6e', top: MINT, tell: 'sniff', do: (c, p, o) => { bun(c, p, o, true); } },
  qiao: { skin: '#f2b98c', hair: '#3a2a5c', top: RED, tell: 'side', do: (c, p, o) => { bun(c, p, o); }, more: (c, f) => { ink(c, circ(86, 112, 18, 14), '#ffffff66', { w: 4 }); ink(c, circ(134, 112, 18, 14), '#ffffff66', { w: 4 }); line(c, 4, INK, 104, 110, 116, 110); if (f === 'tell') fingers(c, '#f2b98c'); } },
  sis: { skin: '#f2b98c', hair: '#3a2a5c', top: LEMON, wide: 0.92, tell: 'side', do: (c, p, o) => { if (p === 'back') { ink(c, blob(168, 40, 214, 60, 206, 130, 178, 150, 170, 80), o.hair); ink(c, blob(46, 60, 110, 18, 174, 60, 176, 130, 110, 140, 44, 130), o.hair); } else ink(c, blob(52, 96, 60, 44, 110, 34, 160, 44, 168, 96, 134, 60, 110, 78), o.hair); }, more: (c, f) => { if (f === 'tell') fingers(c, '#f2b98c'); } },
  stone: { skin: '#cfa887', hair: '#4a4f66', top: '#7d879c', wide: 1.2, do: (c, p, o) => { if (p === 'front') { ink(c, blob(46, 84, 48, 40, 110, 32, 172, 40, 174, 84), o.hair); } }, more: (c) => { line(c, 9, '#4a4f66', 66, 94, 100, 96); line(c, 9, '#4a4f66', 120, 96, 154, 94); } },
  lord: { skin: '#f9cfa6', hair: '#f2f0ff', top: '#3b3f7c', wide: 1.05, tell: 'side', do: (c, p, o) => { if (p === 'back') { ink(c, circ(48, 96, 20), o.hair); ink(c, circ(172, 96, 20), o.hair); } else { ink(c, slab(66, -6, 88, 66, 8), '#3b3f7c', { dots: '#5f66b0' }); ink(c, slab(46, 52, 128, 15, 7), '#3b3f7c'); ink(c, slab(66, 40, 88, 13, 2), RED, { w: 4 }); } }, more: (c) => { ink(c, circ(136, 112, 19), '#ffffff66', { w: 5 }); bow(c, 3, INK, 154, 118, 176, 150, 166, 196); ink(c, blob(76, 142, 110, 130, 144, 142, 138, 164, 110, 152, 82, 164), '#f2f0ff', { w: 4 }); } },
  p0: { skin: '#ffd9b0', hair: '#7a3a24', top: RED, do: (c, p, o) => { if (p === 'back') ink(c, blob(150, 40, 206, 20, 214, 70, 180, 96), o.hair); else ink(c, blob(52, 98, 50, 42, 110, 24, 168, 40, 170, 98, 150, 66, 70, 74), o.hair); } },
  p1: { skin: '#d99868', hair: '#231c36', top: SKY, do: (c, p, o) => { if (p === 'back') for (const [x, y] of [[56, 60], [82, 36], [110, 28], [138, 36], [164, 60], [46, 90], [174, 90]]) ink(c, circ(x, y, 24), o.hair); else for (const [x, y] of [[70, 66], [96, 54], [124, 54], [150, 66]]) flat(c, circ(x, y, 17), o.hair); } },
  p2: { skin: '#ffe0c0', hair: '#f5b52a', top: LEMON, do: (c, p, o) => { if (p === 'back') { for (const s of [-1, 1]) ink(c, blob(110 + s * 60, 70, 110 + s * 100, 90, 110 + s * 92, 170, 110 + s * 70, 176, 110 + s * 58, 110), o.hair); } else ink(c, blob(50, 94, 56, 38, 110, 28, 164, 38, 170, 94, 124, 62, 104, 62), o.hair); } },
  p3: { skin: '#f0b488', hair: '#3b2a28', top: LEAF, do: (c, p, o) => { if (p === 'front') { ink(c, blob(54, 74, 60, 24, 110, 10, 160, 24, 166, 74), LEAF, { dots: shade(LEAF) }); ink(c, blob(120, 62, 190, 62, 214, 80, 160, 86, 110, 80), LEAF); } else ink(c, circ(110, 84, 64, 50), o.hair); } },
  p4: { skin: '#8d5a3c', hair: '#1e1a2e', top: GRAPE, do: (c, p, o) => { if (p === 'back') ink(c, circ(110, 20, 30), o.hair); else { ink(c, blob(54, 84, 60, 40, 110, 32, 160, 40, 166, 84), o.hair); ink(c, slab(50, 64, 120, 14, 7), '#ff8a2b', { w: 4 }); } } },
  p5: { skin: '#ffd2a6', hair: '#d8d3ea', top: '#ff8a2b', do: (c, p, o) => { if (p === 'front') ink(c, blob(54, 96, 40, 60, 70, 48, 72, 22, 104, 40, 122, 14, 138, 42, 170, 30, 168, 62, 178, 96, 150, 74, 74, 76), o.hair); } },
};
export const FOLK = Object.keys(LOOKS);
const fingers = (c: Pen, skin: string): void => { ink(c, slab(150, 160, 44, 44, 16), skin); for (let i = 0; i < 3; i++) ink(c, slab(150 + i * 15, 128 - (i === 1 ? 8 : 0), 14, 46, 7), skin, { w: 4 }); };
/** Head and shoulders, 220 x 260; the table hides the rest. */
const person = (n: string, f: Face): Draw => (c) => {
  const o = LOOKS[n], k = o.wide ?? 1; c.save(); c.translate(110, 0); c.scale(k, 1); c.translate(-110, 0); c.translate(0, 26);
  o.do(c, 'back', o); ink(c, blob(20, 250, 26, 176, 82, 164, 110, 170, 138, 164, 194, 176, 200, 250), o.top, { dots: shade(o.top), from: 0.6 }); ink(c, slab(94, 140, 32, 38, 12), o.skin); ink(c, circ(110, 104, 60, 58), o.skin, { dots: '#f0836a55', from: 0.66 }); if (n !== 'zhou' && n !== 'lord') { ink(c, circ(50, 110, 11, 13), o.skin, { w: 4 }); ink(c, circ(170, 110, 11, 13), o.skin, { w: 4 }); }
  flat(c, circ(76, 130, 10, 7), '#ff7d8a88'); flat(c, circ(144, 130, 10, 7), '#ff7d8a88');
  const t = f === 'tell' ? o.tell : undefined, eye = (x: number): void => {
    if (f === 'glad' || t === 'sniff') bow(c, 5, INK, x - 11, 114, x, 100, x + 11, 114); else if (f === 'sigh') { line(c, 5, INK, x - 11, 110, x + 11, 114); } else if (n === 'stone') line(c, 6, INK, x - 10, 112, x + 10, 112);
    else { flat(c, circ(x, 110, 12, 14), '#ffffff'); circ(x, 110, 12, 14).path(c); c.strokeStyle = INK; c.lineWidth = 4; c.stroke(); flat(c, circ(x + (t === 'side' ? 5 : 2), 110 + (t === 'up' ? -8 : t === 'sweat' ? 0 : 2), t === 'sweat' ? 3.6 : 6), INK); }
  }; eye(86); eye(134);
  if (n !== 'stone') for (const s of [-1, 1]) { const x = 110 + s * 24, d = f === 'sigh' || t === 'sweat' ? -6 : f === 'glad' ? 4 : 0; line(c, 5, INK, x - s * 9, 88 + d * -0.2 - (d < 0 ? 5 : 0), x + s * 10, 88 - (d < 0 ? -3 : d)); }
  bow(c, 4, INK, 108, 118, 116, 126, 107, 127);
  if (n !== 'zhou' && n !== 'lord') { if (f === 'glad') { ink(c, blob(88, 136, 110, 140, 132, 136, 126, 158, 94, 158), '#8c1f3c', { w: 4 }); } else if (f === 'sigh') { ink(c, circ(110, 144, 7, 9), '#8c1f3c', { w: 4 }); } else if (t === 'sweat') { c.beginPath(); c.moveTo(92, 145); for (let i = 1; i < 7; i++) c.lineTo(92 + i * 6, 145 + (i % 2 ? -5 : 5)); c.strokeStyle = INK; c.lineWidth = 4; c.stroke(); } else if (n === 'stone') line(c, 5, INK, 92, 146, 128, 146); else if (t === 'up') ink(c, circ(118, 146, 6), INK, { w: 0 }); else bow(c, 4.5, INK, 94, 142, 110, t === 'sniff' ? 160 : 150, 126, 142); }
  o.do(c, 'front', o); o.more?.(c, f); if (t === 'sweat') for (const [x, y] of [[180, 70], [40, 66], [190, 104]]) ink(c, blob(x, y - 16, x + 10, y + 8, x, y + 14, x - 10, y + 8), '#8fe0ff', { w: 4 }); if (f === 'sigh') { bow(c, 4, CREAM, 134, 152, 156, 146, 160, 162); ink(c, circ(174, 160, 13, 10), CREAM, { w: 4 }); }
  c.restore();
};
/** An arm that comes over the edge of the table and presses down. */
const arm = (n: string): Draw => (c) => { const o = LOOKS[n]; ink(c, poly(24, 0, 76, 0, 74, 62, 26, 62), o.top, { dots: shade(o.top), from: 0.4 }); ink(c, slab(20, 52, 60, 18, 8), CREAM); ink(c, blob(26, 70, 74, 70, 88, 112, 78, 138, 22, 138, 12, 112), o.skin); for (let i = 0; i < 4; i++) ink(c, slab(15 + i * 18, 112, 17, 32, 9), o.skin, { w: 4 }); };
/** The own arm of somebody who plays alone: big, from below. */
const mine: Draw = (c) => { ink(c, poly(58, 320, 74, 178, 186, 178, 206, 320), RED, { w: 7, dots: shade(RED), from: 0.45 }); ink(c, slab(62, 158, 136, 34, 12), CREAM, { w: 6 }); ink(c, blob(74, 170, 58, 96, 70, 66, 130, 54, 190, 66, 204, 96, 186, 170), '#ffd9b0', { w: 6, dots: '#f0836a55' }); for (let i = 0; i < 4; i++) { ink(c, slab(62 + i * 34, [30, 12, 14, 34][i], 34, 86, 17), '#ffd9b0', { w: 6 }); ink(c, slab(70 + i * 34, [36, 18, 20, 40][i], 18, 18, 8), '#ffc2b0', { w: 3 }); } ink(c, blob(60, 132, 24, 116, 14, 84, 36, 74, 62, 96, 82, 120), '#ffd9b0', { w: 6 }); };
const pad = (color: string, on: boolean): Draw => (c) => { ink(c, circ(75, 52, 68, 30), INK, { w: 0 }); if (!on) { ink(c, slab(17, 24, 116, 30, 4), shade(color), { w: 0 }); } ink(c, circ(75, on ? 44 : 34, 60, 25), color, { light: '#ffffff99' }); };

// ───────── The jar ─────────

const JW = 310, JH = 360;
const jarShape = (d = 0) => blob(58 + d, 50, 60 + d, 44 + d, 250 - d, 44 + d, 252 - d, 50, 262 - d, 80, 300 - d, 96, 298 - d, 200, 300 - d, 330 - d, 262 - d, 346 - d, 155, 348 - d, 48 + d, 346 - d, 10 + d, 330 - d, 12 + d, 200, 10 + d, 96, 48 + d, 80);
const jarBack: Draw = (c) => { flat(c, circ(155, 342, 146, 14), '#1d215044'); flat(c, jarShape(), '#dff6ffcc'); flat(c, circ(155, 330, 126, 16), '#a9dff288'); };
const jarFront: Draw = (c) => { const s = jarShape(); s.path(c); c.strokeStyle = INK; c.lineWidth = 8; c.stroke(); c.save(); s.path(c); c.clip(); c.globalAlpha = 0.65; bow(c, 13, '#ffffff', 40, 126, 28, 200, 40, 280); bow(c, 13, '#ffffff', 42, 306, 44, 316, 56, 322); bow(c, 7, '#ffffff', 270, 130, 282, 200, 270, 270); c.restore(); ink(c, slab(50, 20, 210, 34, 14), '#c9efff', { w: 7 }); line(c, 5, '#ffffff', 72, 34, 150, 34); };
const CANDY = [RED, LEMON, SKY, LEAF, '#ff8a2b'];
const candy = (k: number): Draw => (c) => { const col = CANDY[k]; ink(c, poly(22, 27, 2, 10, 4, 44), col, { w: 4 }); ink(c, poly(58, 27, 78, 10, 76, 44), col, { w: 4 }); ink(c, circ(40, 27, 22, 20), col, { w: 4, dots: shade(col), from: 0.5 }); c.save(); circ(40, 27, 20, 18).path(c); c.clip(); for (const x of [30, 48]) bow(c, 6, CREAM, x - 6, 4, x + 12, 27, x - 6, 50); c.restore(); flat(c, circ(32, 17, 6, 4, -0.5), '#ffffffcc'); };

// ───────── Chores ─────────

const ICON: Record<string, Draw> = {
  fish: (c) => { ink(c, blob(20, 30, 60, 22, 100, 30, 112, 66, 90, 98, 30, 98, 8, 66), '#bfeaff'); flat(c, blob(14, 56, 60, 48, 106, 56, 108, 70, 88, 94, 32, 94, 12, 70), SKY); ink(c, blob(38, 72, 58, 56, 78, 72, 58, 86), '#ff8a2b', { w: 4 }); ink(c, poly(42, 72, 24, 60, 26, 84), '#ff8a2b', { w: 4 }); flat(c, circ(67, 69, 3.5), INK); ink(c, slab(24, 18, 72, 13, 6), CREAM, { w: 4 }); },
  plant: (c) => { ink(c, poly(34, 44, 86, 44, 80, 96, 40, 96), MINT, { dots: shade(MINT) }); line(c, 12, INK, 84, 62, 112, 34); line(c, 5, MINT, 84, 62, 111, 35); ink(c, poly(102, 24, 118, 40, 108, 46, 96, 32), MINT, { w: 4 }); bow(c, 13, INK, 36, 50, 2, 62, 38, 88); bow(c, 5, MINT, 36, 50, 2, 62, 38, 88); ink(c, slab(42, 26, 36, 18, 5), MINT, { w: 4 }); for (const [x, y] of [[110, 60], [100, 74], [114, 82]]) ink(c, blob(x, y - 9, x + 6, y + 4, x, y + 8, x - 6, y + 4), SKY, { w: 3 }); },
  parcel: (c) => { ink(c, poly(12, 38, 60, 22, 108, 38, 60, 56), '#e8b06a'); ink(c, poly(12, 38, 60, 56, 60, 104, 12, 84), '#d29048'); ink(c, poly(108, 38, 60, 56, 60, 104, 108, 84), '#b8743a', { dots: '#00000022' }); ink(c, poly(36, 30, 84, 47, 84, 62, 36, 45), RED, { w: 3 }); },
  bed: (c) => { ink(c, slab(10, 70, 100, 30, 14), SKY, { dots: shade(SKY) }); ink(c, slab(14, 46, 94, 30, 14), PINK, { dots: shade(PINK) }); ink(c, slab(10, 20, 100, 32, 15), LEMON, { dots: shade(LEMON) }); for (const x of [36, 60, 84]) line(c, 4, CREAM, x, 30, x - 5, 42); },
  trash: (c) => { ink(c, blob(18, 60, 34, 42, 54, 38, 66, 38, 86, 42, 102, 60, 106, 102, 60, 106, 14, 102), '#4a4f8a', { dots: '#2c3064', light: '#8a90d0' }); ink(c, blob(40, 34, 38, 8, 58, 24, 78, 6, 82, 34, 60, 42), '#4a4f8a'); line(c, 6, RED, 44, 40, 78, 40); bow(c, 4, LEAF, 96, 20, 104, 12, 98, 4); bow(c, 4, LEAF, 108, 26, 116, 18, 110, 10); },
  shoes: (c) => { for (const [x, y, k] of [[0, 0, SKY], [14, 24, RED]] as const) { ink(c, blob(10 + x, 34 + y, 30 + x, 22 + y, 46 + x, 40 + y, 92 + x, 48 + y, 100 + x, 72 + y, 10 + x, 74 + y), k, { dots: shade(k) }); ink(c, slab(8 + x, 64 + y, 92, 13, 6), CREAM, { w: 4 }); for (let i = 0; i < 3; i++) line(c, 4, CREAM, 46 + x + i * 11, 36 + y + i * 3, 42 + x + i * 11, 48 + y + i * 3); } },
  mop: (c) => { line(c, 13, INK, 92, 6, 48, 70); line(c, 6, LEMON, 92, 6, 48, 70); ink(c, slab(26, 62, 44, 14, 6), RED); for (let i = 0; i < 6; i++) ink(c, blob(20 + i * 10, 78, 32 + i * 10, 76, 30 + i * 11, 106, 10 + i * 11, 104), CREAM, { w: 3.5 }); ink(c, circ(94, 98, 16, 6), SKY, { w: 4 }); },
  window: (c) => { ink(c, slab(12, 12, 96, 92, 8), CREAM); for (const [x, y] of [[20, 20], [63, 20], [20, 61], [63, 61]]) ink(c, slab(x, y, 37, 35, 3), SKY, { w: 4 }); line(c, 5, '#ffffff', 26, 44, 42, 26); line(c, 5, '#ffffff', 70, 84, 88, 68); ink(c, blob(66, 58, 104, 66, 112, 100, 78, 108, 58, 86), LEMON, { w: 4, dots: shade(LEMON) }); },
  drain: (c) => { line(c, 32, INK, 26, 14, 26, 70, 78, 70, 78, 104); line(c, 21, '#a9b4d0', 26, 14, 26, 70, 78, 70, 78, 104); ink(c, slab(10, 34, 32, 14, 4), RED, { w: 4 }); ink(c, slab(62, 86, 32, 13, 4), RED, { w: 4 }); ink(c, blob(72, 24, 92, 8, 114, 22, 108, 44, 86, 46), LEAF, { w: 4 }); flat(c, circ(88, 26, 3), INK); flat(c, circ(100, 24, 3), INK); bow(c, 3, INK, 86, 36, 94, 42, 102, 34); },
  curtain: (c) => { line(c, 12, INK, 6, 16, 114, 16); line(c, 5, LEMON, 6, 16, 114, 16); for (const s of [0, 1]) { const x = (v: number): number => (s ? 120 - v : v); ink(c, blob(x(12), 20, x(56), 20, x(54), 60, x(30), 76, x(26), 104, x(8), 104), PINK, { dots: shade(PINK) }); line(c, 4, INK, x(26), 26, x(22), 60); line(c, 4, INK, x(40), 26, x(34), 56); } ink(c, circ(60, 88, 9), '#bfeaff', { w: 3 }); ink(c, circ(74, 98, 6), '#bfeaff', { w: 3 }); },
  pan: (c) => { line(c, 17, INK, 82, 62, 114, 30); line(c, 8, '#7a4a34', 82, 62, 114, 30); ink(c, circ(50, 70, 46, 34), '#4a4f66', { dots: '#2c3048' }); ink(c, circ(50, 66, 36, 24), '#c98a2e', { w: 4, dots: '#8a5a1c' }); for (const [x, y, r] of [[38, 62, 6], [58, 72, 8], [64, 58, 4]]) ink(c, circ(x, y, r), LEMON, { w: 3 }); for (const x of [30, 54]) bow(c, 5, CREAM, x, 36, x + 12, 24, x, 10); },
  cat: (c) => { ink(c, blob(18, 104, 14, 60, 60, 44, 106, 60, 102, 104), '#ff8a2b', { dots: shade('#ff8a2b') }); ink(c, poly(26, 44, 24, 8, 52, 26), '#ff8a2b'); ink(c, poly(94, 44, 96, 8, 68, 26), '#ff8a2b'); ink(c, circ(60, 50, 40, 32), '#ff8a2b'); for (const x of [44, 76]) { ink(c, circ(x, 46, 9), LEMON, { w: 3.5 }); line(c, 4, INK, x, 40, x, 52); } line(c, 5, INK, 34, 32, 50, 38); line(c, 5, INK, 86, 32, 70, 38); ink(c, blob(44, 62, 60, 56, 76, 62, 70, 76, 50, 76), '#8c1f3c', { w: 3.5 }); for (const x of [52, 68]) ink(c, poly(x - 4, 62, x + 4, 62, x, 70), CREAM, { w: 2 }); ink(c, slab(80, 82, 36, 16, 8), CREAM, { w: 4 }); flat(c, slab(98, 85, 15, 10, 5), RED); },
};

// ───────── Paper, buttons, small things ─────────

const button = (color: string, on: boolean): Draw => (c, w, h) => { ink(c, slab(8, 14, w - 16, h - 20, 22), shade(color), { w: 6 }); ink(c, slab(8, 6, w - 16, h - 24, 22), color, { w: 6, dots: shade(color), from: 0.68 }); line(c, 6, '#ffffffaa', 30, 20, w * 0.42, 20); if (on) { slab(4, 2, w - 8, h - 6, 25).path(c); c.strokeStyle = '#ffffff'; c.lineWidth = 5; c.stroke(); } };
const paper = (color: string, pin = false): Draw => (c, w, h) => { flat(c, slab(10, 14, w - 14, h - 16, 14), '#1d215055'); ink(c, slab(6, 6, w - 16, h - 18, 14), color, { w: 5 }); if (pin) { ink(c, circ(w / 2, 10, 8), RED, { w: 3.5, light: '#ffffffaa' }); } };
const plate: Draw = (c, w, h) => { flat(c, slab(2, 2, w - 4, h - 4, 18), '#1d2150ee'); };
const bubble: Draw = (c, w, h) => { ink(c, slab(6, 6, w - 12, h - 30, 24), '#ffffff', { w: 5 }); flat(c, poly(w / 2 - 14, h - 28, w / 2 + 14, h - 28, w / 2, h - 4), '#ffffff'); line(c, 5, INK, w / 2 - 14, h - 25, w / 2, h - 5, w / 2 + 14, h - 25); };
const spoon = (off: boolean): Draw => (c) => { const k = off ? '#c9b7d8' : LEMON; ink(c, slab(24, 46, 13, 66, 6), k, { w: 4, dots: off ? undefined : shade(LEMON) }); ink(c, circ(30, 28, 20, 25), k, { w: 4, dots: off ? undefined : shade(LEMON), light: off ? undefined : '#ffffffcc' }); };
const house = (k: number): Draw => (c) => { const wall = [PINK, SKY, LEMON, '#c6cbe0', MINT, '#ff8a2b', GRAPE, LEAF, '#4553b0', RED][k], roof = [MINT, RED, '#ff8a2b', INK, LEMON, '#8c1f3c', PINK, SKY, LEMON, '#3b3f7c'][k], tall = [0, 8, 0, 14, 22, 4, 10, 34, 26, 40][k]; ink(c, slab(26, 66 - tall, 108, 84 + tall, 4), wall, { dots: shade(wall) }); if (k % 3 === 0) ink(c, poly(12, 70 - tall, 80, 20 - tall / 3, 148, 70 - tall), roof, { dots: '#00000022' }); else if (k % 3 === 1) ink(c, poly(20, 70 - tall, 40, 36 - tall / 2, 120, 36 - tall / 2, 140, 70 - tall), roof, { dots: '#00000022' }); else ink(c, slab(16, 52 - tall, 128, 22, 6), roof); for (let j = 0; j < (tall > 20 ? 3 : 2); j++) for (const x of [42, 92]) ink(c, slab(x, 82 - tall + j * 32, 26, 20, 3), (j + x + k) % 3 ? '#fff3a8' : '#2c3a8c', { w: 3.5 }); ink(c, slab(68, 118, 26, 32, 5), roof, { w: 4 }); };
const cover: Draw = (c, w, h) => {
  room(0)(c, w, h); const put = (d: Draw, x: number, y: number, k: number, pw = 0, ph = 0): void => { c.save(); c.translate(x, y); c.scale(k, k); d(c, pw, ph); c.restore(); };
  put(person('zhou', 'tell'), 40, 170, 1.15); put(person('tim', 'tell'), 262, 190, 1.05); put(person('qiao', 'calm'), 800, 176, 1.12); put(person('stone', 'calm'), 1016, 160, 1.15);
  ink(c, poly(-10, 440, w + 10, 440, w + 10, h + 10, -10, h + 10), MINT, { w: 7 }); c.fillStyle = '#58c0a9'; for (let i = -8; i < 20; i++) { poly(640 + (i * 90 - 540) * 0.9, 440, 640 + (i * 90 - 495) * 0.9, 440, 640 + (i * 90 - 495) * 1.55, h, 640 + (i * 90 - 540) * 1.55, h).path(c); c.fill(); }
  for (const [n, x] of [['zhou', 110], ['tim', 322], ['qiao', 870], ['stone', 1090]] as const) { put(pad(TEAM[x % 5], true), x - 28, 512, 1); put(arm(n), x, 420, 1); }
  put(jarBack, 446, 200, 1.25); let i = 0; for (const [row, n] of [[0, 4], [1, 4], [2, 4], [3, 4], [4, 3]]) for (let q = 0; q < n; q++) put(candy(i++ % 5), 484 + q * 72 + (row % 2) * 22 - 4, 560 - row * 52, 1.05); put(jarFront, 446, 200, 1.25); put(mine, 512, 506, 0.95);
};

for (let k = 0; k < 3; k++) add('room' + k, 1280, 720, room(k), 1.5);
for (const n of FOLK) { for (const f of ['calm', 'tell', 'sigh', 'glad'] as const) if (f !== 'tell' || LOOKS[n].tell) add(f === 'calm' ? n : `${n}_${f}`, 220, 260, person(n, f), 1.7); add('arm_' + n, 100, 150, arm(n)); }
add('mine', 260, 320, mine); TEAM.forEach((k, i) => { add('pad' + i, 150, 84, pad(k, false)); add(`pad${i}_on`, 150, 84, pad(k, true)); }); add('jar_back', JW, JH, jarBack); add('jar', JW, JH, jarFront); for (let k = 0; k < 5; k++) add('candy' + k, 80, 54, candy(k));
for (const [k, d] of Object.entries(ICON)) add('do_' + k, 120, 110, d);
for (const [n, k] of [['main', RED], ['side', SKY], ['good', LEAF]]) { add('btn_' + n, 330, 108, button(k, false)); add(`btn_${n}_on`, 330, 108, button(k, true)); }
add('note', 108, 118, paper(CREAM, true)); add('note_now', 108, 118, paper(LEMON, true)); add('card', 460, 130, paper(CREAM)); add('sheet', 640, 470, paper(CREAM)); add('sheet_w', 1100, 160, paper(CREAM), 1.8); add('tile', 226, 200, paper(CREAM)); add('tile_off', 226, 200, paper('#c9a2c4')); add('tile_on', 246, 220, (c, w, h) => { slab(6, 6, w - 12, h - 12, 22).path(c); c.strokeStyle = RED; c.lineWidth = 9; c.stroke(); }); add('mini', 230, 74, paper(CREAM));
add('plate', 700, 62, plate); add('plate_s', 190, 62, plate); add('bubble', 460, 96, bubble); add('tag', 200, 150, paper(LEMON));
add('pip', 26, 30, (c) => { ink(c, circ(13, 15, 9), RED, { w: 3.5 }); }); add('sweat', 26, 34, (c) => { ink(c, blob(13, 0, 24, 22, 13, 32, 2, 22), SKY, { w: 3.5, light: '#ffffffcc' }); }); add('sweat_off', 26, 34, (c) => { ink(c, blob(13, 0, 24, 22, 13, 32, 2, 22), '#e9d9b4', { w: 3, line: '#c8b48a' }); });
add('spoon', 60, 116, spoon(false)); add('spoon_off', 60, 116, spoon(true)); add('proud', 80, 40, (c) => { ink(c, slab(4, 8, 32, 24, 9), INK); ink(c, slab(44, 8, 32, 24, 9), INK); line(c, 6, INK, 34, 14, 46, 14); line(c, 4, '#ffffff', 12, 22, 20, 14); line(c, 4, '#ffffff', 52, 22, 60, 14); });
add('pause', 60, 60, (c) => { ink(c, circ(30, 30, 25), LEMON, { w: 5 }); line(c, 7, INK, 23, 21, 23, 39); line(c, 7, INK, 37, 21, 37, 39); }); add('lock', 60, 70, (c) => { c.beginPath(); c.arc(30, 30, 15, Math.PI, TAU); c.strokeStyle = INK; c.lineWidth = 9; c.stroke(); ink(c, slab(8, 28, 44, 36, 8), LEMON, { dots: shade(LEMON) }); flat(c, circ(30, 45, 5), INK); }); add('hand', 100, 120, (c) => { ink(c, slab(36, 6, 25, 66, 12), CREAM); ink(c, blob(18, 60, 40, 52, 80, 54, 90, 76, 80, 104, 34, 104, 14, 80), CREAM); ink(c, slab(32, 98, 50, 18, 6), RED); });
add('crown', 110, 74, (c) => { ink(c, poly(8, 66, 4, 18, 32, 40, 55, 6, 78, 40, 106, 18, 102, 66), LEMON, { dots: shade(LEMON) }); for (const x of [30, 55, 80]) ink(c, circ(x, 54, 5), RED, { w: 3 }); });
add('icon_apron', 110, 110, (c) => { bow(c, 6, INK, 34, 34, 55, -8, 76, 34); ink(c, blob(32, 28, 78, 28, 76, 48, 100, 58, 94, 106, 16, 106, 10, 58, 34, 48), RED, { dots: shade(RED) }); ink(c, slab(36, 62, 38, 26, 8), CREAM, { w: 4 }); }); add('icon_book', 110, 110, (c) => { ink(c, slab(20, 12, 72, 88, 8), SKY, { dots: shade(SKY) }); ink(c, slab(32, 28, 48, 22, 4), CREAM, { w: 4 }); for (let i = 0; i < 5; i++) line(c, 6, INK, 14, 24 + i * 16, 28, 24 + i * 16); line(c, 9, INK, 98, 30, 76, 92); line(c, 4, LEMON, 98, 30, 78, 86); }); add('icon_cart', 110, 110, (c) => { line(c, 7, INK, 6, 14, 24, 18, 36, 76); ink(c, poly(26, 32, 102, 32, 92, 74, 36, 74), MINT, { dots: shade(MINT) }); ink(c, slab(44, 10, 40, 26, 5), '#e8b06a', { w: 4 }); for (const x of [46, 84]) ink(c, circ(x, 92, 11), CREAM, { w: 5 }); });
for (let k = 0; k < 10; k++) add('house' + k, 160, 156, house(k));
add('cover', 1280, 720, cover, 1); export { cover };

/** The pixels of a picture, before it goes to the engine. */
export function draw(name: string): { width: number; height: number; data: Uint8ClampedArray } { const p = PICTURES[name], k = p.scale ?? 2, e = document.createElement('canvas'), w = Math.ceil(p.w * k), h = Math.ceil(p.h * k); e.width = w; e.height = h; const c = e.getContext('2d', { willReadFrequently: true }); c.scale(w / p.w, h / p.h); p.draw(c, p.w, p.h); return { width: w, height: h, data: c.getImageData(0, 0, w, h).data }; }
const made = new Set<string>();
/** Makes sure these pictures exist. Files come from assets.images, the rest is drawn once and kept. */
export function ready(ctx: Ctx, names: string[]): void { for (const n of names) if (!FILES[n] && PICTURES[n] && !made.has(n)) { made.add(n); paint(ctx).write(n, draw(n), { width: PICTURES[n].w, height: PICTURES[n].h }); } }
