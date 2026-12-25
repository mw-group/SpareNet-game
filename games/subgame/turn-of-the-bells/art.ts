// Every picture of the towers: wax crayon over watercolour. The crayon leaves the paper's grain, its line is only a darker crayon of the
// same colour; behind it lie wet washes that run into each other. A file of the same name in assets/ is used instead (pictures.mjs).

import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { both, Brush, circle, fbm, hex, join, melt, mix, noise, oval, poly, rect, rough, stick, step, turn, without, type Shape } from './brush';
import { FILES } from './pictures';

export interface Pic { size: [number, number]; sharp?: number; draw: (b: Brush) => void }
export const PICS: Record<string, Pic> = {};
const at = (w: number, h: number, draw: (b: Brush) => void, sharp = 2): Pic => ({ size: [w, h], sharp: sharp, draw: draw });
const PAPER = '#f7efdf', DARK = '#4a3428', WOOD = '#b0774a', SKIN = '#edb990', GOLD = '#d9a03f', GREEN = '#6f9a5b', RED = '#c8553d';
type Box = [number, number, number, number];
const tight = (s: Shape, box: Box): Box => {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; const g = 8;
  for (let y = box[1]; y <= box[3]; y += g) for (let x = box[0]; x <= box[2]; x += g) if (s(x, y) < 12) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  return x1 < x0 ? [box[0], box[1], box[0] + 1, box[1] + 1] : [Math.max(box[0], x0 - g), Math.max(box[1], y0 - g), Math.min(box[2], x1 + g), Math.min(box[3], y1 + g)];
};
const whole = (b: Brush): Box => [-b.w / 2, -b.h / 2, b.w / 2, b.h / 2];
/** Wax crayon: strokes all leaning the same way, holes where the paper is low, a darker rim. */
const wax = (b: Brush, s: Shape, c: string, o: { rim?: number; seed?: number; box?: Box; lean?: number; dark?: number } = {}): void => {
  const seed = o.seed ?? 2, base = hex(c), dk = mix(base, hex(DARK), o.dark ?? 0.5), lt = mix(base, hex(PAPER), 0.42), hole = mix(lt, hex(PAPER), 0.5), w = o.rim ?? 3, lean = o.lean ?? 1;
  b.fill(rough(s, 7, 1.5, seed), (x, y, d) => { const g = noise((x + y * lean) * 0.55, (y - x * lean) * 0.11, seed), p = noise(x * 1.1, y * 1.1, seed + 40); if (d > -w && p < 0.83) return dk; return p > 0.8 ? hole : mix(base, g > 0.5 ? lt : dk, Math.abs(g - 0.5) * 0.75); }, { box: tight(s, o.box ?? whole(b)), alpha: 0.98 });
};
const mark = (b: Brush, s: Shape, c = DARK): void => { const r = rough(s, 4, 0.8, 5); b.fill((x, y) => r(x, y) + (noise(x * 1.2, y * 1.2, 7) > 0.82 ? 2 : 0), c, { box: tight(s, whole(b)) }); };
const two = (f: (q: number) => void): void => { f(-1); f(1); };
const arc = (cx: number, cy: number, r: number, w: number, a: number, z: number): Shape => { const p: Shape[] = [], n = 8; for (let i = 0; i < n; i++) { const u = ((a + ((z - a) * i) / n) * Math.PI) / 180, v = ((a + ((z - a) * (i + 1)) / n) * Math.PI) / 180; p.push(stick(cx + Math.cos(u) * r, cy + Math.sin(u) * r, cx + Math.cos(v) * r, cy + Math.sin(v) * r, w / 2)); } return join(...p); };

// ───────── eight who ring ─────────
interface Look { hair: string; cut: string; top: string; low: string; size?: number; has?: string }
/** 0 Miss May, 1 Lu, 2 Qiao, 3 the smith, 4 Mr. Wen, 5 Ash, 6 the grandmother of the mill, 7 the player. */
const LOOK: Look[] = [{ hair: '#7a6f6a', cut: 'bun', top: '#8a4a5a', low: '#5a4a52', size: 1.08, has: 'skirt' }, { hair: '#4a4038', cut: 'cap', top: '#5d8ea6', low: '#4a5a62' }, { hair: '#9a5a34', cut: 'braid', top: '#e0b04a', low: '#7f6a4a', has: 'skirt' }, { hair: '#3a302c', cut: 'beard', top: '#a5663f', low: '#4f4640', size: 1.2, has: 'apron' }, { hair: '#6a625a', cut: 'side', top: '#6f8a72', low: '#57504a', has: 'glasses' }, { hair: '#8f8f93', cut: 'mop', top: '#9aa6ae', low: '#6a6f78' }, { hair: '#ddd6ca', cut: 'scarf', top: '#7f6fa0', low: '#5a5068', has: 'skirt' }, { hair: '#5a3423', cut: 'fringe', top: '#c8553d', low: '#46607a' }];
/** pull 0: the rope high, waiting; 1: arms stretched up, about to pull; 2: pulled down. */
const ringer = (b: Brush, l: Look, pull: number): void => {
  const k = l.size ?? 1, dip = pull === 2 ? -10 : pull === 1 ? 5 : 0, hip = -52 + dip, sh = 18 * k + dip, hy = sh + 37, hx = pull === 2 ? 4 : 0, c = l.cut;
  two((q) => { if (l.has !== 'skirt') wax(b, stick(q * 11, hip + 4, q * 15, -98, 12 * k, 9), l.low, { seed: q + 4 }); wax(b, both(oval(q * 16, -105, 16, 10), (_x, y) => -110 - y), DARK); });
  if (l.has === 'skirt') wax(b, poly([-19, hip + 14, 19, hip + 14, 33, -98, -33, -98]), l.low, { seed: 3 });
  wax(b, melt(8, poly([-20 * k, sh + 6, 20 * k, sh + 6, 19 * k, hip, -19 * k, hip]), stick(-13 * k, sh, 13 * k, sh, 9)), l.top, { seed: 6 });
  if (l.has === 'apron') wax(b, poly([-14, sh - 8, 14, sh - 8, 19, hip - 30, -19, hip - 30]), '#d8c3a0');
  if (c === 'bun') wax(b, circle(hx, hy + 33, 12), l.hair); if (c === 'braid') wax(b, join(stick(-18, hy - 6, -30, hy - 40, 8, 6), stick(18, hy - 6, 30, hy - 40, 8, 6)), l.hair); if (c === 'scarf') wax(b, melt(8, circle(hx, hy, 31), poly([-12, hy - 20, 12, hy - 20, 20, hy - 42, -20, hy - 42])), l.top);
  wax(b, circle(hx, hy, 27), SKIN, { rim: 2.6 }); if (c === 'beard') wax(b, both(oval(hx, hy - 8, 29, 26), (x, y) => y - hy + 7 - Math.abs(x) * 0.15), l.hair);
  const cap = (y0: number, f = 0): Shape => both(circle(hx, hy + 1, 30), (x, y) => hy + y0 - y + f * Math.sin(x / 5));
  if (c === 'cap') { wax(b, cap(9), '#46607a'); wax(b, rect(hx, hy + 10, 50, 8, 4), '#46607a'); } else if (c === 'side') { wax(b, cap(14), l.hair); two((q) => wax(b, oval(hx + q * 25, hy + 4, 7, 13), l.hair)); } else if (c === 'mop') wax(b, melt(6, cap(5, 4), circle(hx - 16, hy + 22, 13), circle(hx + 14, hy + 24, 14), circle(hx, hy + 30, 12)), l.hair);
  else if (c === 'scarf') wax(b, both(without(circle(hx, hy, 32), oval(hx, hy - 6, 24, 25)), (_x, y) => hy - 24 - y), l.top); else wax(b, cap(c === 'fringe' ? 7 : 11, c === 'fringe' ? 2 : 0), l.hair);
  two((q) => mark(b, pull === 1 ? arc(hx + q * 10, hy, 4, 2.4, 200, 340) : oval(hx + q * 10, hy - 1, 2.6, 3.8))); mark(b, pull === 2 ? oval(hx, hy - 13, 4, 5) : arc(hx, hy - 9, 7, 2.6, 215, 325));
  if (l.has === 'glasses') two((q) => mark(b, (x, y) => Math.abs(Math.hypot(x - hx - q * 10, y - hy + 1) - 8) - 1.2)); two((q) => b.fill(oval(hx + q * 17, hy - 8, 5, 3.6), '#d9705a', { alpha: 0.5, soft: 4, box: [hx + q * 17 - 12, hy - 20, hx + q * 17 + 12, hy + 4] }));
  // The rope hangs beside the head, so that the face stays free.
  const arm = (q: number): void => { const y = pull === 1 ? 100 : pull === 2 ? -10 : 46, x = 34 + q * 3, ex = q > 0 ? 40 * k : pull === 1 ? 14 : 2, ey = pull === 1 ? (q > 0 ? 56 : 22) : pull === 2 ? -16 : q > 0 ? 6 : -6; wax(b, melt(4, stick(q * 22 * k, sh - 4, ex, ey, 9 * k, 7.5), stick(ex, ey, x, y - q * 5, 7.5, 6)), l.top, { seed: q + 9 }); wax(b, circle(x, y - q * 5, 8), SKIN, { rim: 2 }); };
  arm(-1); arm(1);
};
LOOK.forEach((l, i) => { for (const p of [0, 1, 2]) PICS[`r${i}-${p}`] = at(140, 280, (b) => ringer(b, l, p), 1.7); });

// ───────── bells ─────────
const bell = (b: Brush, r: number, c: string, clap = true): void => {
  const s = melt(r * 0.2, both(oval(0, r * 0.05, r * 0.7, r * 0.95), (_x, y) => -r * 0.6 - y), poly([-r * 0.72, -r * 0.42, r * 0.72, -r * 0.42, r, -r * 0.84, -r, -r * 0.84]));
  if (clap) wax(b, circle(0, -r * 0.95, r * 0.17), DARK, { rim: 1 }); wax(b, s, c, { seed: 8 }); for (const y of [-r * 0.5, r * 0.42]) mark(b, both(s, (_x, v) => Math.abs(v - y) - 1.5), '#7f5a2c'); b.fill(both(s, stick(-r * 0.36, r * 0.55, -r * 0.5, -r * 0.35, r * 0.09)), '#fbe6b0', { alpha: 0.75, soft: 3 });
};
for (let i = 0; i < 8; i++) { const r = 36 + i * 3.4; PICS['bell' + i] = at(r * 2 + 16, r * 2 + 40, (b) => { wax(b, rect(0, r + 8, 14, 20, 3), WOOD); bell(b, r, ['#e3b352', '#dda848', '#d9a03f', '#cf9540', '#c48a40', '#b98040', '#a8743f', '#96683d'][i]); }, 1.7); }
for (const [n, c, on] of [['', '#e9d9b8', '#dda848'], ['-me', '#f0bfae', RED], ['-f', '#c9dcb0', GREEN], ['-you', '#bcd3dd', '#5d8ea6']]) { PICS['s' + n] = at(62, 62, (b) => bell(b, 24, c, false)); PICS['s' + n + '-on'] = at(62, 62, (b) => bell(b, 24, on)); }
PICS['bell-me'] = at(118, 142, (b) => { wax(b, rect(0, 59, 14, 20, 3), WOOD); bell(b, 51, RED); }, 1.7);
PICS.silver = at(70, 70, (b) => bell(b, 28, '#c9d3da'));
PICS.hand = at(70, 70, (b) => wax(b, melt(7, oval(0, -8, 17, 17), ...[-13, -4, 5, 13].map((x) => stick(x, 4, x * 1.25, 25, 5, 4.4)), stick(15, -8, 27, 2, 5, 4.4)), SKIN));
PICS.knot = at(40, 40, (b) => { mark(b, stick(0, 18, 0, -18, 2), '#a58a66'); wax(b, circle(0, 0, 9), '#c9a878'); });
PICS['knot-x'] = at(40, 40, (b) => { mark(b, stick(0, 18, 0, -18, 2), '#a58a66'); wax(b, circle(0, 0, 12), RED); });
PICS.coin = at(44, 44, (b) => { wax(b, circle(0, 0, 17), '#c48a40'); mark(b, rect(0, 0, 10, 10), DARK); });
PICS.lantern = at(60, 80, (b) => { mark(b, stick(0, 36, 0, 22, 2)); wax(b, oval(0, 0, 21, 23), RED); wax(b, rect(0, 24, 20, 7, 2), GOLD); wax(b, rect(0, -24, 20, 7, 2), GOLD); b.fill(oval(0, 0, 9, 13), '#ffe39a', { soft: 12, alpha: 0.9 }); });

// ───────── six towers, each with its own light ─────────
interface Sky { up: string; mid: string; low: string; far: string; near: string; wall: string; floor: string }
const SKY: Sky[] = [{ up: '#9cc6d8', mid: '#f3dcb8', low: '#f6c08e', far: '#7fa9b8', near: '#5d8ea6', wall: '#dcc7a2', floor: '#b98a5c' }, { up: '#8fc4dc', mid: '#d8ecec', low: '#f2efd8', far: '#9cc09a', near: '#6f9a5b', wall: '#e6d8b8', floor: '#c0935f' }, { up: '#a9d0dc', mid: '#f7ecc8', low: '#f5d58e', far: '#a9bf7a', near: '#c8a04a', wall: '#ecd3a4', floor: '#c48e58' }, { up: '#c4ced6', mid: '#e6e6e2', low: '#f6f1e6', far: '#a5b3bd', near: '#f4f5f3', wall: '#cfcabb', floor: '#a5835f' }, { up: '#4f5f8f', mid: '#a07f9c', low: '#ee9f6c', far: '#5a5878', near: '#46425e', wall: '#cdae90', floor: '#9c7250' }, { up: '#26375c', mid: '#405a82', low: '#7f94ac', far: '#33507a', near: '#22365a', wall: '#a99a8c', floor: '#7c5f4a' }];
const wash = (b: Brush, s: Shape, c: string, a: number, seed: number, box: Box, soft = 16): void => { const rim = mix(hex(c), hex(DARK), 0.12); b.fill(rough(s, 60, 15, seed), (x, y, d) => (d > -13 ? rim : mix(hex(c), hex(PAPER), fbm(x / 90, y / 60, seed) * 0.4)), { alpha: a, soft: soft, box: box }); };
const TOP: Box = [-900, 60, 900, 360];
/** What one sees through the open belfry. */
const VIEW: ((b: Brush, k: Sky, hill: (y0: number, h: number, c: string, s: number, f: (x: number) => number) => void) => void)[] = [
  (b, k, hill) => { hill(178, 0, k.near, 3, () => 0); for (const [x, y, w] of [[-120, 184, 60], [30, 190, 44], [150, 182, 70], [-560, 186, 66], [520, 188, 54]]) { wax(b, poly([x - w / 2, y, x + w / 2, y, x + w * 0.36, y - 14, x - w * 0.36, y - 14]), WOOD, { box: TOP }); wax(b, poly([x, y + 4, x, y + w * 0.8, x + w * 0.4, y + 8]), PAPER, { box: TOP }); } },
  (b, k, hill) => { hill(196, 34, k.far, 4, (x) => Math.sin(x / 130)); hill(160, 20, k.near, 6, (x) => Math.sin(x / 90 + 1)); wash(b, (x, y) => Math.abs(y - 150 - 0.1 * x - 14 * Math.sin(x / 80)) - 11, '#8fc4dc', 0.95, 5, TOP, 4); wax(b, rect(160, 200, 50, 70), '#e8d6b4', { box: TOP }); wax(b, poly([130, 232, 190, 232, 160, 262]), RED, { box: TOP }); wax(b, circle(118, 200, 28), WOOD, { box: TOP }); for (let q = 0; q < 8; q++) mark(b, stick(118, 200, 118 + 25 * Math.cos(q * 0.785), 200 + 25 * Math.sin(q * 0.785), 1.6)); },
  (b, k, hill) => { hill(190, 30, k.far, 4, (x) => Math.sin(x / 150 + 2)); hill(150, 10, k.near, 6, (x) => Math.sin(x / 90)); for (let q = -8; q < 9; q++) { const x = q * 98 + 14 * Math.sin(q * 3), y = 180 + 12 * Math.sin(q * 5); wax(b, stick(x, y - 34, x, y, 5), WOOD, { box: TOP }); wax(b, melt(8, circle(x, y + 16, 27), circle(x + 18, y + 6, 18), circle(x - 17, y + 6, 17)), GREEN, { box: TOP, seed: q + 20 }); for (let u = 0; u < 5; u++) wax(b, circle(x - 16 + u * 9, y + 4 + ((u * 11) % 25), 4.4), RED, { box: TOP, rim: 1 }); } },
  (b, k, hill) => { hill(196, 70, k.far, 4, (x) => Math.max(0, Math.sin(x / 120 + 0.6)) ** 1.6); hill(158, 26, k.near, 6, (x) => Math.sin(x / 160)); for (let q = 0; q < 34; q++) { const x = ((q * 151) % 1700) - 850, y = 130 + ((q * 67) % 210); b.fill(circle(x, y, 3), '#ffffff', { soft: 3, box: [x - 8, y - 8, x + 8, y + 8] }); } },
  (b, k) => { for (let q = -14; q < 15; q++) { const x = q * 62, h = 34 + ((q * 37) & 63); wax(b, join(rect(x, 100 + h / 2, 52, h + 60), poly([x - 30, 130 + h, x + 30, 130 + h, x, 160 + h])), q % 2 ? k.far : k.near, { box: TOP, seed: q + 20, dark: 0.3 }); if (q % 3) wax(b, rect(x, 112 + h * 0.5, 11, 15), '#ffd98a', { box: TOP, rim: 0 }); } },
  (b, k, hill) => { hill(170, 0, k.far, 3, () => 0); for (let q = 0; q < 26; q++) { const x = ((q * 173) % 1700) - 850, y = 210 + ((q * 71) % 145); b.fill(circle(x, y, 2.4), '#fdf3cf', { soft: 2, box: [x - 6, y - 6, x + 6, y + 6] }); } wax(b, without(circle(0, 292, 28), circle(12, 300, 25)), '#f6e3a8', { box: TOP }); hill(140, 60, k.near, 6, (x) => Math.max(0, x / 420)); }
];
SKY.forEach((k, i) => { PICS['t' + i] = at(1800, 720, (b) => {
  b.wash((x, y) => { const t = step(80, 360, y + 34 * (fbm(x / 170, y / 90, i) - 0.5) * 2), c = t > 0.5 ? mix(hex(k.mid), hex(k.up), t * 2 - 1) : mix(hex(k.low), hex(k.mid), t * 2); return mix(c, hex(PAPER), 0.18 * noise(x / 3, y / 3, 3)); });
  VIEW[i](b, k, (y0, h, c, s, f) => wash(b, (x, y) => y - y0 - h * f(x), c, 0.85, s, TOP, 5));
  // Wall with its stones, floor, beams.
  wash(b, (_x, y) => Math.max(y - 92, -262 - y), k.wall, 1, 11 + i, [-900, -300, 900, 120], 5); for (let q = 0; q < 46; q++) { const x = (noise(q * 9.7, 3.1, i + 5) * 1.5 - 0.25) * 1800 - 900, y = 60 - 38 * Math.floor(noise(q * 5.3, 8.7, i + 9) * 8), s = rect(x, y, 62 + (q % 4) * 12, 34, 6); b.fill(rough((u, v) => Math.abs(s(u, v)) - 1.2, 9, 2.2, q), mix(hex(k.wall), hex(DARK), 0.35), { alpha: 0.5, box: [x - 48, y - 26, x + 48, y + 26] }); }
  wash(b, (_x, y) => y + 250, k.floor, 1, 21 + i, [-900, -370, 900, -225], 5); for (let q = -14; q < 15; q++) mark(b, stick(q * 62, -254, q * 92, -362, 1.8), '#7a5636');
  wax(b, rect(0, 336, 1810, 30), WOOD, { lean: 0.05 }); wax(b, rect(0, 98, 1810, 22), WOOD, { lean: 0.05, seed: 4 }); for (const x of [-840, -262, 262, 840]) wax(b, rect(x, 214, 26, 220), WOOD, { seed: x + 900, lean: 3 });
}, 0.9); });
PICS.sheet = at(500, 470, (b) => { wax(b, rect(0, 0, 474, 444, 8), PAPER, { rim: 4, dark: 0.35 }); b.fill(rect(0, 0, 458, 428, 6), '#fbf5e8', { alpha: 0.9 }); }, 1.2);
PICS.fogc = at(420, 200, (b) => b.fill(oval(0, 0, 90, 24), '#e6e9e8', { soft: 90, alpha: 0.95 }), 0.6);

// The coast with its six towers, for choosing.
PICS.coast = at(1800, 720, (b) => {
  b.wash((x, y) => { const t = step(-60, 330, y + 50 * (fbm(x / 200, y / 110, 9) - 0.5)); return mix(mix(hex('#f6d9a8'), hex('#8fbfd4'), t), hex(PAPER), 0.16 * noise(x / 3, y / 3, 3) + 0.1); }); const all: Box = [-900, -360, 900, 200];
  wash(b, (x, y) => y + 40 - 40 * Math.sin(x / 190) - 22 * Math.sin(x / 70), '#9cc09a', 0.9, 3, all, 6); wash(b, (x, y) => y + 150 - 26 * Math.sin(x / 150 + 2), '#7fa56a', 0.9, 5, all, 6); wash(b, (x, y) => y + 285 - 12 * Math.sin(x / 60), '#5d8ea6', 0.95, 7, all, 5); for (let q = 0; q < 26; q++) mark(b, arc(((q * 167) % 1760) - 880, -330 + ((q * 13) % 34), 15, 2, 30, 150), '#dcecee');
}, 0.9);
for (let i = 0; i < 6; i++) PICS['tower' + i] = at(180, 470, (b) => {
  const c = ['#e3cda2', '#d8c3a0', '#ecc78e', '#c9c4b6', '#d5b196', '#b9b2ab'][i], r = ['#5d8ea6', RED, GREEN, '#8a94a0', '#8a4a5a', '#46607a'][i], w = [104, 108, 112, 108, 124, 112][i];
  wax(b, poly([-w / 2, -225, w / 2, -225, w / 2 - 7, 130, -w / 2 + 7, 130]), c, { seed: i + 3, lean: 2 }); wax(b, i % 2 ? poly([-w / 2 - 8, 128, w / 2 + 8, 128, 0, 222]) : melt(14, both(oval(0, 126, w / 2 + 2, 70), (_x, y) => 126 - y), stick(0, 190, 0, 222, 6, 3)), r, { seed: i + 9 });
  for (let q = 0; q < 3; q++) wax(b, melt(4, rect(0, -166 + q * 112, 62, 56), circle(0, -138 + q * 112, 31)), '#4f5a68', { seed: q });
}, 1.5);

// ───────── the shelf ─────────
const good = (n: string, d: (b: Brush) => void): void => { PICS['g-' + n] = at(110, 100, d, 1.8); };
good('string', (b) => wax(b, join(arc(0, 6, 20, 7, 0, 360), stick(4, -14, 22, -38, 3.6), stick(-4, -14, -20, -36, 3.6)), RED));
good('board', (b) => { wax(b, rect(0, 4, 84, 60, 4), WOOD); wax(b, rect(0, 4, 68, 44, 2), '#46524e', { rim: 1 }); for (const y of [16, 4, -8]) mark(b, stick(-24, y, 22, y, 1.8), PAPER); });
good('nod', (b) => bell(b, 34, GREEN));
good('glove', (b) => two((q) => wax(b, turn(melt(6, oval(q * 22, -6, 15, 21), stick(q * 22, 8, q * 22, 28, 12, 11), stick(q * 14, -4, q * 5, 8, 6)), q * -8), q < 0 ? '#c9a878' : '#d8b88a')));
good('dumb', (b) => { bell(b, 32, '#a8a29a', false); wax(b, rect(0, -14, 72, 12, 4), '#8a4a5a'); });
good('card', (b) => { wax(b, turn(rect(-10, 2, 46, 64, 5), 10), '#e8d6b4'); wax(b, turn(rect(12, 0, 46, 64, 5), -8), PAPER); mark(b, join(stick(2, 14, 22, -14, 2), stick(22, 14, 2, -14, 2)), RED); });
good('tea', (b) => { wax(b, arc(28, -6, 11, 6, -90, 90), '#5d8ea6'); wax(b, both(oval(-4, 6, 30, 36), (_x, y) => y - 8), '#5d8ea6'); wax(b, oval(-4, 8, 30, 7), WOOD); mark(b, join(arc(-14, 24, 6, 2, -60, 90), arc(4, 28, 6, 2, -60, 90)), '#9c938a'); });
good('bolt', (b) => { wax(b, stick(-34, 0, 30, 0, 9), '#8a94a0'); wax(b, rect(-14, 0, 12, 34, 3), '#6a6f78'); wax(b, rect(16, 0, 12, 34, 3), '#6a6f78'); wax(b, circle(36, 0, 11), '#8a94a0'); });
good('wedge', (b) => wax(b, poly([-38, -20, 38, -20, 38, 18]), WOOD, { lean: 0.2 }));
good('vane', (b) => { mark(b, stick(0, -40, 0, 12, 3)); wax(b, join(poly([-40, 6, -40, 22, -18, 14]), stick(-30, 14, 26, 14, 4), poly([22, 28, 22, 0, 42, 14])), RED); wax(b, circle(0, 34, 8), GOLD); });
for (const [n, w, c] of [['line-me', 4, RED], ['line-you', 4, '#5d8ea6'], ['line', 2.4, '#8a7460']] as [string, number, string][]) PICS[n] = at(110, 14, (b) => { const s = rough(stick(-50, 0, 50, 0, w), 6, 1.4, 3); b.fill((x, y) => s(x, y) + (noise(x * 0.9, y * 0.9, 7) > 0.78 ? 3 : 0), c); });

export const IMAGES = FILES;
const made: Record<string, boolean> = {};
export const look = (n: string): Brush => { const p = PICS[n], b = new Brush(p.size[0], p.size[1], p.sharp ?? 2); p.draw(b); return b; };
export function ready(ctx: Ctx, name: string): string { if (FILES[name] || made[name]) return name; const b = look(name), s = PICS[name].size; paint(ctx).write(name, b.done(), { width: s[0], height: s[1] }); made[name] = true; return name; }
export function pic(ctx: Ctx, name: string, x: number, y: number, layer: number, scale = 1): Actor { const s = PICS[name].size; return ctx.world.spawn({ x: x, y: y, image: ready(ctx, name), size: { width: s[0] * scale, height: s[1] * scale }, layer: layer }); }
