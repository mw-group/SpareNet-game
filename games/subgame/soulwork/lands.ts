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
