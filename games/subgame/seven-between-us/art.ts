// Every picture of the game: one name, one function. A picture that stands in FILES comes from its file instead.
// Look: squared paper, one square is four units of the screen; noon in a small town, faded blue and pink; the corks are the only strong red.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { type Pixels, Px, shade } from './px';

export const FILES: Record<string, string> = {};
export const K = 4, INK = '#2e1a38';
type Make = () => Px;
export interface Picture { w: number; h: number; make: Make }
const P: Record<string, Picture> = {}, add = (name: string, w: number, h: number, f: (p: Px) => void): void => { P[name] = { w: w * K, h: h * K, make: () => { const p = new Px(w, h); f(p); return p; } }; };
export const LOOKS = [
  { sand: '#ecca8c', spot: '#d9b06e', deep: '#c79657', wall: '#7fa6b8', wall2: '#d99a9a', roof: '#b9674f', plank: '#a8764c' },
  { sand: '#e9b878', spot: '#d49c5c', deep: '#bb7f49', wall: '#d99a7a', wall2: '#8fae92', roof: '#8d5a63', plank: '#94643f' },
  { sand: '#b9c2a4', spot: '#a0ab8c', deep: '#87947a', wall: '#8094ac', wall2: '#b58fa4', roof: '#5f6f86', plank: '#7f6a58' },
  { sand: '#a98fa8', spot: '#957a97', deep: '#7d6485', wall: '#6d6aa0', wall2: '#b0728c', roof: '#5a4274', plank: '#6e5068' },
];

// ───────── The street ─────────

LOOKS.forEach((l, n) => add('ground' + n, 320, 180, (p) => {
  p.sow(n + 3).box(0, 0, 320, 180, l.sand).mix(0, 0, 320, 180, l.spot, 0.03);
  for (let i = 0; i < 46; i++) { const x = 34 + p.rnd() * 250, y = 24 + p.rnd() * 146, w = 3 + p.rnd() * 9; p.box(x, y, w, 1, l.spot); if (i % 3 === 0) p.box(x + 1, y + 1, w * 0.6, 1, l.deep); }
  for (const y of [64, 122]) for (let x = 34; x < 286; x += 1) if (p.rnd() < 0.55) p.dot(x, y + Math.round(Math.sin(x * 0.05) * 2), l.spot);
  // Boardwalks with houses left and right: no one walks there, thumbs rest there.
  for (const side of [0, 1]) {
    const x = side ? 288 : 0; p.box(x, 0, 32, 180, l.plank); for (let y = 0; y < 180; y += 6) p.box(x, y, 32, 1, shade(l.plank, -0.35)); for (let y = 3; y < 180; y += 12) { p.dot(x + 4, y, shade(l.plank, 0.35)); p.dot(x + 26, y, shade(l.plank, 0.35)); }
    p.box(side ? 288 : 30, 0, 2, 180, shade(l.plank, -0.55)); p.box(side ? 290 : 29, 0, 1, 180, shade(l.plank, 0.25));
    for (let k = 0; k < 3; k++) { const c = k % 2 ? l.wall2 : l.wall, y = 14 + k * 56, a = side ? 300 : 0; p.box(a, y, 20, 44, c).box(a, y, 20, 5, l.roof).box(a, y + 5, 20, 1, INK); for (let j = y + 10; j < y + 44; j += 5) p.box(a, j, 20, 1, shade(c, -0.18)); p.box(a + 6, y + 12, 8, 10, INK).box(a + 7, y + 13, 6, 8, n === 3 ? '#ffd76a' : '#cfe7ea').box(a + 9, y + 13, 1, 8, INK).box(a + 5, y + 22, 10, 2, shade(l.plank, 0.3)); p.box(side ? 299 : 20, y, 1, 44, INK); }
  }
  p.box(0, 0, 320, 17, '#3b2440').box(0, 16, 320, 1, INK).box(0, 1, 320, 1, '#5a3a56'); for (let x = 9; x < 320; x += 38) p.box(x, 5, 1, 7, '#2e1a38');
}));
const FACE = 9;
for (const [k, key] of [['a', 'wall'], ['b', 'wall2']] as const) LOOKS.forEach((l, n) => {
  const c = l[key]; add(`roof_${k}${n}`, 16, 16, (p) => { p.box(0, 0, 16, 16, l.roof); for (let y = 0; y < 16; y += 4) { p.box(0, y, 16, 1, shade(l.roof, -0.3)); for (let x = (y / 4) % 2 ? 3 : 7; x < 16; x += 8) p.box(x, y, 1, 4, shade(l.roof, -0.3)); } p.box(0, 1, 16, 1, shade(l.roof, 0.25)); });
  add(`front_${k}${n}`, 16, 16, (p) => { p.box(0, 0, 16, 16, l.roof).box(0, 0, 16, 1, shade(l.roof, 0.25)).box(0, 16 - FACE, 16, FACE, c).box(0, 16 - FACE, 16, 1, INK); for (let y = 16 - FACE + 3; y < 16; y += 3) p.box(0, y, 16, 1, shade(c, -0.18)); p.box(5, 9, 6, 5, INK).box(6, 10, 4, 3, n === 3 ? '#ffd76a' : '#cfe7ea').box(0, 15, 16, 1, INK); });
});
add('barrel', 16, 20, (p) => { p.disc(8, 6, 6, 3.4, '#c98a4e').box(2, 6, 12, 11, '#a8683a').disc(8, 16.5, 6, 2.5, '#a8683a').box(3, 6, 2, 12, '#c98a4e').box(2, 9, 12, 1, '#5b5b6b').box(2, 14, 12, 1, '#5b5b6b').disc(8, 6, 5, 2.4, '#7d4a2c').disc(8, 6.6, 4, 1.7, '#5fa8b8').edge(); });
add('trough', 16, 17, (p) => { p.box(1, 3, 14, 11, '#94643f').box(2, 4, 12, 5, '#4f9fb4').box(3, 5, 6, 1, '#a8dbe0').box(8, 7, 5, 1, '#7fc3cf').box(1, 9, 14, 1, '#5d3b2a').box(1, 10, 14, 4, '#a8764c').box(4, 10, 1, 4, '#7a5136').box(11, 10, 1, 4, '#7a5136').box(2, 14, 2, 2, '#5d3b2a').box(12, 14, 2, 2, '#5d3b2a').edge(); });
add('post', 16, 24, (p) => { p.disc(8, 21, 5, 2, INK + '44').box(6, 3, 4, 18, '#a8764c').box(6, 3, 1, 18, '#d2a06c').box(9, 3, 1, 18, '#7a5136').box(5, 2, 6, 3, '#f0e2c0').box(6, 9, 4, 2, '#d9534a88').edge(); });
add('crate', 16, 19, (p) => { p.box(1, 1, 14, 16, '#b98a55').box(1, 1, 14, 6, '#dcb27a').box(1, 7, 14, 1, INK).box(2, 9, 12, 1, '#8a5f3a').box(2, 14, 12, 1, '#8a5f3a').line(3, 10, 11, 13, '#8a5f3a', 1).box(1, 1, 2, 16, '#cc9c64').box(13, 8, 2, 9, '#9c6e42').box(5, 3, 6, 2, '#b98a55').edge(); });
const well = (deep: number) => (p: Px): void => { const h = p.h, top = 7; p.box(1, top, 30, h - top - 1, '#9aa3ad'); for (let y = top + 6, r = 0; y < h - 3; y += 5, r++) for (let x = r % 2 ? 1 : 5; x < 30; x += 8) p.box(x, y, 6, 4, '#7c8692').box(x, y, 6, 1, '#b9c1c8'); p.disc(16, 5 + deep, 15, 5 + deep, '#c2cad0').disc(16, 5 + deep, 12, 3.4 + deep, '#2b3c52').box(9, 5 + deep, 9, 1, '#4f7f9c').box(13, 8 + deep, 7, 1, '#4f7f9c').edge(); };
add('well', 32, 24, well(0)); add('well_big', 32, 40, well(5));
add('linen', 16, 24, (p) => { p.box(0, 2, 16, 1, INK).box(0, 3, 16, 16, '#f6efe0').box(0, 3, 16, 3, '#ffffff'); for (const x of [3, 8, 13]) p.box(x, 5, 1, 14, '#d8cdbd'); p.box(2, 1, 2, 4, '#c98a4e').box(12, 1, 2, 4, '#c98a4e').box(0, 18, 16, 1, '#d8cdbd').box(0, 19, 16, 1, INK).box(2, 21, 12, 1, INK + '33'); });
add('fence', 16, 16, (p) => { p.box(0, 7, 16, 2, '#c9a06a').box(0, 12, 16, 2, '#c9a06a'); for (const x of [2, 10]) p.box(x, 3, 3, 13, '#e0bd84').box(x + 2, 4, 1, 12, '#a87c4c').dot(x + 1, 2, '#e0bd84'); p.edge(); });
add('slant', 16, 20, (p) => { for (let i = 0; i < 16; i++) p.box(i, 15 - i, 2, 6, '#b27a48').box(i, 15 - i, 2, 2, '#e3b67c'); p.edge(); });
add('mirror', 16, 16, (p) => { p.box(0, 0, 16, 16, '#c9973a').box(0, 0, 16, 2, '#f0d078').box(1, 3, 14, 11, '#bfe4ea').box(1, 3, 14, 2, '#e8fbff').line(3, 12, 9, 5, '#ffffff', 2).line(9, 12, 13, 8, '#e8fbff', 1).box(0, 15, 16, 1, INK); });
add('forms', 16, 22, (p) => { p.disc(8, 19, 7, 2, INK + '44').box(3, 12, 10, 7, '#c98a4e').box(3, 12, 10, 1, '#e8b87c').box(4, 6, 8, 6, '#dba268').disc(8, 6, 4, 2.5, '#f0c890').box(2, 18, 12, 2, '#94643f').box(3, 15, 10, 1, '#a8683a').edge(); });
add('stall', 16, 24, (p) => { p.box(1, 12, 14, 9, '#94643f').box(2, 13, 12, 3, '#d2a06c').box(3, 11, 3, 3, '#f0803a').box(7, 11, 3, 3, '#8fc05a').box(11, 11, 2, 3, '#ffd76a'); for (let x = 0; x < 16; x += 4) p.box(x, 1, 4, 8, (x / 4) % 2 ? '#f6efe0' : '#4f8f9c').disc(x + 2, 9, 2, 2, (x / 4) % 2 ? '#f6efe0' : '#4f8f9c'); p.box(0, 1, 16, 1, '#ffffff66').box(1, 9, 1, 11, '#5d3b2a').box(14, 9, 1, 11, '#5d3b2a').edge(); });
add('rail', 16, 16, (p) => { for (const x of [1, 6, 11]) p.box(x, 1, 3, 14, '#7a5136').box(x, 1, 1, 14, '#94643f'); for (const y of [3, 11]) p.box(0, y, 16, 1, '#d5dbe2').box(0, y + 1, 16, 1, '#6d7683'); });
add('gutter', 16, 16, (p) => { p.box(0, 1, 16, 14, '#6d8796').box(0, 2, 16, 11, '#4f86a0').box(2, 5, 5, 1, '#9fd0dc').box(9, 9, 6, 1, '#7fb7c8'); });
add('porch', 16, 16, (p) => { p.box(0, 0, 16, 16, '#b0855a'); for (let y = 0; y < 16; y += 5) p.box(0, y, 16, 1, '#8a6442'); p.box(5, 0, 1, 5, '#8a6442').box(11, 5, 1, 5, '#8a6442'); });
add('slope', 16, 16, (p) => { for (let y = 3; y < 16; y += 7) p.line(9, y, 5, y + 2, '#7f8c7288').line(5, y + 2, 9, y + 4, '#7f8c7288'); });
add('bench', 16, 16, (p) => { p.box(0, 3, 16, 5, '#c98a4e').box(0, 3, 16, 1, '#e8b87c').box(0, 6, 16, 1, '#94643f').box(2, 8, 2, 6, '#7a5136').box(12, 8, 2, 6, '#7a5136').edge(); });
add('engine', 46, 26, (p) => { p.box(2, 10, 26, 11, '#3f7f6a').box(2, 10, 26, 2, '#7fc3a4').box(28, 3, 14, 18, '#c9973a').box(28, 3, 14, 2, '#f0d078').box(31, 7, 8, 6, '#2b3c52').box(32, 8, 3, 2, '#bfe4ea').box(6, 3, 5, 7, '#2e3a48').box(5, 2, 7, 2, '#4d5c6e').box(0, 13, 3, 6, '#f0d078').box(17, 6, 4, 4, '#c9973a'); for (const x of [7, 17, 28, 37]) p.disc(x, 21, 3.6, 3.6, '#2e3a48').disc(x, 21, 1.6, 1.6, '#c9973a'); p.edge(); });
add('wagon', 34, 20, (p) => { p.box(1, 3, 32, 12, '#a8683a').box(1, 3, 32, 2, '#d2a06c').box(1, 8, 32, 1, '#7a5136'); for (let x = 5; x < 32; x += 7) p.box(x, 5, 1, 10, '#7a5136'); for (const x of [8, 26]) p.disc(x, 16, 3, 3, '#2e3a48').disc(x, 16, 1.2, 1.2, '#c9973a'); p.edge(); });
add('lantern', 10, 14, (p) => { p.box(4, 0, 2, 3, INK).disc(5, 7, 4, 4.5, '#ffb347').disc(5, 7, 2.4, 3, '#ffe9a6').box(3, 2, 4, 1, '#7a3a3a').box(3, 11, 4, 1, '#7a3a3a').edge(); });
add('light', 72, 72, (p) => { for (let y = 0; y < 72; y++) for (let x = 0; x < 72; x++) { const r = Math.hypot(x - 35.5, y - 35.5), k = Math.floor((1 - r / 36) * 5); if (k > 0) p.dot(x, y, '#ffd98a' + (k * 11).toString(16).padStart(2, '0')); } });

// ───────── Hats: each has a shape one knows from afar ─────────

type Hat = 'folk' | 'stout' | 'quick' | 'thief' | 'parasol' | 'twogun' | 'hatter' | 'twin' | 'mayor' | 'me';
const HATS: Record<Hat, (p: Px) => void> = {
  me: (p) => p.box(1, 6, 14, 2, '#ffc93c').box(4, 2, 8, 4, '#ffc93c').box(5, 1, 6, 1, '#ffe08a').box(4, 5, 8, 1, '#2f7fd1').box(1, 7, 14, 1, '#d99a28').box(12, 0, 1, 5, '#ffffff').box(13, 1, 1, 3, '#bfe4ea'),
  folk: (p) => p.box(1, 6, 14, 2, '#d8b778').box(4, 3, 8, 3, '#e8cf98').box(4, 5, 8, 1, '#7a5136').box(1, 7, 14, 1, '#a88650'),
  stout: (p) => p.box(2, 6, 12, 2, '#6b4636').disc(8, 5, 4.5, 4, '#8a5f48').box(4, 5, 9, 1, '#3f2a26').box(5, 2, 2, 1, '#b5866a').box(2, 7, 12, 1, '#4a3028'),
  quick: (p) => p.box(0, 5, 16, 2, '#2e2a3c').box(0, 4, 2, 1, '#2e2a3c').box(14, 4, 2, 1, '#2e2a3c').box(4, 1, 3, 4, '#3f3a52').box(9, 1, 3, 4, '#3f3a52').box(5, 2, 6, 3, '#3f3a52').box(4, 4, 8, 1, '#c9973a').box(2, 7, 12, 1, '#1d1a28'),
  thief: (p) => p.disc(7, 5, 6, 3, '#6a8f5a').box(9, 6, 7, 2, '#4d6b42').box(3, 3, 6, 1, '#8fb57c').dot(7, 2, '#4d6b42'),
  parasol: (p) => p.disc(8, 6, 8, 2.2, '#b48fd0').disc(8, 4, 4, 2.6, '#cdb0e2').box(4, 5, 8, 1, '#7a5a94').disc(12, 4, 2, 2, '#ffffff').dot(12, 4, '#ffc93c'),
  twogun: (p) => p.box(0, 5, 16, 2, '#f3ead6').box(0, 4, 2, 1, '#f3ead6').box(14, 4, 2, 1, '#f3ead6').box(4, 1, 3, 4, '#ffffff').box(9, 1, 3, 4, '#ffffff').box(5, 2, 6, 3, '#ffffff').box(4, 4, 8, 1, '#4f6fa0').box(2, 7, 12, 1, '#c9bda2'),
  hatter: (p) => p.box(1, 6, 14, 2, '#2f8f8a').box(4, 0, 8, 6, '#3fb0a6').box(4, 4, 8, 1, '#ffd76a').box(4, 0, 2, 4, '#7fd6cc').box(10, 1, 3, 3, '#fff1d6').box(1, 7, 14, 1, '#1f6462'),
  twin: (p) => p.disc(8, 5, 6, 3.5, '#f29ab8').box(2, 6, 12, 2, '#ffc4d6').box(6, 0, 2, 2, '#ffffff').box(9, 0, 2, 2, '#ffffff').box(7, 1, 3, 2, '#ffffff').box(3, 5, 10, 1, '#c9628a'),
  mayor: (p) => p.box(1, 6, 14, 2, '#262338').box(4, 0, 8, 6, '#38345a').box(4, 4, 8, 1, '#ffc93c').box(4, 0, 2, 4, '#5d588a').box(7, 3, 2, 3, '#ffe08a').box(1, 7, 14, 1, '#15131f'),
};
export const HAT_NAMES = Object.keys(HATS) as Hat[];
for (const k of HAT_NAMES) add('hat_' + k, 18, 10, (p) => { const q = new Px(16, 8); HATS[k](q); p.put(q, 1, 1).edge(); });

// ───────── People ─────────

interface Suit { coat: string; legs: string; skin: string; hair: string; wide?: boolean; skirt?: boolean; mask?: boolean; beard?: string; trim: string }
const SUITS: Record<Hat, Suit> = {
  me: { coat: '#2f7fd1', legs: '#ffffff', skin: '#ffd9b0', hair: '#7a3f2a', skirt: true, trim: '#ffffff' }, folk: { coat: '#c98f5a', legs: '#6d5a78', skin: '#f2c79a', hair: '#6b4636', trim: '#f0e2c0' }, stout: { coat: '#a05a4a', legs: '#4d4560', skin: '#f2b890', hair: '#4a3028', wide: true, trim: '#ffd76a' },
  quick: { coat: '#4a4460', legs: '#2e2a3c', skin: '#e8b48a', hair: '#1d1a28', trim: '#c9973a', beard: '#1d1a28' }, thief: { coat: '#6a8f5a', legs: '#4d4560', skin: '#f2c79a', hair: '#8a5f48', mask: true, trim: '#d8e2c0' }, parasol: { coat: '#a47cc4', legs: '#7a5a94', skin: '#ffe0c4', hair: '#5d3b2a', skirt: true, trim: '#f0e0ff' },
  twogun: { coat: '#4f6fa0', legs: '#c9bda2', skin: '#e8b48a', hair: '#c9973a', trim: '#ffffff', beard: '#c9973a' }, hatter: { coat: '#2f8f8a', legs: '#7a3f5a', skin: '#ffe0c4', hair: '#e8803a', trim: '#ffd76a' }, twin: { coat: '#e47a9c', legs: '#c9628a', skin: '#ffe0c4', hair: '#f0c84a', skirt: true, trim: '#ffffff' }, mayor: { coat: '#38345a', legs: '#262338', skin: '#f2b890', hair: '#e8e4ee', wide: true, trim: '#ffc93c', beard: '#e8e4ee' },
};
/** 20 squares wide, 20 high, feet on the lowest row. way: d towards us, s to the right, u away. */
function person(p: Px, s: Suit, way: 'd' | 's' | 'u', leg: number): void {
  const w = s.wide ? 12 : 8, x = 10 - w / 2, dark = shade(s.coat, -0.3), side = way === 's', bob = leg ? 0 : 1;
  // Legs, then the body, then the head.
  const l = side ? [[8, leg ? 16 : 17], [10, leg ? 17 : 16]] : [[7, leg ? 17 : 16], [11, leg ? 16 : 17]]; for (const [a, b] of l) p.box(a - (side && leg ? (a === 8 ? 1 : -1) : 0), 15, 2, b - 13, s.legs === '#ffffff' ? '#f3ead6' : s.legs).box(a - (side && leg ? (a === 8 ? 1 : -1) : 0), b + 1, side ? 3 : 2, 1, '#4a3028');
  const top = 8 + bob; if (s.skirt) p.box(x, top, w, 5, s.coat).box(x - 1, top + 4, w + 2, 4 - bob, s.coat).box(x - 1, top + 7 - bob, w + 2, 1, dark); else p.box(x, top, w, 8 - bob, s.coat).box(x, 15, w, 1, dark);
  if (way === 'd') { p.box(9, top, 2, s.wide ? 7 : 5, s.trim); if (s.wide) for (const b of [1, 3, 5]) p.dot(10, top + b, INK); } if (way === 'u') p.box(x, top, w, 1, dark); if (side) p.box(x + 1, top, 1, 7 - bob, shade(s.coat, 0.2));
  // Arms.
  if (way !== 's') p.box(x - 2, top + 1, 2, 4, dark).box(x + w, top + 1, 2, 4, dark).box(x - 2, top + 5, 2, 1, s.skin).box(x + w, top + 5, 2, 1, s.skin); else p.box(9, top + 2, 3, 3, dark).box(12, top + 3, 2, 2, s.skin);
  const h = bob; p.box(6, 1 + h, 8, 7, s.skin);
  if (way === 'u') p.box(6, 1 + h, 8, 6, s.hair).box(s.skirt ? 5 : 6, 4 + h, s.skirt ? 10 : 8, 3, s.hair);
  else if (way === 'd') { p.box(6, 1 + h, 8, 2, s.hair).box(5, 2 + h, 1, s.skirt ? 6 : 3, s.hair).box(14, 2 + h, 1, s.skirt ? 6 : 3, s.hair).box(8, 4 + h, 1, 2, INK).box(11, 4 + h, 1, 2, INK).dot(6, 6 + h, '#f0988a').dot(13, 6 + h, '#f0988a'); if (s.beard) p.box(7, 6 + h, 6, 2, s.beard).box(9, 6 + h, 2, 1, '#8a3a3a'); if (s.mask) p.box(6, 4 + h, 8, 2, '#4d6b42').dot(8, 4 + h, '#ffffff').dot(11, 4 + h, '#ffffff'); }
  else { p.box(6, 1 + h, 8, 2, s.hair).box(5, 1 + h, 4, s.skirt ? 7 : 4, s.hair).box(12, 4 + h, 1, 2, INK).dot(14, 5 + h, s.skin).dot(11, 6 + h, '#f0988a'); if (s.beard) p.box(10, 6 + h, 4, 2, s.beard); if (s.mask) p.box(9, 4 + h, 5, 2, '#4d6b42').dot(12, 4 + h, '#ffffff'); }
  p.edge();
}
export const WAYS = ['d', 's', 'u'] as const;
for (const k of HAT_NAMES) for (const way of WAYS) for (const leg of [0, 1]) add(`${k}_${way}${leg}`, 20, 20, (p) => person(p, SUITS[k], way, leg));
add('gun', 14, 8, (p) => p.box(3, 2, 9, 3, '#8a5f3a').box(3, 2, 9, 1, '#c98a4e').box(11, 1, 2, 5, '#d5a04a').box(1, 3, 3, 4, '#5d3b2a').box(6, 5, 2, 1, '#5d3b2a').edge());
add('gun_full', 16, 8, (p) => p.box(3, 2, 9, 3, '#8a5f3a').box(3, 2, 9, 1, '#c98a4e').box(11, 1, 2, 5, '#d5a04a').box(13, 2, 2, 3, '#ff3b30').box(1, 3, 3, 4, '#5d3b2a').box(6, 5, 2, 1, '#5d3b2a').edge());
add('parasol', 10, 28, (p) => { p.box(1, 13, 5, 1, '#7a5136'); for (let y = 0; y < 28; y++) { const k = 1 - ((y - 13.5) / 14) ** 2, x = 2 + k * 6; if (k > 0) p.box(5, y, Math.max(1, x - 3), 1, Math.floor(y / 5) % 2 ? '#f6efe0' : '#a47cc4'); } p.edge(); });
add('parasol_shut', 22, 7, (p) => p.box(0, 3, 21, 1, '#7a5136').box(6, 2, 12, 3, '#a47cc4').box(6, 2, 12, 1, '#cdb0e2').box(18, 3, 2, 1, '#f6efe0').edge());

// ───────── Corks, signs, the judge ─────────

const corkArt = (p: Px, x: number, y: number, c: string): Px => p.disc(x, y, 3.6, 3.6, c).box(x - 2, y - 3, 3, 1, shade(c, 0.55)).box(x - 3, y - 2, 1, 2, shade(c, 0.55)).box(x - 1, y + 2, 3, 1, shade(c, -0.3));
add('cork', 11, 11, (p) => { corkArt(p, 5.5, 5.5, '#ff2f2a').edge('#fff4d0'); p.edge(INK); }); add('cork_off', 11, 11, (p) => { p.disc(5.5, 5.5, 3.6, 3.6, '#5a3a56').disc(5.5, 5.5, 2.2, 2.2, '#3b2440'); }); add('shine', 15, 15, (p) => { p.disc(7.5, 7.5, 7, 7, '#ffffff').disc(7.5, 7.5, 5.8, 5.8, '#ffffff'); for (let i = 0; i < 225; i++) if (Math.hypot((i % 15) - 7, Math.floor(i / 15) - 7) < 5.4) p.d[i * 4 + 3] = 0; });
add('dot', 3, 3, (p) => p.box(0, 0, 3, 3, '#fff4d0')); add('dot_red', 6, 6, (p) => p.disc(3, 3, 2, 2, '#ff2f2a').edge('#fff4d0')); add('end', 14, 10, (p) => { p.disc(7, 5, 6.5, 4.5, '#fff4d0'); for (let y = 0; y < 10; y++) for (let x = 0; x < 14; x++) if (((x + 0.5 - 7) / 5) ** 2 + ((y + 0.5 - 5) / 3) ** 2 < 1) p.d[(y * 14 + x) * 4 + 3] = 0; }); add('aim', 24, 24, (p) => { for (const [x, y, w, h] of [[1, 1, 6, 2], [1, 1, 2, 6], [17, 1, 6, 2], [21, 1, 2, 6], [1, 21, 6, 2], [1, 17, 2, 6], [17, 21, 6, 2], [21, 17, 2, 6]]) p.box(x, y, w, h, '#fff4d0'); p.edge(); });
add('brim', 9, 13, (p) => p.box(3, 1, 3, 7, '#ff2f2a').box(3, 1, 1, 7, '#ff8a7a').box(3, 9, 3, 3, '#ff2f2a').edge('#fff4d0')); add('shadow', 16, 6, (p) => { p.disc(8, 3, 7, 2.6, INK + '55'); }); add('star', 11, 11, (p) => p.rows(1, 1, { a: '#ffc93c', b: '#ffe08a' }, '    a    ', '   aba   ', 'aaabbbaaa', ' aabbbaa ', '  aabaa  ', ' aaaaaaa ', ' aa   aa ', ' a     a ').edge());
const donkey = (p: Px, up: number): void => { const g = '#a59aa8', d = '#7d7284', y = up ? 0 : 4; p.box(4, 14, 18, 9, g).box(4, 14, 18, 2, shade(g, 0.25)).box(4, 21, 18, 2, d); for (const x of [5, 9, 17, 21]) p.box(x - 1, 22, 3, 7, d).box(x - 1, 28, 3, 1, INK); p.box(2, 15, 2, 7, d).box(1, 21, 3, 3, INK); p.box(20, 8 + y, 6, 10 - y + 3, g).box(20, 4 + y, 11, 8, g).box(29, 6 + y, 5, 6, '#e8dfe4').box(20, 4 + y, 11, 1, shade(g, 0.25)).box(20, y - 1, 3, 6, g).box(24, y - 1, 3, 6, g).box(21, y, 1, 4, '#e0a8a8').box(25, y, 1, 4, '#e0a8a8').box(26, 6 + y, 2, 2, INK).dot(32, 8 + y, INK).box(18, 5 + y, 2, 9, INK).box(4, 13, 14, 3, '#d9534a').box(4, 15, 14, 1, '#ffc93c'); if (up > 1) p.box(28, 12 + y, 5, 3, '#8a3a3a').box(27, 14 + y, 6, 2, '#e8dfe4'); p.edge(); };
add('donkey0', 36, 31, (p) => donkey(p, 0)); add('donkey1', 36, 31, (p) => donkey(p, 1)); add('donkey2', 36, 31, (p) => donkey(p, 2));

// ───────── Paper, boards, buttons ─────────

const board = (c: string, on = false) => (p: Px): void => { const { w, h } = p; p.box(2, 1, w - 4, h - 3, c).box(1, 2, w - 2, h - 5, c).box(2, 1, w - 4, 1, shade(c, 0.45)).box(1, h - 5, w - 2, 2, shade(c, -0.35)).box(2, h - 3, w - 4, 1, shade(c, -0.5)); for (let x = 9; x < w - 8; x += 23) p.box(x, 4 + (x % 3) * 3, 6, 1, shade(c, -0.12)); for (const x of [3, w - 5]) p.box(x, 4, 2, 2, shade(c, -0.45)); if (on) for (const [x, y, a, b] of [[4, 3, w - 8, 1], [4, h - 7, w - 8, 1], [4, 3, 1, h - 9], [w - 5, 3, 1, h - 9]]) p.box(x, y, a, b, '#fff4d0'); p.edge(); };
for (const [k, c] of [['main', '#d9533a'], ['side', '#7a6a9c'], ['good', '#4f9a6a']] as const) { add('btn_' + k, 80, 24, board(c)); add(`btn_${k}_on`, 80, 24, board(shade(c, 0.12), true)); }
const paper = (p: Px): void => { const { w, h } = p; p.box(1, 1, w - 2, h - 2, '#f7e7c0').sow(w).mix(1, 1, w - 2, h - 2, '#eed9a8', 0.05).box(1, 1, w - 2, 1, '#fffaf0').box(1, h - 3, w - 2, 2, '#dcc28c'); for (let i = 0; i < w; i += 1) { if (p.rnd() < 0.12) p.d[(1 * w + i) * 4 + 3] = 0; if (p.rnd() < 0.12) p.d[((h - 2) * w + i) * 4 + 3] = 0; } for (const [x, y] of [[4, 4], [w - 6, 4]]) p.box(x, y, 2, 2, '#8a5f3a'); p.edge(); };
add('sheet', 150, 140, paper); add('sheet_s', 170, 46, paper); add('sheet_t', 84, 92, paper); add('poster', 44, 52, paper); add('poster_on', 44, 52, (p) => { paper(p); p.box(2, 2, 40, 1, '#d9533a').box(2, 48, 40, 1, '#d9533a').box(2, 2, 1, 47, '#d9533a').box(41, 2, 1, 47, '#d9533a'); }); add('poster_shut', 44, 52, (p) => p.box(1, 1, 42, 50, '#6e5068').box(1, 1, 42, 1, '#8d6d86').edge());
const plate = (p: Px): void => { p.box(1, 0, p.w - 2, p.h, '#2e1a38ee').box(0, 1, p.w, p.h - 2, '#2e1a38ee').box(1, 1, p.w - 2, 1, '#6e5068'); }; add('plate', 170, 16, plate); add('plate_s', 40, 14, plate); add('plate_t', 170, 26, plate); add('dark', 8, 8, (p) => p.box(0, 0, 8, 8, INK));
add('stick', 48, 48, (p) => { p.disc(24, 24, 23, 23, '#fff4d055').disc(24, 24, 21, 21, '#2e1a3866'); for (const [x, y, u, v] of [[24, 5, 1, 0], [24, 42, 1, 0], [5, 24, 0, 1], [42, 24, 0, 1]]) for (let i = 0; i < 3; i++) p.box(x - (u ? 2 - i : 0), y - (v ? 2 - i : 0), u ? 5 - i * 2 : 1, v ? 5 - i * 2 : 1, '#fff4d0aa'); }); add('knob', 22, 22, (p) => p.disc(11, 11, 10, 10, '#fff4d0').disc(11, 12, 8, 8, '#e0c48e').disc(11, 11, 6, 6, '#fff4d0').edge());
const round = (c: string, on: boolean, icon: (p: Px) => void) => (p: Px): void => { const r = p.w / 2; p.disc(r, r + 1, r - 1, r - 1, shade(c, -0.4)).disc(r, r - (on ? 0 : 1), r - 2, r - 2, c).disc(r, r - (on ? 0 : 1), r - 5, r - 5, shade(c, 0.12)); icon(p); if (on) for (let i = 0; i < 90; i++) p.dot(r + Math.cos(i * 0.07) * (r - 4), r + Math.sin(i * 0.07) * (r - 4), '#fff4d0'); p.edge(); };
const popI = (p: Px): void => { corkArt(p, 24, 16, '#ff2f2a').box(7, 14, 11, 4, '#fff4d0').box(18, 12, 2, 8, '#fff4d0').box(7, 17, 3, 5, '#fff4d0').edge(); }, rollI = (p: Px): void => { for (let i = 0; i < 20; i++) p.box(15 + Math.cos(i * 0.26 + 0.6) * 7, 14 + Math.sin(i * 0.26 + 0.6) * 7, 2, 2, '#fff4d0'); p.box(20, 8, 6, 2, '#fff4d0').box(20, 5, 2, 5, '#fff4d0'); };
for (const on of [false, true]) { add('pad_pop' + (on ? '_on' : ''), 34, 34, round('#c94a3a', on, popI)); add('pad_roll' + (on ? '_on' : ''), 30, 30, round('#3f7fa8', on, rollI)); }
add('hand', 20, 24, (p) => p.box(5, 1, 3, 12, '#fff4d0').box(8, 7, 3, 8, '#fff4d0').box(11, 8, 3, 8, '#fff4d0').box(14, 9, 2, 7, '#fff4d0').box(2, 10, 3, 5, '#fff4d0').box(4, 12, 12, 7, '#fff4d0').box(5, 19, 10, 3, '#d9533a').box(8, 8, 1, 5, '#dcc28c').box(11, 9, 1, 5, '#dcc28c').edge()); add('pause', 12, 12, (p) => p.box(2, 2, 3, 8, '#fff4d0').box(7, 2, 3, 8, '#fff4d0')); add('lock', 14, 16, (p) => p.box(4, 1, 6, 2, '#dcc28c').box(3, 2, 2, 6, '#dcc28c').box(9, 2, 2, 6, '#dcc28c').box(2, 7, 10, 8, '#c9973a').box(2, 7, 10, 1, '#ffe08a').box(6, 10, 2, 3, INK).edge()); add('back', 12, 12, (p) => { for (let i = 0; i < 5; i++) p.box(2 + i, 5 - i, 2, 2 + i * 2, '#fff4d0'); p.box(6, 4, 5, 4, '#fff4d0'); });
add('coin', 11, 11, (p) => { p.disc(5.5, 5.5, 4.5, 4.5, '#5fb0c8').disc(5.5, 5.5, 3, 3, '#8fd0de'); for (const [x, y] of [[4, 4], [6, 4], [4, 6], [6, 6]]) p.dot(x, y, INK); p.edge(); }); add('medal', 15, 18, (p) => { p.box(3, 0, 3, 7, '#d9533a').box(9, 0, 3, 7, '#d9533a').disc(7.5, 11, 5.6, 5.6, '#ffc93c').disc(7.5, 11, 4, 4, '#ffe08a').box(5, 6, 1, 4, '#7d7284').box(9, 6, 1, 4, '#7d7284').box(5, 9, 5, 5, '#a59aa8').dot(6, 11, INK).dot(9, 11, INK).edge(); }); add('medal_off', 15, 18, (p) => { p.disc(7.5, 11, 5.6, 5.6, '#cdb88c').disc(7.5, 11, 4, 4, '#dcc9a0').edge('#a89468'); });
add('mark', 11, 11, (p) => p.disc(5.5, 5.5, 4.5, 4.5, '#4f9a6a').box(3, 5, 2, 2, '#ffffff').box(4, 6, 2, 2, '#ffffff').box(6, 4, 2, 2, '#ffffff').box(7, 3, 1, 2, '#ffffff').edge());
add('part_band', 24, 22, (p) => { const q = new Px(16, 8); HATS.me(q); p.put(q, 4, 11).put(q, 4, 6).put(q, 4, 1).box(10, 17, 4, 3, '#d9533a').edge(); }); add('part_shoes', 24, 22, (p) => p.box(5, 3, 7, 12, '#a8683a').box(5, 13, 14, 5, '#a8683a').box(5, 18, 15, 2, '#5d3b2a').box(5, 3, 7, 2, '#d9533a').box(12, 13, 5, 1, '#d2a06c').box(1, 8, 3, 1, '#7a6a9c').box(0, 12, 4, 1, '#7a6a9c').edge());
add('part_roll', 24, 22, (p) => { for (let i = 0; i < 24; i++) p.box(11 + Math.cos(i * 0.22 + 0.7) * 8, 10 + Math.sin(i * 0.22 + 0.7) * 8, 2, 2, '#3f7fa8'); p.box(17, 3, 5, 2, '#3f7fa8').box(17, 0, 2, 5, '#3f7fa8').disc(12, 11, 3, 3, '#ffc93c').edge(); }); add('part_pocket', 24, 22, (p) => { corkArt(p, 8, 6, '#ff2f2a'); corkArt(p, 16, 6, '#ff2f2a'); p.box(3, 8, 18, 11, '#2f7fd1').box(3, 8, 18, 2, '#8fc0ee').box(5, 19, 14, 1, '#2f7fd1').box(5, 12, 14, 1, '#1f5a9a').edge(); }); add('part_ricochet', 24, 22, (p) => { p.box(20, 1, 3, 20, '#7fa6b8').line(3, 4, 17, 10, '#d9533a', 2).line(17, 11, 6, 18, '#d9533a', 2); corkArt(p, 5, 17, '#ff2f2a').edge(); });
add('mirror_glass', 40, 56, (p) => p.box(2, 1, 36, 54, '#c9973a').box(2, 1, 36, 2, '#ffe08a').box(5, 4, 30, 47, '#bfe4ea').line(8, 40, 24, 8, '#e8fbff', 3).line(18, 46, 31, 20, '#dff5f8', 1).edge());

/** The whole street for the title and the cover: houses in a row, a hot sky, the street in front. */
function panorama(p: Px): void {
  const l = LOOKS[0], { w, h } = p, base = Math.round(h * 0.6); p.box(0, 0, w, h, '#8fd0de').box(0, 0, w, Math.round(h * 0.12), '#7cc4d6').sow(5); for (let i = 0; i < 6; i++) { const x = p.rnd() * w, y = 8 + p.rnd() * h * 0.16; p.box(x, y, 26, 4, '#e8fbff').box(x + 5, y - 3, 14, 3, '#ffffff').box(x + 3, y + 4, 18, 1, '#bfe4ea'); }
  for (let x = 0; x < w; x += 2) { const t = Math.round(base - 22 - Math.abs(Math.sin(x * 0.021)) * 14); p.box(x, t, 2, base - t, '#d9a88c').box(x, t, 2, 2, '#efc4a4'); }
  let x = -6, i = 0; while (x < w) { const a = 38 + ((i * 17) % 23), t = 40 + ((i * 29) % 24), c = [l.wall, l.wall2, '#d8c08a', '#8fae92', '#c98f7a'][i % 5], y = base - t; p.box(x, y, a, t, c).box(x, y, a, 1, shade(c, 0.5)); for (let j = y + 5; j < base; j += 5) p.box(x, j, a, 1, shade(c, -0.12)); p.box(x + 3, y + 5, a - 6, 9, shade(c, -0.4)).box(x + 4, y + 6, a - 8, 7, '#f0e2c0'); for (let u = 0; u < a - 14; u += 5) p.box(x + 7 + u, y + 8, 3, 3, ['#d9533a', '#3f7fa8', '#7a5136'][i % 3]); p.box(x + 5, base - 20, 9, 11, INK).box(x + 6, base - 19, 7, 9, '#cfe7ea').box(x + 9, base - 19, 1, 9, INK).box(x + a - 15, base - 21, 10, 21, INK).box(x + a - 14, base - 20, 8, 20, '#7a5136').dot(x + a - 8, base - 10, '#ffc93c').box(x - 1, base - 26, a + 2, 3, l.roof).box(x - 1, base - 23, a + 2, 1, INK).box(x + 1, base - 22, 2, 22, l.plank).box(x + a - 3, base - 22, 2, 22, l.plank).box(x + a, y, 1, t, INK); x += a + 1; i++; }
  p.box(0, base, w, 5, l.plank).box(0, base, w, 1, shade(l.plank, 0.4)).box(0, base + 5, w, 2, INK + '66').box(0, base + 7, w, h - base - 7, l.sand).mix(0, base + 7, w, h - base - 7, l.spot, 0.04); for (let k = 0; k < 40; k++) p.box(p.rnd() * w, base + 9 + p.rnd() * (h - base - 12), 4 + p.rnd() * 14, 1, l.spot);
}
add('street', 320, 180, panorama);
const doll = (k: Hat, way: 'd' | 's' | 'u', leg: number, hats: number, tilt = 0): Px => { const p = new Px(22, 26 + hats * 5), y = p.h - 20, q = new Px(20, 20); person(q, SUITS[k], way, leg); p.put(q, 1, y); for (let i = 0; i < hats; i++) p.put(P['hat_' + k].make(), 2 + (i % 2) * tilt, y - 5 - i * 5); return p; };
add('cover', 320, 180, (p) => {
  panorama(p); const at = (k: Hat, way: 'd' | 's' | 'u', leg: number, hats: number, x: number, y: number, z: number, flip = false): void => { const d = doll(k, way, leg, hats, 1); p.disc(x, y - 1, 10 * z, 3 * z, INK + '55').put(d, Math.round(x - (d.w * z) / 2), Math.round(y - d.h * z), flip, z); };
  at('folk', 's', 1, 1, 210, 138, 2, true); at('mayor', 's', 0, 6, 282, 150, 2, true); at('stout', 's', 1, 2, 250, 172, 2, true); at('me', 's', 1, 4, 66, 176, 3);
  const h = P.hat_quick.make(); p.put(h, 176, 60, true, 2); at('quick', 'd', 1, 0, 170, 160, 2); p.put(P.gun_full.make(), 88, 128, false, 3);
  const c = P.cork.make(); p.line(134, 132, 158, 128, '#fff4d0', 1).line(134, 140, 156, 138, '#fff4d0', 1); p.put(c, 150, 122, false, 2); for (const [x, y] of [[18, 160], [118, 166], [222, 156], [146, 170], [300, 166], [196, 172]]) p.put(c, x, y);
});

export const PICTURES = P;
export const BIG = /^(ground|street|cover|sheet|mirror_glass|light|donkey)/;
export const draw = (name: string): Pixels => P[name].make().big(name === 'cover' || BIG.test(name) ? (name === 'light' ? 2 : 4) : 4);
const made = new Set<string>();
/** Makes the pictures that are not there yet. */
export function ready(ctx: Ctx, names: string[]): void { for (const n of names) if (!FILES[n] && P[n] && !made.has(n)) { made.add(n); paint(ctx).write(n, draw(n), { width: P[n].w, height: P[n].h }); } }
