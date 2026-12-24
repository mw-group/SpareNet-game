// Every picture of Ringpond, one name and one function each. A picture of the same name in PICTURES (made later by
// a painter) takes the place of the drawn one. Nothing else in the game draws.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { Pic, blob, box, cloud, curve, mix, noise, oval, type Wash } from './draw';
import { FROGS, type FrogId } from './ponds';
import type { Ring } from './rules';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};

export const C = { deep: '#1d4a52', water: '#2f7175', shallow: '#7fb3a4', paper: '#f4ecda', ink: '#23393c', pink: '#eea0a8', rose: '#d96f82', leaf: '#7fa35f', moss: '#4f7a4c', gold: '#e8b65a', wood: '#b98a5c' };

type Draw = { width: number; height: number; k?: number; draw: (p: Pic) => void };
const wash: Wash = { grain: 0.1, patch: 9, rim: 0.32, reach: 2.4 };
const pt = (a: number, r: number, x = 0, y = 0): [number, number] => [x + Math.cos(a) * r, y + Math.sin(a) * r];

// ───────── Leaves and flowers ─────────
/** A floating leaf seen from above, with its notch. */
function pad(p: Pic, x: number, y: number, r: number, turn: number, green: string, flat = 0.8): void {
  const pts: [number, number][] = [];
  for (let i = 0; i <= 22; i++) { const a = 0.2 + (i / 22) * (6.283 - 0.4); pts.push(pt(a, r * (0.97 + 0.05 * noise(i * 0.9 + turn, 3)))); }
  pts.push([r * 0.12, 0]);
  p.at(x, y + r * 0.1, 0, 1, flat, () => p.at(0, 0, turn, 1, 1, () => p.fill(blob(pts), '#0f343c', { a: 0.4, blur: 5 })));
  p.at(x, y, 0, 1, flat, () => p.at(0, 0, turn, 1, 1, () => {
    p.fill(blob(pts), { at: [-r * 0.1, -r * 0.1], r: r * 1.15, stops: [[0, mix(green, '#e9efb4', 0.38)], [0.7, green], [1, mix(green, C.ink, 0.25)]] }, { grain: 0.13, patch: 12, rim: 0.3, reach: 3 });
    for (let i = 0; i < 9; i++) { const a = 0.5 + i * 0.66; p.line(curve([[0, 0], pt(a + 0.04, r * 0.5), pt(a, r * 0.86)]), mix(green, '#f1f4c8', 0.55), 1.1, { a: 0.6, thin: 0.6 }); }
  }));
}
function petal(p: Pic, a: number, from: number, len: number, wide: number, top: string, low: string, deep = 1): void {
  p.at(0, 0, a, 1, 1, () => {
    const t = from + len, d = `M${from} 0C${from + len * 0.2} ${-wide * 0.9} ${from + len * 0.62} ${-wide} ${t} 0C${from + len * 0.62} ${wide} ${from + len * 0.2} ${wide * 0.9} ${from} 0Z`;
    p.fill(d, '#3c1f33', { a: 0.16 * deep, blur: 3, dy: 1.5 });
    p.fill(d, { from: [from, 0], to: [t, 0], stops: [[0, low], [0.45, mix(low, top, 0.7)], [1, top]] }, { grain: 0.07, patch: 7, rim: 0.2, reach: 1.6 });
    p.line(curve([[from + len * 0.2, 0], [from + len * 0.55, 0.4], [from + len * 0.86, 0]]), low, 0.8, { a: 0.45, thin: 0.5 });
  });
}
/** A flower from closed (0) to wide open (1). */
function flower(p: Pic, open: number, top: string, low: string, heart: string, glow = 0): void {
  if (glow) p.fill(oval(0, 0, 40), { at: [0, 0], r: 40, stops: [[0, '#fff0c8aa'], [0.5, '#ffe2b455'], [1, '#ffe2b400']] }, { a: glow });
  const o = open * open * (3 - 2 * open);
  const rows = [[9, 1, 0], [8, 0.78, 20], [6, 0.54, 8]];
  rows.forEach(([n, size, off], row) => {
    const len = 8 + 23 * o * size, wide = (5.4 + 1.8 * (1 - o)) * (0.75 + 0.35 * size);
    if (o < 0.12 && row === 0) return;
    for (let i = 0; i < n; i++) petal(p, off + (i * 360) / n - 90, 1.5 + 2.5 * o, len, wide, mix(top, '#ffffff', row * 0.12), low, 0.6 + o);
  });
  if (o > 0.35) {
    p.fill(oval(0, 0, 6.2 * o), { at: [-1, -1], r: 7, stops: [[0, '#fff3b8'], [0.7, heart], [1, mix(heart, '#7a4a1c', 0.4)]] }, { rim: 0.3, reach: 1.4 });
    for (let i = 0; i < 12; i++) { const [x, y] = pt(i * 0.5236, 7.6 * o); p.fill(oval(x, y, 1.1), heart); }
  } else {
    // Still a bud: the outer leaves hold it together.
    const b = 1 - o / 0.35, w = 10.5 + 3 * o, body = `M0 -15C${w * 0.7} -11 ${w} 2 ${w * 0.62} 9C${w * 0.3} 13 ${-w * 0.3} 13 ${-w * 0.62} 9C${-w} 2 ${-w * 0.7} -11 0 -15Z`;
    p.fill(body, { from: [0, -15], to: [0, 12], stops: [[0, top], [0.6, mix(top, low, 0.6)], [1, low]] }, { a: b, grain: 0.1, patch: 6, rim: 0.3, reach: 2 });
    p.line('M0 -14C-3.4 -6 -3.6 3 -1 11', low, 1.1, { a: 0.7 * b, thin: 0.4 }); p.line('M0 -14C4.4 -5 4.8 3 3.4 10', low, 1, { a: 0.55 * b, thin: 0.4 });
    p.fill('M-7.4 7C-9 13 -3 15.5 0 12C3 15.5 9 13 7.4 7C4 11.5 -4 11.5 -7.4 7Z', C.leaf, { a: b, rim: 0.3, reach: 1.4 });
  }
}

// ───────── Frogs ─────────
interface Look { skin: string; belly: string; w: number; h: number; eye?: number; mark?: string; mouth?: 'smile' | 'flat' | 'o' | 'wide' }
const LOOKS: Record<FrogId, Look> = {
  bean: { skin: '#8cbf5e', belly: '#eef0bf', w: 15, h: 14, eye: 5.6, mouth: 'o' },
  ripple: { skin: '#5fa88b', belly: '#dcf0dc', w: 17, h: 15, mark: 'rings', mouth: 'smile' },
  hush: { skin: '#8fb0c4', belly: '#eef2ee', w: 16, h: 16, mark: 'scarf', mouth: 'flat' },
  plump: { skin: '#a9b14f', belly: '#f5efc2', w: 23, h: 17, eye: 4.8, mouth: 'wide' },
  twice: { skin: '#d49a4e', belly: '#fbeccb', w: 17, h: 15, mark: 'dots', mouth: 'smile' },
  dew: { skin: '#9ed0bd', belly: '#f2fbf2', w: 14, h: 14, eye: 5.4, mark: 'drop', mouth: 'smile' },
  moss: { skin: '#5d7d49', belly: '#d9dfb0', w: 19, h: 15, mark: 'moss', mouth: 'flat' },
  late: { skin: '#a08aa8', belly: '#efe4ee', w: 19, h: 14, eye: 5, mark: 'lids', mouth: 'flat' },
  bell: { skin: '#e2b74c', belly: '#fff3cc', w: 15, h: 15, mark: 'bell', mouth: 'smile' },
  hill: { skin: '#5b8a99', belly: '#d8e6e2', w: 20, h: 17, mark: 'hill', mouth: 'flat' },
  parasol: { skin: '#83b27c', belly: '#eef3d2', w: 16, h: 15, mark: 'parasol', mouth: 'smile' },
  monk: { skin: '#b3a27c', belly: '#f3ead2', w: 18, h: 16, mark: 'robe', mouth: 'flat' },
  drum: { skin: '#71603f', belly: '#dccb9c', w: 26, h: 20, eye: 5.4, mark: 'drum', mouth: 'wide' },
  moon: { skin: '#c9cdb8', belly: '#fbf8e6', w: 25, h: 20, eye: 5.4, mark: 'moon', mouth: 'smile' },
};
type Pose = 'sit' | 'knock' | 'sleep';
function frog(p: Pic, id: FrogId, pose: Pose): void {
  const l = LOOKS[id], dark = mix(l.skin, '#1c2f2c', 0.42), pale = mix(l.skin, '#fffbe0', 0.4), { w, h } = l, up = pose === 'knock' ? -2.5 : pose === 'sleep' ? 2.5 : 0, eye = l.eye ?? 5.2;
  const skin = (x: number, y: number, r: number) => ({ at: [x, y] as [number, number], r, stops: [[0, pale], [0.45, l.skin], [1, mix(l.skin, dark, 0.65)]] as [number, string][] });
  pad(p, 0, 15, 33, 25 + w * 11, id === 'moss' ? '#5f8556' : C.leaf, 0.62);
  p.fill(oval(0, 17, w + 5, 6), '#1b3b30', { a: 0.4, blur: 4 });
  if (l.mark === 'parasol') {
    p.line('M12 14L17 -26', '#7a5636', 1.8);
    p.fill('M-9 -20C-4 -37 36 -37 41 -20C36 -24 32 -23 29 -19C25 -23 20 -23 16 -19C12 -23 7 -23 3 -19C0 -23 -5 -24 -9 -20Z', { from: [0, -34], to: [0, -18], stops: [[0, '#e9826b'], [1, '#c65a4c']] }, wash);
    for (const x of [3, 16, 29]) p.line(`M16 -33.5L${x} -19`, '#f7cdb4', 0.9, { a: 0.8 });
  }
  // Hind legs, body, belly.
  for (const s of [-1, 1]) p.at(s * w * 0.78, 12 + up * 0.2, s * 18, s, 1, () => { p.fill(oval(0, 0, w * 0.42, h * 0.52), skin(-w * 0.35, h * 0.5, h * 2.1), wash); p.fill('M-3 6C2 4 9 5 11 8C8 10 0 10 -4 9Z', l.skin, wash); });
  const by = 6 + up, body = blob([[0, by - h * 0.95], [w * 0.72, by - h * 0.62], [w, by + h * 0.15], [w * 0.72, by + h * 0.66], [0, by + h * 0.78], [-w * 0.72, by + h * 0.66], [-w, by + h * 0.15], [-w * 0.72, by - h * 0.62]]);
  p.fill(body, skin(-w * 0.35, by - h * 0.5, h * 2.1), { ...wash, rim: 0.42 });
  p.fill(oval(0, by + h * 0.36, w * 0.62, h * 0.42), l.belly, { a: 0.92, blur: 1.6 });
  if (l.mark === 'robe') { p.fill(`M${-w * 0.92} ${by + 1}C${-w * 0.3} ${by + 6} ${w * 0.2} ${by + 8} ${w * 0.96} ${by + 3}C${w} ${by + 12} ${w * 0.6} ${by + 13} 0 ${by + 13}C${-w * 0.7} ${by + 13} ${-w} ${by + 10} ${-w * 0.92} ${by + 1}Z`, { from: [0, by], to: [0, by + 13], stops: [[0, '#8a5a3a'], [1, '#63402b']] }, wash); p.line(`M${-w * 0.5} ${by + 4}C-2 ${by + 7} 5 ${by + 9} ${w * 0.5} ${by + 13}`, '#d9a04c', 2.4); }
  if (l.mark === 'drum') for (const s of [-1, 1]) p.line(oval(s * w * 0.62, by - 1, 4.2, 4), '#4b3d24', 1.4, { a: 0.7 });
  if (l.mark === 'rings') for (const r of [5, 9]) p.line(`M${-r} ${by - h * 0.55}C${-r * 0.5} ${by - h * 0.55 - r * 0.6} ${r * 0.5} ${by - h * 0.55 - r * 0.6} ${r} ${by - h * 0.55}`, '#d9f1e0', 1.4, { a: 0.75, thin: 0.3 });
  if (l.mark === 'dots') for (const x of [-6, 0, 6]) p.fill(oval(x, by - h * 0.62 + Math.abs(x) * 0.12, 1.8), '#8b5421');
  if (l.mark === 'moss') { p.fill(blob([[-11, by - 11], [-5, by - 16], [2, by - 14], [9, by - 15], [12, by - 10], [3, by - 8], [-6, by - 8]]), '#8fae4e', { grain: 0.4, patch: 2.5, rim: 0.3 }); p.line(`M4 ${by - 14}C4 ${by - 19} 6 ${by - 21} 8 ${by - 22}`, '#8fae4e', 1.2); p.fill(oval(9, by - 22.5, 2), '#f3dfe0'); }
  if (l.mark === 'drop') p.fill(`M0 ${by - h - 9}C5 ${by - h - 1} 4 ${by - h + 3} 0 ${by - h + 3}C-4 ${by - h + 3} -5 ${by - h - 1} 0 ${by - h - 9}Z`, { from: [-3, by - h - 6], to: [4, by - h + 3], stops: [[0, '#ffffff'], [1, '#9fd6e0']] }, { a: 0.9, rim: 0.25, reach: 1 });
  if (l.mark === 'hill') p.fill(`M${-w * 0.6} ${by - 9}C-7 ${by - 12} -5 ${by - 18} -2 ${by - 18}C1 ${by - 18} 2 ${by - 14} 4 ${by - 14}C7 ${by - 14} 8 ${by - 10} ${w * 0.6} ${by - 9}Z`, '#e9f1ee', { a: 0.75, rim: 0.2 });
  if (l.mark === 'moon') { p.fill(oval(0, by - h * 0.62, 5.4), '#f3cf6e', { rim: 0.2 }); p.fill(oval(2.6, by - h * 0.66, 4.6), l.skin); }
  // Eyes on top of the head.
  const ey = by - h * 0.86;
  for (const s of [-1, 1]) {
    const ex = s * w * 0.5;
    p.fill(oval(ex, ey, eye + 1.4, eye + 1), skin(ex - 2, ey - 2.5, (eye + 2) * 1.8), { rim: 0.35, reach: 1.6 });
    if (pose === 'sit') {
      p.fill(oval(ex, ey - 0.3, eye * 0.78, eye * 0.76), '#fffdf2'); p.fill(oval(ex - s * 0.7, ey + 0.1, eye * 0.46, eye * 0.52), '#26312c'); p.fill(oval(ex - s * 0.7 - 0.9, ey - 1.1, eye * 0.17), '#ffffff');
      if (l.mark === 'lids' || l.mark === 'hill' || l.mark === 'drum') p.within(oval(ex, ey, eye + 1.2, eye + 0.9), () => p.fill(box(ex, ey - eye * 0.95, eye * 3, eye * 1.5), mix(l.skin, dark, 0.2)));
    } else { const b = pose === 'sleep' ? 2.4 : -2; p.line(`M${ex - eye * 0.62} ${ey}C${ex - eye * 0.3} ${ey + b} ${ex + eye * 0.3} ${ey + b} ${ex + eye * 0.62} ${ey}`, '#2a3a32', 1.5); }
  }
  // Cheeks and mouth.
  const my = by - h * 0.22, mw = l.mouth === 'wide' ? w * 0.5 : w * 0.3, deep = l.mouth === 'flat' ? 0.5 : 2.8;
  for (const s of [-1, 1]) p.fill(oval(s * w * 0.62, my, 2.8, 1.8), '#e58a7c', { a: 0.45, blur: 1.4 });
  if (pose === 'knock' || (l.mouth === 'o' && pose === 'sit')) p.fill(oval(0, my + 0.5, pose === 'knock' ? 3 : 1.9, pose === 'knock' ? 2.6 : 1.8), '#7a3d3c', { rim: 0.3, reach: 1 });
  else p.line(`M${-mw} ${my}C${-mw * 0.4} ${my + deep} ${mw * 0.4} ${my + deep} ${mw} ${my}`, '#3a4636', 1.3, { thin: 0.2 });
  if (l.mark === 'scarf') { p.fill(`M${-w * 0.86} ${by - 1.5}C${-w * 0.3} ${by + 3} ${w * 0.3} ${by + 3} ${w * 0.86} ${by - 1.5}C${w * 0.9} ${by + 3.5} ${w * 0.3} ${by + 7.5} 0 ${by + 7.5}C${-w * 0.3} ${by + 7.5} ${-w * 0.9} ${by + 3.5} ${-w * 0.86} ${by - 1.5}Z`, '#f0ead8', wash); p.fill(`M5 ${by + 5}L11 ${by + 4}L11.5 ${by + 14}L6 ${by + 14.5}Z`, '#e4dcc6', wash); }
  if (l.mark === 'bell') { p.line(`M${-w * 0.7} ${by + 0.5}C-4 ${by + 4.5} 4 ${by + 4.5} ${w * 0.7} ${by + 0.5}`, '#b9483e', 2.2); p.fill(oval(0, by + 6.5, 3.8), { at: [-1, by + 5], r: 5, stops: [[0, '#fff5c0'], [1, '#d09a2c']] }, { rim: 0.4, reach: 1.2 }); p.line(`M-2.4 ${by + 7.2}L2.4 ${by + 7.2}`, '#7a5210', 1); }
  // Arms: one reaches down to the water when it knocks.
  const hand = (s: number, x: number, y: number): void => { const arm = curve([[s * w * 0.66, by + h * 0.12], [s * (w * 0.78 + 1), by + h * 0.45], [x, y]]); p.line(arm, mix(l.skin, dark, 0.18), 4.4); p.line(arm, l.skin, 3.1); for (const d of [-2.4, 0, 2.4]) p.fill(oval(x + d, y + 1.2, 1.7), l.skin, { rim: 0.2, reach: 0.8 }); };
  hand(-1, -w * 0.44, 18);
  if (pose === 'knock') hand(1, w * 0.95 + 5, 24); else hand(1, w * 0.44, 18);
}

// ───────── Ponds ─────────
export const BACK = { width: 600, height: 1200 };
/** From the units of the pond to those of the screen (y up) and back. */
export const U = 5.1, MID = { x: 0, y: 8 };
export const sx = (x: number): number => (x - 50) * U + MID.x;
export const sy = (y: number): number => (y - 70) * U + MID.y;
export const ux = (x: number): number => (x - MID.x) / U + 50;
export const uy = (y: number): number => (y - MID.y) / U + 70;

interface Shore { deep: string; mid: string; edge: string; ground: string; ground2: string; night?: boolean }
const SHORES: Shore[] = [
  { deep: '#205b61', mid: '#38807f', edge: '#a5cdb4', ground: '#8fae69', ground2: '#c9cf94' },
  { deep: '#245a68', mid: '#3f8190', edge: '#a9d0cb', ground: '#a39a62', ground2: '#d9cda0' },
  { deep: '#1f5450', mid: '#3b7a68', edge: '#a9c9a0', ground: '#75975f', ground2: '#bfc58c' },
  { deep: '#2c5c78', mid: '#5590a8', edge: '#c3dede', ground: '#93a6a0', ground2: '#d3dad0' },
  { deep: '#142b45', mid: '#27506a', edge: '#6d97a0', ground: '#38574f', ground2: '#5b7a68', night: true },
  { deep: '#c3d8d2', mid: '#d6e5dd', edge: '#f3f6ea', ground: '#efe8d6', ground2: '#fbf7ea' },
];
/** How far a place (in the picture, y down) lies inside the water; negative on land. */
export function depth(n: number, x: number, y: number): number {
  const w = 13 * (noise(x * 0.012 + n * 9, y * 0.012) - 0.5) * 2 + 5 * (noise(x * 0.05 + 4, y * 0.05 + n) - 0.5), q = Math.pow(Math.pow(Math.abs(x) / 281, 5) + Math.pow(Math.abs(y + MID.y) / 392, 5), 0.2);
  return (1 - q) * 300 + w;
}
function pond(p: Pic, n: number): void {
  const s = SHORES[n], hex = (c: string): number[] => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16) / 255), deep = hex(s.deep), mid = hex(s.mid), edge = hex(s.edge), g1 = hex(s.ground), g2 = hex(s.ground2);
  const { w, h, k, d } = p;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const x = (i - w / 2) / k, y = (j - h / 2) / k, q = depth(n, x, y), c = cloud(x * 0.011 + n * 5, y * 0.011), fine = (noise(x * 0.9, y * 0.9) - 0.5) * 0.03, o = (j * w + i) * 4;
    let a: number[], b: number[], t: number;
    if (q > 0) { const m = Math.min(1, q / 120) + (c - 0.5) * 0.5; if (m < 0.32) { a = edge; b = mid; t = Math.max(0, m) / 0.32; } else { a = mid; b = deep; t = Math.min(1, (m - 0.32) / 0.68); } }
    else { a = g1; b = g2; t = Math.max(0, Math.min(1, (c - 0.3) * 1.9)); }
    // The wet line where the water touches the land, and paper showing through the pigment.
    const line = q > 0 ? Math.max(0, 1 - Math.abs(q - 3) / 3) * 0.32 : -Math.max(0, 1 - Math.abs(q + 4) / 7) * 0.2, pool = (noise(x * 0.035 + 20, y * 0.022 + n) - 0.5) * 0.07;
    for (let e = 0; e < 3; e++) d[o + e] = Math.max(0, Math.min(1, a[e] + (b[e] - a[e]) * t + line + fine + pool));
    d[o + 3] = 1;
  }
  // Things on the land.
  const tuft = (x: number, y: number, big: number, c: string): void => { for (let i = 0; i < 6; i++) { const a = (i - 2.5) * 5 * big; p.line(curve([[x + (i - 2.5) * 2.4 * big, y], [x + (i - 2.5) * 3 * big + a * 0.3, y - 11 * big], [x + (i - 2.5) * 3 * big + a, y - (19 + (i % 3) * 5) * big]]), mix(c, i % 2 ? '#f0efb8' : C.ink, 0.18), 2.3 * big, { thin: 0.7 }); } };
  const stone = (x: number, y: number, r: number, c = '#9aa39a'): void => { const q = blob([0, 1, 2, 3, 4, 5, 6].map((i): [number, number] => { const [a, b] = pt(i * 0.8976, r * (0.86 + 0.26 * noise(i * 2.3 + x, y))); return [x + a, y + b * 0.72]; })); p.fill(q, '#12302f', { a: 0.35, blur: 6, dy: 4 }); p.fill(q, { at: [x - r * 0.3, y - r * 0.4], r: r * 1.6, stops: [[0, mix(c, '#fffaf0', 0.45)], [0.6, c], [1, mix(c, C.ink, 0.4)]] }, { grain: 0.18, patch: 7, rim: 0.3, reach: 3 }); };
  const reed = (x: number, y: number, tall: number, lean: number): void => { p.line(curve([[x, y], [x + lean * 0.3, y - tall * 0.5], [x + lean, y - tall]]), mix(C.moss, '#cfd98c', 0.25), 2.6, { thin: 0.5 }); p.at(x + lean, y - tall, lean * 0.5, 1, 1, () => p.fill(box(0, -7, 5.4, 19, 2.7), '#8a5c3a', wash)); };
  const g = s.night ? '#4d7466' : n === 5 ? '#c3bfa4' : s.ground;
  let r = 77 + n; const rnd = (): number => { r = (Math.imul(r, 1664525) + 1013904223) >>> 0; return r / 4294967296; };
  for (let i = 0; i < 150; i++) { const x = (rnd() - 0.5) * 600, y = (rnd() - 0.5) * 1200, q = depth(n, x, y); if (q < -8) tuft(x, y, 0.5 + rnd() * 0.5, g); else if (q < 3) stone(x, y, 7 + rnd() * 9, s.night ? '#5b7078' : n === 3 ? '#a9b3b2' : '#a3a896'); }
  if (n === 0) { // The back of the house: stepping stones, a wooden bucket, reeds.
    for (const [x, y] of [[-214, 452], [-150, 476], [-86, 462]]) stone(x, y, 25, '#a9a696');
    p.fill(box(212, 462, 58, 48, 9), '#1a3231', { a: 0.4, blur: 8, dy: 8 }); p.fill('M184 440L240 440L234 486L190 486Z', { from: [184, 0], to: [240, 0], stops: [[0, '#d2a572'], [0.5, '#b98554'], [1, '#8a5d38']] }, wash); p.fill(oval(212, 440, 28, 10), '#7b5234'); p.fill(oval(212, 441, 24, 7.5), '#6fb0ae'); p.line('M187 462L237 462', '#6b4426', 2.4);
    for (let i = 0; i < 6; i++) reed(-262 + i * 9, -330 + (i % 3) * 16, 62 + (i % 2) * 16, 7 - i * 3);
  }
  if (n === 1) { // The mill: a race of boards on each side, planks below.
    for (const e of [-1, 1]) { p.fill(box(e * 292, 8, 44, 250, 6), '#12302f', { a: 0.4, blur: 9 }); p.fill(box(e * 292, 8, 40, 246, 5), { from: [270 * e, 0], to: [300 * e, 0], stops: [[0, '#c79a66'], [1, '#7f5635']] }, wash); for (let i = 0; i < 9; i++) p.line(`M${e * 272} ${-104 + i * 28}L${e * 312} ${-104 + i * 28}`, '#5f3f26', 3); }
    for (let i = 0; i < 7; i++) { p.fill(box(-240 + i * 80, 470, 74, 30, 4), i % 2 ? '#b98c5e' : '#c79c6c', { ...wash, grain: 0.2 }); p.line(`M${-270 + i * 80} 468L${-212 + i * 80} 470`, '#8a6340', 1.2, { a: 0.6 }); }
  }
  if (n === 2) { // The temple: steps, a stone lantern, red maple leaves on the water.
    for (let i = 0; i < 3; i++) p.fill(box(0, -446 - i * 30, 210 - i * 26, 28, 4), mix('#b9b9ab', '#8d9388', i * 0.3), { grain: 0.2, patch: 8, rim: 0.35 });
    const lx = 226, ly = -418; p.fill(box(lx, ly + 24, 15, 44, 3), '#8d948a', wash); p.fill(box(lx, ly + 46, 36, 11, 4), '#7f877d', wash); p.fill(box(lx, ly - 6, 27, 24, 3), '#9ba298', wash); p.fill(box(lx, ly - 6, 13, 13, 2), '#ffe0a0', { rim: 0.2 }); p.fill(`M${lx - 25} ${ly - 17}C${lx - 10} ${ly - 24} ${lx - 6} ${ly - 34} ${lx} ${ly - 36}C${lx + 6} ${ly - 34} ${lx + 10} ${ly - 24} ${lx + 25} ${ly - 17}Z`, '#7d857b', wash);
    for (let i = 0; i < 26; i++) { const x = (rnd() - 0.5) * 540, y = (rnd() - 0.5) * 860, q = depth(n, x, y); if (q > 14 && q < 80) p.at(x, y, rnd() * 360, 0.9, 0.9, () => { for (let a = -2; a <= 2; a++) p.at(0, 0, a * 38, 1, 1, () => p.fill('M0 4C4 -2 3 -10 0 -16C-3 -10 -4 -2 0 4Z', i % 3 ? '#cf6a45' : '#e0a04c')); }); }
  }
  if (n === 3) { // The mirror lake: mountains lie upside down in the water.
    p.within(oval(0, -8, 270, 380), () => { p.fill('M-280 -390L280 -390L280 -300C230 -270 210 -214 160 -196C120 -210 100 -262 60 -266C10 -240 -10 -160 -60 -146C-120 -166 -140 -262 -190 -282C-230 -290 -260 -310 -280 -330Z', { from: [0, -390], to: [0, -140], stops: [[0, '#1b4159'], [1, '#33647f']] }, { a: 0.7, blur: 4 }); p.fill('M-60 -146C-84 -154 -98 -178 -108 -198L-84 -190L-64 -204L-40 -188L-22 -196C-32 -170 -44 -150 -60 -146Z', '#eef6f2', { a: 0.5, blur: 2 }); p.fill('M160 -196C146 -202 134 -220 126 -232L148 -226L162 -236L180 -224L190 -228C184 -214 174 -201 160 -196Z', '#eef6f2', { a: 0.45, blur: 2 }); }, 12);
    for (let i = 0; i < 9; i++) stone(-250 + i * 62, -456 - (i % 2) * 20, 22 + (i % 3) * 7, '#a4b0b2');
  }
  if (n === 4) { // The moon pond: the moon lies in the middle of the water.
    p.fill(oval(0, -30, 170), { at: [0, -30], r: 170, stops: [[0, '#fff2c23a'], [0.4, '#fff2c21c'], [1, '#fff2c200']] });
    p.fill(oval(0, -30, 58), { at: [-12, -44], r: 80, stops: [[0, '#fff8dc'], [0.8, '#f3dfa6'], [1, '#dcc588']] }, { a: 0.42, blur: 2, grain: 0.12, patch: 20 });
    for (let i = 0; i < 46; i++) { const x = (rnd() - 0.5) * 560, y = (rnd() - 0.5) * 1100, q = depth(n, x, y); if (q > 30) p.fill(oval(x, y, 0.8 + rnd()), '#fdf3cf', { a: 0.5 }); else if (q < -14) p.fill(oval(x, y, 2.6), { at: [x, y], r: 2.6, stops: [[0, '#fff3b0'], [1, '#e7d47c00']] }); }
    for (let i = 0; i < 7; i++) reed(236 + i * 7, -316 + (i % 3) * 20, 70 + (i % 2) * 18, 9 - i * 3);
  }
}

// ───────── Signs and small marks ─────────
/** The little pictures on the wooden signs and in the album. */
function badge(p: Pic, s: string): void {
  p.fill(oval(0, 0, 27), { at: [-6, -8], r: 34, stops: [[0, '#5b9c97'], [1, '#2a666b']] }, { rim: 0.3, reach: 3, grain: 0.1 });
  const bloom = (x: number, y: number, z = 0.3, top = '#f8c6c8'): void => { p.at(x, y, 0, z, z, () => flower(p, 1, top, C.rose, C.gold)); };
  const ring = (x: number, y: number, r: number, w = 1.4): void => { p.within(oval(0, 0, 26), () => p.line(oval(x, y, r), '#e9f6ee', w, { a: 0.9 })); };
  const frogs = (l: [number, number][]): void => { for (const [x, y] of l) { p.fill(oval(x, y, 3.4, 2.9), '#a5cf6e', { rim: 0.4, reach: 1 }); for (const e of [-1.7, 1.7]) p.fill(oval(x + e, y - 2.6, 1.3), '#a5cf6e'); } };
  const row = (n: number, r: number): [number, number][] => Array.from({ length: n }, (_, i) => pt(-1.571 + (i * 6.2832) / n, r));
  const all = (n: number, r: number, z: number): void => row(n, r).forEach(([x, y]) => bloom(x, y, z));
  const rings = (n: number): void => row(n, 18).forEach(([x, y]) => ring(x, y, 17));
  switch (s) {
    case 'hand': ring(0, 2, 13); bloom(0, -12); p.at(3, 12, -18, 0.82, 0.82, () => { p.fill('M-3 -10C-3 -13 1.4 -13 1.4 -10L1.4 -1L7 1C9 2 9 5 8 8L6 13L-5 13L-9 5C-9 3 -7 2 -5 4L-3 6Z', '#f7dfc2', { rim: 0.35, reach: 1.4 }); }); break;
    case 'two': bloom(-10, 0, 0.34); bloom(10, 0, 0.34); break;
    case 'nohand': all(3, 11, 0.27); frogs([[-17, 11], [17, 11], [0, 1]]); break;
    case 'three': rings(3); bloom(0, 0, 0.42); break;
    case 'four': rings(4); bloom(0, 0, 0.42); break;
    case 'five': rings(5); bloom(0, 0, 0.46, '#ffd9a8'); break;
    case 'wheel': p.within(oval(0, 0, 26), () => { for (const x of [-4, 2]) p.line(`M${x} -30L${x} 30`, '#e9f6ee', 1.7); }); p.line(oval(-19, 0, 9), '#c79a66', 2.6); for (let i = 0; i < 4; i++) { const [x, y] = pt(i * 0.785, 9); p.line(`M${-19 - x} ${-y}L${-19 + x} ${y}`, '#c79a66', 1.6); } bloom(12, 0, 0.36); break;
    case 'beat3': all(3, 11, 0.32); break;
    case 'beat5': all(5, 14, 0.27); break;
    case 'beat10': all(7, 16, 0.22); all(3, 6, 0.22); break;
    case 'pair': frogs([[-13, 9], [13, 9]]); for (const y of [-14, -3, 9]) bloom(0, y, 0.24); break;
    case 'trio': frogs([[0, -5], [-8, 8], [8, 8]]); all(5, 18, 0.22); break;
    case 'round': row(7, 16).forEach(([x, y], i) => bloom(x, y, 0.2 + i * 0.012)); p.line('M5.6 -5.6C9 -2 9 4 5 6.5C0 9.5 -7 7 -8 1C-8.6 -4 -5 -8 0 -8', '#f7e6b8', 1.8); p.fill('M-1.5 -11.5L4 -8L-1.5 -4.6Z', '#f7e6b8'); break;
    case 'neat': frogs(row(4, 17)); bloom(0, 0, 0.4); p.line(oval(0, 0, 11.6), '#f7e6b8', 1.8); break;
    case 'slowmeets': ring(-14, 0, 8); ring(-14, 0, 12); ring(18, 0, 18); bloom(-1, 0, 0.32); p.fill('M-19 8C-19 3 -9 3 -9 8Z', '#a08aa8'); break;
    case 'cloud': bloom(0, 5, 0.42); p.fill('M-18 -5C-22 -13 -11 -17 -8 -13C-5 -20 7 -19 8 -13C15 -16 20 -9 15 -5Z', '#1d3c4a', { a: 0.75, rim: 0.2 }); break;
    case 'lilies': row(3, 12).forEach(([x, y]) => bloom(x, y, 0.36, '#fdf6e3')); break;
    case 'mirror': p.line('M0 -24L0 24', '#f7e6b8', 1.2, { a: 0.8 }); for (const y of [-12, 2, 14]) { bloom(-11, y, 0.22); bloom(11, y, 0.22); } break;
    case 'shore': bloom(16, -14, 0.34); p.at(-15, 13, 0, 0.9, 0.9, () => { p.fill(oval(0, 0, 8, 6), '#71603f', { rim: 0.4, reach: 1.4 }); for (const e of [-4, 4]) p.fill(oval(e, -5, 2.6), '#71603f', { rim: 0.4, reach: 1 }); }); for (const r of [16, 26, 36]) ring(-15, 13, r, 1.3); break;
    default: for (let i = 0; i < 12; i++) { const [x, y] = pt(i * 2.4, 5.2 * Math.sqrt(i + 0.5)); bloom(x, y, 0.2); }
  }
}
const wood = (p: Pic, w: number, h: number, c: string): void => {
  p.fill(box(0, 3, w - 4, h - 6, 9), '#10272a', { a: 0.45, blur: 5, dy: 2 });
  p.fill(box(0, 0, w - 8, h - 10, 8), { from: [0, -h / 2], to: [0, h / 2], stops: [[0, mix(c, '#fff0d0', 0.3)], [1, mix(c, '#4a2d18', 0.18)]] }, { grain: 0.1, patch: 5, rim: 0.4, reach: 3 });
  for (let i = 0; i < 4; i++) { const y = -h * 0.32 + i * h * 0.2; p.line(curve([[-w * 0.42, y], [-w * 0.1, y + 1.6 * (i % 2 ? 1 : -1)], [w * 0.42, y + 1]]), '#6d472a', 0.9, { a: 0.3, thin: 0.4 }); }
};
const button = (p: Pic): void => { p.fill(oval(0, 2, 24), '#0d2a2e', { a: 0.45, blur: 5 }); p.fill(oval(0, 0, 23), { at: [-6, -9], r: 34, stops: [[0, '#fffaf0'], [1, '#e2d6ba']] }, { grain: 0.06, rim: 0.28, reach: 3 }); };
const dragonfly = (p: Pic): void => { for (const s of [-1, 1]) { p.fill(`M0 -2C${s * 8} -16 ${s * 28} -18 ${s * 28} -11C${s * 26} -5 ${s * 10} -2 0 -2Z`, '#e6f6f4', { a: 0.8, rim: 0.3, reach: 1.2 }); p.fill(`M0 1C${s * 8} 0 ${s * 24} 2 ${s * 23} 8C${s * 18} 11 ${s * 6} 6 0 1Z`, '#d5efec', { a: 0.75, rim: 0.3, reach: 1.2 }); } p.line('M0 -6L0 18', '#d3573f', 3, { thin: 0.15 }); p.fill(oval(0, -7, 3.6), '#b8402f', { rim: 0.3, reach: 1 }); };

// ───────── The list ─────────
const list: Record<string, Draw> = {};
const add = (name: string, width: number, height: number, draw: (p: Pic) => void, k = 2): void => { list[name] = { width, height, k, draw }; };
(Object.keys(LOOKS) as FrogId[]).forEach((id) => (['sit', 'knock', 'sleep'] as Pose[]).forEach((pose) => add(`frog-${id}-${pose}`, 88, 88, (p) => p.at(0, 4, 0, 1, 1, () => frog(p, id, pose)))));
/** The last picture of an opening flower. */
export const OPENING = 7;
for (let i = 0; i <= OPENING; i++) {
  const o = i / OPENING;
  add(`lotus-${i}`, 84, 84, (p) => flower(p, o, mix('#eda9ae', '#fbd0cd', o), C.rose, C.gold, o * 0.5));
  add(`rich-${i}`, 84, 84, (p) => flower(p, o, mix('#eda9ae', '#ffc18f', o), '#d9566b', '#f0c04e', o));
  add(`lily-${i}`, 84, 84, (p) => flower(p, o, mix('#dfe3d2', '#fffdf0', o), mix('#a9b48c', '#e9d9a0', o), '#edb94a', o * 0.6));
}
// Buds: at rest, and with the colour that shows where rings are going to meet.
const warm = (p: Pic, c: string): void => { p.fill(oval(0, 0, 26), { at: [0, 0], r: 26, stops: [[0, c + 'aa'], [1, c + '00']] }); };
add('bud', 60, 60, (p) => flower(p, 0, '#dcb8d6', '#b184b4', C.gold));
add('bud-warm', 60, 60, (p) => { warm(p, '#ffd9c0'); flower(p, 0.06, '#f6b4b2', '#c9657a', C.gold); });
add('bud-lily', 60, 60, (p) => flower(p, 0, '#dde3c8', '#a6b48e', C.gold));
add('bud-lily-warm', 60, 60, (p) => { warm(p, '#fff3c0'); flower(p, 0.06, '#fffbe6', '#cdbf86', C.gold); });
/** The five ponds, and 5: the white one. */
for (let i = 0; i < 6; i++) add(`pond-${i}`, BACK.width, BACK.height, (p) => pond(p, i), 1.1);
for (const s of ['hand', 'two', 'nohand', 'three', 'wheel', 'beat3', 'pair', 'trio', 'round', 'neat', 'slowmeets', 'four', 'beat5', 'cloud', 'lilies', 'mirror', 'five', 'shore', 'beat10', 'fullbeat']) add(`badge-${s}`, 60, 60, (p) => badge(p, s), 2.5);
add('sign', 82, 78, (p) => wood(p, 82, 78, C.wood));
add('sign-done', 82, 78, (p) => { p.fill(box(0, 0, 80, 74, 12), '#ffe9a8', { a: 0.55, blur: 5 }); wood(p, 82, 78, '#e3bd74'); });
add('dewleaf', 132, 62, (p) => pad(p, 0, 0, 58, 200, '#7ea866', 0.46));
add('drop', 26, 30, (p) => { p.fill('M0 -12C8 -1 8 10 0 10C-8 10 -8 -1 0 -12Z', { at: [-3, 1], r: 13, stops: [[0, '#ffffff'], [0.5, '#c4ecef'], [1, '#69b4c4']] }, { rim: 0.35, reach: 1.6 }); p.fill(oval(-2.6, 1, 1.7, 2.8), '#ffffff'); }, 3);
add('leaf', 104, 88, (p) => { pad(p, 0, 0, 44, 70, '#7ea562', 0.76); p.fill(oval(-10, -8, 6, 4), '#d6ecd8', { a: 0.8 }); });
add('stepleaf', 84, 72, (p) => pad(p, 0, 0, 35, 300, '#8fb56a', 0.74));
add('stepleaf-shut', 84, 72, (p) => pad(p, 0, 0, 35, 300, '#6d8d86', 0.74));
add('shade', 260, 260, (p) => { p.fill(blob([0, 1, 2, 3, 4, 5, 6, 7].map((i) => pt(i * 0.7854, 92 + 14 * Math.sin(i * 2.4)))), '#0d2c40', { a: 0.5, blur: 22 }); }, 1);
add('wheel', 74, 210, (p) => { p.fill(box(0, 0, 40, 196, 12), '#0f2b2e', { a: 0.4, blur: 8 }); for (let i = 0; i < 8; i++) p.fill(box(0, -88 + i * 25, 50, 9, 3), i % 2 ? '#a77a4c' : '#c1945f', wash); for (const x of [-17, 17]) p.fill(box(x, 0, 7, 196, 3), '#7f5635', wash); });
add('fly', 64, 44, dragonfly);
add('hand', 60, 70, (p) => { p.fill('M-6 -26C-6 -33 4 -33 4 -26L4 -5L17 0C22 2 22 8 20 15L16 30L-12 30L-21 12C-22 6 -16 4 -12 9L-6 15Z', { from: [0, -30], to: [0, 30], stops: [[0, '#fffaf0'], [1, '#f0d9bd']] }, { a: 0.92, rim: 0.35, reach: 2.4 }); });
add('spot', 40, 40, (p) => { p.line(oval(0, 0, 14), '#fff4d0', 2); p.line(oval(0, 0, 18), '#fff4d0', 1, { a: 0.5 }); });
add('pick', 110, 110, (p) => { p.line(oval(0, 0, 46), '#fff4d0', 2.4, { a: 0.9 }); p.line(oval(0, 0, 50), '#fff4d0', 3, { a: 0.25, blur: 3 }); });
add('dot', 30, 30, (p) => { p.fill(oval(0, 0, 10), '#0f2f34', { a: 0.5, blur: 3 }); p.fill(oval(0, 0, 8.6), '#e9f2e4', { rim: 0.3, reach: 1.6 }); });
add('dot-on', 34, 34, (p) => { p.fill(oval(0, 0, 13), '#ffe2a0', { a: 0.6, blur: 4 }); p.fill(oval(0, 0, 10.4), { at: [-3, -3], r: 14, stops: [[0, '#fff0bc'], [1, '#e7a63c']] }, { rim: 0.3, reach: 1.6 }); });
add('cursor', 44, 44, (p) => { p.line(oval(0, 0, 15), '#10353a', 5, { a: 0.4, blur: 2 }); p.line(oval(0, 0, 15), '#fff8e0', 2.6); p.fill(oval(0, 0, 2.6), '#fff8e0'); });
add('grass', 260, 90, (p) => { for (let i = 0; i < 34; i++) { const x = -118 + i * 7.1, t = 26 + 24 * noise(i * 1.7, 2), l = (noise(i * 3.1, 7) - 0.5) * 22; p.line(curve([[x, 44], [x + l * 0.3, 44 - t * 0.6], [x + l, 44 - t]]), mix(i % 3 ? '#6f9a50' : '#a6bd68', '#274a34', noise(i, 5) * 0.4), 5, { thin: 0.75 }); } });
add('b-pause', 56, 56, (p) => { button(p); for (const x of [-5.4, 5.4]) p.fill(box(x, 0, 5, 18, 2), C.ink); });
add('b-album', 56, 56, (p) => { button(p); p.fill('M0 -8C-4 -11 -11 -11 -14 -9L-14 9C-11 7 -4 7 0 10C4 7 11 7 14 9L14 -9C11 -11 4 -11 0 -8Z', '#fbe3d8', { rim: 0.6, reach: 1.6 }); p.line('M0 -8L0 10', C.ink, 1.6); p.at(7, -1, 0, 0.17, 0.17, () => flower(p, 1, '#f6b4b2', C.rose, C.gold)); });
add('b-slow', 56, 56, (p) => { button(p); p.fill('M-13 9C-13 5 -9 5 -5 5L9 5C12 5 13 1 13 -4L15 -4C16 4 15 9 10 9Z', '#8a9a72', { rim: 0.4, reach: 1.2 }); p.fill(oval(-1, -1.5, 9), '#d49a4e', { rim: 0.5, reach: 1.6 }); p.line('M-1 -1.5C1 -4 4 -1 2 2C-1 5 -6 3 -5.6 -2C-5 -7 2 -8 5 -5', '#6d4322', 1.5); p.line('M13 -4L11 -9M15 -4L16.5 -9', C.ink, 1.2); });
add('b-note', 56, 56, (p) => { button(p); p.fill(box(0, 0, 21, 25, 3), '#fffdf4', { rim: 0.5, reach: 1.6 }); for (const [x, y] of [[-5, -6], [4, -2], [-2, 5], [5, 7]]) p.fill(oval(x, y, 2.4), C.moss); });
add('b-fly', 56, 56, (p) => { button(p); p.at(0, 0, 24, 0.66, 0.66, () => dragonfly(p)); });
add('b-bud', 56, 56, (p) => { button(p); p.at(0, 1, 0, 0.95, 0.95, () => flower(p, 0, '#eda9ae', C.rose, C.gold)); });

/** The picture in the list of games; the game itself never shows it. */
add('cover', 836, 470.5, (p) => {
  const { w, h, k, d } = p;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const x = (i - w / 2) / k, y = (j - h / 2) / k, c = cloud(x * 0.008 + 3, y * 0.012), m = Math.min(1, Math.max(0, 1 - Math.hypot(x / 520, (y + 10) / 300) + (c - 0.5) * 0.5)), f = (noise(x, y) - 0.5) * 0.03, o = (j * w + i) * 4; d[o] = 0.13 + 0.16 * m + f; d[o + 1] = 0.34 + 0.2 * m + f; d[o + 2] = 0.38 + 0.17 * m + f; d[o + 3] = 1; }
  for (const x of [-250, 250]) for (let i = 0; i < 6; i++) { const r = 34 + i * 43.2; p.line(oval(x, 60, r, r * 0.86), '#e8f6f0', 3.4 - i * 0.35, { a: 0.85 - i * 0.11 }); p.line(oval(x, 60, r - 9, (r - 9) * 0.86), '#e8f6f0', 1.4, { a: 0.32 - i * 0.04 }); }
  for (const [x, y, r] of [[-370, -190, 60], [-300, -214, 40], [385, -186, 66], [-392, 214, 54], [372, 222, 60], [300, 236, 36]]) pad(p, x, y, r, x + y, C.leaf, 0.78);
  p.at(-128, -128, 0, 1.7, 1.7, () => flower(p, 0.06, '#f6b4b2', '#c9657a', C.gold)); p.at(150, -146, 0, 1.5, 1.5, () => flower(p, 0, '#dcb8d6', '#b184b4', C.gold));
  p.at(0, 22, 0, 4.3, 4.3, () => flower(p, 1, '#fbd0cd', C.rose, C.gold, 0.9));
  p.at(-250, 40, 0, 2.5, 2.5, () => frog(p, 'bean', 'knock')); p.at(250, 40, 0, 2.5, 2.5, () => frog(p, 'ripple', 'sit'));
});

export const PICTURE_NAMES = Object.keys(list);
/** Draws a picture anew. */
export function drawing(name: string): Pic { const l = list[name], p = new Pic(l.width, l.height, l.k); l.draw(p); return p; }
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });

const made = new Set<string>();
/** Makes sure that these pictures exist; draws the ones that no painter has made. */
export function need(ctx: Ctx, names: string[]): void {
  const tool = paint(ctx);
  for (const n of names) if (!PICTURES[n] && !made.has(n)) { tool.write(n, drawing(n).bytes(), sizeOf(n)); made.add(n); }
}
/** Gives the memory of a large picture back. */
export function forget(ctx: Ctx, name: string): void { if (made.delete(name)) paint(ctx).drop(name); }

// ───────── The moving water ─────────
/** Paints the rings, every frame, into one see-through picture over the pond. */
export class Ripples {
  private p: Pixels;
  private wet: Uint8Array;
  private pale: boolean;
  constructor(ctx: Ctx, n: number, layer: number) {
    this.p = pixels(ctx, { x: 0, y: MID.y, width: 600, height: 820, cols: 300, rows: 410, layer, smooth: true });
    this.pale = n === 5;
    this.wet = new Uint8Array(300 * 410);
    for (let j = 0; j < 410; j++) for (let i = 0; i < 300; i++) this.wet[j * 300 + i] = Math.max(0, Math.min(255, depth(n, i * 2 - 299, j * 2 - 409 - MID.y) * 30));
  }
  draw(rings: Ring[], t: number, leaf: { x: number; y: number; r: number } | null): void {
    const { data } = this.p, l = rings.length > 40 ? rings.slice(-40) : rings, many = Math.min(1, 0.55 + 6 / (l.length + 6) * 0.55);
    data.fill(0);
    for (const r of l) {
      const age = t - r.at; if (age < 0) continue;
      const left = 1 - age / r.life, a = Math.pow(left, 0.75) * many * (r.from === 'hand' ? 1 : 0.88), R = (r.speed * age * U) / 2, k = FROGS[r.from as FrogId];
      let c = this.pale ? [58, 104, 112] : [232, 246, 240];
      if (k?.weight) c = [246, 214, 138]; else if (k?.speed) c = this.pale ? [120, 90, 134] : [220, 204, 240]; else if (k?.life) c = this.pale ? [104, 84, 48] : [250, 232, 190]; else if (k && !this.pale) c = k.tone % 3 ? [226, 244, 226] : [212, 238, 246];
      const w = 1.25 + 0.9 * left;
      if (r.side) { const x = r.side < 0 ? (sx(0) + 300) / 2 + R : (sx(100) + 300) / 2 - R; for (let j = 0; j < 410; j++) for (let i = Math.max(0, Math.floor(x - 9)); i < Math.min(300, x + 10); i++) this.dot(i, j, (i - x) * -r.side, w * 1.3, a, c); continue; }
      const cx = (sx(r.x) + 300) / 2, cy = (410 + MID.y - sy(r.y)) / 2, out = R + 4, inn = R - 10, face = r.face === undefined ? null : [Math.cos((r.face * Math.PI) / 180), -Math.sin((r.face * Math.PI) / 180)];
      const L = leaf && age > 0.05 ? { x: (sx(leaf.x) + 300) / 2 - cx, y: (410 + MID.y - sy(leaf.y)) / 2 - cy, r: (leaf.r * U) / 2 } : null, far = L ? Math.hypot(L.x, L.y) : 0, block = L !== null && far > L.r && far < out;
      for (let j = Math.max(0, Math.floor(cy - out)); j < Math.min(410, cy + out); j++) {
        const dy = j - cy, o = Math.sqrt(Math.max(0, out * out - dy * dy)), n = inn > 0 && Math.abs(dy) < inn ? Math.sqrt(inn * inn - dy * dy) : 0;
        for (let half = n ? 0 : 1; half < 2; half++) {
          const from = half ? (n ? cx + n : cx - o) : cx - o, to = half ? cx + o : cx - n;
          for (let i = Math.max(0, Math.floor(from)); i < Math.min(300, to + 1); i++) {
            const dx = i - cx, d = Math.sqrt(dx * dx + dy * dy);
            let s = a;
            if (face) { const q = (dx * face[0] + dy * face[1]) / (d || 1); if (q < 0) continue; s *= Math.min(1, q * 5); }
            if (block && L) { const along = (dx * L.x + dy * L.y) / (d || 1); if (along > 0 && far * far - along * along < L.r * L.r) continue; }
            this.dot(i, j, d - R, w, s, c);
          }
        }
      }
    }
    this.p.paint();
  }
  /** One cell: the bright crest at 0, a darker trough and a weaker second ring behind it. */
  private dot(i: number, j: number, e: number, w: number, a: number, c: number[]): void {
    const crest = 1 - Math.abs(e) / w, second = (1 - Math.abs(e + 6.5) / (w * 1.3)) * 0.34, v = Math.max(crest, second), at = j * 300 + i, wet = this.wet[at], { data } = this.p;
    if (!wet) return;
    if (v > 0) { const q = v * a * wet, n = at * 4; if (q > data[n + 3]) { data[n] = c[0]; data[n + 1] = c[1]; data[n + 2] = c[2]; data[n + 3] = q; } }
    else if (!this.pale && e < 0 && e > -5) { const q = 0.17 * a * wet, n = at * 4; if (q > data[n + 3]) { data[n] = 10; data[n + 1] = 40; data[n + 2] = 48; data[n + 3] = q; } }
  }
}
