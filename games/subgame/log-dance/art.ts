// Every picture of Last One Dry, one name and one function each: coarse pixels, two dozen colours, a river in the
// morning. A picture of the same name in PICTURES (made later by a painter) takes the place of the drawn one.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Px } from './px';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};
export const C = { ink: '#1b1a2e', deep: '#14465e', river: '#1f7484', light: '#4fb3ac', foam: '#dff4e2', fog: '#f5e4bd', sand: '#e3bf85', hill: '#8fb295', wood: '#3a7268', pine: '#1f4d52', log: '#a5623a', bark: '#6f3d2a', cut: '#d79a57', white: '#fdf8ea', red: '#d9453c', wine: '#8c2338', yellow: '#f4b83a', ochre: '#b8741f', skin: '#f0b68a', tan: '#b9714c', blue: '#3f66b5', green: '#5aa350', violet: '#7c4b91', grey: '#8f95a5' };
/** One cell in units of the screen, and in pixels of the picture. */
export const CELL = 4, SHARP = 6;

type Draw = { w: number; h: number; draw: (p: Px) => void; k?: number; cut?: [number, number] };
const list: Record<string, Draw> = {};
const add = (name: string, w: number, h: number, draw: (p: Px) => void): void => { list[name] = { w, h, draw }; };
const hash = (x: number, y: number): number => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

// ───────── People ─────────
export type HatKind = 'cap' | 'night' | 'baker' | 'hood' | 'beret' | 'sailor' | 'band' | 'straw' | 'chef' | 'mill' | 'bowler' | 'feather' | 'board' | 'wool' | 'fur' | 'wide';
interface Look { shirt: string; line: string; pants: string; skin?: string; hair: string; hat: HatKind; a: string; b: string; wide?: number; beard?: string; plaid?: boolean; apron?: boolean; skirt?: boolean; tall?: number; mo?: boolean }
/** The sixteen in their order, then you, the second player, the old master, the girl with the hats. */
export const LOOKS: Look[] = [
  { shirt: C.yellow, line: C.ochre, pants: C.blue, hair: C.bark, hat: 'cap', a: C.green, b: C.pine, wide: 3, beard: C.bark, plaid: true, tall: 2 },
  { shirt: C.grey, line: C.wood, pants: C.wood, hair: C.white, hat: 'night', a: C.blue, b: C.white, beard: C.white, mo: true },
  { shirt: C.white, line: C.sand, pants: C.wine, hair: C.log, hat: 'baker', a: C.white, b: C.sand, wide: 2, skirt: true, apron: true },
  { shirt: C.green, line: C.pine, pants: C.bark, hair: C.log, hat: 'hood', a: C.green, b: C.pine, wide: -2, tall: -3 },
  { shirt: C.red, line: C.white, pants: C.blue, hair: C.ink, hat: 'beret', a: C.red, b: C.wine, wide: -1 },
  { shirt: C.blue, line: C.white, pants: C.white, hair: C.grey, hat: 'sailor', a: C.white, b: C.blue, beard: C.grey },
  { shirt: C.wine, line: C.ink, pants: C.ink, skin: C.tan, hair: C.ink, hat: 'band', a: C.red, b: C.white, wide: 3, apron: true, mo: true },
  { shirt: C.yellow, line: C.ochre, pants: C.green, hair: C.bark, hat: 'straw', a: C.yellow, b: C.red, plaid: true, skirt: true, wide: 1 },
  { shirt: C.blue, line: C.white, pants: C.red, hair: C.ink, hat: 'beret', a: C.blue, b: C.deep, wide: -1 },
  { shirt: C.white, line: C.grey, pants: C.grey, hair: C.log, hat: 'chef', a: C.white, b: C.grey, wide: 1, mo: true },
  { shirt: C.sand, line: C.ochre, pants: C.bark, hair: C.grey, hat: 'mill', a: C.sand, b: C.ochre, wide: 2, beard: C.grey },
  { shirt: C.grey, line: C.ink, pants: C.bark, skin: C.tan, hair: C.white, hat: 'bowler', a: C.ink, b: C.red, beard: C.white, apron: true },
  { shirt: C.wood, line: C.pine, pants: C.bark, hair: C.log, hat: 'feather', a: C.wood, b: C.red, tall: 2 },
  { shirt: C.violet, line: C.yellow, pants: C.ink, hair: C.grey, hat: 'board', a: C.ink, b: C.yellow, wide: -1, mo: true },
  { shirt: C.red, line: C.wine, pants: C.ink, skin: C.tan, hair: C.ink, hat: 'wool', a: C.light, b: C.deep, wide: 1, tall: 2, beard: C.ink, plaid: true },
  { shirt: C.deep, line: C.light, pants: C.bark, hair: C.white, hat: 'fur', a: C.log, b: C.bark, beard: C.white, mo: true, plaid: true },
  { shirt: C.red, line: C.wine, pants: C.blue, hair: C.bark, hat: 'cap', a: C.red, b: C.wine, plaid: true },
  { shirt: C.yellow, line: C.ochre, pants: C.bark, hair: C.ink, hat: 'cap', a: C.yellow, b: C.ochre, plaid: true },
  { shirt: C.wood, line: C.pine, pants: C.bark, hair: C.white, hat: 'wide', a: C.ochre, b: C.bark, beard: C.white, wide: 1 },
  { shirt: C.light, line: C.white, pants: C.violet, hair: C.ochre, hat: 'wide', a: C.white, b: C.red, wide: -3, tall: -6, skirt: true },
];
export const YOU = 16, TWO = 17, HAMMER = 18, GIRL = 19;
/** A hat; x, y is the middle of its lower edge. */
function hat(p: Px, x: number, y: number, k: HatKind, a: string, b: string): void {
  const r = (dx: number, dy: number, w: number, h: number, c: string): void => { p.rect(x + dx, y + dy, w, h, c); };
  switch (k) {
    case 'cap': r(-7, -6, 13, 6, a); r(-5, -7, 9, 1, a); r(5, -2, 5, 2, b); r(-7, -1, 12, 1, b); r(-1, -8, 2, 1, b); break;
    case 'night': r(-7, -4, 14, 4, a); p.poly([[x - 7, y - 4], [x + 7, y - 4], [x + 1, y - 11], [x - 9, y - 9]], a); r(-7, -1, 14, 2, b); p.oval(x - 11, y - 6, 2, 2, b); p.line(x - 5, y - 9, x - 10, y - 8, a, 2); break;
    case 'baker': case 'chef': p.oval(x - 4, y - 8, 4, 4, a); p.oval(x + 4, y - 8, 4, 4, a); p.oval(x, y - 10, 4, 4, a); r(-6, -6, 12, 6, a); r(-6, -2, 12, 2, k === 'chef' ? b : C.red); p.line(x - 2, y - 7, x - 2, y - 4, b); p.line(x + 3, y - 7, x + 3, y - 4, b); break;
    case 'hood': p.oval(x, y - 1, 8, 7, a); r(-8, 0, 3, 8, a); r(-8, 5, 3, 3, b); p.set(x - 2, y - 8, b); r(-3, -9, 3, 2, a); break;
    case 'beret': p.oval(x - 2, y - 4, 9, 3, a); r(-6, -2, 13, 2, b); r(-3, -9, 2, 2, b); break;
    case 'sailor': r(-7, -3, 14, 3, b); p.oval(x - 1, y - 6, 9, 3, a); p.set(x + 4, y - 2, C.yellow); p.line(x - 8, y - 1, x - 11, y + 3, b, 2); break;
    case 'band': r(-7, -4, 14, 4, a); p.line(x - 7, y - 2, x - 12, y - 4, a, 2); p.line(x - 7, y - 2, x - 11, y + 2, a, 2); for (let i = -5; i < 7; i += 4) p.set(x + i, y - 2, b); break;
    case 'straw': r(-12, -2, 24, 2, a); r(-7, -8, 14, 6, a); r(-7, -4, 14, 2, b); p.dots(x - 12, y - 8, 24, 8, C.ochre, 0.2, true); break;
    case 'mill': p.poly([[x - 8, y], [x + 8, y], [x + 6, y - 6], [x + 2, y - 9], [x - 6, y - 7]], a); r(-8, -2, 16, 2, b); break;
    case 'bowler': r(-10, -2, 20, 2, a); p.oval(x, y - 5, 7, 5, a); r(-7, -4, 14, 2, b); break;
    case 'feather': r(-10, -2, 20, 2, a); p.poly([[x - 7, y - 2], [x + 7, y - 2], [x + 4, y - 9], [x - 5, y - 8]], a); p.line(x - 5, y - 4, x - 9, y - 13, b, 2); p.set(x - 9, y - 14, C.white); break;
    case 'board': r(-6, -4, 12, 4, a); p.poly([[x - 12, y - 6], [x, y - 10], [x + 12, y - 6], [x, y - 2]], a); p.line(x, y - 6, x + 10, y - 5, b); p.line(x + 10, y - 5, x + 10, y + 1, b, 2); break;
    case 'wool': p.oval(x, y - 4, 8, 5, a); r(-8, -3, 16, 3, b); for (let i = -7; i < 8; i += 3) p.set(x + i, y - 2, a); p.oval(x, y - 10, 2, 2, C.white); break;
    case 'fur': p.oval(x, y - 5, 9, 5, a); r(-10, -3, 20, 4, b); p.dots(x - 10, y - 10, 20, 11, C.cut, 0.28, true); r(-10, 0, 3, 5, b); break;
    case 'wide': r(-12, -2, 24, 2, a); p.oval(x, y - 5, 7, 4, a); r(-7, -4, 14, 2, b); break;
  }
}
export type Pose = 'full' | 'arms' | 'one' | 'mill-0' | 'mill-1' | 'stomp' | 'ride' | 'dig' | 'fall' | 'cheer';
/** Seen from the side, looking to the right. 72 by 64 cells, the soles at 62. */
function person(p: Px, n: number, pose: Pose): void {
  const k = LOOKS[n], skin = k.skin ?? C.skin, w = 7 + (k.wide ?? 0) / 2, up = k.tall ?? 0; let lean = 0, low = 0, fa: [number, number] = [22, 62], fb: [number, number] = [33, 62], ha: [number, number] = [-9, 14], hb: [number, number] = [9, 13], mouth: 'flat' | 'open' | 'glad' = 'flat', eye = 1;
  if (pose === 'arms') { ha = [-16, 1]; hb = [16, 0]; } if (pose === 'one') { lean = -3; ha = [-15, -7]; hb = [16, 5]; fb = [37, 54]; mouth = 'open'; } if (pose === 'mill-0') { lean = -7; ha = [-13, -10]; hb = [11, 12]; fb = [39, 51]; mouth = 'open'; eye = 2; } if (pose === 'mill-1') { lean = -5; ha = [-14, 9]; hb = [14, -11]; fb = [40, 53]; mouth = 'open'; eye = 2; }
  if (pose === 'stomp') { lean = 3; ha = [-13, 4]; hb = [10, 10]; fb = [36, 50]; mouth = 'glad'; } if (pose === 'ride') { low = 5; ha = [-13, 9]; hb = [13, 9]; fa = [23, 62]; fb = [32, 62]; } if (pose === 'dig') { lean = -8; low = 3; ha = [-14, 2]; hb = [8, -2]; fb = [41, 62]; fa = [25, 62]; } if (pose === 'cheer') { ha = [-11, -15]; hb = [11, -15]; mouth = 'glad'; }
  if (pose === 'fall') { lean = -14; low = 6; ha = [-13, -12]; hb = [6, -15]; fa = [38, 44]; fb = [44, 52]; mouth = 'open'; eye = 2; }
  fa[0] += 8; fb[0] += 8; const hx = 36 + lean * 0.35, hy = 45 + low - up * 0.4, sx = 36 + lean, sy = hy - 15 - up * 0.4, neck = sx + (pose === 'ride' ? 1 : 0), limb = (x0: number, y0: number, x1: number, y1: number, c: string, t: number, bend: number): void => { const mx = (x0 + x1) / 2 + bend, my = (y0 + y1) / 2; p.line(x0, y0, mx, my, c, t); p.line(mx, my, x1, y1, c, t); };
  const boot = (x: number, y: number): void => { p.rect(x - 3, y - 4, 6, 4, C.bark); p.rect(x - 3, y - 1, 9, 2, C.ink); p.rect(x + 3, y - 2, 3, 1, C.bark); };
  // The far arm and leg first, then the body, then the near ones.
  limb(sx + w - 3, sy + 3, sx + w - 3 + hb[0], sy + 3 + hb[1], k.line === C.white ? k.shirt : k.line, 4, hb[1] > 6 ? 2 : 0); p.oval(sx + w - 3 + hb[0], sy + 3 + hb[1], 2, 2, skin);
  limb(hx + 3, hy, fb[0], fb[1] - 4, k.pants, 6, fb[1] < 60 ? 4 : 1); boot(fb[0], fb[1]); limb(hx - 3, hy, fa[0], fa[1] - 4, k.pants, 6, low ? 2 : 0); boot(fa[0], fa[1]); if (k.skirt) p.poly([[hx - w - 1, hy - 4], [hx + w + 1, hy - 4], [hx + w + 5, hy + 8], [hx - w - 5, hy + 8]], k.pants);
  const body: [number, number][] = [[sx - w, sy], [sx + w, sy], [hx + w, hy + 1], [hx - w, hy + 1]]; p.poly(body, k.shirt); const inside = new Px(72, 64); inside.poly(body, C.white); if (k.plaid) for (let y = 0; y < 64; y++) for (let x = 0; x < 72; x++) if (inside.has(x, y) && (y % 5 === 0 || (x + Math.round((y * lean) / 40)) % 5 === 0)) p.set(x, y, k.line); if (!k.plaid) for (let y = 0; y < 64; y++) for (let x = 0; x < 72; x++) if (inside.has(x, y) && (k.line === C.white ? y % 4 < 1 : !inside.has(x - 3, y))) p.set(x, y, k.line);
  if (k.apron) p.poly([[(sx + hx) / 2 - 3, sy + 5], [(sx + hx) / 2 + w, sy + 5], [hx + w, hy + 5], [hx - 4, hy + 5]], n === 2 ? C.wine : C.bark); else { p.line(sx + 2, sy, hx + 2, hy, k.pants, 2); }
  // Head.
  const x = Math.round(neck + 1 + lean * 0.2), y = Math.round(sy - 8); p.rect(x - 3, y + 5, 6, 4, skin); p.oval(x, y, 7, 7, skin); p.rect(x - 7, y - 3, 4, 7, k.hair); p.rect(x - 7, y - 6, 12, 3, k.hair); p.rect(x + 7, y, 2, 3, skin); if (k.skirt) { p.rect(x - 9, y - 2, 4, 11, k.hair); }
  if (k.beard) { p.oval(x + 1, y + 6, 6, 4, k.beard); p.rect(x - 5, y + 2, 4, 5, k.beard); } if (k.mo) p.rect(x + 1, y + 3, 7, 2, k.beard ?? k.hair); if (eye === 2) { p.oval(x + 4, y - 1, 2, 2, C.white); p.set(x + 5, y - 1, C.ink); } else { p.rect(x + 4, y - 2, 2, 3, C.ink); } if (n === 13) { p.rect(x + 2, y - 3, 6, 1, C.ink); p.rect(x + 2, y + 1, 6, 1, C.ink); p.rect(x + 7, y - 2, 1, 3, C.ink); }
  if (mouth === 'open') p.rect(x + 3, y + 4, 4, 4, C.wine); else if (mouth === 'glad') { p.rect(x + 2, y + 4, 5, 2, C.white); p.rect(x + 3, y + 6, 3, 1, C.wine); } else if (!k.mo) p.rect(x + 3, y + 5, 4, 1, C.wine); p.set(x + 1, y + 2, C.red); p.set(x + 2, y + 2, C.red);
  if (pose !== 'fall') hat(p, x - 1, y - 3, k.hat, k.a, k.b); else p.rect(x - 7, y - 7, 11, 3, k.hair);
  limb(sx - w + 2, sy + 3, sx - w + 2 + ha[0], sy + 3 + ha[1], k.shirt, 5, ha[1] > 6 ? -2 : 0); p.oval(sx - w + 2 + ha[0], sy + 3 + ha[1], 2, 2, skin); p.rim(C.ink);
}
export const POSES: Pose[] = ['full', 'arms', 'one', 'mill-0', 'mill-1', 'stomp', 'ride', 'dig', 'fall', 'cheer'];
for (let n = 0; n < 20; n++) { for (const q of n === GIRL ? (['full', 'cheer'] as Pose[]) : POSES) add(`p${n}-${q}`, 72, 64, (p) => person(p, n, q)); if (n < 18) { add('hat-' + n, 30, 22, (p) => { hat(p, 15, 18, LOOKS[n].hat, LOOKS[n].a, LOOKS[n].b); p.rim(C.ink); }); add('wet-' + n, 40, 30, (p) => { const k = LOOKS[n], s = k.skin ?? C.skin; p.oval(20, 14, 7, 7, s); p.rect(13, 7, 13, 4, k.hair); for (const x of [12, 16, 21, 25]) p.line(x, 8, x - 2, 3, k.hair, 2); p.rect(23, 12, 2, 3, C.ink); p.rect(17, 12, 2, 3, C.ink); p.rect(18, 18, 5, 2, C.wine); if (k.beard) p.rect(14, 19, 13, 3, k.beard); p.line(8, 22, 5, 11, k.shirt, 4); p.oval(5, 9, 2, 2, s); p.rim(C.ink); p.rect(0, 23, 40, 7, '#00000000'); for (let y = 22; y < 30; y++) for (let x = 0; x < 40; x++) p.d[y * 40 + x] = 0; for (let x = 2; x < 38; x++) p.set(x, 22 + (x % 6 < 3 ? 0 : 1), C.foam); for (let x = 5; x < 35; x++) p.set(x, 25, C.light); }); } }

// ───────── The log ─────────
/** Twelve turns of the log, 156 by 24 cells; one white painted line shows how fast it goes. */
export const TURNS = 12;
for (let t = 0; t < TURNS; t++) add('log-' + t, 156, 24, (p) => {
  const R = 11; for (let y = 0; y <= 2 * R; y++) { const s = (y - R) / R, a = Math.asin(Math.max(-1, Math.min(1, s))) + (t / TURNS) * Math.PI * 2, in0 = Math.round(6 * (1 - Math.sqrt(1 - s * s))); for (let x = in0; x < 156 - in0; x++) { const u = ((a / (Math.PI * 2)) % 1 + 1) % 1, row = Math.floor(u * 22), g = hash(Math.floor((x + row * 7) / 9), row), side = x < in0 + 5 || x > 150 - in0; let c = s < -0.55 ? C.cut : s > 0.5 ? C.bark : C.log; if (g > 0.72) c = s > 0.3 ? C.ink : C.bark; if (g < 0.1 && s < 0.4) c = C.cut; if (side) c = s < -0.3 ? C.sand : s > 0.5 ? C.ochre : C.cut; if (u < 0.085) c = s > 0.6 ? C.grey : C.white; if (u > 0.5 && u < 0.56 && !side && (x + 6) % 26 < 13) c = s > 0.6 ? C.wine : C.red; p.set(x, y + 1, c); } } p.rim(C.ink);
});

// ───────── River and banks: morning, noon, evening, the night of the feast ─────────
const TIME = [[C.fog, C.sand, C.hill, C.wood, C.pine], ['#9fd8d6', C.fog, C.hill, C.green, C.wood], ['#f0935a', C.yellow, C.wine, '#5c2b4a', C.ink], ['#22264e', '#3b3a72', '#2b3562', C.pine, C.ink]];
TIME.forEach(([sky, low, hill, tree, dark], n) => add('bank-' + n, 252, 84, (p) => {
  p.rect(0, 0, 252, 84, sky); p.dots(0, 18, 252, 50, low, (_, y) => (y - 16) / 40); if (n === 0) p.oval(60, 26, 9, 9, C.white); if (n === 1) { for (const [x, y] of [[40, 16], [150, 10], [214, 24]]) { p.oval(x, y, 13, 4, C.white); p.oval(x + 6, y - 4, 7, 4, C.white); } } if (n === 2) p.oval(172, 40, 15, 15, C.yellow); if (n === 3) { p.oval(200, 18, 8, 8, C.fog); for (let i = 0; i < 40; i++) p.set(hash(i, 3) * 252, hash(i, 9) * 40, C.fog); }
  for (let x = 0; x < 252; x++) { const h = 50 - 9 * Math.sin(x / 31 + n) - 5 * Math.sin(x / 13 + n * 2); p.rect(x, Math.round(h), 1, 40, hill); } for (let i = 0; i < 34; i++) { const x = i * 7.6 + hash(i, n) * 5, h = 16 + hash(i, n + 5) * 15, b = 74, w = h * 0.24; for (let j = 0; j < 3; j++) p.poly([[x, b - h + j * h * 0.25], [x + w * (0.55 + j * 0.26), b - h * 0.55 + j * h * 0.27], [x - w * (0.55 + j * 0.26), b - h * 0.55 + j * h * 0.27]], i % 3 ? tree : dark); p.rect(Math.round(x), b - 2, 2, 5, dark); } p.rect(0, 74, 252, 10, dark); p.dots(0, 72, 252, 5, tree, 0.5); for (let x = 0; x < 252; x += 1) if (hash(x, 77) > 0.6) p.set(x, 73, tree);
  if (n === 0) p.dots(0, 60, 252, 18, C.fog, (x, y) => 0.55 - Math.abs(y - 69) / 14 + 0.12 * Math.sin(x / 17)); if (n === 3) for (let i = 0; i < 13; i++) { const x = 8 + i * 19, y = 50 + Math.round(5 * Math.sin((i % 4) * 1.57) ** 2); p.oval(x, y, 2, 3, i % 2 ? C.red : C.yellow); p.line(x, y - 4, x + 19, 46, C.sand); } if (n > 1) for (let i = 0; i < 26; i++) { const x = 4 + i * 9.7 + hash(i, 1) * 4, c = [C.red, C.yellow, C.light, C.white, C.green][i % 5]; p.rect(x, 70, 5, 6, c); p.oval(x + 2, 67, 2, 2, C.skin); }
}));
const WATER = [[C.river, C.light, C.deep], ['#2a8f9e', C.foam, C.river], ['#8f4468', C.yellow, '#5c2b4a'], ['#1d3560', '#6f8fd0', C.ink]];
WATER.forEach(([mid, hi, low], n) => { for (const f of [0, 1]) add(`water-${n}-${f}`, 252, 64, (p) => { p.rect(0, 0, 252, 64, mid); p.dots(0, 10, 252, 54, low, (_, y) => (y - 8) / 62); for (let i = 0; i < 74; i++) { const y = 2 + Math.floor((i / 74) * 60), l = 5 + hash(i, 4) * (5 + y * 0.3), x = hash(i, 8) * 252 + f * 4; p.rect(Math.round(x), y, Math.round(l), 1, i % 4 ? hi : C.foam); } p.rect(0, 0, 252, 1, C.foam); }); });
add('wake', 170, 10, (p) => { for (let x = 0; x < 170; x++) { const h = Math.round(2 + 2 * hash(Math.floor(x / 5), 3)); p.rect(x, 4 - Math.min(3, h), 1, h, C.foam); if (hash(x, 6) > 0.5) p.set(x, 7, C.light); } });
for (const f of [0, 1, 2]) add('splash-' + f, 70, 50, (p) => { const n = [9, 13, 8][f], r = [12, 24, 31][f]; for (let i = 0; i < n; i++) { const a = Math.PI * (0.12 + (0.76 * i) / (n - 1)), h = r * (0.7 + 0.5 * hash(i, f)), x = 35 + Math.cos(a) * h * 0.95, y = 44 - Math.sin(a) * h * [1, 1.35, 1.1][f]; if (f < 2) p.line(35 + Math.cos(a) * 9, 44, x, y, i % 2 ? C.foam : C.light, f ? 4 : 5); p.oval(x, y, 3 - f * 0.6, 3 - f * 0.6, C.white); } p.oval(35, 45, [14, 24, 32][f], 3, C.foam); p.oval(35, 45, [9, 18, 25][f], 2, C.light); });
add('drop', 9, 11, (p) => { p.poly([[4.5, 0], [8, 6], [1, 6]], C.foam); p.oval(4, 6, 3, 3, C.foam); p.rect(5, 6, 2, 2, C.light); p.rim(C.deep); });

// ───────── The three things one can do ─────────
const HUE = [C.red, C.yellow, C.blue];
const boot = (p: Px, x: number, y: number, c: string): void => { p.rect(x, y, 7, 9, c); p.rect(x, y + 6, 13, 5, c); p.rect(x - 1, y + 10, 15, 2, C.ink); p.rect(x, y, 7, 2, C.white); };
const move = (p: Px, n: number): void => { if (n === 0) { boot(p, 7, 10, C.white); p.rect(12, 0, 3, 4, C.white); p.poly([[9, 4], [18, 4], [13.5, 9]], C.white); p.line(2, 24, 6, 22, C.white); p.line(23, 22, 26, 24, C.white); } if (n === 1) { boot(p, 1, 5, C.white); boot(p, 13, 5, C.white); for (let x = 1; x < 27; x++) p.rect(x, 21 + Math.round(1.4 * Math.sin(x * 0.75)), 1, 2, C.white); } if (n === 2) { p.poly([[14, 3], [21, 7], [16, 16], [23, 20], [20, 24], [6, 15]], C.white); p.poly([[6, 14], [21, 23], [19, 26], [4, 17]], C.ink); p.line(2, 10, 9, 3, C.white, 2); p.poly([[1, 6], [1, 13], [8, 12]], C.white); } };
for (const n of [0, 1, 2]) { add('m' + n, 28, 28, (p) => { move(p, n); p.rim(C.ink); }); add('tile-' + n, 30, 30, (p) => { p.rect(1, 0, 28, 30, HUE[n]); p.rect(0, 1, 30, 28, HUE[n]); p.rect(1, 26, 28, 3, [C.wine, C.ochre, C.deep][n]); const q = new Px(28, 28); move(q, n); p.put(q, 1, 1); }); }
add('hidden', 30, 30, (p) => { p.rect(1, 0, 28, 30, C.grey); p.rect(0, 1, 30, 28, C.grey); p.rect(1, 26, 28, 3, C.ink); p.rect(11, 6, 8, 3, C.white); p.rect(17, 8, 3, 6, C.white); p.rect(13, 13, 4, 5, C.white); p.rect(13, 20, 4, 3, C.white); });
add('beats', 10, 12, (p) => { p.poly([[1, 0], [9, 6], [1, 12]], C.wine); });
add('lamp-0', 14, 14, (p) => { p.oval(6.5, 6.5, 5, 5, C.bark); p.rim(C.ink); }); add('lamp-1', 14, 14, (p) => { p.oval(6.5, 6.5, 5, 5, C.yellow); p.oval(5, 5, 1, 1, C.white); p.rim(C.ink); }); add('lamp-2', 14, 14, (p) => { p.oval(6.5, 6.5, 5, 5, C.red); p.oval(5, 5, 1, 1, C.white); p.rim(C.ink); });

// ───────── Things from the bank ─────────
add('g-sandals', 30, 24, (p) => { for (const x of [4, 17]) { p.oval(x + 4, 12, 4, 9, C.yellow); p.dots(x, 2, 10, 20, C.ochre, 0.4, true); p.line(x + 4, 8, x + 1, 14, C.red, 2); p.line(x + 4, 8, x + 7, 14, C.red, 2); } p.rim(C.ink); }); add('g-spikes', 30, 24, (p) => { p.rect(6, 2, 9, 13, C.log); p.rect(6, 10, 18, 7, C.log); p.rect(5, 16, 20, 2, C.bark); p.rect(6, 2, 9, 2, C.sand); for (let x = 7; x < 25; x += 4) p.poly([[x - 1, 18], [x + 2, 18], [x + 0.5, 23]], C.grey); p.rim(C.ink); }); add('g-pole', 30, 24, (p) => { p.line(3, 21, 26, 3, C.cut, 3); p.line(3, 22, 26, 4, C.ochre); p.rect(24, 1, 4, 4, C.grey); p.line(27, 3, 24, 8, C.grey, 2); p.rim(C.ink); });
add('peg', 12, 12, (p) => { p.rect(4, 2, 4, 6, C.cut); p.rect(3, 6, 6, 4, C.ochre); p.rim(C.ink); }); add('band', 26, 9, (p) => { p.rect(1, 2, 24, 5, C.yellow); p.rect(1, 4, 24, 1, C.red); p.rim(C.ink); }); add('tick', 14, 12, (p) => { p.line(2, 6, 5, 9, C.green, 3); p.line(5, 9, 11, 2, C.green, 3); p.rim(C.ink); }); add('finger', 18, 22, (p) => { p.rect(6, 1, 4, 12, C.white); p.rect(3, 10, 13, 9, C.white); p.rect(1, 9, 3, 6, C.white); p.line(11, 9, 11, 13, C.grey); p.line(14, 10, 14, 13, C.grey); p.rim(C.ink); });
add('b-pause', 18, 18, (p) => { p.rect(1, 1, 16, 16, C.white); p.rect(5, 5, 3, 8, C.ink); p.rect(10, 5, 3, 8, C.ink); p.rim(C.ink); }); add('b-back', 18, 18, (p) => { p.rect(1, 1, 16, 16, C.white); p.poly([[11, 4], [11, 14], [5, 9]], C.ink); p.rim(C.ink); }); add('hand', 8, 10, (p) => { p.poly([[0, 0], [8, 5], [0, 10]], C.red); });
/** Inside the hut: planks, a window on the river. */
add('hut', 252, 140, (p) => { for (let y = 0; y < 140; y++) for (let x = 0; x < 252; x++) { const b = Math.floor(y / 14), g = hash(Math.floor((x + b * 31) / 17), y); p.set(x, y, y % 14 === 13 ? C.ink : y % 14 === 0 ? C.log : g > 0.84 ? '#5c3224' : C.bark); } for (let b = 0; b < 10; b++) p.rect((b * 83 + 30) % 252, b * 14, 1, 13, C.ink); p.rect(0, 126, 252, 14, '#4a2a20'); });
/** The first page: the river, a big sun, and nobody yet. */
add('cover', 209, 118, (p) => { const b = new Px(252, 84); list['bank-0'].draw(b); p.put(b, -20, -18); const w = new Px(252, 64); list['water-0-0'].draw(w); p.put(w, -10, 64); const l = new Px(156, 24); list['log-1'].draw(l); p.put(l, 26, 82); const a = new Px(72, 64), c = new Px(72, 64); person(a, YOU, 'dig'); person(c, 0, 'mill-0'); p.put(a, 28, 21); p.put(c, 104, 21, true); const h = new Px(170, 10); list.wake.draw(h); p.put(h, 19, 102); }); list.cover.k = 8; list.cover.cut = [1672, 941];

export const PICTURE_NAMES = Object.keys(list);
export function drawing(name: string): { bytes(): { width: number; height: number; data: Uint8ClampedArray } } { const l = list[name], p = new Px(l.w, l.h); l.draw(p); return { bytes: () => (l.cut ? p.bytes(l.k!, ...l.cut) : p.bytes(l.k ?? (l.w > 200 ? 4 : SHARP))) }; }
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].w * CELL, height: list[name].h * CELL });
const made = new Set<string>();
/** Makes sure that these pictures exist; draws the ones that no painter has made. */
export function need(ctx: Ctx, names: string[]): void { const tool = paint(ctx); for (const n of names) if (list[n] && !PICTURES[n] && !made.has(n)) { tool.write(n, drawing(n).bytes(), sizeOf(n)); made.add(n); } }
