// Everything that is seen, one name and one function each: a night of flat shapes that glow. A drawn picture with the
// same name in PICTURES takes the place of the painted one, and nothing else in the game has to change.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, both, box, circle, curve, cut, grow, join, line, mix, move, noise, oval, poly, rgb, soft, type Shape } from './brush';

/** name → file in assets, filled in when drawn pictures arrive (list: art-tool/manifests/pocket-echo.json). */
export const PICTURES: Record<string, string> = {};

/** Six sounds: red circle, blue square, yellow triangle, green half circle, violet diamond, white star. */
export const TONE = ['#ff6f61', '#4fb4ff', '#ffd24a', '#5fe08f', '#c08cff', '#fff4e0'];
export const PAL = { night: '#0f1436', deep: '#1a2152', hill: '#27336f', far: '#34508a', mist: '#6f8fc0', cream: '#fff1cf', gold: '#ffc75a', ink: '#141838', body: '#3a2f7a', rim: '#8f7cf0' };
type P2 = [number, number];
const arc = (x: number, y: number, rx: number, ry: number, a: number, b: number, n = 16): P2[] => Array.from({ length: n + 1 }, (_, i) => { const t = ((a + ((b - a) * i) / n) * Math.PI) / 180; return [x + Math.cos(t) * rx, y + Math.sin(t) * ry]; });
/** One flat colour that runs into another from top to bottom, with a breath of grain. */
const flat = (p: Pic, s: Shape, a: string, b = a, alpha = 1, inside?: Shape): Pic => { const c = rgb(a), d = rgb(b), y0 = s.box[1], h = Math.max(1, s.box[3] - y0); return p.fill(s, (x, y) => { const t = Math.min(1, Math.max(0, (y - y0) / h)), g = (noise(x * 1.1, y * 1.1) - 0.5) * 5; return [c[0] + (d[0] - c[0]) * t + g, c[1] + (d[1] - c[1]) * t + g, c[2] + (d[2] - c[2]) * t + g]; }, alpha, inside); };
const halo = (p: Pic, x: number, y: number, r: number, color: string, alpha: number): Pic => { const c = rgb(color); return p.fill(circle(x, y, r), (a, b) => [c[0], c[1], c[2], Math.pow(Math.max(0, 1 - Math.hypot(a - x, b - y) / r), 2) * alpha]); };

/** The outline of a sound: 0 circle, 1 square, 2 triangle, 3 half circle, 4 diamond, 5 star. */
export function sign(i: number, r: number): Shape {
  if (i === 0) return circle(0, 0, r); if (i === 1) return box(0, 0, r * 1.76, r * 1.76, r * 0.34);
  if (i === 2) return poly([[0, -r * 0.92], [r * 0.9, r * 0.62], [-r * 0.9, r * 0.62]], r * 0.2);
  if (i === 3) return move(both(circle(0, 0, r * 1.16), box(0, -r * 0.62, r * 3, r * 1.24, r * 0.1)), 0, r * 0.46);
  if (i === 4) return poly([[0, -r * 1.02], [r * 0.86, 0], [0, r * 1.02], [-r * 0.86, 0]], r * 0.16);
  return poly(Array.from({ length: 10 }, (_, k) => { const a = (k * 36 - 90) * (Math.PI / 180), q = k % 2 ? r * 0.56 : r * 1.06; return [Math.cos(a) * q, Math.sin(a) * q] as P2; }), r * 0.12);
}
function stone(i: number): Pic {
  const p = new Pic(150, 150, 1.6), s = sign(i, 52), low = move(s, 0, 9), c = TONE[i];
  halo(p, 0, 4, 74, c, 0.34); p.fill(low, mix(c, '#1a1440', 0.55)); flat(p, s, mix(c, '#ffffff', 0.22), c); p.fill(cut(s, move(s, 0, 5)), '#ffffff', 0.5);
  p.fill(both(move(grow(s, -16), 0, 0), box(0, -60, 200, 120)), '#ffffff', 0.14); return p;
}
function valley(): Pic {
  const p = new Pic(720, 1280, 0.8);
  p.fill(box(0, 0, 730, 1290), (x, y) => { const t = Math.min(1, Math.max(0, (y + 640) / 760)), q = (soft(x * 0.004, y * 0.004) - 0.5) * 14 + (noise(x, y) - 0.5) * 4; return [15 + 38 * t * t + q, 20 + 66 * t * t + q, 58 + 88 * t + q]; });
  for (let i = 0; i < 90; i++) { const x = -350 + 700 * noise(i * 3.7, 2), y = -636 + 420 * Math.pow(noise(5, i * 2.9), 1.1), r = 0.8 + 1.9 * noise(i, i * 1.3); p.fill(circle(((x * 7.3) % 350), y, r), PAL.cream, 0.35 + 0.6 * noise(i * 1.9, 8)); }
  halo(p, 214, -470, 190, '#ffe9b0', 0.5); flat(p, circle(214, -470, 52), '#fff6dc', '#ffe3a4'); p.fill(both(circle(200, -484, 9), circle(214, -470, 52)), '#f2cf8c', 0.6); p.fill(circle(232, -456, 13), '#f2cf8c', 0.5);
  const ridge = (seed: number, y0: number, h: number, step: number): Shape => { const pts: P2[] = []; for (let x = -420; x <= 420; x += step) pts.push([x, y0 - h * noise(x * 0.0062 + seed, seed * 3.1) - h * 0.35 * noise(x * 0.02 + seed, 9)]); return poly([...curve(pts, 5, false), [420, 700], [-420, 700]]); };
  const lay = (s: Shape, a: string, b: string, rim: string): void => { flat(p, s, a, b); p.fill(cut(s, move(s, 0, 4)), rim, 0.55); };
  lay(ridge(1.4, -190, 230, 90), '#4a73ac', '#3a5a94', '#9cc4ea'); lay(ridge(5.2, -120, 190, 80), '#345389', '#2a4178', '#6f9fd8');
  for (let i = 0; i < 26; i++) { const x = -350 + i * 28 + 14 * noise(i, 3), y = -104 + 26 * noise(i * 1.7, 6), h = 26 + 26 * noise(i * 2.3, 1); p.fill(poly([[x, y - h], [x + 11, y + 14], [x - 11, y + 14]], 2), '#24386c'); }
  lay(ridge(8.6, -40, 80, 100), '#233566', '#1a2752', '#4f74b4');
  // The rock at the mouth of the valley, where the echo sits and the stones lie.
  const rock = poly(curve([[-460, 196], [-300, 168], [-120, 182], [60, 166], [240, 184], [460, 164], [460, 760], [-460, 760]], 6)); flat(p, rock, '#1d2350', '#10153a'); p.fill(cut(rock, move(rock, 0, 5)), '#5d6fc0', 0.6);
  for (let i = 0; i < 9; i++) { const x = -330 + i * 82, y = 250 + 330 * noise(i * 2.1, 4); p.fill(oval(x, y, 26 + 20 * noise(i, 2), 5), '#28306a', 0.55); }
  return p;
}
/** The ball of fur. 0 sits, 1 sings, 2 puzzled, 3 asleep, 4 happy. */
function echo(mood: number): Pic {
  const p = new Pic(540, 540, 1.2), R = 210, fur: Shape = { d: (x, y) => { const a = Math.atan2(y - 24, x), r = Math.hypot(x, (y - 24) * 1.02); return r - R - 9 * Math.sin(a * 23 + 1.4 * Math.sin(a * 5)) - 6 * noise(a * 9 + 30, 4); }, box: [-236, -212, 236, 262] };
  const ears = [-1, 1].map((q) => move(oval(0, 0, 40, 92), q * 104, -172, q * (mood === 2 ? 34 : mood === 3 ? 56 : 17)));
  halo(p, 0, 24, 268, PAL.rim, 0.55);
  for (const [i, e] of ears.entries()) { flat(p, e, '#5a4ab0', PAL.body); p.fill(cut(e, move(e, 0, 5)), '#c9bcff', 0.8); p.fill(move(oval(0, 0, 19, 62), (i ? 1 : -1) * 104, -166, (i ? 1 : -1) * (mood === 2 ? 34 : mood === 3 ? 56 : 17)), '#ff9f9a', 0.75); }
  flat(p, fur, '#4d3f9c', '#241d56'); p.fill(cut(fur, move(fur, 0, 7)), '#c9bcff', 0.7); p.fill(both(cut(fur, move(fur, 0, -10)), box(0, 200, 500, 200)), '#5fd0e0', 0.35);
  // The belly, dark and calm: here the lines are drawn.
  p.fill(oval(0, 66, 186, 158), (x, y) => { const q = Math.hypot(x / 186, (y - 66) / 158); return [24, 18, 62, Math.min(1, (1 - q) * 5) * 0.62]; });
  const ey = -118;
  if (mood === 5) for (const q of [-1, 1]) p.fill(line(arc(q * 58, ey - 2, 23, 9, 20, 160), 4.6), PAL.cream);
  else if (mood === 3 || mood === 4) for (const q of [-1, 1]) p.fill(line(arc(q * 58, ey + (mood === 4 ? 8 : -4), 21, 15, mood === 4 ? 200 : 20, mood === 4 ? 340 : 160), 4.6), PAL.cream);
  else for (const q of [-1, 1]) { p.fill(oval(q * 58, ey, 25, 29), PAL.cream); p.fill(oval(q * 58 + (mood === 2 ? 8 : 0), ey + (mood === 1 ? -5 : 3), 14, 18), PAL.ink); p.fill(circle(q * 58 + 5 + (mood === 2 ? 8 : 0), ey - 6, 5.5), '#ffffff'); }
  for (const q of [-1, 1]) p.fill(oval(q * 98, ey + 30, 19, 11), '#ff8f90', 0.55);
  if (mood === 1) { p.fill(oval(0, ey + 36, 15, 18), '#ff8f90'); p.fill(oval(0, ey + 42, 9, 9), '#8a2f50'); } else if (mood === 2) p.fill(line(curve([[-13, ey + 36], [-4, ey + 30], [4, ey + 37], [13, ey + 31]], 6, false), 4), PAL.cream); else p.fill(line(arc(0, ey + 25, 14, 10, 20, 160), 4), PAL.cream);
  return p;
}

// ───────── Lost people ─────────

/** body colour, hat colour, what they are: words from `person`. */
export type Look = [string, string, string];
const HATS: Record<string, (p: Pic, c: string) => void> = {
  round: (p, c) => { flat(p, both(circle(0, -52, 42), box(0, -84, 100, 60)), c); p.fill(box(0, -55, 96, 9, 4), mix(c, '#141838', 0.35)); }, tall: (p, c) => { flat(p, box(0, -100, 52, 62, 6), c); p.fill(box(0, -68, 92, 10, 5), c); p.fill(box(0, -78, 52, 9), PAL.cream, 0.7); },
  cone: (p, c) => { flat(p, poly([[0, -132], [44, -62], [-44, -62]], 5), c); p.fill(circle(0, -134, 9), PAL.cream); }, brim: (p, c) => { p.fill(oval(0, -64, 70, 13), c); flat(p, both(circle(0, -66, 34), box(0, -92, 90, 54)), c); },
  hood: (p, c) => { flat(p, cut(join([circle(0, -44, 50), poly([[-20, -86], [18, -112], [26, -78]], 6)], 8), circle(0, -36, 34)), c); }, bun: (p, c) => { flat(p, join([both(circle(0, -46, 42), box(0, -80, 100, 60)), circle(0, -96, 17)], 4), c); },
  curls: (p, c) => { for (let i = 0; i < 7; i++) flat(p, circle(-36 + i * 12, -70 - 14 * Math.sin((i / 6) * Math.PI), 15), c); }, veil: (p, c) => { flat(p, cut(join([circle(0, -46, 48), box(0, 0, 104, 90, 20)], 10), circle(0, -38, 35)), c, mix(c, '#8f9fe0', 0.4), 0.9); }, none: () => undefined,
};
function person(l: Look): Pic {
  const p = new Pic(190, 300, 1.3), [wear, top, what] = l, has = (w: string): boolean => what.split(' ').includes(w), skin = has('dark') ? '#9a6048' : has('tan') ? '#d69a70' : '#ffd2ac';
  if (has('dog') || has('goose') || has('donkey') || has('sheep')) {
    if (has('goose')) { flat(p, join([oval(6, 70, 52, 36), line([[-30, 56], [-38, -6]], 13)], 14), '#fff6e6', '#c8d2f0'); p.fill(poly([[-46, -14], [-74, -4], [-46, 2]], 3), PAL.gold); p.fill(circle(-40, -12, 3.6), PAL.ink); for (const x of [-6, 20]) p.fill(line([[x, 100], [x, 130], [x - 10, 132]], 3.4), PAL.gold); }
    else { const c = has('donkey') ? '#8d92b8' : has('sheep') ? '#fff1dc' : wear, legs = has('donkey') ? 58 : 34; for (const x of [-34, -18, 26, 42]) p.fill(box(x, 104, 12, legs, 5), mix(c, '#141838', 0.3)); flat(p, join([oval(6, 70, 56, 32), oval(-46, 30, 28, 25)], 16), c, mix(c, '#141838', 0.28)); if (has('sheep')) { for (let i = 0; i < 8; i++) p.fill(circle(-34 + i * 11, 44 + 6 * Math.sin(i * 2), 15), c); p.fill(oval(-52, 32, 19, 22), '#4a4470'); p.fill(circle(-58, 28, 3.6), PAL.cream); } else p.fill(circle(-54, 26, 3.8), PAL.ink); for (const q of has('donkey') ? [-52, -36] : [-34, -26]) p.fill(move(oval(0, 0, 8, has('donkey') ? 27 : 17), q, has('donkey') ? -8 : 20, q === -34 || q === -52 ? -12 : 10), mix(c, '#141838', 0.35)); p.fill(line(curve([[58, 62], [78, 46], [74, 28]], 5, false), 5), mix(c, '#141838', 0.2)); p.fill(oval(-70, 40, 6, 5), PAL.ink); }
    return p;
  }
  const small = has('small'), k = small ? 30 : 0; const body = poly(curve([[-40, 10 + k], [0, -4 + k], [40, 10 + k], [58, 132], [0, 142], [-58, 132]], 6)); flat(p, body, wear, mix(wear, '#141838', 0.42)); p.fill(cut(body, move(body, 5, 4)), '#ffffff', 0.22);
  const q = new Pic(190, 300, 1.3); const head = circle(0, -36, 40); q.fill(circle(0, -36, 40), skin); void head;
  if (has('beard')) flat(q, cut(join([circle(0, -26, 40), oval(0, 10, 26, 24)], 8), circle(0, -46, 34)), '#e8e2ee', '#b8b4d6'); if (has('hair')) flat(q, cut(join([circle(0, -42, 47), box(0, -4, 86, 60, 22)], 8), circle(0, -30, 34)), top);
  for (const s of [-1, 1]) { q.fill(oval(s * 15, -34, 4.4, has('shut') ? 1.6 : 6), PAL.ink); q.fill(oval(s * 24, -20, 8, 5), '#ff7f7c', 0.5); if (has('glasses')) q.fill(line(arc(s * 15, -34, 12, 12, 0, 360, 18), 2), PAL.ink); }
  if (has('moustache')) q.fill(join([move(oval(0, 0, 13, 5), -10, -15, -14), move(oval(0, 0, 13, 5), 10, -15, 14)], 3), '#4a3a58'); else q.fill(line(arc(0, -20, 7, 5, 20, 160), 2), '#a83e4c');
  (HATS[what.split(' ')[0]] ?? HATS.none)(q, top); if (has('scarf')) { flat(q, box(0, 8, 70, 17, 8), top); flat(q, box(24, 30, 17, 44, 7), top); } if (has('flower')) { for (let i = 0; i < 5; i++) q.fill(circle(30 + 9 * Math.cos(i * 1.257), -70 + 9 * Math.sin(i * 1.257), 7), '#ff9f9a'); q.fill(circle(30, -70, 5), PAL.gold); }
  // Head painted apart, so that children can carry it lower.
  const off = Math.round((small ? 30 : 0) * 1.3) * p.width * 4; for (let i = 0; i + off < p.px.length; i += 4) { const a = q.px[i + 3]; if (a > 0.004) { const j = i + off; for (let c = 0; c < 4; c++) p.px[j + c] = q.px[i + c] + p.px[j + c] * (1 - a); } }
  return p;
}
export const LOOKS: Record<string, Look> = {};
export const look = (id: string, l: Look): void => { LOOKS[id] = l; };

const ico = (fn: (p: Pic) => void) => (): Pic => { const p = new Pic(72, 72, 1.8); fn(p); return p; };
const C = PAL.cream;
const MAKE: Record<string, () => Pic> = {
  valley,
  fog() { const p = new Pic(720, 700, 0.4); p.fill(box(0, 0, 730, 710), (x, y) => { const e = Math.max(0, 1 - Math.abs(y) / 340); return [178, 200, 232, Math.min(0.86, e * (0.35 + 1.0 * soft(x * 0.006, y * 0.013)))]; }); return p; },
  halo() { const p = new Pic(200, 200, 0.6); return halo(p, 0, 0, 99, '#fff0c0', 0.95); },
  spark() { const p = new Pic(70, 70, 1.4); halo(p, 0, 0, 34, '#fff6d8', 0.9); p.fill(circle(0, 0, 11), '#ffffff'); return p; },
  star() { const p = new Pic(80, 80, 1.6); halo(p, 0, 0, 39, PAL.gold, 0.6); flat(p, sign(5, 23), '#fff0b0', PAL.gold); return p; },
  star0() { const p = new Pic(80, 80, 1.6); p.fill(sign(5, 23), '#4a5594', 0.8); return p; },
  arrow() { const p = new Pic(40, 40, 2); p.fill(poly([[13, 0], [-9, 11], [-9, -11]], 3), '#ffffff'); return p; },
  ring() { const p = new Pic(90, 90, 1.6); p.fill(line(arc(0, 0, 25, 25, -215, 40, 24), 5), '#ffffff'); p.fill(poly([[27, 22], [8, 21], [22, 5]], 2), '#ffffff'); return p; },
  dash() { const p = new Pic(90, 90, 1.6); for (let i = 0; i < 9; i++) p.fill(line(arc(0, 0, 37, 37, i * 40, i * 40 + 22, 5), 3), C); return p; },
  /** The mouth of the mountain: the shout button. */
  mouth() { const p = new Pic(190, 120, 1.5), s = both(oval(0, 42, 86, 88), box(0, 0, 200, 104, 16)); halo(p, 0, 10, 94, PAL.gold, 0.25); p.fill(move(s, 0, 6), '#7a3f28'); flat(p, s, '#ffcf6a', '#f59a44'); const h = both(oval(0, 48, 48, 60), box(0, 0, 200, 104, 16)); flat(p, h, '#3a1c38', '#8a3a3a'); for (const r of [18, 32]) p.fill(line(arc(0, 34, r, r, 205, 335), 3.6), '#ffe2a0', 0.9); return p; },
  lamp0() { const p = new Pic(110, 140, 1.6); p.fill(line(arc(0, -44, 17, 16, 180, 360), 3.4), '#7f8ccc'); flat(p, box(0, 8, 56, 74, 12), '#3a4684', '#262f62'); p.fill(box(0, -33, 66, 12, 5), '#7f8ccc'); p.fill(box(0, 49, 66, 12, 5), '#7f8ccc'); return p; },
  lamp1() { const p = new Pic(110, 140, 1.6); halo(p, 0, 8, 54, PAL.gold, 0.9); p.fill(line(arc(0, -44, 17, 16, 180, 360), 3.4), '#ffe0a0'); flat(p, box(0, 8, 56, 74, 12), '#fff3c4', '#ffb84a'); p.fill(poly(curve([[0, -14], [13, 12], [0, 30], [-13, 12]], 6)), '#ff7f4a'); p.fill(poly(curve([[0, 4], [6, 16], [0, 25], [-6, 16]], 6)), '#fff6d0'); p.fill(box(0, -33, 66, 12, 5), '#e08a3a'); p.fill(box(0, 49, 66, 12, 5), '#e08a3a'); return p; },
  dot0() { const p = new Pic(44, 44, 1.8); p.fill(circle(0, 0, 13), '#131a44'); p.fill(line(arc(0, 0, 13, 13, 0, 360, 24), 2.2), '#8fa8e0'); return p; },
  dot1() { const p = new Pic(44, 44, 1.8); halo(p, 0, 0, 21, PAL.gold, 0.9); p.fill(circle(0, 0, 10), '#ffe9a8'); return p; },
  hand() { const p = new Pic(90, 110, 1.6), s = join([line([[-12, -38], [-6, 12]], 10), oval(8, 22, 27, 25), line([[6, -2], [8, 14]], 10), line([[23, 4], [24, 18]], 9), line([[-24, 14], [-8, 30]], 9)], 8); p.fill(grow(s, 5), PAL.ink); flat(p, s, '#ffffff', '#dfe4ff'); return p; },
  zzz: ico((p) => { for (const [x, y, r] of [[-14, 12, 9], [6, -6, 12]] as [number, number, number][]) p.fill(line([[x - r, y - r], [x + r, y - r], [x - r, y + r], [x + r, y + r]], 3.4), C); }),
  undo: ico((p) => { p.fill(line(arc(2, 4, 17, 17, 200, 440, 20), 4), C); p.fill(poly([[-26, 4], [-14, -15], [-3, 2]], 2), C); }),
  back: ico((p) => { p.fill(join([poly([[-24, 0], [-8, -17], [20, -17], [20, 17], [-8, 17]], 4)]), C); for (const s of [-1, 1]) p.fill(line([[-2 - 0, s * 7], [11, -s * 7]], 2.8), PAL.ink); }),
  ear: ico((p) => { p.fill(line(curve([[-12, 6], [-14, -12], [2, -22], [16, -10], [10, 6], [4, 18], [-6, 18]], 6, false), 4), C); p.fill(line(curve([[-2, -4], [3, -10], [7, -3], [1, 4]], 5, false), 3), C); }),
  draft: ico((p) => { p.fill(box(0, 0, 44, 36, 12), C); p.fill(box(0, 0, 33, 25, 7), PAL.deep); for (const [x, y] of [[-9, 0], [0, -4], [9, 3]]) p.fill(circle(x, y, 3), PAL.gold); }),
  whisper: ico((p) => { p.fill(circle(-15, 6, 7), C); for (const r of [13, 22]) p.fill(line(arc(-15, 6, r, r, -48, 40), 2.4), C); }),
  pebble: ico((p) => { flat(p, poly(curve([[-20, 10], [-12, -10], [6, -14], [20, 0], [16, 14], [-8, 17]], 6)), '#cfd8ff', '#8f9fe0'); p.fill(oval(-4, -4, 7, 3), '#ffffff', 0.8); }),
  twice: ico((p) => { for (const x of [-10, 10]) { p.fill(line(arc(x, 0, 13, 17, 0, 360, 22), 3.6), C); } }),
  clap: ico((p) => { for (const s of [-1, 1]) p.fill(move(box(0, 0, 13, 34, 6), s * 11, 6, s * 16), C); for (const a of [-120, -90, -60]) p.fill(line([[Math.cos((a * Math.PI) / 180) * 17, Math.sin((a * Math.PI) / 180) * 17 - 2], [Math.cos((a * Math.PI) / 180) * 26, Math.sin((a * Math.PI) / 180) * 26 - 2]], 2.4), PAL.gold); }),
  tea: ico((p) => { p.fill(both(circle(-3, 0, 19), box(-3, 14, 60, 28)), C); p.fill(line(arc(18, 8, 8, 8, -90, 100), 3), C); for (const x of [-10, 4]) p.fill(line(curve([[x, -8], [x + 4, -14], [x, -20]], 5, false), 2.2), C); }),
  mirror: ico((p) => { for (const s of [-1, 1]) { p.fill(line([[-15, s * 9], [15, s * 9]], 3.4), C); p.fill(poly([[s * 25, s * 9], [s * 12, s * 9 - 9], [s * 12, s * 9 + 9]], 1), C); } }),
  far: ico((p) => { p.fill(poly([[-26, 18], [-8, -14], [4, 4], [12, -7], [26, 18]], 3), C); p.fill(circle(14, -18, 5), PAL.gold); }),
  night: ico((p) => { p.fill(cut(circle(-2, 0, 20), circle(8, -6, 17)), PAL.gold); p.fill(sign(5, 5), C); }),
  tag: ico((p) => { p.fill(box(4, 2, 42, 26, 7), C); p.fill(circle(-10, 2, 4), PAL.ink); p.fill(line([[2, -3], [18, -3]], 2), PAL.ink); p.fill(line([[2, 6], [13, 6]], 2), PAL.ink); }),
  book: ico((p) => { p.fill(poly([[-25, -14], [0, -8], [25, -14], [25, 14], [0, 20], [-25, 14]], 2), C); p.fill(line([[0, -7], [0, 18]], 1.8), PAL.ink); }),
  /** More to read: tap. */
  more() { const p = new Pic(48, 40, 1.8); p.fill(poly([[-15, -9], [15, -9], [0, 11]], 4), '#c0562c'); return p; },
  /** What grows on the echo: a tuft on its head, a tail. Both turn around the middle of the picture. */
  tuft() {
    const p = new Pic(140, 140, 1.6);
    for (const [a, l, w] of [[-34, 50, 11], [30, 46, 11], [-4, 62, 13]] as [number, number, number][]) { const s = move(poly(curve([[-w, 6], [-w * 0.8, -l * 0.6], [0, -l], [w * 0.8, -l * 0.6], [w, 6]], 6), 2), 0, 0, a); flat(p, s, '#7a69d8', '#3f3388'); p.fill(cut(s, move(s, 0, 4)), '#c9bcff', 0.7); }
    return p;
  },
  tail() { const p = new Pic(200, 200, 1.4), s = join([line(curve([[0, 0], [34, 6], [58, -18], [56, -52]], 8, false), 17), circle(50, -58, 25)], 12); halo(p, 40, -34, 60, PAL.rim, 0.35); flat(p, s, '#5a4ab0', '#2b2265'); p.fill(cut(s, move(s, 0, 5)), '#c9bcff', 0.7); p.fill(both(s, circle(48, -72, 30)), '#ff9f9a', 0.55); return p; },
  // Things that were left in the valley.
  'keep.umbrella'() { const p = new Pic(170, 190, 1.4), d = both(circle(0, 0, 74), box(0, -52, 180, 104)); p.fill(line([[0, -80], [0, 70]], 3.4), '#e8d2b0'); p.fill(line(arc(10, 70, 10, 11, 0, 180), 3.4), '#e8d2b0'); flat(p, d, '#ff9a86', '#c0567a'); for (const x of [-1, 0, 1]) p.fill(both(d, move(oval(0, 0, 11, 70), x * 38, -6, x * 22)), '#ffd24a', 0.75); p.fill(cut(d, move(d, 0, 5)), '#ffffff', 0.4); return p; },
  'keep.letter'() { const p = new Pic(110, 84, 1.8), s = box(0, 0, 88, 60, 6); p.fill(move(s, 0, 5), '#0a0e30', 0.5); flat(p, s, '#fff6e0', '#ecd9b4'); p.fill(line([[-42, -27], [0, 6], [42, -27]], 2.2), '#b89a70'); p.fill(circle(0, 6, 9), '#e05a5a'); return p; },
  'keep.honey'() { const p = new Pic(96, 110, 1.7), s = box(0, 12, 62, 66, 16); halo(p, 0, 12, 47, PAL.gold, 0.5); flat(p, s, '#ffd870', '#e0892a'); p.fill(box(-22, 10, 6, 40, 3), '#ffffff', 0.5); flat(p, box(0, -27, 54, 17, 6), '#fff1dc', '#d8bfa0'); p.fill(box(4, 16, 32, 24, 4), '#fff6e0'); p.fill(poly(Array.from({ length: 6 }, (_, i): P2 => [4 + 8 * Math.cos(i * 1.047), 16 + 8 * Math.sin(i * 1.047)])), '#e0892a'); return p; },
  bee() { const p = new Pic(54, 44, 2); for (const x of [-5, 5]) p.fill(move(oval(0, 0, 7, 12), x, -10, x * 4), '#e6f0ff', 0.8); flat(p, oval(0, 4, 17, 12), '#ffd24a', '#f0a63a'); for (const x of [-3, 6]) p.fill(both(oval(0, 4, 17, 12), box(x, 4, 5, 30)), PAL.ink); p.fill(circle(-12, 2, 2), PAL.ink); return p; },
  'keep.door'() { const p = new Pic(120, 200, 1.4); flat(p, box(0, 4, 92, 178, 8), '#7a4a32', '#4a2a30'); flat(p, box(0, 8, 74, 164, 5), '#e08a5a', '#b05a44'); for (const y of [-34, 50]) { p.fill(box(0, y, 50, 62, 4), '#8f4638'); p.fill(box(0, y + 3, 46, 56, 3), '#cf7850'); } p.fill(circle(29, 8, 5), PAL.gold); return p; },
  'keep.feather'() { const p = new Pic(110, 90, 1.8), s = move(poly(curve([[-44, 0], [-20, -13], [18, -13], [44, 0], [18, 11], [-20, 10]], 6)), 0, 0, -28); flat(p, s, '#ffffff', '#c8d2f0'); p.fill(move(line([[-50, 0], [38, 0]], 1.8), 0, 0, -28), '#8f9fd0'); return p; },
  'keep.persimmon'() { const p = new Pic(100, 96, 1.8), s = oval(0, 6, 39, 33); halo(p, 0, 6, 46, '#ff8f4a', 0.4); flat(p, s, '#ffa850', '#e8622a'); p.fill(oval(-16, 0, 9, 5), '#ffffff', 0.5); for (const a of [-60, -20, 20, 60]) p.fill(move(oval(0, 0, 15, 6), a * 0.27, Math.abs(a) * 0.06 - 23, a), '#5f9a5a'); p.fill(box(0, -30, 5, 10, 2), '#6a4a34'); return p; },
  'keep.flower'() { const p = new Pic(90, 90, 1.8); halo(p, 0, 0, 44, '#ffd0dc', 0.5); for (let i = 0; i < 6; i++) flat(p, move(oval(0, 0, 17, 11), Math.cos(i * 1.047) * 17, Math.sin(i * 1.047) * 17, i * 60), '#ffffff', '#ffc4d4'); p.fill(circle(0, 0, 9), PAL.gold); return p; },
  'keep.bell'() { const p = new Pic(120, 140, 1.7); p.fill(line([[0, -66], [0, -40]], 4), '#c9b48a'); halo(p, 0, 6, 58, PAL.gold, 0.35); const s = poly(curve([[-16, -36], [16, -36], [28, 6], [42, 32], [-42, 32], [-28, 6]], 6)); flat(p, s, '#ffe39a', '#c0812e'); p.fill(both(s, box(0, 24, 120, 6)), '#8f5a24', 0.6); p.fill(circle(0, 42, 9), '#8f5a24'); p.fill(cut(s, move(s, 5, 2)), '#ffffff', 0.45); return p; },
  shut: ico((p) => { p.fill(sign(5, 22), '#4a5594'); }),
};
for (let i = 0; i < 6; i++) MAKE['tone.' + i] = () => stone(i);
for (let i = 0; i < 6; i++) MAKE['echo.' + i] = () => echo(i);
export { MAKE };
const maker = (name: string): (() => Pic) => MAKE[name] ?? (() => person(LOOKS[name.slice(2)] ?? ['#7f8ccc', '#4a5594', 'round']));
export const lost = (l: Look): Pic => person(l);

// ───────── Getting a picture ─────────

const made = new Set<string>();
/** The name to use as `image`: the drawn file when there is one, else painted now (once) under a name of its own. People are `p.` and their id. */
export function pic(ctx: Ctx, name: string): string {
  if (PICTURES[name]) return name;
  const id = 'art.' + name;
  if (!made.has(id)) { const p = maker(name)(); paint(ctx).write(id, p.done(), { width: p.w, height: p.h }); made.add(id); }
  return id;
}
