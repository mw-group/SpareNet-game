// Every picture of the game has a name and a function here. When a picture of the same name lies in assets/img, write its
// name into FILES: it is then shown instead of the painted one, and nothing else has to change.
//
// Everything is drawn in squares of four units of the screen: a sunny old house, coral walls, one yellow and one green car.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Brush, hash, mix } from './brush';
import type { Kind } from './lift';

/** Pictures that exist as files (assets/img/<name>.png). */
export const FILES: string[] = [];
export const PAL = { ink: '#2b1c3a', cream: '#fff3dc', coral: '#f28f79', rose: '#d9617a', honey: '#ffc93c', teal: '#22b8a6', sky: '#8fe0ea', wine: '#7a3357', grey: '#8d86a0', blue: '#3f6fd1' };
/** One colour for each floor: its plate and the plates of all who want to go there. */
export const FLOORS = ['#e23f4f', '#f0802f', '#d9a514', '#5fae34', '#1f9c78', '#2598c2', '#3f62cf', '#7a4fc4', '#c1459c', '#85553a'];
export const SQ = 4;
type Draw = (b: Brush) => void;
interface Picture { w: number; h: number; k?: number; draw: Draw }
export type Face = 'calm' | 'step' | 'glad' | 'cross';

// ───────── People: 16 squares wide, 20 high ─────────
interface Look { skin?: string; hair?: string; top: string; low: string; more?: (b: Brush, f: Face) => void; style?: 'short' | 'long' | 'bun' | 'bald' }
const SKIN = '#f7c59a', BLUSH = '#ee8f7a', DARK = '#3b2742';
const human = ({ skin = SKIN, hair = DARK, top, low, more, style = 'short' }: Look): ((f: Face) => Draw) => (f) => (b) => {
  const s = f === 'step' ? 1 : 0;
  b.rect(5, 16, 2, 3 - s, low); b.rect(9, 16, 2, 2 + s, low); b.rect(4, 18 - s, 3, 1, DARK); b.rect(9, 18, 3, 1, DARK);
  b.rect(4, 10, 8, 6, top); b.rect(4, 15, 8, 1, mix(top, PAL.ink, 0.3)); b.rect(11, 10, 1, 6, mix(top, PAL.ink, 0.2));
  if (f === 'glad') { b.rect(3, 7, 1, 4, top); b.rect(12, 7, 1, 4, top); b.set(3, 6, skin); b.set(12, 6, skin); } else { b.rect(3, 10, 1, 4, top); b.rect(12, 10, 1, 4, mix(top, PAL.ink, 0.2)); b.set(3, 14, skin); b.set(12, 14, skin); }
  b.rect(4, 3, 8, 7, skin); b.rect(3, 5, 10, 3, skin); b.rect(11, 4, 1, 6, mix(skin, '#c9785a', 0.45));
  if (style !== 'bald') { b.rect(4, 1, 8, 3, hair); b.rect(3, 2, 1, 4, hair); b.rect(12, 2, 1, 4, hair); b.set(4, 4, hair); b.rect(6, 1, 3, 1, mix(hair, '#ffffff', 0.25)); }
  if (style === 'long') { b.rect(2, 3, 2, 8, hair); b.rect(12, 3, 2, 8, hair); } if (style === 'bun') { b.rect(6, 0, 4, 2, hair); }
  if (f === 'glad') { for (const x of [5, 9]) { b.set(x, 6, DARK); b.set(x + 1, 5, DARK); if (x === 9) b.set(x + 1, 5, DARK); } b.rect(6, 8, 3, 1, '#c23a4a'); } else { b.rect(5, 5, 1, 2, DARK); b.rect(9, 5, 1, 2, DARK); if (f === 'cross') { b.rect(4, 4, 3, 1, DARK); b.rect(9, 4, 3, 1, DARK); b.rect(6, 8, 3, 1, DARK); } else b.set(7, 8, '#c25a5a'); }
  b.set(4, 7, BLUSH); b.set(10, 7, BLUSH); more?.(b, f); b.outline(PAL.ink);
};
const beast = (cat: boolean): ((f: Face) => Draw) => (f) => (b) => {
  const c = cat ? '#f0a24a' : '#b5764a', l = cat ? '#fff3dc' : '#e8c79c', s = f === 'step' ? 1 : 0; b.rect(3, 12, 8, 5, c); b.rect(4, 15, 6, 2, l); b.rect(3, 17, 2, 2 - s, c); b.rect(9, 17, 2, 1 + s, c); b.rect(6, 5, 8, 7, c); b.rect(8, 9, 6, 3, l);
  if (cat) { b.rows(6, 3, ['c.....c', 'cc...cc'], { c }); b.rect(1, 8, 2, 6, c); for (const x of [4, 6, 8]) b.rect(x, 12, 1, 2, '#c9702a'); } else { b.rect(5, 5, 2, 5, '#7a4a30'); b.rect(13, 5, 2, 5, '#7a4a30'); b.rect(1, f === 'glad' ? 8 : 11, 2, 3, c); b.rect(6, 12, 8, 1, PAL.rose); }
  if (f === 'glad') { b.set(8, 7, DARK); b.set(12, 7, DARK); b.rect(9, 10, 2, 1, '#e2596a'); } else { b.rect(8, 6, 1, 2, DARK); b.rect(12, 6, 1, 2, DARK); if (f === 'cross') { b.set(7, 5, DARK); b.set(13, 5, DARK); } } b.rect(10, 9, 1, 1, DARK); b.outline(PAL.ink);
};
const PEOPLE: Record<Kind, (f: Face) => Draw> = {
  student: human({ hair: '#4a3350', top: '#4f7fe0', low: '#2f3f7a', more: (b) => { b.rect(7, 10, 2, 4, PAL.cream); b.rect(2, 11, 2, 4, '#e8505b'); } }), lady: human({ hair: '#a04a34', style: 'long', top: '#f2b9c6', low: '#c25f86', more: (b) => { b.rect(4, 15, 8, 2, '#c25f86'); } }), man: human({ hair: '#5a4030', top: '#3f9e6a', low: '#5a5a78', more: (b) => { b.rect(7, 10, 2, 5, PAL.cream); b.rect(7, 11, 1, 3, PAL.rose); } }),
  baker: human({ top: '#fff8ea', low: '#b98a5a', more: (b) => { b.rect(2, 11, 12, 5, '#fff8ea'); b.rect(2, 15, 12, 1, '#d9c4a4'); b.rect(3, -0, 10, 3, '#ffffff'); b.rect(4, 3, 8, 1, '#d9c4a4'); b.rect(5, 7, 6, 1, '#7a4a30'); } }), grandpa: human({ hair: '#dcd6e6', style: 'bald', top: '#8a6aa8', low: '#5a4a6a', more: (b) => { b.rect(3, 4, 1, 3, '#dcd6e6'); b.rect(12, 4, 1, 3, '#dcd6e6'); b.rect(5, 8, 6, 3, '#f0ecf6'); b.rect(14, 9, 1, 10, '#a86a3a'); b.set(13, 9, '#a86a3a'); } }),
  piano: () => (b) => { b.w; }, milk: human({ hair: '#e0b050', top: '#7ac4e8', low: '#ffffff', more: (b) => { b.rect(4, 0, 8, 2, '#ffffff'); b.rect(4, 2, 9, 1, '#3f6fd1'); b.rect(0, 11, 3, 6, '#ffffff'); b.rect(0, 10, 3, 1, '#3f6fd1'); b.rect(13, 11, 3, 6, '#ffffff'); b.rect(13, 10, 3, 1, '#3f6fd1'); } }),
  balloon: human({ hair: '#e2596a', style: 'bun', top: '#ffd94a', low: '#e2596a', more: (b) => { b.line(13, 12, 14, 5, '#ffffff'); b.disc(13, 3, 2, '#e23f4f'); b.set(12, 2, '#ffffff'); b.disc(1, 4, 1, '#3f9ee0'); b.line(1, 6, 3, 12, '#ffffff'); } }), traveler: human({ hair: '#2f3a4a', top: '#c98a3a', low: '#4a4a5a', more: (b) => { b.rect(3, 1, 10, 2, '#7a5a3a'); b.rect(5, 0, 6, 1, '#7a5a3a'); b.rect(12, 11, 4, 7, '#8a3a4a'); b.rect(12, 13, 4, 1, '#f2c230'); b.rect(13, 10, 2, 1, DARK); } }),
  cat: beast(true), dog: beast(false), landlady: human({ hair: '#8a7ab0', style: 'bun', top: '#c2407a', low: '#7a2a5a', more: (b, f) => { b.rect(4, 14, 8, 3, '#c2407a'); for (let i = 0; i < 4; i++) b.set(4 + i * 2, 12, '#ffd94a'); if (f !== 'glad') { b.frame(4, 4, 4, 4, '#ffd94a'); b.frame(8, 4, 4, 4, '#ffd94a'); } b.rect(12, 13, 3, 4, '#ffc93c'); } }),
};
/** The teacher sits at the piano: twice as wide as the others. */
const piano = (f: Face): Draw => (b) => { b.rect(14, 5, 15, 13, '#3a2450'); b.rect(14, 5, 15, 2, '#5d3f7a'); b.rect(12, 11, 6, 2, '#ffffff'); for (let i = 0; i < 6; i += 2) b.set(12 + i, 11, DARK); b.rect(18, 9, 9, 7, '#4a3064'); b.rect(15, 18, 2, 1, '#ffc93c'); b.rect(26, 18, 2, 1, '#ffc93c'); b.rect(20, 1, 6, 4, '#ffffff'); b.set(22, 2, DARK); b.set(24, 3, DARK); human({ hair: '#2f2440', style: 'long', top: '#e8505b', low: '#a02f45', more: (q) => { q.rect(11, 10, 3, 1, '#e8505b'); q.set(14, 10, SKIN); } })(f)(b); };
export const KINDS = Object.keys(PEOPLE) as Kind[];
const FACES: Face[] = ['calm', 'step', 'glad', 'cross'];

// ───────── House ─────────
/** One storey, 180 wide: walls, windows with a view, wallpaper that changes from floor to floor. `h` in squares. */
const storey = (n: number, h: number): Draw => (b) => {
  const wall = ['#f6a58c', '#f2b98a', '#e99aa0', '#f0a07a', '#eeb0a0'][n % 5], dark = mix(wall, PAL.wine, 0.22), light = mix(wall, '#ffffff', 0.28), H = h - 5; b.rect(0, 0, 180, h, wall);
  for (let y = 2; y < H; y += 6) for (let x = (y / 2) % 2 ? 3 : 6; x < 180; x += 6) { b.set(x, y, light); if (n % 2) b.set(x, y + 1, light); }
  b.rect(0, H - 4, 180, 4, dark); b.rect(0, H - 5, 180, 1, light);
  const tall = Math.min(22, H - 9); for (const x of [8, 146]) { const y = Math.max(3, Math.floor(H * 0.32 - tall / 2)); b.rect(x + (x > 90 ? 6 : 0), y, 20, tall, PAL.cream); b.rect(x + (x > 90 ? 6 : 0) + 2, y + 2, 16, tall - 4, PAL.sky); b.rect(x + (x > 90 ? 6 : 0) + 2, y + tall - 6, 16, 4, '#6fc7a0'); b.rect(x + (x > 90 ? 6 : 0) + 9, y + 2, 2, tall - 4, PAL.cream); b.rect(x + (x > 90 ? 6 : 0) + 4, y + 4, 3, 1, '#ffffff'); b.rect(x + (x > 90 ? 6 : 0) - 1, y + tall, 22, 1, dark); }
  // The two shafts.
  for (const x of [48, 92]) { b.rect(x, 0, 40, H, '#4a3560'); b.rect(x, 0, 2, H, '#382650'); b.rect(x + 38, 0, 2, H, '#5d4676'); for (let y = 0; y < H; y += 5) for (let q = 0; q < 5; q++) b.rect(x + 3 + q * 8 - (y % 2) * 4, y, 6, 1, '#533d6a'); b.rect(x + 7, 0, 1, H, '#7a6494'); b.rect(x + 32, 0, 1, H, '#7a6494'); }
  // The floor carries the weight plates, so it is thick and dark.
  b.slab(0, H, 180, 5, PAL.ink, '#5a4468', '#1d1228'); for (const x of [48, 92]) { b.rect(x + 2, H, 36, 5, '#4a3560'); b.rect(x + 7, H, 1, 5, '#7a6494'); b.rect(x + 32, H, 1, 5, '#7a6494'); }
};
const sky: Draw = (b) => { b.rect(0, 0, 180, 320, PAL.sky); for (let y = 0; y < 120; y++) for (let x = 0; x < 180; x++) if (hash(x >> 1, y >> 1, 3) > 0.2 + y / 100) b.set(x, y, '#7ad3e2'); for (const [x, y, s] of [[20, 26, 1], [120, 18, 1.3], [158, 60, 0.8], [30, 70, 0.8]]) { b.rect(x, y, 26 * s, 5, '#ffffff'); b.rect(x + 4, y - 4, 14 * s, 4, '#ffffff'); b.rect(x, y + 4, 26 * s, 1, '#cdf2f4'); } for (let x = 0; x < 180; x += 2) { const h = 16 + Math.round(hash(x >> 3, 1, 8) * 26); b.rect(x, 250 - h, 2, h + 70, '#6cc4c8'); } b.rect(0, 250, 180, 70, '#58b592'); };
const roof: Draw = (b) => { for (let y = 0; y < 22; y++) { const x = 24 - y; b.rect(x, y + 6, 180 - x * 2, 1, y % 5 === 4 ? '#8f2f4f' : PAL.rose); if (y % 5 !== 4) for (let q = x + ((y / 5) % 2 < 1 ? 3 : 8); q < 180 - x; q += 10) b.set(q, y + 6, '#8f2f4f'); } b.rect(0, 28, 180, 4, PAL.cream); b.rect(0, 31, 180, 1, '#d9b48c'); b.rect(24, 5, 132, 1, '#f58aa0'); };
/** A car: `c` its colour. The riders stand in it, water shows through the glass bottom. */
const car = (c: string, front: boolean): Draw => (b) => {
  const { w, h } = b, d = mix(c, PAL.ink, 0.35), l = mix(c, '#ffffff', 0.5); if (!front) { b.rect(1, 3, w - 2, h - 10, mix(c, '#ffffff', 0.72)); for (let x = 5; x < w - 3; x += 6) b.rect(x, 4, 1, h - 12, mix(c, '#ffffff', 0.5)); b.slab(0, 0, w, 4, c, l, d); b.rect(0, 0, 2, h, c); b.rect(w - 2, 0, 2, h, d); b.rect(w / 2 - 3, 0, 6, 1, PAL.ink); b.outline(PAL.ink); return; }
  b.slab(0, h - 8, w, 8, c, l, d); b.frame(0, h - 8, w, 8, PAL.ink); b.rect(2, h - 6, w - 4, 4, PAL.ink);
};
const wheel: Draw = (b) => { b.disc(16, 16, 15, PAL.ink); b.disc(16, 16, 13, '#a49ab8'); b.disc(16, 16, 11, '#6d6184'); b.disc(16, 16, 9, PAL.cream); for (let i = -4; i <= 4; i++) { const a = (i * Math.PI) / 9; b.set(16 + Math.sin(a) * 8, 16 - Math.cos(a) * 8, i ? PAL.grey : PAL.rose); } };
const needle: Draw = (b) => { b.rect(3, 0, 1, 2, PAL.rose); b.rect(2, 2, 3, 9, PAL.rose); b.disc(3, 13, 3, PAL.ink); b.set(3, 13, PAL.honey); };
const plate = (c: string): Draw => (b) => { b.rect(1, 0, 8, 10, c); b.rect(0, 1, 10, 8, c); b.rect(1, 0, 8, 1, mix(c, '#ffffff', 0.45)); b.rect(1, 9, 8, 1, mix(c, PAL.ink, 0.4)); b.outline(PAL.ink); };
// ───────── Things to press, to buy, to win ─────────
const big = (c: string, on: boolean, what: (b: Brush, y: number) => void): Draw => (b) => { const { w, h } = b, y = on ? 4 : 0; b.rect(1, 6, w - 2, h - 7, mix(c, PAL.ink, 0.5)); b.rect(1, y, w - 2, h - 8, c); b.rect(0, y + 1, w, h - 10, c); b.rect(2, y + 1, w - 4, 1, mix(c, '#ffffff', 0.6)); b.rect(1, y + 2, 1, h - 12, mix(c, '#ffffff', 0.35)); b.mesh(3, y + h - 14, w - 6, 5, mix(c, PAL.ink, 0.14)); b.rect(0, 0, w, 0, c); what(b, y); b.outline(PAL.ink); };
const lever = (b: Brush, y: number, on: boolean): void => { const cx = b.w >> 1; b.rect(cx - 15, y + 27, 30, 6, PAL.ink); b.rect(cx - 13, y + 28, 26, 1, '#6d6184'); const x1 = cx + (on ? 12 : -12); for (let i = -1; i <= 1; i++) b.line(cx + i, y + 27, x1 + i, y + 12, i < 0 ? '#ffffff' : i ? '#8d86a0' : '#d5cfe2'); b.disc(x1, y + 10, 4, PAL.honey); b.disc(x1, y + 10, 4, '#e23f4f'); b.set(x1 - 2, y + 8, '#ffffff'); b.set(x1 - 1, y + 7, '#ffffff'); };
const bucket = (b: Brush, x: number, y: number): void => { b.rows(x, y, ['...kkkkkkkk...', '..k........k..', '.k..........k.', 'kkkkkkkkkkkkkk', 'kwwbbwbbwwbbbk', 'kbbbbbbbbbbbbk', '.kggggggggdk.', '.kglggggggdk.', '.kglggggggdk.', '..kglggggdk..', '..kglggggdk..', '..kggggggdk..', '...kkkkkkk...'], { k: PAL.ink, w: '#ffffff', b: '#4fb8f0', g: '#b9b2cc', l: '#ffffff', d: '#8d86a0' }); };
const doors = (b: Brush, x: number, y: number, open: boolean): void => { b.rect(x, y, 18, 20, PAL.ink); b.rect(x + 1, y + 1, 16, 18, open ? '#ffe9a8' : '#8d86a0'); if (open) { b.rect(x + 1, y + 1, 3, 18, '#b9b2cc'); b.rect(x + 14, y + 1, 3, 18, '#8d86a0'); b.rect(x + 7, y + 7, 4, 4, PAL.ink); b.rect(x + 6, y + 11, 6, 8, PAL.ink); } else { b.rect(x + 1, y + 1, 8, 18, '#b9b2cc'); b.rect(x + 9, y + 1, 1, 18, PAL.ink); } };
const key = (lit: boolean, open: boolean): Draw => (b) => { const c = !open ? '#6d5a86' : lit ? PAL.honey : PAL.cream; b.disc(18, 19, 17, mix(c, PAL.ink, 0.55)); b.disc(18, 17, 17, PAL.ink); b.disc(18, 17, 15, mix(c, PAL.ink, 0.25)); b.disc(18, 16, 14, c); b.rect(11, 4, 12, 1, mix(c, '#ffffff', 0.7)); b.set(9, 5, mix(c, '#ffffff', 0.7)); };
const lamp = (on: boolean): Draw => (b) => { b.disc(4, 4, 4, PAL.ink); b.disc(4, 4, 3, on ? '#5fd35a' : '#4a3560'); if (on) { b.set(3, 2, '#ffffff'); b.set(2, 3, '#ffffff'); } };
const badge = (n: number, on: boolean): Draw => (b) => { const c = on ? PAL.honey : '#cbbfa8'; b.disc(12, 12, 11, PAL.ink); b.disc(12, 12, 10, mix(c, PAL.ink, 0.25)); b.disc(12, 11, 9, c); const i = on ? PAL.ink : '#9a8d78'; if (n === 0) b.rows(7, 7, ['.........k', '........kk', '.......kk.', 'k.....kk..', 'kk...kk...', '.kk.kk....', '..kkk.....', '...k......'], { k: i }); else if (n === 1) { b.rect(10, 5, 4, 4, i); b.rect(9, 10, 6, 5, i); b.rect(9, 15, 2, 3, i); b.rect(13, 15, 2, 3, i); } else { b.rows(8, 5, ['....k....', '...kkk...', '..kkkkk..', '.kkkkkkk.', 'kkkkkkkkk', 'kkwkkkkkk', '.kwwkkkk.', '..kkkkk..'], { k: i, w: c }); b.line(6, 17, 18, 6, i); } };
const coin: Draw = (b) => { b.disc(5, 5, 5, PAL.ink); b.disc(5, 5, 4, PAL.honey); b.rect(4, 3, 2, 5, '#c98a14'); b.set(3, 2, '#ffffff'); };
const item = (k: string): Draw => (b) => { if (k === 'pipe') { b.slab(2, 8, 20, 7, '#4fb8f0', '#bfeaff', '#2b78b0'); b.rect(8, 6, 4, 11, '#2b78b0'); b.rect(8, 6, 1, 11, '#bfeaff'); b.disc(10, 4, 3, '#e23f4f'); b.rect(22, 9, 2, 5, '#ffffff'); } else if (k === 'seat') { b.rect(6, 3, 12, 10, '#c2407a'); b.rect(6, 3, 12, 1, '#f58ab0'); b.rect(4, 12, 16, 5, '#a02f60'); b.rect(4, 12, 16, 1, '#f58ab0'); b.rect(5, 17, 2, 5, '#6d6184'); b.rect(17, 17, 2, 5, '#6d6184'); } else if (k === 'brake') { b.disc(12, 12, 10, '#8d86a0'); b.disc(12, 12, 6, '#d5cfe2'); b.disc(12, 12, 2, PAL.ink); b.rect(1, 7, 5, 10, '#e23f4f'); b.rect(18, 7, 5, 10, '#e23f4f'); } else doors(b, 3, 2, true); b.outline(PAL.ink); };
const drop: Draw = (b) => { b.rows(1, 0, ['...b...', '..bbb..', '..bbb..', '.bbbbb.', '.bwbbb.', '.bbbbb.', '..bbb..'], { b: '#4fb8f0', w: '#ffffff' }); b.outline(PAL.ink); };
const clock: Draw = (b) => { b.disc(8, 8, 7, PAL.ink); b.disc(8, 8, 6, PAL.cream); b.rect(8, 4, 1, 5, PAL.ink); b.rect(8, 8, 4, 1, PAL.ink); };
const pause: Draw = (b) => { b.rect(1, 1, 3, 10, PAL.ink); b.rect(7, 1, 3, 10, PAL.ink); };
const home: Draw = (b) => { b.rows(1, 1, ['.....r.....', '....rrr....', '...rrrrr...', '..rrrrrrr..', '.rrrrrrrrr.', '..wwwwwww..', '..wwkkwww..', '..wwkkwww..', '..wwkkwww..'], { r: PAL.rose, w: PAL.cream, k: PAL.ink }); b.outline(PAL.ink); };
const works: Draw = (b) => { // The first page: bursts over the roof, without any flicker.
  const burst = (x: number, y: number, r: number, c: string): void => { for (let i = 0; i < 12; i++) { const a = (i * Math.PI) / 6; for (let q = r * 0.4; q < r; q += 3) b.rect(Math.round(x + Math.cos(a) * q), Math.round(y + Math.sin(a) * q), 2, 2, c); } }; burst(26, 26, 22, PAL.honey); burst(70, 18, 16, PAL.rose); burst(112, 28, 20, '#ffffff'); };
const metal: Draw = (b) => { b.rect(0, 0, 180, 320, '#3b2a50'); for (let y = 0; y < 320; y++) for (let x = 0; x < 180; x++) if (hash(x >> 4, y, 2) > 0.8) b.set(x, y, '#423059'); b.rect(4, 4, 172, 312, '#4a3666'); for (let y = 5; y < 315; y++) for (let x = 5; x < 175; x++) if (hash(x >> 3, y, 6) > 0.72) b.set(x, y, '#523d70'); b.frame(4, 4, 172, 312, '#7a6494'); for (const [x, y] of [[9, 9], [170, 9], [9, 310], [170, 310]]) { b.disc(x, y, 2, '#a49ab8'); b.rect(x - 2, y, 5, 1, PAL.ink); } };
/** By the number of floors: squares of one storey, squares of a car, size of the people. */
export const HOUSE: Record<number, { storey: number; car: number; man: number }> = { 4: { storey: 50, car: 36, man: 1.1 }, 6: { storey: 34, car: 32, man: 0.95 }, 8: { storey: 25, car: 30, man: 0.88 }, 10: { storey: 20, car: 26, man: 0.76 } };

const PIC: Record<string, Picture> = {
  sky: { w: 180, h: 320, k: 4, draw: sky }, metal: { w: 180, h: 320, k: 4, draw: metal }, roof: { w: 180, h: 32, k: 4, draw: roof }, works: { w: 140, h: 50, k: 4, draw: works },
  ...Object.fromEntries(Object.values(HOUSE).flatMap(({ storey: h }) => [0, 1, 2, 3, 4].map((n) => [`floor${n}-${h}`, { w: 180, h, k: 4, draw: storey(n, h) }]))),
  ...Object.fromEntries([36, 32, 30, 26].flatMap((h) => [[`car-a-${h}`, { w: 38, h, draw: car(PAL.honey, false) }], [`car-b-${h}`, { w: 38, h, draw: car(PAL.teal, false) }], [`base-a-${h}`, { w: 38, h, draw: car(PAL.honey, true) }], [`base-b-${h}`, { w: 38, h, draw: car(PAL.teal, true) }]])),
  ...Object.fromEntries(KINDS.flatMap((k) => FACES.map((f) => [`${k}-${f}`, { w: k === 'piano' ? 30 : 16, h: 20, draw: k === 'piano' ? piano(f) : PEOPLE[k](f) }]))),
  ...Object.fromEntries(FLOORS.map((c, i) => [`plate${i}`, { w: 10, h: 10, draw: plate(c) }])), wheel: { w: 33, h: 33, draw: wheel }, needle: { w: 7, h: 17, draw: needle },
  go: { w: 74, h: 52, draw: big('#ffc93c', false, (b, y) => lever(b, y, false)) }, 'go-on': { w: 74, h: 52, draw: big('#ffe08a', true, (b, y) => lever(b, y, true)) },
  water: { w: 42, h: 44, draw: big('#8fd8f7', false, (b, y) => bucket(b, 14, y + 6)) }, 'water-on': { w: 42, h: 44, draw: big('#c9efff', true, (b, y) => bucket(b, 14, y + 6)) }, door: { w: 42, h: 44, draw: big('#f58aa0', false, (b, y) => doors(b, 12, y + 2, false)) }, 'door-on': { w: 42, h: 44, draw: big('#ffc2cd', true, (b, y) => doors(b, 12, y + 2, true)) },
  key: { w: 37, h: 38, draw: key(false, true) }, 'key-lit': { w: 37, h: 38, draw: key(true, true) }, 'key-shut': { w: 37, h: 38, draw: key(false, false) }, lamp: { w: 9, h: 9, draw: lamp(false) }, 'lamp-on': { w: 9, h: 9, draw: lamp(true) },
  ...Object.fromEntries([0, 1, 2].flatMap((n) => [[`badge${n}`, { w: 25, h: 25, draw: badge(n, false) }], [`badge${n}-on`, { w: 25, h: 25, draw: badge(n, true) }]])), coin: { w: 11, h: 11, draw: coin }, drop: { w: 9, h: 9, draw: drop }, clock: { w: 17, h: 17, draw: clock }, pause: { w: 11, h: 12, draw: pause }, home: { w: 13, h: 12, draw: home },
  ...Object.fromEntries(['pipe', 'seat', 'brake', 'door'].map((k) => [`item-${k}`, { w: 26, h: 24, draw: item(k) }])),
};
export const ART = PIC;
const ready = new Set<string>();
/** Paints the named pictures that are not there yet. */
export function prepare(ctx: Ctx, names: string[]): void { for (const n of names) if (!ready.has(n) && !FILES.includes(n)) { const p = ART[n], b = new Brush(p.w, p.h, p.k ?? 8); p.draw(b); paint(ctx).write(n, b.done(), { width: p.w * SQ, height: p.h * SQ }); ready.add(n); } }
