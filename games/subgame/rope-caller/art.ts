// Everything that is seen: puppets cut from painted cardboard, held together with brass pins. A drawn picture with the
// same name in PICTURES takes the place of the painted one.
import type { Ctx } from '../../../engine/api/core';
import { paint, type PixelData } from '../../../engine/api/paint';
import { Pic, both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, poly, rgb, ringed, soft, type RGB, type Shape } from './brush';
import { PAL } from './look';

export const PICTURES: Record<string, string> = {};
type P = [number, number];
const EDGE = '#f8ecd0', BOARD = '#a87a48', DARK = '#33262c';

/** Gouache on card: uneven colour, the ribs of the cardboard faintly through it. */
const gouache = (color: string, rib = 0.05) => { const c = rgb(color); return (x: number, y: number): [number, number, number] => { const m = 1 + (soft(x * 0.05 + 3, y * 0.05) - 0.5) * 0.16 + (noise(x * 0.7, y * 0.7) - 0.5) * 0.05 + (Math.sin(x * 1.05) > 0.55 ? -rib : 0); return c.map((v) => Math.max(0, Math.min(255, v * m))) as RGB; }; };
/** One cut piece: its shadow, its thickness, the unpainted rim, the paint. */
function card(p: Pic, s: Shape, color: string, rim = 3, thick = 3): void { if (thick) p.shadow(s, 3, 6, 5, 0.25, '#3a2418'); if (thick) p.fill(move(grow(s, rim), 1.2, thick), BOARD); if (rim) p.fill(grow(s, rim), EDGE); p.fill(s, gouache(color)); }
const pin = (p: Pic, x: number, y: number, r = 5): void => { p.fill(circle(x, y + 1.2, r + 0.8), '#7a5a20', 0.8); p.fill(circle(x, y, r), '#e2b64a'); p.fill(circle(x - r * 0.3, y - r * 0.3, r * 0.35), '#fff4c8'); };

// ───────── People ─────────

export interface Look { skin: string; hair: string; cut: number; shirt: string; trousers: string; hat: number; hatc: string; wide: number; beard?: number; glasses?: boolean; brow?: string; apron?: string; stripe?: string }
const SK = ['#f0c39a', '#e2a878', '#c98a5c', '#f6d2b0', '#a86e48'], HA = ['#3a2a28', '#7a4a2a', '#c8a05a', '#d8d2c8', '#8a3a24', '#5a5a64'];
/** Our eight: the twins Ping and Wen, Aunt Six, Lao Qin, the barber, Xiaowu, the silent one, Adun at the end. */
export const OURS: Look[] = [
  { skin: SK[0], hair: HA[0], cut: 0, shirt: '#e9b23a', trousers: '#39537a', hat: 0, hatc: '#d8452e', wide: 0.95 }, { skin: SK[0], hair: HA[0], cut: 0, shirt: '#e9b23a', trousers: '#39537a', hat: 0, hatc: '#2a7f86', wide: 0.95 }, { skin: SK[3], hair: HA[5], cut: 2, shirt: '#e9b23a', trousers: '#7a4a5a', hat: 0, hatc: '#fff4e0', wide: 1.1, apron: '#fff4e0' },
  { skin: SK[1], hair: HA[0], cut: 1, shirt: '#e9b23a', trousers: '#4a5a4a', hat: 2, hatc: '#4a5a6a', wide: 1.05, beard: 1 }, { skin: SK[3], hair: HA[1], cut: 3, shirt: '#e9b23a', trousers: '#5a3a4a', hat: 0, hatc: '#d8452e', wide: 0.88, beard: 2 }, { skin: SK[1], hair: HA[0], cut: 4, shirt: '#e9b23a', trousers: '#2a3a5a', hat: 0, hatc: '#d8452e', wide: 0.82 },
  { skin: SK[3], hair: HA[3], cut: 1, shirt: '#e9b23a', trousers: '#4a4a5a', hat: 0, hatc: '#d8452e', wide: 0.92, glasses: true }, { skin: SK[0], hair: HA[1], cut: 5, shirt: '#e9b23a', trousers: '#6a4a3a', hat: 0, hatc: '#d8452e', wide: 1.34 },
];
interface Kit { shirt: string; trousers: string; hat: number; hatc: string; wide: number; apron?: string; stripe?: string; old?: boolean }
export const KITS: Kit[] = [
  { shirt: '#f4ece0', trousers: '#8a7a70', hat: 1, hatc: '#fffaf0', wide: 1.24, apron: '#fffaf0' }, { shirt: '#3a6a4a', trousers: '#2a4a3a', hat: 2, hatc: '#2f5a40', wide: 1 }, { shirt: '#5a5058', trousers: '#3a3438', hat: 0, hatc: '#c8502e', wide: 1.16, apron: '#7a4a2a' }, { shirt: '#f0ece0', trousers: '#2a4a7a', hat: 3, hatc: '#2a4a7a', wide: 1.02, stripe: '#2a4a7a' },
  { shirt: '#7a5a8a', trousers: '#4a4050', hat: 4, hatc: '#4a3a5a', wide: 0.92 }, { shirt: '#c8402e', trousers: '#3a3a44', hat: 5, hatc: '#e0a02a', wide: 1.08, stripe: '#f0d040' }, { shirt: '#a86a3a', trousers: '#5a4a3a', hat: 0, hatc: '#5a8a3a', wide: 1.18, apron: '#5a7a4a' }, { shirt: '#b8483a', trousers: '#3a4a3a', hat: 3, hatc: '#3a6a4a', wide: 1.1, stripe: '#2f2a2a' },
  { shirt: '#4a6a9a', trousers: '#34486a', hat: 2, hatc: '#34486a', wide: 1.0 }, { shirt: '#6a8a5a', trousers: '#6a5a40', hat: 4, hatc: '#c8a05a', wide: 1.04 }, { shirt: '#2b3556', trousers: '#2b3556', hat: 0, hatc: '#e9b23a', wide: 1.12, stripe: '#e9b23a' }, { shirt: '#8a7a68', trousers: '#5a5048', hat: 1, hatc: '#8a7a68', wide: 1.06, old: true },
];
export function foe(t: number, i: number): Look {
  const k = KITS[t], h = (i * 5 + t * 3) % 8; return { skin: SK[(i + t) % 5], hair: k.old ? HA[3] : HA[(i * 2 + t) % 6], cut: [0, 1, 3, 2, 5, 4, 0, 2][h], shirt: k.shirt, trousers: k.trousers, hat: k.hat, hatc: k.hatc, wide: k.wide * [1, 0.92, 1.08, 0.96, 1.05, 0.9, 1.0, 1.12][(i + t) % 8], beard: [0, 1, 0, 2, 3, 0, 1, 0][(h + t) % 8] && (h % 3 !== 0) ? [0, 1, 0, 2, 3, 0, 1, 0][(h + t) % 8] : k.old ? 3 : 0, glasses: h === 5, apron: k.apron, stripe: k.stripe };
}
/** Faces: 0 waiting, 1 breathing in, 2 straining, 3 looking over, 4 glad, 5 sorry, 6 calling. They look to the left; mirror them for our side. */
export function head(l: Look, face: number): Pic {
  const p = new Pic(130, 150, 1.5), w = 36 + (l.wide - 1) * 24, red = face === 2 ? mix(l.skin, '#e0452e', 0.42) : face === 6 ? mix(l.skin, '#e0452e', 0.2) : l.skin, big = face === 2 ? 5 : 0;
  if (l.cut === 2) card(p, circle(24, -18, 20), l.hair, 2.5, 2); if (l.cut === 5) card(p, oval(6, 8, w + 9, 44), l.hair, 2.5, 2);
  const skull = join([oval(0, 6, w + big, 41), ...(face === 2 ? [circle(-w * 0.55, 20, 21)] : [])], 10); card(p, skull, red); p.fill(circle(w - 4, 8, 8), gouache(mix(red, '#8a4a30', 0.2)));
  // Hair.
  const top = both(grow(oval(0, 6, w, 41), 3), l.cut === 1 ? join([box(w * 0.55, -6, w, 46, 10), box(0, -36, 100, 14)]) : box(6, -30, 120, l.cut === 3 ? 34 : 42)); if (l.cut !== 1 || l.hat === 0) p.fill(top, gouache(l.hair, 0)); if (l.cut === 3) p.fill(poly(curve([[-w - 6, -20], [-w + 6, -44], [10, -50], [w, -34], [0, -28]], 5)), gouache(l.hair, 0)); if (l.cut === 4) for (let i = 0; i < 5; i++) p.fill(poly([[-22 + i * 11, -30], [-30 + i * 13, -52 - (i % 2) * 5], [-12 + i * 11, -32]], 2), gouache(l.hair, 0));
  // Hats: 0 headband, 1 baker's cap or flat cap, 2 peaked cap, 3 woollen cap, 4 brimmed hat, 5 helmet.
  if (l.hat === 0) { p.fill(both(box(0, -17, 130, 11), grow(oval(0, 6, w, 41), 3)), gouache(l.hatc)); p.fill(poly([[w - 2, -18], [w + 20, -30], [w + 14, -14], [w + 22, -4]], 2), gouache(l.hatc)); } if (l.hat === 1) card(p, join([box(2, -28, w * 1.9, 16, 5), oval(2, -44, w + 6, 18)], 6), l.hatc, 2.5, 2); if (l.hat === 2) { card(p, both(oval(3, -26, w + 6, 30), box(0, -44, 130, 44)), l.hatc, 2.5, 2); card(p, poly([[-w + 4, -26], [-w - 20, -17], [-w + 16, -18]], 3), mix(l.hatc, '#000000', 0.3), 1.5, 0); p.fill(circle(-w * 0.35, -38, 5), '#e9c04a'); }
  if (l.hat === 3) { card(p, both(oval(2, -20, w + 4, 38), box(0, -44, 130, 44)), l.hatc, 2.5, 2); p.fill(both(box(0, -24, 130, 11), oval(2, -20, w + 5, 38)), gouache(mix(l.hatc, '#ffffff', 0.35))); p.fill(circle(4, -60, 7), gouache('#fff2dc')); } if (l.hat === 4) { card(p, both(oval(2, -30, w - 4, 30), box(0, -50, 130, 42)), l.hatc, 2.5, 2); card(p, oval(0, -26, w + 24, 8), l.hatc, 2, 2); } if (l.hat === 5) { card(p, both(oval(2, -18, w + 7, 40), box(0, -44, 130, 46)), l.hatc, 2.5, 2); card(p, box(-2, -20, w * 2 + 26, 9, 4), mix(l.hatc, '#ffffff', 0.25), 2, 1); p.fill(box(0, -46, 9, 24, 3), '#fff2b8'); }
  // The face.
  const ex = [-w * 0.62, -w * 0.02], ey = 2, ln = (pts: P[], r: number, c = DARK): void => { p.fill(line(curve(pts, 5, false), r), c); };
  if (l.glasses) for (const x of ex) p.fill(ringed(circle(x, ey, 11), 1.6), '#4a4a58');
  ex.forEach((x, i) => {
    if (face === 2) { ln([[x - 8, ey - 6], [x, ey], [x - 8, ey + 5]].map(([a, b]) => [a + (i ? 4 : 2), b]) as P[], 2.6); ln([[x - 9, ey - 13], [x + 7, ey - 8 - i * 6]], 3, mix(l.hair, DARK, 0.4)); return; } if (face === 4) { ln([[x - 7, ey + 3], [x, ey - 5], [x + 7, ey + 3]], 2.6); return; }
    p.fill(oval(x, ey, 7.5, face === 1 ? 9.5 : 8.5), '#fffdf6'); const lx = face === 3 ? -4 : face === 5 ? 1 : -1.5, ly = face === 5 ? 3 : face === 1 ? -2 : 0; p.fill(circle(x + lx, ey + ly, 4.2), DARK); if (face === 3) { p.fill(both(box(x, ey - 8, 20, 9), oval(x, ey, 8.5, 9.5)), gouache(red)); ln([[x - 9, ey - 16], [x + 7, ey - 11]], 2.8, mix(l.hair, DARK, 0.4)); } else ln([[x - 7, ey - 14 - (face === 1 ? 5 : 0) + (face === 5 && i ? 0 : 0)], [x + 7, ey - 14 - (face === 1 ? 5 : 0) + (face === 5 ? (i ? 5 : -5) : 0)]], 2.6, mix(l.hair, DARK, 0.4));
  });
  p.fill(oval(-w * 0.42, 14, 8, 6.5), gouache(mix(red, '#c0452e', 0.28))); const mx = -w * 0.4, my = 31; if (l.beard === 1) p.fill(poly(curve([[mx - 17, my - 4], [mx, my - 11], [mx + 18, my - 4], [mx, my - 3]], 5)), gouache(l.hair, 0)); if (l.beard === 2) { ln([[mx - 18, my - 8], [mx - 6, my - 6], [mx, my - 8], [mx + 6, my - 6], [mx + 18, my - 9]], 2.6, l.hair); } if (l.beard === 3) p.fill(both(oval(-2, 32, w + 1, 26), box(0, 44, 130, 38)), gouache(l.hair, 0));
  if (face === 0) ln([[mx - 8, my], [mx + 8, my]], 2.4); if (face === 1) p.fill(oval(mx, my, 4.5, 5.5), '#7a2a2a'); if (face === 2) { p.fill(box(mx, my + 1, 24, 12, 5), DARK); p.fill(box(mx, my + 1, 20, 8, 3), '#fffaf0'); for (const d of [-5, 0, 5]) p.fill(box(mx + d, my + 1, 1.4, 8), DARK, 0.6); } if (face === 3) ln([[mx - 10, my + 1], [mx, my + 2], [mx + 9, my - 4]], 2.4); if (face === 4) { p.fill(both(oval(mx, my - 3, 15, 15), box(mx, my + 8, 40, 22)), '#7a2a2a'); p.fill(both(oval(mx, my + 10, 9, 5), oval(mx, my - 3, 15, 15)), '#e07a6a'); } if (face === 5) ln([[mx - 9, my + 5], [mx, my - 1], [mx + 9, my + 5]], 2.6); if (face === 6) { p.fill(oval(mx - 1, my + 2, 14, 16), '#6a2024'); p.fill(oval(mx, my + 11, 8, 5), '#e07a6a'); p.fill(both(box(mx, my - 10, 20, 7), oval(mx - 1, my + 2, 14, 16)), '#fffaf0'); }
  return p;
}
export const W = 118, H = 140;
export function torso(l: Look): Pic {
  const p = new Pic(170, 160, 1.4), w = 40 * l.wide, s = poly(curve([[-w * 0.92, -52], [0, -60], [w * 0.92, -52], [w * 1.02, 0], [w * 0.95, 54], [0, 60], [-w * 0.95, 54], [-w * 1.02, 0]], 5)); card(p, s, l.shirt, 3, 4);
  if (l.stripe) for (let y = -36; y < 60; y += 24) p.fill(both(box(0, y, 200, 9), s), gouache(l.stripe)); if (l.apron) { const a = both(join([box(-w * 0.2, 14, w * 1.5, 84, 12), box(-w * 0.2, -36, w * 0.8, 40, 8)]), grow(s, -2)); p.fill(a, gouache(l.apron)); p.fill(both(ringed(a, 1.2), s), '#8a7050', 0.35); p.fill(line([[w * 0.5, -6], [w * 0.95, -12]], 2.4), gouache(l.apron)); }
  pin(p, 0, -44); pin(p, 0, 50); return p;
}
export function limb(kind: 'arm' | 'leg', l: Look): Pic {
  if (kind === 'arm') { const p = new Pic(44, 130, 1.5), r = 11 + (l.wide - 1) * 8; card(p, line([[0, -48], [0, 6]], r, r - 1), mix(l.shirt, '#000000', 0.07), 2.5, 3); p.fill(line([[0, 8], [0, 34]], r - 4), EDGE); p.fill(line([[0, 6], [0, 34]], r - 5.5), gouache(l.skin)); card(p, circle(0, 42, 11), l.skin, 2, 1); for (const d of [-4, 1, 6]) p.fill(line([[-5, 37 + d], [6, 37 + d]], 0.9), mix(l.skin, '#5a2a18', 0.4), 0.7); pin(p, 0, -48, 4.5); return p; }
  const p = new Pic(72, 130, 1.5), r = 14 + (l.wide - 1) * 12; card(p, line([[0, -46], [0, 32]], r, r - 3), l.trousers, 2.5, 3); card(p, join([box(-6, 46, 42, 16, 7), box(2, 36, 22, 20, 4)], 4), '#4a3428', 2.5, 2); pin(p, 0, -46, 4.5); return p;
}

// ───────── Places ─────────

const V = (y: number, a: string, b: string, h: number): ((x: number, q: number) => [number, number, number]) => { const p = rgb(a), r = rgb(b); return (x, q) => { const t = Math.max(0, Math.min(1, (q - y) / h)), m = 1 + (soft(x * 0.012, q * 0.02) - 0.5) * 0.09 + (noise(x * 0.5, q * 0.5) - 0.5) * 0.03; return [0, 1, 2].map((i) => (p[i] + (r[i] - p[i]) * t) * m) as RGB; }; };
const hill = (y: number, a: number, f: number, s: number, deep = 260): Shape => { const l: P[] = []; for (let x = -720; x <= 720; x += 30) l.push([x, y - Math.sin(x * f + s) * a - Math.sin(x * f * 2.3 + s * 3) * a * 0.35]); return poly([...l, [760, y + deep], [-760, y + deep]]); };
function tree(p: Pic, x: number, y: number, s: number, c: string, pine = false): void { card(p, line([[x, y], [x, y - 50 * s]], 6 * s), '#7a5230', 2, 2); if (pine) for (let i = 0; i < 3; i++) card(p, poly([[x - (52 - i * 11) * s, y - (34 + i * 34) * s], [x + (52 - i * 11) * s, y - (34 + i * 34) * s], [x, y - (92 + i * 36) * s]], 3), mix(c, '#ffffff', i * 0.06), 2.5, 2); else card(p, join([circle(x, y - 90 * s, 40 * s), circle(x - 30 * s, y - 68 * s, 28 * s), circle(x + 32 * s, y - 70 * s, 30 * s)], 8), c, 3, 3); }
function house(p: Pic, x: number, y: number, w: number, h: number, wall: string, roof: string): void { card(p, box(x, y - h / 2, w, h, 2), wall, 2.5, 3); card(p, poly([[x - w * 0.62, y - h + 4], [x + w * 0.62, y - h + 4], [x + w * 0.4, y - h - w * 0.36], [x - w * 0.4, y - h - w * 0.36]], 2), roof, 2.5, 3); p.fill(box(x - w * 0.22, y - h * 0.62, w * 0.2, h * 0.26, 2), '#4a5a6a'); p.fill(box(x + w * 0.2, y - h * 0.34, w * 0.22, h * 0.66, 2), mix(roof, '#3a2018', 0.4)); }
function flags(p: Pic, y: number, sag: number, seed: number): void { const c = ['#d8452e', '#fff4e0', '#e9b23a', '#2a7f86'], at = (x: number): number => y + sag * (1 - ((((x + 720) % 480) / 240 - 1) ** 2)) ; for (let x = -720; x < 720; x += 6) p.fill(line([[x, at(x)], [x + 6, at(x + 6)]], 1.6), '#6a4a34'); for (let i = 0, x = -700; x < 710; x += 44, i++) card(p, poly([[x - 15, at(x) + 2], [x + 15, at(x) + 2], [x, at(x) + 36]], 1), c[(i + seed) % 4], 2, 2); }
function crowd(p: Pic, y: number, dim: string): void { for (let i = 0; i < 34; i++) { const x = -700 + i * 42 + ((i * 37) % 17), h = 26 + ((i * 53) % 16), c = ['#c86a4a', '#5a8a8a', '#d8a84a', '#8a6a8a', '#6a8a5a', '#e0d0b0'][(i * 7) % 6]; card(p, join([oval(x, y + 6, 21, 26)], 4), mix(c, dim, 0.35), 2, 2); card(p, circle(x, y - h * 0.55, 13), mix(SK[(i * 3) % 5], dim, 0.25), 2, 1); p.fill(both(circle(x, y - h * 0.55, 13.5), box(x, y - h * 0.55 - 10, 30, 12)), gouache(mix(HA[(i * 5) % 6], dim, 0.3), 0)); } }
export const PLACES = ['mud', 'sand', 'clearing', 'rails', 'field'];
function place(n: string): Pic {
  const p = new Pic(1440, 720, 1), sky: Record<string, [string, string]> = { mud: ['#a8d4dc', '#f6e8c0'], sand: ['#8cc8dc', '#e8f0dc'], clearing: ['#c8d8c0', '#eef0dc'], rails: ['#f0c890', '#fbe8c4'], field: ['#94c0e0', '#f0ecd4'] }; p.fill(box(0, 0, 1440, 720), V(-360, sky[n][0], sky[n][1], 420));
  const cloud = (x: number, y: number, s: number): void => card(p, join([circle(x, y, 28 * s), circle(x - 34 * s, y + 9 * s, 20 * s), circle(x + 36 * s, y + 8 * s, 23 * s), box(x, y + 17 * s, 100 * s, 22 * s, 11 * s)], 6), '#fffaf0', 0, 3);
  if (n !== 'clearing') { cloud(-430, -230, 1.1); cloud(300, -262, 0.8); cloud(560, -190, 1.2); }
  if (n === 'mud') { card(p, hill(-30, 40, 0.006, 1), '#a8c088', 3, 3); card(p, hill(20, 26, 0.009, 4), '#7fa468', 3, 3); house(p, -470, 40, 120, 90, '#f4e4c4', '#c0523a'); house(p, -330, 50, 96, 70, '#e8c89c', '#7a8a9a'); house(p, 370, 44, 130, 84, '#f0dcc0', '#a84a34'); house(p, 520, 52, 100, 72, '#dfe4d8', '#c08a3a'); tree(p, -590, 60, 1.1, '#5a8a4a'); tree(p, 250, 58, 0.9, '#6a9a50'); flags(p, -190, 44, 0); crowd(p, 100, '#d8d0a0'); }
  if (n === 'sand') { p.fill(box(0, 30, 1440, 150), V(-40, '#3f9ab0', '#8ccfd0', 140)); for (let i = 0; i < 9; i++) card(p, poly(curve([[-700 + i * 170, 26 + (i % 3) * 22], [-650 + i * 170, 20 + (i % 3) * 22], [-600 + i * 170, 28 + (i % 3) * 22], [-650 + i * 170, 32 + (i % 3) * 22]], 4)), '#e8f6f0', 0, 0); const boat = (x: number, y: number, s: number, c: string): void => { card(p, poly([[x - 54 * s, y], [x + 54 * s, y], [x + 36 * s, y + 26 * s], [x - 36 * s, y + 26 * s]], 3), c, 2.5, 3); card(p, poly([[x - 4, y - 6], [x - 4, y - 96 * s], [x + 48 * s, y - 14 * s]], 2), '#fff4e0', 2.5, 3); }; boat(-360, -20, 1, '#d8452e'); boat(420, -6, 1.2, '#2a5a86'); boat(70, -30, 0.7, '#e9b23a'); flags(p, -200, 40, 1); crowd(p, 104, '#e8dcb0'); }
  if (n === 'clearing') { for (let i = 0; i < 15; i++) tree(p, -700 + i * 100, 10 + (i % 2) * 10, 1.5, '#a8bca4', true); for (let i = 0; i < 10; i++) tree(p, -680 + i * 152, 64, 1.9, '#5f8a68', true); for (let i = 0; i < 6; i++) { const x = -620 + i * 250; card(p, box(x, 112, 130, 30, 14), '#a87444', 3, 4); card(p, circle(x - 58, 112, 15), '#e8c890', 2, 1); p.fill(ringed(circle(x - 58, 112, 8), 1), '#a87444'); } }
  if (n === 'rails') { card(p, hill(-10, 30, 0.005, 2), '#d0a868', 3, 3); card(p, box(0, 58, 1500, 14), '#8a7a70', 2, 2); for (let x = -700; x < 720; x += 46) p.fill(box(x, 72, 24, 12, 2), '#7a5030'); const car = (x: number, c: string): void => { card(p, box(x, 4, 150, 76, 8), c, 3, 4); for (const d of [-48, 0, 48]) p.fill(box(x + d, -8, 32, 30, 4), '#fbe8b0'); for (const d of [-44, 44]) card(p, circle(x + d, 46, 15), '#4a4048', 2.5, 2); }; car(-420, '#2a7f86'); car(-252, '#2a7f86'); card(p, join([box(-560, 10, 90, 70, 8), box(-596, -4, 34, 40, 4), box(-590, -40, 16, 40, 3)]), '#3a3440', 3, 4); for (const d of [-590, -540]) card(p, circle(d, 46, 17), '#d8452e', 2.5, 2); house(p, 380, 44, 200, 100, '#f0dcc0', '#8a4a34'); flags(p, -196, 40, 2); crowd(p, 118, '#e8d0a0'); }
  if (n === 'field') { card(p, box(0, 20, 1500, 130, 0), '#e4d8bc', 3, 3); for (let x = -660; x < 700; x += 110) { p.fill(box(x, 0, 64, 46, 3), '#5a7a8a'); p.fill(box(x, 0, 4, 46), '#e4d8bc'); } card(p, box(0, -58, 1500, 20), '#a84a34', 2, 2); card(p, box(0, -108, 130, 90, 4), '#e4d8bc', 3, 3); card(p, circle(0, -110, 32), '#fffaf0', 3, 2); p.fill(line([[0, -110], [0, -132]], 2.6), DARK); p.fill(line([[0, -110], [15, -104]], 2.6), DARK); tree(p, -610, 76, 1.3, '#5f9a58'); tree(p, 620, 76, 1.3, '#5f9a58'); flags(p, -206, 46, 3); crowd(p, 106, '#d8d8c0'); }
  return p;
}
/** The ground runs past as the rope moves: two white lines, 480 units apart from the middle one. */
function ground(n: string): Pic {
  const p = new Pic(2400, 250, 0.85), c: Record<string, [string, string]> = { mud: ['#b08050', '#85583a'], sand: ['#ecd09a', '#d0a868'], clearing: ['#8f9a58', '#6f6a3c'], rails: ['#c8a478', '#96704c'], field: ['#9ab868', '#6f9450'] }, s = poly([[-1220, -96], [-600, -104], [0, -97], [600, -105], [1220, -96], [1220, 160], [-1220, 160]]); p.shadow(s, 0, -4, 8, 0.25); p.fill(grow(s, 4), EDGE); p.fill(s, V(-100, c[n][0], c[n][1], 220));
  for (const x of [-240, 0, 240]) card(p, poly([[x - 9, -96], [x + 9, -96], [x + 22, 124], [x - 22, 124]], 0), x ? '#fffaf0' : '#e8d8b8', 0, 0); for (let i = 0; i < 70; i++) { const x = -1180 + ((i * 337) % 2360), y = -70 + ((i * 71) % 180); if (n === 'mud' || n === 'sand') p.fill(oval(x, y, 10 + (i % 4) * 6, 3 + (i % 3)), mix(c[n][1], i % 2 ? '#ffffff' : '#3a2010', 0.14), 0.6); else p.fill(poly([[x - 7, y], [x - 2, y - 14 - (i % 3) * 4], [x + 1, y], [x + 6, y - 11], [x + 9, y]], 0), mix(c[n][0], i % 2 ? '#ffffff' : '#2a3010', 0.2), 0.8); }
  return p;
}

// ───────── Everything else ─────────

const O: Record<string, () => Pic> = {
  mist: () => { const p = new Pic(300, 200, 1); card(p, join([circle(-80, 20, 52), circle(-20, -18, 66), circle(60, 0, 58), circle(100, 34, 38), box(0, 50, 210, 40, 18)], 10), '#f2f0ea', 3, 3); return p; },
  cloth: () => { const p = new Pic(90, 130, 1.6); card(p, poly(curve([[-20, -48], [20, -48], [24, 30], [12, 50], [2, 32], [-12, 54], [-24, 26]], 4)), '#d8452e', 3, 4); card(p, box(0, -48, 50, 24, 8), '#b8382a', 3, 2); return p; },
  puff: () => { const p = new Pic(90, 70, 1.4); card(p, join([circle(-16, 6, 16), circle(6, -6, 19), circle(24, 8, 13)], 5), '#fffdf4', 0, 2); return p; },
  dust: () => { const p = new Pic(70, 50, 1.4); card(p, join([circle(-12, 6, 11), circle(6, 0, 14), circle(20, 8, 8)], 4), '#c89a68', 0, 1); return p; },
  clod: () => { const p = new Pic(26, 26, 1.6); card(p, poly([[-7, -5], [4, -8], [8, 3], [-2, 8]], 1), '#7a5030', 1.5, 1); return p; },
  gleam: () => { const p = new Pic(80, 80, 1.5); card(p, poly([[0, -32], [7, -7], [32, 0], [7, 7], [0, 32], [-7, 7], [-32, 0], [-7, -7]], 1), '#ffd23a', 3, 2); return p; },
  lung: () => { const p = new Pic(70, 70, 1.6); card(p, join([oval(-13, 6, 12, 21), oval(13, 6, 12, 21)], 2), '#e87a6a', 2.5, 2); p.fill(line([[0, -26], [0, -8], [-9, 2]], 3), '#fff4e0'); p.fill(line([[0, -8], [9, 2]], 3), '#fff4e0'); return p; },
  arm: () => { const p = new Pic(70, 70, 1.6); card(p, line(curve([[-22, 16], [2, 20], [18, 4], [6, -20]], 5, false), 9, 8), SK[0], 2.5, 2); card(p, circle(2, 6, 12), SK[0], 0, 0); card(p, circle(4, -24, 9), SK[0], 2, 1); return p; },
  wind: () => { const p = new Pic(70, 70, 1.6); for (const [y, l] of [[-12, 1], [2, 1.2], [16, 0.8]]) p.fill(line(curve([[-26, y], [6 * l, y], [20 * l, y - 6], [14 * l, y - 14], [6 * l, y - 9]], 5, false), 3.4), '#2a7f86'); return p; },
  badge: () => { const p = new Pic(56, 60, 1.6); card(p, poly([[-10, 4], [-15, 25], [-5, 19], [0, 6]], 1), '#d8452e', 1.5, 1); card(p, poly([[10, 4], [15, 25], [5, 19], [0, 6]], 1), '#d8452e', 1.5, 1); card(p, circle(0, -6, 16), '#e9b23a', 2, 2); p.fill(ringed(circle(0, -6, 10), 1.4), '#fff4c8'); return p; },
  medal: () => { const p = new Pic(60, 60, 1.6); const l: P[] = []; for (let i = 0; i < 20; i++) { const a = (i / 20) * 6.283, r = i % 2 ? 24 : 19; l.push([Math.cos(a) * r, Math.sin(a) * r]); } card(p, poly(l, 1), '#e9b23a', 2, 2); p.fill(circle(0, 0, 12), gouache('#fff4c8')); return p; },
  hole: () => { const p = new Pic(60, 60, 1.6); p.fill(ringed(circle(0, 0, 20), 2.5), '#b89a78', 0.8); return p; },
  watch: () => { const p = new Pic(110, 110, 1.5); card(p, circle(0, 4, 38), '#e9b23a', 3, 3); card(p, box(0, -42, 16, 14, 4), '#e9b23a', 2, 1); p.fill(circle(0, 4, 29), gouache('#fffaf0')); p.fill(line([[0, 4], [0, -16]], 3), DARK); p.fill(line([[0, 4], [13, 10]], 3), DARK); return p; },
  hammer: () => { const p = new Pic(110, 110, 1.5); card(p, line([[-24, 34], [12, -12]], 6), '#a87444', 2.5, 2); card(p, move(box(16, -18, 58, 26, 4), 0, 0, 38), '#6a6a74', 3, 3); return p; },
  horn: () => { const p = new Pic(110, 90, 1.5); card(p, poly([[-44, -32], [-44, 34], [20, 10], [20, -8]], 3), '#d8452e', 3, 3); card(p, box(30, 1, 24, 20, 5), '#e9b23a', 2.5, 2); p.fill(oval(-44, 1, 8, 30), gouache('#8a2a20')); return p; },
  lock: () => { const p = new Pic(60, 70, 1.5); p.fill(ringed(circle(0, -12, 14), 4), '#8a7050'); card(p, box(0, 12, 44, 34, 6), '#a88a60', 2.5, 2); p.fill(circle(0, 10, 5), DARK); return p; },
  balloon: () => { const p = new Pic(90, 120, 1.5); card(p, join([oval(0, -14, 32, 38), poly([[-7, 28], [7, 28], [0, 18]], 1)], 3), '#d8452e', 3, 3); p.fill(oval(-11, -28, 6, 11), '#ffffff', 0.5); return p; },
  sack: () => { const p = new Pic(120, 100, 1.5); card(p, poly(curve([[-42, 32], [-48, -8], [-26, -26], [26, -26], [48, -8], [42, 32], [0, 38]], 5)), '#f4e8cc', 3, 4); p.fill(line([[-18, -20], [18, -20]], 2.4), '#c0523a'); return p; },
  skip: () => { const p = new Pic(150, 190, 1.4); p.fill(line(curve([[-46, 0], [-66, -50], [0, -86], [66, -50], [46, 0]], 8, false), 3), '#c08a3a'); for (const s of [-1, 1]) card(p, box(s * 46, 10, 10, 26, 4), '#d8452e', 2, 1); return p; },
  gate: () => { const p = new Pic(900, 560, 1); for (const s of [-1, 1]) { card(p, box(s * 330, 60, 74, 420, 4), '#c8502e', 4, 6); card(p, box(s * 330, 262, 110, 34, 4), '#8a7a70', 4, 4); } card(p, poly([[-440, -150], [440, -150], [390, -230], [-390, -230]], 3), '#4a5a64', 5, 7); for (let x = -390; x < 400; x += 40) p.fill(line([[x * 0.92, -224], [x * 1.05, -156]], 3), '#33424c', 0.7); card(p, box(0, -124, 720, 40, 4), '#c8502e', 4, 5); card(p, box(0, -178, 220, 64, 4), '#f8e4b0', 4, 4); return p; },
  oldrope: () => { const p = new Pic(640, 260, 1.2), pts = curve([[-300, -100], [-160, 30], [0, 72], [160, 30], [300, -100]], 14, false); p.shadow(line(pts, 17), 4, 9, 8, 0.35); p.fill(line(pts, 19), '#6a4a28'); for (let i = 0; i < pts.length - 1; i++) { const [x, y] = pts[i], [a, b] = pts[i + 1], g = Math.atan2(b - y, a - x); for (const q of [0, 0.5]) { const u = x + (a - x) * q, v = y + (b - y) * q; p.fill(line([[u - Math.cos(g - 1) * 13, v - Math.sin(g - 1) * 13], [u + Math.cos(g - 1) * 13, v + Math.sin(g - 1) * 13]], 5), gouache('#c8a468')); } } return p; },
  board: () => { const p = new Pic(1300, 740, 1); p.fill(box(0, 0, 1300, 740), V(-370, '#e8c890', '#d0a468', 740)); for (let x = -640; x < 650; x += 9) p.fill(box(x, 0, 2, 740), '#a87a48', 0.13); return p; },
  poster: () => { const p = new Pic(1440, 720, 1); p.fill(box(0, 0, 1440, 720), V(-360, '#f2b84a', '#f8dc98', 720)); for (let i = 0; i < 18; i++) { const a = (i / 18) * 6.283, b = a + 0.17; p.fill(poly([[0, 40], [Math.cos(a) * 1200, 40 + Math.sin(a) * 1200], [Math.cos(b) * 1200, 40 + Math.sin(b) * 1200]]), gouache('#e8923a'), 0.55); } card(p, hill(210, 18, 0.007, 2), '#a86a3a', 5, 6); flags(p, -300, 40, 0); return p; },
  hand: () => { const p = new Pic(90, 100, 1.5); card(p, join([line([[-6, -34], [-2, 8]], 9), box(6, 22, 42, 34, 14), line([[14, 4], [16, 16]], 8), line([[26, 10], [26, 18]], 7)], 5), '#fffaf0', 3, 4); return p; },
  zap: () => { const p = new Pic(200, 170, 1.2); const l: P[] = []; for (let i = 0; i < 22; i++) { const a = (i / 22) * 6.283, r = i % 2 ? 1 : 0.68; l.push([Math.cos(a) * 92 * r, Math.sin(a) * 76 * r]); } card(p, poly(l, 1), '#fff4c8', 0, 4); return p; },
};
/** The rope in the colour of the breath that is left: grey, then more and more like wheat. The last one belongs to the others. */
const ROPES = ['#9a948c', '#b8a884', '#ccae6c', '#dcb050', '#f0b830', '#c09468'];
const cord = (c: string): Pic => { const p = new Pic(120, 26, 2), b = box(0, 0, 130, 18); p.fill(box(0, 2, 130, 18), mix(c, '#3a2010', 0.55)); p.fill(b, gouache(mix(c, '#5a3410', 0.28))); for (let x = -75; x < 90; x += 15) p.fill(both(line([[x - 5, 9], [x + 7, -9]], 5.6), b), gouache(mix(c, '#ffffff', 0.12))); return p; };
const MAKE: Record<string, () => Pic> = { ...O, ...Object.fromEntries(ROPES.map((c, i) => ['rope.' + i, () => cord(c)])), ...Object.fromEntries(PLACES.flatMap((n) => [['place.' + n, () => place(n)], ['ground.' + n, () => ground(n)]])) };
const look = (who: string, i: number): Look => (who === 'us' ? OURS[i] : who === 'them' ? { ...OURS[i], shirt: '#5f7fb8', hatc: '#2b3556', apron: OURS[i].apron && '#d8e0f0' } : foe(Number(who), i));
for (const who of ['us', 'them', ...KITS.map((_, i) => String(i))]) for (let i = 0; i < 8; i++) { for (let f = 0; f < 7; f++) MAKE[`head.${who}.${i}.${f}`] = () => head(look(who, i), f); MAKE[`torso.${who}.${i}`] = () => torso(look(who, i)); MAKE[`arm.${who}.${i}`] = () => limb('arm', look(who, i)); MAKE[`leg.${who}.${i}`] = () => limb('leg', look(who, i)); }
const MASTER: Look = { skin: SK[1], hair: HA[3], cut: 1, shirt: '#5a4a5a', trousers: '#4a4048', hat: 1, hatc: '#6a5a50', wide: 1, beard: 3 }; for (let f = 0; f < 7; f++) MAKE['master.' + f] = () => head(MASTER, f); MAKE['master.torso'] = () => torso(MASTER);
export { MAKE };
export const wideOf = (who: string, i: number): number => look(who, i).wide;

/** Drawn people come as sheets of the drawing tool: four of a crew on one, a line for each, first the seven faces, then body,
 *  arm and leg; the caller has one of his own. In a sheet every piece stands on the same line near the bottom of its cell. */
interface Kind { /** Size of the painted piece. */ w: number; h: number; /** Where its lowest and its middle point lie, from the middle of the painted piece. */ foot: number; mid: number }
const KIND: Record<string, Kind> = { head: { w: 130, h: 150, foot: 55, mid: 0 }, torso: { w: 170, h: 160, foot: 68, mid: 0 }, arm: { w: 44, h: 130, foot: 56, mid: 0 }, leg: { w: 72, h: 130, foot: 58, mid: -4 } };
export const CREWS = ['us', 'them', ...KITS.map((_, i) => String(i))], CELL = { w: 148, h: 139, floor: 135 };
export const SHEETS: Record<string, { cols: number; rows: number; names: string[] }> = {
  ...Object.fromEntries(CREWS.flatMap((who) => [0, 4].map((from) => [`crew.${who}.${from / 4}`, { cols: 10, rows: 4, names: [0, 1, 2, 3].flatMap((r) => [...[0, 1, 2, 3, 4, 5, 6].map((f) => `head.${who}.${from + r}.${f}`), ...['torso', 'arm', 'leg'].map((k) => `${k}.${who}.${from + r}`)]) }]))),
  master: { cols: 8, rows: 1, names: [0, 1, 2, 3, 4, 5, 6].map((f) => 'master.' + f).concat('master.torso') },
};
const SHEET_OF: Record<string, string> = Object.fromEntries(Object.entries(SHEETS).flatMap(([n, t]) => t.names.map((c) => [c, n])));
export function kindOf(name: string): Kind {
  const [k, who, i] = name.split('.'); if (k === 'master') return who === 'torso' ? KIND.torso : KIND.head;
  return k === 'head' && look(who, Number(i)).hat === 0 ? { ...KIND.head, mid: 10 } : KIND[k]; // the knot of a headband sticks out behind
}
/** One piece out of the pixels of its sheet, whatever size the file has, laid where the painted piece lies in its own picture. */
export function piece(sheet: PixelData, name: string): PixelData {
  const t = SHEETS[SHEET_OF[name]], n = t.names.indexOf(name), q = kindOf(name), k = sheet.width / (t.cols * CELL.w), cw = Math.round(CELL.w * k), ch = Math.round(CELL.h * k), width = Math.round(q.w * k), height = Math.round(q.h * k), data = new Uint8ClampedArray(width * height * 4);
  const left = Math.round((CELL.w / 2 - q.mid - q.w / 2) * k), top = Math.round((CELL.floor - q.foot - q.h / 2) * k), x0 = (n % t.cols) * cw, y0 = Math.floor(n / t.cols) * ch, from = Math.max(0, left), to = Math.min(cw, left + width);
  for (let y = Math.max(0, top); y < Math.min(ch, top + height); y++) { const line = (y0 + y) * sheet.width + x0; data.set(sheet.data.subarray((line + from) * 4, (line + to) * 4), ((y - top) * width + from - left) * 4); } return { width, height, data };
}

const made = new Set<string>();
/** The sheet that was read last; the pieces of one crew are asked for one after the other. */
let held: { name: string; px: PixelData } | null = null;
/** The name to use as `image`: the drawn file when there is one, else cut from its drawn sheet, else painted now (once) under a name of its own. */
export function pic(ctx: Ctx, name: string): string {
  if (PICTURES[name]) return name; const id = 'art.' + name; if (made.has(id)) return id; const sheet = SHEET_OF[name];
  if (sheet && PICTURES[sheet]) {
    if (held?.name !== sheet) held = { name: sheet, px: paint(ctx).read(sheet) }; const person = /^(?:head|torso|arm|leg)\.(\w+\.\d)/.exec(name)?.[1];
    for (const c of SHEETS[sheet].names) if (c === name || (person && c.replace(/^[a-z]+\./, '').startsWith(person))) { const q = kindOf(c); paint(ctx).write('art.' + c, piece(held.px, c), { width: q.w, height: q.h }); made.add('art.' + c); }
    return id;
  }
  const p = MAKE[name](); paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); made.add(id); return id;
}
/** Lets go of the people of another team; they are painted again when they come back. */
export function forget(ctx: Ctx, stay: string): void { for (const id of [...made]) { const m = /^art\.(?:head|torso|arm|leg)\.(\w+)\./.exec(id); if (m && m[1] !== 'us' && m[1] !== stay) { paint(ctx).drop(id); made.delete(id); } } }
export { PAL };
void cut;
