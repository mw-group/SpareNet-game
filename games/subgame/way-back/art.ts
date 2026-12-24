// Every picture of the game: large square pixels on a high plateau. One name, one function; a file of the same name in
// assets/ (have.mjs) is used instead. Sizes are in pixels of the picture, each four units of the screen.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { HAVE } from './have';
import { blend, dice, K, Pix, type P } from './pix';

export const C = { ink: '#1d1836', night: '#2a2350', cream: '#fff3d6', dim: '#a99cc4', red: '#e8483f', orange: '#ff9a3d', gold: '#ffd35c', green: '#7ee081', blue: '#6fb8ff', white: '#ffffff', copper: '#d98250', silver: '#cfdcec' };
type How = (p: Pix) => void;
type Paint = [w: number, h: number, how: How];

// ───────── sky ─────────

const SKY: [number, string][][] = [[[0, '#6f8fc4'], [60, '#a9b9d6'], [105, '#e6cfc8'], [140, '#f3dcc0']], [[0, '#2f7fd6'], [70, '#6db4ee'], [140, '#cfeaf5']], [[0, '#4a3a86'], [55, '#a8508c'], [95, '#f0774f'], [140, '#ffc36b']], [[0, '#0f0c2c'], [80, '#231d55'], [140, '#43347c']]];
/** Dawn, noon, dusk, night. */
const sky = (hour: number): Paint => [320, 180, (p) => {
  p.fade(SKY[hour]); const d = dice(5 + hour), far = [['#8596bd', '#6f82ad'], ['#8fc0e2', '#6fa5cf'], ['#8d4a86', '#6b3a78'], ['#2b2462', '#211b4e']][hour];
  if (hour === 3) { for (let i = 0; i < 90; i++) p.dot(d() * 320, d() * 100, i % 5 ? '#8e86c9' : '#fff3d6'); p.oval(262, 44, 9, 9, '#fff3d6').oval(266, 41, 8, 8, '#191440'); }
  if (hour === 0) p.oval(60, 92, 8, 8, '#fff1d8'); if (hour === 1) p.oval(236, 42, 9, 9, '#fffbe2'); if (hour === 2) p.oval(258, 88, 10, 10, '#fff0b0');
  if (hour !== 3) for (let i = 0; i < 7; i++) { const x = d() * 320, y = 30 + d() * 40, w = Math.round(12 + d() * 26), c = ['#dfe3ee', '#ffffff', '#f79a7a'][hour]; p.box(x, y, w, 2, c).box(x + 4, y - 2, w * 0.6, 2, c).box(x - 5, y + 2, w * 0.7, 1, c); }
  // Two rows of far mountains.
  for (let r = 0; r < 2; r++) { const peak = Array.from({ length: 10 }, () => 64 + r * 24 + d() * 34); p.under((x) => { const g = x / 40, i = Math.floor(g), f = g - i; return peak[i] * (1 - f) + peak[i + 1] * f + ((x * 7 + (x >> 2) * 5) % 5 - 2) * 0.6; }, (x, deep) => !r && deep < 5 - x % 4 && hour !== 3 ? '#f4f1f6' : far[r]); }
}];

// ───────── roads ─────────

interface Look { top: string; rock: string; deep: string; tuft: string; kind: 'grass' | 'water' | 'dry' | 'mine' | 'stone' | 'salt' | 'snow' }
const LOOKS: Look[] = [
  { top: '#8fc95a', rock: '#a8694a', deep: '#7c4539', tuft: '#5fa548', kind: 'grass' }, { top: '#6fc48c', rock: '#7f7fa8', deep: '#585a86', tuft: '#48a07e', kind: 'water' }, { top: '#e0b659', rock: '#c07a4c', deep: '#8f5040', tuft: '#f3d98a', kind: 'dry' }, { top: '#a7c45c', rock: '#8a8f94', deep: '#5d636f', tuft: '#7da24a', kind: 'grass' }, { top: '#d18e56', rock: '#94503f', deep: '#653540', tuft: '#8f9a62', kind: 'mine' },
  { top: '#93a7e0', rock: '#6d5fa5', deep: '#4b4080', tuft: '#7a8bd0', kind: 'grass' }, { top: '#c3c8cf', rock: '#8b909e', deep: '#626678', tuft: '#a4aab8', kind: 'stone' }, { top: '#d9805a', rock: '#a84842', deep: '#742f3d', tuft: '#e9a070', kind: 'dry' }, { top: '#f6f0ea', rock: '#d0b4b4', deep: '#9c8094', tuft: '#ffffff', kind: 'salt' }, { top: '#ffffff', rock: '#8ea4cc', deep: '#5f73a6', tuft: '#d9e6f8', kind: 'snow' },
];
export const lookOf = (n: number): number => n < 10 ? n : (n * 7 + 3) % 10;
/** Where a day's end is on the picture, in its pixels: middle of the terrace, height of the ground, width. */
export function terrace(way: string, i: number): { x: number; y: number; w: number } { const n = way.length, w = Math.min(68, Math.floor(316 / n)), x0 = Math.round((320 - w * n) / 2); return { x: x0 + w * i + (w >> 1), y: Math.round(112 - 34 * i / (n - 1)), w: w }; }
/** The hollow under a terrace where food lies: how far below the ground its floor is. */
export const FLOOR = 25;
/** The road itself, cut open: terraces, caves and ledges. */
export function ground(p: Pix, way: string, look: number): void {
  const o = LOOKS[look], n = way.length, a = terrace(way, 0), d = dice(look * 31 + n), x0 = a.x - (a.w >> 1), cell = (x: number): number => Math.max(0, Math.min(n - 1, Math.floor((x - x0) / a.w)));
  const top = (x: number): number => { const i = cell(x), t = terrace(way, i), edge = x - (t.x - (t.w >> 1)); return t.y + (i > 0 && edge < 3 && x >= x0 ? 3 - edge : 0); };
  p.under(top, (x, deep) => { const v = Math.sin(x * 0.21 + deep * 0.9) + Math.sin(x * 0.07 - deep * 0.35) * 1.4; return deep < 2 ? o.top : deep < 4 && (x * 5 + deep) % 7 < 4 ? o.top : deep < 5 ? blend(o.rock, '#ffffff', 0.18) : v > 1.5 ? blend(o.rock, '#ffffff', 0.12) : v < -1.4 || deep > 38 + 3 * Math.sin(x * 0.3) ? o.deep : o.rock; });
  for (let i = 0; i < 70; i++) { const x = Math.floor(d() * 320), y = top(x) + 8 + d() * 60; p.box(x, y, 2 + d() * 3, 1, o.deep); }
  for (let i = 0; i < n; i++) {
    const t = terrace(way, i), hole = 32, L = t.x - (hole >> 1), T = t.y + 5;
    if (way[i] === 'h') { p.box(L - 1, T + 2, hole + 2, 20, '#1b1530').box(L + 1, T, hole - 2, 2, '#1b1530').box(L, T + 4, hole, 17, '#33264c').box(L + 2, T + 2, hole - 4, 2, '#33264c').box(L, T + 20, hole, 2, blend(o.rock, '#1b1530', 0.35)); for (let k = 0; k < 6; k++) p.dot(L + 2 + d() * 27, T + 3 + d() * 5, '#4c3a68'); }
    if (way[i] === 'l') { const s = blend(o.top, '#fff3d6', 0.45); p.box(L - 1, T, hole + 2, 20, blend(o.rock, '#fff3d6', 0.62)).box(L - 1, T, hole + 2, 1, o.deep).box(L - 3, T + 20, hole + 6, 3, s).box(L - 3, T + 23, hole + 6, 1, o.deep); }
    // What grows on the terrace, at its sides, so that the walker stays clear.
    for (let k = 0; k < 4; k++) { const x = Math.round(t.x + (k % 2 ? 1 : -1) * (t.w * 0.28 + d() * t.w * 0.18)), y = t.y; if (o.kind === 'grass' || o.kind === 'water') p.map(x - 2, y - 3, k > 1 ? '  c  /c c c/ ccc ' : 'c   c/ c c /  c  ', { c: o.tuft }); else if (o.kind === 'dry') p.map(x - 2, y - 4, '   c /c c  / cc c/  cc ', { c: o.tuft }); else if (o.kind === 'stone' || o.kind === 'mine') p.oval(x, y - 1, 2 + d() * 2, 2, o.kind === 'mine' ? '#7c4b45' : '#a4a9b6').dot(x - 1, y - 2, o.kind === 'mine' ? '#e0a45c' : '#e2e5ea'); else if (o.kind === 'snow') p.oval(x, y, 4, 2, '#ffffff').box(x - 3, y + 1, 7, 1, '#d9e6f8'); else p.box(x - 3, y, 6, 1, '#e7b7bd'); }
    if (o.kind === 'water' && way[i] === 'r') p.box(t.x - 9, t.y, 18, 2, '#5fc0f0').box(t.x - 7, t.y, 6, 1, '#d8f4ff').box(t.x - 7, t.y + 2, 14, 2, '#3f93cf');
  }
}

// ───────── people ─────────

const small = (w: number, h: number, how: How, rim = C.ink): Paint => [w, h, (p) => { how(p); p.rim(rim); }];
interface Body { coat: string; hair: string; hat?: string; hatKind?: 'wide' | 'hood'; beard?: string; glasses?: boolean; skirt?: string; small?: boolean; hold?: string }
function person(p: Pix, o: Body, x = 0, y = 0, step = 0): void {
  const skin = '#f0b98c', dark = (c: string, k: number): string => blend(c, C.ink, k), s = o.small ? 3 : 0, X = x + 8, Y = y + 2 + s, L = 14 - s;
  if (!o.skirt) { p.box(X - 3, Y + L, 2, step === 1 ? 4 : 5, '#3c3358').box(X + 1, Y + L, 2, step === 2 ? 4 : 5, '#3c3358'); p.box(X - 3 - (step === 2 ? 1 : 0), Y + L + (step === 1 ? 3 : 4), 3, 1, '#6b4334').box(X + 1 + (step === 1 ? 1 : 0), Y + L + (step === 2 ? 3 : 4), 3, 1, '#6b4334'); }
  p.box(X - 4, Y + 8, 8, 7 - s, o.coat).box(X - 4, Y + 8, 2, 7 - s, dark(o.coat, 0.25)).box(X - 4, Y + 14 - s, 8, 1, dark(o.coat, 0.4)); if (o.skirt) p.box(X - 5, Y + 13, 10, 5, o.skirt).box(X - 5, Y + 17, 10, 1, dark(o.skirt, 0.3));
  p.box(X + 3, Y + 9, 2, 4, blend(o.coat, '#ffffff', 0.15)).box(X + 3, Y + 13, 2, 1, skin);
  p.box(X - 3, Y + 1, 7, 7, skin).box(X - 4, Y, 7, 3, o.hair).box(X - 4, Y + 2, 2, 4, o.hair).dot(X, Y + 4, C.ink).dot(X + 3, Y + 4, C.ink).dot(X + 1, Y + 6, '#c9705c').dot(X - 1, Y + 5, '#f59a86');
  if (o.beard) p.box(X - 1, Y + 6, 5, 2, o.beard).box(X, Y + 8, 3, 1, o.beard); if (o.glasses) p.box(X - 1, Y + 3, 3, 3, '#dff4ff').box(X + 2, Y + 3, 3, 3, '#dff4ff').dot(X, Y + 4, C.ink).dot(X + 3, Y + 4, C.ink);
  if (o.hat) { if (o.hatKind === 'wide') p.box(X - 7, Y + 1, 14, 1, o.hat).box(X - 4, Y - 1, 8, 2, o.hat).box(X - 4, Y, 8, 1, dark(o.hat, 0.35)); else if (o.hatKind === 'hood') p.box(X - 5, Y - 1, 8, 3, o.hat).box(X - 5, Y, 3, 8, o.hat); else p.box(X - 4, Y - 1, 8, 3, o.hat).box(X + 3, Y + 1, 3, 1, dark(o.hat, 0.3)); }
  if (o.hold) p.box(X + 5, Y + 4, 1, 14, o.hold);
}
const ME: Body = { coat: C.red, hair: '#4a2f2a', hat: '#ffd35c' };
const walker = (step: number): Paint => small(18, 24, (p) => person(p, ME, 1, 1, step));
const HOST: Body[][] = [
  [{ coat: '#f2efe6', hair: '#a8643c', skirt: '#5a86c4' }, { coat: '#f2efe6', hair: '#a8643c', small: true }], [{ coat: '#5aa08a', hair: '#e8e6ee', beard: '#e8e6ee', hold: '#8a5638' }], [{ coat: '#6b7fc8', hair: '#3a3050', glasses: true, hat: '#f2b04a' }], [{ coat: '#c8a86a', hair: '#54382c', hat: '#8a6a3c', hatKind: 'wide' }], [{ coat: '#8a5b8f', hair: '#d8d4e4', skirt: '#5f3f70' }, { coat: '#6a5a50', hair: '#b8b4c4', beard: '#b8b4c4', hat: '#d9a441' }],
  [{ coat: '#4fc0b0', hair: '#e8794a', hat: '#e8483f' }], [{ coat: '#ffffff', hair: '#8a8494', beard: '#a8a2b4', hat: '#ffffff' }], [{ coat: '#e0813a', hair: '#3a2a34', hat: '#ffd35c' }, { coat: '#5a86c4', hair: '#3a2a34', small: true, hat: '#ffd35c' }], [{ coat: '#ff9ab0', hair: '#4a3040', small: true, hat: '#6fb8ff', hatKind: 'hood' }], [{ coat: '#2f4a8a', hair: '#f4f0f6', beard: '#f4f0f6', hat: '#2f4a8a' }],
];

// ───────── houses ─────────

const W = { wood: '#8a5638', bark: '#6b4334', iron: '#5a6a80', steel: '#8b9ab4', pale: '#cfdcec', fur: '#4a4058', leaf: '#5fa548', paper: '#fff3d6', soil: '#d9a868' };
function hut(p: Pix, wall: string, roof: string): Pix { p.box(6, 18, 24, 21, wall).box(6, 18, 3, 21, blend(wall, C.ink, 0.15)).box(24, 3, 4, 6, '#7c6a78').poly([[2, 20], [10, 7], [26, 7], [34, 20]], roof).box(3, 19, 30, 1, blend(roof, C.ink, 0.35)); for (let i = 0; i < 6; i++) p.box(8 + i * 4, 12 + (i % 2) * 3, 2, 1, blend(roof, '#ffffff', 0.25)); return p.box(15, 27, 7, 12, W.bark).dot(20, 33, C.gold).box(9, 24, 5, 5, C.gold).box(24, 24, 4, 5, C.gold); }
const HOUSE: How[] = [
  (p) => { hut(p, '#f2e6cf', '#c8553f').box(35, 6, 2, 12, W.bark); for (const [a, b] of [[-9, -9], [9, -9], [-9, 9], [9, 9]]) p.line(36, 12, 36 + a, 12 + b, W.paper, 2); p.oval(36, 12, 2, 2, W.wood); },
  (p) => hut(p, '#c9d4dd', '#3f8f88').box(38, 26, 3, 12, W.iron).box(36, 24, 7, 2, W.iron).box(41, 28, 4, 2, W.iron).box(35, 36, 10, 3, '#5fc0f0'),
  (p) => hut(p, '#f6d9a0', '#5a5fae').box(38, 4, 1, 34, W.bark).box(33, 6, 11, 1, C.red).map(42, 4, 'r/rr/rrr/rr/r', { r: C.red }).oval(38, 12, 2, 2, '#d8dce8'),
  (p) => { hut(p, '#b9a184', '#7da24a'); for (const x of [35, 41]) p.oval(x, 34, 3, 2, '#fff6e8').box(x - 2, 36, 1, 2, '#3a3050').box(x + 1, 36, 1, 2, '#3a3050').box(x + 2, 32, 2, 2, '#3a3050'); },
  (p) => p.poly([[2, 39], [10, 12], [24, 5], [40, 14], [46, 39]], '#7c4b45').poly([[8, 39], [14, 16], [24, 9], [34, 17], [38, 39]], '#94503f').box(15, 20, 18, 19, W.wood).box(17, 22, 14, 17, '#241a34').box(21, 24, 6, 5, C.gold).box(36, 34, 9, 3, W.iron).oval(38, 38, 1, 1, '#3a3050').oval(43, 38, 1, 1, '#3a3050'),
  (p) => hut(p, '#e6def5', '#7a5ac0').box(33, 18, 12, 14, W.wood).box(35, 20, 8, 10, '#8fd6f5').oval(40, 23, 2, 2, C.gold).box(35, 27, 8, 3, '#7ec86a'),
  (p) => { hut(p, '#d9c2a0', '#6a7488'); for (let i = 0; i < 3; i++) p.box(33 + i * 5, 36, 4, 3, '#7c4539').map(33 + i * 5, 33, ' g g/ggg / g  ', { g: W.leaf }); },
  (p) => hut(p, '#f0c79a', '#a8393e').box(33, 30, 14, 2, W.wood).box(35, 32, 2, 8, W.bark).box(44, 32, 2, 8, W.bark).line(34, 14, 46, 30, '#5a4a40').box(33, 13, 3, 17, W.bark),
  (p) => hut(p, '#ffffff', '#e88a9a').box(33, 36, 14, 3, '#aee3f2').box(35, 36, 5, 1, '#ffffff'),
  (p) => p.box(8, 14, 32, 25, '#dfe6f5').box(6, 12, 36, 3, '#2f4a8a').box(17, 2, 14, 12, '#c9d4ec').box(15, 1, 18, 2, '#2f4a8a').oval(24, 8, 4, 4, W.paper).line(24, 8, 24, 5, C.ink).line(24, 8, 26, 8, C.ink).box(20, 25, 8, 14, W.bark).box(11, 20, 6, 6, C.gold).box(31, 20, 6, 6, C.gold),
];

// ───────── small things ─────────

const SACK = '  bb  / bccb /  rr  / cccc /ccwccc/cwcccd/cccccd/ cddd ', SACK_T = { b: '#a8794a', c: '#f0d49a', r: C.red, w: '#fff6dc', d: '#cfa365' };
const THINGS: How[] = [
  (p) => p.box(2, 5, 14, 9, W.paper).line(2, 5, 9, 10, '#cdb48a').line(15, 5, 9, 10, '#cdb48a').oval(9, 10, 1, 1, C.red),
  (p) => p.box(3, 11, 6, 4, W.iron).line(6, 11, 14, 3, W.steel, 2).oval(14, 3, 2, 2, C.red),
  (p) => p.oval(5, 9, 3, 3, W.wood).oval(13, 9, 3, 3, W.wood).oval(5, 9, 2, 2, '#dff4ff').oval(13, 9, 2, 2, '#dff4ff').box(8, 8, 2, 1, W.wood),
  (p) => p.oval(8, 9, 6, 6, '#e6c46a').oval(8, 9, 4, 4, W.wood).oval(8, 9, 3, 3, W.paper).oval(8, 9, 1, 1, W.wood).line(13, 10, 16, 16, '#e6c46a'),
  (p) => p.box(4, 5, 10, 9, '#4a4560').box(6, 8, 6, 4, C.orange).box(8, 9, 2, 3, C.gold).box(5, 14, 2, 2, '#33304a').box(11, 14, 2, 2, '#33304a').box(11, 1, 2, 4, '#6a6484'),
  (p) => p.box(3, 3, 12, 12, W.wood).box(4, 4, 10, 10, '#aee3f2').line(6, 10, 11, 5, '#ffffff').box(8, 4, 1, 10, W.wood),
  (p) => p.poly([[2, 8], [16, 8], [14, 16], [4, 16]], '#b0793f').oval(6, 7, 2, 2, W.soil).oval(10, 6, 2, 2, '#c08a4c').oval(13, 7, 2, 2, W.soil).box(3, 11, 12, 1, W.wood),
  (p) => p.box(3, 6, 12, 6, C.copper).box(5, 5, 2, 8, W.steel).box(11, 5, 2, 8, W.steel).line(15, 6, 16, 2, W.iron).box(8, 12, 2, 4, '#e6c46a').box(2, 13, 14, 2, W.iron),
  (p) => p.box(4, 8, 9, 6, W.fur).box(10, 3, 6, 6, W.fur).dot(10, 2, W.fur).dot(15, 2, W.fur).dot(12, 5, C.gold).dot(14, 5, C.gold).box(2, 4, 2, 6, W.fur).box(4, 14, 2, 2, '#ffffff').box(8, 14, 2, 2, '#ffffff').box(11, 14, 2, 2, W.fur).box(12, 8, 3, 3, '#ffffff'),
  (p) => p.oval(9, 9, 7, 7, C.copper).oval(9, 9, 5, 5, W.paper).line(9, 9, 9, 5, C.ink).line(9, 9, 12, 10, C.ink).box(7, 1, 4, 2, C.copper),
];
const GOOD: Record<string, How> = {
  whistle: (p) => p.oval(6, 10, 4, 4, C.gold).box(6, 6, 10, 4, C.gold).oval(6, 10, 1, 1, C.ink).box(12, 6, 2, 2, C.ink).line(3, 7, 2, 2, C.red), box: (p) => p.box(2, 6, 14, 9, '#a4a9b6').box(2, 4, 14, 3, '#c9cdd6').box(2, 7, 14, 1, '#626678').box(8, 6, 2, 4, C.gold),
  tent: (p) => p.poly([[1, 16], [9, 2], [17, 16]], C.orange).poly([[6, 16], [9, 8], [12, 16]], C.ink).line(9, 2, 9, 0, W.wood), bag: (p) => p.box(4, 4, 10, 12, '#4f9a6a').box(4, 4, 10, 4, '#6fc08a').box(6, 10, 6, 5, '#3f7f58').box(7, 2, 4, 2, W.wood).box(8, 7, 2, 2, C.gold).box(2, 8, 2, 6, '#3f7f58').box(14, 8, 2, 6, '#3f7f58'),
};
const GIFT: How[] = [
  (p) => p.poly([[3, 6], [15, 6], [16, 16], [2, 16]], '#f6ecd8').box(4, 4, 10, 2, '#dcc79a').box(5, 9, 8, 1, C.red).box(6, 12, 6, 1, C.blue), (p) => p.line(3, 15, 9, 9, W.pale).line(9, 9, 10, 6, W.pale).oval(12, 4, 3, 2, W.pale).dot(12, 4, W.steel),
  (p) => p.box(3, 3, 12, 13, W.paper).box(3, 3, 12, 3, C.red).map(5, 8, ' w w   /wwwww w/ wwwwww/  w w  ', { w: '#6b7fc8' }), (p) => p.box(9, 2, 1, 4, W.steel).oval(9, 10, 5, 5, '#a8794a').oval(9, 10, 4, 4, C.ink).oval(8, 10, 3, 3, '#a8794a').oval(8, 10, 2, 2, C.ink),
  (p) => p.poly([[2, 15], [4, 7], [9, 4], [15, 8], [16, 15]], '#6a6484').box(6, 8, 2, 2, W.pale).box(11, 11, 2, 1, W.pale).dot(9, 6, '#ffffff'), (p) => p.box(2, 2, 14, 14, W.wood).box(4, 4, 10, 10, '#6db4ee').oval(11, 6, 2, 2, C.gold).box(4, 11, 10, 3, '#7ec86a').box(6, 9, 3, 2, '#c8553f'),
  (p) => { p.poly([[2, 9], [16, 9], [15, 16], [3, 16]], W.wood); for (const [x, y] of [[4, 7], [8, 7], [12, 7], [6, 4], [10, 4], [8, 1]]) p.oval(x + 1, y + 1, 2, 1, W.soil); }, (p) => { p.box(4, 2, 10, 4, W.steel).box(7, 6, 4, 10, '#a9b6cc'); for (const y of [8, 11, 14]) p.box(7, y, 4, 1, W.iron); },
  (p) => { p.box(2, 2, 14, 14, W.paper).box(5, 8, 7, 4, W.fur).box(9, 5, 4, 4, W.fur); for (const x of [5, 7, 9, 11]) p.box(x, 12, 1, 2, C.blue); }, (p) => p.box(3, 1, 12, 16, W.wood).oval(9, 7, 4, 4, W.paper).line(9, 7, 9, 4, C.ink).line(9, 7, 7, 8, C.ink).box(8, 12, 2, 4, C.gold),
];
const DECOR: How[] = [
  (p) => p.box(6, 2, 6, 2, W.iron).box(5, 4, 8, 9, '#ffe9a0').box(8, 6, 2, 6, C.orange).box(4, 13, 10, 3, W.iron), (p) => p.oval(8, 10, 5, 5, '#5a86c4').box(12, 7, 4, 2, '#5a86c4').box(6, 3, 5, 2, '#3f6aa8').line(4, 6, 8, 2, '#3a3050').line(8, 2, 12, 6, '#3a3050'),
  (p) => p.box(1, 1, 16, 2, W.wood).box(2, 3, 6, 13, C.blue).box(10, 3, 6, 9, C.blue).box(10, 12, 6, 4, '#cfe6ff').box(4, 3, 1, 13, '#4f95e0').box(12, 3, 1, 9, '#4f95e0'), (p) => p.box(1, 7, 16, 2, '#a8694a').box(1, 14, 16, 2, '#a8694a').box(3, 3, 3, 4, C.red).box(7, 2, 2, 5, C.green).box(11, 4, 4, 3, C.gold).box(4, 10, 5, 4, C.blue),
  (p) => p.oval(9, 11, 7, 4, C.red).oval(9, 11, 5, 3, C.gold).oval(9, 11, 3, 2, '#5a86c4'), (p) => p.box(1, 8, 16, 3, '#b0793f').box(3, 11, 2, 5, W.wood).box(13, 11, 2, 5, W.wood).box(1, 3, 16, 2, '#b0793f').box(3, 5, 1, 3, W.wood).box(14, 5, 1, 3, W.wood),
  (p) => p.box(2, 3, 14, 12, '#f3e0b0').line(4, 12, 8, 8, C.red).line(8, 8, 13, 6, C.red).oval(7, 9, 1, 1, C.ink).oval(12, 6, 1, 1, C.ink).oval(10, 12, 1, 1, C.ink), (p) => p.poly([[5, 11], [13, 11], [12, 16], [6, 16]], C.copper).box(8, 6, 2, 5, W.leaf).oval(9, 4, 3, 3, '#ff9ab0').oval(9, 4, 1, 1, C.gold).box(5, 8, 3, 1, W.leaf).box(10, 9, 3, 1, W.leaf),
];

/** The room at the foot of the mountain, empty; things are laid into it one by one. */
const room: Paint = [320, 180, (p) => {
  p.box(0, 0, 320, 132, '#7c5566'); for (let y = 0; y < 11; y++) { p.box(0, y * 12 + 8, 320, 1, '#6d4a5c'); for (let x = (y % 2) * 14; x < 320; x += 28) p.box(x, y * 12 - 4, 1, 12, '#6d4a5c'); }
  p.box(0, 130, 320, 3, '#3a2846').box(0, 133, 320, 47, '#a8694a'); for (let y = 141; y < 180; y += 9) p.box(0, y, 320, 1, '#8a5240'); for (let i = 0; i < 18; i++) p.box((i * 53) % 320, 133 + (i % 5) * 9, 1, 9, '#8a5240');
  // The window, and the way up behind it.
  p.box(122, 30, 76, 56, '#5a3a34').box(126, 34, 68, 48, '#6db4ee').box(126, 58, 68, 24, '#8fc0e2').poly([[126, 82], [142, 62], [156, 70], [176, 46], [194, 64], [194, 82]], '#5f86b8').poly([[170, 52], [176, 46], [182, 52], [176, 55]], '#ffffff').box(159, 34, 3, 48, '#5a3a34').box(126, 57, 68, 2, '#5a3a34').box(118, 86, 84, 4, W.wood);
  p.box(20, 62, 34, 70, '#5a3a34').box(23, 65, 28, 67, W.wood).box(45, 98, 3, 4, C.gold).box(26, 70, 22, 1, '#a8694a').box(26, 100, 22, 1, '#a8694a');
  p.box(262, 74, 44, 58, '#8b7a88').box(268, 98, 32, 34, '#2a1c30').box(258, 70, 52, 5, '#a896a4').box(276, 122, 16, 6, W.bark).oval(284, 118, 6, 6, C.orange).oval(284, 120, 3, 4, C.gold);
}];
const hill: Paint = [320, 100, (p) => {
  const o = LOOKS[0], top = (x: number): number => 78 - x * 0.16 + Math.sin(x * 0.045) * 4;
  p.under(top, (x, deep) => deep < 3 || deep < 5 && x % 6 < 3 ? o.top : deep > 20 + 4 * Math.sin(x * 0.2) ? o.deep : o.rock); for (let i = 0; i < 26; i++) { const x = (i * 47) % 320; p.map(x, top(x) - 3, i % 2 ? '  c  /c c c/ ccc ' : 'c   c/ c c /  c  ', { c: o.tuft }); }
}];

const CROW = '   kkk     /  kkwkyy   /  kkkk     / kkkkkk    /kkkkkkkk   /kkkkkkk    /   y y     ', CROW_T = { k: '#2b2346', w: '#ffffff', y: C.orange };
const pin = (c: string): Paint => small(14, 14, (p) => p.oval(6.5, 6.5, 5, 5, c).oval(6.5, 6.5, 3, 3, blend(c, C.ink, 0.25)).box(4, 6, 6, 2, c).box(6, 4, 2, 6, c).dot(4, 3, '#ffffff').dot(5, 2, '#ffffff'));
const icon = (rows: string): Paint => small(16, 14, (p) => p.map(1, 1, rows, { k: C.ink }), C.cream);
export const PAINTINGS: Record<string, Paint> = {
  'sky-0': sky(0), 'sky-1': sky(1), 'sky-2': sky(2), 'sky-3': sky(3), room: room, hill: hill,
  'walker-0': walker(0), 'walker-1': walker(1), 'walker-2': walker(2), 'walker-sit': small(20, 24, (p) => { person(p, ME, 1, 5); p.box(0, 21, 20, 3, null).box(4, 19, 13, 3, '#3c3358').box(15, 18, 3, 4, W.bark); }),
  camp: small(48, 34, (p) => { p.poly([[2, 33], [18, 8], [34, 33]], C.orange).poly([[2, 33], [18, 8], [12, 33]], '#d9702a').poly([[13, 33], [18, 18], [23, 33]], C.ink).line(18, 8, 18, 3, W.wood).map(19, 2, 'rrrr/rrr/rrrr', { r: C.red }); for (const [x, y] of [[33, 25], [39, 25], [36, 18]]) p.map(x, y, SACK, SACK_T); }),
  sack: small(8, 10, (p) => p.map(1, 1, SACK, SACK_T)), slot: [8, 10, (p) => p.box(1, 2, 6, 7, '#4a3f78').box(2, 1, 4, 1, '#4a3f78').box(2, 3, 4, 5, '#2f2757')],
  crow: small(14, 11, (p) => p.map(1, 1, CROW, CROW_T)), 'crow-fly': small(18, 11, (p) => p.map(1, 1, 'kk          kk/ kkk      kkk /  kkkkkkkkkk  /   kkkkkkkk   /     kkkkyy   /      kk      ', CROW_T)), 'crow-day': small(14, 11, (p) => p.map(1, 1, CROW, { ...CROW_T, k: '#5a4a86' }), C.cream), nest: small(14, 6, (p) => p.map(1, 1, 'b  b    b  b/ bb bbbb bb /  bbbbbbbb  /   bbbbbb   ', { b: W.wood })),
  mule: small(34, 26, (p) => { p.box(6, 9, 18, 8, '#8a7a88').box(22, 4, 5, 9, '#8a7a88').box(24, 4, 8, 5, '#8a7a88').box(29, 6, 3, 3, '#c9bcc8').box(23, 1, 2, 4, '#6a5a6c').box(26, 1, 2, 4, '#6a5a6c').dot(27, 5, C.ink); for (const x of [7, 11, 19, 22]) p.box(x, 17, 2, 7, '#6a5a6c'); p.box(4, 9, 2, 8, '#4a3a50').box(9, 6, 11, 5, C.red).box(9, 10, 11, 1, C.gold); }),
  'mule-man': small(20, 24, (p) => person(p, { coat: '#5f7a4a', hair: '#8a8494', beard: '#8a8494', hat: W.wood, hatKind: 'wide' }, 1, 1)), chest: small(36, 24, (p) => p.box(2, 5, 32, 18, '#5d6272').box(4, 7, 28, 14, '#33304a').box(1, 1, 34, 4, '#c9cdd6').box(1, 5, 34, 1, '#626678').box(16, 3, 4, 4, C.gold)), sheet: small(36, 24, (p) => p.poly([[1, 23], [5, 3], [31, 3], [35, 23]], '#c8602a').box(5, 8, 26, 14, '#5a2f36').box(5, 2, 26, 2, C.orange)),
  stone: small(16, 14, (p) => p.poly([[1, 13], [3, 4], [8, 1], [13, 4], [15, 13]], '#d9d2c4').box(4, 4, 2, 1, '#ffffff')), gust: small(26, 11, (p) => p.map(1, 1, '              www       /                 w      /   wwwwwwwwwwwwww       /                         /wwwwwwwwwwwwwwwwwwww    /                    w   /        wwwww     w    /             wwwww     ', { w: '#ffffff' }), '#9cc6e8'),
  wind: small(16, 12, (p) => p.map(1, 1, '      www     /         w    / wwwwwwww     /              /wwwwwwwwwww   /           w  /   wwww   w  /       www    ', { w: '#cfe9ff' })), in: small(11, 10, (p) => p.map(1, 1, '    b    /    b    /  bbbbb  /   bbb   /    b    /         / bbbbbbb ', { b: '#8ea8dc' })), out: small(11, 10, (p) => p.map(1, 1, '    b    /   bbb   /  bbbbb  /    b    /    b    /         / bbbbbbb ', { b: '#ffb27a' })),
  'pin-copper': pin(C.copper), 'pin-gold': pin(C.gold), 'pin-silver': pin(C.silver), 'pin-none': [14, 14, (p) => p.oval(6.5, 6.5, 5, 5, '#6a5f94').oval(6.5, 6.5, 4, 4, '#2f2757')], thanks: small(14, 12, (p) => p.map(1, 1, '  rrr  rrr  / rrrrrrrrrr / rwrrrrrrrr / rrrrrrrrrr /  rrrrrrrr  /   rrrrrr   /    rrrr    /     rr     ', { r: '#ff7a8a', w: '#ffffff' })), paper: small(24, 26, (p) => { p.box(2, 2, 20, 22, W.paper).box(17, 2, 5, 5, '#dcc79a'); for (let i = 0; i < 5; i++) p.box(5, 8 + i * 3, 14 - (i * 5) % 7, 1, '#b79a72'); }),
  left: small(9, 13, (p) => p.poly([[1, 6.5], [7, 1], [7, 12]], C.ink), C.cream), bars: small(11, 12, (p) => p.box(2, 1, 3, 10, C.ink).box(6, 1, 3, 10, C.ink), C.cream), tick: small(13, 11, (p) => p.line(1, 5, 4, 8, C.green, 2).line(4, 8, 10, 1, C.green, 2)), lock: small(12, 13, (p) => p.box(2, 6, 8, 6, C.dim).box(3, 2, 6, 1, C.dim).box(3, 2, 1, 4, C.dim).box(8, 2, 1, 4, C.dim)),
  finger: small(14, 15, (p) => p.map(1, 1, '   ww       /   ww       /   ww       /   wwww     /   wwwwww   /ww wwwwwww /wwwwwwwwww /  wwwwwwww  /   wwwwwww  /   wwwwww   /   rrrrrr   /   rrrrrr   ', { w: '#ffffff', r: C.red })),
  'i-put': icon('     kkkk     /     kkkk     /     kkkk     /  kkkkkkkkkk  /   kkkkkkkk   /    kkkkkk    /     kkkk     /      kk      /              /kkkkkkkkkkkkkk'), 'i-take': icon('      kk      /     kkkk     /    kkkkkk    /   kkkkkkkk   /  kkkkkkkkkk  /     kkkk     /     kkkk     /     kkkk     /              /kkkkkkkkkkkkkk'),
  'i-rest': icon('        kkkkkk/           kk /          kk  /  kkkk   kk   /    k   kkkkkk/   k          /  kkkk        /              /kkkkkkkkkkkk  '), 'i-undo': icon('    kk        /   kkk        /  kkkkkkkkk   / kkkkkkkkkkk  /  kkkkkkkkkk  /   kkk    kkk /    kk     kk /          kkk /    kkkkkkk   /    kkkkk     '), 'i-again': icon('         kk   /  kkkkkkkkkk  / kkkkkkkkkkkk / kk      kkk  / kk      kk   /   kk      kk /  kkk      kk / kkkkkkkkkkkk /  kkkkkkkkkk  /   kk         '),
};
THINGS.forEach((f, i) => { PAINTINGS['thing-' + i] = small(19, 18, f); }); GIFT.forEach((f, i) => { PAINTINGS['gift-' + i] = small(19, 18, f); }); DECOR.forEach((f, i) => { PAINTINGS['decor-' + i] = small(19, 18, f); }); for (const k in GOOD) PAINTINGS['good-' + k] = small(19, 18, GOOD[k]);
HOST.forEach((all, i) => { PAINTINGS['host-' + i] = small(all.length > 1 ? 34 : 20, 24, (p) => all.forEach((b, k) => person(p, b, 1 + k * 15, 1))); }); HOUSE.forEach((f, i) => { PAINTINGS['house-' + i] = small(50, 41, f); });

const PLATES: Record<string, [face: string, edge: string, low: string]> = { button: ['#fff3d6', '#1d1836', '#d8bd8c'], main: ['#ff9a3d', '#1d1836', '#c8602a'], gold: ['#ffd35c', '#1d1836', '#d09a34'], dark: ['#2f2757', '#1d1836', '#241d45'], panel: ['#2a2350', '#8a7ac0', '#2a2350'], sheet: ['#3a3068', '#a99cd8', '#2f2757'], paper: ['#fff3d6', '#8a5638', '#dcc79a'], none: ['#453a72', '#1d1836', '#372e60'], green: ['#4c8f5e', '#1d1836', '#34684a'] };
export class Art {
  private readonly ctx: Ctx; private static made = new Set<string>();
  constructor(ctx: Ctx) { this.ctx = ctx; }
  has(name: string): boolean { return !!HAVE[name] || Art.made.has(name); }
  private keep(name: string, w: number, h: number, how: How): string { if (this.has(name)) return name; const p = new Pix(w, h); how(p); paint(this.ctx).write(name, p.pixels(), { width: p.w * K, height: p.h * K }); Art.made.add(name); return name; }
  get(name: string): string { const v = PAINTINGS[name]; return this.keep(name, v[0], v[1], v[2]); }
  road(way: string, look: number): string { return this.keep(`road-${look}-${way}`, 320, 180, (p) => ground(p, way, look)); }
  /** Food on the back, two by two, and the thing on top. */
  load(n: number, thing: boolean): string { return this.keep(`load-${n}-${thing ? 1 : 0}`, 12, 34, (p) => { for (let i = 0; i < n; i++) p.box(6 - (i % 2) * 5, 28 - (i >> 1) * 5, 5, 5, '#a8794a').box(6 - (i % 2) * 5, 29 - (i >> 1) * 5, 4, 3, '#f0d49a'); const y = 33 - Math.ceil(n / 2) * 5; if (thing) p.box(1, y - 7, 10, 7, '#5a86c4').box(2, y - 6, 8, 5, '#8fc0e2').box(5, y - 7, 1, 7, C.red); p.rim(C.ink); }); }
  /** A frame with stepped corners. */
  plate(kind: string, w: number, h: number): string { const X = Math.round(w / K), Y = Math.round(h / K), [face, edge, low] = PLATES[kind]; return this.keep(`plate-${kind}-${X}-${Y}`, X, Y, (p) => { p.box(0, 0, X, Y, edge).box(1, 1, X - 2, Y - 2, face).box(1, Y - 3, X - 2, 2, low); if (kind !== 'dark' && kind !== 'panel' && kind !== 'none') p.box(2, 1, X - 4, 1, blend(face, '#ffffff', 0.5)); for (const [x, y] of [[0, 0], [X - 1, 0], [0, Y - 1], [X - 1, Y - 1]] as P[]) { const a = x ? x - 1 : 1, b = y ? y - 1 : 1; p.dot(x, y, null).dot(a, y, null).dot(x, b, null).dot(a, b, edge); } }); }
}
