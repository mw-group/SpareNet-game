// Every picture of the game. Each has a name: if FILES holds a picture of that name it is used, otherwise it is painted here (deco.ts).
// A poster of the twenties: burgundy, ink green and ivory, everything built from fans, steps and arches, each shape split into a light and a dark half, thin gold lines.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { both, box, circle, curve, cut, join, line, oval, Pic, poly, rgb, ringed, type Pattern, type Shape } from './deco';

/** Finished picture files by name, e.g. { title: 'pics/title.jpg' }. Empty for now: everything is painted. */
export const FILES: Record<string, string> = {};

export const WINE = '#5b1628', DEEP = '#2c0b17', GOLD = '#dcb258', CREAM = '#f7eed8', INK = '#2a1219', PINE = '#12463d', ROSE = '#b23a48';
export const W = 720, H = 1280, FULLW = 980, FULLH = 1700;
/** Black, blue, green, red, yellow, white. */
export const HUES = ['#2b2833', '#2b62b4', '#2d8a5a', '#cb312e', '#ecbb2c', '#f8f3e6'];
const SECOND = ['#6a6676', '#8db8ee', '#8fd3a4', '#f08d78', '#a8650f', '#b9a98a'];

const rim = (c: string, w = 3): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: CREAM, color2: '#eddcb6', radius: 6, edge: 5, edgeColor: '#a87a2c', gloss: 0, highlight: 0, border: rim(GOLD, 3), text: { size: 30, color: INK } },
  buttons: {
    primary: { color: '#d8a844', color2: '#c08c2c', edgeColor: '#6d4a12', border: rim('#ffe6a8', 3), text: { color: INK } },
    dark: { color: '#3d1020', color2: '#2c0b17', edgeColor: '#16050b', text: { color: CREAM } },
    dull: { color: '#7a5661', color2: '#6b4a55', edgeColor: '#3a1c26', border: rim('#92707a', 3), text: { color: '#cdb6ae' } },
  },
  panel: { color: '#f7eed8', color2: '#eedfbe', radius: 6, edge: 0, highlight: 0, border: rim(GOLD, 3) },
  panels: {
    card: { color: '#f7eed8', color2: '#eedfbe', radius: 6, highlight: 0, edge: 0, border: rim(GOLD, 4) },
    now: { color: '#fff7dc', color2: '#ffe9ac', radius: 6, highlight: 0, edge: 0, border: rim('#e0453b', 6) },
    done: { color: '#ecd292', color2: '#dcb866', radius: 6, highlight: 0, edge: 0, border: rim('#8d6320', 3) },
    dark: { color: '#200811ee', color2: '#200811ee', radius: 6, highlight: 0, edge: 0, border: rim('#8d6a30', 2) },
    shut: { color: '#471221', color2: '#3a0e1b', radius: 6, highlight: 0, edge: 0, border: rim('#7a4a3a', 3) },
    cell: { color: '#fdf7e6', color2: '#f3e7c8', radius: 6, highlight: 0, edge: 0, border: rim('#c49a48', 2) },
    in: { color: '#1c5a4eee', color2: '#12463dee', radius: 6, highlight: 0, edge: 0, border: rim(GOLD, 3) },
    out: { color: '#46303bee', color2: '#33202aee', radius: 6, highlight: 0, edge: 0, border: rim('#a58a8a', 3) },
    chip: { color: CREAM, color2: '#eddcb6', radius: 4, highlight: 0, edge: 0, border: rim(GOLD, 2) },
    veil: { color: '#1a060ee8', color2: '#1a060ee8', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: INK }, text: { color: INK } },
};

type Draw = (p: Pic) => void;
const PICS: Record<string, { size: [number, number]; draw: Draw; k: number; mid: [number, number] }> = {};
const add = (name: string, w: number, h: number, draw: Draw, k = 2, mid: [number, number] = [0, 0]): void => { PICS[name] = { size: [w, h], draw: draw, k: k, mid: mid }; };

const mirror = (s: Shape): Shape => join([s, { d: (x, y) => s.d(-x, y), box: [-s.box[2], s.box[1], -s.box[0], s.box[3]] }]);
const right = (x: number): Shape => ({ d: (a) => x - a, box: [x, -900, 900, 900] });
/** A flat shape with a thin gold line; its right side from `split` on is a tone darker. */
const deco = (p: Pic, s: Shape, c: string, o: { line?: number; ink?: string; pattern?: Pattern; split?: number | null } = {}): Pic => {
  p.cel(s, c, { line: o.line ?? 2.6, ink: o.ink ?? GOLD, pattern: o.pattern, shade: 0 });
  if (o.split !== null) { const g: Shape = { d: (x, y) => s.d(x, y) + (o.line ?? 2.6), box: s.box }; p.fill(both(g, right(o.split ?? 0)), '#12040a', 0.17); }
  return p;
};
const gold = (p: Pic, pts: [number, number][], w = 1.6, c = GOLD): Pic => p.fill(line(pts, w), c);
const mod = (a: number, b: number): number => ((a % b) + b) % b, step = (v: number): number => Math.max(0, Math.min(1, v + 0.5));

// ───────── People: 150 wide, 330 high, everything at the same place for everybody ─────────

export const PW = 170, PH = 340;
/** Which part of the body a finger touches: hat, top, trousers, pattern, shoes, hand (x, y down). */
export const SPOTS: [number, number][] = [[0, -138], [-8, -22], [-4, 66], [0, 30], [0, 128], [62, 14]];
const TONE = ['#f3cfa6', '#e2ab7c', '#b97b52', '#7d4c33'];
const TORSO = poly([[-22, -64], [22, -64], [47, -54], [36, 26], [-36, 26], [-47, -54]], 2), ARMS = join([line([[-43, -48], [-56, 12]], 11, 9), line([[43, -48], [60, -16], [58, 10]], 11, 9)]);
const LEGS = join([poly([[-36, 22], [2, 22], [-4, 122], [-34, 122]], 1), poly([[36, 22], [-2, 22], [4, 122], [34, 122]], 1)]);
const PATTERN: ((x: number, y: number) => number)[] = [() => 0, (x) => step(2.4 - Math.abs(mod(x, 13) - 6.5)), (x, y) => { const r = Math.floor(y / 13), u = mod(x + mod(r, 2) * 7.5, 15) - 7.5, v = mod(y, 13) - 6.5; return step(3.6 - Math.hypot(u, v)); }, (x, y) => (Math.max(step(2 - Math.abs(mod(x, 17) - 8.5)), step(2 - Math.abs(mod(y, 17) - 8.5))) + (mod(x, 34) < 17 !== mod(y, 34) < 17 ? 0.35 : 0)) / 1.35];
const cloth = (c: number, k: number): Pattern => ({ color: SECOND[c], at: PATTERN[k] });
/** Each colour carries its own small sign, for eyes that do not tell colours apart. */
const badge = (p: Pic, c: number, x: number, y: number, r = 7): void => {
  const ink = c === 0 || c === 1 || c === 2 || c === 3 ? CREAM : INK, d = (s: Shape): Pic => p.fill(s, ink);
  p.fill(circle(x, y, r + 3), HUES[c]); p.fill(ringed(circle(x, y, r + 3), 0.8), ink);
  if (c === 0) d(box(x, y, r * 1.1, r * 1.1)); if (c === 1) { d(line([[x - r * 0.7, y - 2], [x, y + 2], [x + r * 0.7, y - 2]], 1.6)); } if (c === 2) d(oval(x, y, r * 0.4, r * 0.8));
  if (c === 3) d(poly([[x, y - r * 0.8], [x + r * 0.6, y], [x, y + r * 0.8], [x - r * 0.6, y]])); if (c === 4) d(poly([[x, y - r * 0.7], [x + r * 0.7, y + r * 0.5], [x - r * 0.7, y + r * 0.5]])); if (c === 5) d(ringed(circle(x, y, r * 0.5), 1.1));
};
for (let t = 0; t < 4; t++) add('skin' + t, PW, PH, (p) => { p.cel(join([box(0, -68, 16, 24, 2), circle(-57, 18, 9), circle(58, 16, 9)]), TONE[t], { line: 2.2, ink: GOLD, shade: 0 }); p.cel(mirror(box(19, 124, 15, 30, 4)), TONE[t], { line: 2.2, ink: GOLD, shade: 0 }); }, 1.7);
for (let c = 0; c < 6; c++) for (let k = 0; k < 4; k++) {
  add(`t${c}-${k}`, PW, 110, (p) => { deco(p, ARMS, HUES[c], { pattern: cloth(c, k), split: 48 }); deco(p, TORSO, HUES[c], { pattern: cloth(c, k) }); deco(p, poly([[-20, -65], [20, -65], [0, -38]], 1), c === 5 ? '#d8cbb0' : CREAM, { line: 2, split: 0 }); gold(p, [[0, -38], [0, 26]], 1.3); badge(p, c, -22, -14); }, 1.7, [0, -19]);
  add(`l${c}-${k}`, 90, 106, (p) => { deco(p, LEGS, HUES[c], { pattern: cloth(c, k), split: 18 }); badge(p, c, -19, 62); }, 1.7, [0, 72]);
}
const HAT: Draw[] = [
  (p) => { deco(p, poly(curve([[-32, -112], [-31, -136], [0, -150], [31, -136], [32, -112]], 6), 1), '#6d4a8c'); deco(p, oval(0, -111, 48, 8), '#6d4a8c'); deco(p, box(0, -119, 62, 9), GOLD, { line: 1.6, ink: INK }); },
  (p) => { deco(p, poly([[-31, -110], [-3, -168], [3, -168], [31, -110]], 1), '#1f7f86'); deco(p, oval(0, -110, 40, 8), '#1f7f86'); for (const y of [-122, -138, -152]) gold(p, [[-(y + 168) * 0.5, y], [(y + 168) * 0.5, y]], 1.4); },
  (p) => { for (const [x, y, r] of [[-22, -112, 11], [22, -112, 11], [0, -118, 17]]) { for (let i = 0; i < 6; i++) p.cel(circle(x + Math.cos(i * 1.047) * r * 0.75, y + Math.sin(i * 1.047) * r * 0.75, r * 0.55), '#f29ab0', { line: 1.8, ink: '#8e2b4a', shade: 0 }); p.fill(circle(x, y, r * 0.38), GOLD); } },
];
HAT.forEach((d, i) => add('hat' + (i + 1), 104, 80, d, 2, [0, -134]));
add('shoe0', 110, 56, (p) => deco(p, mirror(poly(curve([[8, 120], [30, 120], [50, 134], [52, 144], [8, 144]], 4), 1)), '#7a3b1e', { split: 60 }).fill(mirror(line([[10, 142], [50, 142]], 1.6)), INK), 2, [0, 124]);
add('shoe1', 110, 80, (p) => { deco(p, mirror(join([box(21, 104, 32, 60, 3), poly(curve([[5, 124], [36, 122], [54, 134], [55, 146], [5, 146]], 4), 1)])), '#3f7d6d', { split: 60 }); deco(p, mirror(box(21, 78, 36, 11, 2)), GOLD, { line: 1.6, ink: INK, split: null }); }, 2, [0, 112]);
add('shoe2', 110, 56, (p) => { p.cel(mirror(poly(curve([[10, 126], [30, 124], [46, 136], [46, 142], [10, 142]], 4), 1)), TONE[0], { line: 1.8, ink: GOLD, shade: 0 }); for (const [a, b] of [[14, 40], [26, 46]]) p.fill(mirror(line([[a, 138], [(a + b) / 2, 125], [b, 139]], 2.6)), '#c9302f'); p.fill(mirror(box(28, 144, 44, 5, 2)), '#8a5a2c'); }, 2, [0, 124]);
const HELD: Draw[] = [
  (p) => { p.cel(line([[60, -8], [60, 118]], 3), '#8a5a2c', { line: 1.4, ink: GOLD, shade: 0 }); p.fill(ringed(both(circle(67, -10, 8), { d: (_x, y) => y + 8, box: [50, -30, 90, -8] }), 2), GOLD); deco(p, poly([[50, 18], [70, 18], [63, 104], [57, 104]], 1), '#3b4fa8', { split: 60 }); },
  (p) => { for (let i = 0; i < 7; i++) { const a = -2.75 + i * 0.36; deco(p, poly([[56, 16], [56 + Math.cos(a) * 46, 16 + Math.sin(a) * 46], [56 + Math.cos(a + 0.36) * 46, 16 + Math.sin(a + 0.36) * 46]], 0.5), i % 2 ? '#f0c2a0' : '#e27a5b', { line: 1.6, split: null }); } p.fill(circle(56, 15, 4), GOLD); },
  (p) => { deco(p, poly([[42, -8], [74, -8], [60, 36]], 1), CREAM, { split: 59 }); for (const [x, y, c] of [[44, -16, '#fdf7e6'], [58, -26, '#f29ab0'], [72, -15, '#fdf7e6'], [58, -10, '#ecbb2c']] as [number, number, string][]) { p.cel(circle(x, y, 10), c, { line: 1.8, ink: '#2d6b3c', shade: 0 }); p.fill(circle(x, y, 3), '#b5651d'); } },
  (p) => { for (const [x, y] of [[-57, 20], [58, 18]]) { p.cel(join([circle(x, y, 12), box(x, y - 12, 17, 16, 3), line([[x + (x < 0 ? 10 : -10), y - 3], [x + (x < 0 ? 14 : -14), y + 6]], 3)]), '#f4eee0', { line: 2.4, ink: '#7a5a9c', shade: 0 }); p.fill(box(x, y - 16, 20, 5, 2), '#7a5a9c'); } },
];
HELD.forEach((d, i) => add('hold' + (i + 1), PW, i === 0 ? 150 : 90, d, 1.8, [0, i === 0 ? 50 : -2]));

// Heads. The hair of each friend tells her or him apart, with a hat or without.
const headBase = (p: Pic, t: number): void => { p.cel(oval(0, -92, 26, 29), TONE[t], { line: 2.4, ink: GOLD, shade: 0 }); p.fill(both(oval(0, -92, 24, 27), right(0)), '#12040a', 0.1); };
const eye = (p: Pic, o: { shut?: boolean; mono?: boolean; glasses?: boolean; brow?: number } = {}): void => { for (const s of [-1, 1]) { if (o.shut) gold(p, [[s * 10 - 5, -93], [s * 10, -90], [s * 10 + 5, -93]], 1.5, INK); else p.fill(circle(s * 10, -93, 2.8), INK); gold(p, [[s * 10 - 5, -101 + (o.brow ?? 0) * s], [s * 10 + 5, -101 - (o.brow ?? 0) * s]], 1.2, INK); if (o.glasses) p.fill(ringed(circle(s * 10, -93, 8), 1.2), INK); } if (o.glasses) gold(p, [[-3, -93], [3, -93]], 1.2, INK); if (o.mono) { p.fill(ringed(circle(10, -93, 8), 1.4), GOLD); gold(p, [[17, -88], [22, -66]], 1, GOLD); } gold(p, [[0, -91], [-3, -83], [1, -82]], 1.1, INK); };
const mouth = (p: Pic, c = '#b3262e', w = 6): void => { p.fill(poly(curve([[-w, -75], [0, -77], [w, -75], [0, -71]], 4)), c); };
const hair = (p: Pic, pts: [number, number][], c: string): Pic => p.cel(poly(curve(pts, 5), 1), c, { line: 2.2, ink: GOLD, shade: 0 });
const bob = (p: Pic, c: string, long = -70): void => { hair(p, [[-31, long], [-33, -100], [-18, -122], [0, -125], [18, -122], [33, -100], [31, long], [22, long], [23, -98], [8, -108], [-14, -106], [-23, -98], [-22, long]], c); };
const cap = (p: Pic, c: string, side = 0): void => { hair(p, [[-28, -92], [-28, -108], [-12, -124], [8, -124], [26, -112], [28, -92], [22, -102], [10 + side, -110], [-10 + side, -108], [-22, -100]], c); };
const head = (name: string, d: Draw): void => add(name, 90, 90, d, 2.2, [0, -96]);
const FACES: [number, (p: Pic) => void][] = [
  [0, (p) => { bob(p, '#7a1f2c', -66); eye(p); mouth(p, '#d0202c', 7); p.fill(circle(-16, -84, 4), '#e88a7a', 0.6); }], [1, (p) => { cap(p, '#4b2b1c'); eye(p); mouth(p, '#a65a48'); p.cel(poly(curve([[-16, -78], [0, -84], [16, -78], [0, -76]], 4)), '#4b2b1c', { line: 1, shade: 0 }); }],
  [0, (p) => { for (const s of [-1, 1]) p.cel(circle(s * 32, -84, 9), '#e2b13c', { line: 2, shade: 0, ink: GOLD }); cap(p, '#e2b13c'); eye(p); mouth(p, '#d0655a', 5); for (const x of [-15, 15]) p.fill(circle(x, -82, 1.4), '#b5651d'); }], [2, (p) => { cap(p, '#e9e4da'); eye(p, { brow: 1 }); hair(p, [[-22, -84], [0, -80], [22, -84], [16, -62], [0, -52], [-16, -62]], '#e9e4da'); }],
  [2, (p) => { bob(p, '#1d1b28', -82); eye(p); mouth(p); p.fill(circle(-31, -78, 4), '#2d8a5a'); p.fill(circle(31, -78, 4), '#2d8a5a'); }], [2, (p) => { bob(p, '#1d1b28', -82); eye(p); mouth(p); p.fill(circle(-31, -78, 4), CREAM); p.fill(circle(31, -78, 4), CREAM); }],
  [0, (p) => { for (const s of [-1, 1]) hair(p, [[s * 24, -100], [s * 38, -106], [s * 36, -84], [s * 24, -84]], '#cfcbd2'); eye(p, { glasses: true }); mouth(p, '#a65a48', 5); }], [1, (p) => { for (const [x, y] of [[-22, -104], [-12, -118], [4, -122], [18, -114], [27, -100]]) p.cel(circle(x, y, 11), '#c25a26', { line: 2, shade: 0, ink: GOLD }); eye(p); mouth(p, '#d0655a'); for (const x of [-16, -12, 12, 16]) p.fill(circle(x, -82, 1.5), '#8a3a1c'); }],
  [0, (p) => { hair(p, [[-29, -88], [-30, -110], [-10, -124], [18, -122], [32, -106], [30, -84], [22, -100], [4, -108], [-18, -104]], '#b9b4c4'); p.cel(circle(24, -120, 11), '#b9b4c4', { line: 2, shade: 0, ink: GOLD }); eye(p, { shut: true }); mouth(p, '#a3203a', 6); p.fill(circle(-27, -78, 3), GOLD); }], [3, (p) => { cap(p, '#17121a'); eye(p); mouth(p, '#6e2b22', 7); hair(p, [[-20, -76], [0, -72], [20, -76], [12, -62], [-12, -62]], '#17121a'); }],
  [1, (p) => { eye(p, { brow: -1.5 }); mouth(p, '#a65a48', 7); p.fill(oval(-10, -112, 7, 3), '#ffffff', 0.5); for (const s of [-1, 1]) p.cel(circle(s * 27, -90, 5), TONE[1], { line: 1.8, shade: 0, ink: GOLD }); }], [3, (p) => { bob(p, '#2a1a18', -74); eye(p); mouth(p, '#c04a4a'); p.fill(circle(18, -106, 5), '#ecbb2c'); }],
  [0, (p) => { hair(p, [[-29, -66], [-34, -100], [-16, -124], [10, -124], [22, -114], [-2, -108], [-20, -98], [-22, -72]], '#2b2540'); eye(p, { shut: true, brow: 2 }); mouth(p, '#a65a48', 4); }], [2, (p) => { cap(p, '#4a4450', 4); eye(p, { mono: true }); mouth(p, '#7d3a30', 6); gold(p, [[-12, -79], [12, -79]], 2.2, '#4a4450'); }],
];
FACES.forEach(([t, d], i) => head('h' + i, (p) => { headBase(p, t); d(p); }));
export const TONES = FACES.map((f) => f[0]);
const GUESTS: [number, string, number][] = [[0, '#8a5a2c', 0], [1, '#2b2833', 1], [3, '#17121a', 0], [0, '#d79a3c', 1], [2, '#3a2420', 0], [1, '#8d8a96', 1], [0, '#5b2a1c', 0], [2, '#17121a', 1]];
GUESTS.forEach(([t, c, k], i) => head('g' + i, (p) => { headBase(p, t); if (k) bob(p, c, -80 + (i % 3) * 5); else cap(p, c, i % 4); eye(p); mouth(p, k ? '#b3262e' : '#a65a48', 5); }));
export const GUEST_TONES = GUESTS.map((g) => g[0]);
// The doorman: a long coat with two rows of buttons, a flat cap, and a face that gives nothing away.
const porter = (name: string, d: Draw, c1 = '#8c1f33'): void => add(name, 190, 340, (p) => {
  deco(p, mirror(box(17, 120, 26, 60, 2)), INK, { split: 18 }); deco(p, mirror(poly(curve([[5, 138], [32, 138], [42, 150], [5, 150]], 3), 1)), INK, { split: 60 });
  deco(p, mirror(line([[46, -52], [58, 0], [50, 40]], 12, 10)), c1, { split: 48 }); p.cel(mirror(circle(50, 46, 10)), CREAM, { line: 2, ink: GOLD, shade: 0 });
  deco(p, poly([[-26, -66], [26, -66], [54, -56], [44, 20], [56, 110], [-56, 110], [-44, 20], [-54, -56]], 2), c1); for (const s of [-1, 1]) { for (let i = 0; i < 4; i++) p.fill(circle(s * 14, -42 + i * 22, 3.6), GOLD); p.fill(poly([[s * 34, -64], [s * 60, -58], [s * 56, -48], [s * 34, -54]], 1), GOLD); } p.fill(box(0, 34, 92, 8), GOLD);
  headBase(p, 1); d(p); deco(p, box(0, -124, 60, 24, 3), c1); deco(p, box(0, -137, 70, 10, 3), c1); p.fill(box(0, -113, 62, 6, 2), GOLD); p.fill(circle(0, -126, 5), GOLD);
}, 1.8);
const stache = (p: Pic): Pic => p.cel(poly(curve([[-22, -72], [-10, -80], [0, -77], [10, -80], [22, -72], [8, -73], [0, -70], [-8, -73]], 4)), '#2b1a18', { line: 1, shade: 0, ink: '#2b1a18' });
porter('porter', (p) => { eye(p); stache(p); }); porter('nod', (p) => { eye(p, { shut: true }); stache(p); gold(p, [[-6, -66], [0, -63], [6, -66]], 1.6, INK); }); porter('shake', (p) => { eye(p, { brow: 2.4 }); stache(p); gold(p, [[-5, -63], [0, -66], [5, -63]], 1.6, INK); });
porter('uniform', (p) => { eye(p); mouth(p, '#a65a48', 6); }, PINE);

// ───────── Doors and streets ─────────

const rays = (p: Pic, x: number, y: number, r: number, n: number, a0: number, a1: number, c: string, alpha: number, inside?: Shape): void => { for (let i = 0; i < n; i += 2) { const a = a0 + ((a1 - a0) * i) / n, b = a0 + ((a1 - a0) * (i + 1)) / n; p.fill(poly([[x, y], [x + Math.cos(a) * r, y + Math.sin(a) * r], [x + Math.cos(b) * r, y + Math.sin(b) * r]]), c, alpha, inside); } };
const EMBLEM: Draw[] = [
  (p) => { p.cel(oval(0, 0, 24, 14), '#dc9a48', { line: 2.2, ink: INK, shade: 0 }); for (const x of [-10, 0, 10]) gold(p, [[x - 3, -7], [x + 3, 5]], 1.6, INK); }, (p) => { gold(p, [[-14, -16], [10, 11]], 3.4, '#cf9a35'); gold(p, [[14, -16], [-10, 11]], 3.4, '#cf9a35'); for (const s of [-1, 1]) p.fill(ringed(circle(s * 14, 15, 7), 2.4), '#cf9a35'); },
  (p) => { p.cel(poly(curve([[-24, 4], [-16, -14], [0, -20], [16, -14], [24, 4], [12, 0], [0, 4], [-12, 0]], 4), 1), '#8db8ee', { line: 2, ink: INK, shade: 0 }); gold(p, [[0, 0], [0, 18], [8, 20]], 2.4, '#cf9a35'); }, (p) => { p.cel(poly([[-20, -8], [20, -8], [15, 18], [-15, 18]], 2), '#8a5a2c', { line: 2, ink: GOLD, shade: 0 }); for (const [x, c] of [[-11, HUES[3]], [0, HUES[4]], [11, HUES[1]]] as [number, string][]) p.fill(circle(x, -13, 6), c); },
  (p) => { p.cel(circle(0, 0, 22), CREAM, { line: 2.4, ink: INK, shade: 0 }); gold(p, [[0, 0], [0, -13]], 2, INK); gold(p, [[0, 0], [9, 5]], 2, INK); }, (p) => { p.cel(poly([[-22, 14], [-25, -12], [-10, 0], [0, -18], [10, 0], [25, -12], [22, 14]], 1), GOLD, { line: 2, ink: INK, shade: 0 }); },
];
EMBLEM.forEach((d, i) => add('sign' + i, 60, 60, d, 2));
const DOORC = [PINE, '#23406e', '#7c2333', '#6b3f87', '#8a5a1c', '#8c1f33'];
const doorway = (p: Pic, i: number, open: boolean): void => {
  deco(p, poly([[-118, 170], [-118, -96], [-100, -96], [-100, -122], [-74, -122], [-74, -148], [-40, -148], [-40, -168], [40, -168], [40, -148], [74, -148], [74, -122], [100, -122], [100, -96], [118, -96], [118, 170]], 1), '#e3cfa2', { ink: '#8d6320' });
  const hole = join([box(0, 40, 164, 260), oval(0, -84, 82, 56)]);
  if (open) { p.fill(hole, '#ffe7a6'); rays(p, 0, 60, 300, 22, 0, 6.3, '#ffd06a', 0.6, hole); } else { p.fill(hole, DEEP); deco(p, both(hole, box(0, -110, 200, 58)), '#ffd98a', { line: 2 }); rays(p, 0, -82, 90, 14, -3.14, 0, '#c98a2c', 0.5, both(hole, box(0, -110, 160, 52))); for (const s of [-1, 1]) { deco(p, box(s * 40, 45, 78, 250), DOORC[i], { split: s * 40 }); p.fill(ringed(box(s * 40, 0, 50, 110), 1.6), GOLD); p.fill(ringed(box(s * 40, 116, 50, 74), 1.6), GOLD); p.fill(circle(s * 8, 60, 5), GOLD); } }
  for (let q = 0; q < 3; q++) deco(p, box(0, 180 + q * 14, 250 + q * 34, 15), ['#efe0bb', '#dcc794', '#c4ac74'][q], { line: 1.8, ink: '#8d6320', split: null });
};
for (let i = 0; i < 6; i++) { add('door' + i, 330, 410, (p) => { doorway(p, i, false); const s = new Pic(60, 60, p.k); EMBLEM[i](s); p.fill(circle(0, -120, 34), WINE); p.fill(ringed(circle(0, -120, 34), 1.6), GOLD); p.stamp(s, 0, -120); }, 1.5, [0, 25]); add('wide' + i, 330, 410, (p) => doorway(p, i, true), 1.5, [0, 25]); }

const HW = FULLW / 2, HH = FULLH / 2;
const SKY = ['#7c2d3e', '#3f3766', '#24506b', '#7a4a2c', '#2f4a66', '#2a1330'];
const skyline = (p: Pic, i: number, ground: number): void => {
  p.fill(box(0, 0, FULLW, FULLH), SKY[i]); rays(p, 0, ground, 1500, 26, -3.14, 0, '#ffcf7a', 0.13);
  const seed = (n: number): number => { const v = Math.sin((n + 1) * (i + 3) * 12.9898) * 43758.5453; return v - Math.floor(v); };
  for (let r = 0; r < 2; r++) { let x = -HW - 20; for (let b = 0; x < HW; b++) { const w = 90 + seed(b + r * 20) * 90, h = (r ? 330 : 470) + seed(b * 3 + r) * 200, c = r ? ['#35101d', '#1e2238', '#123039', '#38200f', '#17283a', '#170815'][i] : ['#511a2a', '#2c2c4e', '#1a3e4c', '#56331a', '#203850', '#210e24'][i], top = ground - h; p.cel(join([box(x + w / 2, ground - h / 2, w, h), box(x + w / 2, top - 14, w * 0.6, 40), box(x + w / 2, top - 34, w * 0.26, 40)]), c, { line: 2, ink: '#8d6a30', shade: 0 }); for (let v = 0; v < 6; v++) for (let q = 0; q < Math.floor(w / 34); q++) if (seed(b * 31 + v * 7 + q + r) > 0.52) p.fill(box(x + 22 + q * 34, top + 40 + v * 52, 14, 26, 1), '#ffd98a', r ? 0.85 : 0.45); x += w + 6; } }
};
const fanWall = (p: Pic, y0: number, y1: number, a: string, b: string): void => { p.fill(box(0, (y0 + y1) / 2, FULLW, y1 - y0), a); const area = box(0, (y0 + y1) / 2, FULLW, y1 - y0); for (let j = 0; y0 + j * 60 < y1 + 120; j++) for (let i = -5; i <= 5; i++) { const x = i * 120 + (j % 2) * 60, y = y0 + j * 60 + 60; for (const r of [56, 38, 20]) p.fill(both(ringed(circle(x, y, r), 1.1), box(x, y - 45, 120, 90)), b, 1, area); } };
for (let i = 0; i < 6; i++) add('street' + i, FULLW, FULLH, (p) => { skyline(p, i, -20); fanWall(p, -20, HH, '#4a1222', '#66203a'); p.fill(box(0, -20, FULLW, 7), GOLD); p.fill(box(0, -8, FULLW, 3), GOLD); }, 1);
add('wall', FULLW, FULLH, (p) => { fanWall(p, -HH, HH, '#4a1222', '#5e1a32'); }, 1);
add('title', FULLW, FULLH, (p) => { skyline(p, 0, 330); p.fill(box(0, 330 + 300, FULLW, 600), '#4a1222'); for (let q = 0; q < 9; q++) p.fill(poly([[-300 - q * 60, 400 + q * 50], [300 + q * 60, 400 + q * 50], [310 + q * 60, 406 + q * 50], [-310 - q * 60, 406 + q * 50]]), '#7a3148'); p.fill(box(0, 330, FULLW, 6), GOLD); p.fill(poly([[-80, 330], [80, 330], [330, HH], [-330, HH]]), '#ffcf7a', 0.18); }, 1);
add('party', FULLW, FULLH, (p) => {
  p.fill(box(0, 0, FULLW, FULLH), '#7c2333'); rays(p, 0, -330, 1500, 40, 0, 6.3, '#f0b254', 0.28); for (const s of [-1, 1]) { deco(p, box(s * 420, -60, 90, 1300), '#e3cfa2', { split: s * 420 }); for (const y of [-560, -540, 420, 440]) p.fill(box(s * 420, y, 110, 8), GOLD); }
  for (let q = 0; q < 4; q++) deco(p, poly([[-190 + q * 40, -620 + q * 46], [190 - q * 40, -620 + q * 46], [170 - q * 40, -584 + q * 46], [-170 + q * 40, -584 + q * 46]], 1), '#ffe7a6', { line: 2 });
  p.fill(box(0, 660, FULLW, 700), '#3a0e1b');
}, 1);
add('table', 720, 190, (p) => { deco(p, poly([[-340, -50], [340, -50], [356, 40], [-356, 40]], 2), CREAM, { split: null }); for (let i = -4; i <= 4; i++) p.cel(poly([[i * 78 - 39, 40], [i * 78 + 39, 40], [i * 78, 86]], 1), '#eadbb8', { line: 2, ink: GOLD, shade: 0 }); }, 1.4);
const DISH: Draw[] = [
  (p) => { p.cel(poly(curve([[-30, 12], [-28, -12], [0, -26], [28, -12], [30, 12]], 5), 1), '#c8843a', { line: 2, ink: INK, shade: 0 }); for (const s of [-1, 1]) p.cel(line([[s * 26, 6], [s * 40, -8]], 5), '#c8843a', { line: 2, ink: INK, shade: 0 }); }, (p) => { for (let i = 0; i < 3; i++) p.cel(box(0, 8 - i * 17, 66 - i * 18, 17, 3), i % 2 ? '#f29ab0' : CREAM, { line: 2, ink: INK, shade: 0 }); p.fill(circle(0, -40, 6), HUES[3]); },
  (p) => { p.cel(poly(curve([[-38, 4], [-10, -14], [20, 0], [38, -12], [38, 14], [20, 4], [-10, 16]], 5), 1), '#8db8ee', { line: 2, ink: INK, shade: 0 }); p.fill(circle(-22, 0, 3), INK); }, (p) => { for (const [x, y] of [[-18, 4], [0, 4], [18, 4], [-9, -11], [9, -11], [0, -26]]) p.cel(circle(x, y, 10), '#7a3a8c', { line: 1.8, ink: INK, shade: 0 }); },
  (p) => { p.cel(poly([[-34, 14], [-26, -20], [26, -20], [34, 14]], 3), '#e2b13c', { line: 2, ink: INK, shade: 0 }); for (let i = 0; i < 5; i++) p.fill(circle(-20 + i * 10, -4, 3.4), '#c9302f'); }, (p) => { for (const s of [-1, 0, 1]) { p.cel(box(s * 20, -8, 12, 34, 3), '#bfe3ea', { line: 1.8, ink: INK, shade: 0 }); p.fill(box(s * 20, 0, 7, 16, 1), HUES[3]); } },
  (p) => { p.cel(poly(curve([[-34, 0], [34, 0], [22, 18], [-22, 18]], 4), 1), CREAM, { line: 2, ink: INK, shade: 0 }); p.cel(oval(0, 0, 33, 8), '#2d8a5a', { line: 2, ink: INK, shade: 0 }); }, (p) => { p.cel(oval(0, 0, 36, 14), '#dc9a48', { line: 2, ink: INK, shade: 0 }); for (const x of [-16, 0, 16]) gold(p, [[x - 4, -8], [x + 4, 6]], 2, INK); },
];
DISH.forEach((d, i) => add('dish' + i, 96, 80, (p) => { p.cel(oval(0, 20, 46, 9), '#f8f3e6', { line: 2, ink: GOLD, shade: 0 }); d(p); }, 1.8));

// ───────── What decorates the streets ─────────

const ware = (n: string, w: number, h: number, d: Draw): void => add(n, w, h, d, 1.8);
ware('lamps', 60, 200, (p) => { deco(p, box(0, 20, 9, 150, 2), INK); deco(p, box(0, 94, 32, 10, 2), INK); p.fill(circle(0, -66, 27), '#ffd98a', 0.35); deco(p, poly([[-14, -48], [14, -48], [20, -82], [-20, -82]], 1), '#ffe7a6'); deco(p, poly([[-22, -82], [22, -82], [0, -97]], 1), INK); });
ware('boxes', 120, 80, (p) => { for (const [x, y, c] of [[-40, -14, HUES[3]], [-20, -22, HUES[4]], [0, -14, '#f29ab0'], [20, -24, HUES[3]], [40, -14, HUES[4]]] as [number, number, string][]) { gold(p, [[x, y], [x, 14]], 2, '#2d8a5a'); p.cel(circle(x, y, 11), c, { line: 1.8, ink: INK, shade: 0 }); p.fill(circle(x, y, 3), CREAM); } deco(p, poly([[-56, 8], [56, 8], [46, 36], [-46, 36]], 1), '#8a5a2c'); });
ware('cat', 90, 90, (p) => { gold(p, [[24, 34], [38, 20], [32, 2]], 5, INK); deco(p, poly(curve([[-20, 40], [-22, 6], [0, -10], [22, 6], [24, 40]], 5), 1), INK); deco(p, join([circle(0, -16, 18), poly([[-17, -22], [-16, -42], [-3, -30]], 1), poly([[17, -22], [16, -42], [3, -30]], 1)]), INK); for (const s of [-1, 1]) p.fill(oval(s * 7, -17, 3, 4.5), GOLD); });
ware('lion', 130, 140, (p) => { deco(p, box(0, 56, 110, 22, 1), '#b9a98a'); deco(p, poly(curve([[-34, 46], [-26, 0], [10, -10], [44, 20], [46, 46]], 5), 1), '#d8cbb0'); for (let i = 0; i < 12; i++) p.cel(circle(-8 + Math.cos(i * 0.524) * 28, -28 + Math.sin(i * 0.524) * 28, 9), '#b9a98a', { line: 1.6, ink: '#8d6320', shade: 0 }); deco(p, circle(-8, -28, 25), '#d8cbb0', { split: -8 }); for (const s of [-1, 1]) p.fill(circle(-8 + s * 9, -32, 3), INK); p.fill(poly([[-14, -22], [-2, -22], [-8, -14]], 1), INK); });
ware('sign', 110, 150, (p) => { gold(p, [[-46, -66], [40, -66]], 3); gold(p, [[-26, -66], [-26, -40]], 1.6); gold(p, [[26, -66], [26, -40]], 1.6); deco(p, poly([[-44, -40], [44, -40], [44, 30], [0, 56], [-44, 30]], 2), '#8c1f33'); rays(p, 0, 22, 60, 14, -3.14, 0, GOLD, 0.8, box(0, -6, 78, 60)); });
ware('fountain', 170, 170, (p) => { for (const s of [-1, 0, 1]) p.fill(line(curve([[0, -66], [s * 22, -76], [s * 44, -40], [s * 52, 20]], 5, false), 3), '#8db8ee'); deco(p, box(0, 0, 16, 120, 1), '#d8cbb0'); deco(p, poly([[-40, -30], [40, -30], [24, -10], [-24, -10]], 2), '#d8cbb0'); deco(p, poly([[-78, 30], [78, 30], [60, 72], [-60, 72]], 2), '#d8cbb0'); p.fill(oval(0, 32, 66, 7), '#8db8ee'); });
ware('fire', 170, 170, (p) => { for (const [x, y, r, c] of [[-20, -20, 56, '#ffd98a'], [42, 34, 34, '#f29ab0'], [-44, 52, 26, '#8fd3a4']] as [number, number, number, string][]) for (let i = 0; i < 12; i++) { const a = i * 0.524; gold(p, [[x + Math.cos(a) * r * 0.35, y + Math.sin(a) * r * 0.35], [x + Math.cos(a) * r, y + Math.sin(a) * r]], 2, c); p.fill(circle(x + Math.cos(a) * r, y + Math.sin(a) * r, 3.6), c); } });

// ───────── Small things ─────────

const icon = (name: string, draw: Draw): void => add(name, 64, 64, draw, 2), dk = INK;
icon('back', (p) => { p.fill(join([poly([[-26, 0], [2, -24], [2, 24]], 1), box(14, 0, 26, 12)]), dk); });
icon('menu', (p) => { for (const y of [-16, 0, 16]) p.fill(box(0, y, 44, 7), dk); });
icon('folder', (p) => { p.cel(box(-13, 0, 24, 42, 2), '#8db8ee', { line: 2.6, ink: dk, shade: 0 }); p.cel(box(13, 0, 24, 42, 2), '#f0c2a0', { line: 2.6, ink: dk, shade: 0 }); p.fill(circle(-13, -8, 5), dk); p.fill(circle(13, -8, 5), dk); p.fill(box(-13, 8, 11, 14, 2), dk); p.fill(poly([[7, 15], [19, 15], [13, 1]], 1), dk); });
icon('runner', (p) => { p.cel(circle(6, -20, 8), TONE[0], { line: 2.6, ink: dk, shade: 0 }); p.fill(line([[2, -8], [-4, 8], [-18, 22]], 4), dk); p.fill(line([[-4, 8], [12, 14], [10, 28]], 4), dk); p.fill(line([[-14, 0], [2, -6], [18, 0]], 3.4), HUES[3]); });
icon('glass', (p) => { p.cel(poly([[-28, 8], [-22, 20], [22, -4], [12, -24]], 2), GOLD, { line: 3, ink: dk, shade: 0 }); p.cel(poly([[12, -26], [24, -2], [30, -6], [18, -30]], 1), CREAM, { line: 3, ink: dk, shade: 0 }); });
icon('book', (p) => { p.cel(mirror(poly([[0, -18], [26, -24], [26, 18], [0, 24]], 1)), CREAM, { line: 3, ink: dk, shade: 0 }); for (const s of [-1, 1]) for (const y of [-8, 2, 12]) gold(p, [[s * 7, y], [s * 19, y - 3]], 1.4, dk); });
icon('starOn', (p) => { p.cel(poly(Array.from({ length: 16 }, (_v, a) => [Math.sin(a * 0.3927) * (a % 2 ? 13 : a % 4 ? 21 : 29), -Math.cos(a * 0.3927) * (a % 2 ? 13 : a % 4 ? 21 : 29)] as [number, number]), 0.5), '#ffd05a', { line: 2.6, ink: '#7a4a10', shade: 0 }); });
icon('starOff', (p) => { p.cel(poly(Array.from({ length: 16 }, (_v, a) => [Math.sin(a * 0.3927) * (a % 2 ? 13 : a % 4 ? 21 : 29), -Math.cos(a * 0.3927) * (a % 2 ? 13 : a % 4 ? 21 : 29)] as [number, number]), 0.5), '#a59384', { line: 2, ink: '#776258', shade: 0 }); });
icon('button', (p) => { p.cel(circle(0, 0, 25), '#e27a5b', { line: 3, ink: dk, shade: 4 }); p.fill(ringed(circle(0, 0, 17), 1.2), dk); for (const [x, y] of [[-6, -6], [6, -6], [-6, 6], [6, 6]]) p.fill(circle(x, y, 3.2), dk); });
icon('tick', (p) => { p.cel(circle(0, 0, 26), '#2d8a5a', { line: 3, ink: CREAM, shade: 0 }); p.fill(line([[-12, 0], [-3, 10], [13, -9]], 4.4), CREAM); });
icon('cross', (p) => { p.cel(poly([[-26, 0], [0, -26], [26, 0], [0, 26]], 1), '#7d6470', { line: 3, ink: CREAM, shade: 0 }); p.fill(box(0, 0, 24, 7), CREAM); });
icon('lock', (p) => { p.fill(cut(circle(0, -8, 16), circle(0, -8, 9)), '#b08a62'); p.fill(box(0, 10, 40, 30, 2), '#b08a62'); });
icon('pin', (p) => { p.cel(poly([[0, 28], [-17, 2], [-17, -12], [0, -26], [17, -12], [17, 2]], 1), '#e0453b', { line: 3, ink: CREAM, shade: 0 }); p.fill(ringed(circle(0, -10, 5.5), 1.8), CREAM); p.fill(box(0, -3, 14, 10, 1), CREAM); });
icon('watch', (p) => { p.cel(oval(0, 0, 28, 17), CREAM, { line: 3, ink: dk, shade: 0 }); p.fill(circle(0, 0, 10), PINE); p.fill(circle(0, 0, 4), dk); });
icon('knock', (p) => { p.cel(circle(0, -14, 9), GOLD, { line: 3, ink: dk, shade: 0 }); p.fill(ringed(circle(0, 8, 17), 4.4), dk); p.fill(ringed(circle(0, 8, 17), 2), GOLD); });
icon('none', (p) => { p.fill(ringed(circle(0, 0, 20), 1.8), '#9a8468'); p.fill(line([[-13, 13], [13, -13]], 1.8), '#9a8468'); });
icon('hall', (p) => { p.cel(box(0, 8, 58, 9, 1), CREAM, { line: 2.6, ink: dk, shade: 0 }); for (const x of [-20, 0, 20]) { p.fill(circle(x, -14, 7), dk); p.fill(box(x, -1, 12, 12, 3), dk); } for (const s of [-1, 1]) p.fill(box(s * 20, 20, 5, 18), dk); });
icon('shop', (p) => { p.cel(box(0, 8, 50, 34, 1), CREAM, { line: 3, ink: dk, shade: 0 }); for (let i = 0; i < 4; i++) p.cel(poly([[-28 + i * 14, -10], [-14 + i * 14, -10], [-13 + i * 13, -26], [-26 + i * 13, -26]], 0.5), i % 2 ? CREAM : HUES[3], { line: 1.8, ink: dk, shade: 0 }); p.fill(box(0, 14, 14, 22), dk); });
icon('cap', (p) => { p.cel(box(0, 2, 44, 18, 2), '#8c1f33', { line: 2.6, ink: dk, shade: 0 }); p.cel(box(0, -11, 54, 12, 3), '#8c1f33', { line: 2.6, ink: dk, shade: 0 }); p.fill(box(0, 15, 50, 7, 2), GOLD); p.fill(circle(0, 0, 4), GOLD); });
// The six places, and patterns by themselves.
icon('place0', (p) => { p.fill(join([poly(curve([[-16, 4], [-15, -14], [0, -22], [15, -14], [16, 4]], 5)), oval(0, 6, 28, 5)]), dk); });
icon('place1', (p) => { p.fill(join([poly([[-12, -22], [12, -22], [28, -8], [20, 4], [15, 0], [15, 22], [-15, 22], [-15, 0], [-20, 4], [-28, -8]], 1)]), dk); });
icon('place2', (p) => { p.fill(join([box(0, -16, 34, 12), poly([[-17, -14], [-1, -14], [-5, 24], [-19, 24]]), poly([[17, -14], [1, -14], [5, 24], [19, 24]])]), dk); });
icon('place3', (p) => { p.fill(ringed(box(0, 0, 44, 44, 2), 1.8), dk); for (const x of [-14, -5]) p.fill(box(x, -11, 4, 18), dk); for (const [x, y] of [[8, -15], [16, -8], [8, -4]]) p.fill(circle(x, y, 2.8), dk); p.fill(box(-10, 10, 18, 2.6), dk); p.fill(box(-10, 16, 18, 2.6), dk); p.fill(box(-10, 12, 2.6, 16), dk); p.fill(line([[4, 18], [18, 4]], 1.6), dk); });
icon('place4', (p) => { p.fill(poly(curve([[-24, -10], [-6, -12], [8, 2], [26, 8], [26, 16], [-24, 16]], 5), 1), dk); });
icon('place5', (p) => { p.fill(join([box(0, 10, 28, 24, 9), box(-11, -8, 6, 26, 3), box(-3, -13, 6, 28, 3), box(5, -10, 6, 26, 3), box(12, -4, 6, 22, 3), line([[-14, 12], [-24, 0]], 3.4)]), dk); });
for (let k = 0; k < 4; k++) icon('pat' + k, (p) => { p.cel(box(0, 0, 52, 52, 3), '#e8d9b4', { line: 2.4, ink: '#7a4a10', shade: 0, pattern: { color: WINE, at: PATTERN[k] } }); });
for (let c = 0; c < 6; c++) icon('col' + c, (p) => { p.cel(poly([[-13, -25], [13, -25], [29, -11], [21, 3], [16, -2], [16, 25], [-16, 25], [-16, -2], [-21, 3], [-29, -11]], 1), HUES[c], { line: 2.4, ink: '#7a4a10', shade: 0 }); badge(p, c, 0, 4, 9); });
for (let c = 0; c < 6; c++) icon('leg' + c, (p) => { p.cel(join([box(0, -19, 38, 14), poly([[-19, -16], [0, -16], [-4, 27], [-22, 27]]), poly([[19, -16], [0, -16], [4, 27], [22, 27]])]), HUES[c], { line: 2.4, ink: '#7a4a10', shade: 0 }); badge(p, c, 0, -12, 7); });
add('point', 90, 104, (p) => { p.cel(join([box(4, 22, 44, 40, 16), box(-12, -12, 14, 60, 7), box(4, -2, 13, 30, 6), box(18, 2, 12, 28, 6), line([[-20, 22], [-34, 8]], 7)], 3), CREAM, { line: 3, ink: INK, shade: 0 }); p.cel(box(4, 48, 46, 16, 2), '#8c1f33', { line: 3, ink: GOLD, shade: 0 }); }, 2);

// ───────── Cover ─────────

const put = (p: Pic, name: string, x: number, y: number, size: number): void => { const q = PICS[name], s = new Pic(q.size[0], q.size[1], p.k * size, q.mid); q.draw(s); const u = new Pic(s.width / p.k, s.height / p.k, p.k); u.px.set(s.px.subarray(0, u.px.length)); p.stamp(u, x + q.mid[0] * size, y + q.mid[1] * size); };
const person = (p: Pic, x: number, y: number, z: number, h: string, tone: number, o: number[]): void => { put(p, 'skin' + tone, x, y, z); put(p, `l${o[2]}-${o[3]}`, x, y, z); put(p, 'shoe' + o[4], x, y, z); put(p, `t${o[1]}-${o[3]}`, x, y, z); put(p, h, x, y, z); if (o[0]) put(p, 'hat' + o[0], x, y, z); if (o[5]) put(p, 'hold' + o[5], x, y, z); };
add('cover', 1260, 1000, (p) => {
  const q = new Pic(FULLW, FULLH, 1); skyline(q, 0, 300); const u = new Pic(1260, 1000, 1); for (let y = 0; y < 1000; y++) for (let x = 0; x < 1260; x++) { const a = (y * 1260 + x) * 4, b = ((y + 280) * FULLW + (((x - 140) % FULLW) + FULLW) % FULLW) * 4; for (let c = 0; c < 4; c++) u.px[a + c] = q.px[b + c]; } p.stamp(u, 0, 0);
  p.fill(box(0, 440, 1260, 200), '#4a1222'); p.fill(box(0, 340, 1260, 6), GOLD); put(p, 'door5', 0, -30, 1.75); put(p, 'shake', 190, 90, 1.45);
  person(p, -40, 150, 1.7, 'h0', 0, [3, 3, 5, 1, 2, 2]); person(p, -290, 180, 1.7, 'h6', 0, [1, 0, 4, 3, 0, 4]); person(p, 420, 190, 1.7, 'h1', 1, [1, 2, 1, 2, 1, 1]); person(p, -500, 200, 1.6, 'h7', 1, [2, 4, 3, 2, 2, 3]);
}, 1);

// ─────────

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
/** Where the middle of a picture lies in the drawing of a person. */
export const MID = (name: string): [number, number] => PICS[name].mid;
/** For the cover and the contact sheets. */
export function drawn(name: string): Pic { const q = PICS[name], p = new Pic(q.size[0], q.size[1], q.k, q.mid); q.draw(p); return p; }

const ready = new Set<string>();
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  const size = SIZES[name];
  if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).done(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Gives the memory of large pictures back, all but those named. */
export function clear(ctx: Ctx, ...keep: string[]): void { for (const n of [...ready]) if (SIZES[n][0] * SIZES[n][1] > 300000 && !keep.includes(n)) { ready.delete(n); paint(ctx).drop(n); } }
void rgb;
