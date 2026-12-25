// Every picture of the game. Each has a name: if FILES holds a picture of that name it is used, otherwise it is painted here (block.ts).
// A colour woodcut of a snowy night: indigo running into itself, vermilion, paper. White steam is what one looks at; heat is told by its height and by the colour of the water.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, Pic, poly, rgb, ringed, soft, type RGB, type Shape } from './block';

/** Finished picture files by name, e.g. { title: 'pics/title.jpg' }. Empty for now: everything is painted. */
export const FILES: Record<string, string> = {};

export const PAPER = '#f1e8d3', CREAM = '#fbf5e4', INK = '#1d2b45', INDIGO = '#2d4a75', SKY = '#6f8fae', RED = '#c8452f', OCHRE = '#d59a45', PINE = '#4f7263', SNOW = '#f4f1e6', COLD = '#4a7fa8', RIGHT = '#3f7d59';
export const W = 720, H = 1280, FULLW = 980, FULLH = 1700;

const edge = (c: string, w = 3): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: CREAM, color2: '#efe4c8', radius: 8, edge: 5, edgeColor: '#1d2b45', gloss: 0, highlight: 0, border: edge(INK), text: { size: 32, color: INK } },
  buttons: {
    primary: { color: '#dd6a4c', color2: '#c8452f', edgeColor: '#6f2418', border: edge('#3d1a18'), text: { color: '#fff8e6' } },
    on: { color: '#f0c983', color2: '#dfae5e', edgeColor: '#6b4a22', border: edge('#3a2a18'), text: { color: '#33240f' } },
    dull: { color: '#c9c6b8', color2: '#b8b6aa', edgeColor: '#5f6a7c', border: edge('#5f6a7c'), text: { color: '#4d586b' } },
  },
  panel: { color: CREAM, color2: '#f2e8cf', radius: 8, edge: 0, highlight: 0, border: edge(INK) },
  panels: {
    card: { color: CREAM, color2: '#f2e8cf', radius: 8, highlight: 0, edge: 0, border: edge(INK) }, pick: { color: '#f9ddb0', color2: '#f0c983', radius: 8, highlight: 0, edge: 0, border: edge('#8a4a22') },
    slip: { color: CREAM, color2: CREAM, radius: 4, highlight: 0, edge: 0, border: edge(INK) }, right: { color: '#d5e6cd', color2: '#bdd8b6', radius: 4, highlight: 0, edge: 0, border: edge('#2c6344', 5) }, cold: { color: '#cfe0ea', color2: '#b7d0df', radius: 4, highlight: 0, edge: 0, border: edge(COLD, 4) }, hot: { color: '#f6cdbd', color2: '#efb5a0', radius: 4, highlight: 0, edge: 0, border: edge(RED, 4) }, done: { color: '#f6dca6', color2: '#f0c983', radius: 4, highlight: 0, edge: 0, border: edge('#8a5a22') },
    chip: { color: '#17243cee', color2: '#17243cee', radius: 8, highlight: 0, edge: 0 }, veil: { color: '#1d2b45f2', color2: '#2d4a75f2', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: INK }, text: { color: INK } },
};

type Draw = (p: Pic) => unknown; type P2 = [number, number];
interface Item { size: [number, number]; draw: Draw; k: number }
const PICS: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: Draw, k = 1.6): void => { PICS[name] = { size: [w, h], draw: draw, k: k }; };
const c3 = (l: P2[], n = 5): Shape => poly(curve(l, n)); const arc = (l: P2[], n = 5): P2[] => curve(l, n, false); const whole = box(0, 0, 4000, 4000);

// ───────── The block cutter's hand ─────────

/** A printed colour: grain of the board, a little uneven, running into a second colour from top to bottom. */
const ink = (p: Pic, s: Shape, a: string, b = a, o: { from?: number; to?: number; grain?: number; alpha?: number } = {}): unknown => { const u = rgb(a), v = rgb(b), y0 = o.from ?? s.box[1], y1 = o.to ?? s.box[3], g = o.grain ?? 1; return p.fill(s, (x, y) => { const t = Math.max(0, Math.min(1, (y - y0) / (y1 - y0 || 1))), wood = Math.abs(Math.sin((y + soft(x * 0.006, y * 0.03) * 60) * 0.32)), n = ((wood > 0.93 ? 9 : 0) + (noise(x * 0.8, y * 0.8) - 0.5) * 13 + (soft(x * 0.02, y * 0.02) - 0.5) * 12) * g; return [u[0] + (v[0] - u[0]) * t + n, u[1] + (v[1] - u[1]) * t + n, u[2] + (v[2] - u[2]) * t + n, o.alpha ?? 1]; }); };
/** Colour and cut line together; the line is a little thicker below, as a knife leaves it. */
const cutOut = (p: Pic, s: Shape, a: string, b = a, w = 1.7): unknown => { ink(p, s, a, b); return p.fill(ringed(s, w), INK, 0.96); };
const cutLine = (p: Pic, l: P2[], w = 1.6, c = INK, w2 = w * 0.5): unknown => p.fill(line(l, w, w2), c);
const snowOn = (p: Pic, l: P2[], th: number): unknown => { const up = l.map(([x, y], i) => [x, y - th * (0.7 + 0.5 * noise(i * 1.7, x * 0.05))] as P2), s = poly([...arc(up, 4), ...l.slice().reverse()], 1); ink(p, s, '#ffffff', '#dfe6ea'); return p.fill(ringed(s, 1.2), INK, 0.85); };

// ───────── Night over the town ─────────

/** The street comes down in bends; every house has its place beside it. */
export const HOUSE: P2[] = [[-182, 432], [184, 392], [-184, 296], [182, 254], [-182, 160], [184, 116], [-184, 24], [182, -22], [-182, -112], [184, -158]];
const STREET: P2[] = [[4, -520], [4, -490], [-10, -430], [24, -340], [-22, -250], [20, -160], [-20, -70], [22, 20], [-16, 110], [16, 200], [0, 300]];
const SKIES: [string, string, string, string, string][] = [['#35527d', '#d58d62', '#8a6a4a', '#7f8a58', '#c9a566'], ['#27406b', '#c87a5a', '#6f5a48', '#7a7a52', '#b89a6a'], ['#22385f', '#8fa6bb', '#4d6072', '#7a92a6', '#9fb2be'], ['#1b2d50', '#6f8fae', '#45597a', '#849db4', '#a6bac9'], ['#172643', '#587aa0', '#3a4f72', '#8ca5bb', '#aec1d0'], ['#4a6c94', '#f0b8a0', '#5f7a78', '#c3ceb8', '#dfd8b8']];
function town(p: Pic, m: number, full = true): void {
  const [top, low, hill, field, path] = SKIES[m]; ink(p, whole, top, low, { from: -850, to: -430, grain: 0.8 });
  if (m >= 2 && m < 5) for (let i = 0; i < 90; i++) p.fill(circle(((i * 197) % 980) - 490, ((i * 131) % 460) - 850, 1.4 + (i % 4) * 0.7), SNOW, 0.8); else { p.fill(circle(250, -690, 46), '#f7e3bd', 0.95); }
  // Mountains, the nearer the darker; in the cold they carry snow.
  const back = c3([[-560, -420], [-430, -560], [-330, -520], [-190, -676], [-70, -560], [60, -600], [190, -520], [330, -640], [560, -470], [560, -300], [-560, -300]], 3); ink(p, back, mix(hill, low, 0.4), low, { from: -680, to: -420 }); if (m >= 2) { for (const [x, y, r] of [[-190, -676, 1], [330, -640, 0.8], [-430, -560, 0.6]]) ink(p, both(back, poly([[x, y - 20], [x + 62 * r, y + 58 * r], [x + 24 * r, y + 44 * r], [x + 4 * r, y + 78 * r], [x - 22 * r, y + 46 * r], [x - 60 * r, y + 66 * r]], 2)), '#fdfcf6', '#dfe6ea'); } p.fill(ringed(back, 1.8), INK, 0.8);
  const slope = c3([[-560, -380], [-300, -490], [0, -540], [300, -500], [560, -400], [560, 900], [-560, 900]], 4); ink(p, slope, mix(field, hill, 0.42), field, { from: -540, to: -100 }); p.fill(ringed(slope, 2), INK, 0.9);
  for (let i = 0; i < 34; i++) { const y = -470 + i * 40, x = i % 2 ? 330 + ((i * 53) % 110) : -340 - ((i * 47) % 110); if (full) pine(p, x, y, 0.7 + (i % 3) * 0.16, m); }
  // Cut furrows across the slope.
  for (let i = 0; i < 44; i++) { const y = -440 + i * 26, x = ((i * 211) % 900) - 450, l = 40 + ((i * 31) % 60); cutLine(p, arc([[x, y], [x + l / 2, y + 5], [x + l, y + 1]]), 0.9, m >= 2 && m < 5 ? '#8fa6b8' : INK, 0.4); }
  const st: P2[] = arc(STREET.map(([x, y]) => [x, y] as P2), 6), way = join([0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => { const a = Math.floor((i * (st.length - 1)) / 10), b = Math.floor(((i + 1) * (st.length - 1)) / 10); return line(st.slice(a, b + 1), 18 + i * 3.6, 21.6 + i * 3.6); })); ink(p, way, path, mix(path, '#ffffff', 0.15)); p.fill(ringed(way, 1.6), INK, 0.6);
  for (let i = 1; i < 34; i++) { const q = st[Math.min(st.length - 1, i * 2)]; if (q) cutLine(p, arc([[q[0] - 15 - i * 0.5, q[1]], [q[0], q[1] + 5], [q[0] + 15 + i * 0.5, q[1]]]), 1.1, m >= 2 && m < 5 ? '#93a9ba' : '#6b5236', 0.5); }
  // The well at the top, the square with the buckets, the pond of carp at the foot.
  well(p, 0, -548, 1, m); const sq = c3([[-600, 274], [-330, 262], [-60, 270], [160, 258], [400, 272], [600, 262], [600, 540], [-600, 540]], 4); ink(p, sq, path, mix(path, hill, 0.18), { from: 262, to: 520 }); p.fill(ringed(sq, 1.8), INK, 0.6); for (let i = 0; i < 40; i++) { const x = ((i * 137) % 940) - 470, y = 290 + ((i * 53) % 220); cutLine(p, arc([[x, y], [x + 13, y - 5], [x + 27, y]]), 1, mix(path, INK, 0.35), 0.5); } const pond = c3([[-560, 556], [-300, 520], [0, 536], [300, 516], [560, 552], [560, 900], [-560, 900]], 4); ink(p, pond, '#5f86a0', '#22385f', { from: 520, to: 760 }); p.fill(ringed(pond, 2), INK, 0.9); for (let i = 0; i < 26; i++) { const x = ((i * 163) % 960) - 480, y = 566 + ((i * 41) % 260); cutLine(p, arc([[x, y], [x + 24, y - 6], [x + 48, y], [x + 72, y - 5]]), 1.3, '#cfe0ea', 0.6); }
}
function pine(p: Pic, x: number, y: number, z: number, m: number): void { cutLine(p, [[x, y], [x, y + 22 * z]], 3 * z, '#4d3a30', 3 * z); for (let i = 0; i < 3; i++) { const w = (34 + i * 9) * z, t = y - 62 * z + i * 20 * z; const s = poly([[x, t], [x + w * 0.62, t + 30 * z], [x + w * 0.2, t + 26 * z], [x, t + 33 * z], [x - w * 0.2, t + 26 * z], [x - w * 0.62, t + 30 * z]], 1); cutOut(p, s, '#5f8270', '#2f4f4a', 1.2); if (m >= 2 && m < 5) ink(p, poly([[x, t - 1], [x + w * 0.34, t + 15 * z], [x + w * 0.1, t + 13 * z], [x - w * 0.08, t + 17 * z], [x - w * 0.36, t + 16 * z]], 1), '#ffffff', '#e6ebee'); } }
function well(p: Pic, x: number, y: number, z: number, m: number): void { const b = (s: Shape): Shape => move(s, x, y); void z; for (const q of [-38, 38]) cutOut(p, b(box(q, -34, 9, 84, 1)), '#8a5a3a', '#5a3a28'); cutOut(p, b(box(0, 18, 92, 36, 3)), '#9aa3a6', '#6a7682'); for (const q of [-22, 8, 30]) cutLine(p, [[x + q, y + 2], [x + q - 4, y + 34]], 1.2); const r = b(poly([[-62, -66], [-34, -98], [34, -98], [62, -66]], 1)); cutOut(p, r, '#7a5a48', '#4d3a34'); cutOut(p, b(circle(0, -44, 11)), OCHRE, '#a8702c'); if (m >= 2 && m < 5) snowOn(p, [[x - 60, y - 68], [x - 34, y - 98], [x + 34, y - 98], [x + 60, y - 68]], 9); }
for (let m = 0; m < 6; m++) add('town' + m, FULLW, FULLH, (p) => town(p, m), 0.75);
add('monkeys', 420, 220, (p) => { ink(p, oval(0, 40, 190, 58), '#a9c6d6', '#5f86a0'); p.fill(ringed(oval(0, 40, 190, 58), 2.4), INK); for (const [x, y, z] of [[-90, 6, 1], [-14, -8, 1.15], [74, 8, 0.9]]) { const s = (q: Shape): Shape => move(q, x, y); cutOut(p, s(oval(0, 30, 34 * z, 32 * z)), '#b59a7c', '#8a6f58'); cutOut(p, s(circle(0, -10, 27 * z)), '#b59a7c', '#a08468'); cutOut(p, s(oval(0, -5, 17 * z, 16 * z)), '#e08a70', '#d0705a'); for (const q of [-7, 7]) cutLine(p, [[x + q * z - 4, y - 9], [x + q * z + 4, y - 9]], 1.6, INK, 1.4); cutLine(p, arc([[x - 5, y + 3], [x, y + 5], [x + 5, y + 3]]), 1.2); snowOn(p, [[x - 18 * z, y - 30 * z], [x, y - 37 * z], [x + 18 * z, y - 30 * z]], 9); } for (let i = 0; i < 7; i++) cutLine(p, arc([[-150 + i * 44, 62], [-136 + i * 44, 56], [-120 + i * 44, 62]]), 1.4, '#f4f8f8', 0.6); });

// ───────── The ten houses ─────────

/** Walls, roof and what stands before the door. `lit`: served today, the windows glow behind fog. */
function house(p: Pic, n: number, lit: boolean): void {
  const wall: [string, string] = ([['#d9b98a', '#a8855a'], ['#e6d8b8', '#bda983'], ['#6f8fae', '#43658c'], ['#c98a5a', '#94603c'], ['#cdbfa4', '#9a8a70'], ['#b9c8c8', '#879ea6'], ['#e0c27a', '#b48f4c'], ['#d9a08a', '#a8644f'], ['#a9bd9a', '#74906f'], ['#d6cbb4', '#a4957c']] as [string, string][])[n], tile = ['#7a4a38', '#54617a', '#2f4468', '#6a4030', '#5a5450', '#3f5f70', '#8a6a34', '#8f3a2c', '#4a6a54', '#5f5068'][n], w = n === 7 ? 236 : 206, g = lit ? '#fbd98c' : '#2a3a56';
  cutOut(p, box(0, 26, w - 26, 74, 1), wall[0], wall[1], 2); for (const x of [-w / 2 + 22, w / 2 - 22]) cutOut(p, box(x, 26, 8, 74), '#6a4a36', '#4a3428', 1.2);
  const win = (x: number, y: number, a: number, b: number): void => { const s = box(x, y, a, b, 1); ink(p, s, g, lit ? '#f3b35c' : '#1d2b45'); if (lit) p.fill(s, (u, v) => { const f = soft(u * 0.07 + n, v * 0.07); return [255, 252, 240, Math.max(0, (f - 0.35) * 1.5)]; }); p.fill(ringed(s, 1.8), INK); cutLine(p, [[x, y - b / 2], [x, y + b / 2]], 1.2, INK, 1.2); cutLine(p, [[x - a / 2, y], [x + a / 2, y]], 1.2, INK, 1.2); };
  const door = (x: number, c: string): void => { ink(p, box(x, 38, 34, 50), lit ? '#f3b35c' : '#22304a'); p.fill(ringed(box(x, 38, 34, 50), 1.8), INK); cutOut(p, box(x, 21, 42, 18), c, mix(c, INK, 0.25), 1.5); for (const q of [-7, 7]) cutLine(p, [[x + q, 14], [x + q, 30]], 1.1, INK, 1.1); };
  const rf = poly([[-w / 2 - 10, -6], [-w / 2 + 34, -58], [w / 2 - 34, -58], [w / 2 + 10, -6]], 1); cutOut(p, rf, tile, mix(tile, INK, 0.45), 2.2); for (let i = 0; i < 9; i++) { const x = -w / 2 + 40 + (i * (w - 80)) / 8; cutLine(p, [[x, -55], [x * 1.18, -9]], 1.1, INK, 1.4); } cutOut(p, box(0, -60, w - 62, 9, 3), mix(tile, '#ffffff', 0.2), tile, 1.5);
  if (n === 0) { door(52, RED); win(-52, 14, 40, 24); for (let i = 0; i < 2; i++) cutOut(p, box(-30, 50 - i * 17, 66, 16, 3), '#d9b070', '#b58846', 1.5); for (const x of [-48, -30, -12]) cutOut(p, oval(x, 25, 10, 6), '#a84a5a', '#7a2f44', 1.2); }
  if (n === 1) { door(-52, '#e9e0c4'); win(16, 14, 32, 24); cutOut(p, both(oval(44, 38, 44, 30), box(44, 58, 100, 40)), '#a8794a', '#7a5432', 1.5); for (const [x, y] of [[20, 36], [38, 32], [56, 32], [70, 38]]) cutOut(p, oval(x, y, 9, 11), '#fbf5e4', '#e0d2b0', 1.2); }
  if (n === 2) { door(0, INDIGO); win(-56, 18, 34, 26); for (const [x, c] of [[40, '#2d4a75'], [58, RED], [76, '#d59a45']] as [number, string][]) cutOut(p, c3([[x - 8, 2], [x + 8, 2], [x + 9, 34], [x + 5, 58], [x - 6, 54], [x - 8, 30]], 3), c, mix(c, '#ffffff', 0.25), 1.3); cutLine(p, [[30, 2], [88, 2]], 2.2, INK, 2.2); }
  if (n === 3) { door(-48, OCHRE); for (let i = 0; i < 3; i++) { cutOut(p, box(34, 14 + i * 19, 86, 7, 1), '#d9b070', '#b58846', 1.2); for (let q = 0; q < 5; q++) cutOut(p, circle(2 + q * 16, 7 + i * 19, 5.4), ['#d5603a', '#e0a040', '#b04a50'][(i + q) % 3], '#8a3428', 0.9); } }
  if (n === 4) { door(50, '#8a9a7a'); win(-34, 22, 62, 40); cutOut(p, box(-70, -76, 20, 34, 1), '#8a7a70', '#5a4e4a', 1.6); }
  if (n === 5) { door(54, '#6f9fb0'); win(16, 16, 26, 22); cutOut(p, both(circle(-40, 34, 36), box(-40, 56, 90, 44)), '#c9a070', '#94683c', 1.6); cutOut(p, oval(-40, 34, 34, 9), '#dfeaec', '#a9c6d6', 1.3); for (const [x, c] of [[-60, '#f4f1e6'], [-36, '#c8452f'], [-16, '#f4f1e6']] as [number, string][]) cutOut(p, c3([[x - 9, 34], [x - 7, 20], [x + 7, 19], [x + 10, 34], [x + 4, 46], [x - 5, 44]], 3), c, mix(c, '#8fa6bb', 0.3), 1.1); }
  if (n === 6) { door(-54, '#e6c04a'); cutOut(p, box(30, 36, 92, 40, 4), '#c9a070', '#94683c', 1.6); for (const x of [6, 30, 54]) { cutOut(p, circle(x, 24, 11), '#f6d35e', '#e0a93a', 1.3); p.fill(circle(x + 3, 21, 1.6), INK); p.fill(poly([[x + 9, 23], [x + 17, 26], [x + 9, 28]]), RED); } for (let i = 0; i < 6; i++) cutLine(p, [[-10 + i * 16, 42], [-2 + i * 16, 50]], 1.2, '#5a3a28', 0.8); }
  if (n === 7) { door(-70, RED); door(70, INDIGO); win(0, 12, 74, 26); cutOut(p, box(0, 52, 90, 20, 3), '#a9b2b4', '#77848c', 1.6); for (let i = 0; i < 3; i++) cutLine(p, arc([[-12 + i * 12, -16], [-17 + i * 12, -26], [-9 + i * 12, -36], [-14 + i * 12, -46]]), 2.6, '#f4f1e6', 1.6); }
  if (n === 8) { for (let i = 0; i < 4; i++) { const s = box(-66 + i * 44, 30, 40, 60, 1); ink(p, s, lit ? '#e6efc8' : '#a9c0b8', lit ? '#f3d58c' : '#7a988f'); p.fill(ringed(s, 1.6), INK); cutOut(p, c3([[-82 + i * 44, 58], [-76 + i * 44, 34], [-66 + i * 44, 44], [-56 + i * 44, 32], [-50 + i * 44, 58]], 3), '#6f9a5a', '#4a7048', 1.1); } }
  if (n === 9) { door(-56, '#b08ab0'); cutOut(p, box(30, 44, 100, 12, 2), '#a8794a', '#7a5432', 1.5); cutOut(p, box(30, 57, 88, 16, 2), '#a9c6d6', '#5f86a0', 1.5); for (const x of [8, 26, 46]) cutOut(p, c3([[x - 5, 30], [x + 5, 30], [x + 5, 54], [x + 11, 60], [x - 5, 60]], 3), '#e8bd98', '#cf9a74', 1.2); }
}
for (let n = 0; n < 10; n++) for (const l of [0, 1]) { add(`h${n}-${l}`, 270, 170, (p) => { p.shadow(box(0, 62, 220, 14, 6), 0, 6, 8, 0.4); house(p, n, !!l); }, 1.3); }
/** Snow on a roof of that breadth, laid over the house in winter. */
add('roofsnow', 270, 60, (p) => { snowOn(p, [[-100, 22], [-68, -8], [68, -8], [100, 22]], 13); }, 1.3); add('roofsnow7', 290, 60, (p) => { snowOn(p, [[-116, 22], [-84, -8], [84, -8], [116, 22]], 13); }, 1.3);

// ───────── Buckets, water, steam ─────────

const HEAT: [number, RGB][] = [[28, [196, 218, 230]], [40, [168, 206, 218]], [52, [214, 218, 178]], [64, [240, 208, 130]], [78, [238, 160, 82]], [95, [222, 84, 50]]];
/** From pale blue over straw and orange to vermilion. */
export function heat(t: number): RGB { let i = 0; while (i < HEAT.length - 2 && t > HEAT[i + 1][0]) i++; const [a, c] = HEAT[i], [b, e] = HEAT[i + 1], q = Math.max(0, Math.min(1, (t - a) / (b - a))); return [0, 1, 2].map((n) => c[n] + (e[n] - c[n]) * q) as RGB; }
export const hex = (c: RGB): string => '#' + c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
const bucket = (p: Pic, straw: boolean): void => {
  const s = poly([[-46, -22], [46, -22], [37, 46], [-37, 46]], 4), col = straw ? '#d9bc7a' : '#c08a58', low = straw ? '#a98544' : '#7f5434'; p.shadow(oval(0, 46, 40, 9), 0, 5, 6, 0.45); cutOut(p, s, col, low, 2.4); if (straw) { for (let i = 0; i < 15; i++) cutLine(p, [[-41 + i * 5.9, -18], [-34 + i * 4.9, 44]], 0.9, '#6b4a22', 0.7); for (const y of [-4, 26]) cutLine(p, arc([[-42, y], [0, y + 6], [42, y]]), 2.6, '#7a4a28', 2.6); } else { for (let i = 0; i < 6; i++) cutLine(p, [[-32 + i * 13, -16], [-26 + i * 10.6, 44]], 1.2, INK, 1); for (const y of [2, 32]) cutLine(p, arc([[-43 + y * 0.12, y], [0, y + 7], [43 - y * 0.12, y]]), 3, '#3a4658', 3); }
  for (const x of [-46, 46]) cutOut(p, box(x, -32, 9, 26, 2), col, low, 1.6); const r = oval(0, -22, 47, 15); ink(p, r, '#5a3a28', '#3a261c'); p.fill(ringed(r, 2.4), INK);
};
add('bucket', 124, 124, (p) => bucket(p, false), 2); add('bucketS', 124, 124, (p) => bucket(p, true), 2); add('shade', 130, 40, (p) => { const l = rgb(INK); p.fill(oval(0, 0, 62, 17), (_x, _y, d) => [l[0], l[1], l[2], Math.min(0.45, -d / 26)]); }, 0.6);
/** The water in a bucket, painted anew whenever its warmth changes. */
function pool(p: Pic, t: number): void { const s = oval(0, 0, 41, 11), c = heat(t); p.fill(s, (x, y) => { const n = soft(x * 0.06 + t, y * 0.16), k = 0.88 + n * 0.28; return [c[0] * k, c[1] * k, c[2] * k]; }); p.fill(ringed(s, 1.3), INK, 0.85); const many = t > 80 ? 7 : t > 66 ? 4 : 0; for (let i = 0; i < many; i++) { const x = ((i * 41) % 64) - 32, y = ((i * 17) % 12) - 6; p.fill(circle(x, y, 3.4), '#fff6e0', 0.9); p.fill(ringed(circle(x, y, 3.4), 0.7), INK, 0.7); } if (!many) for (const [x, y] of [[-16, -3], [10, 3]]) cutLine(p, arc([[x - 10, y], [x, y - 2], [x + 10, y]]), 1.2, '#ffffff', 0.6); }
/** Steam as it was cut in old prints: a soft body and curls along one edge. */
[0, 1, 2, 3].forEach((v) => add('steam' + v, 150, 210, (p) => {
  const f = v % 2 ? -1 : 1, body = c3([[f * -8, 98], [f * -30, 60], [f * -14, 20], [f * -40, -20], [f * -22, -62], [f * 4, -92], [f * 34, -70], [f * 40, -36], [f * 16, -8], [f * 34, 26], [f * 14, 62], [f * 10, 98]], 6);
  p.fill(body, (x, y, d) => { const t = (y + 100) / 200, n = soft(x * 0.03 + v * 7, y * 0.03), a = Math.min(1, -d / 16) * (0.35 + 0.6 * Math.sin(Math.min(1, t * 1.25) * Math.PI * 0.62)) * (0.75 + n * 0.5); return [255, 253, 246, Math.max(0, Math.min(0.94, a))]; });
  const curl = (x: number, y: number, r: number, s: number): void => { const l: P2[] = []; for (let i = 0; i <= 16; i++) { const q = i / 16, w = q * 4.6, z = r * (1 - q * 0.76); l.push([x + Math.cos(w * s + (s > 0 ? 2.6 : 0.5)) * z, y + Math.sin(w * s + (s > 0 ? 2.6 : 0.5)) * z]); } p.fill(line(l, 1.7, 0.7), '#8fa6bb', 0.75); };
  curl(f * -16, -48, 20, f); curl(f * 18, -30, 15, -f); curl(f * -10, 22, 14, f); if (v > 1) curl(f * 12, 48, 10, -f);
}, 1.1));
add('mist', 420, 240, (p) => { for (const [x, y, r] of [[-90, 20, 110], [40, -10, 120], [110, 40, 90]]) p.glow(x, y, r, '#fffdf4', 0.5, 1.2); }, 0.4);

// ───────── People of the town, from the belt up ─────────

interface Face { skin: string; hair: string; coat: string; extra: (p: Pic) => unknown; old?: boolean; nap?: boolean }
const S1 = '#f0cba6', S2 = '#dba77c', S3 = '#b98258';
const face = (name: string, f: Face): void => add('p-' + name, 180, 200, (p) => {
  cutOut(p, c3([[-78, 104], [-66, 48], [-28, 30], [28, 30], [66, 48], [78, 104]], 4), f.coat, mix(f.coat, INK, 0.35), 2.2); cutOut(p, poly([[-14, 26], [14, 26], [0, 60]], 1), CREAM, CREAM, 1.3); cutOut(p, box(0, 20, 24, 24, 5), f.skin, f.skin, 1.4); cutOut(p, c3([[-39, -20], [-28, -52], [0, -60], [28, -52], [39, -20], [30, 14], [0, 28], [-30, 14]], 5), f.skin, mix(f.skin, '#a8604a', 0.12), 2);
  for (const s of [-1, 1]) { if (f.nap) cutLine(p, arc([[s * 9, -12], [s * 15, -8], [s * 22, -12]]), 1.9, INK, 1.4); else { p.fill(oval(s * 15, -12, 3.6, 4.6), INK); } cutLine(p, arc([[s * 8, -25], [s * 15, -28], [s * 23, -25]]), 1.8, f.old ? '#8a8f96' : INK, 1); p.fill(oval(s * 22, 0, 6, 4), '#d9705a', 0.4); } cutLine(p, arc([[1, -8], [5, 0], [-1, 2]]), 1.2, INK, 1); cutLine(p, arc([[-9, 11], [0, 15], [9, 11]]), 1.8, '#7a2f28', 1.4); f.extra(p);
});
const cap = (c: string): ((p: Pic) => void) => (p) => { cutOut(p, c3([[-42, -28], [-36, -58], [0, -76], [36, -58], [42, -28], [0, -40]], 5), c, mix(c, INK, 0.3), 2); }; const bun = (c: string): ((p: Pic) => void) => (p) => { cutOut(p, circle(0, -78, 15), c, mix(c, INK, 0.3), 1.8); cutOut(p, c3([[-42, -16], [-38, -52], [0, -70], [38, -52], [42, -16], [26, -40], [0, -44], [-26, -40]], 5), c, mix(c, INK, 0.3), 1.9); };
const cloth = (c: string): ((p: Pic) => void) => (p) => { cutOut(p, c3([[-41, -26], [-34, -56], [0, -68], [34, -56], [41, -26], [0, -36]], 5), c, mix(c, INK, 0.2), 1.9); cutOut(p, c3([[34, -36], [56, -26], [48, -10], [34, -22]], 3), c, mix(c, INK, 0.3), 1.6); };
face('well', { skin: S2, hair: '#d8d4c8', coat: '#5f6f86', old: true, extra: (p) => { cloth('#f4f1e6')(p); cutOut(p, c3([[-22, 8], [0, 16], [22, 8], [16, 38], [0, 48], [-16, 38]], 4), '#ebe6da', '#bfc3c6', 1.6); } }); face('yam', { skin: S1, hair: '#3a2a20', coat: '#b0523c', extra: cloth('#d59a45') }); face('egg', { skin: S3, hair: '#2a2420', coat: '#e0c89a', extra: bun('#33291f') }); face('dye', { skin: S1, hair: '#33291f', coat: INDIGO, extra: (p) => { cloth('#6f8fae')(p); p.fill(c3([[-32, 4], [-24, 0], [-20, 8], [-28, 12]], 3), '#4a6fa0', 0.8); } }); face('dry', { skin: S2, hair: '#6a4028', coat: '#c98a5a', extra: (p) => { bun('#7a4a2c')(p); cutOut(p, circle(26, -58, 8), RED, '#8f2f24', 1.3); } });
face('room', { skin: S1, hair: '#c9c6c0', coat: '#7a8a6a', old: true, extra: (p) => { bun('#cfccc4')(p); for (const s of [-1, 1]) p.fill(ringed(circle(s * 15, -11, 11), 1.5), INK); } }); face('wash', { skin: S3, hair: '#2a2420', coat: '#8fb0ba', extra: cloth(RED) }); face('twins', { skin: S1, hair: '#33291f', coat: '#e0b04a', extra: (p) => { for (const s of [-1, 1]) cutOut(p, circle(s * 42, -46, 13), '#33291f', '#1d1814', 1.6); cutOut(p, c3([[-42, -18], [-36, -54], [0, -68], [36, -54], [42, -18], [24, -36], [0, -34], [-24, -36]], 5), '#33291f', '#1d1814', 1.8); } }); face('mayor', { skin: S1, hair: '#33291f', coat: '#3a3f52', nap: true, extra: (p) => { cutOut(p, box(0, -58, 92, 11, 4), '#2a2f40', '#1d2130', 1.8); cutOut(p, box(0, -82, 58, 42, 6), '#2a2f40', '#1d2130', 1.8); cutOut(p, c3([[-20, 5], [0, 9], [20, 5], [26, 11], [0, 15], [-26, 11]], 4), '#4d3a30', '#33291f', 1.2); } }); face('green', { skin: S2, hair: '#5a4a3a', coat: PINE, extra: (p) => { const s = c3([[-74, -34], [0, -88], [74, -34], [0, -46]], 4); cutOut(p, s, '#e0bf80', '#b08a48', 2); } }); face('tailor', { skin: S1, hair: '#6a4a34', coat: '#8f5f78', extra: (p) => { bun('#6a4a34')(p); cutLine(p, arc([[-40, 44], [0, 66], [40, 44]]), 4, OCHRE, 4); } }); face('post', { skin: S2, hair: '#33291f', coat: '#3f5f8a', extra: cap(RED) });

// ───────── Things that come with the days ─────────

add('chime', 60, 130, (p) => { cutLine(p, [[0, -60], [0, -36]], 1.4, INK, 1.4); cutOut(p, c3([[-20, 0], [-18, -26], [0, -38], [18, -26], [20, 0], [0, 5]], 5), '#a9c6d6', '#4a7fa8', 1.9); p.fill(circle(4, -18, 5), RED); cutLine(p, [[0, 2], [0, 24]], 1.3, INK, 1.3); cutOut(p, box(0, 40, 17, 32, 1), CREAM, '#e6d8b0', 1.4); }); add('chimeNo', 60, 130, (p) => { cutLine(p, [[0, -60], [0, -36]], 1.4, '#8fa6bb', 1.4); p.fill(ringed(c3([[-20, 0], [-18, -26], [0, -38], [18, -26], [20, 0], [0, 5]], 5), 1.4), '#8fa6bb'); });
add('bench', 130, 70, (p) => { cutOut(p, box(0, -8, 116, 14, 2), '#c08a58', '#8f6238', 1.8); for (const x of [-42, 42]) cutOut(p, box(x, 13, 11, 30), '#8f6238', '#5f3f28', 1.5); }); add('ruler', 60, 160, (p) => { cutOut(p, box(0, 0, 30, 146, 4), '#e6d8b0', '#c9b480', 2); for (let i = 0; i < 9; i++) cutLine(p, [[-13, -60 + i * 15], [i % 2 ? -2 : 5, -60 + i * 15]], 1.4, INK, 1.4); cutLine(p, [[6, 60], [6, -20]], 3, RED, 3); p.fill(circle(6, 62, 7), RED); }); add('board', 150, 130, (p) => { cutOut(p, box(0, 0, 132, 100, 3), '#3f5a50', '#2a4038', 2.2); p.fill(ringed(box(0, 0, 124, 92, 2), 3.6), '#a8794a'); for (const [y, w] of [[-22, 70], [0, 86], [22, 52]]) cutLine(p, arc([[-44, y], [-44 + w / 2, y + 2], [-44 + w, y - 1]]), 2, '#f4f1e6', 1.4); }); add('straw', 150, 130, (p) => { for (let i = 0; i < 9; i++) cutOut(p, box(-52 + i * 13, 0, 13, 100, 5), '#e0c27a', '#b08a48', 1.2); for (const y of [-26, 26]) cutLine(p, [[-60, y], [60, y]], 3, '#8f3a2c', 3); }); add('bridge', 260, 150, (p) => { cutOut(p, c3([[-120, 60], [-70, 14], [0, 0], [70, 14], [120, 60], [70, 38], [0, 26], [-70, 38]], 5), RED, '#8f2f24', 2); for (const x of [-72, -24, 24, 72]) cutOut(p, box(x, -20 + Math.abs(x) * 0.12, 8, 60), '#8f3a2c', '#5f241c', 1.4); cutOut(p, poly([[-112, -34], [-70, -66], [70, -66], [112, -34]], 1), '#54617a', '#2f4468', 2); snowOn(p, [[-108, -36], [-70, -66], [70, -66], [108, -36]], 8); });
add('carp', 90, 50, (p) => { cutOut(p, c3([[-30, 0], [-6, -12], [24, -7], [34, 0], [24, 7], [-6, 12]], 5), '#e0704a', '#f4e6d0', 1.5); cutOut(p, c3([[-28, 0], [-43, -13], [-39, 0], [-43, 13]], 3), '#e0704a', '#c8452f', 1.3); p.fill(circle(26, -2, 1.8), INK); }); add('flake', 20, 20, (p) => p.fill(circle(0, 0, 6), '#ffffff', 0.95)); add('leaf', 26, 26, (p) => cutOut(p, c3([[-10, 2], [0, -9], [10, -2], [2, 9]], 4), '#d5703a', '#a8442c', 1)); add('petal', 22, 22, (p) => cutOut(p, c3([[-7, 0], [0, -7], [7, 0], [0, 7]], 4), '#f6d5cc', '#efb5a8', 0.7));

// ───────── Signs ─────────

const icon = (name: string, draw: Draw): void => add('i-' + name, 64, 64, draw, 2); const st = (p: Pic, l: P2[], w = 3.4, c = INK): unknown => p.fill(line(l, w / 1.6), c);
icon('pail', (p) => { cutOut(p, poly([[-22, -10], [22, -10], [17, 24], [-17, 24]], 2), '#c08a58', '#8f6238', 2); p.fill(line(arc([[-20, -10], [0, -30], [20, -10]]), 1.8), INK); }); icon('undo', (p) => { st(p, arc([[-14, -10], [8, -14], [20, 2], [8, 17], [-12, 15]]), 5.4); st(p, [[-6, -22], [-17, -10], [-4, 0]], 5.4); }); icon('again', (p) => { const l: P2[] = []; for (let i = 0; i <= 12; i++) l.push([Math.cos(-0.6 + i * 0.44) * 18, Math.sin(-0.6 + i * 0.44) * 18]); st(p, l, 5.4); st(p, [[4, -22], [17, -12], [21, -27]], 5); }); icon('night', (p) => { p.fill(cut(circle(0, 0, 23), circle(11, -7, 19)), OCHRE); p.fill(ringed(cut(circle(0, 0, 23), circle(11, -7, 19)), 1.6), INK); }); icon('menu', (p) => { for (const y of [-14, 0, 14]) st(p, [[-18, y], [18, y]], 5); }); icon('board', (p) => { cutOut(p, box(0, 0, 50, 38, 2), '#3f5a50', '#2a4038', 2); for (const y of [-7, 5]) st(p, [[-16, y], [10, y]], 3, '#f4f1e6'); }); icon('days', (p) => { cutOut(p, box(0, 3, 46, 42, 2), CREAM, '#f2e8cf', 2); cutOut(p, box(0, -13, 46, 11), RED, RED, 2); for (const x of [-13, 0, 13]) for (const y of [2, 14]) p.fill(circle(x, y, 3), INK); }); icon('coin', (p) => { cutOut(p, circle(0, 0, 22), '#e0b04a', '#b57f2a', 2); p.fill(box(0, 0, 11, 11), INK); }); icon('go', (p) => { st(p, [[-20, 0], [18, 0]], 5.4); st(p, [[4, -14], [20, 0], [4, 14]], 5.4); }); icon('goL', (p) => { st(p, [[-20, 0], [18, 0]], 5.4, '#fff8e6'); st(p, [[4, -14], [20, 0], [4, 14]], 5.4, '#fff8e6'); }); icon('tick', (p) => st(p, [[-17, 0], [-5, 13], [18, -15]], 6.4, RIGHT)); icon('chime', (p) => { cutOut(p, c3([[-17, 4], [-15, -16], [0, -26], [15, -16], [17, 4], [0, 8]], 5), '#a9c6d6', '#4a7fa8', 1.9); st(p, [[0, 6], [0, 14]], 2.4); cutOut(p, box(0, 21, 12, 15), CREAM, CREAM, 1.4); });
add('ring', 100, 100, (p) => p.fill(ringed(box(0, 0, 90, 90, 10), 3.4), RED)); add('point', 70, 90, (p) => { const s = join([line([[-6, -34], [0, 4]], 8), box(4, 14, 34, 30, 10)], 7); p.shadow(s, 2, 4, 4, 0.4); cutOut(p, s, '#f0cba6', '#e0b088', 2); cutOut(p, box(4, 35, 40, 15, 2), RED, '#8f2f24', 1.8); });

// ───────── Title and cover ─────────

const sit = (p: Pic, name: string, x: number, y: number, k = 1): void => { const o = PICS[name], q = new Pic(o.size[0], o.size[1], p.k * k); o.draw(q); p.stamp(q, x, y); };
const lead = (p: Pic, big: number, y: number): void => { const w = new Pic(124, 124, p.k * big); bucket(w, false); p.stamp(w, 0, y); const q = new Pic(96, 30, p.k * big); pool(q, 95); p.stamp(q, 0, y - 22 * big); sit(p, 'steam0', -30 * big * 0.5, y - 128 * big * 0.86, big * 0.95); sit(p, 'steam1', 34 * big * 0.5, y - 112 * big * 0.86, big * 0.8); };
add('title', FULLW, FULLH, (p) => { town(p, 4); for (let i = 0; i < 6; i++) { const [x, y] = HOUSE[i]; sit(p, `h${[0, 7, 2, 4, 1, 6][i]}-1`, x * 1.05, -y + 30, 1); sit(p, i === 1 ? 'roofsnow7' : 'roofsnow', x * 1.05, -y + 30 - 52, 1); } lead(p, 2.1, 330); }, 0.75);
add('cover', 1200, 800, (p) => { const q = new Pic(FULLW, FULLH, p.k * 1.24); town(q, 4, true); p.stamp(q, 0, 400); for (const [n, x, y] of [[0, -400, -130], [7, 400, -160], [2, -420, 110], [1, 410, 90]]) { sit(p, `h${n}-1`, x, y, 1.45); sit(p, n === 7 ? 'roofsnow7' : 'roofsnow', x, y - 75, 1.45); } lead(p, 3.1, 215); }, 1);

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
export function drawn(name: string): Pic { const q = PICS[name], p = new Pic(q.size[0], q.size[1], q.k); q.draw(p); return p; }
const ready = new Set<string>(), POOL: [number, number] = [96, 30];
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  if (name.startsWith('pool')) { if (!ready.has(name)) { const p = new Pic(POOL[0], POOL[1], 1.6); pool(p, Number(name.slice(4))); paint(ctx).write(name, p.done(), { width: POOL[0], height: POOL[1] }); ready.add(name); } return POOL; }
  const size = SIZES[name]; if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).done(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Forgets the large pictures that are not needed now. */
export function clear(ctx: Ctx, ...keep: string[]): void { for (const n of [...ready]) if (SIZES[n] && SIZES[n][0] * SIZES[n][1] > 400000 && !keep.includes(n)) { ready.delete(n); paint(ctx).drop(n); } }
void grow; void SKY;
