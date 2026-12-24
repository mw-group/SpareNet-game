// Every picture of the game has a name here. A picture file of that name in assets/img wins (list it in files.ts with
// `node pictures.mjs`); without one the picture is drawn: flat cut-out colours, one hard shadow, a thick brush outline.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { Face as Nine } from '../../../engine/api/skin';
import { Brush, blob, box, curve, dice, mix, move, oval, type Mask, type Pt } from './brush';
import { FILES } from './files';
import type { Clan, Ground } from './sim';

export const PAL = { ink: '#2b2230', paper: '#fff3dc', ox: '#d8452f', crow: '#3b3a63', ape: '#efae2b', otter: '#2f9c93', own: '#fffaf0', wood: '#a8683c', skin: '#f6cfa6', good: '#2f9c93' };
export const COLOR: Record<string, string> = { ox: PAL.ox, crow: PAL.crow, ape: PAL.ape, otter: PAL.otter, oxape: '#e47a2d', crowotter: '#356b7b', own: '#f4ead6' };
type Draw = (b: Brush) => void;
interface Item { w: number; h: number; scale?: number; draw: Draw }
const dark = (c: string, t = 0.28): string => mix(c, '#2b1c3c', t), light = (c: string, t = 0.35): string => mix(c, '#fff6df', t);
const rim = (b: Brush, p: readonly Pt[], w = 4.5, color = PAL.ink): void => { b.lay(b.line([...p, p[0]], w), color); };
const ink = (b: Brush, p: readonly Pt[], w = 4, color = PAL.ink): void => { b.lay(b.line(p, (t) => w * (0.55 + 0.45 * Math.sin(Math.PI * Math.min(1, t * 1.15)))), color); };
/** A flat shape with one hard shadow at the lower right. */
function cut(b: Brush, p: readonly Pt[], color: string, o: { w?: number; clip?: Mask; by?: number; shade?: number } = {}): void {
  const m = b.shape(p), c = o.clip ? b.meet(m, o.clip) : m, by = o.by ?? 5;
  b.lay(c, color); b.lay(b.cut(c, b.shape(move(p, -by, by))), dark(color, o.shade ?? 0.24));
  if (o.w !== 0) { const l = b.line([...p, p[0]], o.w ?? 4.5); b.lay(o.clip ? b.meet(l, o.clip) : l, PAL.ink); }
}
const flat = (b: Brush, p: readonly Pt[], color: string, clip?: Mask): void => { const m = b.shape(p); b.lay(clip ? b.meet(m, clip) : m, color); };
const shadow = (b: Brush, x: number, y: number, rx: number, ry: number): void => { b.lay(b.shape(oval(x, y, rx, ry)), '#2b2230', 0.26); };

/** A mask around (x, y), about 60 high at k = 1. */
export function mask(b: Brush, face: string, x: number, y: number, k = 1, w = 4.2): void {
  if (face === 'oxape' || face === 'crowotter') {
    const [l, r] = face === 'oxape' ? ['ox', 'ape'] : ['crow', 'otter'];
    one(b, l, x, y, k, w, b.shape(box(x - 100, y, 200, 260))); one(b, r, x, y, k, w, b.shape(box(x + 100, y, 200, 260)));
    b.lay(b.line([[x, y + 30 * k], [x - 3 * k, y + 12 * k], [x + 3 * k, y - 6 * k], [x, y - 30 * k]], w * 0.8), PAL.ink); return;
  }
  one(b, face, x, y, k, w);
}
function one(b: Brush, face: string, x: number, y: number, k: number, w: number, clip?: Mask): void {
  const at = (p: readonly Pt[]): Pt[] => move(p, x, y, k), line = (p: readonly Pt[], q = 0.8): void => { const l = b.line(at(p), w * q); b.lay(clip ? b.meet(l, clip) : l, PAL.ink); };
  const both = (f: (s: number) => void): void => { f(-1); f(1); };
  if (face === 'ox') {
    both((s) => cut(b, at(blob([[s * 20, 20], [s * 36, 22], [s * 44, 40], [s * 38, 44], [s * 30, 34], [s * 16, 32]])), '#f7e7c4', { w, clip, by: 3 }));
    both((s) => cut(b, at(blob([[s * 26, 10], [s * 44, 14], [s * 46, 4], [s * 28, 0]])), PAL.ox, { w, clip, by: 3 }));
    cut(b, at(box(0, 0, 60, 58, 17)), PAL.ox, { w, clip });
    flat(b, at(blob([[0, 28], [12, 26], [7, 6], [0, -2], [-7, 6], [-12, 26]])), '#fff3dc', clip); cut(b, at(oval(0, -16, 23, 13)), '#f7d9b4', { w: w * 0.75, clip, by: 3 });
    both((s) => { flat(b, at(oval(s * 9, -15, 3.2, 4.2)), PAL.ink, clip); flat(b, at(oval(s * 17, 6, 7.5, 6)), '#fff3dc', clip); flat(b, at(oval(s * 16, 5, 3.6, 4.4)), PAL.ink, clip); line([[s * 9, 13], [s * 26, 15]], 1.1); });
  } else if (face === 'crow') {
    cut(b, at([[-30, 10], [-34, 34], [-20, 28], [-12, 44], [0, 31], [12, 44], [20, 28], [34, 34], [30, 10], [24, -14], [0, -24], [-24, -14]]), PAL.crow, { w, clip, shade: 0.4 });
    both((s) => { flat(b, at(oval(s * 14, 9, 11, 11)), '#fff3dc', clip); flat(b, at(oval(s * 12, 8, 4.6, 5.6)), PAL.ink, clip); flat(b, at(oval(s * 10.5, 10, 1.6, 1.8)), '#ffffff', clip); });
    cut(b, at([[-12, -2], [12, -2], [4, -20], [0, -36], [-4, -20]]), '#f2a51e', { w: w * 0.85, clip, by: 3 }); line([[-9, -8], [0, -11], [9, -8]], 0.6);
  } else if (face === 'ape') {
    both((s) => { cut(b, at(oval(s * 33, 2, 11, 12)), PAL.ape, { w, clip, by: 2 }); flat(b, at(oval(s * 33, 1, 5.5, 6.5)), '#f7d3a4', clip); });
    cut(b, at(blob([[0, 36], [22, 30], [32, 6], [26, -20], [0, -31], [-26, -20], [-32, 6], [-22, 30]])), PAL.ape, { w, clip });
    cut(b, at(blob([[0, 12], [13, 20], [23, 8], [18, -8], [15, -22], [0, -27], [-15, -22], [-18, -8], [-23, 8], [-13, 20]])), '#fbdcb0', { w: w * 0.65, clip, by: 2 });
    both((s) => { flat(b, at(oval(s * 9, 6, 4, 5)), PAL.ink, clip); line([[s * 4, 15], [s * 16, 13]], 0.9); flat(b, at(oval(s * 14, -4, 4, 3)), '#ef8f6b', clip); }); line([[-9, -13], [0, -18], [9, -13]]); flat(b, at(oval(0, -5, 3.4, 2.2)), PAL.ink, clip);
  } else if (face === 'otter') {
    both((s) => cut(b, at(oval(s * 25, 23, 8.5, 8.5)), PAL.otter, { w, clip, by: 2 }));
    cut(b, at(blob([[0, 32], [25, 25], [32, 2], [27, -20], [0, -30], [-27, -20], [-32, 2], [-25, 25]])), PAL.otter, { w, clip });
    cut(b, at(blob([[0, 0], [17, 0], [23, -12], [13, -25], [0, -27], [-13, -25], [-23, -12], [-17, 0]])), '#fff0d2', { w: w * 0.65, clip, by: 2 });
    both((s) => { flat(b, at(oval(s * 14, 10, 4.4, 5.4)), PAL.ink, clip); flat(b, at(oval(s * 12.6, 12, 1.5, 1.7)), '#ffffff', clip); line([[s * 16, -10], [s * 38, -5]], 0.45); line([[s * 16, -14], [s * 37, -17]], 0.45); }); flat(b, at(oval(0, -3, 6, 4.4)), PAL.ink, clip); line([[0, -6], [0, -14], [-6, -18]], 0.6); line([[0, -14], [6, -18]], 0.6);
  } else if (face === 'none') { cut(b, at(blob([[0, 34], [23, 26], [29, 0], [20, -24], [0, -33], [-20, -24], [-29, 0], [-23, 26]])), '#f7f1e6', { w, clip }); line([[6, 32], [2, 22], [8, 14], [4, 6]], 0.5); }
  else {
    // Xiaoman's own face.
    cut(b, at(oval(0, -2, 28, 28)), PAL.skin, { w, clip });
    cut(b, at(blob([[-29, 2], [-27, 22], [-8, 34], [2, 42], [6, 33], [24, 25], [29, 2], [19, 12], [8, 8], [-2, 14], [-14, 9]])), '#4a3140', { w: w * 0.8, clip, by: 3 });
    both((s) => { flat(b, at(oval(s * 11, -4, 3.6, 5)), PAL.ink, clip); flat(b, at(oval(s * 18, -13, 5, 3.4)), '#f2946f', clip); }); line([[-6, -15], [0, -18], [6, -15]], 0.7);
  }
}

/** Body, arms, feet; the mask covers most of it. `up` lifts the arms for a blow. */
function beast(b: Brush, clan: Clan, o: { up?: boolean; elder?: boolean; bare?: boolean; cloth?: string } = {}): void {
  const c = o.cloth ?? COLOR[clan], y = -52, both = (f: (s: number) => void): void => { f(-1); f(1); }, u = o.up;
  shadow(b, 2, y - 4, clan === 'crow' ? 30 : 39, 10);
  if (clan === 'otter' && !o.bare) cut(b, blob([[24, y + 12], [44, y + 6], [58, y + 22], [52, y + 30], [38, y + 22], [22, y + 28]]), PAL.otter, { by: 3 });
  if (clan === 'ape' && !o.bare) ink(b, curve([[24, y + 14], [46, y + 14], [54, y + 34], [42, y + 44], [38, y + 34]]), 8, dark(PAL.ape));
  both((s) => cut(b, oval(s * 14, y, 11, 7), clan === 'crow' ? '#f2a51e' : dark(c, 0.45), { w: 3.6, by: 2 }));
  const wide = { ox: 36, crow: 25, ape: 29, otter: 28 }[clan], body = clan === 'crow' ? blob([[-22, y + 5], [-27, y + 34], [-12, y + 58], [12, y + 58], [27, y + 34], [22, y + 5], [0, y - 1]]) : blob([[-wide, y + 6], [-wide * 0.96, y + 34], [-wide * 0.6, y + 58], [wide * 0.6, y + 58], [wide * 0.96, y + 34], [wide, y + 6], [0, y]]);
  if (u) both((s) => cut(b, clan === 'crow' ? [[s * 18, y + 34], [s * 58, y + 66], [s * 50, y + 50], [s * 60, y + 44], [s * 46, y + 34], [s * 50, y + 24], [s * 20, y + 18]] : blob([[s * wide * 0.7, y + 32], [s * (wide + 12), y + 52], [s * (wide + 12), y + 74], [s * (wide + 26), y + 72], [s * (wide + 25), y + 44], [s * wide * 0.8, y + 20]]), c, { by: 3 }));
  cut(b, body, c); flat(b, box(0, y + 16, wide * 2 - 7, 8), light(c, 0.55)); rim(b, body);
  if (!u) both((s) => cut(b, clan === 'crow' ? [[s * 20, y + 44], [s * 38, y + 22], [s * 31, y + 20], [s * 32, y + 9], [s * 22, y + 12], [s * 17, y + 24]] : blob([[s * wide * 0.8, y + 44], [s * (wide + 9), y + 30], [s * (wide + 7), y + 14], [s * (wide - 5), y + 14], [s * wide * 0.72, y + 28]]), c, { w: 4, by: 3 }));
  if (o.elder) { const p = blob([[-18, y + 32], [0, y + 34], [18, y + 32], [13, y + 14], [0, y + 2], [-13, y + 14]]); cut(b, p, '#fff8ea', { w: 3.8, by: 4 }); for (const x of [-6, 0, 6]) b.lay(b.line([[x, y + 28], [x * 0.7, y + 12]], 1.8), '#b9ab9c'); }
  if (o.bare) villager(b, clan, y); else { mask(b, clan, 0, y + 74, clan === 'crow' ? 0.94 : 1.08); if (o.elder) { const h = y + 74 + (clan === 'crow' ? 34 : 33); cut(b, [[-17, h], [17, h], [21, h + 13], [9, h + 9], [0, h + 20], [-9, h + 9], [-21, h + 13]], '#f6c945', { w: 3.8, by: 3 }); } }
}
/** Who was underneath: four plain heads. */
function villager(b: Brush, clan: Clan, y: number): void {
  const h = y + 72, both = (f: (s: number) => void): void => { f(-1); f(1); }, hair = { ox: '#3b2b34', crow: '#8b8792', ape: '#6d432b', otter: '#2f2a3d' }[clan];
  if (clan === 'crow') cut(b, oval(0, h + 24, 11, 10), hair, { w: 4, by: 2 });
  cut(b, oval(0, h, 26, 25), PAL.skin);
  if (clan === 'ox') cut(b, [[-32, h + 9], [32, h + 9], [16, h + 24], [0, h + 38], [-16, h + 24]], '#e2bd6a', { by: 4 }); else if (clan === 'crow') cut(b, blob([[-27, h + 2], [-20, h + 20], [0, h + 28], [20, h + 20], [27, h + 2], [10, h + 14], [-10, h + 14]]), hair, { w: 4, by: 2 });
  else if (clan === 'ape') { cut(b, blob([[-27, h + 4], [-21, h + 22], [0, h + 29], [21, h + 22], [27, h + 4], [0, h + 12]]), hair, { w: 4, by: 2 }); cut(b, box(0, h + 11, 54, 9, 4), '#fff3dc', { w: 3.4, by: 2 }); }
  else { cut(b, blob([[-30, h - 12], [-29, h + 14], [0, h + 30], [29, h + 14], [30, h - 12], [21, h + 6], [0, h + 14], [-21, h + 6]]), '#d98aa0', { w: 4, by: 3 }); }
  both((s) => { flat(b, oval(s * 10, h - 2, 3.2, 4.4), PAL.ink); flat(b, oval(s * 16, h - 10, 4.6, 3), '#f2946f'); }); ink(b, curve([[-7, h - 12], [0, h - 16], [7, h - 12]]), 3);
}
function child(b: Brush, o: { up?: boolean } = {}): void {
  const y = -46, both = (f: (s: number) => void): void => { f(-1); f(1); };
  shadow(b, 1, y - 4, 27, 8); both((s) => cut(b, oval(s * 9, y, 8.5, 6), '#7a4b32', { w: 3.4, by: 2 }));
  cut(b, blob([[-20, y + 5], [-19, y + 26], [-10, y + 40], [10, y + 40], [19, y + 26], [20, y + 5], [0, y]]), '#fffaf0', { shade: 0.14 }); flat(b, box(0, y + 15, 37, 6), PAL.ox); both((s) => cut(b, o.up ? blob([[s * 14, y + 34], [s * 28, y + 46], [s * 34, y + 40], [s * 20, y + 22]]) : blob([[s * 16, y + 34], [s * 28, y + 22], [s * 24, y + 13], [s * 14, y + 20]]), '#fffaf0', { w: 3.8, by: 2, shade: 0.14 }));
}
function bull(b: Brush, up = false): void {
  const y = -92, both = (f: (s: number) => void): void => { f(-1); f(1); }; shadow(b, 3, y - 5, 78, 17); both((s) => cut(b, oval(s * 32, y, 22, 12), '#5a2a2a', { by: 3 }));
  if (up) both((s) => cut(b, blob([[s * 58, y + 50], [s * 90, y + 86], [s * 88, y + 116], [s * 110, y + 112], [s * 108, y + 70], [s * 66, y + 28]]), '#b8362a', { w: 6 })); cut(b, blob([[-70, y + 10], [-74, y + 66], [-44, y + 116], [44, y + 116], [74, y + 66], [70, y + 10], [0, y]]), '#b8362a', { w: 6, by: 9 }); flat(b, box(0, y + 32, 140, 14), '#f6c945');
  if (!up) both((s) => cut(b, blob([[s * 62, y + 84], [s * 92, y + 58], [s * 88, y + 24], [s * 62, y + 24], [s * 56, y + 56]]), '#b8362a', { w: 6 })); mask(b, 'ox', 0, y + 128, 1.9, 6); cut(b, oval(0, y + 84, 17, 15), '#f6c945', { w: 5, by: 3 }); b.erase(b.shape(oval(0, y + 86, 9, 8)), 0); flat(b, oval(0, y + 87, 9, 7), '#f7d9b4');
}
function twoface(b: Brush, front: Clan): void {
  const y = -92, back = front === 'ape' ? 'otter' : 'ape', c = '#7d4a86', both = (f: (s: number) => void): void => { f(-1); f(1); }; shadow(b, 3, y - 5, 66, 15);
  mask(b, back, 46, y + 124, 1.15, 5); cut(b, blob([[-62, y + 2], [-50, y + 60], [-28, y + 104], [28, y + 104], [50, y + 60], [62, y + 2], [0, y - 6]]), c, { w: 6, by: 9 });
  for (let i = -2; i <= 2; i++) flat(b, oval(i * 21, y + 16 + Math.abs(i) * 2, 7, 7), i % 2 ? PAL.ape : PAL.otter); both((s) => cut(b, blob([[s * 36, y + 84], [s * 78, y + 62], [s * 84, y + 40], [s * 58, y + 38], [s * 34, y + 58]]), c, { w: 5 })); mask(b, front, -6, y + 126, 1.7, 6);
}
function nobody(b: Brush, up = false): void {
  const y = -78, both = (f: (s: number) => void): void => { f(-1); f(1); }; shadow(b, 2, y - 4, 44, 11);
  cut(b, blob([[-44, y], [-32, y + 50], [-20, y + 92], [20, y + 92], [32, y + 50], [44, y], [22, y + 8], [0, y - 2], [-22, y + 8]]), '#e9e2ee', { w: 5, by: 7, shade: 0.3 }); for (const [i, c] of [PAL.ox, PAL.crow, PAL.ape, PAL.otter].entries()) flat(b, box(-24 + i * 16, y + 30, 11, 15, 2), c);
  both((s) => cut(b, up ? blob([[s * 22, y + 78], [s * 52, y + 104], [s * 58, y + 128], [s * 68, y + 120], [s * 62, y + 92], [s * 26, y + 58]]) : blob([[s * 22, y + 80], [s * 48, y + 56], [s * 46, y + 30], [s * 34, y + 34], [s * 22, y + 54]]), '#e9e2ee', { w: 5, by: 4, shade: 0.3 }));
}

// Grounds: 14 by 18 metres at 80 units each, painted small and shown large.
interface Land { base: string; two: string; edge: string; spot: string; way: string; dots: string }
const LAND: Record<Ground, Land> = {
  slope: { base: '#b7d36f', two: '#a5c75f', edge: '#6f9c49', spot: '#dbe88f', way: '#ecdca4', dots: '#fff6d8' }, yard: { base: '#eed08a', two: '#e4c176', edge: '#b98a47', spot: '#f8e2a6', way: '#f8e8bd', dots: '#c98f3f' }, orchard: { base: '#9ccb7a', two: '#8bbd6b', edge: '#4f8553', spot: '#bcdd8f', way: '#e8d7a0', dots: '#e8613c' },
  bridge: { base: '#c99a63', two: '#bd8c55', edge: '#4d8fa6', spot: '#d8ae77', way: '#dbb582', dots: '#8a5c34' }, pool: { base: '#a9cfae', two: '#99c2a2', edge: '#557f73', spot: '#c4dfbc', way: '#dcdcb4', dots: '#eef5e4' }, market: { base: '#e6b98f', two: '#dbab80', edge: '#a0654a', spot: '#f2cfa8', way: '#f7dfbd', dots: '#fff3dc' },
  cliff: { base: '#c7bba9', two: '#b9ac99', edge: '#6e6472', spot: '#d8cebd', way: '#e6dcc6', dots: '#7d7382' }, stage: { base: '#b06a5a', two: '#a45d4f', edge: '#5b2f3f', spot: '#c67f68', way: '#d6a06f', dots: '#f6c945' }, ditch: { base: '#a8c47c', two: '#99b66f', edge: '#4e7d5a', spot: '#c4d793', way: '#dccf9c', dots: '#f0f4d2' },
  graves: { base: '#9fae8f', two: '#92a182', edge: '#55655c', spot: '#b3c0a0', way: '#cfcaa9', dots: '#e9e6d2' }, fog: { base: '#bccad0', two: '#aebfc7', edge: '#7a8d9c', spot: '#ccd8db', way: '#dbe0dc', dots: '#f2f6f6' }, top: { base: '#e7c7a8', two: '#dcb797', edge: '#8a5f78', spot: '#f3dabf', way: '#fbeacf', dots: '#d8452f' },
};
export const GW = 1120, GH = 1440;
function ground(b: Brush, g: Ground, seed: number): void {
  const c = LAND[g], r = dice(seed + 5), H = GH / 2, W = GW / 2; b.lay(b.all(), c.edge);
  // The edge of the clearing: tree tops, rock or cloth, in two rows.
  for (let i = 0; i < 70; i++) { const a = (i / 70) * Math.PI * 2, x = Math.cos(a) * (W + 20) * 1.12, y = Math.sin(a) * (H + 10) * 1.1, s = 70 + r() * 50, p = blob(Array.from({ length: 9 }, (_, k) => { const q = (k / 9) * Math.PI * 2, d = s * (0.85 + r() * 0.3); return [x + Math.cos(q) * d, y + Math.sin(q) * d] as Pt; })); flat(b, p, mix(c.edge, '#2b2230', 0.16 + r() * 0.12)); }
  const field: Pt[] = []; for (let i = 0; i < 44; i++) { const a = (i / 44) * Math.PI * 2, k = Math.pow(Math.pow(Math.abs(Math.cos(a)), 6) + Math.pow(Math.abs(Math.sin(a)), 6), -1 / 6); field.push([Math.cos(a) * k * (W - 18 + r() * 16), Math.sin(a) * k * (H - 20 + r() * 16)]); }
  const f = blob(field), m = b.shape(f); b.lay(b.shape(move(f, 0, -12)), dark(c.edge, 0.5)); b.lay(m, c.base);
  // Large quiet patches, a way that leads up to the gate.
  for (let i = 0; i < 11; i++) { const x = (r() - 0.5) * W * 1.9, y = (r() - 0.5) * H * 1.9, s = 80 + r() * 130; b.lay(b.meet(b.shape(blob(Array.from({ length: 8 }, (_, k) => { const q = (k / 8) * Math.PI * 2, d = s * (0.7 + r() * 0.6); return [x + Math.cos(q) * d * 1.3, y + Math.sin(q) * d] as Pt; }))), m), i % 2 ? c.two : c.spot, 0.75); }
  const way = curve([[0, -H - 20], [60 * (seed % 2 ? 1 : -1), -H * 0.4], [70 * (seed % 2 ? -1 : 1), H * 0.3], [0, H + 20]]); b.lay(b.meet(b.line(way, (t) => 120 - 20 * Math.sin(t * 9)), m), c.way, 0.9);
  if (g === 'pool') { const p = oval(0, 32, 285, 275); b.lay(b.shape(move(p, 0, -8, 1.05)), '#f0e6bd'); b.lay(b.shape(p), '#58b2c4'); b.lay(b.shape(oval(-20, 50, 225, 210)), '#74c6d2'); for (let i = 0; i < 9; i++) { const x = (r() - 0.5) * 380, y = 32 + (r() - 0.5) * 360; ink(b, curve([[x - 30, y], [x, y + 9], [x + 30, y]]), 6, '#d5f1ef'); } for (const [x, y] of [[-190, 170], [170, -120], [200, 130]] as const) { flat(b, oval(x, y, 38, 27), '#4f9a62'); flat(b, [[x, y], [x + 42, y + 14], [x + 42, y - 8]], '#74c6d2'); } }
  if (g === 'ditch') { b.lay(b.meet(b.shape(box(0, 0, GW, 130)), m), '#b79668'); b.lay(b.meet(b.shape(box(0, 0, GW, 96)), m), '#8fb9b4', 0.75); for (let i = 0; i < 12; i++) { const x = -480 + i * 90, y = (r() - 0.5) * 60; ink(b, curve([[x, y], [x + 24, y + 6], [x + 48, y]]), 5, '#e6f3ea'); } }
  if (g === 'bridge' || g === 'stage') { for (let i = -8; i <= 8; i++) b.lay(b.meet(b.shape(box(0, i * 88, GW, 6)), m), dark(c.base, 0.3), 0.7); for (let i = 0; i < 34; i++) { const x = (r() - 0.5) * W * 1.8, y = Math.round((r() - 0.5) * 16) * 88 + 44; b.lay(b.meet(b.shape(box(x, y, 5, 80)), m), dark(c.base, 0.3), 0.5); } }
  if (g === 'market') for (let y = -8; y <= 8; y++) for (let x = -6; x <= 6; x++) if ((x + y) % 2 === 0) b.lay(b.meet(b.shape(box(x * 92, y * 92, 84, 84, 12)), m), c.spot, 0.35);
  // Small things on the ground, always the same flat kind.
  for (let i = 0; i < 54; i++) { const x = (r() - 0.5) * W * 1.8, y = (r() - 0.5) * H * 1.85; if (g === 'pool' && Math.hypot(x, y - 32) < 300) continue; const s = 5 + r() * 5; if (i % 3 === 0) for (const k of [-1, 0, 1]) b.lay(b.line([[x + k * 7, y], [x + k * 12, y + 17]], 5), c.edge, 0.65); else if (i % 3 === 1) { flat(b, oval(x, y, s, s * 0.8), c.dots); if (g === 'slope' || g === 'ditch' || g === 'pool') flat(b, oval(x, y, s * 0.4, s * 0.35), PAL.ape); } else flat(b, oval(x, y, s * 1.5, s), c.two); }
  if (g === 'graves') for (const [x, y] of [[-430, 420], [430, 330], [-440, -240], [440, -380]] as const) { cut(b, [...box(x, y - 14, 74, 60, 3).slice(0, 2), ...curve([[x + 37, y + 16], [x + 30, y + 46], [x, y + 58], [x - 30, y + 46], [x - 37, y + 16]])], '#b5b5ac', { w: 6 }); }
  b.lay(b.cut(m, b.shape(move(f, 0, -14))), dark(c.edge, 0.4), 0.35); b.lay(b.line([...f, f[0]], 9), PAL.ink);
}
const LUMP: Record<Ground, 'rock' | 'tree' | 'hay' | 'crate' | 'drum' | 'grave'> = { slope: 'rock', yard: 'hay', orchard: 'tree', bridge: 'crate', pool: 'rock', market: 'crate', cliff: 'rock', stage: 'drum', ditch: 'tree', graves: 'grave', fog: 'rock', top: 'rock' };
export const lump = (g: Ground): string => 'lump-' + LUMP[g];

const icon = (draw: Draw, w = 64, h = 64): Item => ({ w, h, draw });
const cone = (b: Brush, k = 1): void => { cut(b, move(blob([[0, 24], [16, 12], [18, -6], [8, -20], [-8, -20], [-18, -6], [-16, 12]]), 0, 0, k), '#b5713a', { w: 4 }); for (const y of [10, -1, -12]) ink(b, move(curve([[-14, y + 3], [-7, y - 3], [0, y + 3], [7, y - 3], [14, y + 3]]), 0, 0, k), 3.4); flat(b, move(oval(-5, 15, 4, 3), 0, 0, k), '#f0c089'); };
const ITEMS: Record<string, Item> = {
  me: { w: 90, h: 110, draw: (b) => child(b) }, 'me-up': { w: 90, h: 110, draw: (b) => child(b, { up: true }) },
  bull: { w: 250, h: 270, scale: 1.6, draw: (b) => bull(b) }, 'bull-up': { w: 250, h: 270, scale: 1.6, draw: (b) => bull(b, true) }, 'two-ape': { w: 220, h: 260, scale: 1.6, draw: (b) => twoface(b, 'ape') }, 'two-otter': { w: 220, h: 260, scale: 1.6, draw: (b) => twoface(b, 'otter') }, nobody: { w: 160, h: 220, draw: (b) => nobody(b) }, 'nobody-up': { w: 160, h: 220, draw: (b) => nobody(b, true) },
  stick: icon((b) => { cut(b, box(0, 0, 9, 76, 4), PAL.wood, { w: 3.6, by: 2 }); cut(b, oval(0, 34, 8, 8), PAL.wood, { w: 3.6, by: 2 }); }, 30, 90), swing: icon((b) => { const m = b.cut(b.shape(oval(0, -30, 92, 92)), b.shape(oval(0, -46, 92, 92))); b.lay(m, '#fff8ea', 0.9); }, 200, 130),
  fruit: icon((b) => { cut(b, oval(0, -2, 14, 13), '#e8613c', { w: 4, by: 3 }); ink(b, [[0, 10], [4, 18]], 4); }, 40, 44), stone: icon((b) => cut(b, blob([[-12, -8], [-13, 5], [-2, 12], [11, 8], [13, -5], [3, -12]]), '#a79c98', { w: 4, by: 3 }), 36, 36),
  gate: { w: 270, h: 130, draw: (b) => { for (const s of [-1, 1]) cut(b, box(s * 116, 0, 22, 116, 5), '#8f4a34', { by: 4 }); for (let i = -4; i <= 4; i++) cut(b, [[i * 24 - 10, -44], [i * 24 + 10, -44], [i * 24 + 10, 26], [i * 24, 40], [i * 24 - 10, 26]], PAL.wood, { w: 4, by: 3 }); for (const y of [-26, 12]) cut(b, box(0, y, 214, 13, 4), '#c98a52', { w: 4, by: 3 }); } },
  'gate-open': { w: 270, h: 130, draw: (b) => { for (const s of [-1, 1]) { cut(b, box(s * 116, 0, 22, 116, 5), '#8f4a34', { by: 4 }); cut(b, oval(s * 116, 58, 13, 13), PAL.ape, { w: 4, by: 3 }); } } },
  'lump-rock': { w: 170, h: 150, draw: (b) => { shadow(b, 4, -46, 74, 18); cut(b, blob([[-66, -38], [-62, 8], [-28, 44], [18, 50], [58, 18], [66, -34], [0, -50]]), '#b6aeb0', { w: 5.5, by: 11 }); flat(b, blob([[-40, 12], [-20, 34], [8, 36], [-8, 18]]), '#d5cfcc'); } },
  'lump-tree': { w: 190, h: 200, draw: (b) => { shadow(b, 4, -78, 62, 17); cut(b, [[-13, -78], [-10, -30], [12, -30], [15, -78]], PAL.wood, { by: 4 }); cut(b, blob([[-78, 0], [-70, 44], [-26, 78], [26, 82], [70, 46], [78, 2], [36, -34], [-36, -36]]), '#5fa35a', { w: 5.5, by: 12 }); for (const [x, y] of [[-36, 34], [22, 48], [40, 6], [-14, -4]] as const) cut(b, oval(x, y, 10, 10), '#ef6a45', { w: 3.6, by: 2 }); } },
  'lump-hay': { w: 170, h: 160, draw: (b) => { shadow(b, 4, -52, 72, 17); cut(b, blob([[-66, -46], [-54, 14], [-20, 56], [14, 58], [52, 18], [66, -44], [0, -54]]), '#e9b94c', { w: 5.5, by: 11 }); for (const x of [-34, -12, 12, 34]) ink(b, curve([[x, -40], [x * 0.7, 6], [x * 0.3, 44]]), 4, '#b98426'); cut(b, box(0, -8, 108, 11, 4), '#c0492f', { w: 4, by: 3 }); } },
  'lump-crate': { w: 160, h: 160, draw: (b) => { shadow(b, 6, -58, 68, 14); cut(b, box(0, -4, 112, 104, 5), '#cf965a', { w: 5.5, by: 8 }); for (const y of [-36, -4, 28]) b.lay(b.line([[-52, y], [52, y]], 4), PAL.ink, 0.65); b.lay(b.line([[-48, -50], [48, 42]], 11), '#e6b77c'); cut(b, blob([[-46, 48], [-24, 72], [4, 60], [26, 74], [48, 48]]), '#7fb35d', { w: 4.5, by: 4 }); } },
  'lump-drum': { w: 160, h: 170, draw: (b) => { shadow(b, 4, -60, 66, 16); cut(b, [...curve([[-52, 34], [-60, -12], [-50, -54]]), ...curve([[50, -54], [60, -12], [52, 34]])], PAL.ox, { w: 5.5, by: 9 }); cut(b, oval(0, 36, 53, 24), '#fff3dc', { w: 5.5, by: 4 }); for (let i = -2; i <= 2; i++) flat(b, oval(i * 23, 6 - Math.abs(i) * -3, 5, 5), PAL.ape); } },
  'lump-grave': { w: 150, h: 170, draw: (b) => { shadow(b, 4, -58, 60, 14); cut(b, [[-46, -56], [46, -56], ...curve([[46, 20], [34, 56], [0, 70], [-34, 56], [-46, 20]])], '#aeb2ac', { w: 5.5, by: 9 }); ink(b, [[-20, 26], [20, 26]], 6); ink(b, [[-20, 6], [20, 6]], 6); cut(b, blob([[-60, -58], [-44, -36], [-18, -50], [6, -38], [30, -52], [56, -40], [62, -58]]), '#7f9a6a', { w: 4, by: 2 }); } },
  pillar: { w: 130, h: 180, draw: (b) => { shadow(b, 4, -70, 52, 15); cut(b, box(0, -4, 72, 132, 8), '#c0492f', { w: 5.5, by: 9 }); cut(b, box(0, 62, 96, 26, 6), '#f0c25a', { w: 5, by: 4 }); cut(b, box(0, -62, 92, 22, 6), '#8f4a34', { w: 5, by: 4 }); ink(b, [[-20, 36], [-4, 14], [-14, -2], [4, -24]], 0.1); } },
  broken: { w: 130, h: 180, draw: (b) => { shadow(b, 4, -70, 52, 15); cut(b, [[-36, -66], [36, -66], [36, -20], [18, -34], [6, -10], [-10, -30], [-36, -6]], '#c0492f', { w: 5.5, by: 6 }); cut(b, box(34, -70, 58, 20, 5), '#f0c25a', { w: 4.5, by: 3 }); } },
  sluice: { w: 150, h: 170, draw: (b) => { shadow(b, 4, -62, 60, 15); for (const s of [-1, 1]) cut(b, box(s * 48, 0, 20, 136, 5), '#8f4a34', { w: 5, by: 4 }); for (const y of [-40, -14, 12, 38]) cut(b, box(0, y, 80, 22, 3), '#c98a52', { w: 4.5, by: 4 }); cut(b, oval(0, 62, 18, 18), '#f0c25a', { w: 5, by: 3 }); } },
  wave: { w: 220, h: 400, scale: 1, draw: (b) => { cut(b, blob([[-110, -190], [-110, 190], [30, 196], [84, 150], [50, 100], [94, 40], [56, -20], [92, -80], [50, -130], [30, -194]]), '#58b2c4', { w: 7, by: 0 }); for (const y of [130, 20, -90]) ink(b, curve([[-60, y], [0, y + 22], [44, y]]), 9, '#eafaf7'); } },
  splash: { w: 260, h: 200, scale: 1.2, draw: (b) => { b.lay(b.shape(blob([[-120, -10], [-80, 60], [-20, 74], [50, 66], [116, 30], [104, -40], [30, -76], [-60, -64]])), '#74c6d2', 0.72); for (const [x, y] of [[-50, 20], [30, 30], [10, -30]] as const) ink(b, curve([[x - 24, y], [x, y + 9], [x + 24, y]]), 6, '#eafaf7'); } },
  'ring-foe': icon((b) => { b.lay(b.shape([[-15, 8], [15, 8], [0, -12]]), PAL.ox); b.lay(b.line([[-15, 8], [15, 8], [0, -12], [-15, 8]], 4), PAL.ink); }, 44, 36),
  warn: icon((b) => { cut(b, [[-7, 26], [8, 26], [4, -4], [-3, -4]], '#ffdf4d', { w: 4, by: 2 }); cut(b, oval(0, -16, 7, 7), '#ffdf4d', { w: 4, by: 2 }); }, 40, 72), star: icon((b) => { const p: Pt[] = Array.from({ length: 10 }, (_, i) => { const a = (i / 10) * Math.PI * 2 + 0.3, q = i % 2 ? 13 : 29; return [Math.cos(a) * q, Math.sin(a) * q]; }); cut(b, p, '#fff1b0', { w: 4, by: 0 }); }, 70, 70),
  puff: icon((b) => { flat(b, blob([[-22, -8], [-20, 12], [0, 20], [20, 10], [23, -8], [4, -16]]), '#fff6e2'); }, 60, 50), mark: icon((b) => { b.lay(b.cut(b.shape(oval(0, 0, 40, 20)), b.shape(oval(0, 0, 31, 13))), '#e8613c'); }, 90, 48),
  dizzy: icon((b) => { for (const [x, y] of [[-20, 0], [2, 8], [22, 0]] as const) cut(b, oval(x, y, 7, 7), '#ffdf4d', { w: 3.4, by: 2 }); }, 70, 34), cone: icon((b) => cone(b)), heart: icon((b) => cut(b, blob([[0, -22], [-22, 0], [-20, 18], [-8, 21], [0, 11], [8, 21], [20, 18], [22, 0]]), '#e8513c', { w: 4.5 })),
  'i-ox': icon((b) => { cut(b, blob([[-20, -10], [-16, 22], [14, 24], [22, 0], [20, -16], [0, -22]]), '#5a2a2a', { by: 4 }); ink(b, [[-28, -26], [-20, -18]], 6); ink(b, [[28, -26], [22, -20]], 6); ink(b, [[0, -30], [0, -24]], 6); }), 'i-crow': icon((b) => { for (const s of [12, 22, 32]) b.lay(b.meet(b.cut(b.shape(oval(-18, 0, s, s)), b.shape(oval(-18, 0, s - 6, s - 6))), b.shape([[-18, 0], [30, 26], [30, -26]])), PAL.ink); cut(b, [[-28, 8], [-8, 2], [-28, -10]], '#f2a51e', { w: 4, by: 2 }); }), 'i-ape': icon((b) => { cut(b, oval(6, 0, 17, 16), '#e8613c', { by: 4 }); ink(b, [[-30, 14], [-16, 10]], 5); ink(b, [[-32, 0], [-18, 0]], 5); ink(b, [[-30, -14], [-16, -10]], 5); }), 'i-otter': icon((b) => { for (const [x, y, k] of [[-14, -4, 1], [12, 8, 1.2], [8, -18, 0.8]] as const) cut(b, move(blob([[0, 16], [10, -2], [0, -11], [-10, -2]]), x, y, k), '#58b2c4', { w: 4, by: 3 }); }), 'i-own': icon((b) => { const p = box(0, 0, 12, 64, 5); cut(b, move(p, 0, 0, 1, -0.7), PAL.wood, { by: 3 }); }),
  walk: icon((b) => { for (const [x, y, t] of [[-12, -10, 0.3], [12, 12, 0.3]] as const) { cut(b, oval(x, y, 9, 14, -t), PAL.wood, { w: 4, by: 2 }); } }), chisel: icon((b) => { cut(b, move(box(0, -14, 14, 30, 5), 0, 0, 1, -0.6), PAL.wood, { by: 3 }); cut(b, move([[-7, 2], [7, 2], [5, 28], [-7, 22]], 0, 0, 1, -0.6), '#c9d2d6', { by: 3 }); }), lacquer: icon((b) => { cut(b, box(0, -10, 38, 30, 8), PAL.ox, { by: 4 }); cut(b, oval(0, 6, 19, 8), '#7a1f1c', { w: 4, by: 0 }); cut(b, move(box(0, 0, 8, 34, 3), 12, 16, 1, -0.5), PAL.wood, { w: 3.6, by: 2 }); }),
  back: icon((b) => { ink(b, [[14, 18], [-12, 0], [14, -18]], 11); }), pause: icon((b) => { for (const s of [-1, 1]) cut(b, box(s * 10, 0, 11, 34, 4), PAL.ink, { w: 0, by: 0 }); }), lock: icon((b) => { b.lay(b.cut(b.shape(oval(0, 8, 14, 16)), b.shape(oval(0, 8, 8, 10))), PAL.ink); cut(b, box(0, -8, 38, 28, 6), PAL.ape, { by: 3 }); }), badge: icon((b) => { cut(b, oval(0, 0, 25, 25), '#f6c945', { by: 4 }); for (const [x, y, c] of [[-8, 8, PAL.ox], [8, 8, PAL.crow], [-8, -8, PAL.otter], [8, -8, PAL.ape]] as const) flat(b, oval(x, y, 7.5, 7.5), c); }), arrow: icon((b) => { cut(b, [[-26, -9], [4, -9], [4, -22], [28, 0], [4, 22], [4, 9], [-26, 9]], '#ffdf4d', { by: 3 }); }), sign: icon((b) => { cut(b, box(0, -8, 9, 48, 3), '#8f4a34', { w: 4, by: 2 }); cut(b, box(0, 10, 50, 26, 5), '#c98a52', { w: 4, by: 3 }); }), table: icon((b) => { cut(b, box(0, 4, 54, 16, 5), '#c98a52', { by: 3 }); for (const s of [-1, 1]) cut(b, box(s * 19, -14, 8, 22, 2), '#8f4a34', { w: 3.6, by: 2 }); for (const x of [-14, 4, 18]) cut(b, oval(x, 15, 6, 4), '#fff3dc', { w: 3, by: 1 }); }),
  loop: { w: 420, h: 40, draw: (b) => { ink(b, curve([[196, 16], [150, -10], [0, -15], [-150, -10], [-190, 8]]), 8); cut(b, [[-206, 0], [-196, 19], [-178, 4]], PAL.ink, { w: 2, by: 0 }); } },
  veil: { w: 1500, h: 1900, scale: 0.16, draw: (b) => { b.lay(b.all(), (x, y) => { const d = Math.hypot(x, y); return [214, 224, 230, Math.max(0, Math.min(0.97, (d - 210) / 190))]; }); } },
  title: { w: 720, h: 1280, scale: 1, draw: opening },
};
for (const c of ['ox', 'crow', 'ape', 'otter'] as Clan[]) for (const e of ['', 'elder-']) { ITEMS[`${e}${c}`] = { w: 150, h: 160, draw: (b) => beast(b, c, { elder: !!e }) }; ITEMS[`${e}${c}-up`] = { w: 150, h: 160, draw: (b) => beast(b, c, { elder: !!e, up: true }) }; }
for (const [i, c] of (['ox', 'crow', 'ape', 'otter'] as Clan[]).entries()) ITEMS['folk-' + c] = { w: 120, h: 150, draw: (b) => beast(b, c, { bare: true, cloth: ['#7f9fc4', '#b58ab0', '#8fb27a', '#d9a45f'][i] }) };
for (const f of ['ox', 'crow', 'ape', 'otter', 'oxape', 'crowotter', 'own', 'none']) ITEMS['face-' + f] = { w: 104, h: 104, draw: (b) => mask(b, f, 0, -2, 1) };
for (const f of ['ox', 'crow', 'ape', 'otter', 'oxape', 'crowotter', 'own']) ITEMS['ring-' + f] = { w: 100, h: 54, draw: (b) => { b.lay(b.shape(oval(0, 0, 48, 25)), PAL.ink, 0.55); b.erase(b.shape(oval(0, 0, 37, 15))); b.lay(b.cut(b.shape(oval(0, 0, 45, 22)), b.shape(oval(0, 0, 39, 17))), light(COLOR[f], 0.3)); } };
for (const [i, g] of (Object.keys(LAND) as Ground[]).entries()) ITEMS['ground-' + g] = { w: GW, h: GH, scale: 0.6, draw: (b) => ground(b, g, i + 1) };

function opening(b: Brush): void {
  // A hill at dusk, a path up, four masks hanging in the sky like moons.
  b.lay(b.all(), { from: '#f8d58c', to: '#ef8f5c', a: [0, 640], b: [0, -100] }); b.lay(b.shape(oval(0, 250, 210, 210)), '#fff0b8');
  const hill = (pts: Pt[], c: string, w = 7): void => { const p = [...curve(pts), [420, -660] as Pt, [-420, -660] as Pt]; cut(b, p, c, { w, by: 0 }); }; hill([[-420, 60], [-220, 150], [-40, 60], [180, 170], [420, 40]], '#c0587a'); hill([[-420, -60], [-240, 10], [0, -70], [220, 20], [420, -90]], '#7a4a86'); hill([[-420, -210], [-200, -150], [60, -200], [260, -130], [420, -190]], '#3f4f7d');
  const way = curve([[-60, -660], [90, -470], [-70, -330], [30, -196]]); b.lay(b.line(way, (t) => 150 - 118 * t), '#e9c98c'); hill([[-420, -420], [-300, -380], [-200, -470], [-160, -680]], '#2f3a5f'); hill([[160, -690], [230, -500], [320, -420], [420, -440]], '#2f3a5f');
  const r = dice(9); for (let i = 0; i < 16; i++) { const s = i % 2 ? 1 : -1, x = s * (210 + r() * 150), y = -230 - r() * 190; cut(b, [[x - 24, y], [x, y + 74 + r() * 26], [x + 24, y]], '#2c5a5c', { w: 4.5, by: 5 }); }
}

const PLATES: Record<string, (b: Brush, w: number, h: number) => void> = {
  main: (b, w, h) => slab(b, w, h, PAL.ox), side: (b, w, h) => slab(b, w, h, PAL.paper), wood: (b, w, h) => { slab(b, w, h, '#d79a5e'); for (let y = -h / 2 + 26; y < h / 2 - 14; y += 34) b.lay(b.line([[-w / 2 + 16, y], [w / 2 - 16, y + 2]], 2.4), '#a8683c', 0.55); }, paper: (b, w, h) => slab(b, w, h, '#fff6e4', 26), dim: (b, w, h) => slab(b, w, h, '#cdbfae'),
  slot: (b, w, h) => { const p = box(0, 0, w - 8, h - 8, 18); cut(b, p, '#fff0d0', { w: 4.5, by: 4, shade: 0.12 }); }, lit: (b, w, h) => { const p = box(0, 0, w - 8, h - 8, 18); cut(b, p, '#ffdf7a', { w: 6, by: 4, shade: 0.12 }); }, shut: (b, w, h) => { const p = box(0, 0, w - 8, h - 8, 18); cut(b, p, '#b9b0b6', { w: 4.5, by: 4, shade: 0.12 }); }, bar: (b, w, h) => { flat(b, box(0, 0, w, h, h / 2), PAL.ink); flat(b, box(0, 0, w - 8, h - 8, h / 2), '#6d5f6b'); },
  bubble: (b, w, h) => { const p = box(0, 6, w - 10, h - 22, 22); cut(b, [...p.slice(0, 27), [-14, -h / 2 + 11], [0, -h / 2 + 2], [12, -h / 2 + 11], ...p.slice(27)] as Pt[], '#fffaf0', { w: 4.5, by: 0 }); }, focus: (b, w, h) => { b.lay(b.cut(b.shape(box(0, 0, w - 2, h - 2, 22)), b.shape(box(0, 0, w - 13, h - 13, 17))), '#ffd93b'); b.lay(b.line([...box(0, 0, w - 2.5, h - 2.5, 22), [w / 2 - 1.2, h / 2 - 22]], 2.4), PAL.ink); },
  dish: (b, w) => { b.lay(b.shape(oval(0, 0, w / 2 - 4, w / 2 - 4)), '#fffaf0', 0.35); b.lay(b.cut(b.shape(oval(0, 0, w / 2 - 3, w / 2 - 3)), b.shape(oval(0, 0, w / 2 - 10, w / 2 - 10))), PAL.ink); }, knob: (b, w) => cut(b, oval(0, 0, w / 2 - 5, w / 2 - 5), '#fff0d0', { w: 6, by: 6, shade: 0.16 }),
  round: (b, w) => { cut(b, oval(0, 0, w / 2 - 5, w / 2 - 5), '#fff0d0', { w: 6, by: 6, shade: 0.16 }); }, 'round-lit': (b, w) => { cut(b, oval(0, 0, w / 2 - 5, w / 2 - 5), '#ffdf7a', { w: 8, by: 6, shade: 0.16 }); }, 'round-act': (b, w) => { cut(b, oval(0, 0, w / 2 - 5, w / 2 - 5), '#f39a3d', { w: 6, by: 7 }); },
};
function slab(b: Brush, w: number, h: number, color: string, r = 20): void { const p = box(0, 3, w - 9, h - 15, r); flat(b, move(p, 0, -7), PAL.ink); rim(b, move(p, 0, -6), 5); b.lay(b.shape(p), color); b.lay(b.meet(b.shape(p), b.shape(box(0, h / 2 - 11, w - 34, 7, 3))), light(color, 0.45), 0.8); rim(b, p, 5); }

const ready = new Set<string>();
/** Makes the named pictures, a few at a time so that the screen stays alive; `step` hears how far it is. */
export async function prepare(ctx: Ctx, names: string[], step?: (part: number) => void): Promise<void> {
  const list = names.filter((n) => !ready.has(n) && !FILES.includes(n)), tool = paint(ctx);
  for (const [i, n] of list.entries()) {
    const it = ITEMS[n], b = new Brush(it.w, it.h, it.scale ?? 1.6);
    it.draw(b); tool.write(n, b.done(), { width: it.w, height: it.h }); ready.add(n); step?.((i + 1) / list.length);
    if (i % 4 === 3 || it.w > 300) await ctx.time.wait(0.001);
  }
}
/** All but the large grounds, which are painted when one goes there. */
export const ALL = Object.keys(ITEMS).filter((n) => !n.startsWith('ground-'));
export const sizeOf = (name: string): { w: number; h: number } => ITEMS[name];
/** Plates that come as files are cut in nine, so that one file serves every size. */
export const nine = (kind: string): Nine | undefined => (FILES.includes('plate-' + kind) ? { image: 'plate-' + kind, inset: 48, scale: 0.5 } : undefined);
export function plate(ctx: Ctx, kind: string, w: number, h: number): string {
  const name = `plate-${kind}-${w}x${h}`;
  if (!ready.has(name)) { const b = new Brush(w, h, w * h > 200000 ? 1 : 1.6); PLATES[kind](b, w, h); paint(ctx).write(name, b.done(), { width: w, height: h }); ready.add(name); }
  return name;
}
export const IMAGES: Record<string, string> = Object.fromEntries(FILES.map((n) => [n, `img/${n}.png`]));
