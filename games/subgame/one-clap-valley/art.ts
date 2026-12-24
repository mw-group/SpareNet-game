// Every picture of the game has a name here. A picture file of that name in assets/img wins (list it in files.ts with
// `node pictures.mjs`); without one the picture is drawn: pencil and watercolour in an old notebook.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { Face } from '../../../engine/api/skin';
import { Brush, blob, box, cloud, curve, dice, move, noise, oval, type Pt } from './brush';
import { FILES } from './files';

export const PAL = { paper: '#f4ebd8', ink: '#544840', dim: '#8d7f70', green: '#93ab6a', deep: '#5d7f58', blue: '#8bb5c6', clay: '#b7573a', brass: '#d6a03a', stone: '#a39f94', cream: '#fdf7e9' };
type Draw = (b: Brush) => void;
interface Item { w: number; h: number; scale?: number; draw: Draw }
const line = (b: Brush, p: readonly Pt[], w = 2, a = 0.85, seed = 1, color = PAL.ink): void => { b.pencil(p, w, color, a, seed); };
const outline = (b: Brush, p: readonly Pt[], w = 2, seed = 1): void => line(b, [...p, p[0], p[1]], w, 0.85, seed);
const shade = (b: Brush, x: number, y: number, rx: number, ry: number, a = 0.22): void => { b.lay(b.soft(b.shape(oval(x, y, rx, ry)), 4), '#4a4038', a); };
const hatch = (b: Brush, m: ReturnType<Brush['shape']>, x: number, y: number, w: number, h: number, n: number, color = PAL.ink, a = 0.35): void => {
  for (let i = 0; i < n; i++) { const u = x + (w * i) / n; b.lay(b.meet(b.line([[u, y], [u + h * 0.5, y + h]], 1.5), m), color, a, { grain: 0.5 }); }
};

function rock(b: Brush, p: readonly Pt[], color: string, seed: number): void {
  const m = b.shape(p);
  b.wash(m, color, 1, { seed, rim: 5 });
  b.lay(b.meet(m, b.soft(b.shape(move(p, -5, 8, 0.72)), 5)), '#ffffff', 0.38);
  b.lay(b.cut(m, b.soft(b.shape(move(p, -2, 6, 0.96)), 4)), '#4c443e', 0.3);
  outline(b, p, 2.2, seed);
}
/** A guest: a cloak like a bell, a face, a hat and something in the hand. */
interface Who { cloak: string; trim: string; hat: string; kind: 'straw' | 'cap' | 'scarf' | 'bun' | 'hood' | 'band' | 'flower' | 'helmet' | 'none'; thing: string; h?: number; w?: number; beard?: string; hair?: string; asleep?: boolean; back?: string }
const WHO: Record<string, Who> = {
  hob: { cloak: '#c9b58d', trim: '#7d8f5a', hat: '#d9b65c', kind: 'straw', thing: 'crook' }, steps: { cloak: '#a887a0', trim: '#e6d3b0', hat: '#d8d2c8', kind: 'bun', thing: 'stick', h: 0.84, hair: '#d8d2c8' }, grinder: { cloak: '#7c8f9c', trim: '#c98a4b', hat: '#54646f', kind: 'cap', thing: 'knife', w: 1.12, beard: '#6b5a4c' },
  ferry: { cloak: '#5f8791', trim: '#e2d3a8', hat: '#c9a45a', kind: 'straw', thing: 'pole' }, tofu: { cloak: '#efe6d2', trim: '#5d7f9a', hat: '#5d7f9a', kind: 'band', thing: 'box' }, pupil: { cloak: '#5a759c', trim: '#f0e4c2', hat: '#d9b24a', kind: 'cap', thing: 'bag', h: 0.72 },
  bride: { cloak: '#c25244', trim: '#f0cf7c', hat: '#f3ead6', kind: 'flower', thing: 'fan' }, limp: { cloak: '#8c7a5b', trim: '#c7b48a', hat: '#7a684c', kind: 'cap', thing: 'stick', beard: '#cfc6b8' }, twins: { cloak: '#d98c6a', trim: '#6f9a86', hat: '#4d3f38', kind: 'bun', thing: 'twin', h: 0.72 },
  rain: { cloak: '#b7a25c', trim: '#7c6f3c', hat: '#c4a75a', kind: 'straw', thing: 'drops', w: 1.1 }, watch: { cloak: '#4f5b74', trim: '#c9a24a', hat: '#39435a', kind: 'cap', thing: 'lantern', beard: '#bfb8ad' }, doctor: { cloak: '#8aa389', trim: '#f2ead2', hat: '#56685a', kind: 'cap', thing: 'gourd', beard: '#e3ddd0', h: 0.95 },
  pond: { cloak: '#6d9384', trim: '#cfd9a2', hat: '#8aa24e', kind: 'straw', thing: 'leaf' }, boat: { cloak: '#c6623f', trim: '#f2d98c', hat: '#c6623f', kind: 'band', thing: 'oar', w: 1.1 }, smith: { cloak: '#75543f', trim: '#c9b08a', hat: '#a63f2e', kind: 'band', thing: 'hammer', w: 1.25, beard: '#54423a' },
  frogs: { cloak: '#7fae72', trim: '#f0e6b8', hat: '#7fae72', kind: 'hood', thing: 'frog', h: 0.7 }, night: { cloak: '#5b5570', trim: '#b9a26a', hat: '#8d8a86', kind: 'helmet', thing: 'keys' }, sheep: { cloak: '#eee7d6', trim: '#b9c6cf', hat: '#9fb2c0', kind: 'hood', thing: 'pillow', asleep: true },
  dancer: { cloak: '#d18aa0', trim: '#f4dca0', hat: '#4a3b3c', kind: 'flower', thing: 'ribbon', w: 0.92 }, teller: { cloak: '#7a4a4a', trim: '#e0c078', hat: '#4a3c3a', kind: 'cap', thing: 'scroll', beard: '#f0ebe0' }, passer: { cloak: '#9b9a72', trim: '#dfd2a4', hat: '#7c5b46', kind: 'scarf', thing: 'pack' }, friend: { cloak: '#7fa0b8', trim: '#f2e3b4', hat: '#c4634a', kind: 'cap', thing: 'letter' },
};
function person(b: Brush, o: Who, seed: number): void {
  const h = o.h ?? 1, w = o.w ?? 1, top = -78 + 96 * h, y = -78, bw = 40 * w, skin = '#efcba4';
  shade(b, 2, y + 1, bw + 10, 9, 0.3);
  if (o.thing === 'pack') { const p = blob([[-46, y + 50], [-40, y + 92], [-10, y + 96], [-6, y + 40]]); b.wash(b.shape(p), '#b08b5a', 1, { seed }); outline(b, p, 2, seed); }
  if (o.thing === 'pole' || o.thing === 'oar' || o.thing === 'crook') { const x = bw + 9; b.lay(b.line([[x, y + 4], [x - 4, top + 52]], 5), '#a07a4e'); line(b, [[x + 3, y + 4], [x - 1, top + 52]], 1.6); if (o.thing === 'crook') { const c = curve([[x - 4, top + 50], [x - 5, top + 66], [x + 6, top + 72], [x + 14, top + 62], [x + 11, top + 54]]); b.lay(b.line(c, 5), '#a07a4e'); line(b, c, 1.6); } if (o.thing === 'oar') { const p = blob([[x - 14, y + 2], [x + 14, y + 2], [x + 10, y + 46], [x - 10, y + 46]]); b.wash(b.shape(p), '#c89b62', 1, { seed }); outline(b, p, 2, seed); } }
  if (o.thing === 'twin') { b.lay(b.soft(b.shape(oval(30, y + 2, 26, 7)), 3), '#4a4038', 0.2); }
  const bodies = o.thing === 'twin' ? [-20, 22] : [0];
  bodies.forEach((dx, k) => {
    const cw = o.thing === 'twin' ? bw * 0.62 : bw, cloak = blob([[dx - cw, y + 4], [dx - cw * 0.92, y + 24 * h], [dx - cw * 0.5, top - 16], [dx, top - 6], [dx + cw * 0.5, top - 16], [dx + cw * 0.92, y + 24 * h], [dx + cw, y + 4], [dx + cw * 0.4, y - 2], [dx - cw * 0.4, y - 2]]), m = b.shape(cloak);
    b.wash(m, k ? o.trim : o.cloak, 1, { seed: seed + k, rim: 6 });
    b.lay(b.meet(m, b.soft(b.shape(blob([[dx + cw * 0.2, y], [dx + cw * 0.3, top - 20], [dx + cw * 1.4, top], [dx + cw * 1.4, y]])), 6)), '#4a3c3a', 0.2);
    hatch(b, m, dx + cw * 0.15, y, cw * 0.7, 60 * h, 6, PAL.ink, 0.22);
    const hem = b.meet(m, b.shape(box(dx, y + 5, cw * 2.4, 13)));
    b.wash(hem, k ? o.cloak : o.trim, 0.95, { seed, rim: 2 });
    line(b, curve([[dx, top - 14], [dx - 3, y + 40 * h], [dx + 2, y + 10]]), 1.7, 0.7, seed);
    outline(b, cloak, 2.2, seed + k);
    const fx = dx, fy = top + 4, r = o.thing === 'twin' ? 16 : 19, face = oval(fx, fy, r, r * 1.05), hair = o.hair ?? '#4d3f38';
    if (o.kind === 'bun' || o.kind === 'flower') { b.wash(b.shape(oval(fx, fy + 6, r + 4, r + 2)), hair, 1, { seed }); b.wash(b.shape(oval(fx + (k ? -1 : 1) * 3, fy + r + 7, 9, 8)), hair, 1, { seed }); outline(b, oval(fx + (k ? -1 : 1) * 3, fy + r + 7, 9, 8), 1.8, seed); }
    b.lay(b.shape(face), skin); b.wash(b.shape(face), skin, 1, { seed, rim: 4, spots: 0.15 });
    b.lay(b.soft(b.shape(oval(fx - r * 0.55, fy - 4, 4.5, 3.4)), 2), '#e08a70', 0.55); b.lay(b.soft(b.shape(oval(fx + r * 0.55, fy - 4, 4.5, 3.4)), 2), '#e08a70', 0.55);
    if (o.kind === 'bun' || o.kind === 'flower' || o.kind === 'band' || o.kind === 'scarf') { const f = blob([[fx - r, fy + 3], [fx - r * 0.7, fy + r * 0.95], [fx + r * 0.7, fy + r * 0.95], [fx + r, fy + 3], [fx + r * 0.3, fy + r * 0.45], [fx - r * 0.4, fy + r * 0.4]]); b.wash(b.meet(b.shape(f), b.shape(oval(fx, fy, r + 1, r * 1.1))), hair, 1, { seed }); }
    outline(b, face, 2, seed + 2);
    if (o.beard) { const d = blob([[fx - r * 0.8, fy - 5], [fx, fy - 3], [fx + r * 0.8, fy - 5], [fx + r * 0.45, fy - r - 6], [fx, fy - r - 13], [fx - r * 0.45, fy - r - 6]]); b.wash(b.shape(d), o.beard, 1, { seed }); outline(b, d, 1.7, seed); }
    // Eyes and mouth: small, friendly.
    for (const s of [-1, 1]) { if (o.asleep || o.kind === 'bun' && o.hair) line(b, curve([[fx + s * 7 - 3.5, fy + 2], [fx + s * 7, fy + (o.asleep ? -0.5 : 4)], [fx + s * 7 + 3.5, fy + 2]]), 2.2, 1, seed); else b.lay(b.shape(oval(fx + s * 7, fy + 2, 2, 2.7)), '#3d332d'); }
    if (!o.beard) line(b, curve([[fx - 3.5, fy - 7], [fx, fy - 9], [fx + 3.5, fy - 7]]), 1.8, 0.95, seed); else line(b, curve([[fx - 4, fy - 5], [fx, fy - 7], [fx + 4, fy - 5]]), 1.8, 0.95, seed);
    const hy = fy + r * 0.55;
    if (o.kind === 'straw') { const brim = blob([[fx - 38, hy], [fx - 14, hy + 5], [fx, hy + 28], [fx + 14, hy + 5], [fx + 38, hy], [fx, hy - 6]]), mm = b.shape(brim); b.wash(mm, o.hat, 1, { seed }); for (let i = -4; i <= 4; i++) line(b, [[fx + i * 2, hy + 22], [fx + i * 8, hy]], 1.2, 0.5, seed + i); outline(b, brim, 2.2, seed); }
    if (o.kind === 'cap') { const c = blob([[fx - r - 2, hy], [fx - r * 0.8, hy + 16], [fx, hy + 21], [fx + r * 0.8, hy + 16], [fx + r + 2, hy], [fx, hy - 3]]); b.wash(b.shape(c), o.hat, 1, { seed }); outline(b, c, 2.2, seed); line(b, curve([[fx - r, hy + 5], [fx, hy + 2], [fx + r, hy + 5]]), 1.6, 0.7, seed); if (o.thing === 'bag') { const v = blob([[fx + 6, hy + 2], [fx + 30, hy - 2], [fx + 26, hy - 6], [fx + 6, hy - 4]]); b.wash(b.shape(v), o.hat, 1, { seed }); outline(b, v, 1.8, seed); } }
    if (o.kind === 'hood') { const c = b.cut(b.shape(oval(fx, fy + 3, r + 10, r + 10)), b.shape(oval(fx, fy - 1, r - 1, r - 1))); b.wash(c, o.hat, 1, { seed }); outline(b, oval(fx, fy + 3, r + 10, r + 10), 2.2, seed); if (o.thing === 'frog') for (const s of [-1, 1]) { b.wash(b.shape(oval(fx + s * 14, fy + r + 11, 7, 7)), o.hat, 1, { seed }); outline(b, oval(fx + s * 14, fy + r + 11, 7, 7), 2, seed); b.lay(b.shape(oval(fx + s * 14, fy + r + 12, 2.4, 2.8)), '#3d332d'); } }
    if (o.kind === 'band') { const c = b.shape(blob([[fx - r - 1, hy - 1], [fx, hy + 5], [fx + r + 1, hy - 1], [fx + r, hy + 6], [fx, hy + 12], [fx - r, hy + 6]])); b.wash(c, o.hat, 1, { seed }); line(b, curve([[fx - r - 1, hy - 1], [fx, hy + 5], [fx + r + 1, hy - 1]]), 1.7, 0.8, seed); line(b, curve([[fx - r, hy + 6], [fx, hy + 12], [fx + r, hy + 6]]), 1.7, 0.8, seed); const t = blob([[fx + r, hy + 3], [fx + r + 14, hy + 9], [fx + r + 11, hy], [fx + r + 15, hy - 8]]); b.wash(b.shape(t), o.hat, 1, { seed }); outline(b, t, 1.7, seed); }
    if (o.kind === 'scarf') { const c = blob([[fx - 24, fy - r + 2], [fx, fy - r - 8], [fx + 24, fy - r + 2], [fx + 22, fy - r - 10], [fx, fy - r - 18], [fx - 22, fy - r - 10]]); b.wash(b.shape(c), '#c4634a', 1, { seed }); outline(b, c, 2, seed); }
    if (o.kind === 'helmet') { const c = blob([[fx - r - 5, hy - 2], [fx - r * 0.6, hy + 17], [fx, hy + 24], [fx + r * 0.6, hy + 17], [fx + r + 5, hy - 2], [fx, hy + 2]]); b.wash(b.shape(c), o.hat, 1, { seed }); outline(b, c, 2.2, seed); b.lay(b.shape(oval(fx, hy + 27, 4, 5)), '#c4503c'); }
    if (o.kind === 'flower') for (let i = 0; i < 5; i++) { const a = (i / 5) * 6.28; b.wash(b.shape(oval(fx - 15 + Math.cos(a) * 6, hy + 12 + Math.sin(a) * 6, 5, 5)), i % 2 ? '#e7b8b4' : '#f6e6d8', 1, { seed, rim: 2 }); }
  });
  // What the hand holds.
  const hx = bw * 0.72, hy = top - 44;
  const hand = (x: number, yy: number): void => { b.wash(b.shape(oval(x, yy, 6, 6)), skin, 1, { seed }); outline(b, oval(x, yy, 6, 6), 1.8, seed); };
  const fill = (p: Pt[], c: string): void => { b.wash(b.shape(p), c, 1, { seed, rim: 3 }); outline(b, p, 2, seed); };
  switch (o.thing) {
    case 'crook': case 'pole': case 'oar': hand(bw + 3, hy); break;
    case 'stick': b.lay(b.line([[hx + 8, hy + 6], [hx + 14, y + 2]], 4.5), '#8a6a48'); line(b, [[hx + 10, hy + 6], [hx + 16, y + 2]], 1.5); hand(hx + 7, hy + 8); break;
    case 'knife': fill([[hx + 4, hy + 4], [hx + 12, hy + 2], [hx + 16, hy + 40], [hx + 6, hy + 34]] as Pt[], '#c9d3d6'); fill(box(hx + 8, hy - 4, 8, 16, 3), '#7a553a'); hand(hx + 8, hy - 2); break;
    case 'box': fill(box(4, y + 34, 58, 26, 3), '#c89b62'); fill(box(4, y + 50, 50, 10, 2), '#fbf7ec'); hand(-24, y + 40); hand(33, y + 40); break;
    case 'bag': fill(box(-24, y + 34, 26, 24, 5), '#a8553d'); line(b, [[-14, y + 46], [14, top - 16]], 2.6); break;
    case 'fan': fill([[hx, hy], [hx - 16, hy + 26], [hx + 4, hy + 34], [hx + 24, hy + 24]] as Pt[], '#f0cf7c'); hand(hx, hy); break;
    case 'drops': for (const [x, yy] of [[-46, 30], [44, 44], [52, 6]] as Pt[]) fill(blob([[x - 4, yy], [x, yy + 10], [x + 4, yy], [x, yy - 5]]), '#9cc4d4'); break;
    case 'lantern': line(b, [[hx + 4, hy + 6], [hx + 20, hy + 14], [hx + 22, hy + 2]], 2); b.lay(b.soft(b.shape(oval(hx + 22, hy - 14, 24, 24)), 10), '#ffd873', 0.55); fill(oval(hx + 22, hy - 13, 13, 16), '#f2b64c'); hand(hx + 4, hy + 5); break;
    case 'gourd': fill(oval(hx + 8, hy - 10, 11, 12), '#c98f4a'); fill(oval(hx + 8, hy + 7, 7, 8), '#c98f4a'); break;
    case 'leaf': fill(blob([[hx - 4, hy - 2], [hx + 20, hy + 26], [hx + 40, hy + 10], [hx + 22, hy - 10]]), '#7fa35a'); line(b, [[hx - 4, hy - 2], [hx + 32, hy + 14]], 1.5); hand(hx, hy - 2); break;
    case 'hammer': b.lay(b.line([[hx + 6, hy - 12], [hx + 22, hy + 28]], 5.5), '#8a6a48'); fill(move(box(0, 0, 34, 16, 3), hx + 24, hy + 32, 1, -0.35), '#7f8284'); hand(hx + 8, hy - 4); break;
    case 'frog': b.lay(b.soft(b.shape(oval(0, y + 26, 15, 6)), 3), '#3d332d', 0.3); fill(oval(0, y + 32, 15, 11), '#8cc06a'); for (const s of [-1, 1]) { fill(oval(s * 7, y + 43, 4.5, 4.5), '#8cc06a'); b.lay(b.shape(oval(s * 7, y + 43, 1.7, 1.9)), '#3d332d'); } hand(-16, y + 26); hand(16, y + 26); break;
    case 'keys': line(b, oval(hx + 6, hy - 6, 9, 9), 2.6); for (const s of [0, 7, -7]) fill(box(hx + 6 + s, hy - 24, 4, 18, 1), '#d6a03a'); break;
    case 'pillow': fill(blob([[-28, y + 20], [-24, y + 46], [24, y + 48], [28, y + 20], [0, y + 14]]), '#cfe0e6'); break;
    case 'ribbon': { const c = curve([[hx, hy + 4], [hx + 20, hy + 30], [hx + 34, hy + 8], [hx + 18, hy - 14], [hx + 32, hy - 34]]); b.lay(b.line(c, (t) => 7 - 4 * t), '#f0cf7c'); line(b, c, 1.5, 0.8, seed); hand(hx, hy + 2); break; }
    case 'scroll': fill(box(2, y + 40, 50, 30, 2), '#f7ecd0'); for (let i = 0; i < 4; i++) line(b, [[-16 + i * 11, y + 50], [-16 + i * 11, y + 30]], 1.4, 0.6, i + 2); hand(-26, y + 38); hand(30, y + 38); break;
    case 'letter': fill(box(hx + 4, hy, 30, 22, 2), '#fdf7e9'); line(b, [[hx - 10, hy + 10], [hx + 4, hy - 1], [hx + 18, hy + 10]], 1.7); hand(hx - 8, hy - 6); break;
  }
}

/** The field of squares; the first guests get a smaller piece of it with larger squares. */
function backdrop(b: Brush, cols = 9, rows = 12, side = 75): void {
  const r = dice(9);
  b.lay(b.all(), (x, y) => { const n = cloud(x, y, 90, 2), f = noise(x * 3, y, 7, 5), k = 0.965 + n * 0.05 + f * 0.018; return [244 * k, 235 * k, 216 * k, 1]; });
  // Sky and hills behind the guests.
  b.lay(b.shape(box(0, 566, 720, 170)), (_, y) => [150, 190, 202, 0.42 * Math.max(0, Math.min(1, (y - 470) / 90))]);
  const hill = (base: number, high: number, size: number, color: string, seed: number, a: number): void => {
    const top: Pt[] = []; for (let x = -380; x <= 380; x += 14) top.push([x, base + cloud(x, seed * 50, size, seed) * high]);
    b.wash(b.shape([...top, [380, 430], [-380, 430]]), { from: color, to: color + '00', a: [0, base + high * 0.4], b: [0, 468] }, a, { seed, rim: 8 }); line(b, top, 2, 0.55, seed);
  };
  hill(512, 118, 210, '#a7bfae', 3, 0.75); hill(486, 96, 150, '#93ab6a', 6, 0.8);
  // The meadow with the grid.
  const field = blob([[-352, 492], [-180, 484], [60, 490], [352, 484], [356, 200], [350, -150], [354, -424], [100, -432], [-200, -426], [-356, -430], [-350, -100], [-356, 240]]);
  b.wash(b.shape(field), { from: '#c3cf98', to: '#a9bd80', a: [0, 480], b: [0, -430] }, 0.86, { seed: 4, spots: 0.5, rim: 16 });
  for (let i = 0; i < 46; i++) { const x = (r() - 0.5) * 690, y = -420 + r() * 890, s = 4 + r() * 5; for (const k of [-1, 0, 1]) line(b, [[x + k * 3, y], [x + k * 5.5, y + s]], 1.5, 0.35, i + k, PAL.deep); }
  // Corners of the squares: small pencil crosses, a faint line between them.
  const x0 = (-cols * side) / 2, y0 = 28 + (rows * side) / 2;
  for (let c = 0; c <= cols; c++) b.lay(b.line([[x0 + c * side, y0], [x0 + c * side, y0 - rows * side]], 1.3), '#6a7a4c', 0.2, { grain: 0.6 });
  for (let k = 0; k <= rows; k++) b.lay(b.line([[x0, y0 - k * side], [-x0, y0 - k * side]], 1.3), '#6a7a4c', 0.2, { grain: 0.6 });
  for (let c = 0; c <= cols; c++) for (let k = 0; k <= rows; k++) { const x = x0 + c * side, y = y0 - k * side; line(b, [[x - 5, y], [x + 5, y]], 1.6, 0.5, c + k); line(b, [[x, y - 5], [x, y + 5]], 1.6, 0.5, c + k + 3); }
  // The kraft paper at the foot, torn along its upper edge.
  const torn: Pt[] = []; for (let x = -370; x <= 370; x += 6) torn.push([x, -436 + (noise(x, 0, 22, 8) - 0.5) * 9 + (noise(x, 0, 5, 9) - 0.5) * 4]);
  const page = b.shape([...torn, [370, -650], [-370, -650]]);
  b.lay(b.soft(page, 6, 0, 5), '#4a4038', 0.3);
  b.lay(page, (x, y) => { const k = 0.95 + cloud(x, y, 60, 12) * 0.08 + noise(x * 2, y * 5, 6, 3) * 0.03; return [226 * k, 208 * k, 172 * k, 1]; });
  b.lay(b.line(torn, 3), '#fbf3e0', 0.8);
}
function titlePage(b: Brush): void {
  b.lay(b.all(), (x, y) => { const k = 0.96 + cloud(x, y, 90, 2) * 0.06; return [246 * k, 237 * k, 219 * k, 1]; });
  b.lay(b.all(), (_, y) => [146, 188, 202, 0.5 * Math.max(0, Math.min(1, (y - 60) / 560))]);
  const hill = (pts: Pt[], from: string, to: string, seed: number): void => { const c = curve(pts); b.wash(b.shape([...c, [420, -660], [-420, -660]]), { from, to, a: [0, pts[2][1]], b: [0, pts[2][1] - 420] }, 0.95, { seed, rim: 12, spots: 0.45 }); line(b, c, 2.6, 0.6, seed); };
  b.wash(b.shape(oval(178, 402, 62, 62)), '#f3d9a0', 0.8, { rim: 10, seed: 3 });
  hill([[-420, 170], [-240, 300], [-60, 210], [120, 330], [420, 150]], '#b9cdc4', '#c9d6bf', 3);
  hill([[-420, 120], [-250, 60], [-90, 130], [140, 40], [420, 190]], '#a4bba0', '#bccd9c', 5);
  hill([[-420, -60], [-260, 40], [0, -70], [230, 60], [420, -20]], '#93ab6a', '#c0cf96', 7);
  hill([[-420, -290], [-200, -210], [30, -330], [240, -230], [420, -300]], '#86a266', '#a5bb7e', 9);
  // A path running down to the stone.
  const path = blob([[-10, -92], [22, -96], [60, -170], [10, -250], [70, -360], [150, -520], [260, -660], [-120, -660], [-30, -480], [-60, -340], [-50, -230], [10, -160]]);
  b.wash(b.shape(path), '#eadbb8', 0.85, { seed: 2, rim: 8 });
  const r = dice(4);
  for (let i = 0; i < 16; i++) { const x = (r() - 0.5) * 660, y = -30 - r() * 560; if (Math.abs(x) < 170) continue; const s = 16 + r() * 26; b.wash(b.shape(blob([[x - s * 0.5, y], [x - s * 0.6, y + s * 0.8], [x, y + s * 1.5], [x + s * 0.6, y + s * 0.8], [x + s * 0.5, y]])), r() < 0.5 ? '#6f9160' : '#87a35c', 0.9, { seed: i }); line(b, [[x, y - s * 0.4], [x, y + s * 0.8]], 2.2, 0.7, i); }
  for (let i = 0; i < 70; i++) { const x = (r() - 0.5) * 700, y = -630 + r() * 560; for (const k of [-1, 0, 1]) line(b, [[x + k * 3, y], [x + k * 6, y + 9]], 1.6, 0.4, i + k, PAL.deep); }
}

const slant = (b: Brush, color: string): void => { shade(b, 0, -8, 34, 20); rock(b, blob([[-28, -27], [-16, -29], [28, 15], [28, 27], [15, 29], [-29, -15]]), color, 5); line(b, [[-16, -10], [12, 18]], 2, 0.5, 4); };
const icon = (f: Draw): Item => ({ w: 60, h: 60, draw: f });
const ITEMS: Record<string, Item> = {
  valley: { w: 720, h: 1280, scale: 1, draw: (b) => backdrop(b) },
  'valley-7x8': { w: 720, h: 1280, scale: 1, draw: (b) => backdrop(b, 7, 8, 96) },
  'valley-7x9': { w: 720, h: 1280, scale: 1, draw: (b) => backdrop(b, 7, 9, 96) },
  opening: { w: 720, h: 1280, scale: 1, draw: titlePage },
  brook: { w: 740, h: 84, scale: 1.5, draw: (b) => { const p = shape(740, 62); b.wash(b.shape(p), '#86b4c8', 0.8, { rim: 10, seed: 3 }); for (let i = 0; i < 16; i++) { const x = -350 + i * 46, y = ((i * 37) % 30) - 15; line(b, curve([[x, y], [x + 12, y + 4], [x + 26, y]]), 1.8, 0.45, i, '#4c7a92'); } line(b, p.slice(0, p.length / 2), 2, 0.5, 2); line(b, p.slice(p.length / 2), 2, 0.5, 5); } },
  surf: { w: 720, h: 940, scale: 1, draw: (b) => { const m = b.cut(b.shape(box(0, 0, 720, 940)), b.shape(shaky2(box(0, 0, 684, 908, 18)))); b.wash(m, '#7fb0c6', 0.9, { rim: 5, seed: 7 }); outline(b, shaky2(box(0, 0, 680, 904, 18)), 2.4, 3); } },
  jar: { w: 72, h: 72, draw: (b) => { shade(b, 2, -24, 25, 9); const p = blob([[-13, 22], [-12, 14], [-26, 2], [-24, -18], [-12, -28], [12, -28], [24, -18], [26, 2], [12, 14], [13, 22]]), m = b.shape(p); b.wash(m, PAL.clay, 1, { seed: 2 }); b.lay(b.meet(m, b.soft(b.shape(oval(-11, 0, 6, 13)), 3)), '#ffffff', 0.45); b.lay(b.meet(m, b.soft(b.shape(oval(22, -12, 12, 22)), 5)), '#5a2418', 0.35); b.lay(b.meet(m, b.line(curve([[-28, -4], [0, -9], [28, -4]]), 4)), '#f1ddb6', 0.85); outline(b, p, 2.3, 2); const rim = oval(0, 22, 15, 5); b.wash(b.shape(rim), '#7a3524', 1, { seed: 3 }); outline(b, rim, 2.1, 3); } },
  bamboo: { w: 72, h: 72, draw: (b) => { shade(b, 2, -28, 19, 7); const p = box(0, -2, 27, 54, 7), m = b.shape(p); b.wash(m, '#8fae5c', 1, { seed: 4 }); b.lay(b.meet(m, b.soft(b.shape(box(-6, 0, 5, 50)), 2)), '#ffffff', 0.45); b.lay(b.meet(m, b.soft(b.shape(box(13, -2, 8, 60)), 3)), '#3f5a2c', 0.4); for (const y of [-16, 6]) { b.lay(b.line([[-15, y], [15, y]], 5), '#6f8f42', 0.9); line(b, [[-14, y + 2], [14, y + 2]], 1.8, 0.8, y); } outline(b, p, 2.3, 3); const rim = oval(0, 24, 13.5, 5); b.wash(b.shape(rim), '#e9deb2', 1); outline(b, rim, 2, 3); b.lay(b.shape(oval(0, 24, 8, 2.6)), '#5d6b3a', 0.9); const leaf = blob([[14, 8], [24, 22], [33, 24], [26, 12]]); b.wash(b.shape(leaf), '#6f9a54', 1); outline(b, leaf, 1.7, 5); } },
  bell: { w: 72, h: 72, draw: (b) => { shade(b, 2, -28, 24, 8); line(b, curve([[-24, -28], [-22, 18], [0, 29], [22, 18], [24, -28]]), 5, 0.95, 2, '#7b5b3e'); const p = blob([[-17, -16], [-13, -4], [-10, 10], [0, 17], [10, 10], [13, -4], [17, -16], [0, -20]]), m = b.shape(p); b.wash(m, PAL.brass, 1, { seed: 3 }); b.lay(b.meet(m, b.soft(b.shape(oval(-6, 0, 3.5, 11)), 2)), '#fff6d2', 0.8); outline(b, p, 2.2, 4); line(b, curve([[-17, -13], [0, -17], [17, -13]]), 1.8, 0.8, 3); b.lay(b.shape(oval(0, -22, 4.5, 4.5)), '#7a5418'); line(b, [[0, 17], [0, 27]], 2.4, 0.9, 2); } },
  back: { w: 72, h: 72, draw: (b) => { shade(b, 2, -20, 32, 14); rock(b, blob([[-30, -18], [-31, 8], [-16, 25], [10, 27], [30, 14], [31, -12], [14, -27], [-14, -27]]), '#a9a59b', 7); const u = curve([[-13, -9], [5, -9], [14, 1], [5, 11], [-9, 11]]); b.lay(b.line(u, 5.5), '#5b534c', 0.85); b.lay(b.shape([[-6, 20], [-19, 11], [-6, 2]] as Pt[]), '#5b534c', 0.9); } },
  slant: { w: 72, h: 72, draw: (b) => slant(b, '#b9b0a0') },
  oldslant: { w: 72, h: 72, draw: (b) => { slant(b, '#8f978a'); for (const [x, y, s] of [[-18, -20, 8], [4, 4, 9], [24, 22, 7]] as [number, number, number][]) b.wash(b.shape(blob([[x - s, y], [x, y + s * 0.8], [x + s, y], [x, y - s * 0.8]])), '#7c9a56', 0.95, { rim: 2 }); } },
  fork: { w: 72, h: 72, draw: (b) => { shade(b, 2, -18, 32, 14); rock(b, blob([[-26, -26], [-32, 2], [-18, 28], [14, 30], [32, 8], [26, -22], [2, -31]]), '#b6a38c', 11); b.lay(b.line([[-0, -20], [0, 20]], 5), '#5b4a3e', 0.85); b.lay(b.line([[0, 0], [18, 0]], 5), '#5b4a3e', 0.85); b.lay(b.shape([[-8, 13], [0, 25], [8, 13]] as Pt[]), '#5b4a3e', 0.9); b.lay(b.shape([[13, 8], [25, 0], [13, -8]] as Pt[]), '#5b4a3e', 0.9); } },
  puddle: { w: 72, h: 72, draw: (b) => { const p = blob([[-31, -4], [-20, 18], [4, 22], [28, 14], [32, -8], [12, -22], [-16, -20]]); b.wash(b.shape(p), '#7fb2c9', 1, { seed: 5, rim: 5 }); b.lay(b.soft(b.shape(oval(-8, 8, 14, 5, 0.2)), 3), '#ffffff', 0.6); outline(b, p, 2.1, 4); for (const k of [0.62, 0.3]) line(b, move(oval(6, -3, 22 * k, 11 * k), 0, 0), 1.6, 0.6, 6, '#3f7490'); } },
  frog: { w: 72, h: 72, draw: (b) => frog(b, false) },
  frogsings: { w: 72, h: 72, draw: (b) => frog(b, true) },
  moss: { w: 72, h: 72, draw: (b) => { shade(b, 0, -14, 30, 14); for (const [x, y, s, c] of [[-14, -6, 18, '#6f8f4a'], [14, -8, 17, '#7c9a50'], [0, 8, 19, '#8daa5c'], [-20, 8, 9, '#a5bd6e'], [20, 10, 9, '#a5bd6e']] as [number, number, number, string][]) { b.wash(b.shape(oval(x, y, s, s * 0.8)), c, 1, { seed: x + 30, spots: 0.7 }); outline(b, oval(x, y, s, s * 0.8), 1.6, x + 31); } const r = dice(3); for (let i = 0; i < 22; i++) b.lay(b.shape(oval((r() - 0.5) * 50, (r() - 0.5) * 34, 1.6, 1.6)), '#dfe8ac', 0.9); } },
  stone: { w: 84, h: 84, draw: (b) => { shade(b, 2, -8, 38, 32, 0.35); rock(b, blob([[-34, -14], [-33, 16], [-12, 34], [16, 33], [35, 12], [33, -18], [12, -34], [-16, -33]]), '#d9cfba', 3); for (const s of [-1, 1]) { const p = move(blob([[-7, -10], [-9, 4], [-6, 15], [0, 17], [6, 15], [9, 3], [7, -10]]), s * 9, 0, 0.95, -s * 0.28); b.wash(b.shape(p), PAL.clay, 0.72, { rim: 3 }); outline(b, p, 1.7, s + 4); for (const k of [-2.5, 2.5]) line(b, move([[k, 5], [k * 1.2, 15]], s * 9, 0, 0.95, -s * 0.28), 1.3, 0.6, k + 5); } } },
  // Sound: two bows, open to the left, flying to the right.
  wave: { w: 54, h: 66, draw: (b) => { for (const [r, a, w] of [[30, 0.95, 5], [20, 0.6, 3.6]] as [number, number, number][]) { const p: Pt[] = []; for (let i = -9; i <= 9; i++) p.push([-14 + Math.cos(i * 0.105) * r, Math.sin(i * 0.105) * r]); b.lay(b.line(p, (t) => w * (0.35 + 0.65 * Math.sin(t * Math.PI))), '#3f86a6', a); } } },
  ripple: { w: 72, h: 72, draw: (b) => { b.lay(b.cut(b.soft(b.shape(oval(0, 0, 30, 30)), 2), b.soft(b.shape(oval(0, 0, 25, 25)), 2)), '#4f93b0', 0.8); } },
  halo: { w: 96, h: 96, scale: 1, draw: (b) => { b.lay(b.soft(b.shape(oval(0, 0, 30, 30)), 9), '#fff3c0', 0.95); } },
  aim: { w: 76, h: 76, draw: (b) => { b.lay(b.shape(box(0, 0, 70, 70, 10)), '#ffffff', 0.32); b.lay(b.cut(b.shape(box(0, 0, 73, 73, 12)), b.shape(box(0, 0, 66, 66, 9))), PAL.clay, 0.9); } },
  foot: { w: 22, h: 26, draw: (b) => { b.wash(b.shape(blob([[-5, -9], [-6, 2], [-3, 10], [4, 10], [6, 1], [3, -9]])), '#8a6f52', 0.7, { rim: 2 }); } },
  pebble: { w: 34, h: 34, draw: (b) => { shade(b, 1, -7, 12, 5); rock(b, blob([[-12, -4], [-8, 8], [4, 10], [13, 2], [9, -8], [-5, -9]]), '#c9c1b2', 4); } },
  dotD: icon((b) => { b.wash(b.shape(oval(0, 0, 22, 22)), PAL.clay, 1, { rim: 5 }); outline(b, oval(0, 0, 22, 22), 3, 2); }),
  dotB: icon((b) => { const p = box(0, 0, 40, 40, 6); b.wash(b.shape(p), '#8fae5c', 1, { rim: 5 }); outline(b, p, 3, 2); }),
  dotL: icon((b) => { const p: Pt[] = [[0, 27], [27, 0], [0, -27], [-27, 0]]; b.wash(b.shape(p), PAL.brass, 1, { rim: 5 }); outline(b, p, 3, 2); }),
  ringD: icon((b) => { b.lay(b.shape(oval(0, 0, 23, 23)), '#fffaf0', 0.8); line(b, [...oval(0, 0, 22, 22), [22, 0]], 4, 0.95, 2, PAL.clay); }),
  ringB: icon((b) => { const p = box(0, 0, 40, 40, 6); b.lay(b.shape(p), '#fffaf0', 0.8); line(b, [...p, p[0]], 4, 0.95, 2, '#6f8f42'); }),
  ringL: icon((b) => { const p: Pt[] = [[0, 27], [27, 0], [0, -27], [-27, 0], [0, 27]]; b.lay(b.shape(p.slice(0, 4)), '#fffaf0', 0.8); line(b, p, 4, 0.95, 2, '#b98420'); }),
  clap: icon((b) => { for (const s of [-1, 1]) { const p = move(blob([[-7, -18], [-10, 2], [-6, 20], [2, 22], [8, 14], [9, -4], [6, -18]]), s * 9, -3, 0.95, s * 0.32); b.wash(b.shape(p), '#f1d2ab', 1, { rim: 3 }); outline(b, p, 2.6, s + 3); } for (const a of [50, 90, 130]) { const t = (a * Math.PI) / 180; line(b, [[Math.cos(t) * 22, Math.sin(t) * 22 + 2], [Math.cos(t) * 28, Math.sin(t) * 28 + 2]], 3, 0.95, a, '#fff6df'); } }),
  ear: icon((b) => { line(b, curve([[-10, -20], [-4, -23], [2, -14], [12, -2], [14, 12], [4, 23], [-9, 19], [-13, 6]]), 4.5, 1, 2); line(b, curve([[-5, 6], [0, 14], [7, 9], [3, 0], [-2, -5]]), 3.5, 1, 3); }),
  sack: icon((b) => { const p = blob([[-9, 12], [-22, -8], [-17, -23], [17, -23], [22, -8], [9, 12]]); b.wash(b.shape(p), '#c9a873', 1); outline(b, p, 3, 2); line(b, [[-11, 12], [11, 12]], 4, 1, 3, PAL.clay); line(b, curve([[-9, 14], [-13, 23], [0, 19], [13, 23], [9, 14]]), 3, 1, 4); }),
  sign: icon((b) => { b.lay(b.line([[0, -26], [0, 24]], 5), '#8a6a48'); const p: Pt[] = [[-20, 20], [14, 20], [24, 11], [14, 2], [-20, 2]]; b.wash(b.shape(p), '#d9b678', 1); outline(b, p, 3, 2); line(b, [[-11, 11], [9, 11]], 2.4, 0.9, 3); }),
  gate: icon((b) => { for (const s of [-1, 1]) line(b, [[s * 15, -24], [s * 14, 14]], 5, 1, s + 2); line(b, curve([[-26, 17], [0, 14], [26, 17]]), 6, 1, 3, PAL.clay); line(b, [[-18, 5], [18, 5]], 4, 1, 4); }),
  rest: icon((b) => { for (const s of [-1, 1]) b.lay(b.shape(box(s * 8, 0, 8, 34, 3)), PAL.ink, 0.9, { grain: 0.3 }); }),
  tag: icon((b) => { const p: Pt[] = [[-24, 0], [-12, 15], [24, 15], [24, -15], [-12, -15]]; b.wash(b.shape(p), '#f0dcae', 1); outline(b, p, 3, 2); line(b, oval(-12, 0, 3.5, 3.5), 2.6, 1, 2); line(b, [[-2, 5], [17, 5]], 2.4, 0.9, 3); line(b, [[-2, -5], [13, -5]], 2.4, 0.9, 4); }),
  clock: icon((b) => { b.lay(b.shape(oval(0, 0, 23, 23)), '#fffaf0'); line(b, [...oval(0, 0, 23, 23), [23, 0]], 4, 1, 2); line(b, [[0, 0], [0, 14]], 3.6, 1, 3, PAL.clay); line(b, [[0, 0], [9, -6]], 3.6, 1, 4, PAL.clay); }),
  tick: icon((b) => { line(b, curve([[-18, 0], [-6, -14], [20, 18]]), 7, 1, 2, '#5d8a4e'); }),
  bin: icon((b) => { line(b, [[-14, -14], [14, 14]], 5, 1, 2); line(b, [[-14, 14], [14, -14]], 5, 1, 3); }),
  shoe: icon((b) => { for (const [x, y] of [[-10, -8], [8, 8]]) b.wash(b.shape(move(blob([[-6, -10], [-7, 2], [-3, 11], [4, 11], [7, 1], [4, -10]]), x, y, 1.1, -0.2)), '#7c5b46', 0.95, { rim: 3 }); }),
};
function shape(w: number, h: number): Pt[] { const up: Pt[] = [], low: Pt[] = []; for (let x = -w / 2; x <= w / 2; x += 18) { up.push([x, h / 2 + (noise(x, 1, 50, 2) - 0.5) * 12]); low.unshift([x, -h / 2 + (noise(x, 9, 50, 4) - 0.5) * 12]); } return [...up, ...low]; }
function shaky2(p: Pt[]): Pt[] { const out: Pt[] = []; p.forEach((a, i) => { const c = p[(i + 1) % p.length], n = Math.max(1, Math.round(Math.hypot(c[0] - a[0], c[1] - a[1]) / 14)); for (let k = 0; k < n; k++) { const x = a[0] + ((c[0] - a[0]) * k) / n, y = a[1] + ((c[1] - a[1]) * k) / n; out.push([x + (noise(x, y, 40, 3) - 0.5) * 11, y + (noise(x, y, 40, 5) - 0.5) * 11]); } }); return out; }
function frog(b: Brush, sings: boolean): void {
  shade(b, 0, -20, 30, 10);
  for (const s of [-1, 1]) { const leg = blob([[s * 12, -8], [s * 30, -4], [s * 32, -20], [s * 14, -24]]); b.wash(b.shape(leg), '#5f9250', 1); outline(b, leg, 2.1, s + 4); }
  const p = blob([[-24, -10], [-22, 8], [-10, 17], [10, 17], [22, 8], [24, -10], [12, -23], [-12, -23]]), m = b.shape(p);
  b.wash(m, '#79ad5c', 1, { seed: 6 }); b.lay(b.meet(m, b.soft(b.shape(oval(0, -18, 17, 12)), 4)), '#eaf0c4', 0.9); outline(b, p, 2.3, 5);
  for (const s of [-1, 1]) { b.wash(b.shape(oval(s * 12, 18, 9, 9)), '#79ad5c', 1); outline(b, oval(s * 12, 18, 9, 9), 2.2, s + 5); b.lay(b.shape(oval(s * 12, 19, 5.4, 5.4)), '#fffbe8'); if (sings) line(b, curve([[s * 12 - 5, 18], [s * 12, 22], [s * 12 + 5, 18]]), 2.4, 1, 3); else b.lay(b.shape(oval(s * 11, 19, 2.8, 3.4)), '#33291f'); }
  if (sings) { const q = oval(0, -13, 15, 12); b.wash(b.shape(q), '#f5efc6', 1, { rim: 3 }); outline(b, q, 2, 3); b.lay(b.shape(oval(0, 4, 6, 3.6)), '#7a3524'); } else line(b, curve([[-12, 2], [0, -3], [12, 2]]), 2.3, 0.95, 4);
}
for (const [i, k] of Object.keys(WHO).entries()) ITEMS['who-' + k] = { w: 150, h: 180, draw: (b) => person(b, WHO[k], i + 2) };

/** Plates, buttons and strips, drawn for the size they are needed in. */
const PLATES: Record<string, (b: Brush, w: number, h: number) => void> = {
  // The one large button: a wash of clay red.
  main: (b, w, h) => { const p = shaky2(box(0, 1, w - 8, h - 10, 16)); b.lay(b.soft(b.shape(p), 3, 0, -3), '#4a3428', 0.45); b.wash(b.shape(p), { from: '#cf6e4b', to: '#ad4c33', a: [0, h / 2], b: [0, -h / 2] }, 1, { rim: 7, spots: 0.25 }); b.lay(b.line([[-w / 2 + 20, h / 2 - 12], [w / 2 - 20, h / 2 - 12]], 3), '#ffffff', 0.25, { grain: 0.5 }); outline(b, p, 2.6, 3); },
  side: (b, w, h) => { const p = shaky2(box(0, 1, w - 8, h - 10, 12)); b.lay(b.soft(b.shape(p), 3, 0, -3), '#4a3428', 0.35); b.lay(b.shape(p), PAL.cream); b.wash(b.shape(p), '#efe0bd', 0.8, { rim: 8, spots: 0.6 }); outline(b, p, 2.3, 4); },
  slot: (b, w, h) => { const p = shaky2(box(0, 0, w - 6, h - 6, 10)); b.lay(b.shape(p), '#fbf3df', 0.75); outline(b, p, 1.6, 5); },
  lit: (b, w, h) => { const p = shaky2(box(0, 0, w - 6, h - 6, 10)); b.lay(b.shape(p), '#fff6d8'); outline(b, p, 3, 5); },
  paper: (b, w, h) => { const p = shaky2(box(0, 0, w - 18, h - 18, 5)); b.lay(b.soft(b.shape(p), 7, 2, -5), '#30241c', 0.5); b.lay(b.shape(p), (x, y) => { const k = 0.965 + cloud(x, y, 80, 4) * 0.05; return [250 * k, 242 * k, 224 * k, 1]; }); outline(b, p, 1.8, 6); },
  strip: (b, w, h) => { const p = shaky2(box(0, 0, w - 6, h - 6, 3)); b.lay(b.soft(b.shape(p), 3, 0, -2), '#4a3428', 0.35); b.lay(b.shape(p), '#fdf7e8'); outline(b, p, 1.5, 7); },
  bubble: (b, w, h) => { const p = shaky2(box(6, 0, w - 24, h - 8, 18)), t = curve([[-w / 2 + 20, 4], [-w / 2 + 4, -8], [-w / 2 + 20, -14]]); b.lay(b.soft(b.shape(p), 3, 0, -2), '#4a3428', 0.28); b.lay(b.shape(p), '#fffaf0'); outline(b, p, 1.9, 8); b.lay(b.shape(t), '#fffaf0'); b.lay(b.line([[-w / 2 + 19, 2], [-w / 2 + 19, -13]], 5), '#fffaf0'); line(b, t, 1.9, 0.85, 3); },
  focus: (b, w, h) => { b.lay(b.cut(b.shape(box(0, 0, w - 2, h - 2, 18)), b.shape(box(0, 0, w - 12, h - 12, 14))), '#e0a030', 0.95); },
  dark: (b, w, h) => { b.lay(b.shape(shaky2(box(0, 0, w - 6, h - 6, 14))), '#3b322b', 0.86); },
};

/** These let the ground shine through. */
const CLEAR = ['brook', 'surf', 'puddle', 'wave', 'ripple', 'halo', 'aim', 'foot'];
const ready = new Set<string>();
/** Makes the named pictures, a few at a time so that the screen stays alive; `step` hears how far it is. */
export async function prepare(ctx: Ctx, names: string[], step?: (part: number) => void): Promise<void> {
  const list = names.filter((n) => !ready.has(n) && !FILES.includes(n)), tool = paint(ctx);
  for (const [i, n] of list.entries()) {
    const it = ITEMS[n], b = new Brush(it.w, it.h, it.scale ?? 2);
    it.draw(b); tool.write(n, b.done(!CLEAR.includes(n)), { width: it.w, height: it.h }); ready.add(n);
    step?.((i + 1) / list.length);
    if (i % 3 === 2 || it.w > 300) await ctx.time.wait(0.001);
  }
}
/** All but the grounds of the valleys, which are painted when one goes there. */
export const ALL = Object.keys(ITEMS).filter((n) => !n.startsWith('valley'));
export const sizeOf = (name: string): { w: number; h: number } => ITEMS[name];
/** Plates that come as files are cut in nine, so that one file serves every size. */
export const nine = (kind: string): Face | undefined => (FILES.includes('plate-' + kind) ? { image: 'plate-' + kind, inset: 48, scale: 0.5 } : undefined);
export function plate(ctx: Ctx, kind: string, w: number, h: number): string {
  const name = `plate-${kind}-${w}x${h}`;
  if (!ready.has(name)) { const b = new Brush(w, h, w * h > 200000 ? 1 : 2); PLATES[kind](b, w, h); paint(ctx).write(name, b.done(kind !== 'dark'), { width: w, height: h }); ready.add(name); }
  return name;
}
export const IMAGES: Record<string, string> = Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`]));
