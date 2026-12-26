// What the high pan and the chain have beside the blocks of the map (Kit.blocks): domes, the trodden ways on the ceilings, the round ends of the links.
// Nothing here is solid. Measures are those of the map files: the high pan is written round its own middle, a link along its own length.

import type { Kit } from './dress';

type Blocks = NonNullable<Kit['blocks']>;
type V = [number, number, number];

// ───── The high pan (map/areas/high.mjs)
const X = -270, Y = 100;
const box = (look: string, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number): Blocks[number] => ({ look, size: [Math.abs(x1 - x0), y1 - y0, Math.abs(z1 - z0)], at: [X + (x0 + x1) / 2, Y + (y0 + y1) / 2, (z0 + z1) / 2] });
/** A dome on a flat roof: a low drum, then rings that lean in more and more. `gold`: a thin line of leaf gold round its foot. */
const dome = (x: number, y: number, z: number, r: number, steps: number, gold = false): Blocks => {
  const drum = r * 0.12, l: Blocks = [{ look: 'dome', round: [r * 1.03, r * 1.03, drum], at: [X + x, Y + y + drum / 2, z] }], at = (i: number): [number, number] => { const a = i / steps * 1.32; return [r * Math.cos(a), r * 0.82 * Math.sin(a)]; };
  for (let i = 0; i < steps; i++) { const [r0, h0] = at(i), [r1, h1] = at(i + 1); l.push({ look: 'dome', round: [r0, r1, h1 - h0], at: [X + x, Y + y + drum + (h0 + h1) / 2, z] }); }
  if (gold) l.push({ look: 'gold', color: '#c2a061', round: [r * 1.045, r * 1.045, 0.24], at: [X + x, Y + y + drum - 0.2, z] });
  return l;
};
/** Where they walked overhead: a grey path under a ceiling, one stretch after the other, each a hair lower than the one before. Points: x, z, height of the ceiling. */
const trodden = (l: [x: number, z: number, y: number][], wide = 0.95): Blocks => l.slice(1).map(([x1, z1, y1], i) => {
  const [x0, z0, y0] = l[i], long = Math.hypot(x1 - x0, z1 - z0), up = y1 - y0, whole = Math.hypot(long, up) + wide * 0.5, turn = Math.atan2(-(z1 - z0), x1 - x0) * 57.29578;
  return { look: 'worn', size: [whole, 0.03, wide] as V, at: [X + (x0 + x1) / 2, Y + (y0 + y1) / 2 - 0.012 - (i % 3) * 0.004, (z0 + z1) / 2] as V, turn: [0, turn, Math.atan2(up, long) * 57.29578] as V };
});
/** A doorway made for people who walk on the ceiling: the sill is on top. */
const upside = (x: number, z: number, y: number, wide: number, alongX: boolean): Blocks => { const a = wide / 2 + 0.3, d = 0.62; return [alongX ? box('worn', x - a, y - 0.2, z - d, x + a, y - 0.01, z + d) : box('worn', x - d, y - 0.2, z - a, x + d, y - 0.01, z + a)]; };
export const WHITE: Blocks = [
  // The great dome over the well of the ropes, open on top, and the small ones on the houses nobody goes into.
  ...dome(0, 66, 0, 20.2, 5, true),
  ...([[69, 32, -67, 7.6], [34, 47, -29.5, 7.4], [6, 53, -29.5, 7.6], [-28, 58, -29, 7.6], [-34, 58, -8, 8.6], [9.6, 55, 31, 4.6], [52, 31, -66.2, 4.2],
    [-58, 29, -35, 5.4], [-60, 35, 1, 8.6], [-48, 40, 33, 9.4], [-19, 43, 38, 9], [-10, 33, 62, 6.6], [4, 33, 62, 6.6], [32, 37, 49, 7.6], [54, 29, -34, 6.8], [59, 23, -4, 8.4], [41, 29, 29, 6], [66, 23, 32, 6.8]] as const).flatMap(([x, y, z, r]) => dome(x, y, z, r, 3)),
  // From the winch house along the street of cupboards, up over its stairs, and so on to the best families.
  ...trodden([[63, -67, 31.6], [63, -73.6, 31.6], [60.6, -74, 31.6]]), ...trodden([[-49.4, -69.6, 31.5], [-49.4, -62.6, 31.5], [-46.2, -62, 31.5], [-30, -62, 31.5], [-22, -62, 35.5], [-2, -62, 35.5], [5.6, -62, 39.3]]),
  ...trodden([[31, -37.6, 46.6], [31, -30.6, 46.6], [24.4, -30.4, 46.6]]), ...trodden([[15.6, -30.4, 52.6], [-3.6, -30.4, 52.6]]), ...trodden([[-12.4, -30.4, 57.6], [-34, -29.6, 57.6], [-34, -9, 57.6], [-24.6, -4, 57.6]]), ...trodden([[0, 20.6, 54.6], [0, 39.8, 54.6]]), ...trodden([[0.4, 30.6, 54.6], [2.7, 30.6, 54.6]]), ...trodden([[3.4, 30.6, 54.5], [12.6, 30.6, 54.5]]),
  // Every opening the wrong way round.
  ...upside(60, -74, 29, 2.8, false), ...upside(60, -59.8, 29, 2.4, false), ...upside(-49, -71, 29, 2.8, true), ...upside(44, -56.5, 37, 3, false), ...upside(24, -30.5, 48.4, 7, false), ...upside(16, -30.5, 49, 7, false), ...upside(-4, -30.5, 52.4, 7, false), ...upside(-12, -30.5, 53, 7, false), ...upside(-24, -4, 53, 4, false), ...upside(0, 20, 53.6, 3.2, true), ...upside(0, 40, 53.6, 3, true),
];

// ───── The chain (map/areas/chain.mjs): links of 37 by 12 metres, 23.8 apart, one along x, the next along z.
const CX = 300, UP = 23.8, OUT = 18.75, W = 6;
/** On which side the stairs are (map/areas/chain.mjs). */
const SIDE = [0, 1, 1, -1, -1, 1, 1, -1];
/** What somebody has put between the iron of one link and the next, from below: rags, work clothes, coats, a quilt, a new dress, paper. In the last one there is nothing. */
const CLOTHS = ['#8d8778', '#5f6a72', '#6d5a4c', '#a39a86', '#d8cfc8', '#d8d2c2'];
/** From x0, y0, where it stands upright, to x1, y1, where it lies level. */
const arc = (x0: number, y0: number, x1: number, y1: number, n = 6): [number, number][] => Array.from({ length: n + 1 }, (_, i) => { const a = i / n * Math.PI / 2; return [x0 + (x1 - x0) * (1 - Math.cos(a)), y0 + (y1 - y0) * Math.sin(a)]; });
/** A bed with nothing soft left on it: two boards at its ends, two along its sides, and bare slats. From x0, z0 to x1, z1, on the floor y; its long side is the longer one. */
const bare = (x0: number, z0: number, x1: number, z1: number, y: number): Blocks => {
  const long = x1 - x0 > z1 - z0, l = long ? x1 - x0 : z1 - z0, w = long ? z1 - z0 : x1 - x0, put = (u: number, v: number, h: number, a: number, b: number, c: number): Blocks[number] => ({ look: 'wood', size: long ? [a, c, b] : [b, c, a], at: long ? [x0 + u, y + h + c / 2, z0 + v] : [x0 + v, y + h + c / 2, z0 + u] });
  return [put(0.04, w / 2, 0, 0.08, w, 0.95), put(l - 0.04, w / 2, 0, 0.08, w, 0.62), put(l / 2, 0.04, 0.3, l - 0.16, 0.06, 0.16), put(l / 2, w - 0.04, 0.3, l - 0.16, 0.06, 0.16), ...Array.from({ length: 6 }, (_, i) => put(0.08 + (l - 0.16) * (i + 0.5) / 6, w / 2, 0.4, (l - 0.16) / 6 * 0.72, w - 0.15, 0.03))];
};
export const LINKS: Blocks = [1, 2, 3, 4, 5, 6, 7].flatMap((k) => {
  const y = 5 + UP * (k - 1), turn: V = [0, k % 2 ? 0 : -90, 0], at = (a: number, h: number, b: number): V => (k % 2 ? [CX + a, y + h, b] : [CX - b, y + h, a]);
  const bow = (foot: number, top: number): Blocks[number] => { const one = [...arc(-OUT, foot, 0, top), ...arc(OUT, foot, 0, top).reverse().slice(1)]; return { look: 'iron', plate: [top > foot ? one.reverse() : one, W * 2 + 0.5], at: at(0, 0, 0), turn }; };
  const l: Blocks = [bow(-0.62, -5.4)];
  // The last one is broken off.
  if (k < 7) l.push(bow(UP + 11.92, UP + 15.4));
  // Ribs along the walls of the home and under its ceiling: the bar was bent hot, and drawn together with bands.
  for (const a of [7.4, 11.4, 15.4]) { const u = -SIDE[k] * a; for (const b of [-5.88, 5.88]) l.push({ look: 'bright', size: k % 2 ? [0.42, 5.3, 0.24] : [0.24, 5.3, 0.42], at: at(u, 2.66, b) }); l.push({ look: 'bright', size: k % 2 ? [0.42, 0.24, 11.6] : [11.6, 0.24, 0.42], at: at(u, 5.27, 0) }); }
  // Where the link below comes through the roof: its iron, bright from rubbing, and what is stuffed in beside it.
  if (k > 1) {
    l.push({ look: 'bright', size: [11.3, 0.36, 11.3], at: at(0, 5.4, 0) });
    if (k < 7) for (const q of [-1, 1]) for (let i = 0; i < 5; i++) { const n = (i * 7 + k * 3 + (q > 0 ? 2 : 0)) % 5; l.push({ look: 'cloth', color: CLOTHS[k - 2], size: [1.05 - n * 0.08, 0.34 + n * 0.09, 0.09], at: at(q * 5.72, 5.3 - n * 0.04, -4.6 + i * 2.25 + n * 0.1), turn: [0, (k % 2 ? 90 : 0), (n - 2) * 3] }); }
  }
  return l;
}).concat(bare(312.9, -5.7, 314.9, -4.7, 5), bare(294.3, 12.9, 295.3, 14.9, 28.8), bare(294.4, 15.6, 298, 17.8, 76.4), bare(282.2, 2.6, 284.2, 3.6, 100.2));

/** A slab lying flat: its outline seen from above, so thick, its middle here. */
const flat = (color: string, outline: [number, number][], thick: number, at: [number, number, number], yaw = 0): Blocks[number] => ({ look: 'cloth', color, plate: [outline, thick], at, turn: [90, yaw, 0] });
const oval = (a: number, b: number, n = 14): [number, number][] => Array.from({ length: n }, (_, i) => [Math.cos(i / n * Math.PI * 2) * a, Math.sin(i / n * Math.PI * 2) * b]);
const piece = (color: string, size: [number, number, number], at: [number, number, number], turn: [number, number, number] = [0, 0, 0]): Blocks[number] => ({ look: 'cloth', color, size, at, turn });
/** The blanket where one wakes: high at its rim, pressed down in the middle where somebody lay, thrown back at one corner, its edges anything but straight. u across, v along. */
const blanket = (u: number, v: number): [number, number, number] => {
  const rim = Math.min(1, (0.5 - Math.abs(u)) / 0.13, (0.9 - Math.abs(v)) / 0.16), lain = Math.exp(-((u / 0.27) ** 2) - ((v / 0.62) ** 2)), back = Math.max(0, 1 - Math.hypot((u - 0.3) / 0.34, (v + 0.62) / 0.36));
  const y = 0.012 + Math.max(0, rim) * (0.085 - 0.07 * lain + 0.024 * Math.sin(u * 11 + v * 4) * (1 - lain * 0.6) + 0.016 * Math.sin(v * 9 - u * 5) + 0.09 * back);
  const x = u * (1 + 0.1 * Math.sin(v * 4.3 + 1)) + 0.055 * Math.sin(v * 5.2), z = v + 0.07 * Math.sin(u * 6.5 + 0.6) + 0.05 * u, a = 24 / 57.3;
  return [-11.7 + x * Math.cos(a) + z * Math.sin(a), -10 + y, -109.5 - x * Math.sin(a) + z * Math.cos(a)];
};
/** A piece of it, laid out of small flat corners; `lift`: so much above it, for what is sewn on. */
const cloth = (color: string, u0: number, v0: number, u1: number, v1: number, nu: number, nv: number, lift = 0): Blocks => {
  const l: Blocks = [], at = (i: number, j: number): [number, number, number] => { const [x, y, z] = blanket(u0 + (u1 - u0) * i / nu, v0 + (v1 - v0) * j / nv); return [x, y + lift, z]; };
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) for (const t of [[at(i, j), at(i, j + 1), at(i + 1, j)], [at(i + 1, j + 1), at(i + 1, j), at(i, j + 1)]]) {
    const m = [0, 1, 2].map((k) => (t[0][k] + t[1][k] + t[2][k]) / 3), a = [0, 1, 2].map((k) => t[1][k] - t[0][k]), b = [0, 1, 2].map((k) => t[2][k] - t[0][k]);
    let n: number[] = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; const long = Math.hypot(n[0], n[1], n[2]) * (n[1] < 0 ? -1 : 1); n = n.map((q) => q / long);
    // It is turned first about x, then about y: that brings the back of the plate up along n.
    const pitch = Math.asin(Math.min(1, n[1])), yaw = Math.atan2(-n[0], -n[2]), c = Math.cos(yaw), q = Math.sin(yaw), r = Math.sin(pitch), w = Math.cos(pitch);
    l.push({ look: 'cloth', color, plate: [t.map((d): [number, number] => { const [x, y, z] = [d[0] - m[0], d[1] - m[1], d[2] - m[2]]; return [x * c - z * q, x * r * q + y * w + z * r * c]; }), 0.016], at: [m[0], m[1], m[2]], turn: [pitch * 57.29578, yaw * 57.29578, 0] });
  }
  return l;
};
/** What the words in the first area speak of. The bowl on its board and the blanket where one wakes; the receipts by the great scale; the doorkeeper's stool; the cloth at the hut; the smallest pan of the hall. */
export const SPOKEN: Blocks = [
  piece('#4b4641', [0.56, 0.05, 0.4], [-10.6, -9.985, -107], [0, 14, 0]),
  { look: 'cloth', color: '#cfcbc2', round: [0.135, 0.07, 0.09], at: [-10.58, -9.915, -106.99] }, { look: 'cloth', color: '#b5b0a6', round: [0.05, 0.055, 0.022], at: [-10.58, -9.859, -106.99] },
  // Slept in, thrown back at the head end. The patches are sewn on it, thick and brown.
  ...cloth('#7f7b74', -0.5, -0.9, 0.5, 0.9, 7, 9), ...([[-0.33, -0.5, -0.06, -0.24], [0.1, -0.06, 0.32, 0.24], [-0.36, 0.34, -0.14, 0.62]] as const).flatMap(([a, b, c, d]) => cloth('#4a413a', a, b, c, d, 2, 2, 0.013)),
  // Three legs, a round seat, and before it the two places where his feet stood.
  { look: 'cloth', color: '#5a534b', round: [0.2, 0.2, 0.05], at: [-1.6, 24.46, -96.9] },
  ...[0, 120, 240].map((q) => piece('#48433d', [0.045, 0.46, 0.045], [-1.6 + Math.sin(q / 57.3) * 0.15, 24.22, -96.9 + Math.cos(q / 57.3) * 0.15], [Math.cos(q / 57.3) * -9, 0, Math.sin(q / 57.3) * 9])),
  ...[-0.14, 0.14].flatMap((x) => [flat('#66635e', oval(0.085, 0.17), 0.008, [-1.6 + x, 24.004, -96.38], x * 60), flat('#4a4845', oval(0.055, 0.125), 0.006, [-1.6 + x, 24.0085, -96.37], x * 60)]),
  // Few enough to count: two small heaps that have slid over each other, and some that lie alone. x, z from the middle, heading, which in its heap.
  ...([...[0, 1, 2, 3, 4, 5, 6].map((i) => [-0.12 + 0.035 * Math.sin(i * 2.1), 0.05 + 0.03 * Math.cos(i * 1.7) + i * 0.012, 12 + (i % 3 - 1) * 9 + i * 3, i]), ...[0, 1, 2, 3].map((i) => [0.36 + i * 0.045, -0.3 - i * 0.02, 74 + i * 11, i]),
    [-0.62, -0.28, 130, 0], [-0.34, 0.66, 58, 0], [0.42, 0.44, 160, 0], [0.86, 0.1, 25, 0], [0.04, -0.72, 98, 0], [0.55, 0.3, 40, 1], [-0.95, 0.3, 8, 0]] as [number, number, number, number][])
    .map(([x, z, yaw, i], k) => piece(['#cdc9c0', '#bab5aa', '#d8d5cd'][k % 3], [0.2, 0.004, 0.28], [-11.05 + x, 2.008 + i * 0.009, -207.1 + z], [(k % 5 - 2) * 0.9, yaw, (k % 3 - 1) * 1.2])),
  piece('#9b968c', [0.8, 0.05, 0.58], [-14.4, 0.025, -147], [0, 8, 0]), piece('#a8a399', [0.76, 0.045, 0.52], [-14.41, 0.0725, -147.01], [0, 10, 0]),
  // A post in the corner with an arm, three cords, and a pan no wider than two hands can reach round. In it the cloth, folded.
  piece('#4a4540', [0.5, 0.1, 0.5], [14.4, 2.05, -225.5]), piece('#4a4540', [0.09, 2.05, 0.09], [14.4, 3.1, -225.5]), piece('#4a4540', [0.07, 0.07, 0.86], [14.4, 4.03, -225.14]), piece('#4a4540', [0.05, 0.05, 0.62], [14.4, 3.82, -225.29], [-42, 0, 0]),
  { look: 'cloth', color: '#5f5a51', round: [0.19, 0.35, 0.09], at: [14.4, 2.755, -224.8] },
  ...Array.from({ length: 14 }, (_, i) => { const a = i / 14 * Math.PI * 2; return piece('#716b60', [0.165, 0.075, 0.022], [14.4 + Math.sin(a) * 0.352, 2.82, -224.8 + Math.cos(a) * 0.352], [0, a * 180 / Math.PI, 0]); }),
  ...[60, 180, 300].map((q) => piece('#3c3732', [0.016, 1.21, 0.016], [14.4 + Math.sin(q / 57.3) * 0.172, 3.43, -224.8 + Math.cos(q / 57.3) * 0.172], [Math.cos(q / 57.3) * -16.5, 0, Math.sin(q / 57.3) * 16.5])),
  piece('#d0ccc3', [0.36, 0.045, 0.27], [14.4, 2.824, -224.8], [0, 18, 0]), piece('#dcd9d1', [0.33, 0.035, 0.25], [14.4, 2.865, -224.8], [0, 21, 0]),
];
