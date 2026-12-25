// Every picture of the game. Each has a name: if FILES holds a picture of that name it is used, otherwise it is painted here (wash.ts).
// Seen from above: pigment in shallow water, from grey-blue over green, yellow and orange to pink, and white salt. Everything else is quiet earth and wood.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import type { SkinStyle } from '../../../engine/api/skin';
import { box, circle, curve, cut, grow, join, line, mix, move, noise, oval, Pic, poly, rgb, ringed, soft, type RGB, type Shape } from './wash';

/** Finished picture files by name, e.g. { title: 'pics/title.jpg' }. Empty for now: everything is painted. */
export const FILES: Record<string, string> = {};

export const PAPER = '#f4efe4', INK = '#33413f', CREAM = '#fbf8f0', EARTH = '#b9a589', WOOD = '#8f6f4e', SALT = '#fdfcf8', ROSE = '#d9756a', SEA = '#4e8794';
export const W = 1280, H = 720, FULLW = 1700, FULLH = 980;

const edge = (c: string, w = 2): { color: string; width: number } => ({ color: c, width: w });
export const SKIN: SkinStyle = {
  font: 'sign',
  button: { color: CREAM, color2: '#efe8d8', radius: 14, edge: 4, edgeColor: '#b5a688', gloss: 0, highlight: 0, border: edge('#6d6a58', 1.5), text: { size: 30, color: INK } },
  buttons: {
    primary: { color: '#f3c9b4', color2: '#eab196', edgeColor: '#a86a50', border: edge('#7a4a38', 1.5), text: { color: '#3d2a22' } },
    on: { color: '#d5e6df', color2: '#bdd8cf', edgeColor: '#6f9a90', border: edge('#3f6a62', 1.5), text: { color: '#24433e' } },
    dull: { color: '#dcd5c4', color2: '#dcd5c4', edgeColor: '#bcb29c', border: edge('#9a917d', 1.5), text: { color: '#746c5a' } },
  },
  panel: { color: CREAM, color2: '#f1ebdd', radius: 12, edge: 0, highlight: 0, border: edge('#8d8670', 1.5) },
  panels: {
    card: { color: CREAM, color2: '#f3eee1', radius: 12, highlight: 0, edge: 0, border: edge('#8d8670', 1.5) }, pick: { color: '#fdeee2', color2: '#f8dccb', radius: 12, highlight: 0, edge: 0, border: edge('#c26a52', 3) }, tag: { color: '#e9d5b2', color2: '#d8bd92', radius: 6, highlight: 0, edge: 0, border: edge('#7a5d3e', 2) }, tagon: { color: '#fbe9c9', color2: '#f3d6a4', radius: 6, highlight: 0, edge: 0, border: edge('#c2553f', 4) },
    chip: { color: '#26393cdc', color2: '#26393cdc', radius: 14, highlight: 0, edge: 0 }, veil: { color: '#f4efe4f4', color2: '#e6e0cff4', radius: 0, highlight: 0, edge: 0 },
  },
  dialog: { title: { color: INK }, text: { color: INK } },
};

type Draw = (p: Pic) => unknown; type P2 = [number, number];
interface Item { size: [number, number]; draw: Draw; k: number }
const PICS: Record<string, Item> = {};
const add = (name: string, w: number, h: number, draw: Draw, k = 1.5): void => { PICS[name] = { size: [w, h], draw: draw, k: k }; };
const c3 = (l: P2[], n = 5): Shape => poly(curve(l, n));
const arc = (l: P2[], n = 5): P2[] => curve(l, n, false);
const whole = box(0, 0, 4000, 4000);

// ───────── The pans ─────────

/** Middle and size of every pan on the screen, y upwards; from the sea to the salt they get smaller. */
const WIDE = [200, 180, 164, 148, 134, 124, 160], TALL = [280, 270, 258, 246, 234, 224, 240], GAP = 22;
export const PLACE: { x: number; y: number; w: number; h: number }[] = []; { let x = -621; WIDE.forEach((w, i) => { PLACE.push({ x: x + w / 2, y: 72, w: w, h: TALL[i] }); x += w + GAP; }); }
/** Where the six gates stand. */
export const GATE = PLACE.slice(0, 6).map((p, i) => ({ x: p.x + p.w / 2 + GAP / 2, y: 72 - 30 - (i % 2) * 24 }));

const RAMP: [number, RGB][] = [[3, [98, 142, 164]], [5.5, [104, 156, 158]], [8.5, [98, 160, 116]], [12, [142, 166, 78]], [16, [204, 184, 72]], [19.5, [228, 158, 66]], [23, [222, 112, 78]], [25, [230, 150, 140]], [27, [240, 196, 190]]];
/** The colour of brine: the stronger, the stranger. */
export function brine(d: number): RGB { let i = 0; while (i < RAMP.length - 2 && d > RAMP[i + 1][0]) i++; const [a, c] = RAMP[i], [b, e] = RAMP[i + 1], t = Math.max(0, Math.min(1, (d - a) / (b - a))); return [0, 1, 2].map((q) => c[q] + (e[q] - c[q]) * t) as RGB; }
export const waterName = (i: number, side: number): string => `water${i}-${side}`;
const rag = (w: number, h: number, seed: number, inset: number): Shape => { const b = box(0, 0, w, h, 16); return { d: (x, y) => b.d(x, y) + inset + (soft(x * 0.03 + seed * 9, y * 0.03 + seed) - 0.5) * (6 + inset * 1.1), box: b.box }; };
/** One pan as it is today: how much water, how strong, how much salt has grown, whether its floor is black. */
export function water(p: Pic, i: number, o: { w: number; d: number; salt: number; black: boolean; seed: number }): void {
  const { w, h } = PLACE[i], low = Math.max(0, Math.min(1, (12 - o.w) / 10)), pan = rag(w, h, i, 0), inset = 3 + low * 26, wet = rag(w - 4, h - 4, i, inset), floor: RGB = o.black ? [62, 62, 66] : [176, 152, 120], crust = i >= 3 ? 0.75 : i === 2 ? 0.25 : 0, s = o.seed * 3.7;
  p.fill(pan, (x, y) => { const n = (noise(x * 0.09, y * 0.09) - 0.5) * 26 + (noise(x * 0.6, y * 0.6) - 0.5) * 12, white = Math.max(0, Math.min(1, crust * (0.3 + noise(x * 0.12 + 5, y * 0.12) * 1.1))); return [0, 1, 2].map((q) => (floor[q] + n) * (1 - white) + [240, 234, 220][q] * white) as RGB; });
  p.fill(wet, (x, y, d) => {
    const u = x * 0.011, v = y * 0.011, a = soft(u + s, v), b = soft(u * 1.7 + a * 1.6 + 7, v * 1.7 - a * 1.4 + s), c = brine(o.d + (b - 0.5) * (1.6 + o.d * 0.16)), rim = Math.max(0, 1 + d / 9), thin = low * 0.32, tone = 0.8 + b * 0.36 - rim * 0.18 + (noise(x * 0.9, y * 0.9) - 0.5) * 0.07, sky = Math.max(0, soft(u * 0.8 + 3 + s * 0.6, v * 1.3 + 9) - 0.56) * 1.3, dark = o.black ? 0.84 : 1;
    return [0, 1, 2].map((q) => { const wash = Math.min(255, c[q] * tone * dark * 1.06), seen = wash * (1 - thin) + floor[q] * thin; return seen + (252 - seen) * sky; }) as RGB;
  });
  p.fill(ringed(wet, 1.1), '#fdfaf0', 0.5);
  if (o.salt > 0.01) { // First a down of white at the rim, then single floating squares, at last whole fields.
    const much = Math.min(1, o.salt / 1.1); p.fill(wet, (x, y, d) => { const n = soft(x * 0.05 + 2, y * 0.05 + 8) * 0.75 + noise(x * 0.32, y * 0.32) * 0.25, near = Math.max(0, 1 + d / (18 + much * 60)); return [253, 252, 248, Math.max(0, Math.min(0.96, (n * 0.7 + near * 0.62 - 1.02 + much * 0.72) * 3.4))]; });
    const many = Math.round(12 + much * 80); for (let q = 0; q < many; q++) { const x = ((q * 137.5 + 31) % (w - 40)) - (w - 40) / 2, y = ((q * 89.3 + 17) % (h - 40)) - (h - 40) / 2, r = 2.6 + ((q * 53) % 10) * 0.52 * (0.6 + much); const f = move(box(0, 0, r * 2, r * 2, 0.8), x, y, (q * 41) % 90); p.fill(move(box(0, 0, r * 2, r * 2, 0.8), x + 1, y + 1.6, (q * 41) % 90), '#a86f66', 0.3); p.fill(f, SALT, 0.96); p.fill(move(box(0, 0, r, r, 0.4), x, y, (q * 41) % 90), '#e6e2dc', 0.8); }
  }
}

// ───────── Shore, earth, wood ─────────

const earth = (p: Pic, s: Shape, c = EARTH, vary = 1): void => { const b = rgb(c); p.fill(s, (x, y) => { const n = ((soft(x * 0.012, y * 0.012) - 0.5) * 44 + (noise(x * 0.12, y * 0.12) - 0.5) * 18 + (noise(x * 0.8, y * 0.8) - 0.5) * 12) * vary; return [b[0] + n, b[1] + n * 0.94, b[2] + n * 0.84]; }); };
const wood = (p: Pic, s: Shape, c = WOOD, up = false): void => { const b = rgb(c); p.shadow(s, 2, 4, 4, 0.3); p.fill(s, (x, y) => { const n = (noise(up ? x * 0.5 : x * 0.03, up ? y * 0.03 : y * 0.5) - 0.5) * 46 + (noise(x * 0.8, y * 0.8) - 0.5) * 10; return [b[0] + n, b[1] + n * 0.9, b[2] + n * 0.8]; }); p.fill(ringed(s, 0.9), '#4d3a28', 0.55); };
const sea = (p: Pic, s: Shape): unknown => p.fill(s, (x, y) => { const a = soft(x * 0.006, y * 0.012), b = soft(x * 0.014 + a * 2, y * 0.03 + 4), t = 0.72 + b * 0.5; return [78 * t + 18, 132 * t + 14, 146 * t + 12]; });
/** The land with the beds of the pans left as hollows; the sea lies at the upper edge. */
function land(p: Pic, huts = true): void {
  earth(p, whole); const shore: P2[] = []; for (let x = -880; x <= 880; x += 40) shore.push([x, -232 + (soft(x * 0.006, 2) - 0.5) * 60 - Math.max(0, x) * 0.05]); const s = poly([[-900, -700], [900, -700], ...shore.slice().reverse()]); p.shadow(s, 0, 10, 26, 0.3, '#6f5b40'); sea(p, s); for (const [o, a] of [[0, 0.9], [-14, 0.5], [-34, 0.3]]) p.fill(line(shore.map(([x, y]) => [x, y + o + noise(x * 0.05, o) * 8] as P2), o ? 1.6 : 3.4), '#fbfaf2', a);
  for (const r of PLACE) { const b = box(r.x, -r.y, r.w + 20, r.h + 20, 20); earth(p, b, '#a08c70'); p.shadow(box(r.x, -r.y, r.w + 4, r.h + 4, 16), 0, 0, 5, 0.5, '#4d3f2e'); }
  const c0 = box(PLACE[0].x, -252, 34, 74, 3); sea(p, c0); p.fill(ringed(c0, 2), '#7a6448', 0.7);
  if (huts) { p.fill(poly([[-900, 268], [900, 268], [900, 226], [-900, 226]], 8), (x, y) => { const n = (noise(x * 0.1, y * 0.1) - 0.5) * 24; return [206 + n, 192 + n, 164 + n, 0.8]; }); }
  for (let i = 0; i < 150; i++) { const x = -850 + ((i * 173) % 1700), y = 90 + ((i * 97) % 380); if (y < 130 && Math.abs(x) < 640) continue; const g = i % 3 ? '#8f9a68' : '#a8ab7c'; for (let q = 0; q < 4; q++) p.fill(line([[x + q * 3, y], [x + q * 4 - 5, y - 8 - (i + q * 5) % 9]], 1.3, 0.5), g, 0.75); }
}
add('land', FULLW, FULLH, (p) => land(p), 0.8);
for (const [n, open] of [['gate0', 0], ['gate1', 1]] as [string, number][]) add(n, 64, 92, (p) => { wood(p, box(0, -34, 46, 12, 2)); wood(p, box(0, 34, 46, 12, 2)); if (open) { p.fill(box(0, 0, 40, 56, 6), (x, y) => { const w = noise(x * 0.06, y * 0.4); return [236, 240, 232, 0.35 + w * 0.5]; }); wood(p, move(box(0, 0, 9, 54, 2), 15, -4, 34), '#a5835c', true); } else wood(p, box(0, 0, 12, 58, 2), '#a5835c', true); });
/** A roof of reeds, one for each pan. */
PLACE.forEach((r, i) => add('roof' + i, r.w + 30, r.h + 34, (p) => { const s = box(0, 0, r.w + 14, r.h + 16, 6); p.shadow(s, 6, 12, 10, 0.4); p.fill(s, (x, y) => { const n = noise(x * 0.42, y * 0.02) * 0.6 + noise(x * 1.1, y * 0.05) * 0.4, t = 0.72 + n * 0.5 - Math.abs(y) / r.h * 0.12; return [214 * t, 186 * t, 132 * t]; }); for (const y of [-r.h * 0.32, 0, r.h * 0.32]) wood(p, box(0, y, r.w + 18, 7, 2), '#9a7a54'); p.fill(ringed(s, 1), '#6b5233', 0.6); }, 1.1));
add('plug', 74, 74, (p) => { p.fill(circle(0, 0, 30), '#6f5b44', 0.5); wood(p, circle(0, 0, 25), '#a5835c'); p.fill(ringed(circle(0, 0, 14), 1.4), '#4d3a28', 0.6); wood(p, box(0, 0, 10, 34, 4), '#7a5b3c'); });
add('rake', 170, 250, (p) => { wood(p, box(0, 32, 9, 176, 4), '#b5936a', true); wood(p, box(0, -62, 142, 17, 4), '#9a7a54'); for (let i = 0; i < 9; i++) wood(p, box(-62 + i * 15.5, -78, 5, 18, 1), '#9a7a54'); const c = '#e8bd98'; for (const y of [62, 98]) { p.shadow(oval(4, y, 15, 11), 1, 3, 3, 0.3); p.fill(oval(4, y, 15, 11), c); p.fill(ringed(oval(4, y, 15, 11), 0.8), '#8f5f45', 0.6); for (const x of [-6, 0, 6]) p.fill(line([[x + 4, y - 9], [x + 4, y - 2]], 0.7), '#8f5f45', 0.5); } });
add('groove', 150, 200, (p) => { for (let i = 0; i < 9; i++) p.fill(line(arc([[-62 + i * 15.5, -96], [-60 + i * 15.5, 0], [-63 + i * 15.5, 96]]), 1.5), '#c98d84', 0.7); });
const heap = (p: Pic, r: number, c: string, d: string): void => { const s = c3([[-r, r * 0.42], [-r * 0.62, -r * 0.3], [-r * 0.1, -r * 0.78], [r * 0.5, -r * 0.4], [r, r * 0.4], [0, r * 0.62]]), a = rgb(c), b = rgb(d); p.shadow(s, 3, 6, 7, 0.32); p.fill(s, (x, y) => { const t = Math.max(0, Math.min(1, 0.5 + (x * 0.5 + y) / r * 0.5 + (noise(x * 0.3, y * 0.3) - 0.5) * 0.5)), n = (noise(x * 0.9, y * 0.9) - 0.5) * 16; return [0, 1, 2].map((q) => a[q] + (b[q] - a[q]) * t + n) as RGB; }); for (let i = 0; i < 16; i++) { const x = (((i * 61) % 100) / 50 - 1) * r * 0.62, y = (((i * 37) % 60) / 60 - 0.45) * r * 0.7; p.fill(move(box(0, 0, 4.4, 4.4, 0.6), x, y, i * 23), i % 2 ? '#ffffff' : d, 0.75); } };
['#fffefb,#dcd6cc', '#e2dfd8,#a9a59c', '#e6d9b8,#b59a68'].forEach((v, i) => add('heap' + i, 120, 96, (p) => { const [a, b] = v.split(','); heap(p, 46, a, b); }));
add('basket', 170, 110, (p) => { const s = oval(0, 8, 76, 42); p.shadow(s, 4, 8, 8, 0.35); p.fill(s, (x, y) => { const n = noise(x * 0.3 + Math.floor(y / 6) * 3, y * 0.18), t = 0.7 + n * 0.5; return [196 * t, 158 * t, 106 * t]; }); p.fill(ringed(oval(0, 2, 70, 36), 4), '#8f6f4e'); p.fill(oval(0, 2, 64, 31), '#6b5236', 0.9); });
add('cloud', 620, 360, (p) => { for (const [x, y, r] of [[-130, 20, 150], [20, -30, 170], [150, 30, 140], [0, 60, 130]]) p.glow(x, y, r, '#1e3036', 0.34, 1.1); }, 0.4);
add('dusk', FULLW, FULLH, (p) => p.fill(whole, (_x, y) => { const t = Math.max(0, Math.min(1, (y + 420) / 840)); return [214 - 70 * t, 128 - 40 * t, 96 + 30 * t, 0.42]; }), 0.2);
add('lampglow', 760, 620, (p) => p.glow(0, 0, 300, '#ffd58a', 0.75, 1.5), 0.4);

// ───────── Houses, people from behind, birds ─────────

const roof = (p: Pic, pts: P2[], c: string): void => { const s = poly(pts, 2), b = rgb(c); p.shadow(s, 4, 8, 7, 0.36); p.fill(s, (x, y) => { const t = 0.82 + noise(x * 0.3, y * 0.05) * 0.3 + (Math.floor((y + 200) / 7) % 2 ? 0.04 : -0.04); return [b[0] * t, b[1] * t, b[2] * t]; }); p.fill(ringed(s, 1), '#4a3a30', 0.55); };
add('hut', 200, 150, (p) => { earth(p, box(0, 34, 140, 60, 2), '#d9cdb4', 0.5); p.fill(box(24, 40, 32, 48, 2), '#6b5236'); p.fill(box(-32, 32, 30, 24, 2), '#8fa39c'); roof(p, [[-92, 10], [-58, -52], [58, -52], [92, 10]], '#c8ab74'); p.fill(line([[-58, -52], [58, -52]], 4), '#8f6f4e'); });
add('tofu', 210, 150, (p) => { earth(p, box(0, 34, 160, 60, 2), '#ece6d8', 0.4); p.fill(box(-40, 40, 40, 48, 2), '#6b5236'); roof(p, [[-100, 8], [-76, -48], [76, -48], [100, 8]], '#7f8f8c'); wood(p, box(36, 40, 72, 9, 2)); for (const x of [16, 40, 60]) { p.fill(box(x, 28, 18, 14, 2), '#fffefa'); p.fill(ringed(box(x, 28, 18, 14, 2), 0.8), '#a9a59c', 0.8); } p.fill(box(-40, 22, 44, 16, 1), '#5d8490'); });
for (let i = 0; i < 4; i++) add('barn' + i, 250, 170, (p) => { earth(p, box(0, 34, 200, 86, 2), '#cbb894', 0.5); p.fill(box(0, 40, 150, 72, 2), '#5a4632'); if (i) { const r = [0, 34, 52, 70][i]; const h = new Pic(180, 120, p.k); heap(h, r, '#fffefb', '#dcd6cc'); p.stamp(h, 0, 76 - r * 0.6); } roof(p, [[-122, -2], [-84, -70], [84, -70], [122, -2]], '#a3654c'); for (const x of [-77, 77]) wood(p, box(x, 38, 12, 80, 1), WOOD, true); });
for (const [n, on] of [['lamp0', 0], ['lamp1', 1]] as [string, number][]) add(n, 90, 200, (p) => { wood(p, box(0, 34, 10, 124, 2), WOOD, true); const s = box(0, -44, 40, 50, 6); if (on) p.glow(0, -44, 44, '#ffd58a', 0.9, 1.2); p.shadow(s, 2, 4, 4, 0.3); p.fill(s, on ? '#ffe3a8' : '#dfe6df'); p.fill(ringed(s, 2.4), '#4d3a28'); roof(p, [[-30, -66], [0, -88], [30, -66]], '#7a5b3c'); });
add('cart', 220, 150, (p) => { wood(p, box(-10, 10, 150, 34, 3)); for (const x of [-60, 34]) { p.shadow(circle(x, 38, 25), 2, 5, 4, 0.3); p.fill(ringed(circle(x, 38, 22), 4), '#5a4632'); for (let i = 0; i < 4; i++) p.fill(line([[x + Math.cos(i * 0.785) * 20, 38 + Math.sin(i * 0.785) * 20], [x - Math.cos(i * 0.785) * 20, 38 - Math.sin(i * 0.785) * 20]], 1.8), '#5a4632'); } p.fill(line([[64, 10], [102, -4]], 4), WOOD); for (const [x, c] of [[-54, '#e6dfcd'], [-16, '#d8ccb0'], [22, '#e6dfcd']] as [number, string][]) { const s = c3([[x - 21, -6], [x - 18, -36], [x, -46], [x + 18, -36], [x + 21, -6]]); p.shadow(s, 2, 4, 4, 0.3); earth(p, s, c, 0.4); p.fill(ringed(s, 1), '#7a6448', 0.6); } });
/** People are only seen from behind. */
const back = (p: Pic, coat: string, hair: string, more: (p: Pic) => void): void => { const b = rgb(coat), s = c3([[-86, 130], [-78, 40], [-44, 4], [0, -8], [44, 4], [78, 40], [86, 130]]); p.shadow(s, 4, 8, 9, 0.3); p.fill(s, (x, y) => { const n = (noise(x * 0.06, y * 0.03) - 0.5) * 34 + (noise(x * 0.7, y * 0.7) - 0.5) * 9 - Math.max(0, x) * 0.18; return [b[0] + n, b[1] + n, b[2] + n]; }); p.fill(line(arc([[-2, 4], [2, 60], [-1, 128]]), 1.2), '#33413f', 0.35); p.fill(box(0, -16, 34, 34, 8), '#e3b793'); const h = oval(0, -58, 44, 50), a = rgb(hair); p.fill(h, (x, y) => { const n = (noise(x * 0.25, y * 0.04) - 0.5) * 40; return [a[0] + n, a[1] + n, a[2] + n]; }); more(p); };
add('p-granny', 200, 270, (p) => back(p, '#7f8fa0', '#c9c6c0', (q) => { q.fill(circle(0, -96, 22), '#d6d3cd'); q.fill(line([[-26, -104], [28, -88]], 2.6), '#c2553f'); q.fill(c3([[-52, 10], [0, -10], [52, 10], [30, 30], [0, 22], [-30, 30]]), '#c98d84'); }));
add('p-merchant', 200, 270, (p) => back(p, '#8d7a5c', '#54483e', (q) => { const s = oval(0, -74, 82, 26); q.shadow(s, 2, 6, 6, 0.3); roof(q, [[-84, -66], [-14, -118], [14, -118], [84, -66], [40, -52], [-40, -52]], '#d0b27c'); q.fill(line([[-70, 40], [58, 124]], 7), '#6b5236'); })); add('p-old', 200, 270, (p) => back(p, '#5d6b70', '#a9a59c', (q) => { q.fill(c3([[-50, -66], [-42, -104], [0, -116], [42, -104], [50, -66]]), '#4a5558'); q.fill(box(0, -68, 104, 11, 4), '#3b4447'); }));
add('egret', 110, 120, (p) => { p.fill(line(arc([[2, 26], [0, 44], [4, 56]]), 1.8), '#4d4a40'); p.fill(line(arc([[12, 26], [14, 44], [10, 56]]), 1.8), '#4d4a40'); const s = c3([[-34, 22], [-12, -2], [16, 0], [28, 14], [12, 30], [-14, 30]]); p.shadow(s, 3, 6, 5, 0.25); p.fill(s, '#fffefb'); p.fill(line(arc([[22, 10], [34, -8], [22, -26], [28, -44]]), 6, 4), '#fffefb'); p.fill(circle(30, -46, 8), '#fffefb'); p.fill(line([[36, -46], [52, -42]], 2, 0.8), '#d9a24b'); p.fill(circle(32, -48, 1.5), INK); p.fill(ringed(s, 0.8), '#a9a59c', 0.7); });
add('shrimp', 44, 26, (p) => { p.fill(line(arc([[-16, 4], [-4, -5], [10, -2], [15, 6]]), 3.6, 1.6), '#c9402f', 0.75); p.fill(line([[-16, 4], [-21, -2]], 0.8), '#c9402f', 0.7); }, 2);

// ───────── Signs ─────────

const icon = (name: string, draw: Draw): void => add('i-' + name, 64, 64, draw, 2); const st = (p: Pic, l: P2[], w = 3.4, c = INK): void => { p.fill(line(l, w / 1.6), c); };
icon('sun', (p) => { p.fill(circle(0, 0, 13), '#e9a13b'); for (let i = 0; i < 8; i++) st(p, [[Math.cos(i * 0.785) * 18, Math.sin(i * 0.785) * 18], [Math.cos(i * 0.785) * 26, Math.sin(i * 0.785) * 26]], 3.6, '#e9a13b'); }); icon('rain', (p) => { p.fill(join([circle(-10, -6, 11), circle(5, -12, 14), circle(15, -3, 10), box(2, 0, 34, 13, 6)], 2), '#8fb0ba'); for (const x of [-12, 1, 14]) st(p, [[x, 12], [x - 4, 24]], 3.6, '#4e8794'); }); icon('roof', (p) => { p.fill(poly([[-28, 6], [0, -18], [28, 6]], 2), '#c8a468'); for (const x of [-20, 20]) st(p, [[x, 8], [x, 23]], 4, WOOD); p.fill(line([[-28, 6], [28, 6]], 2), WOOD); }); icon('rake', (p) => { st(p, [[8, 26], [-4, -12]], 4, WOOD); st(p, [[-22, -8], [14, -18]], 5, WOOD); for (let i = 0; i < 5; i++) st(p, [[-20 + i * 8.4, -9 - i * 2.4], [-23 + i * 8.4, -19 - i * 2.4]], 3, WOOD); }); icon('pour', (p) => { p.fill(c3([[0, -26], [16, 2], [11, 19], [0, 24], [-11, 19], [-16, 2]]), '#c9a64b'); p.fill(line([[-22, -22], [22, 24]], 2.4), ROSE); }); icon('shop', (p) => { p.fill(c3([[-22, 24], [-24, -4], [0, -12], [24, -4], [22, 24]]), '#d8bd92'); p.fill(line(arc([[-12, -8], [-9, -24], [9, -24], [12, -8]]), 2.4), WOOD); p.fill(circle(0, 8, 7), '#e9a13b'); });
icon('coin', (p) => { p.fill(circle(0, 0, 22), '#d9a24b'); p.fill(ringed(circle(0, 0, 17), 1.4), '#8f6420'); p.fill(box(0, 0, 11, 11, 1), '#8f6420'); });  icon('play', (p) => p.fill(poly([[-12, -18], [18, 0], [-12, 18]], 3), INK));  icon('fast', (p) => { p.fill(poly([[-22, -16], [2, 0], [-22, 16]], 2), INK); p.fill(poly([[2, -16], [26, 0], [2, 16]], 2), INK); }); icon('menu', (p) => { for (const y of [-14, 0, 14]) st(p, [[-18, y], [18, y]], 4); });  icon('up', (p) => { st(p, [[-16, 8], [0, -10], [16, 8]], 6); }); icon('down', (p) => { st(p, [[-16, -8], [0, 10], [16, -8]], 6); }); icon('tick', (p) => st(p, [[-17, 0], [-5, 13], [18, -15]], 6, '#4e8a6c')); icon('close', (p) => { st(p, [[-14, -14], [14, 14]], 5); st(p, [[14, -14], [-14, 14]], 5); }); 
icon('tile', (p) => { for (const x of [-12, 12]) for (const y of [-12, 12]) p.fill(box(x, y, 21, 21, 2), (x + y) % 5 ? '#4a4a50' : '#5b5b62'); }); icon('store', (p) => { p.fill(box(0, 10, 40, 28, 1), '#cbb894'); p.fill(box(0, 12, 26, 24, 1), '#5a4632'); p.fill(poly([[-28, -2], [0, -24], [28, -2]], 2), '#a3654c'); p.fill(c3([[-12, 23], [0, 8], [12, 23]]), SALT); }); icon('tofu', (p) => { p.fill(poly([[-22, -4], [0, -16], [24, -6], [24, 14], [2, 24], [-22, 14]], 3), '#fffefa'); p.fill(line([[-22, -4], [2, 6], [24, -6]], 1), '#a9a59c'); p.fill(line([[2, 6], [2, 24]], 1), '#a9a59c'); }); icon('lamp', (p) => { p.glow(0, -4, 30, '#ffd58a', 0.9, 1); p.fill(box(0, -4, 24, 30, 4), '#ffe3a8'); p.fill(ringed(box(0, -4, 24, 30, 4), 1.8), WOOD); st(p, [[0, 12], [0, 27]], 4, WOOD); }); icon('granny', (p) => { p.fill(circle(0, -4, 17), '#c9c6c0'); p.fill(circle(0, -21, 9), '#d6d3cd'); st(p, [[-11, -25], [12, -17]], 3, '#c2553f'); p.fill(c3([[-26, 28], [-18, 12], [0, 8], [18, 12], [26, 28]]), '#7f8fa0'); });
add('ring', 100, 100, (p) => p.fill(ringed(box(0, 0, 90, 90, 14), 3), '#c2553f')); add('point', 70, 90, (p) => { const s = join([line([[-6, -34], [0, 4]], 8), box(4, 14, 34, 30, 10)], 7); p.shadow(s, 2, 4, 4, 0.3); p.fill(s, '#e8bd98'); p.fill(ringed(s, 1.1), '#8f5f45', 0.8); p.fill(box(4, 35, 38, 14, 3), '#7f8fa0'); });

// ───────── Title and cover ─────────

function seven(p: Pic): void { const D = [3.6, 5.4, 8.4, 12.4, 17.4, 22.6, 26]; PLACE.forEach((r, i) => { const q = new Pic(r.w, r.h, p.k); water(q, i, { w: 11 - (i % 3), d: D[i], salt: i === 6 ? 0.7 : 0, black: false, seed: i }); p.stamp(q, r.x, -r.y); }); }
const sit = (p: Pic, name: string, x: number, y: number, k = 1): void => { const o = PICS[name], q = new Pic(o.size[0], o.size[1], p.k * k); o.draw(q); p.stamp(q, x, y); };
add('title', FULLW, FULLH, (p) => { land(p, false); seven(p); GATE.forEach((v) => sit(p, 'gate0', v.x, -v.y)); sit(p, 'heap0', 560, 196, 1.1); sit(p, 'rake', 440, 210, 0.9); }, 0.8);
add('cover', 1200, 800, (p) => { const big = new Pic(1200, 800, p.k); earth(big, whole); const D = [5, 12, 18, 23, 26]; D.forEach((d, i) => { const r = PLACE[[0, 1, 2, 3, 6][i]], q = new Pic(r.w, r.h, p.k * 1.62), at = [0, 1, 2, 3, 6][i]; water(q, at, { w: 11, d: d, salt: i === 4 ? 1.1 : 0, black: false, seed: i + 2 }); const x = [-486, -180, 96, 344, 470][i]; if (i < 4) big.stamp(q, x, -90); }); { const r = PLACE[6], q = new Pic(r.w, r.h, p.k * 2.3); water(q, 6, { w: 11, d: 26, salt: 1.2, black: false, seed: 5 }); big.shadow(box(330, 150, r.w * 2.3, r.h * 2.3, 30), 0, 6, 16, 0.5); big.stamp(q, 330, 150); } p.px.set(big.px); sit(p, 'rake', 250, 190, 2); }, 1);

export const SIZES: Record<string, [number, number]> = Object.fromEntries(Object.entries(PICS).map(([k, v]) => [k, v.size]));
export function drawn(name: string): Pic { const q = PICS[name], p = new Pic(q.size[0], q.size[1], q.k); q.draw(p); return p; }
const ready = new Set<string>();
/** Makes sure a picture can be shown, and gives its size. */
export function picture(ctx: Ctx, name: string): [number, number] {
  const m = /^water(\d)-/.exec(name); if (m) { const r = PLACE[Number(m[1])]; return [r.w, r.h]; }
  const size = SIZES[name]; if (!size) throw new Error('no picture named ' + name);
  if (!FILES[name] && !ready.has(name)) { paint(ctx).write(name, drawn(name).done(), { width: size[0], height: size[1] }); ready.add(name); }
  return size;
}
/** Paints a pan anew; there are two pictures for each, so that one day can turn into the next softly. */
export function pour(ctx: Ctx, i: number, side: number, o: Parameters<typeof water>[2]): void { const r = PLACE[i], p = new Pic(r.w, r.h, i === 6 ? 1 : 0.6); water(p, i, o); paint(ctx).write(waterName(i, side), p.done(), { width: r.w, height: r.h }); }
/** Forgets the large pictures that are not needed now. */
export function clear(ctx: Ctx, ...keep: string[]): void { for (const n of [...ready]) if (SIZES[n][0] * SIZES[n][1] > 400000 && !keep.includes(n)) { ready.delete(n); paint(ctx).drop(n); } }
void cut; void grow; void mix; void PAPER;
