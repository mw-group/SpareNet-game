// Every picture of the game, drawn with ink on old ledger paper. Only the eight cloths have colour. A picture file of
// the same name in assets/img (see pictures.mjs) takes the place of a drawing.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { Face as Nine } from '../../../engine/api/skin';
import { Brush, blob, box, cloud, curve, dice, mix, move, noise, oval, shaky, type Pt } from './brush';
import type { Curse, Term } from './debt';
import { FILES } from './files';

export const PAL = { ink: '#2a2622', paper: '#f1e6cc', sheet: '#fbf4e2', wash: '#8c8272', seal: '#b8382c', dim: '#cfc3a8' };
/** One cloth for every term. */
export const CLOTH: Record<Term, string> = { wall: '#c8372d', strike: '#e2821c', water: '#2c6cb8', three: '#3f9350', back: '#7d4aa3', stop: '#15898c', fall: '#d9568f', bell: '#d9ad12' };

// ───────── The hand ─────────
let seed = 1;
const wet = (w: number, s: number) => (t: number): number => w * (0.5 + 0.95 * noise(t * 70, s * 13, 10));
/** A brush stroke: thin where it begins and where it leaves. */
function ink(b: Brush, p: readonly Pt[], w = 4, a = 1, soft = true): void { const q = soft ? curve(p) : p, s = seed++; b.lay(b.line(shaky(q, 0.6, s), (t) => w * Math.min(1, 0.35 + Math.min(t, 1 - t) * 6) * (0.7 + 0.6 * noise(t * 60, s * 13, 10))), PAL.ink, a); }
/** A part of a figure: filled, shaded at one side, with an ink line round it. */
function part(b: Brush, p: readonly Pt[], fill: string = PAL.sheet, w = 3.6, shade = 0.17): void {
  const s = seed++, q = shaky(p, 0.8, s), m = b.shape(q); b.lay(m, fill); if (shade) b.lay(b.cut(m, b.shape(move(q, -5, 6))), PAL.ink, shade);
  b.lay(b.line([...q, q[0], q[1]], wet(w, s)), PAL.ink);
}
const dot = (b: Brush, x: number, y: number, r: number, c: string = PAL.ink): void => { b.lay(b.shape(oval(x, y, r, r)), c); };
/** Grey ink that ran into the paper. */
const pale = (b: Brush, p: readonly Pt[], a = 0.3, s = 3): void => { b.wash(b.shape(p), PAL.ink, a, { rim: 7, seed: s, spots: 0.5 }); };
const eye = (b: Brush, x: number, y: number, r = 4, cross = false): void => { dot(b, x, y, r); b.lay(b.shape(oval(x + r * 0.35, y + r * 0.35, r * 0.32)), PAL.sheet); if (cross) ink(b, [[x - r * 2, y + r * 2.4], [x + r * 1.4, y + r * 1.2]], 3.4); };
const foot = (b: Brush, x: number, y: number, w = 11): void => part(b, oval(x, y, w, 6), PAL.sheet, 3);

/** The little drawing that belongs to a term, so that nobody has to tell colours apart. */
function sign(b: Brush, t: Term, x: number, y: number, k: number, c: string): void {
  const L = (p: readonly Pt[], w: number, soft = true): void => { b.lay(b.line(move(soft ? curve(p) : p, x, y, k), w * k), c); }, F = (p: readonly Pt[]): void => { b.lay(b.shape(move(p, x, y, k)), c); };
  if (t === 'wall') { for (const [u, v, w] of [[-6, 7, 9], [6, 7, 9], [-9, -1, 5], [0, -1, 10], [9, -1, 5], [-6, -9, 9], [6, -9, 9]]) F(box(u, v, w, 5.6)); }
  else if (t === 'strike') F([[2, 12], [-9, -2], [-1, -2], [-4, -13], [9, 3], [1, 3], [6, 12]]);
  else if (t === 'water') for (const v of [6, -1, -8]) L([[-11, v], [-6, v + 4], [0, v], [6, v - 4], [11, v]], 3.4);
  else if (t === 'three') { F(oval(0, 7, 5)); F(oval(-7, -5, 5)); F(oval(7, -5, 5)); }
  else if (t === 'back') { L([[9, -9], [10, 2], [2, 7], [-5, 4]], 4); F([[-12, 4], [-2, 12], [-2, -4]]); }
  else if (t === 'stop') { F(box(0, 0, 18, 18, 3)); b.erase(b.shape(move(box(0, 0, 7, 7), x, y, k))); }
  else if (t === 'fall') { L([[-11, -10], [11, -10]], 3.6, false); F([[-9, 4], [9, 4], [0, -7]]); L([[0, 11], [0, 2]], 4, false); }
  else { F([[-9, -6], [-6, -2], [-6, 4], [0, 10], [6, 4], [6, -2], [9, -6]]); F(oval(0, -9, 3)); }
}

// ───────── Orin ─────────
// She alone is a dark shape on the light sheet.
function orin(b: Brush, o: 'stand' | 'step' | 'throw' | 'slip' | 'sit' | 'front'): void {
  const s = o === 'step' ? 1 : 0, sit = o === 'sit', y = sit ? -18 : 0, slip = o === 'slip';
  if (!sit) { if (slip) { ink(b, [[-10, -38], [-28, -52], [-40, -50]], 9); ink(b, [[8, -38], [22, -54], [32, -56]], 9); } else { ink(b, [[-8, -36], [-10 - s * 10, -48], [-9 - s * 14, -58 + s * 8]], 8); ink(b, [[8, -36], [9 + s * 9, -48], [12 + s * 10, -59]], 8); } }
  // The pack of knives on her back.
  part(b, move(box(0, 0, 26, 46, 7), -24, 2 + y, 1, 0.16), PAL.sheet, 3.4); for (const i of [-1, 0, 1]) ink(b, [[-26 + i * 7, 24 + y], [-31 + i * 8, 42 + y]], 5);
  part(b, blob([[-20, 22 + y], [0, 28 + y], [18, 20 + y], [20, -8 + y], [27, -40 + y * 0.4], [0, -45 + y * 0.4], [-27, -40 + y * 0.4], [-20, -6 + y]]), '#37312d', 3.6, 0.3);
  b.lay(b.line([[-19, -5 + y], [0, -9 + y], [19, -5 + y]], 8), PAL.sheet); ink(b, [[-6, 27 + y], [4, 12 + y], [10, 25 + y]], 3.6); b.lay(b.shape([[-5, 27 + y], [4, 13 + y], [10, 26 + y]]), PAL.sheet);
  if (o === 'throw') { b.lay(b.line(curve([[8, 16], [28, 26], [44, 34]]), (t) => 14 - 5 * t), '#37312d'); part(b, oval(46, 35, 6), PAL.sheet, 2.8, 0); } else if (sit) { b.lay(b.line(curve([[12, -6], [24, -16], [34, -14]]), (t) => 13 - 5 * t), '#37312d'); part(b, oval(35, -13, 6), PAL.sheet, 2.8, 0); } else { b.lay(b.line(curve([[14, 14], [22, 0], [20, -14]]), (t) => 13 - 5 * t), '#37312d'); part(b, oval(20, -17, 6), PAL.sheet, 2.8, 0); }
  // Head: a sedge hat pushed back, round face.
  part(b, blob([[-36, 44 + y], [-6, 70 + y], [30, 50 + y], [22, 38 + y], [-22, 34 + y]]), '#dccfae', 3.4); for (const i of [-20, -8, 5, 17]) ink(b, [[-5, 66 + y], [i, 42 + y]], 1.8, 0.55);
  part(b, oval(4, 41 + y, 19, 18), PAL.sheet, 3.4, 0.08); b.lay(b.shape(blob([[-16, 46 + y], [-6, 58 + y], [14, 59 + y], [23, 47 + y], [12, 51 + y], [0, 49 + y], [-8, 42 + y], [-14, 34 + y]])), PAL.ink); eye(b, 7, 41 + y, 2.9); eye(b, 17, 41 + y, 2.9); ink(b, [[9, 31 + y], [13, 29 + y], [17, 31 + y]], 2.6);
  if (o === 'front') ink(b, [[12, 34], [20, 33]], 2);
}

// ───────── Those who owe ─────────
const BEAST: Record<string, (b: Brush, up: boolean) => void> = {
  hare(b, up) {
    const d = up ? -10 : 0; foot(b, -16, -56); foot(b, 14, -56); part(b, blob([[-30, -30], [-26, 2 + d], [2, 10 + d], [26, -6 + d], [28, -40], [0, -54], [-26, -50]])); part(b, oval(-31, -30, 9)); 
    // Ears like laundry on a line.
    const e = up ? -0.9 : 0; part(b, move(blob([[-8, 0], [-10, 30], [-2, 48], [7, 30], [7, 0]]), 4, 24 + d, 1, 0.25 - e)); part(b, move(blob([[-8, 0], [-10, 30], [-2, 46], [7, 30], [7, 0]]), 20, 24 + d, 1, -0.25 - e));
    part(b, oval(14, 14 + d, 24, 20)); eye(b, 16, 18 + d, 4, up); eye(b, 31, 18 + d, 3.6); ink(b, [[24, 8 + d], [28, 5 + d], [33, 8 + d]], 2.6); b.lay(b.shape(box(26, 0 + d, 6, 7, 1)), PAL.sheet); part(b, [[-16, -12 + d], [18, -16 + d], [14, -40], [-14, -38]], '#ddd2b8', 2.8, 0.1); for (const i of [-8, 1, 10]) ink(b, [[i, -14 + d], [i - 1, -38]], 1.8, 0.5);
  },
  crow(b, up) {
    const dark = '#4a443f'; if (up) { part(b, blob([[-10, 8], [-52, 34], [-60, 20], [-34, -8], [-8, -14]]), dark); part(b, blob([[4, 10], [10, 46], [24, 40], [26, 4]]), dark); } else { part(b, blob([[-8, 10], [-50, 40], [-64, 30], [-58, 16], [-44, 14], [-40, 2], [-10, -10]]), dark); part(b, blob([[8, 10], [40, 46], [56, 40], [52, 26], [40, 20], [34, 4], [10, -8]]), dark); }
    part(b, blob([[-26, 0], [-6, 20], [18, 14], [24, -10], [6, -30], [-20, -24], [-46, -34]]), dark, 3.6, 0.35); part(b, oval(18, 16, 17), dark, 3.4, 0.2); part(b, [[30, 20], [58, 10], [30, 6]], '#d6c39a', 3); dot(b, 22, 20, 5.4, PAL.sheet); dot(b, 23, 20, 2.8); ink(b, [[-2, -28], [-4, -42], [4, -46]], 3.4); ink(b, [[8, -28], [8, -42], [16, -44]], 3.4); part(b, oval(-4, -10, 9, 8), PAL.sheet, 2.6);
  },
  pig(b, up) {
    const d = up ? -8 : 0; for (const x of [-34, -12, 16, 34]) part(b, box(x, -52, 14, 18, 4), PAL.sheet, 3); part(b, blob([[-46, -20], [-40, 14 + d], [-6, 24 + d], [30, 16 + d], [44, -14], [30, -44], [-30, -46]])); part(b, blob([[-44, 8 + d], [-42, 40 + d], [-14, 50 + d], [10, 34 + d], [4, 12 + d], [-20, 6 + d]]), '#d8caa6'); ink(b, [[-22, 48 + d], [-16, 58 + d], [-8, 56 + d]], 4.5); ink(b, [[-34, 28 + d], [-12, 30 + d]], 2.4, 0.6);
    part(b, blob([[14, 12 + d], [18, 34 + d], [30, 20 + d]]), '#e6dcc3', 3); part(b, oval(34, -2 + d, 25, 23)); part(b, oval(53, -9 + d, 12, 10), '#e2d6bb', 3); dot(b, 50, -9 + d, 2.4); dot(b, 57, -9 + d, 2.4); eye(b, 31, 6 + d, 4, up); eye(b, 47, 6 + d, 3.6); part(b, [[40, -17 + d], [45, -6 + d], [47, -18 + d]], PAL.sheet, 2.6, 0); if (up) for (const i of [0, 1, 2]) ink(b, [[-62 - i * 5, -30 + i * 14], [-50, -30 + i * 12]], 2.6, 0.6);
  },
  coon(b, up) {
    part(b, blob([[-22, -34], [-52, -20], [-60, 4], [-46, 10], [-28, -10]]), '#a79c88'); for (const x of [-46, -36]) ink(b, [[x - 8, -14], [x + 4, 4]], 6); foot(b, -14, -57); foot(b, 14, -57); part(b, blob([[-28, -30], [-22, 4], [0, 10], [24, 2], [28, -32], [0, -56]])); b.lay(b.shape(oval(2, -28, 15, 18)), '#d9ccae'); part(b, oval(4, 18, 28, 23), '#e9dfc6'); part(b, [[-22, 28], [-22, 46], [-6, 38]], '#a79c88', 3); part(b, [[30, 28], [30, 46], [14, 38]], '#a79c88', 3);
    b.lay(b.shape(blob([[-16, 22], [-2, 26], [0, 14], [-12, 10]])), '#5a524a'); b.lay(b.shape(blob([[12, 26], [26, 22], [24, 10], [12, 14]])), '#5a524a'); dot(b, -6, 18, 3, PAL.sheet); dot(b, 17, 18, 3, PAL.sheet); part(b, oval(7, 8, 9, 6), PAL.sheet, 2.4, 0); dot(b, 8, 10, 3); part(b, blob([[-4, 40], [6, 54], [22, 52], [12, 42]]), '#8f8674', 2.8); if (up) { ink(b, [[22, -6], [40, 14], [50, 30]], 8); ink(b, [[-18, -6], [-34, 12], [-38, 26]], 8); } else { ink(b, [[20, -6], [30, -20]], 8); ink(b, [[-18, -8], [-26, -22]], 8); }
  },
  toad(b, up) {
    const k = up ? 5 : 0; part(b, blob([[-22, 18], [-28, 44], [-20, 54], [8, 54], [18, 44], [12, 16]]), '#cdbf9c'); b.lay(b.shape(oval(-5, 53, 18, 5)), '#5a524a'); part(b, blob([[-50, -40], [-46, -6], [-20, 14], [16, 14], [46, -4], [52, -38], [30, -54], [-30, -54]]), '#e4d9bd'); part(b, blob([[-28, -50], [-20 - k, -26], [6, -20 + k], [36 + k, -24], [44, -48]]), PAL.sheet, 3); part(b, oval(2, 14, 12, 12)); part(b, oval(34, 14, 12, 12)); dot(b, 4, 14, 5); dot(b, 36, 14, 5); ink(b, up ? [[-10, -8], [18, -20], [44, -8]] : [[-10, -4], [18, -12], [44, -4]], 3.6); for (const [x, y] of [[-34, -10], [-26, 4], [-40, -26]]) part(b, oval(x, y, 5, 4), PAL.sheet, 2, 0); part(b, blob([[-54, -56], [-46, -40], [-24, -46], [-26, -58]]), '#e4d9bd', 3); part(b, blob([[30, -58], [34, -44], [54, -44], [58, -58]]), '#e4d9bd', 3);
  },
  mantis(b, up) {
    ink(b, [[-10, -22], [-30, -34], [-38, -58]], 5); ink(b, [[-4, -24], [-10, -40], [-14, -60]], 5); ink(b, [[4, -24], [20, -38], [24, -60]], 5); part(b, blob([[-44, -32], [-20, -6], [4, 0], [10, -16], [-14, -32]]), '#cfc4a6'); part(b, blob([[-6, -20], [0, 22], [10, 34], [18, 24], [12, -16]]), '#e9dfc6'); part(b, [[-6, 40], [14, 58], [42, 44], [22, 28]].map((p) => p as unknown as Pt), PAL.sheet); eye(b, 7, 45, 5); eye(b, 30, 44, 4.5); ink(b, [[8, 56], [0, 68]], 2.4); ink(b, [[22, 56], [34, 68]], 2.4);
    const arm = (x: number, y: number, t: number): void => { ink(b, move([[0, 0], [14, 14], [22, 22]], x, y, 1, t), 7); part(b, move([[18, 24], [34, 30], [52, 16], [58, -8], [46, 6], [32, 14], [20, 14]], x, y, 1, t), '#bdb4a2', 3); }; if (up) { arm(6, 14, 0.9); arm(10, 10, 0.35); } else { arm(6, 8, -0.7); arm(12, 4, -0.95); }
  },
  monk(b, up) {
    foot(b, -14, -57, 12); foot(b, 16, -57, 12); part(b, blob([[-38, -46], [-36, -10], [-28, 26], [-10, 44], [12, 44], [30, 26], [38, -10], [42, -46], [2, -50]]), '#9a917f', 4); for (const y of [22, -8, -34]) ink(b, [[-34 + (y > 0 ? 6 : 0), y], [2, y - 5], [36 - (y > 0 ? 6 : 0), y]], 3); for (const x of [-20, -6, 8, 22]) dot(b, x, 8, 3); part(b, oval(2, 52, 8, 9), '#9a917f', 4); part(b, blob([[-14, -20], [-10, 0], [8, 4], [26, -2], [28, -22], [8, -30]]), '#3b352f', 3); dot(b, 4, -10, 4.5, PAL.sheet); dot(b, 20, -10, 4.5, PAL.sheet);
    if (up) { ink(b, [[30, 0], [44, 20], [40, 44]], 7); part(b, move(box(0, 0, 34, 18, 4), 34, 56, 1, 0.5), '#d6c39a'); } else { ink(b, [[32, -10], [46, -22], [50, -34]], 7); part(b, move(box(0, 0, 18, 32, 4), 54, -40, 1, 0.2), '#d6c39a'); }
  },
  twin(b, up) {
    const g = '#6f6860'; b.wash(b.shape(blob([[-24, -56], [-30, -20], [-16, 12], [14, 14], [28, -16], [30, -50], [10, -60]])), PAL.ink, 0.8, { rim: 8, spots: 0.3, seed: 4 }); part(b, oval(2, 24, 22, 22), g, 3.4, 0.25); b.lay(b.shape(blob([[-20, 26], [-14, 46], [6, 52], [24, 38], [22, 28], [4, 38]])), PAL.ink); dot(b, 3, 22, 4.6, PAL.sheet); dot(b, 17, 22, 4.6, PAL.sheet); ink(b, [[-18, -4], [-28, -20], [up ? -36 : -26, up ? 4 : -34]], 7); ink(b, [[16, -4], [32, up ? 8 : -10], [38, up ? 20 : -16]], 7); part(b, oval(up ? 42 : 40, up ? 8 : -30, 10, 12), PAL.sheet, 3); ink(b, [[up ? 40 : 38, up ? 20 : -17], [up ? 42 : 40, up ? 26 : -12]], 2.6);
    for (const x of [-18, 0, 16]) ink(b, [[x, -48], [x + 3, -64]], 5, 0.5);
  },
  king(b, up) {
    const d = up ? -12 : 0; for (const x of [-74, -34, 26, 64]) part(b, box(x, -108, 30, 36, 8), '#d8ccb0', 5); part(b, blob([[-112, -40], [-104, 30 + d], [-50, 74 + d], [20, 70 + d], [82, 30 + d], [96, -40], [66, -92], [-80, -96]]), '#d8ccb0', 6); for (let i = 0; i < 16; i++) { const x = -92 + i * 9.6; ink(b, [[x, 40 + d + Math.sin(i * 0.36) * 34], [x - 12, 66 + d + Math.sin(i * 0.36) * 40]], 6); }
    part(b, oval(66, 6 + d, 58, 52), '#e9dfc6', 6); part(b, [[22, 40 + d], [14, 84 + d], [54, 58 + d]], '#cdbf9c', 5); part(b, [[82, 56 + d], [108, 82 + d], [108, 40 + d]], '#cdbf9c', 5); part(b, oval(100, -10 + d, 27, 21), '#cdbf9c', 5); dot(b, 92, -10 + d, 5.5); dot(b, 109, -10 + d, 5.5); eye(b, 58, 22 + d, 8, true); eye(b, 96, 24 + d, 7); part(b, [[58, -28 + d], [70, 4 + d], [78, -30 + d]], PAL.sheet, 4, 0); part(b, [[112, -34 + d], [122, -4 + d], [128, -36 + d]], PAL.sheet, 4, 0);
    // A crown of bills he never paid.
    for (const [i, x] of [26, 46, 66, 86, 104].entries()) { part(b, move(box(0, 0, 20, 42, 2), x, 82 + d - Math.abs(i - 2) * 5, 1, (2 - i) * 0.13), PAL.sheet, 3.4, 0.08); ink(b, [[x - 4, 92 + d], [x - 3, 76 + d]], 2.4, 0.7); } b.lay(b.line(curve([[16, 60 + d], [66, 70 + d], [116, 56 + d]]), 9), PAL.seal);
  },
  ferry(b, up) {
    const y = up ? 12 : 0; foot(b, -26, -122, 20); foot(b, 28, -122, 20); part(b, blob([[-44, 40], [0, 56], [44, 38], [52, -30], [62, -112], [0, -120], [-62, -112], [-52, -30]]), '#c9bd9f', 5.4); for (const i of [-34, -14, 8, 30]) ink(b, [[i, 0], [i * 1.3, -106]], 3, 0.55); b.lay(b.line(curve([[-46, -10], [0, -22], [48, -10]]), 13), PAL.ink); part(b, oval(-30, -40, 19, 22), PAL.sheet, 4); part(b, oval(34, -40, 19, 22), PAL.sheet, 4); dot(b, -30, -40, 5); dot(b, 34, -40, 5);
    part(b, oval(-22, 66, 26, 25), '#e9dfc6', 5); part(b, oval(26, 66, 26, 25), '#e9dfc6', 5); eye(b, -34, 66, 4.6); eye(b, -18, 66, 4.6); eye(b, 22, 66, 4.6); eye(b, 40, 66, 4.6); ink(b, [[-34, 52], [-26, 48], [-16, 52]], 3.4); ink(b, [[18, 50], [30, 55], [42, 50]], 3.4); part(b, blob([[-70, 78], [0, 128], [72, 78], [0, 70]]), '#d6c39a', 5); for (const i of [-46, -20, 6, 32, 52]) ink(b, [[0, 120], [i, 78]], 2.4, 0.5);
    const a: Pt = up ? [70, 60] : [72, -10]; ink(b, [[40, 24], [60, 10 + y], a], 13); b.lay(b.line([[a[0] - 10, a[1] + 74], [a[0] + 8, a[1] - 116]], 9), '#6b5a43'); part(b, move(blob([[-13, 0], [-15, -40], [0, -58], [15, -40], [13, 0]]), up ? 60 : a[0] + 8, up ? 100 : a[1] - 60, up ? 0.9 : 1, up ? Math.PI + 0.1 : 0.1), '#b59a6d', 4.4);
  },
  clerk(b, up) {
    part(b, blob([[-40, 30], [0, 44], [40, 28], [52, -50], [66, -124], [-66, -124], [-52, -50]]), '#4b443e', 5.4, 0.35); b.lay(b.shape([[-14, 40], [2, -6], [18, 38]]), PAL.sheet); ink(b, [[-14, 40], [2, -6], [18, 38]], 4, 1, false); part(b, blob([[-10, 38], [-9, 66], [12, 66], [13, 38]]), '#e9dfc6', 4.4, 0.1); part(b, blob([[-24, 74], [-20, 108], [4, 120], [30, 108], [34, 74], [6, 56]]), '#f3ead4', 5); part(b, box(4, 122, 44, 22, 5), PAL.ink, 4, 0); part(b, box(4, 112, 66, 7, 3), PAL.ink, 3, 0); b.lay(b.cut(b.shape(oval(-4, 88, 11)), b.shape(oval(-4, 88, 7.5))), PAL.ink); b.lay(b.cut(b.shape(oval(21, 88, 11)), b.shape(oval(21, 88, 7.5))), PAL.ink); ink(b, [[6, 88], [11, 88]], 3); dot(b, -3, 88, 3); dot(b, 22, 88, 3); ink(b, [[0, 71], [10, 69], [20, 71]], 3.4); ink(b, [[4, 60], [6, 40], [2, 24]], 5, 0.7);
    // The ledger in one hand, the counting frame in the other.
    ink(b, [[-34, 18], [-58, 0], [-54, -20]], 15); part(b, move(box(0, 0, 54, 66, 3), -62, -22, 1, 0.14), PAL.sheet, 4.4); b.lay(b.shape(move(box(-18, 0, 7, 62), -62, -22, 1, 0.14)), PAL.seal); for (const i of [14, 2, -10]) ink(b, [[-68, -18 + i], [-46, -14 + i]], 2.4, 0.6); const h: Pt = up ? [68, 56] : [66, -18]; ink(b, [[32, 18], [58, up ? 26 : 2], h], 15); part(b, move(box(0, 0, 66, 38, 4), h[0] + 6, h[1] + 8, 1, up ? 0.5 : -0.1), '#b59a6d', 4.4); for (let i = 0; i < 5; i++) for (const j of [-8, 4]) { const [q] = move([[-24 + i * 12, j + (i % 2) * 5]], h[0] + 6, h[1] + 8, 1, up ? 0.5 : -0.1); dot(b, q[0], q[1], 4.6); }
  },
};

// ───────── Lands ─────────
export const GW = 1660, GH = 1000;
/** 0 drying ground, 1 old kiln, 2 water road, 3 the pass. A sheet of the ledger with the land washed on it. */
function ground(b: Brush, land: number, s: number): void {
  const r = dice(s * 7 + 5), tint = ['#efe3c6', '#eddcc0', '#e9e4cc', '#ece0c8'][land]; b.lay(b.all(), tint); b.each((x, y, c) => { const v = (cloud(x, y, 210, s) - 0.5) * 26 + (noise(x, y, 3, s) - 0.5) * 7; c[0] += v; c[1] += v; c[2] += v * 1.1; });
  // Ruled lines of the account book, half gone.
  for (let x = -780; x < 800; x += 130) b.lay(b.line([[x, -500], [x, 500]], 1.6), PAL.seal, 0.16); for (const y of [360, -340]) b.lay(b.line([[-830, y], [830, y]], 1.6), PAL.seal, 0.16);
  for (let i = 0; i < 12; i++) { const x = (r() - 0.5) * GW, y = (r() - 0.5) * 760, w = 90 + r() * 170; b.wash(b.shape(blob([[x - w, y], [x - w * 0.3, y + w * 0.24], [x + w * 0.7, y + w * 0.14], [x + w, y - w * 0.05], [x, y - w * 0.2]])), PAL.ink, 0.07, { rim: 12, seed: i + s, spots: 0.7 }); }
  const tuft = (x: number, y: number, k: number): void => { for (let i = -2; i <= 2; i++) ink(b, [[x + i * 3 * k, y], [x + i * 5 * k, y + 11 * k], [x + i * 9 * k, y + (22 - Math.abs(i) * 3) * k]], 2.6 * k, 0.5); };
  for (let i = 0; i < 46; i++) { const x = (r() - 0.5) * (GW - 60), y = -390 + r() * 640, k = 0.6 + r() * 0.5; if (land === 1) { ink(b, [[x, y], [x + 16 * k, y + 5], [x + 30 * k, y]], 2.6, 0.45); if (i % 3 === 0) part(b, move(box(0, 0, 26, 10, 2), x, y, k, r() - 0.5), '#d5c4a1', 2, 0.1); } else if (land === 2) { tuft(x, y, k * 1.2); if (i % 4 === 0) ink(b, [[x + 40, y], [x + 70, y + 4], [x + 100, y]], 2, 0.35); } else if (land === 3) { ink(b, [[x, y], [x + 12, y + 8 * k], [x + 26, y + 2], [x + 38, y + 5]], 2.8, 0.45); if (i % 5 === 0) tuft(x + 50, y, k); } else tuft(x, y, k); }
  // The far edge: hills in pale ink, and the near edge falls away.
  const hill = (h: number, a: number, q: number): void => { const top: Pt[] = []; for (let i = 0; i <= 14; i++) top.push([-840 + i * 120, h + (noise(i * 120, q * 40, 260, s) - 0.5) * 150]); b.wash(b.shape([...curve(top), [860, 246], [-860, 246]]), PAL.ink, a, { rim: 20, spots: 0.55, seed: q }); }; b.lay(b.shape(box(0, 380, GW, 262)), mix(tint, '#ffffff', 0.35), 0.8); hill(380, 0.16, 2); hill(322, 0.26, 3); b.lay(b.line(shaky([[-830, 246], [-300, 250], [300, 244], [830, 248]], 4, 3), wet(5, 9)), PAL.ink, 0.55);
  if (land === 0 || land === 3) for (let i = 0; i < 9; i++) { const x = -760 + i * 190 + r() * 60, h = 70 + r() * 50; ink(b, [[x, 250], [x + 3, 250 + h * 0.6]], 7, 0.7); pale(b, blob([[x - 34, 250 + h * 0.5], [x - 20, 250 + h], [x + 16, 260 + h], [x + 40, 250 + h * 0.6], [x + 6, 250 + h * 0.4]]), 0.5, i); } if (land === 1) for (const x of [-560, 120, 620]) { part(b, blob([[x - 90, 248], [x - 74, 330], [x, 362], [x + 74, 330], [x + 90, 248]]), '#d9caa9', 4); b.lay(b.shape(blob([[x - 26, 250], [x - 22, 284], [x, 296], [x + 22, 284], [x + 26, 250]])), '#3b352f'); } if (land === 2) for (let i = 0; i < 40; i++) { const x = -820 + i * 42 + r() * 20, h = 60 + r() * 60; ink(b, [[x, 246], [x + 6, 246 + h * 0.6], [x + 16, 246 + h]], 3, 0.6); if (i % 3 === 0) part(b, move(oval(0, 0, 5, 14), x + 16, 246 + h, 1, -0.2), '#8f8674', 2, 0); }
}
/** The wall along the far side: a cloth line on a mud wall. */
function wall(b: Brush): void {
  const r = dice(31); part(b, box(0, -14, 1640, 104, 6), '#dccdab', 5, 0.1); for (let i = 0; i < 60; i++) { const x = (r() - 0.5) * 1600, y = -50 + r() * 74; ink(b, [[x, y], [x + 18 + r() * 26, y + 2]], 2.2, 0.35); } part(b, box(0, 44, 1660, 22, 6), '#8f8674', 4.5); for (let i = -13; i <= 13; i++) ink(b, [[i * 62, 34], [i * 62, 54]], 3, 0.8);
  for (let i = -6; i <= 6; i++) { const x = i * 124 + 20, w = 62; part(b, [[x - w / 2, 30], [x + w / 2, 30], [x + w / 2 - 4, -34], [x, -42], [x - w / 2 + 3, -34]], i % 2 ? PAL.sheet : '#cfc3a8', 3); if (i % 3 === 0) sign(b, 'wall', x, -4, 1.5, CLOTH.wall); }
}
const rocks: Record<string, (b: Brush) => void> = {
  'rock-0': (b) => { part(b, blob([[-22, -50], [-16, 0], [-22, 30], [0, 40], [22, 28], [14, 0], [24, -50]]), '#b9ad95', 4); ink(b, [[-4, -44], [-2, 24]], 3, 0.6); part(b, blob([[-62, 34], [-50, 74], [0, 92], [52, 72], [62, 36], [26, 14], [-28, 14]]), '#c9bfa6', 5); pale(b, blob([[-50, 30], [-10, 44], [46, 30], [26, 16], [-28, 16]]), 0.35); for (const [x, y] of [[-30, 56], [6, 70], [32, 50], [-6, 40]]) ink(b, [[x - 12, y], [x, y + 8], [x + 12, y]], 3, 0.6); },
  'rock-1': (b) => { for (const [x, y, w] of [[-32, -34, 56], [30, -34, 58], [0, -4, 60], [-34, 24, 50], [28, 26, 54], [-2, 54, 56]]) { part(b, box(x, y, w, 30, 4), '#d2c2a0', 4); ink(b, [[x - w / 3, y + 3], [x + w / 4, y + 2]], 2.4, 0.4); } },
  'rock-2': (b) => { part(b, blob([[-56, -46], [-50, 30], [0, 44], [50, 30], [56, -46], [0, -58]]), '#cdbf9c', 5); for (const y of [14, -26]) ink(b, [[-54, y], [0, y - 12], [54, y]], 6); part(b, oval(0, 38, 48, 17), '#6d655a', 4); ink(b, [[-20, 40], [0, 36], [22, 40]], 2.4, 0.5); },
  'rock-3': (b) => { part(b, blob([[-64, -46], [-60, 6], [-30, 50], [4, 62], [44, 36], [64, -8], [62, -46], [0, -58]]), '#c4bba6', 5.4); pale(b, blob([[8, 54], [44, 32], [60, -8], [60, -46], [20, -52], [14, 0]]), 0.5); ink(b, [[-30, 44], [-14, 10], [-24, -30]], 4, 0.7); ink(b, [[6, 58], [12, 26], [36, 10]], 4, 0.7); },
  boat: (b) => { part(b, blob([[-104, 22], [-70, -34], [0, -46], [72, -34], [108, 26], [60, 6], [0, 0], [-60, 6]]), '#b59a6d', 5); b.lay(b.shape(blob([[-90, 16], [-56, 26], [0, 30], [58, 26], [94, 18], [54, 4], [0, 0], [-56, 4]])), '#5a4c3a'); ink(b, [[-90, -4], [0, -28], [92, -4]], 3, 0.6); for (const x of [-44, 0, 44]) ink(b, [[x - 6, 26], [x + 6, 4]], 8); },
};

// ───────── Small things ─────────
interface Item { w: number; h: number; scale?: number; draw(b: Brush): void }
const ITEMS: Record<string, Item> = {
  wall: { w: 1680, h: 150, scale: 1, draw: wall },
  shadow: { w: 100, h: 40, draw: (b) => { b.lay(b.soft(b.shape(oval(0, 0, 38, 11)), 4), PAL.ink, 0.34); } },
  puddle: { w: 300, h: 230, scale: 1.2, draw: (b) => { const p = blob([[-130, 0], [-100, 70], [-10, 92], [96, 74], [134, 6], [100, -66], [0, -92], [-100, -70]]); b.lay(b.shape(p), '#c3cfd2'); b.wash(b.shape(p), '#3f5e74', 0.5, { rim: 16, spots: 0.4, seed: 6 }); for (const [x, y, w] of [[-50, 30, 60], [30, -10, 70], [-40, -44, 46], [50, 46, 40]]) b.lay(b.line(curve([[x - w / 2, y], [x - w / 5, y + 6], [x + w / 5, y - 3], [x + w / 2, y + 2]]), 4), PAL.sheet, 0.85); } },
  knife: { w: 78, h: 24, draw: (b) => { part(b, [[-4, 5], [34, 3], [36, -1], [-4, -6]], '#e9e6dd', 2.6, 0.12); part(b, box(-20, 0, 30, 10, 4), '#4b443e', 2.6, 0); for (const x of [-28, -20, -12]) ink(b, [[x - 3, -4], [x + 3, 4]], 1.8, 0.7); } },
  coin: { w: 60, h: 60, draw: (b) => { part(b, oval(0, 0, 25), '#c9a24f', 4); part(b, box(0, 0, 14, 14), PAL.paper, 3.4, 0); for (const [x, y] of [[0, 16], [0, -16], [16, 0], [-16, 0]]) dot(b, x, y, 2.4); } },
  bowl: { w: 110, h: 100, draw: (b) => { b.lay(b.soft(b.shape(oval(0, -36, 36, 9)), 4), PAL.ink, 0.35); part(b, blob([[-38, 4], [-28, -28], [0, -38], [28, -28], [38, 4], [0, 10]]), PAL.sheet, 4); part(b, oval(0, 5, 38, 11), '#a8b56b', 4, 0); for (const x of [-14, 4, 20]) ink(b, [[x, 16], [x - 6, 28], [x + 3, 42]], 3.4, 0.5); } },
  receipt: { w: 78, h: 104, draw: (b) => { part(b, shaky([[-32, 46], [32, 46], [32, -40], [22, -46], [10, -40], [-2, -46], [-14, -40], [-24, -46], [-32, -40]], 1), PAL.sheet, 3.2, 0.06); for (const y of [30, 18, 6]) ink(b, [[-22, y], [20 - y * 0.4, y]], 3, 0.7); b.lay(b.cut(b.shape(box(8, -18, 26, 26, 4)), b.shape(box(8, -18, 19, 19, 2))), PAL.seal); for (const v of [-22, -14]) b.lay(b.line([[1, v], [15, v]], 3.4), PAL.seal); } },
  warn: { w: 40, h: 64, draw: (b) => { b.lay(b.shape(blob([[-9, 26], [0, 31], [9, 26], [5, -8], [-5, -8]])), PAL.ink); dot(b, 0, -20, 6.5); } },
  dizzy: { w: 84, h: 36, draw: (b) => { ink(b, [[-34, 0], [-14, 13], [10, 9], [16, -3], [0, -9], [-12, -2]], 4); ink(b, [[18, 4], [32, 9], [36, -2], [28, -7]], 3.4); } },
  puff: { w: 140, h: 100, draw: (b) => { pale(b, blob([[-58, -20], [-46, 18], [-14, 24], [8, 38], [40, 22], [58, -8], [30, -32], [-24, -34]]), 0.4, 5); ink(b, [[-50, -8], [-36, 14], [-16, 14]], 4, 0.6); ink(b, [[6, 28], [28, 24], [40, 6]], 4, 0.6); } },
  splash: { w: 150, h: 90, draw: (b) => { for (let i = 0; i < 9; i++) { const a = 0.2 + (i / 8) * 2.74, k = 0.8 + (i % 2) * 0.25; b.lay(b.line([[Math.cos(a) * 26, Math.sin(a) * 18 - 24], [Math.cos(a) * 62 * k, Math.sin(a) * 58 * k - 24]], (t) => 7 - 4 * t), '#3f6f94'); } } },
  drop: { w: 54, h: 54, draw: (b) => { part(b, oval(0, 0, 20), '#a9c3cf', 3.4); b.lay(b.shape(oval(-6, 7, 6, 4)), PAL.sheet); } },
  bead: { w: 46, h: 46, draw: (b) => { part(b, blob([[-18, 0], [-6, 13], [6, 13], [18, 0], [6, -13], [-6, -13]]), '#6b5a43', 3.6); dot(b, 0, 0, 3.4, PAL.sheet); } },
  oar: { w: 120, h: 40, draw: (b) => { const p = curve([[-50, -8], [-14, 10], [18, 10], [50, -8]]); b.lay(b.line(p, (t) => 22 * Math.sin(Math.PI * t) + 2), '#3f6f94', 0.85); b.lay(b.line(p, (t) => 8 * Math.sin(Math.PI * t) + 1), PAL.sheet); } },
  ring: { w: 200, h: 90, draw: (b) => { b.lay(b.cut(b.shape(oval(0, 0, 94, 41)), b.shape(oval(0, 0, 84, 34))), PAL.ink, 0.65); } },
  aim: { w: 110, h: 50, draw: (b) => { b.lay(b.cut(b.shape(oval(0, 0, 50, 21)), b.shape(oval(0, 0, 42, 16))), PAL.seal); b.erase(b.shape(box(0, 0, 40, 60))); b.erase(b.shape(box(0, 0, 120, 10))); } },
  chime: { w: 420, h: 220, scale: 1, draw: (b) => { b.lay(b.cut(b.shape(oval(0, 0, 204, 104)), b.shape(oval(0, 0, 192, 95))), CLOTH.bell); b.lay(b.cut(b.shape(oval(0, 0, 160, 80)), b.shape(oval(0, 0, 153, 75))), CLOTH.bell, 0.7); } },
  arrow: { w: 100, h: 90, draw: (b) => { part(b, [[-42, 14], [4, 14], [4, 36], [44, 0], [4, -36], [4, -14], [-42, -14]], PAL.seal, 4); } },
  pause: { w: 60, h: 60, draw: (b) => { b.lay(b.shape(box(-11, 0, 12, 38, 3)), PAL.ink); b.lay(b.shape(box(11, 0, 12, 38, 3)), PAL.ink); } },
  back: { w: 60, h: 60, draw: (b) => { b.lay(b.line([[12, 20], [-12, 0], [12, -20]], 9), PAL.ink); } },
  lock: { w: 70, h: 80, draw: (b) => { b.lay(b.line(curve([[-15, 2], [-15, 22], [0, 32], [15, 22], [15, 2]]), 7), PAL.ink); part(b, box(0, -12, 48, 38, 6), '#a79c88', 4); dot(b, 0, -10, 5); } },
  heart: { w: 60, h: 60, draw: (b) => part(b, blob([[0, -23], [-24, 2], [-20, 19], [-7, 19], [0, 10], [8, 19], [21, 18], [24, 2]]), PAL.seal, 3.4, 0.12) },
  sharp: { w: 170, h: 150, draw: (b) => { part(b, blob([[-66, -50], [-58, -14], [0, -4], [60, -14], [68, -50], [0, -60]]), '#a79c88', 5); b.lay(b.shape(oval(0, -16, 50, 9)), '#cfd6d6'); part(b, move([[-14, 9], [66, 7], [74, -3], [-14, -11]], 6, 20, 1, 0.5), '#eeece4', 4); part(b, move(box(-34, 0, 44, 17, 6), 6, 20, 1, 0.5), '#4b443e', 4, 0); } },
  knives: { w: 170, h: 150, draw: (b) => { for (const a of [-0.55, -0.2, 0.15, 0.5]) { part(b, move([[-7, 0], [-5, 66], [2, 72], [8, 0]], 0, -4, 1, -a), '#eeece4', 3.6); part(b, move(box(0, -20, 15, 40, 5), 0, -4, 1, -a), '#4b443e', 3.6, 0); } part(b, blob([[-44, -30], [44, -30], [36, -64], [-36, -64]]), '#d6c39a', 4.6); } },
  guard: { w: 170, h: 150, draw: (b) => { part(b, blob([[-50, 50], [-20, 58], [0, 44], [20, 58], [50, 50], [62, 6], [40, 0], [44, -58], [-44, -58], [-40, 0], [-62, 6]]), '#4b443e', 5, 0.3); for (const y of [20, -4, -28]) b.lay(b.line([[-36, y], [36, y]], 4), PAL.sheet, 0.75); b.lay(b.line([[0, 40], [0, -54]], 4), PAL.sheet, 0.75); } },
  letter: { w: 130, h: 150, draw: (b) => { part(b, box(0, 0, 100, 130, 3), PAL.sheet, 4.4); for (const x of [32, 14, -4, -22, -38]) ink(b, [[x, 50], [x + 1, -20 - ((x * 7) % 30)]], 4, 0.8); b.lay(b.shape(box(-30, -46, 20, 20, 3)), PAL.seal); } },
  stamp: { w: 90, h: 90, draw: (b) => { const m = b.cut(b.shape(shaky(oval(0, 0, 38), 1.5)), b.shape(oval(0, 0, 32))); b.lay(m, PAL.seal, 1, { grain: 0.35 }); b.lay(b.line([[-16, 2], [-4, -13], [19, 15]], 9), PAL.seal, 1, { grain: 0.3 }); } },
  'stamp-no': { w: 90, h: 90, draw: (b) => { b.lay(b.cut(b.shape(oval(0, 0, 38)), b.shape(oval(0, 0, 34))), PAL.wash, 0.6); } },
  'node-done': { w: 90, h: 90, draw: (b) => { part(b, oval(0, 0, 34), PAL.sheet, 4.4); b.lay(b.shape(oval(0, 0, 24)), PAL.seal); } }, 'node-now': { w: 110, h: 110, draw: (b) => { part(b, oval(0, 0, 46), '#ffe9a8', 5); part(b, oval(0, 0, 32), PAL.sheet, 4); } }, 'node-shut': { w: 90, h: 90, draw: (b) => { part(b, oval(0, 0, 32), PAL.dim, 3.6, 0.08); } },
  strip: { w: 60, h: 120, draw: (b) => { part(b, box(0, 0, 44, 104, 3), PAL.sheet, 3); } },
  opening: { w: 1660, h: 930, scale: 0.8, draw: opening },
  cover: { w: 1240, h: 698, scale: 1.05, draw: (b) => { opening(b); const q = new Brush(130, 150, b.scale * 2.3); orin(q, 'sit'); b.lay(b.soft(b.shape(oval(-20, -290, 110, 24)), 8), PAL.ink, 0.35); b.stick(q, -20, -150, 1, 1); } },
};
for (const k of Object.keys(BEAST)) { const big = k === 'king' || k === 'ferry' || k === 'clerk'; for (const up of [false, true]) ITEMS[k + (up ? '-up' : '')] = { w: big ? 300 : 150, h: big ? 290 : 150, scale: big ? 1.4 : 1.7, draw: (b) => BEAST[k](b, up) }; }
for (const o of ['stand', 'step', 'throw', 'slip', 'sit'] as const) ITEMS['orin-' + o] = { w: 130, h: 150, scale: 1.8, draw: (b) => orin(b, o) };
for (const k of Object.keys(rocks)) ITEMS[k] = { w: k === 'boat' ? 240 : 160, h: k === 'boat' ? 120 : 200, draw: rocks[k] };
for (const i of [0, 1, 2, 3]) ITEMS['ground-' + i] = { w: GW, h: GH, scale: 0.75, draw: (b) => ground(b, i, i + 1) };
for (const t of Object.keys(CLOTH) as Term[]) {
  // The strip that hangs from the handle: the older the debt, the longer it is shown.
  ITEMS['cloth-' + t] = { w: 34, h: 96, draw: (b) => { part(b, curve([[-10, 44], [10, 44], [12, 10], [9, -20], [12, -44], [0, -36], [-12, -44], [-10, -18], [-13, 10]], true, 5), CLOTH[t], 2.8, 0.14); } };
  ITEMS['mark-' + t] = { w: 56, h: 56, draw: (b) => { part(b, oval(0, 0, 25), CLOTH[t], 3.4, 0.1); sign(b, t, 0, 0, 1.2, '#fffaf0'); } };
}
ITEMS['cloth-late'] = { w: 34, h: 96, draw: (b) => part(b, curve([[-10, 44], [10, 44], [12, 10], [9, -20], [12, -44], [0, -36], [-12, -44], [-10, -18], [-13, 10]], true, 5), '#9c958a', 2.8, 0.14) };
const WORD: Record<Curse, Term> = { stand: 'stop', water: 'water', wall: 'wall', throw: 'strike' };
/** The words that the others throw at Orin after the end. */
export const curseTerm = (c: Curse): Term => WORD[c];

function opening(b: Brush): void {
  // Evening on a road; everybody who still owes stands in a row, and Orin sits on a milestone with her abacus.
  ground(b, 0, 9); b.lay(b.shape(oval(470, 330, 74, 74)), PAL.seal, 0.92); const at = (n: string, x: number, y: number, k: number, face = 1): void => { const it = ITEMS[n], q = new Brush(it.w, it.h, b.scale * k); it.draw(q); b.stick(q, x, y, face, 1); };
  const row: [string, number, number, number, number][] = [['ferry', -530, 20, 1.05, 1], ['monk', -340, 0, 1.45, 1], ['coon', -200, 34, 1.3, -1], ['pig', 170, 20, 1.45, -1], ['hare', 340, 34, 1.35, -1], ['toad', 520, 8, 1.45, -1]]; for (const [n, x, y, k, f] of row) { b.lay(b.soft(b.shape(oval(x, y - 62 * k * (n === 'ferry' ? 2 : 1), 60 * k, 14)), 6), PAL.ink, 0.3); at(n, x, y, k, f); }
  const ts = Object.keys(CLOTH) as Term[]; row.forEach(([, x, y, k], i) => { for (let j = 0; j < 2 + (i % 3); j++) { const u = x - 26 + j * 24, v = y + 4 * k - (j % 2) * 14, t = ts[(i * 3 + j * (i % 2)) % 8]; b.lay(b.line([[u, v + 12], [u + 3, v + 30]], 9), PAL.ink); const c = shaky([[u - 10, v + 12], [u + 10, v + 12], [u + 11, v - 44], [u, v - 36], [u - 11, v - 44]], 2, i * 3 + j); b.lay(b.shape(c), CLOTH[t]); b.lay(b.line([...c, c[0]], 2.6), PAL.ink); } });
}

// ───────── Plates ─────────
const card = (b: Brush, w: number, h: number, fill: string, line = 4, edge: string = PAL.ink): void => { const p = shaky(box(0, 2, w - 14, h - 16, 5), 1.4, w + h); b.lay(b.soft(b.shape(move(p, 2, -5)), 3), PAL.ink, 0.28); b.lay(b.shape(p), fill); b.lay(b.line([...p, p[0], p[1]], wet(line, 5)), edge); };
const PLATES: Record<string, (b: Brush, w: number, h: number) => void> = {
  // A page of the ledger with a red double rule.
  paper: (b, w, h) => { card(b, w, h, '#fbf4e2'); b.lay(b.line([[-w / 2 + 22, h / 2 - 22], [w / 2 - 22, h / 2 - 22], [w / 2 - 22, -h / 2 + 26], [-w / 2 + 22, -h / 2 + 26], [-w / 2 + 22, h / 2 - 22]], 2), PAL.seal, 0.55); },
  main: (b, w, h) => { card(b, w, h, PAL.seal); b.lay(b.line([[-w / 2 + 20, h / 2 - 17], [w / 2 - 20, h / 2 - 17]], 2.4), '#e9a08f', 0.8); }, side: (b, w, h) => card(b, w, h, '#eadbb6'), slot: (b, w, h) => card(b, w, h, '#f5ebd2', 3), lit: (b, w, h) => card(b, w, h, '#ffe6a0', 5), dim: (b, w, h) => card(b, w, h, '#cfc3a8', 3, '#8c8272'), dark: (b, w, h) => card(b, w, h, '#37312d', 4),
  hint: (b, w, h) => { card(b, w, h, '#fbf4e2', 3.4); }, focus: (b, w, h) => { b.lay(b.cut(b.shape(box(0, 0, w - 2, h - 2, 10)), b.shape(box(0, 0, w - 13, h - 13, 6))), '#e8a51c'); b.lay(b.line([...box(0, 0, w - 2, h - 2, 10), [w / 2 - 1, h / 2 - 10]], 2.2), PAL.ink); },
  bubble: (b, w, h) => { const p = box(0, 6, w - 12, h - 24, 14), q = [...p.slice(0, 27), [-12, -h / 2 + 12], [-2, -h / 2 + 2], [12, -h / 2 + 12], ...p.slice(27)] as Pt[]; b.lay(b.shape(q), '#fffaf0'); b.lay(b.line([...q, q[0], q[1]], 3.4), PAL.ink); }, bar: (b, w, h) => { b.lay(b.shape(box(0, 0, w, h, 5)), PAL.ink); b.lay(b.shape(box(0, 0, w - 7, h - 7, 3)), '#a59a86'); },
  dish: (b, w) => { b.lay(b.shape(oval(0, 0, w / 2 - 4)), PAL.sheet, 0.4); b.lay(b.cut(b.shape(oval(0, 0, w / 2 - 3)), b.shape(oval(0, 0, w / 2 - 8))), PAL.ink); }, knob: (b, w) => part(b, oval(0, 0, w / 2 - 6), PAL.sheet, 5), round: (b, w) => part(b, oval(0, 0, w / 2 - 6), '#f5ebd2', 5), 'round-main': (b, w) => part(b, oval(0, 0, w / 2 - 6), '#ffe6a0', 6),
};

const ready = new Set<string>();
/** Makes the named pictures, a few at a time so that the screen stays alive. */
export async function prepare(ctx: Ctx, names: string[]): Promise<void> {
  const tool = paint(ctx); let i = 0;
  for (const n of names) { if (ready.has(n) || FILES.includes(n)) continue; ready.add(n); const it = ITEMS[n], b = new Brush(it.w, it.h, it.scale ?? 1.6); it.draw(b); tool.write(n, b.done(), { width: it.w, height: it.h }); if (++i % 4 === 0 || it.w > 400) await ctx.time.wait(0.001); }
}
/** One picture at once. */
export function pic(ctx: Ctx, n: string): string { if (!ready.has(n) && !FILES.includes(n)) { ready.add(n); const it = ITEMS[n], b = new Brush(it.w, it.h, it.scale ?? 1.6); it.draw(b); paint(ctx).write(n, b.done(), { width: it.w, height: it.h }); } return n; }
export const ALL = Object.keys(ITEMS).filter((n) => n !== 'cover');
export const sizeOf = (n: string): { w: number; h: number } => ITEMS[n];
export const nine = (kind: string): Nine | undefined => (FILES.includes('plate-' + kind) ? { image: 'plate-' + kind, inset: 48, scale: 0.5 } : undefined);
export function plate(ctx: Ctx, kind: string, w: number, h: number): string { const name = `plate-${kind}-${w}x${h}`; if (!ready.has(name)) { const b = new Brush(w, h, w * h > 200000 ? 1 : 1.6); PLATES[kind](b, w, h); paint(ctx).write(name, b.done(), { width: w, height: h }); ready.add(name); } return name; }
export const IMAGES: Record<string, string> = Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`]));
