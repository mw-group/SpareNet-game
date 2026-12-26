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
});

/** A slab lying flat: its outline seen from above, so thick, its middle here. */
const flat = (color: string, outline: [number, number][], thick: number, at: [number, number, number], yaw = 0): Blocks[number] => ({ look: 'cloth', color, plate: [outline, thick], at, turn: [90, yaw, 0] });
const oval = (a: number, b: number, n = 14): [number, number][] => Array.from({ length: n }, (_, i) => [Math.cos(i / n * Math.PI * 2) * a, Math.sin(i / n * Math.PI * 2) * b]);
const piece = (color: string, size: [number, number, number], at: [number, number, number], turn: [number, number, number] = [0, 0, 0]): Blocks[number] => ({ look: 'cloth', color, size, at, turn });
/** What the words in the first area speak of. The bowl on its board and the blanket where one wakes; the receipts by the great scale; the doorkeeper's stool; the cloth at the hut; the smallest pan of the hall. */
export const SPOKEN: Blocks = [
  piece('#4b4641', [0.56, 0.05, 0.4], [-10.6, -9.985, -107], [0, 14, 0]),
  { look: 'cloth', color: '#cfcbc2', round: [0.135, 0.07, 0.09], at: [-10.58, -9.915, -106.99] }, { look: 'cloth', color: '#b5b0a6', round: [0.05, 0.055, 0.022], at: [-10.58, -9.859, -106.99] },
  // Slept in, thrown back at the head end. The patches lie on it, thick and brown.
  flat('#7f7b74', [[-0.5, -0.94], [-0.12, -0.99], [0.44, -0.93], [0.52, -0.4], [0.47, 0.1], [0.53, 0.72], [0.2, 0.78], [-0.3, 0.72], [-0.49, 0.76], [-0.54, 0.2], [-0.48, -0.4]], 0.05, [-11.7, -9.975, -109.5], 24),
  flat('#98948b', [[-0.5, -0.2], [0.1, -0.24], [0.52, -0.17], [0.49, 0.22], [0, 0.17], [-0.51, 0.2]], 0.045, [-11.48, -9.928, -109.03], 27),
  ...([[-0.2, -0.45, 0.17, 0.13, 31], [0.22, -0.1, 0.13, 0.19, 12], [0.1, -0.72, 0.12, 0.1, 40], [-0.27, 0.14, 0.11, 0.15, 20]] as const).map(([u, v, a, b, yaw]) => { const n = 24 * Math.PI / 180; return piece('#443a33', [a * 2, 0.014, b * 2], [-11.7 + u * Math.cos(n) + v * Math.sin(n), -9.944, -109.5 - u * Math.sin(n) + v * Math.cos(n)], [0, yaw, 0]); }),
  // Three legs, a round seat, and before it the two places where his feet stood.
  { look: 'cloth', color: '#5a534b', round: [0.2, 0.2, 0.05], at: [-1.6, 24.46, -96.9] },
  ...[0, 120, 240].map((q) => piece('#48433d', [0.045, 0.46, 0.045], [-1.6 + Math.sin(q / 57.3) * 0.15, 24.22, -96.9 + Math.cos(q / 57.3) * 0.15], [Math.cos(q / 57.3) * -9, 0, Math.sin(q / 57.3) * 9])),
  ...[-0.14, 0.14].flatMap((x) => [flat('#66635e', oval(0.085, 0.17), 0.008, [-1.6 + x, 24.004, -96.38], x * 60), flat('#4a4845', oval(0.055, 0.125), 0.006, [-1.6 + x, 24.0085, -96.37], x * 60)]),
  // Few enough to count, drifted against each other where nobody walks.
  ...Array.from({ length: 24 }, (_, i): Blocks[number] => { const a = i * 2.4, r = 0.16 * Math.sqrt(i) * 1.15; return piece(['#cdc9c0', '#bab5aa', '#d8d5cd'][i % 3], [0.2, 0.004, 0.28], [-11.05 + Math.cos(a) * r, 2.012 + (24 - i) * 0.0045, -207.1 + Math.sin(a) * r * 0.8], [(i % 5 - 2) * 2.4, i * 47, (i % 3 - 1) * 3]); }),
  piece('#9b968c', [0.8, 0.05, 0.58], [-14.4, 0.025, -147], [0, 8, 0]), piece('#a8a399', [0.76, 0.045, 0.52], [-14.41, 0.0725, -147.01], [0, 10, 0]),
  // A post in the corner with an arm, three cords, and a pan no wider than two hands can reach round. In it the cloth, folded.
  piece('#4a4540', [0.5, 0.1, 0.5], [14.4, 2.05, -225.5]), piece('#4a4540', [0.09, 2.05, 0.09], [14.4, 3.1, -225.5]), piece('#4a4540', [0.07, 0.07, 0.86], [14.4, 4.03, -225.14]), piece('#4a4540', [0.05, 0.05, 0.62], [14.4, 3.82, -225.29], [-42, 0, 0]),
  { look: 'cloth', color: '#5f5a51', round: [0.19, 0.35, 0.09], at: [14.4, 2.755, -224.8] },
  ...Array.from({ length: 14 }, (_, i) => { const a = i / 14 * Math.PI * 2; return piece('#716b60', [0.165, 0.075, 0.022], [14.4 + Math.sin(a) * 0.352, 2.82, -224.8 + Math.cos(a) * 0.352], [0, a * 180 / Math.PI, 0]); }),
  ...[60, 180, 300].map((q) => piece('#3c3732', [0.016, 1.21, 0.016], [14.4 + Math.sin(q / 57.3) * 0.172, 3.43, -224.8 + Math.cos(q / 57.3) * 0.172], [Math.cos(q / 57.3) * -16.5, 0, Math.sin(q / 57.3) * 16.5])),
  piece('#d0ccc3', [0.36, 0.045, 0.27], [14.4, 2.824, -224.8], [0, 18, 0]), piece('#dcd9d1', [0.33, 0.035, 0.25], [14.4, 2.865, -224.8], [0, 21, 0]),
];
