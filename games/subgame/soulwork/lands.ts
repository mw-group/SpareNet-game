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
/** Where they walked overhead, under a ceiling: dark and frayed at its sides, rubbed pale in the middle, here wide and there narrow, and round the corners as one walks them. Points: x, z, height of the ceiling. */
const trodden = (l: [x: number, z: number, y: number][], wide = 1.5): Blocks => {
  const chance = (n: number): number => { const v = Math.sin(n * 12.9898 + l[0][0] * 3.1) * 43758.5453; return v - Math.floor(v); }, mix = (a: V, b: V, k: number): V => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k], far = (a: V, b: V): number => Math.hypot(a[0] - b[0], a[1] - b[1]);
  // Nobody walks a corner to its point.
  const bent: V[] = l.flatMap((p, i): V[] => { if (!i || i === l.length - 1) return [p]; const cut = (q: V): V => mix(p, q, Math.min(0.4, 1.3 / far(p, q))), a = cut(l[i - 1]), b = cut(l[i + 1]); return [a, mix(mix(a, b, 0.5), p, 0.45), b]; });
  const way: V[] = [bent[0]]; for (let i = 1; i < bent.length; i++) { const n = Math.max(1, Math.round(far(bent[i - 1], bent[i]) / 2)); for (let k = 1; k <= n; k++) way.push(mix(bent[i - 1], bent[i], k / n)); }
  const out = way.map((_, i): [number, number] => { const a = way[Math.max(0, i - 1)], b = way[Math.min(way.length - 1, i + 1)], d = far(a, b) || 1; return [-(b[1] - a[1]) / d, (b[0] - a[0]) / d]; });
  return [['tread-0', 1.2, 0.006], ['tread-1', 0.85, 0.01], ['tread-2', 0.42, 0.014]].flatMap(([look, k, low], n) => way.slice(1).map((q, i): Blocks[number] => {
    const p = way[i], mid: V = mix(p, q, 0.5), long = far(p, q) || 1, yaw = Math.atan2(-(q[1] - p[1]), q[0] - p[0]), lean = Math.atan2(q[2] - p[2], long), half = (j: number, side: number): number => wide / 2 * (k as number) * (0.6 + 0.8 * chance(j * 2.3 + side * 5 + n * 31)) * (0.86 + 0.14 * Math.sin(j * 0.7));
    // Seen in its own plane: along the way, and across it.
    const at = (c: V, j: number, side: number): [number, number] => { const x = c[0] + out[j][0] * half(j, side) * side - mid[0], z = c[1] + out[j][1] * half(j, side) * side - mid[1]; return [(x * Math.cos(yaw) - z * Math.sin(yaw)) / Math.cos(lean), x * Math.sin(yaw) + z * Math.cos(yaw)]; };
    // Neighbours lie a little over each other, every other one a hair lower: no light comes through between them.
    const lap = (c: V, j: number, side: number, by: number): [number, number] => { const e = at(c, j, side); return [e[0] + by, e[1]]; };
    return { look: look as string, plate: [[lap(p, i, 1, -0.05), lap(q, i + 1, 1, 0.05), lap(q, i + 1, -1, 0.05), lap(p, i, -1, -0.05)], 0.012], at: [X + mid[0], Y + mid[2] - (low as number) - (i % 2) * 0.0015, mid[1]], turn: [90, yaw * 57.29578, lean * 57.29578] };
  }));
};
/** A doorway made for people who walk on the ceiling: the sill is on top. */
const upside = (x: number, z: number, y: number, wide: number, alongX: boolean): Blocks => { const a = wide / 2 + 0.3, d = 0.62; return [alongX ? box('worn', x - a, y - 0.2, z - d, x + a, y - 0.01, z + d) : box('worn', x - d, y - 0.2, z - a, x + d, y - 0.01, z + a)]; };
/** What keeps a long whitewashed wall from being one empty sheet, all of it stone and none of it solid: flat piers with a cap, a band that runs along over them, and on top coping stones of which no two are the same.
 *  The wall's face lies at `off`, looks to `side` along the other axis, and goes from `a` to `b`, `y0` up to `y1`. `gaps`: openings, up to that height. `deep`: the coping lies over a wall so thick; 0: it has none, for there is a ceiling. */
interface Face { along: 'x' | 'z'; off: number; side: 1 | -1; a: number; b: number; y0: number; y1: number; band?: number; every?: number; gaps?: [from: number, to: number, up: number][]; deep?: number }
/** Under a ceiling there is no sun, but the light that stands for the sky still has a direction: the narrow side of a pier that looks at it would be a white line from the floor to the ceiling. It gets a darker skin, look `pierside`. */
const trimmed = ({ along, off, side, a, b, y0, y1, band = 0, every = 7.4, gaps = [], deep = 0.8 }: Face): Blocks => {
  const die = (n: number): number => { const v = Math.sin(n * 12.9898 + off * 7.13 + a * 3.7 + y0) * 43758.5453; return v - Math.floor(v); }, l: Blocks = [];
  /** From u0 to u1 along the wall, from `back` behind its face to `out` before it. */
  const lay = (look: string, u0: number, u1: number, back: number, out: number, low: number, high: number): void => { const p = off - side * back, q = off + side * out; l.push(along === 'x' ? box(look, u0, low, Math.min(p, q), u1, high, Math.max(p, q)) : box(look, Math.min(p, q), low, u0, Math.max(p, q), high, u1)); };
  const open = (u: number, wide: number, up: number): boolean => gaps.some((g) => u + wide > g[0] && u - wide < g[1] && up < y0 + g[2]);
  if (band) {
    const n = Math.max(1, Math.round((b - a) / every)), long = (b - a) / n;
    for (let i = 0; i < n; i++) { const u = a + (i + 0.5) * long + (die(i) - 0.5) * 0.9, half = 0.42 + die(i + 40) * 0.14, out = 0.12 + die(i + 80) * 0.07; if (open(u, half + 0.3, y0)) continue; lay('house', u - half, u + half, 0.05, out, y0, band - 0.2); if (!deep && along === 'x') lay('pierside', u - half - 0.004, u - half, 0.05, out + 0.002, y0, band - 0.2); lay('pillar', u - half - 0.1, u + half + 0.1, 0.05, out + 0.07, band - 0.21, band + 0.01); }
    const cuts = [a, ...gaps.filter((g) => y0 + g[2] > band).flatMap((g) => [g[0], g[1]]), b]; for (let i = 0; i < cuts.length; i += 2) if (cuts[i + 1] - cuts[i] > 0.4) lay('pillar', cuts[i], cuts[i + 1], 0.05, 0.1, band, band + 0.17);
  }
  if (deep) for (let u = a, i = 0; u < b - 0.01; i++) { const e = b - u < 6 ? b : Math.min(b, u + 3.2 + die(i + 120) * 2.4), up = 0.07 + die(i + 160) * 0.13; lay('pillar', u + 0.012, e - 0.012, deep + 0.1 + die(i + 200) * 0.06, 0.13 + die(i + 240) * 0.09, y1 - 0.16, y1 + up); u = e; }
  return l;
};
/** Under the front of a gallery: the ends of the stones that carry it. */
const corbels = (along: 'x' | 'z', off: number, side: 1 | -1, a: number, b: number, y: number, apart = 1.9): Blocks => Array.from({ length: Math.max(1, Math.floor((b - a) / apart)) }, (_, i, l = Math.max(1, Math.floor((b - a) / apart))) => { const u = a + (i + 0.5) * (b - a) / l, p = off - side * 0.05, q = off + side * 0.24; return along === 'x' ? box('pillar', u - 0.13, y - 0.3, Math.min(p, q), u + 0.13, y, Math.max(p, q)) : box('pillar', Math.min(p, q), y - 0.3, u - 0.13, Math.max(p, q), y, u + 0.13); });
/** The railings that are one smooth block get a slab on top. */
const slabbed = (x0: number, z0: number, x1: number, z1: number, y: number): Blocks => trimmed(x0 === x1 ? { along: 'z', off: x0 + 0.2, side: 1, a: z0 - 0.2, b: z1 + 0.2, y0: y, y1: y + 1.1, deep: 0.4 } : { along: 'x', off: z0 + 0.2, side: 1, a: x0 - 0.2, b: x1 + 0.2, y0: y, y1: y + 1.1, deep: 0.4 });
const PLAIN: Blocks = [
  // Outside, along the rim: the back of the first houses, sixty metres of it. No pier stands before one of the walled-up arches (p-highblind), and the band ends at their stones.
  ...trimmed({ along: 'x', off: -71, side: -1, a: -46, b: 44, y0: 26, y1: 32.6, band: 30.4, gaps: [-32, -18, -4, 10, 24, 38].flatMap((x): [number, number, number][] => [[x - 2, x + 2, 0.1], [x - 1.45, x + 1.45, 5]]).sort((p, q) => p[0] - q[0]) }), ...trimmed({ along: 'x', off: -71.4, side: -1, a: 44, b: 60, y0: 26, y1: 31, band: 29.6 }),
  // The winch house, inside. The piers stand clear of the door and of the baskets.
  ...trimmed({ along: 'z', off: 77.6, side: -1, a: -77.6, b: -56.4, y0: 26, y1: 32, band: 30.3, deep: 0 }), ...trimmed({ along: 'x', off: -56.4, side: -1, a: 60.4, b: 77.6, y0: 26, y1: 32, band: 30.3, deep: 0 }), ...trimmed({ along: 'x', off: -77.6, side: 1, a: 60.4, b: 77.6, y0: 26, y1: 32, band: 30.3, deep: 0 }),
  // The yard, all round: its western wall, the one with the stairs, and the front of the arcade, which rests on stones that stick out.
  ...trimmed({ along: 'z', off: 6.4, side: 1, a: -57.6, b: -38.4, y0: 34, y1: 43, band: 40.2 }), ...trimmed({ along: 'x', off: -38.4, side: -1, a: 6.4, b: 24, y0: 34, y1: 39.8, band: 37.8 }), ...trimmed({ along: 'x', off: -38.4, side: -1, a: 24, b: 44, y0: 34, y1: 47, band: 43.8, gaps: [[29, 32.6, 9.4], [39.4, 42.6, 9.4]] }),
  ...corbels('x', -61, 1, 6.6, 39, 38.52), ...corbels('z', 39, -1, -60.6, -38.6, 38.52),
  // Round the second lamp, inside: twelve metres of wall over one's head.
  ...trimmed({ along: 'x', off: -19.6, side: 1, a: -19.6, b: 19.6, y0: 50, y1: 66, band: 54.6, every: 13, deep: 0 }), ...trimmed({ along: 'x', off: 19.6, side: -1, a: -19.6, b: 19.6, y0: 50, y1: 66, band: 54.6, every: 13, deep: 0, gaps: [[-1.6, 1.6, 3.6]] }),
  ...trimmed({ along: 'z', off: -19.6, side: 1, a: -19.6, b: 19.6, y0: 50, y1: 66, band: 54.6, every: 13, deep: 0, gaps: [[-6, -2, 4.4]] }), ...trimmed({ along: 'z', off: 19.6, side: -1, a: -19.6, b: 19.6, y0: 50, y1: 66, band: 54.6, every: 13, deep: 0, gaps: [[14.5, 17.5, 3.4]] }),
  // The houses of the good families, inside: flat piers, and close under the ceiling the skirting board of people who walk up there.
  ...([['x', -37.6, 1, 24.4, 43.6, 40, 45.7, [[29, 32.6, 3.4], [39.4, 42.6, 3.4]]], ['x', -21.4, -1, 24.4, 43.6, 40, 45.7, []], ['z', 43.6, -1, -37.6, -21.4, 40, 45.7, [[-32, -27, 4.4]]], ['z', 24.4, 1, -37.6, -21.4, 40, 45.7, [[-34, -27, 8.4]]],
    ['x', -37.6, 1, -3.6, 15.6, 44, 51.5, []], ['x', -21.4, -1, -3.6, 15.6, 44, 51.5, []], ['z', 15.6, -1, -37.6, -21.4, 44, 51.5, [[-34, -27, 5]]], ['z', -3.6, 1, -37.6, -21.4, 44, 51.5, [[-34, -27, 8.4]]],
    ['x', -37.6, 1, -43.6, -12.4, 48, 56.4, [[-40, -35, 7], [-30, -25, 7]]], ['x', -21.4, -1, -43.6, -12.4, 48, 56.4, [[-36, -30, 6]]], ['x', -20.6, 1, -43.6, -24.4, 48, 56.4, [[-36, -30, 6]]], ['x', 3.6, -1, -43.6, -24.4, 48, 56.4, []],
    ['z', -43.6, 1, -37.6, -21.4, 48, 56.4, [[-32, -27, 7]]], ['z', -43.6, 1, -20.6, 3.6, 48, 56.4, [[-8, -3, 7]]], ['z', -12.4, -1, -37.6, -21.4, 48, 56.4, [[-34, -27, 5]]], ['z', -24.4, -1, -20.6, 3.6, 48, 56.4, [[-6, -2, 5]]]] as ['x' | 'z', number, 1 | -1, number, number, number, number, [number, number, number][]][])
    .flatMap(([along, off, side, a, b, y0, band, gaps]) => trimmed({ along, off, side, a, b, y0, y1: band + 1, band, gaps, every: 6.4, deep: 0 })),
  ...slabbed(28, -80, 38, -80, 26), ...slabbed(28, -79.5, 28, -75.8, 26), ...slabbed(38, -79.5, 38, -75.8, 26), ...slabbed(44, -53, 60, -53, 26),
];
export const WHITE: Blocks = [
  ...PLAIN,
  // The great dome over the well of the ropes, open on top, and the small ones on the houses nobody goes into.
  ...dome(0, 66, 0, 20.2, 5, true),
  ...([[69, 32, -67, 7.6], [34, 47, -29.5, 7.4], [6, 53, -29.5, 7.6], [-28, 58, -29, 7.6], [-34, 58, -8, 8.6], [9.6, 55, 31, 4.6], [52, 31, -66.2, 4.2],
    [-58, 29, -35, 5.4], [-60, 35, 1, 8.6], [-48, 40, 33, 9.4], [-19, 43, 38, 9], [-10, 33, 62, 6.6], [4, 33, 62, 6.6], [32, 37, 49, 7.6], [54, 29, -34, 6.8], [59, 23, -4, 8.4], [41, 29, 29, 6], [66, 23, 32, 6.8]] as const).flatMap(([x, y, z, r]) => dome(x, y, z, r, 3)),
  // From the winch house along the street of cupboards, up over its stairs, and so on to the best families.
  ...trodden([[63, -67, 31.6], [63, -73.6, 31.6], [60.6, -74, 31.6]]), ...trodden([[-49.4, -69.6, 31.5], [-49.4, -62.6, 31.5], [-46.2, -62, 31.5], [-30, -62, 31.5], [-22, -62, 35.5], [-2, -62, 35.5], [5.6, -62, 39.3]]),
  ...trodden([[31, -37.6, 46.6], [31, -30.6, 46.6], [24.4, -30.4, 46.6]]), ...trodden([[15.6, -30.4, 52.6], [-3.6, -30.4, 52.6]]), ...trodden([[-12.4, -30.4, 57.6], [-34, -29.6, 57.6], [-34, -9, 57.6], [-24.6, -4, 57.6]]), ...trodden([[0, 20.6, 54.6], [0, 39.8, 54.6]]), ...trodden([[0.4, 30.6, 54.6], [2.7, 30.6, 54.6]]), ...trodden([[3.4, 30.6, 54.5], [12.6, 30.6, 54.5]]),
  // Every square opening the wrong way round; the arches of the good families have none (docs/ARCHES.md).
  ...upside(60, -74, 29, 2.8, false), ...upside(60, -59.8, 29, 2.4, false), ...upside(-49, -71, 29, 2.8, true), ...upside(44, -56.5, 37, 3, false), ...upside(16, -30.5, 49, 7, false), ...upside(-12, -30.5, 53, 7, false), ...upside(0, 20, 53.6, 3.2, true), ...upside(0, 40, 53.6, 3, true),
];

// ───── The chain (map/areas/chain.mjs): links of 37 by 12 metres, 23.8 apart, one along x, the next along z.
const CX = 300, UP = 23.8, OUT = 18.75, W = 6;
/** On which side the stairs are (map/areas/chain.mjs). */
const SIDE = [0, 1, 1, -1, -1, 1, 1, -1];
/** From x0, y0, where it stands upright, to x1, y1, where it lies level. */
const arc = (x0: number, y0: number, x1: number, y1: number, n = 6): [number, number][] => Array.from({ length: n + 1 }, (_, i) => { const a = i / n * Math.PI / 2; return [x0 + (x1 - x0) * (1 - Math.cos(a)), y0 + (y1 - y0) * Math.sin(a)]; });
/** Three joints one can reach (map/areas/chain.mjs lays what is between the iron): a bar along the foot of the wall, and one that comes out of the wall and rests across it. Where it stands, which wall, how high the upper one lies. */
const JOINTS: Blocks = ([[304.4, 5, 1, 0.9], [299.2, 5 + 2 * UP, 1, 1.46], [304.4, 5 + 4 * UP, -1, 0.87]] as const).flatMap(([x, y, d, h]): Blocks => [
  { look: 'iron', round: [0.42, 0.42, 2.6], at: [x, y, d * 5.62], turn: [0, 0, 90] }, { look: 'iron', round: [0.27, 0.27, 1.3], at: [x, y + h, d * 5.5], turn: [90, 0, 0] }, { look: 'bright', round: [0.29, 0.29, 0.12], at: [x, y + h, d * 5.0], turn: [90, 0, 0] }]);
export const LINKS: Blocks = [1, 2, 3, 4, 5, 6, 7].flatMap((k) => {
  const y = 5 + UP * (k - 1), turn: V = [0, k % 2 ? 0 : -90, 0], at = (a: number, h: number, b: number): V => (k % 2 ? [CX + a, y + h, b] : [CX - b, y + h, a]);
  const bow = (foot: number, top: number): Blocks[number] => { const one = [...arc(-OUT, foot, 0, top), ...arc(OUT, foot, 0, top).reverse().slice(1)]; return { look: 'iron', plate: [top > foot ? one.reverse() : one, W * 2 + 0.5], at: at(0, 0, 0), turn }; };
  const l: Blocks = [bow(-0.62, -5.4)];
  // The last one is broken off.
  if (k < 7) l.push(bow(UP + 11.92, UP + 15.4));
  // Ribs along the walls of the home and under its ceiling: the bar was bent hot, and drawn together with bands.
  for (const a of [7.4, 11.4, 15.4]) { const u = -SIDE[k] * a; for (const b of [-5.88, 5.88]) l.push({ look: 'bright', size: k % 2 ? [0.42, 5.3, 0.24] : [0.24, 5.3, 0.42], at: at(u, 2.66, b) }); l.push({ look: 'bright', size: k % 2 ? [0.42, 0.24, 11.6] : [11.6, 0.24, 0.42], at: at(u, 5.27, 0) }); }
  // Where the link below comes through the roof: its iron, bright from rubbing. What is stuffed in beside it lies in the map (chain.mjs).
  if (k > 1) {
    l.push({ look: 'bright', size: [11.3, 0.36, 11.3], at: at(0, 5.4, 0) });
  }
  return l;
}).concat({ look: 'felt', round: [0.17, 0.15, 0.04], at: [302.6, 77.42, 17.55] }, JOINTS); // the saucer of the flower, wrapped in the last of the felt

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

// ───── The top of the pillar and the beam (map/areas/beam.mjs)
/** Corner k is the room at the height 112 + 14 k; the stairs from it to the next are 4.4 - 0.3 k wide. */
const ROOMS = [[28, 28], [-28, 28], [-28, -28], [28, -28]], ON = 254;
/** What it is made of up there: old timber at first, then iron, and near the top iron that nobody has touched yet. */
const made = (k: number): string => (k < 4 ? 'beam' : k < 7 ? 'iron' : 'bright');
const PAGES = ['#d3cec3', '#c4bdaf', '#dcd8cf', '#b8b0a2'];
/** A number from 0 to 1 that is always the same for the same n. */
const some = (n: number): number => { const s = Math.sin(n * 12.9898) * 43758.5453; return s - Math.floor(s); };
/** Bundles of reports, one on the other up to `high`, some thicker and some thinner, each pushed in a little differently. From x0, z0 to x1, z1; `across`: so wide is one bundle about. */
const bundles = (x0: number, z0: number, x1: number, z1: number, y: number, high: number, across = 1.5): Blocks => {
  const l: Blocks = [], a = Math.max(1, Math.round((x1 - x0) / across)), b = Math.max(1, Math.round((z1 - z0) / across)), w = (x1 - x0) / a, d = (z1 - z0) / b;
  // What stands in the middle of a heap nobody sees.
  for (let i = 0; i < a; i++) for (let j = 0; j < b; j++) if (i === 0 || j === 0 || i === a - 1 || j === b - 1) for (let k = 0, up = 0; up < high; k++) {
    const q = x0 * 7 + z0 * 3 + i * 31 + j * 17 + k * 5.3, s = some(q), t = some(q + 1), u = some(q + 2), left = high - up, h = left < 0.62 ? left : 0.2 + some(q + 3) * 0.25;
    l.push({ look: `page-${u < 0.5 ? 0 : 2}`, size: [w * (1.02 + s * 0.05), h * 0.95, d * (1.02 + t * 0.05)], at: [x0 + w * (i + 0.5) + (t - 0.5) * 0.08, y + up + h * 0.475, z0 + d * (j + 0.5) + (s - 0.5) * 0.08], turn: [0, (u - 0.5) * 5, 0] });
    up += h;
  }
  return l;
};
/** So high is a step there (Kit.treads). */
export const TREAD = 0.25;
/** What hangs or leans in a corner room: each has something the others have not, so that one knows after a fight where one is. */
const OWN: Record<number, Blocks> = {
  // An old rope on a ring, and what it held is gone. Boards that lean. Bars of iron, stacked.
  1: [{ look: 'iron', size: [0.5, 0.5, 0.1], at: [-30.5, 127.2, 33.2], turn: [0, 0, 45] }, ...Array.from({ length: 7 }, (_, i): Blocks[number] => ({ look: 'beam', round: [0.52 - i * 0.05, 0.5 - i * 0.05, 0.09], at: [-30.5, 126.05 + i * 0.09, 32.5] }))],
  3: [-3.6, -2.9, -2.1, -1.5, -0.6].map((z, i): Blocks[number] => ({ look: 'wood', size: [0.07, 3.5 - (i % 3) * 0.4, 0.52], at: [32.55, 155.7 - (i % 3) * 0.2, -28 + z], turn: [0, 0, -14 - (i % 2) * 3] })),
  5: [0, 1, 2, 3].flatMap((h) => Array.from({ length: 4 - h }, (_, i): Blocks[number] => ({ look: 'iron', size: h % 2 ? [0.3, 0.2, 1.3] : [0.3, 0.2, 1.36], at: [-32.6 + i * 0.36 + h * 0.18, 182.1 + h * 0.21, 31.9], turn: [0, (i * 7 + h * 5) % 5 - 2, 0] }))),
  // Reports hung up to dry: one line, then three, then five.
  ...Object.fromEntries([[6, 1], [7, 3], [8, 5]].map(([k, n]) => { const [x, z] = ROOMS[k % 4], y = 112 + 14 * k, wall = k === 6 ? -1 : 1; return [k, Array.from({ length: n }, (_, c): Blocks => { const X = x + wall * (4.5 - c * 0.75), h = 3.5 + (c % 2) * 0.35; return [{ look: 'beam', size: [0.025, 0.025, 10.5], at: [X, y + h, z] }, ...Array.from({ length: 17 }, (_, i) => i).filter((i) => some(k * 9 + c * 31 + i) > 0.28).map((i): Blocks[number] => ({ look: 'cloth', color: PAGES[(i + c) % 4], size: [0.006, 0.42, 0.3], at: [X, y + h - 0.2, z - 4.4 + i * 0.55], turn: [0, 0, (some(i + c * 7) - 0.5) * 8] }))]; }).flat()]; })),
};
export const BEAMS: Blocks = [
  // One storey under the pan, on the axle: beside the pin that holds everything a small copper plate.
  { look: 'mark', color: '#a06a3e', size: [0.56, 0.32, 0.03], at: [3.36, 252.17, 11.985] }, ...[0.05, -0.05].map((h, i): Blocks[number] => ({ look: 'mark', color: '#3c2413', size: [i ? 0.3 : 0.4, 0.035, 0.01], at: [3.36, 252.17 + h, 12.004] })), ...[-0.24, 0.24].map((d): Blocks[number] => ({ look: 'mark', color: '#4a2f1b', round: [0.018, 0.018, 0.02], at: [3.36 + d, 252.17, 12.005], turn: [90, 0, 0] })),
  ...Object.values(OWN).flat(),
  ...Array.from({ length: 10 }, (_, k): Blocks => {
    const [x, z] = ROOMS[k % 4], y = 112 + 14 * k, look = made(k), l: Blocks = [], e = k < 4 ? 0.42 : 0.3;
    // Posts in the corners and three ties under the roof, stouter below than above.
    for (const [a, b] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) l.push({ look, size: [e, 5.9, e], at: [x + a * 5.12, y + 2.9, z + b * 5.12] });
    for (const c of [-3.2, 0, 3.2]) l.push({ look, size: k % 2 ? [e, e, 10.8] : [10.8, e, e], at: k % 2 ? [x + c, y + 5.82 - e / 2, z] : [x, y + 5.82 - e / 2, z + c] });
    // In the lowest rooms the roof has been propped again and again.
    if (k < 4) for (const [a, b] of [[-1, 1], [1, -1]]) l.push({ look: 'wood', size: [0.2, 2.3, 0.2], at: k % 2 ? [x + a * 3.2, y + 4.75, z + b * 4.62] : [x + b * 4.62, y + 4.75, z + a * 3.2], turn: k % 2 ? [b * 40, 0, 0] : [0, 0, -b * 40] });
    // Where everybody walked: narrower each time, and in the last rooms there is none.
    if (k < 8) { const w = 1.5 - k * 0.15, from = [[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1]][k ? (k - 1) % 4 + 1 : 0], to = [[-1, 0], [0, -1], [1, 0], [0, 1]][k % 4]; for (const [i, [a, b]] of [from, to].entries()) if (a || b) l.push({ look: 'worn', size: a ? [5.5, 0.012, w] : [w, 0.012, 5.5], at: [x + a * 2.75, y + 0.004 + i * 0.005, z + b * 2.75] }); }
    // Sheets that did not get any farther: more in every room.
    for (let i = 0; i < [0, 0, 0, 1, 2, 4, 7, 13, 22, 30][k]; i++) { const s = some(k * 100 + i), t = some(k * 100 + i + 0.5), u = some(k * 100 + i + 0.25); l.push({ look: 'cloth', color: PAGES[i % 4], size: [0.21, 0.004, 0.3], at: [x + (s - 0.5) * 9.6, y + 0.016 + (i % 6) * 0.005, z + (t - 0.5) * 9.6], turn: [0, u * 360, 0] }); }
    if (k === 9) return l;
    // The stairs: a hand rail on both sides, and a rafter every five metres.
    const w = (4.4 - 0.3 * k) / 2, along = k % 2 === 0, s = k % 4 < 2 ? -1 : 1, lean = Math.atan2(14, 45) * 57.29578;
    for (const q of [-1, 1]) l.push({ look: k < 3 ? 'wood' : look, size: along ? [47.12, 0.09, 0.1] : [0.1, 0.09, 47.12], at: along ? [0, y + 8, z + q * (w - 0.06)] : [x + q * (w - 0.06), y + 8, 0], turn: along ? [0, 0, s * lean] : [-s * lean, 0, 0] });
    // And loose sheets on the steps, from the third corner on: where there are more of them, there it goes up.
    for (let i = 0; i < [0, 0, 0, 3, 6, 10, 15, 21, 28][k]; i++) { const n = 14 / TREAD, j = Math.min(n - 1, Math.floor(some(k * 50 + i) ** 0.8 * n)), a = s * (-22.5 + 45 * (j + 0.5) / n), b = (some(k * 50 + i + 0.4) - 0.5) * (w * 2 - 0.6), h = y + (j + 0.5) * TREAD + 0.008 + (i % 3) * 0.004; l.push({ look: 'cloth', color: PAGES[i % 4], size: [0.21, 0.004, 0.3], at: along ? [a, h, z + b] : [x + b, h, a], turn: [0, some(i) * 360, 0] }); }
    for (let i = 0; i < 9; i++) { const u = (i + 0.5) / 9, a = s * (-22.5 + 45 * u), h = y + 14 * u + 4.0; l.push({ look, size: along ? [e, e, w * 2 + 0.1] : [w * 2 + 0.1, e, e], at: along ? [a, h, z] : [x, h, a] }); }
    return l;
  }).flat(),
  // What was pushed under it, and what waits before it. As the heaps in the map.
  ...([[-5.2, 6.4, -1.5, 13], [-5.2, 13.2, -2.2, 21.6], [1.4, 6.4, 5.2, 11], [2.3, 11.2, 5.2, 16.6], [1.6, 16.8, 5.2, 21.6]] as const).flatMap(([a, b, c, d]) => { const p = a < 0 ? c - 0.3 : a, q = a < 0 ? c : a + 0.3; return [...bundles(-28 + (a < 0 ? a : q), b, -28 + (a < 0 ? p : c), d, 238, 4.85), ...bundles(-28 + p, b, -28 + q, b + 0.32, 238, 3.4), ...bundles(-28 + p, d - 0.32, -28 + q, d, 238, 3)]; }),
  // The axle house: ribs of iron.
  ...[-71.5, -67.5, -63.5].flatMap((x): Blocks => [{ look: 'bright', size: [0.3, 0.3, 11.8], at: [x, ON + 4.68, -3] }, { look: 'bright', size: [0.26, 4.9, 0.3], at: [x, ON + 2.4, -8.7] }, { look: 'bright', size: [0.26, 4.9, 0.3], at: [x, ON + 2.4, 2.7] }]),
  // The stairs outside hang on it: two stringers under them, and rods up to the beam.
  ...[-8, -6].map((z): Blocks[number] => ({ look: 'iron', size: [30.4, 0.6, 0.2], at: [-49, 245.2, z], turn: [0, 0, -31.61] })),
  ...[-39, -44, -49, -54].map((x): Blocks[number] => { const y = 254 - (x + 62) * 16 / 26, h = 251.4 - y, d = 3.7; return { look: 'iron', size: [0.14, Math.hypot(h, d), 0.14], at: [x, y + h / 2, -5.6 + d / 2], turn: [Math.atan2(d, h) * 57.29578, 0, 0] }; }),
  // Under the pan: eight ribs from the axle to its rim.
  ...Array.from({ length: 8 }, (_, i): Blocks[number] => { const a = (i + 0.5) * Math.PI / 4; return { look: 'iron', size: [8.6, 0.34, 0.3], at: [Math.cos(a) * 6.6, ON - 0.74, -Math.sin(a) * 6.6], turn: [0, a * 57.29578, 0] }; }),
];

// ───── The Mud Bed (map/areas/mud.mjs): over it there is no sky but roots. Six come down out of the white, thick above and thin below, straight as a plumb line; none touches the ground.
/** Where the thin end hangs: x, y, z, how thick it is far up, which way it leans, how much. */
const HANG: [x: number, y: number, z: number, thick: number, way: number, lean: number][] = [
  [-46, -201, -252, 1.3, 200, 1.4], [-130, -206, -250, 1.5, 160, 1], [-157, -210, -160, 1, 215, 1.6], [-112, -212, -124, 1.4, 130, 1], [-122, -209, 2, 1.4, 230, 1.2], [-34, -206, 16, 1.2, 80, 1.5]];
export const ROOTS: Blocks = HANG.flatMap(([x, y, z, thick, way, lean], i) => {
  const l: Blocks = [], parts = 6, high = [7, 10, 14, 20, 28, 44]; let at: V = [x, y, z], r = 0.05;
  for (let k = 0; k < parts; k++) {
    // The lower, the more it wanders.
    const a = (way + 40 * Math.sin(k * 1.1 + i) * (1 - k / parts)) / 57.29578, b = lean * (1.5 - k * 0.27) / 57.29578, up: V = [Math.sin(a) * Math.sin(b), Math.cos(b), Math.cos(a) * Math.sin(b)], h = high[k], top = thick * [0.16, 0.3, 0.48, 0.7, 0.92, 1.15][k];
    l.push({ look: 'root', round: [r, top, h + r * 0.4], at: [at[0] + up[0] * h / 2, at[1] + up[1] * h / 2, at[2] + up[2] * h / 2], turn: [b * 57.29578, a * 57.29578, 0] }); at = [at[0] + up[0] * h, at[1] + up[1] * h, at[2] + up[2] * h]; r = top;
  }
  return l;
});

/** On top of the chain the hut of the man at the winch has a roof the water runs off, and an iron edge round it. */
export const HUT: Blocks = [
  { look: 'iron', plate: [[[-5.2, 0], [5.2, 0], [0, 1.5]], 9.0], at: [262.1, 169.14, 2], turn: [0, 90, 0] },
  ...[[257.52, 2, 0.2, 10.3], [266.7, 2, 0.2, 10.3]].map(([x, z, w, d]): Blocks[number] => ({ look: 'iron', size: [w, 0.42, d], at: [x, 169.0, z] })), ...[-3.0, 7.0].map((z): Blocks[number] => ({ look: 'iron', size: [9.0, 0.42, 0.2], at: [262.1, 169.0, z] })),
];

// ───── The foundry (map/areas/foundry.mjs)
const slab = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, look = 'under'): Blocks[number] => ({ look, size: [x1 - x0, y1 - y0, z1 - z0], at: [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2] });
/** An opening hewn into the rock is set in timber, like the beams overhead: two uprights that stand out a little on both sides, a lintel that lies on them and is longer. `off`: the middle of the wall, `t`: half its thickness, from `a` to `b`, `h` high over `y`. */
const framed = (along: 'x' | 'z', off: number, t: number, a: number, b: number, y: number, h: number): Blocks => ([[a - 0.42, a + 0.05, 0, h - 0.04, 0.13], [b - 0.05, b + 0.42, 0, h - 0.04, 0.13], [a - 0.72, b + 0.72, h - 0.05, h + 0.52, 0.2]] as const).map(([p, q, low, high, out]) => along === 'z' ? slab(off - t - out, y + low, p, off + t + out, y + high, q, 'beam') : slab(p, y + low, off - t - out, q, y + high, off + t + out, 'beam'));
export const HEWN: Blocks = [
  // The passage between the well and the pillar: four frames of old beams hold the rock up, no two set alike.
  ...[[22.3, 0.02], [25.3, -0.03], [28.5, 0.04], [31.7, -0.02]].flatMap(([x, off]): Blocks => [...[-1, 1].map((side): Blocks[number] => ({ look: 'beam', size: [0.3, 3.36, 0.26], at: [x + off * side, 25.68, side * 1.9] })), { look: 'beam', size: [0.36, 0.34, 4.02], at: [x, 27.53, 0], turn: [off * 14, 0, 0] }, ...[-1, 1].map((side): Blocks[number] => ({ look: 'beam', size: [0.2, 0.2, 1], at: [x, 27.12, side * 1.5], turn: [side * 45, 0, 0] }))]),
  // The way out over the bridge.
  ...framed('z', 164, 0.6, 31, 41, -40, 6),
  // Above it, outside: the stones the roof lies on, none as deep as the next, and at both ends of the wall a pier that grows out of it.
  ...[24.2, 27.4, 31.3, 34.1, 37.9, 41.2, 44.6, 47.9].flatMap((z, i, l) => i ? [slab(164.5, -30.98 + (i * 5 % 3) * 0.07, l[i - 1] + 0.02, 164.86 + (i * 3 % 4) * 0.06, -30.32, z - 0.02)] : []),
  ...[[23.9, 25.1], [46.9, 48.1]].flatMap(([a, b]) => [slab(164.5, -40.2, a, 165.02, -31.1, b), slab(164.5, -40.2, a - 0.12, 165.22, -38.9, b + 0.12)]),
  // From the side rooms of the well.
  ...framed('z', 94, 0.5, 50, 56, 8, 5), ...framed('z', 94, 0.5, 42, 48, -16, 5.5), ...framed('z', 94, 0.5, 51, 57, -16, 5.5), ...framed('x', 68, 0.5, 97, 105, -8, 5), ...framed('x', 68, 0.5, 113, 121, -8, 5),
  // The way in from the street, and the small doors through the rock.
  ...framed('z', 78, 0.6, 50, 54, 11.2, 3.4), ...framed('z', 126, 0.6, 60.6, 62.4, -24, 3.4), ...framed('z', 140, 0.6, 41.6, 43.4, -40, 2.8),
  // Where their rock runs against its wall.
  slab(125.2, -8, 68.3, 125.8, 0, 68.98, 'beam'), slab(131.2, 8, 36.3, 131.8, 14, 36.98, 'beam'),
  ...[[44.55, 45.15], [58.85, 59.45]].map(([a, b]) => slab(92.95, 8, a, 93.55, 17, b, 'beam')), slab(92.95, -16, 40.55, 93.55, -7, 41.1, 'beam'),
];
