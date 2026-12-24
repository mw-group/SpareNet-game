// Every picture of the game, made of square pixels in few colours. One name, one function; a file of the same name in assets/img wins.
// The world is painted on the low screen (screen.ts, 16 pixels to a square); plates and icons are written as pictures for the sheets.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { Face as Nine } from '../../../engine/api/skin';
import { FILES } from './files';
import type { Floor } from './maps';
import { Px, luck, tone } from './pix';
import { H, W, type Land } from './road';
import { Canvas, ink, mix, sprite, type Sprite } from './screen';

export const PAL = { ink: '#14162b', deep: '#17264d', water: '#1f3f73', shine: '#4d8fb5', teal: '#2c5f5e', stone: '#7f8aa6', brown: '#8a5a38', straw: '#dcb566', light: '#f7dd98', red: '#ea3f3a', wine: '#8f2344', lamp: '#ff9b42', cream: '#fff3d0', mud: '#5e4450', silt: '#87617a', indigo: '#4d4f96' };
export const S = 16, OX = 2, OY = 24;
const P = PAL, C = Object.fromEntries(Object.entries(PAL).map(([k, v]) => [k, ink(v)])) as Record<keyof typeof PAL, number>;
export { C };
/** The pairs of clogs: wood and strap. The first is the one he starts with. */
export const CLOGS: [string, string][] = [[P.red, P.cream], ['#3fa36a', P.light], ['#f2c53d', P.wine], ['#3f8fd0', P.cream], ['#ef7fa6', P.ink], ['#a06ad0', P.light], ['#e9e6ee', P.red], ['#2a2d4f', P.lamp], ['#ffb43a', '#ffffff']];

// ───────── Ground, 16 by 16 ─────────
const FLOOR: Record<string, (p: Px) => void> = {
  'floor-mat': (p) => { p.box(0, 0, 16, 16, P.straw); for (let y = 0; y < 16; y += 2) for (let x = 0; x < 16; x++) if ((x + y) % 8 < 5) p.dot(x, y, P.light); for (let y = 1; y < 16; y += 4) for (let x = (y % 8) * 1; x < 16; x += 8) p.dot(x, y, '#bd9350'); },
  'floor-plank': (p) => { p.box(0, 0, 16, 16, '#b07a4a'); for (let y = 3; y < 16; y += 4) p.box(0, y, 16, 1, P.brown); for (let y = 0; y < 16; y += 4) { p.box(0, y, 16, 1, '#cf9860'); p.dot(2, y + 1, P.ink); p.dot(13, y + 1, P.ink); p.box(5 + ((y * 5) % 6), y + 2, 4, 1, '#9a683e'); } },
  'floor-stone': (p) => { p.box(0, 0, 16, 16, '#5c6688'); for (const [x, y, w, h] of [[0, 0, 7, 7], [8, 0, 8, 7], [0, 8, 10, 8], [11, 8, 5, 8]]) p.soft(x, y, w, h, P.stone, 1).box(x + 1, y, w - 2, 1, '#a9b2c8').dot(x + 2, y + 3, '#6f7a98'); },
  'floor-yard': (p) => { p.box(0, 0, 16, 16, '#a98f86'); for (let i = 0; i < 26; i++) p.dot(Math.floor(luck(i, 3) * 16), Math.floor(luck(i, 9) * 16), i % 3 ? '#bfa79a' : '#8a7070'); },
  'floor-board': (p) => { p.box(0, 0, 16, 16, '#c0605a'); for (let y = 0; y < 16; y += 8) for (let x = 0; x < 16; x += 8) if ((x + y) % 16 === 0) p.box(x, y, 8, 8, '#e08a6a'); for (let x = 0; x < 16; x += 8) p.box(x, 0, 1, 16, '#a84c50'); },
  mud: (p) => { p.box(0, 0, 16, 16, P.mud); for (const [x, y, w] of [[1, 3, 6], [9, 2, 5], [3, 8, 7], [11, 9, 4], [0, 13, 5], [7, 13, 6]]) p.box(x, y, w, 1, P.silt).dot(x + 1, y - 1, '#a884a0'); p.box(5, 5, 2, 1, '#48323e').box(12, 6, 2, 1, '#48323e'); },
  wall: (p) => { p.box(0, 0, 16, 16, P.ink).box(0, 1, 16, 6, P.indigo); for (let x = 0; x < 16; x += 4) p.box(x, 1, 1, 6, '#34366e').box(x + 1, 1, 2, 1, '#8486c8').box(x + 1, 6, 3, 1, '#34366e'); p.box(0, 8, 16, 7, P.cream).box(0, 13, 16, 2, '#cdbfae').box(5, 9, 1, 3, '#e4d8bd'); },
  gate: (p) => { p.box(0, 0, 16, 16, P.ink).box(0, 1, 16, 3, P.lamp).box(0, 3, 16, 1, '#b8641f'); for (let x = 1; x < 16; x += 5) p.box(x, 5, 4, 10, '#b98a4a').box(x, 5, 1, 10, P.light); p.box(0, 9, 16, 2, P.brown).box(6, 7, 4, 5, P.light).box(7, 9, 2, 2, P.ink); },
  opened: (p) => { p.box(0, 0, 3, 16, P.brown).box(13, 0, 3, 16, P.brown).box(0, 0, 3, 2, P.lamp).box(13, 0, 3, 2, P.lamp); },
};
// ───────── Things and people ─────────
const THING: Record<string, (() => Px)> = {
  ink: () => { const p = new Px(13, 13); p.disc(6, 6, 4, P.ink).box(2, 2, 2, 2, P.ink).box(10, 9, 2, 2, P.ink).box(9, 2, 1, 1, P.ink).box(4, 4, 2, 2, '#5c6aa8').line(P.cream); return p; },
  beetle: () => { const p = new Px(15, 14); p.disc(7, 7, 4, '#2f9a62').box(7, 3, 1, 9, '#14452f').box(4, 5, 2, 2, '#8fe0a0').box(5, 1, 5, 3, '#14452f').box(4, 1, 1, 1, P.cream).box(10, 1, 1, 1, P.cream); for (const y of [5, 8, 10]) p.box(1, y, 2, 1, '#14452f').box(12, y, 2, 1, '#14452f'); return p.line(P.ink); },
  key: () => { const p = new Px(15, 11); p.disc(4, 5, 3, '#ffd23f').box(3, 4, 2, 2, P.ink).box(7, 4, 6, 2, '#ffd23f').box(9, 6, 1, 2, '#ffd23f').box(12, 6, 1, 3, '#ffd23f').box(7, 4, 6, 1, '#fff2ac'); return p.line(P.ink); },
  lamp: () => { const p = new Px(17, 27); p.box(8, 12, 2, 13, P.brown).box(8, 12, 1, 13, '#b98a4a').box(5, 24, 8, 2, P.brown).soft(3, 1, 11, 12, P.lamp, 2).box(5, 2, 6, 10, '#ffc05a').box(6, 4, 3, 6, '#ffe9a0').box(5, 0, 7, 2, P.ink).box(5, 12, 7, 1, P.ink).box(3, 5, 11, 1, '#e07a28').box(3, 8, 11, 1, '#e07a28'); return p.line(P.ink); },
  dull: () => { const p = new Px(17, 27); p.box(8, 12, 2, 13, P.brown).box(5, 24, 8, 2, P.brown).soft(3, 1, 11, 12, '#8a7a86', 2).box(5, 2, 6, 10, '#a39aa4').box(5, 0, 7, 2, P.ink).box(5, 12, 7, 1, P.ink).box(3, 5, 11, 1, '#6d5f6c').box(3, 8, 11, 1, '#6d5f6c'); return p.line(P.ink); },
  post: () => { const p = new Px(13, 20); p.box(5, 9, 2, 9, P.brown).box(1, 2, 11, 8, '#c08a52').box(1, 2, 11, 1, P.light).box(3, 5, 7, 1, P.ink).box(3, 7, 5, 1, P.ink); return p.line(P.ink); },
  lily: () => { const p = new Px(9, 6); p.disc(4, 3, 3, '#2c6a62').box(4, 0, 1, 3, P.water); return p; }, reed: () => { const p = new Px(7, 11); p.box(1, 3, 1, 8, '#3a7a68').box(3, 1, 1, 10, '#2c5f5e').box(5, 4, 1, 7, '#3a7a68').box(3, 0, 1, 3, P.brown); return p; },
  /** The body without arms and legs; its lowest pixel is the hip. 0 from behind, 1 to the right, 2 from the front. */
  'man-0': () => man(0), 'man-1': () => man(1), 'man-2': () => man(2), 'man-wet': () => { const p = new Px(24, 27); p.lay(man(2), 3, 1); p.box(4, 20, 16, 5, P.indigo).box(3, 23, 7, 3, '#e0a77c').box(14, 23, 7, 3, '#e0a77c'); for (const [x, y] of [[2, 14], [21, 12], [1, 20], [22, 19]]) p.box(x, y, 1, 2, P.shine); return p.line(P.ink); },
  seller: () => { const p = new Px(26, 34); p.soft(5, 15, 16, 17, '#6a3f6e', 2).box(12, 16, 2, 14, P.light).box(5, 24, 16, 2, P.lamp).soft(7, 4, 12, 12, '#dfa980', 2).box(2, 5, 22, 2, '#b98a4a').soft(5, 1, 16, 5, P.straw, 2).box(9, 10, 2, 1, P.ink).box(15, 10, 2, 1, P.ink).box(10, 13, 6, 1, '#a8452f').box(8, 14, 10, 2, '#e8e4ec'); return p.line(P.ink); },
  cicada: () => { const p = new Px(5, 5); p.box(1, 1, 3, 3, P.light); return p; },
};
function man(dir: number): Px {
  const p = new Px(18, 24), skin = '#efbb8c', hair = '#241d33', wear = P.indigo; p.soft(3, 13, 12, 10, wear, 1).box(3, 19, 12, 2, P.lamp).box(5, 21, 8, 2, wear); for (const [x, y] of [[5, 15], [11, 16], [7, 17]]) p.dot(x, y, '#9a9cd8');
  if (dir === 2) p.box(8, 13, 1, 5, P.cream).box(9, 14, 1, 5, P.cream); p.soft(3, 3, 12, 11, skin, 2); p.box(8, 0, 3, 3, hair).box(8, 2, 3, 1, P.red);
  if (dir === 0) p.soft(3, 3, 12, 10, hair, 2).box(3, 6, 12, 2, P.cream).box(8, 6, 2, 3, P.red).box(7, 9, 1, 2, P.red).box(10, 9, 1, 2, P.red); else { p.soft(3, 2, 12, 4, hair, 1).box(3, 5, 1, 5, hair).box(14, 5, 1, dir === 1 ? 2 : 5, hair).box(3, 6, 12, 2, P.cream); if (dir === 1) p.box(3, 6, 3, 6, hair).box(3, 6, 12, 2, P.cream).box(9, 9, 1, 2, P.ink).box(13, 9, 1, 2, P.ink).box(10, 12, 3, 1, '#a8452f'); else p.box(6, 9, 1, 2, P.ink).box(11, 9, 1, 2, P.ink).box(8, 12, 2, 1, '#a8452f').dot(5, 11, '#e58a70'); }
  return p.line(P.ink);
}
const clog = (n: number, turn: number): Px => { const p = new Px(13, 13), [a, b] = CLOGS[n % CLOGS.length]; const t = (turn * Math.PI) / 4; for (let y = 0; y < 13; y++) for (let x = 0; x < 13; x++) { const u = (x - 6) * Math.cos(t) + (y - 6) * Math.sin(t), v = -(x - 6) * Math.sin(t) + (y - 6) * Math.cos(t); if (Math.abs(u) <= 4.6 && Math.abs(v) <= 2.6) p.dot(x, y, Math.abs(u - 1) < 0.8 || (u > 1 && Math.abs(v) < 0.6) ? b : v > 1.4 ? tone(a, -0.3) : a); } return p.line(P.ink); };

const made = new Map<string, Sprite>();
function draw(n: string): Px { if (FLOOR[n]) { const p = new Px(16, 16); FLOOR[n](p); return p; } if (THING[n]) return THING[n](); if (n.startsWith('clog-')) { const [, a, b] = n.split('-'); return clog(Number(a), Number(b)); } if (n.startsWith('stamp-')) return stamp(n.slice(6)); if (ICONS[n]) return icon(n); throw new Error('no picture ' + n); }
/** A picture for the low screen. */
export function spr(ctx: Ctx, n: string): Sprite { let s = made.get(n); if (!s) { const p = draw(n); s = sprite(FILES.includes(n) ? paint(ctx).read(n, p.w, p.h) : p); made.set(n, s); } return s; }

// ───────── The whole ground of one map ─────────
const FLOORS: Record<Floor, string> = { mat: 'floor-mat', plank: 'floor-plank', stone: 'floor-stone', yard: 'floor-yard', board: 'floor-board' }, SIDE: Record<Floor, string> = { mat: P.brown, plank: '#5e3c2a', stone: '#464e6e', yard: '#5e4a52', board: '#6e2c40' };
/** `late`: 0 early evening, 1 deep night. Beetles, ink and the key are not part of it. */
export function ground(ctx: Ctx, L: Land, floor: Floor, late: number, open: boolean, seed: number): Canvas {
  const g = new Canvas(), deep = mix(C.water, C.deep, 0.25 + late * 0.75), dark = mix(deep, C.ink, 0.35); g.fill(deep); const kind = (x: number, y: number): string => { if (x < 0 || y < 0 || x >= W || y >= H) return '~'; const c = L.map[y][x]; return c === '#' || c === 'D' ? c : c === '~' ? '~' : c === 'm' ? 'm' : '.'; };
  for (let i = 0; i < 260; i++) { const x = Math.floor(luck(i, seed, 1) * COLSN), y = Math.floor(luck(seed, i, 2) * 320), n = 3 + Math.floor(luck(i, seed, 5) * 8); g.box(x, y, n, 1, i % 4 ? dark : mix(deep, C.shine, 0.3)); }
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (kind(x, y) === '~' && [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([a, b]) => kind(x + a, y + b) === '~') && luck(x, y, seed) < 0.22) g.blit(spr(ctx, luck(y, x, seed) < 0.55 ? 'lily' : 'reed'), OX + x * S + 3, OY + y * S + 3, luck(x, seed, y) < 0.5, 0.8);
  const F = spr(ctx, FLOORS[floor]), M = spr(ctx, 'mud'), side = ink(SIDE[floor]), rim = mix(ink(P.cream), F.d[0], 0.35), solid = (c: string): boolean => c === '.' || c === 'm';
  // Bright water along every shore, then the ground a little above it.
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (kind(x, y) !== '~') { const X = OX + x * S, Y = OY + y * S; for (let j = -1; j < S + 5; j++) for (let i = -2; i < S + 2; i++) if (g.get(X + i, Y + j) !== C.shine) g.tint(X + i, Y + j, C.shine, 0.45); }
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const c = kind(x, y); if (!solid(c)) continue; const X = OX + x * S, Y = OY + y * S; g.box(X, Y + S, S, 3, c === 'm' ? ink('#3c2a36') : side); }
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const c = kind(x, y), X = OX + x * S, Y = OY + y * S; if (c === '~') continue; if (c === '#') { g.blit(spr(ctx, 'wall'), X, Y); continue; } if (c === 'D') { g.box(X, Y, S, S, mix(side, C.ink, 0.2)); g.blit(spr(ctx, open ? 'opened' : 'gate'), X, Y); continue; } g.blit(c === 'm' ? M : F, X, Y); const up = !solid(kind(x, y - 1)), dn = !solid(kind(x, y + 1)), le = !solid(kind(x - 1, y)), ri = !solid(kind(x + 1, y)); const r = c === 'm' ? ink(P.silt) : rim, b = c === 'm' ? ink('#48323e') : side; if (up) g.box(X, Y, S, 1, r); if (le) g.box(X, Y, 1, S, r); if (ri) g.box(X + S - 1, Y, 1, S, b); if (dn) g.box(X, Y + S - 1, S, 1, b); for (const [q, u, v] of [[up && le, 0, 0], [up && ri, S - 1, 0], [dn && le, 0, S - 1], [dn && ri, S - 1, S - 1]] as const) if (q) g.dot(X + u, Y + v, v ? b : C.shine); }
  // Night comes with the later roads; the ground stays bright enough to read.
  if (late > 0) for (let i = 0; i < g.d.length; i++) g.d[i] = mix(g.d[i], C.deep, late * 0.2); return g;
}
const COLSN = 180;

// ───────── Icons, stamps and plates for the sheets ─────────
const ICONS: Record<string, string[]> = {
  pause: ['aaa..aaa', 'aaa..aaa', 'aaa..aaa', 'aaa..aaa', 'aaa..aaa', 'aaa..aaa', 'aaa..aaa', 'aaa..aaa'], back: ['...a....', '..aa....', '.aaaaaaa', 'aaaaaaaa', '.aaaaaaa', '..aa....', '...a....'], coin: ['..yyyy..', '.yyyyyy.', 'yyyooyyy', 'yyoyyoyy', 'yyoyyoyy', 'yyyooyyy', '.yyyyyy.', '..yyyy..'], lock: ['..bbbb..', '.bb..bb.', '.b....b.', 'yyyyyyyy', 'yyyaayyy', 'yyyaayyy', 'yyyyyyyy'],
  pants: ['iiiiiiii', 'iiiiiiii', 'iiiiiiii', 'iii..iii', 'iii..iii', 'iii..iii', 'iii..iii', 'sss..sss'], wetpants: ['dddddddd', 'dddddddd', 'dddddddd', 'ddd..ddd', 'ddd..ddd', 'ddd..ddd', 'ddd..ddd', '.w....w.'], sole: ['........', '.rrrrrrr', 'rrrcrrrr', 'rrrcrrrr', 'wwwwwwww', '.ww..ww.', '.ww..ww.'], day: ['..o..o..', 'cccccccc', 'crrrrrrc', 'cccccccc', 'cc.cc.cc', 'cccccccc', 'cc.cc.cc', 'cccccccc'], map: ['cccccccc', 'c.r.c..c', 'c..rc..c', 'cc..r.cc', 'c..rc..c', 'c.r.c..c', 'cccccccc'], go: ['.a......', '.aaa....', '.aaaaa..', '.aaaaaaa', '.aaaaa..', '.aaa....', '.a......'], again: ['..aaaa.a', '.a....aa', 'a....aaa', 'a.......', 'a.......', 'a......a', '.a....a.', '..aaaa..'],
};
const INK: Record<string, string> = { a: P.cream, b: P.stone, y: '#ffd23f', o: '#b8641f', i: P.indigo, s: '#efbb8c', d: P.shine, w: '#b98a4a', r: P.red, c: P.cream };
const icon = (n: string): Px => { const p = new Px(10, 10); return p.art(1, 1, ICONS[n], INK).line(P.ink); };
/** Red seals: a foot for few steps, a dry leg for no slip; grey while they are missing. */
const stamp = (n: string): Px => { const p = new Px(16, 16), on = n[1] === '1', a = on ? P.red : '#6a6480', b = on ? P.cream : '#8d88a4'; p.disc(8, 8, 7, a).disc(8, 8, 5.6, a); if (n[0] === 'f') p.soft(5, 3, 6, 11, b).dot(8, 5, a).dot(7, 5, a).box(6, 9, 1, 2, a).box(9, 9, 1, 2, a); else p.box(5, 4, 6, 3, b).box(5, 7, 2, 5, b).box(9, 7, 2, 5, b); return p; };
const PLATE: Record<string, [face: string, light: string, dark: string]> = { main: [P.red, '#ff7a62', P.wine], side: ['#3a4a86', '#5f73b8', '#26305f'], paper: ['#2a2f5c', '#454c86', '#1b1f42'], slot: ['#323c72', '#4a5796', '#222850'], lit: [P.lamp, '#ffc880', '#b8641f'], grey: ['#2a2b48', '#393b5e', '#1d1e36'], wood: ['#9a673e', '#c08a52', '#6a4228'], strip: ['#1b1f42', '#2a2f5c', '#101226'], gold: ['#e9b23c', '#ffe28a', '#a8702a'] };
export const nine = (kind: string): Nine | undefined => (FILES.includes('plate-' + kind) ? { image: 'plate-' + kind, inset: 48, scale: 0.5 } : undefined);
const ready = new Set<string>();
export function plate(ctx: Ctx, kind: string, w: number, h: number): string {
  const name = `plate-${kind}-${w}x${h}`; if (ready.has(name)) return name; const X = Math.max(6, Math.round(w / 4)), Y = Math.max(6, Math.round(h / 4)), p = new Px(X, Y);
  if (kind === 'focus') { p.box(0, 0, X, Y, P.ink).box(1, 1, X - 2, Y - 2, '#ffe28a'); for (let y = 2; y < Y - 2; y++) for (let x = 2; x < X - 2; x++) p.d[(y * X + x) * 4 + 3] = 0; }
  else { const [f, l, d] = PLATE[kind] ?? PLATE.side; p.box(0, 0, X, Y, P.ink).box(1, 1, X - 2, Y - 2, f).box(1, 1, X - 2, 1, l).box(1, 2, 1, Y - 4, l).box(1, Y - 3, X - 2, 2, d).box(X - 2, 2, 1, Y - 4, d); if (kind === 'wood') for (let y = 5; y < Y - 4; y += 5) for (let i = 0; i < X / 18; i++) p.box(3 + Math.floor(luck(y, i, w) * (X - 16)), y, 9, 1, i % 2 ? '#86552f' : '#b37a48'); if (kind === 'paper') for (let x = 4; x < X - 4; x += 6) { p.dot(x, 4, '#5b63a4'); p.dot(x, Y - 6, '#5b63a4'); } for (const [x, y] of [[0, 0], [X - 1, 0], [0, Y - 1], [X - 1, Y - 1]]) p.d[(y * X + x) * 4 + 3] = 0; }
  paint(ctx).write(name, p.done(4), { width: w, height: h }); ready.add(name); return name;
}
/** A picture for a sheet; written when it is asked for the first time. */
export function pic(ctx: Ctx, n: string): string { if (!ready.has(n) && !FILES.includes(n)) { const p = draw(n); paint(ctx).write(n, p.done(6), { width: p.w * 4, height: p.h * 4 }); ready.add(n); } return n; }
export const IMAGES: Record<string, string> = Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`]));
export const NAMES = [...Object.keys(FLOOR), ...Object.keys(THING), ...Object.keys(ICONS), 'stamp-f1', 'stamp-f0', 'stamp-d1', 'stamp-d0', ...CLOGS.map((_, i) => `clog-${i}-0`)];
/** A street of stalls in the evening, far away over the water: painted once, the lamps on it breathe. */
export function street(g: Canvas, y0: number, late: number): [number, number][] {
  const lamps: [number, number][] = [], sky = [mix(ink('#3b2f63'), C.ink, late * 0.6), mix(ink('#6b3f6e'), C.ink, late * 0.6), mix(ink('#a8566a'), C.ink, late * 0.7)]; const G = g.w; g.box(0, 0, G, y0 + 40, sky[0]); for (let y = 0; y < y0 + 40; y++) for (let x = 0; x < G; x++) { const k = y / (y0 + 40) * 2.2 + (((x ^ y) & 1) ? 0.12 : -0.12) + ((x + y * 2) % 4 === 0 ? 0.08 : 0); g.dot(x, y, sky[Math.max(0, Math.min(2, Math.floor(k)))]); }
  for (let i = 0; i < G / 5; i++) g.dot((i * 53) % G, (i * 29) % Math.max(20, y0 - 24), i % 4 ? ink('#8d84b8') : C.cream); g.disc(146, 26, 11, C.cream); g.disc(142, 23, 10, sky[0]);
  for (let x = 0; x < G; x++) { const h = 16 + Math.sin(x * 0.045) * 9 + Math.sin(x * 0.12 + 1) * 4; g.box(x, y0 + 40 - h, 1, h, mix(ink('#2c2550'), C.ink, late * 0.4)); }
  const roof = [PAL.red, PAL.straw, '#3f8fd0', PAL.wine, '#3fa36a', PAL.lamp]; for (let i = 0; i < Math.ceil((G + 8) / 33); i++) { const x = -8 + i * 33, y = y0 + 14 + (i % 2) * 4, w = 31, c = ink(roof[i % 6]), d = mix(c, C.ink, 0.35); g.box(x + 2, y + 9, w - 4, 26, ink('#33284c')); g.box(x + 4, y + 13, w - 8, 9, C.lamp); g.box(x + 5, y + 14, w - 10, 5, C.light); for (let q = 0; q < w; q++) g.box(x + q, y + (q === 0 || q === w - 1 ? 1 : 0), 1, 9 + ((q >> 2) & 1) * 2, (q >> 2) & 1 ? C.cream : c); g.box(x, y, w, 1, d); g.box(x + 3, y + 22, w - 6, 3, ink('#8a5a38')); g.box(x + 9, y + 15, 4, 6, C.ink); g.box(x + 19, y + 16, 4, 5, ink('#4d2a4a')); }
  for (let i = 0; i < Math.ceil(G / 20); i++) { const x = 10 + i * 20, y = y0 + 4 + Math.round(Math.sin(i * 1.2) * 3); for (let q = 0; q < 20; q++) g.dot(x - 10 + q, y - 5 + Math.round(Math.sin((q / 20) * Math.PI) * 3), C.ink); g.box(x - 2, y - 2, 5, 7, C.lamp); g.box(x - 1, y - 1, 3, 5, C.light); g.box(x - 1, y - 3, 3, 1, C.ink); lamps.push([x, y]); }
  g.box(0, y0 + 37, G, 6, ink('#4a3148')); g.box(0, y0 + 37, G, 1, ink('#8a5a5e')); return lamps;
}
/** Writes pictures at once, for the cover made on the workbench. */
export async function prepare(ctx: Ctx, names: string[]): Promise<void> { for (const n of names) { const p = draw(n); paint(ctx).write(n, p.done(1), { width: p.w, height: p.h }); } }
