// Every picture of the game. Each has a name: if FILES holds a picture of that name it is used, otherwise it is painted here (ink.ts).
// A thick-lined flat cartoon on a small stage: dark blue curtain, pale floor. Six colours, each with its own weave, so that nobody has to tell them by colour alone.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { both, box, circle, curve, cut, join, line, mix, oval, Pic, poly, type Pattern, type Shape } from './ink';
import { PIECES, ROLES, type Color } from './rules';

/** Finished picture files by name, e.g. { title: 'pics/title.jpg' }. Empty for now: everything is painted. */
export const FILES: Record<string, string> = {};

export const NIGHT = '#1f2f63', CREAM = '#fff6e0', INK = '#241f2b', GOLD = '#f3bd2f', FLOOR = '#e7c796', RED = '#dd3f30';
export const W = 720, H = 1280;
/** Screens may be longer or wider than the design; backgrounds are painted this large. */
export const FULLW = 980, FULLH = 1700;

export const HUE: Record<Color, string> = { y: '#f7c325', k: '#3c3a46', r: '#e2432f', w: '#fdfaf0', b: '#2f70d6', g: '#3da45c' };
const DARK: Record<Color, string> = { y: '#dd9a10', k: '#5c5a69', r: '#b82a1e', w: '#e6dfce', b: '#7fb0f2', g: '#1f7a40' };
const mod = (a: number, b: number): number => ((a % b) + b) % b;
const step = (v: number): number => Math.max(0, Math.min(1, v + 0.5));
/** The six weaves: how much of the second colour lies at a point. */
const WEAVE: Record<Color, (x: number, y: number) => number> = {
  y: (x, y) => { const r = Math.floor(y / 13), u = mod(x + (r % 2) * 8, 16) - 8, v = mod(y, 13) - 6.5; return step(3 - Math.hypot(u, v)); },
  k: (x, y) => step(1.3 - Math.abs(mod(x + y, 13) - 6.5)),
  r: (x, y) => step(1.6 - Math.abs(mod(y + Math.abs(mod(x, 22) - 11), 12) - 6)),
  w: () => 0,
  b: (x) => step(1.9 - Math.abs(mod(x, 13) - 6.5)),
  g: (x, y) => { const r = Math.floor(y / 17), u = mod(x + mod(r, 2) * 11, 22) - 11, v = mod(y, 17) - 8.5, s = mod(r, 2) ? 1 : -1, a = (u + v * s) * 0.707, b = (v - u * s) * 0.707; return step(1 - (Math.hypot(a / 6.4, b / 2.6) - 0) * 1) * (Math.hypot(a / 6.4, b / 2.6) < 1 ? 1 : 0); },
};
export const weave = (c: Color): Pattern => ({ color: DARK[c], at: WEAVE[c] });

const rim = (c: string, w = 3): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: '#fff6e0', color2: '#fff6e0', radius: 18, edge: 7, edgeColor: '#241f2b', gloss: 0, highlight: 0, border: rim(INK, 4), text: { size: 30, color: INK } },
  buttons: {
    primary: { color: '#e2432f', color2: '#e2432f', edgeColor: '#241f2b', text: { color: '#fff6e0' } },
    gold: { color: '#f7c325', color2: '#f7c325', edgeColor: '#241f2b', text: { color: INK } },
    dull: { color: '#c9c4bb', color2: '#c9c4bb', edgeColor: '#6d6872', text: { color: '#6d6872' } },
  },
  panel: { color: '#fff6e0', color2: '#fff6e0', radius: 18, edge: 0, highlight: 0, border: rim(INK, 4) },
  panels: {
    card: { color: '#fff6e0', color2: '#fff6e0', radius: 16, highlight: 0, edge: 0, border: rim(INK, 4) },
    now: { color: '#ffe596', color2: '#ffe596', radius: 16, highlight: 0, edge: 0, border: rim(RED, 6) },
    done: { color: '#ffd95f', color2: '#ffd95f', radius: 16, highlight: 0, edge: 0, border: rim(INK, 4) },
    dark: { color: '#17244ff2', color2: '#17244ff2', radius: 18, highlight: 0, edge: 0 },
    shut: { color: '#2b3d75', color2: '#2b3d75', radius: 16, highlight: 0, edge: 0, border: rim('#17244f', 4) },
    chip: { color: '#fff6e0', color2: '#fff6e0', radius: 14, highlight: 0, edge: 0, border: rim(INK, 4) },
    rack: { color: '#f3dcb2', color2: '#f3dcb2', radius: 16, highlight: 0, edge: 0, border: rim(INK, 4) },
    hole: { color: '#e2c694', color2: '#e2c694', radius: 12, highlight: 0, edge: 0 },
    cell: { color: '#fff9ea', color2: '#fff9ea', radius: 12, highlight: 0, edge: 0, border: rim('#b98f55', 3) },
    veil: { color: '#121b3ce6', color2: '#121b3ce6', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: INK }, text: { color: INK } },
};

type Draw = (p: Pic) => void;
const PICS: Record<string, { size: [number, number]; draw: Draw; k: number; mid: [number, number] }> = {};
/** The middle of a picture is 0, 0 unless `mid` says which point of the drawing it is; y runs down. */
const add = (name: string, w: number, h: number, draw: Draw, k = 2, mid: [number, number] = [0, 0]): void => { PICS[name] = { size: [w, h], draw: draw, k: k, mid: mid }; };

// ───────── The body and what covers it ─────────
// One drawing for the whole figure, 0, 0 in the middle of the trunk's lower half, y down. Every piece is cut into the parts of the body it covers:
// the parts end where the next one begins, so a gown shows one line all round, and a waistcoat over it hides just the trunk of it.

/** Left, top, right, bottom of each part. */
export const PART: [number, number, number, number][] = [[-104, -316, 104, -132], [-92, -148, 92, -76], [-96, -112, 96, 40], [-168, -116, 168, 78], [-112, 40, 112, 206], [-104, 172, 104, 240]];
/** Back to front. */
export const ORDER = [5, 4, 2, 3, 1, 0];
/** The whole figure with a tall hat. */
export const BODY = { w: 340, h: 560, top: -318, bottom: 242 };

const mirror = (s: Shape): Shape => join([s, { d: (x, y) => s.d(-x, y), box: [-s.box[2], s.box[1], -s.box[0], s.box[3]] }]);
const TRUNK = (low: number, wide = 72): Shape => poly([[-56, -98], [56, -98], [wide - 8, low], [8 - wide, low]], 8);
/** Trunk and skirt in one, seen as two parts. */
const GOWN = (hem: number, wide: number): Shape => poly(curve([[-54, -104], [54, -104], [66, 0], [wide, hem - 14], [wide - 14, hem], [0, hem + 5], [14 - wide, hem], [-wide, hem - 14], [-66, 0]], 5), 2);
const SLEEVE = (r: number, r2: number, to: [number, number] = [122, 32]): Shape => mirror(line([[60, -84], [98, -30], to], r, r2));
const LEGS = (r: number, low: number): Shape => mirror(join([line([[32, 40], [38, low]], r), box(17, 46, 40, 44, 4)]));
const FOOT = (r = 1): Shape => mirror(poly(curve([[20, 200], [58, 198], [82, 214], [84, 232], [18, 232]], 5), 3 * r));
const dress = (p: Pic, s: Shape, c: Color): Pic => p.cel(s, HUE[c], { pattern: weave(c), line: 5 });
const stitch = (p: Pic, pts: [number, number][], w = 2.4, color = INK): Pic => p.fill(line(pts, w), color);
const dots = (p: Pic, list: [number, number][], r = 5, color = CREAM): void => { for (const [x, y] of list) p.cel(circle(x, y, r), color, { line: 2.4 }); };

/** Paints the part `z` of piece `i`. */
function wear(p: Pic, i: number, z: number): void {
  const c = PIECES[i].color, D = (s: Shape): Pic => dress(p, s, c), dk = DARK[c];
  if (z === 0) {
    if (i === 0) { D(oval(0, -238, 100, 19)); D(poly(curve([[-50, -240], [-44, -284], [0, -300], [44, -284], [50, -240]], 6), 2)); p.cel(poly([[-50, -254], [50, -254], [51, -240], [-51, -240]], 2), '#b8532a', { line: 4 }); }
    if (i === 5) { D(poly([[-46, -238], [-52, -306], [52, -306], [46, -238]], 4)); D(oval(0, -238, 80, 13)); p.cel(box(0, -256, 94, 14, 2), '#8c8a99', { line: 3 }); }
    if (i === 10) { D(line(curve([[-60, -228], [-34, -246], [0, -252], [34, -246], [60, -228]], 5, false), 11)); for (const [x, y, r] of [[-52, -238, 17], [-20, -252, 19], [18, -253, 20], [52, -238, 17]]) { for (let a = 0; a < 5; a++) p.cel(circle(x + Math.cos(a * 1.257) * r * 0.6, y + Math.sin(a * 1.257) * r * 0.6, r * 0.52), HUE.r, { line: 3 }); p.cel(circle(x, y, r * 0.36), '#ffd9a0', { line: 2.4 }); } }
    if (i === 16) { D(poly(curve([[-70, -196], [-64, -244], [0, -272], [64, -244], [70, -196], [50, -222], [0, -234], [-50, -222]], 6), 2)); D(poly(curve([[56, -206], [88, -190], [96, -160], [70, -176]], 5), 2)); stitch(p, [[-44, -238], [0, -256], [40, -242]], 2, '#b9ad95'); }
    if (i === 23) { const hood = cut(poly(curve([[-80, -128], [-84, -200], [-54, -262], [0, -296], [54, -262], [84, -200], [80, -128]], 6), 2), oval(0, -190, 52, 52)); D(hood); p.cel(circle(0, -298, 13), HUE.b, { line: 4 }); }
  }
  if (z === 1) {
    if (i === 1) { for (let a = -3; a <= 3; a++) p.cel(circle(a * 17, -126 + (9 - a * a) * 3.2, 10), HUE.y, { line: 4 }); p.cel(circle(0, -92, 13), '#fff0a8', { line: 4 }); }
    if (i === 11) { D(line(curve([[-52, -126], [0, -112], [52, -126]], 6, false), 18)); D(poly([[18, -114], [46, -120], [54, -80], [28, -78]], 3)); }
    if (i === 17) { D(join([poly([[-46, -128], [-46, -92], [0, -108]], 4), poly([[46, -128], [46, -92], [0, -108]], 4)])); D(box(0, -110, 20, 22, 6)); }
    if (i === 7) { D(poly(curve([[-72, -138], [-30, -122], [0, -116], [30, -122], [72, -138], [66, -96], [0, -84], [-66, -96]], 5), 2)); p.cel(circle(0, -104, 10), '#a9a7b6', { line: 3 }); }
    if (i === 23) { D(poly(curve([[-80, -160], [80, -160], [78, -104], [0, -84], [-78, -104]], 5), 2)); stitch(p, [[0, -132], [0, -92]], 2, dk); }
    if (i === 28) { D(poly(curve([[-74, -130], [0, -118], [74, -130], [80, -98], [0, -82], [-80, -98]], 5), 2)); p.cel(circle(0, -102, 9), '#ffd95f', { line: 3 }); }
    if (i === 30) { const pts: [number, number][] = [[-70, -134], [0, -122], [70, -134], [80, -96]]; for (let a = 0; a <= 8; a++) pts.push([74 - a * 18.5, a % 2 ? -92 : -80]); pts.push([-80, -96]); D(poly(pts, 2)); }
  }
  if (z === 2) {
    if (i === 2) { D(cut(TRUNK(32), poly([[-22, -120], [22, -120], [0, -62]]))); stitch(p, [[0, -60], [0, 34]]); dots(p, [[12, -34], [12, -4]], 5, '#b8532a'); }
    if (i === 3) { D(GOWN(190, 96)); stitch(p, [[-34, -104], [22, -40], [22, 60]], 3); p.cel(box(0, 8, 142, 22, 3), '#b8532a', { line: 4 }); }
    if (i === 6) { D(TRUNK(32)); p.cel(poly([[-26, -106], [0, -50], [-34, -62]], 2), '#8c8a99', { line: 3 }); p.cel(poly([[26, -106], [0, -50], [34, -62]], 2), '#8c8a99', { line: 3 }); stitch(p, [[0, -50], [0, 34]]); dots(p, [[-12, -20], [-12, 6]], 5, '#c9c7d4'); }
    if (i === 7) { D(GOWN(190, 104)); stitch(p, [[0, -100], [4, 60]], 3); stitch(p, [[-34, -60], [-42, 60]], 2.4, dk); stitch(p, [[36, -60], [44, 60]], 2.4, dk); }
    if (i === 12) { D(GOWN(190, 100)); p.cel(box(0, -30, 26, 190, 2), '#ff8b6e', { line: 3.4 }); p.cel(box(0, 10, 140, 18, 3), '#8a1c14', { line: 4 }); }
    if (i === 18) { D(TRUNK(34)); stitch(p, [[0, -100], [0, 36]], 2, '#b9ad95'); dots(p, [[0, -66], [0, -34], [0, -2]], 4.5, '#cfc6b2'); p.cel(box(34, -48, 30, 30, 4), HUE.w, { line: 3 }); }
    if (i === 19) { D(GOWN(192, 104)); p.cel(box(0, 4, 136, 14, 3), '#cfc6b2', { line: 3.4 }); for (const x of [-30, 0, 30]) stitch(p, [[x, -84], [x * 0.9, -20]], 1.8, '#cfc6b2'); }
    if (i === 24) { D(TRUNK(34, 76)); stitch(p, [[0, -100], [0, 36]]); for (const y of [-70, -40, -10]) { p.fill(line([[-18, y], [18, y]], 3), CREAM); p.cel(circle(0, y, 5), CREAM, { line: 2.4 }); } }
    if (i === 25) { D(GOWN(192, 90)); stitch(p, [[-10, -104], [34, -74], [40, 60]], 3); dots(p, [[18, -86], [36, -44], [38, -10], [40, 24]], 5); }
    if (i === 26) { D(GOWN(120, 74)); p.cel(box(0, -44, 62, 50, 8), '#4b86e2', { line: 4 }); dots(p, [[-40, -82], [40, -82]], 7, '#ffd95f'); }
    if (i === 29) { D(TRUNK(34, 76)); stitch(p, [[0, -100], [0, 36]], 3); for (const y of [-56, -22, 12]) stitch(p, [[-64, y], [64, y]], 2.2, dk); }
    if (i === 30) { const pts: [number, number][] = [[-60, -108], [60, -108], [80, 20]]; for (let a = 0; a <= 8; a++) pts.push([76 - a * 19, a % 2 ? 16 : 34]); pts.push([-80, 20]); D(poly(pts, 2)); for (const x of [-44, -16, 14, 42]) stitch(p, [[x * 0.8, -80], [x, 6]], 2.2, dk); }
  }
  if (z === 3) {
    if (i === 3 || i === 12) { D(SLEEVE(24, 33, [124, 28])); }
    else if (i === 7) D(mirror(poly(curve([[44, -106], [84, -92], [128, 10], [136, 56], [92, 62], [66, 20]], 5), 2)));
    else if (i === 14 || i === 21) { D(mirror(join([line([[62, -82], [98, -30], [122, 32]], 17, 19), circle(127, 46, 19), line([[118, 40], [106, 48]], 7)], 6))); stitch(p, [[86, -66], [72, -56]], 2, dk); stitch(p, [[-86, -66], [-72, -56]], 2, dk); }
    else if (i === 28) { D(mirror(poly(curve([[40, -108], [82, -98], [122, -20], [134, 30], [96, 38], [62, -20]], 5), 2))); }
    else if (i === 30) { const h: [number, number][] = [[42, -108], [80, -98], [134, 10], [126, 34], [114, 22], [104, 44], [94, 28], [82, 44], [62, 0]]; D(mirror(poly(h, 2))); }
    else { D(SLEEVE(23, 22)); if (i === 6 || i === 18) for (const s of [-1, 1]) p.cel(line([[s * 108, 30], [s * 136, 22]], 6), i === 6 ? '#8c8a99' : '#e6dfce', { line: 3 }); }
  }
  if (z === 5) {
    if (i === 4) { D(mirror(poly(curve([[16, 214], [84, 214], [88, 232], [14, 232]], 4), 2))); for (const s of [-1, 1]) p.fill(line([[s * 34, 214], [s * 52, 198], [s * 68, 214]], 4), '#8a5a1c'); }
    if (i === 9) { D(mirror(join([box(39, 194, 48, 44, 6), poly(curve([[18, 206], [58, 200], [84, 214], [86, 232], [18, 232]], 5), 2)]))); for (const s of [-1, 1]) p.cel(box(s * 39, 178, 54, 12, 4), '#8c8a99', { line: 3 }); }
    if (i === 15) { D(FOOT()); for (const s of [-1, 1]) p.cel(circle(s * 78, 212, 9), '#ffd95f', { line: 3 }); }
    if (i === 22) { D(FOOT()); for (const s of [-1, 1]) stitch(p, [[s * 34, 206], [s * 54, 214]], 2, '#b9ad95'); }
    if (i === 27) { D(mirror(join([box(38, 190, 58, 60, 6), poly(curve([[8, 204], [60, 200], [88, 214], [90, 234], [8, 234]], 5), 2)]))); for (const s of [-1, 1]) p.fill(line([[s * 14, 230], [s * 84, 230]], 3), '#7fb0f2'); }
  }
  if (z === 4) {
    const own = !PIECES[i].at.includes(2), waist = box(0, 143, 260, 200), whole = D; if (own) { const F = (q: Shape): Pic => whole(both(q, waist)); legs(p, i, F, dk); return; } legs(p, i, D, dk); return;
  }
}
function legs(p: Pic, i: number, D: (s: Shape) => Pic, dk: string): void {
  {
    if (i === 8 || i === 20) { D(LEGS(25, 178)); stitch(p, [[0, 66], [0, 82]], 2.4); }
    if (i === 31) { D(mirror(join([oval(38, 104, 46, 62), box(20, 50, 44, 40, 6)], 14))); for (const s of [-1, 1]) p.cel(box(s * 36, 172, 50, 16, 6), '#1f7a40', { line: 4 }); }
    if (i === 13) { D(poly(curve([[-56, 34], [56, 34], [96, 150], [60, 168], [0, 172], [-60, 168], [-96, 150]], 5), 2)); for (const x of [-34, 0, 34]) stitch(p, [[x * 0.7, 66], [x * 1.4, 160]], 2.2, dk); }
    if (i === 3) { D(GOWN(190, 96)); stitch(p, [[22, 34], [30, 186]], 3); stitch(p, [[-78, 170], [-20, 177]], 3, dk); }
    if (i === 7) { D(GOWN(196, 104)); stitch(p, [[4, 36], [6, 190]], 3); for (const s of [-1, 1]) stitch(p, [[s * 42, 36], [s * 60, 184]], 2.4, dk); }
    if (i === 12) { D(GOWN(190, 100)); p.cel(poly([[-13, 30], [13, 30], [18, 193], [-18, 193]], 1), '#ff8b6e', { line: 3.4 }); }
    if (i === 19) { D(GOWN(192, 104)); for (const x of [-46, -16, 16, 46]) stitch(p, [[x * 0.9, 50], [x * 1.5, 180]], 1.8, '#cfc6b2'); }
    if (i === 25) { D(GOWN(192, 90)); stitch(p, [[40, 34], [46, 186]], 3); }
    if (i === 26) { D(mirror(join([line([[32, 30], [38, 178]], 28), box(18, 40, 44, 60, 4)]))); for (const s of [-1, 1]) p.cel(box(s * 40, 176, 58, 16, 5), '#7fb0f2', { line: 4 }); }
    if (i === 27) { D(mirror(join([line([[34, 40], [38, 220]], 29), box(18, 46, 44, 40, 4)]))); stitch(p, [[-62, 66], [62, 66]], 3, dk); }
  }
}
const parts = (z: number): [number, number, [number, number]] => { const [a, b, c, d] = PART[z]; return [c - a, d - b, [(a + c) / 2, (b + d) / 2]]; };
PIECES.forEach((q, i) => { for (const z of q.at) { const [w, h, mid] = parts(z); add(`p${i}-${z}`, w, h, (p) => wear(p, i, z), 1.7, mid); } });
/** A piece as it hangs on the rack: its parts together, only as large as it is. */
PIECES.forEach((q, i) => {
  const a = Math.min(...q.at.map((z) => PART[z][0])), b = Math.min(...q.at.map((z) => PART[z][1])), c = -a, d = Math.max(...q.at.map((z) => PART[z][3]));
  add('i' + i, c - a, d - b, (p) => { for (const z of ORDER) if (q.at.includes(z)) { const [w, h, m] = parts(z), t = new Pic(w, h, p.k, m); wear(t, i, z); p.stamp(t, m[0], m[1]); } }, 1, [(a + c) / 2, (b + d) / 2]);
});

const SKINTONE = '#f3bd8e', SUIT = '#f0cdc4', HAIR = '#a8452b';
add('pip', BODY.w, BODY.h, (p) => {
  p.cel(mirror(join([line([[62, -82], [98, -30], [122, 32]], 15), circle(127, 46, 16), line([[118, 40], [106, 48]], 6)], 4)), SKINTONE, { line: 5 }); p.cel(SLEEVE(17, 16, [114, 12]), SUIT, { line: 5 });
  p.cel(FOOT(0.4), SKINTONE, { line: 5 }); p.cel(join([LEGS(24, 184), TRUNK(70, 70)], 14), SUIT, { line: 5 });
  stitch(p, [[0, -96], [0, 60]], 2, '#b98a86'); dots(p, [[0, -70], [0, -36], [0, -2]], 5);
  p.cel(box(0, -128, 34, 30, 6), SKINTONE, { line: 4 });
  p.cel(join([circle(-64, -186, 15), circle(64, -186, 15)]), SKINTONE, { line: 5 }); p.cel(oval(0, -192, 63, 64), SKINTONE, { line: 5 });
  p.cel(poly(curve([[-64, -196], [-58, -244], [-18, -262], [6, -274], [14, -258], [48, -250], [64, -204], [44, -222], [10, -230], [-34, -224]], 5), 1), HAIR, { line: 5 });
}, 1.7, [0, (BODY.top + BODY.bottom) / 2]);
// The face lies over the hood but under the hats' brims; it is a picture of its own so that it can change.
const face = (name: string, draw: Draw): void => add(name, 110, 84, draw, 2, [0, -180]);
const nose = (p: Pic): Pic => p.cel(oval(0, -178, 13, 11), '#ee8f73', { line: 4 });
const eyes = (p: Pic, r = 6, dx = 0): void => { for (const s of [-1, 1]) { p.cel(circle(s * 25, -196, 11), '#ffffff', { line: 3 }); p.fill(circle(s * 25 + dx, -195, r), INK); } };
face('f-calm', (p) => { eyes(p); nose(p); p.fill(line(curve([[-16, -156], [0, -150], [18, -157]], 5, false), 3), INK); });
face('f-glad', (p) => { for (const s of [-1, 1]) p.fill(line(curve([[s * 25 - 11, -192], [s * 25, -203], [s * 25 + 11, -192]], 5, false), 3.4), INK); nose(p); p.cel(poly(curve([[-24, -162], [24, -162], [14, -142], [0, -138], [-14, -142]], 5), 1), '#8a1c2a', { line: 4 }); p.fill(oval(0, -143, 9, 4), '#f58a7a'); });
face('f-oops', (p) => { eyes(p, 4); nose(p); p.fill(line([[-20, -150], [-10, -156], [0, -150], [10, -156], [20, -150]], 3), INK); p.fill(poly(curve([[48, -204], [54, -190], [48, -184], [42, -190]], 4)), '#8fd3f0'); });
face('f-busy', (p) => { eyes(p, 6, 5); nose(p); p.fill(circle(12, -154, 5), INK); });

// ───────── Roles ─────────

/** What the card of a role shows: a chunky doll, coloured only where the role insists. */
const DOLL: Shape[] = [circle(0, -46, 21), box(0, -20, 36, 15, 5), poly([[-20, -13], [20, -13], [23, 21], [-23, 21]], 4), mirror(line([[31, -9], [40, 20]], 8)), mirror(box(12, 38, 20, 28, 4)), mirror(poly([[3, 56], [21, 56], [31, 67], [3, 67]], 2))];
ROLES.forEach((r, i) => add('role' + i, 108, 144, (p) => { for (const z of [5, 4, 3, 2, 1, 0]) { const c = r[z]; if (c === '.') p.cel(DOLL[z], '#ddd0b6', { line: 2, ink: '#bfae8b', shade: 0 }); else p.cel(DOLL[z], HUE[c as Color], { line: 3.6, pattern: { color: DARK[c as Color], at: (x, y) => WEAVE[c as Color](x * 1.7, y * 1.7) } }); } }, 2));
const prop = (n: number, draw: Draw): void => add('prop' + n, 76, 76, draw, 2);
const wood = '#a8692f', steel = '#c9d3de', o3 = { line: 3.6 };
prop(0, (p) => { p.cel(poly(curve([[-30, 0], [-6, -17], [18, 0], [32, -14], [32, 14], [18, 0], [-6, 17]], 5), 1), '#8fc9e8', o3); p.fill(circle(-16, -4, 3.4), INK); });
prop(1, (p) => { p.cel(line([[0, 4], [0, 32]], 6), '#3da45c', o3); for (const [x, y] of [[-14, -8], [14, -8], [0, -20], [0, 0]]) p.cel(circle(x, y, 12), x ? '#ffb3c4' : '#fdfaf0', o3); });
prop(2, (p) => { p.fill(line(curve([[-18, -28], [-20, -4], [0, 8], [20, -4], [18, -28]], 6, false), 4), INK); p.fill(line(curve([[0, 8], [2, 22], [16, 24]], 5, false), 4), INK); p.cel(circle(20, 22, 11), steel, o3); });
prop(3, (p) => { for (let a = 0; a < 8; a++) p.cel(line([[0, 0], [Math.cos(a * 0.785) * 32, Math.sin(a * 0.785) * 32]], 4), wood, { line: 2.6 }); p.cel(cut(circle(0, 0, 25), circle(0, 0, 15)), wood, o3); p.cel(circle(0, 0, 7), GOLD, o3); });
prop(4, (p) => { p.cel(poly([[-30, -4], [30, -4], [22, 26], [-22, 26]], 4), '#d79a4c', o3); for (const x of [-16, 2, 18]) p.cel(oval(x, -10, 11, 13), '#fdfaf0', o3); });
prop(5, (p) => { p.cel(poly(curve([[-10, -20], [10, -20], [28, 10], [22, 30], [-22, 30], [-28, 10]], 5), 1), '#b98f55', o3); p.cel(poly([[-16, -32], [16, -32], [8, -20], [-8, -20]], 3), '#b98f55', o3); p.cel(circle(0, 10, 9), GOLD, o3); });
prop(6, (p) => { p.cel(poly([[-30, 22], [-32, -16], [-14, 0], [0, -26], [14, 0], [32, -16], [30, 22]], 3), GOLD, o3); for (const x of [-16, 0, 16]) p.cel(circle(x, 12, 5), RED, { line: 2.4 }); });
prop(7, (p) => { p.cel(poly(curve([[-22, -4], [22, -4], [20, 26], [-20, 26]], 4), 2), '#9fb4c4', o3); p.cel(poly([[18, 2], [34, -14], [38, -8], [20, 16]], 1), '#9fb4c4', o3); p.fill(line(curve([[-16, -6], [-10, -26], [12, -24], [14, -6]], 5, false), 3.6), INK); });
prop(8, (p) => { p.cel(oval(0, 16, 34, 9), steel, o3); p.cel(poly(curve([[-22, 12], [-18, -12], [0, -20], [18, -12], [22, 12]], 5), 1), steel, o3); p.cel(circle(0, -23, 5), GOLD, o3); });
prop(9, (p) => { p.fill(line(curve([[0, -10], [0, 26], [10, 32], [16, 24]], 5, false), 3.6), INK); p.cel(poly(curve([[-34, 2], [-24, -20], [0, -30], [24, -20], [34, 2], [17, -4], [0, 2], [-17, -4]], 5), 1), '#8fc9e8', o3); });
prop(10, (p) => { for (let a = 0; a < 3; a++) { const u = Math.cos(a * 1.047 + 0.52), v = Math.sin(a * 1.047 + 0.52); p.cel(line([[-u * 28, -v * 28], [u * 28, v * 28]], 5), '#d9f0fb', { line: 3 }); } p.cel(circle(0, 0, 9), '#ffffff', o3); });
prop(11, (p) => { p.cel(poly(curve([[0, 26], [-34, -4], [-22, -22], [0, -28], [22, -22], [34, -4]], 6), 1), '#ffb3c4', o3); for (const x of [-20, 0, 20]) p.fill(line([[0, 24], [x, -20]], 1.8), INK); });
prop(12, (p) => { p.cel(line([[-22, 26], [20, -20], [28, -28]], 6, 3), steel, o3); p.cel(line([[-22, 4], [2, 26]], 5), GOLD, o3); });
prop(13, (p) => { p.cel(poly(curve([[-16, -14], [16, -14], [20, 22], [-20, 22]], 4), 2), '#ffe596', o3); p.cel(box(0, -20, 26, 8, 3), steel, o3); p.cel(box(0, 26, 34, 8, 3), steel, o3); p.fill(line(curve([[-10, -22], [0, -34], [10, -22]], 5, false), 3.4), INK); p.cel(poly(curve([[0, -8], [8, 8], [0, 16], [-8, 8]], 5)), '#f08a2c', { line: 2.4 }); });
prop(14, (p) => { p.cel(poly([[-26, 2], [26, 2], [18, 28], [-18, 28]], 4), '#d79a4c', o3); for (const [x, y, c] of [[-18, -8, RED], [0, -18, GOLD], [18, -8, '#ffb3c4']] as [number, number, string][]) p.cel(circle(x, y, 12), c, o3); });
prop(15, (p) => { p.cel(box(0, 0, 62, 42, 5), '#fffdf4', o3); p.fill(line([[-28, -17], [0, 6], [28, -17]], 2.8), INK); p.cel(circle(0, 8, 8), RED, o3); });
prop(16, (p) => { p.cel(line([[12, -30], [2, 10]], 5), wood, o3); p.cel(poly(curve([[-24, 6], [22, 6], [14, 28], [-14, 28]], 5), 2), steel, o3); });
prop(17, (p) => { p.cel(poly(curve([[-20, -16], [20, -16], [28, 26], [-28, 26]], 4), 3), '#fdf3dc', o3); p.cel(box(0, -20, 34, 10, 4), wood, o3); for (const x of [-9, 0, 9]) p.fill(oval(x, 6 + Math.abs(x) * 0.3, 3, 9), wood); });
prop(18, (p) => { p.cel(line([[-24, 28], [16, -12]], 5), INK, o3); p.cel(circle(20, -16, 6), '#ffffff', { line: 3 }); for (const [x, y] of [[4, -30], [32, 0], [32, -32]]) p.fill(poly([[x, y - 7], [x + 2, y - 2], [x + 7, y], [x + 2, y + 2], [x, y + 7], [x - 2, y + 2], [x - 7, y], [x - 2, y - 2]]), GOLD); });
prop(19, (p) => { p.cel(join([circle(-14, 2, 15), circle(8, 0, 17), circle(-2, -10, 14)], 6), '#ffffff', o3); p.cel(oval(26, -6, 11, 9), '#5c5a69', o3); for (const x of [-14, 8]) p.fill(line([[x, 16], [x, 28]], 4), INK); });
prop(20, (p) => { p.cel(cut(circle(0, 0, 30), circle(15, -8, 26)), '#ffe596', o3); });
prop(21, (p) => { for (let a = 0; a < 8; a++) p.cel(line([[Math.cos(a * 0.785) * 24, Math.sin(a * 0.785) * 24], [Math.cos(a * 0.785) * 32, Math.sin(a * 0.785) * 32]], 5), GOLD, { line: 3 }); p.cel(circle(0, 0, 18), '#ffd95f', o3); });
prop(22, (p) => { p.cel(poly(curve([[-28, 26], [-30, -4], [0, -26], [30, -30], [20, 4], [-4, 28]], 6), 1), '#ef7d2a', o3); p.cel(poly(curve([[30, -30], [10, -24], [24, -4]], 4), 1), '#fffdf4', o3); });
prop(23, (p) => { p.cel(line([[-28, 26], [4, 0], [30, -8]], 5, 3), wood, o3); p.cel(line([[4, 0], [8, -26]], 4, 3), wood, o3); for (const [x, y] of [[8, -28], [30, -12], [-10, 2]]) p.cel(oval(x, y, 10, 7), '#7cc96b', { line: 3 }); });
prop(24, (p) => { p.cel(line([[-6, -6], [-6, 30]], 5), wood, o3); p.cel(box(-4, -14, 48, 22, 4), steel, o3); });
prop(25, (p) => { p.cel(oval(-12, 20, 14, 10), INK, { line: 2 }); p.fill(line([[1, 18], [1, -26], [24, -32], [24, 8]], 4), INK); p.cel(oval(12, 10, 14, 10), INK, { line: 2 }); });
prop(26, (p) => { for (const [x, y, r] of [[-14, 6, 18], [16, -14, 12], [20, 20, 8]]) p.cel(poly(Array.from({ length: 10 }, (_v, a) => [x + Math.sin(a * 0.628) * (a % 2 ? r * 0.45 : r), y - Math.cos(a * 0.628) * (a % 2 ? r * 0.45 : r)] as [number, number]), 1), '#ffe596', { line: 3 }); });

// ───────── Gowns for the bow, posters ─────────

const gown = (n: number, draw: Draw): void => add('gown' + n, BODY.w, BODY.h, draw, 1.7, [0, (BODY.top + BODY.bottom) / 2]);
const flat = (p: Pic, s: Shape, c: string): Pic => p.cel(s, c, { line: 5 });
gown(0, (p) => { flat(p, GOWN(228, 118), '#8f4fb8'); flat(p, SLEEVE(24, 40, [126, 26]), '#8f4fb8'); for (let i = 0; i < 14; i++) { const x = -60 + (i * 37) % 120, y = -56 + i * 19; p.fill(poly([[x, y], [x + 5, y + 10], [x - 5, y + 10]], 2), ['#ffe596', '#ff9fb2', '#9fe0d0'][i % 3]); }; flat(p, poly(curve([[-60, -120], [0, -106], [60, -120], [56, -88], [0, -74], [-56, -88]], 5), 2), '#ffe596'); });
gown(1, (p) => { for (let i = 0; i < 9; i++) { const a = -2.75 + i * 0.29; const x = Math.cos(a) * 150, y = -70 + Math.sin(a) * 150; p.cel(line([[0, 0], [x, y]], 6, 20), i % 2 ? '#2fa7a0' : '#7fd0b0', { line: 4 }); p.cel(circle(x, y, 9), GOLD, { line: 3 }); } flat(p, GOWN(226, 84), '#17807a'); flat(p, SLEEVE(20, 18), '#17807a'); });
gown(2, (p) => { flat(p, mirror(line([[34, 40], [40, 224]], 26)), '#fdfaf0'); flat(p, TRUNK(60, 78), '#fdfaf0'); flat(p, SLEEVE(22, 22), '#fdfaf0'); for (let i = 0; i < 12; i++) p.cel(circle(-60 + (i % 4) * 40, -76 + Math.floor(i / 4) * 44, 8), [RED, '#2f70d6', GOLD][i % 3], { line: 2.6 }); flat(p, join([poly([[-52, -134], [-52, -88], [0, -108]], 5), poly([[52, -134], [52, -88], [0, -108]], 5)]), RED); });
gown(3, (p) => { flat(p, GOWN(230, 140), '#3b57a8'); flat(p, mirror(poly(curve([[44, -106], [96, -92], [150, 40], [150, 90], [100, 90], [66, 20]], 5), 2)), '#3b57a8'); for (let i = 0; i < 16; i++) p.fill(circle(-96 + (i * 61) % 192, 0 + (i * 47) % 210, i % 3 ? 3.4 : 6), '#fff6e0'); p.cel(cut(circle(0, -40, 32), circle(14, -48, 28)), '#ffe596', { line: 4 }); });
const poster = (n: number, back: string, draw: Draw): void => add('poster' + n, 190, 260, (p) => { p.cel(box(0, 0, 184, 254, 6), back, { line: 5 }); draw(p); for (let i = 0; i < 3; i++) p.fill(box(0, 96 + i * 12, 130 - i * 26, 5, 2), INK); }, 1.6);
poster(0, '#f7c325', (p) => { for (let a = 0; a < 12; a++) p.fill(poly([[0, -10], [Math.cos(a * 0.524) * 130, -10 + Math.sin(a * 0.524) * 130], [Math.cos(a * 0.524 + 0.2) * 130, -10 + Math.sin(a * 0.524 + 0.2) * 130]]), '#ffe08a', 1, box(0, 0, 176, 246, 4)); for (let i = 0; i < 3; i++) p.cel(circle(-44 + i * 44, -20, 30), [RED, '#fdfaf0', '#2f70d6'][i], { line: 5 }); for (let i = 0; i < 3; i++) { p.fill(circle(-52 + i * 44, -24, 4), INK); p.fill(circle(-36 + i * 44, -24, 4), INK); } });
poster(1, '#2b8f86', (p) => { p.cel(poly([[-30, 60], [-40, -60], [40, -60], [30, 60]], 4), '#3c3a46', { line: 5 }); p.cel(oval(0, 60, 64, 13), '#3c3a46', { line: 5 }); p.cel(oval(-14, -78, 9, 26), '#fdfaf0', { line: 4 }); p.cel(oval(14, -78, 9, 26), '#fdfaf0', { line: 4 }); });
poster(2, '#e2432f', (p) => { p.cel(poly([[-40, 40], [-44, -30], [-20, -8], [0, -50], [20, -8], [44, -30], [40, 40]], 4), GOLD, { line: 5 }); p.cel(box(0, 62, 120, 26, 8), '#2f70d6', { line: 5 }); });

// ───────── Small things ─────────

const icon = (name: string, draw: Draw): void => add(name, 64, 64, draw, 2), o4 = { line: 4 };
icon('back', (p) => { p.cel(join([poly([[-28, 0], [0, -24], [0, 24]], 3), box(12, 0, 30, 16, 4)]), RED, o4); });
icon('menu', (p) => { for (const y of [-17, 0, 17]) p.fill(box(0, y, 44, 9, 4), INK); });
icon('undo', (p) => { p.fill(line(curve([[-14, -14], [10, -18], [24, 2], [12, 22], [-10, 22]], 6, false), 5), INK); p.fill(poly([[-28, -14], [-8, -28], [-8, 0]], 2), INK); });
icon('sweep', (p) => { p.fill(cut(circle(0, 0, 24), circle(0, 0, 14)), INK); p.fill(box(20, -14, 22, 22), '#fff6e0'); p.fill(poly([[8, -26], [28, -20], [12, -4]], 2), INK); });
icon('hand', (p) => { p.cel(join([box(-1, 12, 38, 30, 12), box(-14, -8, 13, 32, 6), box(-1, -13, 13, 34, 6), box(12, -8, 13, 32, 6), line([[16, 14], [26, 0]], 6)], 2), '#fff3de', { line: 3 }); });
icon('handOff', (p) => { p.fill(join([box(-1, 12, 38, 30, 12), box(-14, -8, 13, 32, 6), box(-1, -13, 13, 34, 6), box(12, -8, 13, 32, 6), line([[16, 14], [26, 0]], 6)], 2), '#7d86a8', 0.6); });
icon('starOn', (p) => { p.cel(poly(Array.from({ length: 10 }, (_v, a) => [Math.sin(a * 0.628) * (a % 2 ? 13 : 28), 2 - Math.cos(a * 0.628) * (a % 2 ? 13 : 28)] as [number, number]), 2), GOLD, o4); });
icon('starOff', (p) => { p.cel(poly(Array.from({ length: 10 }, (_v, a) => [Math.sin(a * 0.628) * (a % 2 ? 13 : 28), 2 - Math.cos(a * 0.628) * (a % 2 ? 13 : 28)] as [number, number]), 2), '#d8cdb4', { line: 3, ink: '#a3977c' }); });
icon('tick', (p) => { p.cel(circle(0, 0, 25), '#3da45c', o4); p.fill(line([[-12, 0], [-3, 10], [14, -10]], 5), '#ffffff'); });
icon('lock', (p) => { p.fill(cut(circle(0, -8, 17), circle(0, -8, 9)), '#8b99c9'); p.fill(box(0, 10, 42, 32, 6), '#8b99c9'); });
icon('mirror', (p) => { p.cel(line([[0, 14], [0, 28]], 6), GOLD, o4); p.cel(oval(0, -7, 20, 23), GOLD, o4); p.cel(oval(0, -7, 13, 16), '#d9f0fb', { line: 3 }); });
icon('notes', (p) => { p.cel(poly([[-22, -24], [22, -24], [22, 12], [10, 24], [-22, 24]], 2), '#ffe596', o4); for (const y of [-10, 2]) p.fill(line([[-12, y], [12, y]], 2.4), INK); });
icon('prompt', (p) => { p.cel(poly(curve([[-26, -22], [26, -22], [28, 8], [4, 12], [-10, 26], [-10, 12], [-28, 8]], 3), 3), '#fffdf4', o4); for (const x of [-12, 0, 12]) p.fill(circle(x, -6, 4), INK); });
icon('chest1', (p) => { p.cel(box(0, 10, 54, 32, 4), wood, o4); p.cel(poly(curve([[-27, -6], [-22, -24], [22, -24], [27, -6]], 4), 2), '#c98545', o4); p.cel(box(0, -1, 14, 16, 3), GOLD, { line: 3 }); });
icon('chest2', (p) => { p.cel(box(0, 10, 54, 32, 4), '#2f70d6', o4); p.cel(poly(curve([[-27, -6], [-22, -24], [22, -24], [27, -6]], 4), 2), '#7fb0f2', o4); p.cel(box(0, -1, 14, 16, 3), GOLD, { line: 3 }); });
icon('album', (p) => { p.cel(box(0, 0, 54, 46, 4), '#fffdf4', o4); p.cel(circle(-10, -2, 9), RED, { line: 3 }); p.cel(circle(11, -2, 9), '#2f70d6', { line: 3 }); p.fill(line([[-18, 15], [18, 15]], 2.6), INK); });
icon('tour', (p) => { p.cel(box(-2, -4, 50, 30, 5), '#2b8f86', o4); p.cel(circle(-16, 16, 9), '#c9d3de', { line: 3.4 }); p.cel(circle(12, 16, 9), '#c9d3de', { line: 3.4 }); p.fill(line([[23, 6], [30, 6]], 3), INK); });
icon('write', (p) => { p.cel(line([[-18, 22], [14, -14]], 7), GOLD, o4); p.cel(poly([[-28, 28], [-22, 10], [-8, 22]], 1), '#fffdf4', { line: 3 }); p.cel(line([[14, -14], [20, -20]], 7), RED, o4); });
icon('stamp', (p) => { p.fill(cut(circle(0, 0, 28), circle(0, 0, 24)), RED); p.fill(cut(circle(0, 0, 19), circle(0, 0, 16.5)), RED); for (const y of [-7, 0, 7]) p.fill(line([[-28, y], [28, y]], 1.6), RED); });
icon('drum', (p) => { p.cel(box(0, 8, 52, 34, 8), RED, o4); p.cel(oval(0, -9, 26, 9), '#fdfaf0', o4); p.fill(line([[-18, 0], [-8, 22], [2, 2], [12, 22], [20, 0]], 2.2), GOLD); });
icon('clap', (p) => { p.cel(join([oval(-10, 6, 15, 20), line([[-16, -4], [-20, -18]], 6), line([[-7, -6], [-8, -22]], 6)], 3), '#fff3de', { line: 3 }); p.cel(join([oval(11, 8, 14, 18), line([[10, -2], [14, -16]], 6), line([[18, 2], [26, -10]], 6)], 3), '#ffe0b8', { line: 3 }); });
icon('next', (p) => { p.cel(poly([[-14, -20], [18, 0], [-14, 20]], 4), RED, o4); });
icon('spark', (p) => { p.cel(poly([[0, -26], [6, -6], [26, 0], [6, 6], [0, 26], [-6, 6], [-26, 0], [-6, -6]], 1), '#ffe596', { line: 3 }); });
[RED, '#f7c325', '#2f70d6', '#3da45c', '#fdfaf0'].forEach((c, i) => add('bit' + i, 20, 26, (p) => { p.fill(box(0, 0, 14, 20, 3), c); }, 2));
add('point', 90, 104, (p) => { p.cel(join([box(4, 22, 44, 40, 16), box(-12, -12, 14, 60, 7), box(4, -2, 13, 30, 6), box(18, 2, 12, 28, 6), line([[-20, 22], [-34, 8]], 7)], 3), '#fff3de', { line: 5 }); p.cel(box(4, 48, 46, 16, 4), '#2f70d6', { line: 4 }); }, 2);
/** The backs of heads in the first rows. */
add('crowd', 980, 420, (p) => {
  p.fill(box(0, 160, 980, 200), '#2a355f');
  const back = ['#33406e', '#2a355f', '#3d4a7c'];
  for (let r = 0; r < 2; r++) for (let i = 0; i < 9 + r; i++) { const x = -490 + (i + (r ? 0 : 0.5)) * 108 + (i * 37 % 20), y = r ? -70 : -130, c = back[(i + r) % 3], n = (i * 5 + r * 3) % 6; p.cel(poly(curve([[x - 62, y + 150], [x - 48, y + 48], [x, y + 36], [x + 48, y + 48], [x + 62, y + 150]], 4), 2), c, { line: 4, ink: '#141b38' }); if (n === 1) p.cel(poly([[x - 26, y - 20], [x - 22, y - 58], [x + 22, y - 58], [x + 26, y - 20]], 3), c, { line: 4, ink: '#141b38' }); if (n === 3) for (const s of [-1, 1]) p.cel(circle(x + s * 26, y - 22, 13), c, { line: 4, ink: '#141b38' }); if (n === 4) p.cel(circle(x, y - 38, 14), c, { line: 4, ink: '#141b38' }); p.cel(oval(x, y + 8, 34, 38), c, { line: 4, ink: '#141b38' }); if (n === 1) p.cel(oval(x, y - 18, 48, 9), c, { line: 4, ink: '#141b38' }); }
}, 1);

// ───────── The stage ─────────

/** Folds of heavy cloth, straight down. */
const folds = (p: Pic, s: Shape, a: string, b: string, wide: number): Pic => p.fill(s, (x) => { const u = mod(x, wide) / wide, t = u < 0.32 ? 0 : u < 0.72 ? 0.5 : 1, m = mix(a, b, t), v = parseInt(m.slice(1), 16); return [(v >> 16) & 255, (v >> 8) & 255, v & 255]; });
const curtainFringe = (p: Pic, y: number, w: number): void => { for (let i = 0; i * 92 < w + 92; i++) { const x = -w / 2 + i * 92; p.cel(poly(curve([[x - 50, y - 90], [x + 50, y - 90], [x + 46, y - 14], [x, y + 16], [x - 46, y - 14]], 5), 2), i % 2 ? '#2a3f80' : '#243872', { line: 5 }); p.cel(line(curve([[x - 44, y - 12], [x, y + 16], [x + 44, y - 12]], 5, false), 5), GOLD, { line: 2.6 }); } };
const planks = (p: Pic, y: number, bottom: number, w: number): void => { p.fill(box(0, (y + bottom) / 2, w, bottom - y), FLOOR); for (let i = -9; i <= 9; i++) p.fill(line([[i * 46, y], [i * 92, bottom]], 1.8), '#c79d62'); for (let i = 0; i < 12; i++) { const x = -400 + (i * 173) % 800, t = 0.15 + ((i * 37) % 70) / 100; p.fill(line([[x * (1 + t), y + (bottom - y) * t], [x * (1 + t) + 40, y + (bottom - y) * t]], 1.6), '#c79d62'); } p.fill(box(0, y, w, 6), INK); };
const HW = FULLW / 2, HH = FULLH / 2;
// Behind the actor: the curtain from the ceiling to the floor. The floor line is where the feet are; it is a picture of its own because it moves with the programme.
add('hall', FULLW, FULLH, (p) => { folds(p, box(0, 0, FULLW, FULLH), '#243872', '#1a2856', 58); }, 1);
add('boards', FULLW, 900, (p) => { planks(p, -446, 460, FULLW); }, 1);
add('light', 620, 700, (p) => { p.fill(poly([[-90, -350], [90, -350], [260, 350], [-260, 350]]), () => [255, 240, 190, 0.13]); p.fill(oval(0, 316, 280, 32), () => [255, 246, 214, 0.5]); }, 0.5);
add('half', 500, FULLH, (p) => { folds(p, box(0, 0, 500, FULLH), '#b8332a', '#8d211c', 50); p.fill(box(247, 0, 6, FULLH), GOLD); }, 1);
add('title', FULLW, FULLH, (p) => { folds(p, box(0, 0, FULLW, FULLH), '#243872', '#1a2856', 58); p.fill(poly([[-120, -HH], [120, -HH], [330, 420], [-330, 420]]), () => [255, 240, 190, 0.16]); planks(p, 330, HH, FULLW); p.fill(oval(0, 420, 270, 40), () => [255, 246, 214, 0.55]); }, 1);
add('lobby', FULLW, FULLH, (p) => { p.fill(box(0, 0, FULLW, FULLH), '#24386f'); for (let i = 0; i < 9; i++) for (let j = 0; j < 16; j++) p.fill(poly([[-HW + i * 122 + (j % 2) * 61, -HH + j * 108 - 14], [-HW + i * 122 + (j % 2) * 61 + 10, -HH + j * 108], [-HW + i * 122 + (j % 2) * 61, -HH + j * 108 + 14], [-HW + i * 122 + (j % 2) * 61 - 10, -HH + j * 108]]), '#2c4482'); }, 1);
add('fringe', FULLW, 260, (p) => { p.fill(box(0, -80, FULLW, 100), '#243872'); curtainFringe(p, 60, FULLW); }, 1);

/** The whole figure in clothes, for the cover. */
function figure(p: Pic, x: number, y: number, size: number, worn: number[], mood: string, k = p.k): void {
  const put = (name: string): void => { const q = PICS[name], t = new Pic(q.size[0] * size, q.size[1] * size, k), s = new Pic(q.size[0], q.size[1], k * size, q.mid); q.draw(s); t.px.set(s.px.subarray(0, Math.min(t.px.length, s.px.length))); if (s.width === t.width) p.stamp(t, x + q.mid[0] * size, y + q.mid[1] * size); else { const u = new Pic(s.width / k, s.height / k, k); u.px.set(s.px.subarray(0, u.px.length)); p.stamp(u, x + q.mid[0] * size, y + q.mid[1] * size); } };
  const top = Array<number>(6).fill(-1); for (const i of worn) for (const z of PIECES[i].at) top[z] = i;
  put('pip'); for (const z of ORDER) { if (z === 0) { if (top[0] === 23) put('p23-0'); put(mood); if (top[0] >= 0 && top[0] !== 23) put(`p${top[0]}-0`); } else if (top[z] >= 0) put(`p${top[z]}-${z}`); }
}
add('cover', 1260, 1000, (p) => {
  folds(p, box(0, 0, 1260, 1000), '#243872', '#1a2856', 58); p.fill(poly([[-150, -500], [150, -500], [430, 420], [-430, 420]]), () => [255, 240, 190, 0.16]); planks(p, 300, 500, 1260); p.fill(oval(0, 400, 330, 46), () => [255, 246, 214, 0.55]);
  figure(p, 0, 22, 1.52, [12, 11, 26, 27, 6, 17, 0], 'f-glad');
  // The next clothes fly in from both sides.
  const fly = (name: string, x: number, y: number, size: number): void => { const q = PICS[name], s = new Pic(q.size[0], q.size[1], p.k * size, q.mid); q.draw(s); const u = new Pic(s.width / p.k, s.height / p.k, p.k); u.px.set(s.px.subarray(0, u.px.length)); p.stamp(u, x, y); };
  fly('i25', -430, -40, 1.05); fly('i5', -330, -330, 1); fly('i12', 430, -60, 1.05); fly('i10', 350, -350, 1); fly('i9', -470, 260, 1.1); fly('i31', 480, 250, 0.9);
}, 1);

// ─────────

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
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
