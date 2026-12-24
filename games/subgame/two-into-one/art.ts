// Every picture of the game: one name, one function. A file listed in FILES wins over the drawing of the same name,
// so finished pictures go into assets/ and into FILES, and nothing else has to change.
// Style: a shop sewn from cloth. Dark plum wool with chalk marks, bright thick coats with a raw light edge, felt people, running stitches everywhere.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { bend, button, type Cut, flip, lay, move, oval, patch, type Pen, soft, stitch, TAU, thread, trace, type Look } from './cloth';

/** Finished pictures: name to file. */
export const FILES: Record<string, string> = {};
export const PLUM = '#2c1b36', CREAM = '#fff3dc', BRASS = '#f2b63c', ROSE = '#d8476f', TEAL = '#1f8f8a', SLATE = '#6a5a8c', WOOD = '#a8663a';
declare const document: { createElement(tag: 'canvas'): { width: number; height: number; getContext(kind: '2d', o?: unknown): Pen & { getImageData(x: number, y: number, w: number, h: number): { data: Uint8ClampedArray } } } };
type Draw = (c: Pen, w: number, h: number) => void;
export interface Picture { w: number; h: number; draw: Draw; scale?: number }
export const PICTURES: Record<string, Picture> = {};
const add = (name: string, w: number, h: number, draw: Draw, scale?: number): void => { PICTURES[name] = { w, h, draw, scale }; };
const flat = (c: Pen, p: Cut, color: string): void => { trace(c, p); c.fillStyle = color; c.fill(); };

// ───────── Coats: a cut, a cloth, the trims. 150 × 210, the hook of the hanger at the top. ─────────

const CLOTHS: { color: string; look: Look }[] = [
  { color: '#e2403c', look: { weave: 'twill', a: '#a81f2f', b: '#ff8a76' } }, { color: '#3f8be0', look: { weave: 'herring', a: '#1f56a8', b: '#9fd0ff' } },
  { color: '#ffc62e', look: { weave: 'velvet', a: '#d98a10', b: '#fff0a0' } }, { color: '#3fae5e', look: { weave: 'check', a: '#1c7a40', b: '#d6ffb0' } },
];
const PLAIN = { color: '#d9c9b0', look: { weave: 'linen' as const, a: '#a08c70', b: '#ffffff' } };
const sheet = (c: Pen, p: Cut, k: number, o: Look = {}): void => { const q = k < 0 ? PLAIN : CLOTHS[k]; lay(c, p, q.color, { ...q.look, ...o }); };
/** Any colour will do: four cloths in stripes. */
const mixed = (c: Pen, p: Cut): void => { lay(c, p, '#ffffff', { sew: null }); c.save(); trace(c, p); c.clip(); for (let i = -4; i < 9; i++) flat(c, [i * 34, 220, i * 34 + 34, 220, i * 34 + 114, 0, i * 34 + 80, 0], CLOTHS[(i + 8) % 4].color); c.restore(); trace(c, p); c.strokeStyle = CREAM; c.lineWidth = 2.6; c.stroke(); };
const BODY: Cut[] = [soft([50, 38, 100, 38, 116, 54, 110, 112, 124, 204, 26, 204, 40, 112, 34, 54]), soft([50, 38, 100, 38, 116, 54, 112, 92, 122, 142, 28, 142, 38, 92, 34, 54]), soft([58, 36, 92, 36, 122, 58, 146, 170, 110, 184, 75, 176, 40, 184, 4, 170, 28, 58]), soft([48, 38, 102, 38, 118, 56, 124, 114, 112, 132, 38, 132, 26, 114, 32, 56])];
const ARM: (Cut | null)[] = [soft([44, 40, 24, 58, 6, 146, 32, 154, 46, 92]), soft([44, 40, 24, 58, 6, 124, 30, 134, 46, 88]), null, soft([44, 40, 16, 56, 0, 104, 8, 124, 38, 122, 46, 86])];
const VEST = soft([52, 38, 62, 38, 75, 60, 88, 38, 98, 38, 108, 62, 104, 92, 116, 168, 34, 168, 46, 92, 42, 62], 1);
/** Where the belt, the pockets and the buttons sit on each cut: y of the belt, half its width, y of the pockets. */
const SPOT: [number, number, number][] = [[112, 37, 128], [92, 38, 104], [108, 57, 122], [90, 43, 101], [104, 31, 118]];
export function coat(c: Pen, s: number, k: number, t: number, hanger = true): void {
  if (hanger) { c.beginPath(); c.arc(75, 13, 9, Math.PI * 0.9, Math.PI * 2.45); c.strokeStyle = '#d8cfe6'; c.lineWidth = 4; c.lineCap = 'round'; c.stroke(); thread(c, 4, '#d8cfe6', 77, 22, 75, 34); thread(c, 10, WOOD, 34, 50, 75, 33, 116, 50); }
  const arm = s < 0 ? null : ARM[s], piece = (p: Cut, o: Look = {}): void => { if (k === -2) mixed(c, p); else sheet(c, p, k, o); }, dark = '#1a062866';
  if (arm) for (const p of [arm, flip(arm, 150)]) piece(p, { k: 0.9 });
  if (s === 3) for (const x of [6, 108]) { const cuff = patch(x, 114, 36, 14, 5); lay(c, cuff, '#33254a', { weave: 'cord', shadow: 0, k: 0.6, sew: null }); }
  piece(s < 0 ? VEST : BODY[s]);
  if (s < 0) { stitch(c, [75, 64, 75, 164], '#ffffff', 3, 9, 7, false); bend(c, 2.4, '#7a86c8', 56, 140, 75, 128, 94, 140); bend(c, 2.4, '#7a86c8', 50, 84, 75, 92, 100, 84); }
  else if (s === 2) { for (const [a, b] of [[60, 44], [90, 106], [50, 22], [100, 128]]) thread(c, 2.6, dark, a, 74, b, 170); thread(c, 3, dark, 75, 52, 75, 176); if (!(t & 1)) { flat(c, soft([75, 50, 56, 40, 54, 58]), CREAM); flat(c, soft([75, 50, 94, 40, 96, 58]), CREAM); button(c, 75, 50, 6, ROSE); } }
  else if (s === 3) { lay(c, patch(33, 126, 84, 18, 6), '#33254a', { weave: 'cord', shadow: 2, k: 0.7, sew: null }); thread(c, 5, '#33254a', 75, 46, 75, 126); stitch(c, [75, 48, 75, 124], '#e8dff2', 3, 2, 4, false); lay(c, patch(54, 32, 42, 14, 6), '#33254a', { weave: 'cord', shadow: 2, k: 0.6, sew: null }); }
  else { const end = s ? 140 : 202; thread(c, 3, dark, 75, 78, 75, end); for (const m of [1, -1]) { const l = [75, 80, 75 - 9 * m, 38, 75 - 27 * m, 42, 75 - 30 * m, 58, 75 - 20 * m, 62]; if (k === -2) mixed(c, l); else sheet(c, l, k, { shadow: 2, k: 0.7, sew: null }); } if (!(t & 8)) for (let y = 94; y < end - 8; y += 26) if (Math.abs(y - SPOT[s][0]) > 12 || !(t & 2)) button(c, 81, y, 4.4, '#33254a'); }
  const [by, bw, py] = SPOT[s < 0 ? 4 : s];
  if (t & 4) for (const m of [-1, 1]) { const w = s < 0 ? 22 : 27, x = 75 + m * (s < 0 ? 16 : s === 2 ? 27 : 21) - w / 2, h = s === 3 ? 22 : 27; lay(c, soft([x, py, x + w, py, x + w, py + h * 0.75, x + w / 2, py + h, x, py + h * 0.75], 1), '#fff8ea', { shadow: 3, edge: '#7a4a86', sew: null, ew: 3 }); thread(c, 4, '#7a4a86', x + 3, py + 7, x + w - 3, py + 7); }
  if (t & 2) { lay(c, patch(75 - bw, by - 8, bw * 2, 16, 4), '#5a2f22', { shadow: 3, edge: '#2a1218', sew: '#e8b880', in: 4 }); trace(c, patch(62, by - 12, 26, 24, 5)); c.strokeStyle = '#8a5a10'; c.lineWidth = 8; c.stroke(); c.strokeStyle = '#ffd766'; c.lineWidth = 5; c.stroke(); thread(c, 4, '#ffd766', 75, by, 87, by); }
  if (t & 8) for (const x of [58, 92]) for (const y of [66, s === 0 ? 88 : 78]) button(c, x, y, 7, '#f5b62e', true);
  if (t & 1) { const q: [number, number, number][] = []; for (let i = 0; i <= 8; i++) { const u = (i / 8) * Math.PI; q.push([75 - Math.cos(u) * 31, 38 + Math.sin(u) * 17, 12.5]); } for (const [x, y, r] of q) flat(c, oval(x + 1, y + 4, r + 1), '#2a183080'); for (const [x, y, r] of q) flat(c, oval(x, y, r), '#c7b4d6'); for (const [x, y, r] of q) { flat(c, oval(x - 1, y - 2, r - 2.5), '#ffffff'); for (let j = 0; j < 7; j++) { const u = (j / 7) * TAU; thread(c, 1.6, '#cbbcdc', x + Math.cos(u) * 4, y + Math.sin(u) * 4, x + Math.cos(u + 0.3) * 9.5, y + Math.sin(u + 0.3) * 9.5); } } }
}
const scissors: Draw = (c) => { thread(c, 4, '#d8cfe6', 75, 22, 75, 60); c.beginPath(); c.arc(75, 13, 9, Math.PI * 0.9, Math.PI * 2.45); c.strokeStyle = '#d8cfe6'; c.lineWidth = 4; c.stroke(); for (const m of [1, -1]) { c.save(); c.translate(75, 108); c.scale(m, 1); c.rotate(0.24); flat(c, [-6, -4, 9, -4, 3, 92, -3, 92], '#0b061466'); lay(c, [-9, -10, 7, -8, 1, 88, -5, 84], m > 0 ? '#dfe6f2' : '#b9c4d8', { edge: '#6f7a94', sew: null, shadow: 0 }); c.restore(); } for (const m of [1, -1]) { trace(c, oval(75 + m * 24, 68, 17, 22)); c.strokeStyle = '#0b061466'; c.lineWidth = 15; c.stroke(); c.strokeStyle = ROSE; c.lineWidth = 12; c.stroke(); c.strokeStyle = '#ff9fb8'; c.lineWidth = 3; c.stroke(); thread(c, 12, ROSE, 75 + m * 14, 88, 75, 108); } button(c, 75, 108, 9, BRASS, true); };
add('scissors', 150, 210, scissors);
/** Coats are drawn when they are first needed. `c` hangs, `w` is worn, `m` is small for the sample book. Codes as in rules.ts; colour '-' of a wish is any. */
const num = (q: string): number => (q === '-' ? -1 : parseInt(q, 16));
function coatPicture(name: string): Picture | undefined { const m = /^([cwmq])([-\d])([-\d])([\da-f])$/.exec(name); if (!m) return undefined; const s = num(m[2]), t = num(m[4]), k = s >= 0 && m[3] === '-' ? -2 : num(m[3]); return { w: 150, h: 210, scale: m[1] === 'm' ? 0.8 : 1.8, draw: (c) => coat(c, s, k, t, m[1] === 'c') }; }

// ───────── The shop ─────────

const chalk = (c: Pen, p: Cut, a = '#fff3dc2e'): void => { stitch(c, p, a, 3, 14, 8); };
const room = (k: number): Draw => (c, w, h) => {
  const wall = ['#3d2549', '#25334f', '#4a2a35'][k], floor = ['#6b3f55', '#3f4f6b', '#7a4a3c'][k]; lay(c, [-10, -10, w + 10, -10, w + 10, h, -10, h], wall, { edge: null, sew: null, shadow: 0, k: 5 });
  // Broad ribs of wool, chalk marks of pattern pieces.
  for (let i = 0; i < 22; i++) { c.fillStyle = i % 2 ? '#ffffff08' : '#00000014'; c.fillRect(i * 60, 0, 60, 420); } chalk(c, move(BODY[0], 60, 60, 1.3)); chalk(c, move(BODY[2], 540, 70, 1.4)); chalk(c, move(BODY[1], 1000, 90, 1.4)); chalk(c, move(ARM[0]!, 330, 80, 1.5)); chalk(c, move(ARM[3]!, 880, 150, 1.5)); for (let i = 0; i < 32; i++) thread(c, 2.4, '#fff3dc30', 20 + i * 40, 408, 20 + i * 40, i % 5 ? 398 : 388);
  // Skirting of measuring tape, boards of felt.
  for (let i = 0; i < 9; i++) lay(c, patch(i * 160 - 60 - (i % 2) * 14, 424, 164, 310, 3), floor, { edge: '#00000040', sew: i % 2 ? '#ffffff22' : '#ffffff30', shadow: 0, k: 3 }); lay(c, patch(-20, 406, w + 40, 30, 4), '#e9b93f', { edge: '#8a5a10', sew: null, shadow: 6, k: 4 }); for (let i = 0; i < 65; i++) thread(c, i % 5 ? 2 : 3.4, '#5a3410', i * 20 + 6, 434, i * 20 + 6, i % 5 ? 424 : 414);
  // A rug for the people who wait.
  lay(c, patch(20, 556, 1240, 150, 60), ['#a83e63', '#2f8a86', '#c0752f'][k], { edge: CREAM, sew: CREAM, shadow: 6, k: 3, in: 14 }); for (let i = 0; i < 30; i++) button(c, 62 + i * 40, 680, 4, i % 2 ? BRASS : '#fff3dc');
};
for (let k = 0; k < 3; k++) add('room' + k, 1280, 720, room(k), 1.2);
add('rail', 1280, 40, (c) => { c.fillStyle = '#0b061455'; c.fillRect(0, 18, 1280, 14); const g = c.createLinearGradient(0, 8, 0, 26); g.addColorStop(0, '#fff0b0'); g.addColorStop(0.4, '#f0b43a'); g.addColorStop(1, '#8a5210'); c.fillStyle = g; c.fillRect(0, 8, 1280, 17); }, 1.4);
add('bell', 90, 100, (c) => { flat(c, soft([22, 78, 28, 30, 45, 14, 62, 30, 68, 78, 82, 88, 8, 88], 2), '#8a5210'); lay(c, soft([24, 74, 30, 30, 45, 15, 60, 30, 66, 74, 78, 84, 12, 84], 2), '#f2b63c', { edge: '#fff0b0', sew: null, shadow: 0 }); button(c, 45, 90, 8, '#c77f1c', true); }); add('bell_off', 90, 100, (c) => { chalk(c, soft([24, 74, 30, 30, 45, 15, 60, 30, 66, 74, 78, 84, 12, 84], 2), '#fff3dc80'); });

// ───────── People of felt ─────────

interface Folk { skin: string; hair: string; hat: string; kind: 'bowler' | 'beret' | 'bun' | 'cap' | 'bobble' | 'wide' | 'curl' | 'scarf' | 'glasses' | 'tuft'; shirt: string; more?: 'beard' | 'glasses' | 'freckles' }
const FOLK: Record<string, Folk> = {
  g0: { skin: '#f7c9a0', hair: '#5a3226', hat: '#4b5fa8', kind: 'bowler', shirt: '#b9a6d8', more: 'beard' }, g1: { skin: '#e2a070', hair: '#2c1b2e', hat: '#e2596c', kind: 'beret', shirt: '#8fd0c4' }, g2: { skin: '#fbdcbc', hair: '#e58a3a', hat: '#4aa58c', kind: 'bobble', shirt: '#f2c5a0', more: 'freckles' }, g3: { skin: '#b87850', hair: '#1f1626', hat: '#f0b13c', kind: 'curl', shirt: '#e8a0b8' },
  g4: { skin: '#f3c39c', hair: '#c9c3d6', hat: '#8a5bb0', kind: 'wide', shirt: '#a8c8e8', more: 'glasses' }, g5: { skin: '#f0b98c', hair: '#6b3a24', hat: '#58709c', kind: 'cap', shirt: '#d8c080' }, g6: { skin: '#ffe0c4', hair: '#33253f', hat: '#e8707f', kind: 'bun', shirt: '#c0d890' }, g7: { skin: '#cf9268', hair: '#40283a', hat: '#2f9a94', kind: 'scarf', shirt: '#e0b0a0' },
  boss: { skin: '#f8d0ac', hair: '#efe8f8', hat: ROSE, kind: 'glasses', shirt: TEAL, more: 'glasses' }, boy: { skin: '#f6c8a0', hair: '#c8622c', hat: '#ffc62e', kind: 'tuft', shirt: '#4b5fa8', more: 'freckles' },
};
type Face = '' | '_glad' | '_sad';
function headOf(c: Pen, f: Folk, face: Face): void {
  const felt = (p: Cut, col: string, sew: string | null = '#ffffff70'): void => lay(c, p, col, { sew, edge: '#fff3dc66', ew: 1.6, in: 5, shadow: 3 }); const k = f.kind;
  if (k === 'bun') { felt(oval(70, 14, 17), f.hair); } if (k === 'glasses') { felt(oval(70, 18, 20), f.hair); } if (k === 'wide' || k === 'beret' || k === 'bun' || k === 'glasses') felt(soft([24, 60, 40, 26, 100, 26, 116, 60, 114, 108, 26, 108]), f.hair, null); if (k === 'curl') for (const [x, y] of [[30, 56], [36, 34], [56, 20], [84, 20], [104, 34], [110, 56], [28, 80], [112, 80]]) felt(oval(x, y, 18), f.hair, null); if (k === 'scarf') felt(soft([18, 66, 36, 18, 104, 18, 122, 66, 108, 124, 32, 124]), f.hat);
  for (const x of [30, 110]) if (k !== 'scarf') felt(oval(x, 80, 9, 11), f.skin, null); felt(soft([34, 46, 70, 30, 106, 46, 112, 86, 92, 116, 48, 116, 28, 86]), f.skin, null);
  if (k === 'bowler') { felt(soft([34, 60, 34, 20, 70, 4, 106, 20, 106, 60]), f.hat); felt(patch(18, 50, 104, 14, 7), f.hat, null); lay(c, patch(35, 40, 70, 11, 2), '#2c1b36', { sew: null, edge: null, shadow: 0 }); } if (k === 'beret') { felt(soft([24, 54, 14, 30, 60, 6, 118, 20, 118, 48, 100, 56]), f.hat); thread(c, 6, f.hat, 66, 12, 70, 2); } if (k === 'bobble') { felt(soft([32, 58, 36, 20, 70, 6, 104, 20, 108, 58]), f.hat); lay(c, patch(28, 46, 84, 18, 8), '#fff3dc', { weave: 'cord', sew: null, edge: null, shadow: 2 }); felt(oval(70, 8, 12), '#fff3dc', null); }
  if (k === 'wide') { felt(soft([36, 50, 40, 16, 70, 6, 100, 16, 104, 50]), f.hat); felt(oval(70, 52, 66, 12), f.hat); button(c, 98, 44, 8, BRASS); } if (k === 'cap') { felt(soft([30, 56, 32, 24, 70, 8, 108, 24, 110, 56]), f.hat); felt(soft([62, 50, 122, 48, 136, 62, 70, 64]), f.hat, null); button(c, 70, 13, 5, '#fff3dc'); } if (k === 'bun') { felt(soft([32, 62, 38, 30, 70, 22, 102, 30, 108, 62, 84, 46, 56, 46]), f.hair, null); felt(patch(48, 18, 44, 9, 4), f.hat, null); } if (k === 'curl') { for (const [x, y] of [[46, 44], [66, 36], [88, 40]]) felt(oval(x, y, 14), f.hair, null); felt(soft([92, 24, 122, 12, 118, 44]), f.hat); felt(soft([92, 28, 66, 10, 72, 42]), f.hat); }
  if (k === 'glasses') { felt(soft([34, 62, 40, 32, 70, 26, 100, 32, 106, 62, 86, 46, 54, 46]), f.hair, null); thread(c, 5, f.hat, 48, 4, 92, 30); thread(c, 5, BRASS, 92, 4, 48, 30); } if (k === 'tuft') { felt(soft([30, 62, 28, 30, 56, 18, 50, 2, 78, 14, 92, 4, 92, 20, 112, 32, 108, 62, 88, 46, 52, 48]), f.hair, null); } if (k === 'scarf') { felt(soft([32, 60, 44, 34, 96, 34, 108, 60, 70, 44]), f.hair, null); }
  if (f.more === 'beard') { felt(soft([32, 86, 54, 92, 70, 86, 86, 92, 108, 86, 98, 122, 70, 130, 42, 122]), f.hair, null); }
  // Embroidered face: thread for eyes, brows and mouth, felt dots for cheeks.
  const ink = '#2c1b36'; for (const x of [46, 94]) flat(c, oval(x, 92, 8, 6), '#ff7a6a66'); if (face === '_glad') for (const x of [54, 86]) bend(c, 4.4, ink, x - 7, 78, x, 68, x + 7, 78); else for (const x of [54, 86]) { button(c, x, 75, 5.6, ink); flat(c, oval(x - 2, 73, 1.7), '#ffffff'); } if (face === '_sad') { thread(c, 3.6, ink, 45, 65, 60, 60); thread(c, 3.6, ink, 95, 65, 80, 60); bend(c, 4, ink, 61, 104, 70, 95, 79, 104); } else if (face === '_glad') { flat(c, soft([58, 94, 82, 94, 78, 107, 62, 107]), '#8a2440'); } else bend(c, 4, ink, 60, 98, 70, 105, 80, 98);
  if (f.more === 'glasses') { for (const x of [54, 86]) { c.beginPath(); c.ellipse(x, 75, 13, 13, 0, 0, TAU); c.fillStyle = '#ffffff30'; c.fill(); c.strokeStyle = BRASS; c.lineWidth = 3.4; c.stroke(); } thread(c, 3.4, BRASS, 67, 74, 73, 74); } if (f.more === 'freckles') for (const [x, y] of [[44, 88], [49, 92], [91, 92], [96, 88]]) flat(c, oval(x, y, 1.8), '#b0603a');
}
/** From the neck down in a knitted shirt; a coat is laid over it. Same frame as a coat. */
function body(c: Pen, f: Folk, apron = false): void {
  for (const x of [58, 92]) { lay(c, patch(x - 11, 124, 22, 74, 6), '#4b3a5e', { edge: '#fff3dc44', sew: null, ew: 1.6 }); lay(c, patch(x - 15, 190, 30, 18, 8), '#2a1828', { edge: '#fff3dc55', sew: null, ew: 1.6 }); } const o: Look = { weave: 'cord', a: '#00000022', b: '#ffffff33', edge: '#fff3dc66', sew: null, ew: 1.6, k: 0.8 }, a = soft([48, 40, 32, 52, 22, 118, 40, 122, 50, 84]);
  for (const p of [a, flip(a, 150)]) lay(c, p, f.shirt, o); flat(c, oval(31, 124, 9), f.skin); flat(c, oval(119, 124, 9), f.skin); lay(c, soft([50, 38, 100, 38, 112, 54, 108, 142, 42, 142, 38, 54]), f.shirt, o); lay(c, patch(56, 28, 38, 18, 8), f.skin, { edge: null, sew: null, shadow: 0 });
  if (apron) { lay(c, soft([52, 74, 98, 74, 104, 100, 112, 170, 38, 170, 46, 100], 1), '#fff3dc', { edge: '#b89a70', sew: '#d8476f' }); thread(c, 4, '#fff3dc', 56, 74, 60, 44); thread(c, 4, '#fff3dc', 94, 74, 90, 44); bend(c, 9, BRASS, 46, 44, 75, 92, 104, 44); for (let i = 1; i < 9; i++) { const u = i / 9, y = 44 + 2 * u * (1 - u) * 48; thread(c, 2, '#5a3410', 46 + 58 * u, y - 4, 46 + 58 * u, y + 2); } }
}
for (const [n, f] of Object.entries(FOLK)) { for (const face of ['', '_glad', '_sad'] as Face[]) add(n + face, 140, 132, (c) => headOf(c, f, face), 1.6); add(n + '_body', 150, 210, (c) => body(c, f, n === 'boss' || n === 'boy'), 1.5); }
add('dummy', 150, 210, (c) => { thread(c, 9, WOOD, 75, 140, 75, 196); thread(c, 9, WOOD, 40, 204, 75, 190, 110, 204); lay(c, soft([52, 38, 98, 38, 112, 54, 100, 96, 110, 148, 40, 148, 50, 96, 38, 54]), '#c9a98a', { weave: 'linen', a: '#8a6a4a', b: '#ffffff' }); lay(c, patch(62, 14, 26, 26, 8), '#c9a98a', { sew: null }); button(c, 75, 13, 11, WOOD); });

// ───────── Boards, buttons, small things ─────────

const plate = (color: string, sew: string, o: Look = {}): Draw => (c, w, h) => lay(c, patch(5, 4, w - 11, h - 12, 12), color, { edge: null, sew, k: 2, shadow: 4, ...o });
add('plate', 700, 62, plate('#1d1126', '#fff3dc66')); add('plate_s', 200, 66, plate('#1d1126', '#f2b63c99')); add('bar', 1280, 84, (c) => lay(c, [-10, -10, 1290, -10, 1290, 76, -10, 76], '#1d1126', { edge: BRASS, sew: '#fff3dc55', k: 3 }), 1.4);
const label: Draw = (c, w, h) => { lay(c, patch(5, 4, w - 11, h - 12, 6), '#fdf6ea', { weave: 'linen', a: '#dccbb4', b: '#ffffff', edge: '#c8a878', sew: ROSE, in: 6 }); }; add('label', 150, 196, label); add('card', 560, 220, label, 1.8); add('card_w', 1100, 200, label, 1.6); add('say', 620, 78, label, 1.8);
add('label_on', 162, 208, (c, w, h) => { trace(c, patch(6, 6, w - 12, h - 12, 12)); c.strokeStyle = '#8cffd8'; c.lineWidth = 9; c.stroke(); }); add('label_no', 162, 208, (c, w, h) => { trace(c, patch(6, 6, w - 12, h - 12, 12)); c.strokeStyle = '#ff6a5a'; c.lineWidth = 9; c.stroke(); });
for (const [n, col, hi] of [['btn_main', ROSE, '#f26a90'], ['btn_good', TEAL, '#36b8b0'], ['btn_side', SLATE, '#8d7cb8']] as const) for (const on of [false, true]) add(n + (on ? '_on' : ''), 340, 110, (c, w, h) => { if (on) { trace(c, patch(3, 3, w - 6, h - 8, 24)); c.strokeStyle = '#ffe9a0'; c.lineWidth = 6; c.stroke(); } lay(c, patch(10, 9, w - 20, h - 24, 18), on ? hi : col, { edge: CREAM, sew: CREAM, k: 2, shadow: 6, in: 8 }); for (const x of [30, w - 30]) button(c, x, h / 2 - 3, 9, on ? BRASS : '#fff3dc'); });
add('tile', 220, 170, (c, w, h) => lay(c, patch(6, 5, w - 13, h - 14, 14), '#4d3a72', { edge: CREAM, sew: '#fff3dc99', k: 2 })); add('tile_off', 220, 170, (c, w, h) => { flat(c, patch(6, 5, w - 13, h - 14, 14), '#1d112699'); chalk(c, patch(10, 9, w - 21, h - 22, 12), '#fff3dc55'); }); add('tile_on', 236, 186, (c, w, h) => { trace(c, patch(6, 6, w - 12, h - 12, 18)); c.strokeStyle = '#ffe28a'; c.lineWidth = 8; c.stroke(); });
add('cell', 78, 108, (c, w, h) => { flat(c, patch(3, 3, w - 6, h - 6, 8), '#1d1126aa'); chalk(c, patch(5, 5, w - 10, h - 10, 7), '#fff3dc40'); }); add('cell_got', 78, 108, (c, w, h) => lay(c, patch(3, 3, w - 7, h - 8, 7), '#fdf6ea', { weave: 'linen', a: '#dccbb4', b: '#ffffff', edge: '#c8a878', sew: null, shadow: 3 })); add('cell_on', 90, 120, (c, w, h) => { trace(c, patch(4, 4, w - 8, h - 8, 10)); c.strokeStyle = '#ffe28a'; c.lineWidth = 6; c.stroke(); });
add('spool', 60, 66, (c) => { lay(c, patch(12, 12, 36, 42, 5), ROSE, { weave: 'cord', a: '#9a2448', b: '#ff9fb8', edge: null, sew: null, k: 0.6 }); for (const y of [4, 48]) lay(c, patch(5, y, 50, 13, 5), '#d9964a', { edge: '#7a4a1c', sew: null, ew: 2, shadow: 2 }); bend(c, 3, ROSE, 46, 44, 60, 46, 56, 62); });
add('paper', 170, 230, (c, w, h) => { trace(c, patch(4, 4, w - 8, h - 8, 10)); c.fillStyle = '#fffdf2f2'; c.fill(); stitch(c, patch(10, 10, w - 20, h - 20, 8), '#5a78c8', 3, 10, 7); }); add('paper_no', 170, 230, (c, w, h) => { trace(c, patch(4, 4, w - 8, h - 8, 10)); c.fillStyle = '#3a1828f2'; c.fill(); stitch(c, patch(10, 10, w - 20, h - 20, 8), '#ff8a7a', 3, 10, 7); thread(c, 12, '#ff8a7a', 60, 90, 110, 140); thread(c, 12, '#ff8a7a', 110, 90, 60, 140); });
add('ring', 120, 60, (c) => { c.beginPath(); c.ellipse(60, 30, 50, 22, 0, 0, TAU); c.strokeStyle = '#ffe28a'; c.lineWidth = 7; c.stroke(); }); add('glow', 170, 230, (c, w, h) => { for (let i = 0; i < 7; i++) { trace(c, patch(4 + i * 4, 4 + i * 4, w - 8 - i * 8, h - 8 - i * 8, 40)); c.fillStyle = '#ffe28a14'; c.fill(); } });
add('peg', 60, 80, (c) => { c.beginPath(); c.arc(30, 22, 15, Math.PI, TAU * 1.12); c.strokeStyle = '#8a5210'; c.lineWidth = 11; c.stroke(); c.strokeStyle = BRASS; c.lineWidth = 7; c.stroke(); thread(c, 7, BRASS, 15, 22, 15, 60); button(c, 15, 66, 9, WOOD); }); add('pin', 50, 60, (c) => { thread(c, 4, '#e8eef8', 12, 54, 32, 18); button(c, 34, 14, 11, '#ff5a7a', true); });
add('ripper', 80, 70, (c) => { thread(c, 14, ROSE, 10, 58, 38, 36); thread(c, 4, '#ffb0c4', 12, 53, 34, 35); thread(c, 7, '#e8eef8', 38, 36, 58, 20); thread(c, 6, '#e8eef8', 56, 21, 72, 14); thread(c, 6, '#e8eef8', 56, 21, 62, 4); button(c, 62, 5, 5, '#ff5a7a', true); });
add('pause', 64, 64, (c) => { button(c, 32, 31, 26, TEAL); c.beginPath(); c.arc(32, 31, 17, 0, TAU); c.fillStyle = '#176e6a'; c.fill(); thread(c, 7, CREAM, 25, 23, 25, 39); thread(c, 7, CREAM, 39, 23, 39, 39); }); add('clock', 60, 60, (c) => { button(c, 30, 30, 26, '#e2403c'); flat(c, oval(30, 30, 19), CREAM); thread(c, 4, PLUM, 30, 30, 30, 17); thread(c, 4, PLUM, 30, 30, 40, 34); });
add('hand', 110, 126, (c) => { const f = '#ffe3c6'; lay(c, soft([44, 8, 62, 8, 64, 56, 98, 66, 96, 108, 40, 112, 14, 74, 24, 64, 42, 76]), f, { edge: PLUM, sew: null, ew: 4 }); lay(c, patch(40, 102, 60, 20, 6), ROSE, { weave: 'cord', edge: PLUM, sew: null }); }); add('lock', 60, 70, (c) => { c.beginPath(); c.arc(30, 30, 14, Math.PI, TAU); c.strokeStyle = '#d8cfe6'; c.lineWidth = 8; c.stroke(); lay(c, patch(8, 28, 44, 36, 8), BRASS, { edge: CREAM, sew: null }); button(c, 30, 46, 6, PLUM); });
add('icon_hook', 110, 110, (c) => { c.save(); c.translate(18, 4); c.scale(1.3, 1.3); PICTURES.peg.draw(c, 60, 80); c.restore(); }); add('icon_bench', 110, 110, (c) => { for (const x of [20, 82]) lay(c, patch(x, 58, 12, 44, 3), WOOD, { sew: null, edge: '#5a3018' }); lay(c, patch(8, 42, 96, 22, 8), ROSE, { in: 5 }); lay(c, patch(12, 10, 88, 24, 8), ROSE, { in: 5 }); for (const x of [30, 56, 82]) button(c, x, 22, 5, BRASS); }); add('icon_book', 110, 110, (c) => { lay(c, patch(16, 8, 76, 92, 8), TEAL); lay(c, patch(30, 24, 48, 26, 4), '#fdf6ea', { sew: null, edge: '#c8a878' }); thread(c, 6, ROSE, 80, 6, 80, 106); for (const y of [64, 78]) thread(c, 4, '#fff3dc99', 32, y, 70, y); });
add('snip', 30, 30, (c) => { thread(c, 5, ROSE, 6, 24, 14, 8, 24, 22); }); add('tuft0', 26, 26, (c) => lay(c, oval(13, 12, 9), '#ffffff', { edge: null, sew: null, shadow: 0 })); add('arrow', 60, 70, (c) => { lay(c, soft([44, 6, 44, 60, 10, 33], 1), BRASS, { edge: CREAM, sew: null }); }); add('window', 1240, 560, (c) => { lay(c, patch(4, 4, 1230, 548, 24), WOOD, { edge: '#5a3018', sew: null, k: 3 }); const g = c.createLinearGradient(0, 30, 0, 520); g.addColorStop(0, '#2b3f78'); g.addColorStop(1, '#8a5a8c'); trace(c, patch(34, 34, 1170, 488, 12)); c.fillStyle = g; c.fill(); for (let i = 0; i < 7; i++) lay(c, patch(60 + i * 170, 190 + (i * 53) % 90, 130, 300, 4), '#2a2350', { edge: null, sew: null, shadow: 0 }); for (let i = 0; i < 26; i++) { c.fillStyle = '#ffdc8a'; c.fillRect(80 + (i * 137) % 1100, 230 + ((i * 71) % 180), 16, 22); } c.fillStyle = '#c9b8e0'; c.fillRect(34, 440, 1170, 82); lay(c, patch(120, 460, 1000, 74, 14), ROSE, { sew: CREAM, in: 10 }); }, 1.4);

/** The cover: a push, and a cape that was not there before. */
function cover(c: Pen, w: number, h: number): void {
  room(0)(c, w, h); c.save(); c.translate(0, 40); PICTURES.rail.draw(c, 1280, 40); c.restore(); const at = (d: () => void, x: number, y: number, k: number, a = 0): void => { c.save(); c.translate(x, y); c.rotate(a); c.scale(k, k); d(); c.restore(); };
  at(() => coat(c, 1, 2, 4), -40, 48, 1.7); at(() => coat(c, 0, 3, 8), 1090, 48, 1.7); at(() => coat(c, 2, 0, 1), 190, 44, 2.3, -0.06); at(() => coat(c, 0, 1, 2), 760, 44, 2.3, 0.06); at(() => PICTURES.paper.draw(c, 170, 230), 498, 92, 1.68); at(() => coat(c, 2, 1, 3, false), 520, 96, 1.6);
  at(() => body(c, FOLK.boss, true), 60, 440, 1.6); at(() => headOf(c, FOLK.boss, '_glad'), 58, 312, 1.7); at(() => body(c, FOLK.g2), 990, 450, 1.6); at(() => headOf(c, FOLK.g2, '_glad'), 990, 324, 1.7);
}
add('cover', 1280, 720, cover, 1); export { cover };
export const has = (name: string): boolean => name in PICTURES;

/** The pixels of a picture, before it goes to the engine. */
export function draw(name: string, p: Picture): { width: number; height: number; data: Uint8ClampedArray } { const k = p.scale ?? 2, e = document.createElement('canvas'), w = Math.ceil(p.w * k), h = Math.ceil(p.h * k); e.width = w; e.height = h; const c = e.getContext('2d', { willReadFrequently: true }); c.scale(w / p.w, h / p.h); p.draw(c, p.w, p.h); return { width: w, height: h, data: c.getImageData(0, 0, w, h).data }; }
const made = new Set<string>();
/** Makes sure these pictures exist. Files come from assets.images, the rest is drawn once and kept. */
export function ready(ctx: Ctx, names: string[]): void { for (const n of names) { if (FILES[n] || made.has(n)) continue; const p = PICTURES[n] ?? coatPicture(n); if (!p) continue; made.add(n); paint(ctx).write(n, draw(n, p), { width: p.w, height: p.h }); } }
// Some coats for the contact sheet.
for (const n of ['c000', 'c111', 'c222', 'c334', 'c039', 'c10e', 'c217', 'c31a', 'c--0', 'c--7', 'q2-3']) PICTURES[n] = coatPicture(n)!;
