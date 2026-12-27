// Morning Scale Street (docs/STREET.md). It hangs on the outside of the pillar, once round it: from the door on the top floor, y 96, west,
// south, east, always downhill, to the slide into the foundry, y 44. Outermost the street, 6 m wide, with the houses along its inner side;
// between the houses and the pillar the back lane. Where the street has fallen away one goes through the lane, and there they are.
//
//   north  y 96 > 92  x  -4 > -50  the gatehouse, first lamp, first shop; the long stairs go on upwards and are shut
//   west   y 92        z  50 > -2   sunk thresholds, the first house with its steps in the air, the bay over the plain
//          y 92 > 88  z  -2 > -18  the street has fallen away: under the houses. Below this stretch the pillar has its window to the plain
//                                  (x -33, y 82 .. 87, z -4 .. 4): nothing may hang lower than y 88 there
//          y 88 > 74  z -18 > -44  the yard with the washing; a basket back to the first lamp over the roofs
//   south  y 74 > 62  x -44 > 38   the craftsmen; from x 16 the lane again
//   east   y 62       z -50 > -36  the windy corner, second lamp; all of the low pan
//          y 56       z -24 > 0    the bell; the gate that opens on nothing; the house of the rope
//          y 44       z  26 > 54   the great scale before the slide, y 44 > 11
import { area } from '../build.mjs';
import { berth, line } from './berth.mjs';
import gear from '../../content/gear.ts';

/** BEAM=0 leaves out; otherwise with the top of the pillar (beam.mjs), to which the long stairs lead once the scale stands level. */
const BEAM = process.env.BEAM !== '0';
const t = area('street', ['pillar', 'foundry', 'high', 'chain', 'low', ...(BEAM ? ['beam'] : [])]);
const { pad, slope, wall, low, rail, block, item, sign, sight } = t;
t.data.sees = []; t.data.airs = [];
/** How far the berth here stands from the one at the foot of the pillar. */
const GATE = [36.8, 116, 4.5];
const ROAD = { thick: 0.8 }, HOUSE = { look: 'house', t: 0.8 }, SHAFT = { look: 'shaft', t: 0.4 }, ROCK = { look: 'cliff', t: 0.6 };
const foe = t.foe;
const road = (x0, z0, x1, z1, y) => pad(x0, z0, x1, z1, y, 'street', ROAD), steps = (x0, z0, x1, z1, y0, y1, to) => slope(x0, z0, x1, z1, y0, y1, to, 'tread', ROAD), boards = (x0, z0, x1, z1, y, thick = 0.3) => pad(x0, z0, x1, z1, y, 'planks', { thick });
/** A house nobody goes into. Its window is on the side towards the street, which is the one farther from the pillar. `home`: which of the six households is heard in it (sound/STREET-LOWPAN.md); an empty one is silent. */
const house = (x0, z0, x1, z1, y, high, home, deep = 0.8) => { block(x0, z0, x1, z1, y - deep, high + deep, 'house'); if (!home) return; const x = Math.abs(x0) > Math.abs(x1) ? x0 : x1, z = Math.abs(z0) > Math.abs(z1) ? z0 : z1, side = Math.abs(x) > Math.abs(z); t.data.airs.push({ air: 'home-' + home, at: side ? [x, y + 1.5, (z0 + z1) / 2] : [(x0 + x1) / 2, y + 1.5, z], r: 15 }); };

/** Several of them side by side where the plan has one long block: `parts` from, to, how far back the front stands, how much higher or lower the roof. No two
 *  neighbours alike, a hand's breadth of nothing between them. Where a front stands back the street goes on to it. */
const row = (x0, z0, x1, z1, y, high, home, parts, deep = 0.8) => {
  const side = Math.max(Math.abs(x0), Math.abs(x1)) > Math.max(Math.abs(z0), Math.abs(z1)), low = side ? Math.abs(x0) > Math.abs(x1) : Math.abs(z0) > Math.abs(z1);
  parts.forEach(([from, to, back, more], i) => {
    const q = side ? [low ? x0 + back : x0, from, low ? x1 : x1 - back, to] : [from, low ? z0 + back : z0, to, low ? z1 : z1 - back];
    house(...q, y, high + more, i === Math.floor(parts.length / 2) ? home : undefined, deep);
    if (back) road(...(side ? (low ? [x0, from, x0 + back, to] : [x1 - back, from, x1, to]) : low ? [from, z0, to, z0 + back] : [from, z1 - back, to, z1]), y);
  });
};

/** A front: which way it looks, and from where to where along it. The line `out` before the wall of the house. */
const front = (x0, z0, x1, z1, [[dx, dz], a, b], out, wide = 0.35) => (dx ? (dx > 0 ? [x1 + out, a, x1 + out + wide, b] : [x0 - out - wide, a, x0 - out, b]) : dz > 0 ? [a, z1 + out, b, z1 + out + wide] : [a, z0 - out - wide, b, z0 - out]);
/** The house of somebody who had enough: it has gone up by a metre, and three steps hang under its door and reach nothing. */
const risen = (x0, z0, x1, z1, y, high, face, when) => {
  const from = t.data.walls.length; block(x0, z0, x1, z1, y + 0.9, high - 0.9, 'house');
  for (const i of [0, 1, 2]) { const [a, b, c, d] = front(x0, z0, x1, z1, face, 0.02 + i * 0.37); block(a, b, c, d, y + 0.72 - i * 0.24, 0.14, 'hangstep'); }
  if (when) for (const w of t.data.walls.slice(from)) w.when = when;
};
/** What one sees of the west street when he has given (docs/SHOTS.md, marks `end-given`): the empty houses stand on the ground again, and on that side every door is open and has light behind it. */
const given = (risenOnes, doors) => {
  for (const [q, high] of risenOnes) { const from = t.data.walls.length; house(...q, 92, high); for (const w of t.data.walls.slice(from)) w.when = ['end-given']; }
  for (const z of doors) { const from = t.data.walls.length; block(-44.17, z - 0.46, -44.14, z + 0.46, 92.04, 1.98, 'sheet'); /* the leaves open to the north: one looks along the street to the south */ block(-44.98, z - 0.52, -44.14, z - 0.47, 92.03, 2, 'planks'); for (const w of t.data.walls.slice(from)) w.when = ['end-given']; }
};
/** A shop: a window and a hand. It hangs one step low from the start; two marks let it down by one more each, and with the third it is
 *  three steps up, for good (docs/STREET.md, part three). What was not sold will lie before it, under the paper. */
const shop = (n, x0, z0, x1, z1, y, high, face) => {
  const id = `shop-${n}`, last = `${id}-3`, [a, b, c, d] = front(x0, z0, x1, z1, face, 0); t.data.shops ??= [];
  for (const [i, when] of [[`!${id}-1`], [`${id}-1`, `!${id}-2`], [`${id}-2`, `!${last}`]].entries()) {
    const down = 0.3 * (i + 1), from = t.data.walls.length; block(x0, z0, x1, z1, y - 0.8 - down, high + 0.8, 'house'); block(a, b, c, d, y + 1.45 - down, 1, 'window'); const [[dx, dz], u, v] = face; t.prop('p-hand', dx ? (dx > 0 ? x1 : x0) + dx * 0.13 : (u + v) / 2 + 0.2, y + 1.635 - down, dx ? (u + v) / 2 + 0.2 : (dz > 0 ? z1 : z0) + dz * 0.13, dx ? (dx > 0 ? 90 : 270) : dz > 0 ? 0 : 180); t.data.props.at(-1).when = when;
    for (const w of t.data.walls.slice(from)) w.when = when; t.data.shops.push({ id, at: [(a + c) / 2, y + 1.55 - down, (b + d) / 2], when });
  }
  risen(x0, z0, x1, z1, y, high, face, [last]); const [e, f, g, h] = front(x0, z0, x1, z1, face, 1.3, 0.4); sign('look-takeall', (e + g) / 2, y, (f + h) / 2, 0); t.data.signs.at(-1).when = [last];
  const left = gear.shops[id].goods; for (const [i, w] of left.entries()) { const k = (i - (left.length - 1) / 2) * 0.8; item(`${id}-${w.item}`, w.item, (e + g) / 2 + (g - e > h - f ? k : 0), y, (f + h) / 2 + (g - e > h - f ? 0 : k), { ...(w.count && { count: w.count }), when: [last, `!sold-${id}-${w.item}`] }); }
};
/** Washing on a line along x, from `x` on. A part's own x runs the other way round. */
const linen = (what, x, y, z) => t.prop('p-' + what, x + 2.2, y, z);
/** A lit window with people behind it, by the name of what they say. */
const lit = (id, x, y, z) => (t.data.windows ??= []).push({ id, at: [x, y, z] });

// ───── The pillar, which all of it hangs on: only its outside.
wall(-35.3, 35.3, 35.3, 35.3, 20, 76, SHAFT); if (BEAM) { wall(-35.3, 35.3, 35.3, 35.3, 96, 16, { ...SHAFT, gaps: [[23.3, 26.3, 4]] }); wall(-35.3, 35.3, 35.3, 35.3, 112, 14, { ...SHAFT, gaps: [[58.5, 61.3, 3.4]] }); } else wall(-35.3, 35.3, 35.3, 35.3, 96, 30, { ...SHAFT, gaps: [[23.3, 26.3, 4]] }); wall(-35.3, -35.3, 35.3, -35.3, 32, 94, SHAFT); wall(-35.3, -35.3, -35.3, 35.3, 20, 61.6, SHAFT); wall(-35.3, -35.3, -35.3, 35.3, 81.6, 44.4, { ...SHAFT, gaps: [[30.5, 40.1, 5.8]] }); wall(35.3, -35.3, 35.3, 35.3, 30, 96, SHAFT);

// ───── 1. The gatehouse: through the wall of the pillar with two bends, and out into the mist.
pad(-3, 20.75, 3, 26, 96, 'tiles', ROAD); pad(-12, 23, -3, 26, 96, 'tiles', ROAD); pad(-12, 26, -9, 35.6, 96, 'tiles', ROAD);
const INSIDE = { look: 'shaft' }; wall(3, 21.2, 3, 26, 96, 4, INSIDE); wall(-9, 26, 3, 26, 96, 4, INSIDE); wall(-12, 23, -3, 23, 96, 4, INSIDE); wall(-3, 21.2, -3, 23, 96, 4, INSIDE); wall(-12, 23, -12, 35, 96, 4, INSIDE); wall(-9, 26, -9, 35, 96, 4, INSIDE); pad(-12.4, 21.2, 3.4, 26.4, 100.2, 'roof'); pad(-12.4, 26.4, -8.6, 35, 100.2, 'roof');
road(-20, 35.6, 2, 50, 96); low(-20, 50, 2, 50, 96); t.rail(1.8, 35.6, 1.8, 38, 96, 96); t.rest('gatehouse', -14, 96, 45, 200, [-15.6, 96, 45.2, 160]);
block(-4.6, 37, -3.4, 38, 96, 1.2, 'counter'); sign('board-daily', -4, 96, 39, 0);
// The long stairs go on: up to a skylight that is locked.
steps(2, 44, 18, 50, 96, 104, 'e'); road(18, 44, 26, 50, 104); rail(2, 50, 18, 50, 96, 104, 'low'); low(18, 50, 26, 50, 104); low(26, 44, 26, 50, 104); row(2, 38, 26, 44, 96, 14, 'a', [[2, 6.4, 0, -3.2], [6.7, 11, 0, 0.2], [11.3, 16.2, 0, -1.7], ...(BEAM ? [] : [[16.5, 26, 0, 0.9]])]); { /* It stands right before the door the house would have there. */ const x = BEAM ? 22.8 : 18; t.prop('p-skydoor', x + 1.5, 104, 44.1); if (BEAM) t.data.props.at(-1).when = [0, 1, 2]; block(x, 44.1, x + 3, 45, 104, 3.4, 'unseen'); }
// Whoever comes up here first finds it barred and is told so; once the scale stands level it says something else, and beside the door, so that one button never means two things.
sign('look-topdoor', BEAM ? 24.3 : 19.5, 104, 45.7, 180); if (BEAM) { t.data.signs.at(-1).when = [0, 1, 2]; sign('look-topdoor-open', 25.6, 104, 45.2, 180); t.data.signs.at(-1).when = [3]; }
if (BEAM) {
  // The locked skylight: from the third step of the scale on its door stands open to who tries it. Inside a bare room and a ladder up into the pillar.
  t.data.walls.at(-1).when = [0, 1, 2]; t.door('attic', 23, 43.6, 25.6, 43.6, 104, 3.2, null, { when: [3] }); t.data.walls.at(-1).when = [3];
  block(16.5, 38, 27.4, 44, 95.2, 8.1, 'house'); block(16.5, 38, 21.8, 44, 103.3, 7.6, 'house'); pad(21.8, 36.3, 27.4, 44, 104, 'planks', { thick: 0.6 });
  wall(22, 36.2, 22, 44, 104, 13.6, { look: 'house', t: 0.5 }); wall(27.2, 36.2, 27.2, 44, 104, 13.6, { look: 'house', t: 0.5 }); wall(21.8, 43.6, 27.4, 43.6, 104, 13.6, { look: 'house', t: 0.8, gaps: [[1.2, 3.8, 3.2]] });
  wall(21.8, 36.15, 27.4, 36.15, 103.4, 7.95, { look: 'house', t: 0.5 }); pad(21.6, 35.7, 27.6, 44.2, 117.8, 'roof', { thick: 0.4 }); t.ladder('skylight', [24.6, 104, 36.85], [24.6, 112, 35.2], 180, { to: 'beam', when: [3] });
}
// The first shop: one small window, breast-high.
shop('a', -20, 35.6, -16.4, 41, 96, 6, [[1, 0], 37.6, 39.4]);

// ───── 2. The street of sunk thresholds. Whoever has saved more hangs lower; an empty one has gone up, its steps hang under its door.
road(-26, 44, -20, 50, 96); steps(-34, 44, -26, 50, 92, 96, 'e'); road(-50, 44, -34, 50, 92); low(-26, 50, -20, 50, 96); rail(-34, 50, -26, 50, 92, 96, 'low'); low(-50, 50, -34, 50, 92); low(-50, 38, -50, 50, 92);
row(-26, 40, -20, 44, 96, 5, 'b', [[-25.7, -20, 0.35, 0.8]]); row(-34, 40, -26, 44, 94, 6, 'c', [[-34, -30.3, 0, 1.5], [-30, -26, 0, -0.3]]);
// Nine steps down to a door.
steps(-39, 42, -36, 44, 90.5, 92, 'n'); road(-39, 40.8, -36, 42, 90.5); house(-39, 40, -36, 40.8, 90.5, 6, 'd'); house(-36, 40, -34, 44, 92, 6); house(-44, 40, -39, 44, 92, 5.3); sign('look-lowstep', -37.5, 92, 45, 180);
road(-50, -2, -44, 44, 92);
risen(-44, 32.3, -40.4, 37.8, 92, 6.9, [[-1, 0], 34.2, 35.8], ['!end-given']);
house(-44, 38, -40.4, 40, 92, 7.4); row(-44, 24, -40.4, 32, 91.4, 6, 'e', [[24, 27.8, 0, 1.3], [28.1, 32, 0, -0.5]]); row(-44, 12, -40.4, 24, 92, 5, 'f', [[12, 15.7, 0.4, 0.4], [15.95, 20.4, 0, 1.9], [20.65, 23.7, 0.5, -0.5]]); sign('look-doorscale', -45, 92, 26, 90); block(-44.4, 26.6, -44, 27.4, 92, 1.1, 'counter');
risen(-44, 6, -40.4, 11.7, 92, 4.6, [[-1, 0], 8.2, 9.8], ['!end-given']); given([[[-44, 32.3, -40.4, 37.8], 6], [[-44, 6, -40.4, 11.7], 3.7]], [36.15, 30.05, 25.9, 9.99]); row(-44, 2, -40.4, 6, 92, 5, undefined, [[2, 5.7, 0.3, 1.2]]);
// The window over the plain, in a bay that stands out over the edge.
low(-50, 20, -50, 38, 92); road(-54, 12, -50, 20, 92); wall(-54, 12, -54, 20, 92, 3.6, { ...HOUSE, gaps: [[2.5, 5.5]] }); low(-54, 14.5, -54, 17.5, 92); t.data.walls.at(-1).when = [0, 1]; wall(-54, 12, -50, 12, 92, 3.6, HOUSE); wall(-54, 20, -50, 20, 92, 3.6, HOUSE); pad(-54.4, 11.6, -50, 20.4, 95.6, 'roof');
sign('look-window', -53, 92, 18.8, 270); low(-50, -2, -50, 12, 92); item('crumbs-1', 'crumb', -53, 92, 13.2, { count: 6 });

// ───── 3. Under the houses. The street has fallen away; what holds the houses comes down past one, and overhead people live.
road(-44, -2, -35.6, 2, 92); wall(-40.4, 2, -35.6, 2, 92, 4, HOUSE); steps(-40, -10, -35.6, -2, 88, 92, 'n'); boards(-44, -18, -35.6, -10, 88, 0.5);
house(-50, -17.6, -40.4, -2, 92, 5, 'a'); pad(-40.4, -18, -35.6, -11, 92, 'house', { thick: 0.8 }); rail(-40.2, -10, -40.2, -2, 88, 92, 'low'); low(-44, -10, -40.2, -10, 88); low(-44, -18, -44, -10, 88);
for (const [x, z] of [[-42.6, -11.4], [-37.6, -12.6], [-42.6, -15.6]]) block(x, z, x + 0.12, z + 0.12, 88, 3.2, 'rope');
foe('under-1', 'underfloor', -39.6, 88, -12.4, 0); foe('under-2', 'underfloor', -41.6, 88, -15.4, 0); item('lined-body', 'lined-body', -43.2, 88, -11); t.data.airs.push({ air: 'air-under', at: [-40, 89, -14], r: 9 });

// ───── 4. The yard with the washing. Four storeys of windows round a well; sheets from the top to the bottom; one patch of sky.
boards(-50, -22, -35.6, -18, 88); steps(-50, -36, -47, -22, 81, 88, 'n'); boards(-50, -40, -47, -36, 81); steps(-47, -40, -37, -37, 74, 81, 'w'); boards(-50, -40, -35.6, -22, 74, 0.6);
wall(-50.4, -40.4, -50.4, -17.6, 73, 26, HOUSE); wall(-50.4, -40.4, -35.6, -40.4, 73, 26, { ...HOUSE, gaps: [[11.4, 14.4, 5]] }); wall(-50.4, -17.6, -44, -17.6, 87.2, 4, HOUSE); wall(-50, -21.6, -35.6, -21.6, 73, 14.2, HOUSE); wall(-35.3, -40.4, -35.3, -35.5, 73, 26, { ...HOUSE, t: 0.6 });
low(-47, -22, -35.6, -22, 88); rail(-47, -36, -47, -22, 81, 88, 'low'); low(-47, -36.6, -47, -36, 81); rail(-47, -36.8, -37, -36.8, 81, 74, 'low');
for (const [z, y] of [[-26.2, 78] /* so far from the basket, or it hangs between him who rides and the eye */, [-28.6, 77], [-32.2, 76.6]]) { block(-46, z - 0.03, -36.4, z + 0.03, y + 9, 0.06, 'rope'); for (const x of [-44.6, -41.6, -38.6]) { const up = ((x * 10 + z * 7) % 3 + 3) % 3 * 0.12; block(x, z - 0.04, x + 2.2, z + 0.04, y + up, 8.8 - up, 'unseen'); linen('sheet', x, y + up, z); } }
// Their own lines, low, as far apart as one can stand between: `patrol` is the line from end to end.
for (const [n, z, x] of [[1, -28.6, -41.4], [2, -32.2, -43], [3, -25, -39.4]]) { block(-46, z + 0.05, -36.4, z + 0.09, 76.4, 0.04, 'rope'); foe(`hung-${n}`, 'hungout', x, 74, z, 0, { patrol: [[-45.4, 74, z], [-37, 74, z]] }); } item('smoothing-iron', 'smoothing-iron', -46, 74, -23.6); item('rivet-1', 'rivet', -49, 74, -24); t.data.airs.push({ air: 'air-well', at: [-43, 80, -30], r: 13 });
// The basket on the washing line: up to the roofs, and over them back to the first lamp.
t.lift('basket', [-37.4, 74, -24], [-37.4, 96, -24], 0, { first: 'low' }); boards(-39, -26, -35.6, 40, 96); boards(-35.6, 35.6, -20, 40, 96); low(-39, -26, -39, 40, 96); low(-39, -26, -35.6, -26, 96); low(-39, 40, -26, 40, 96);

// ───── 5. The craftsmen, on the south side: the grinder a few steps down, the empty shoemaker's.
boards(-39, -44, -36, -40, 74, 0.8); road(-42, -50, -20, -44, 74); steps(-20, -50, -12, -44, 68, 74, 'w'); road(-12, -50, 20, -44, 68); low(-42, -50, -20, -50, 74); low(-42, -50, -42, -44, 74); rail(-20, -50, -12, -50, 74, 68, 'low'); low(-12, -50, 20, -50, 68); low(20, -50, 20, -44, 68);
wall(-42, -44, -39, -44, 74, 5, HOUSE); wall(-39.4, -43.6, -39.4, -40.4, 74, 5, HOUSE); row(-36, -44, -28, -40, 74, 6, 'b', [[-36, -32.3, 0, 1.6], [-32, -28.2, 0.4, -0.4]]); steps(-26, -44, -23, -42, 72.5, 74, 's'); road(-26, -42, -23, -38, 72.5); house(-28, -44, -26, -40, 74, 6); house(-26, -38, -23, -37.2, 72.5, 7, 'd'); wall(-26.4, -40, -26.4, -37.2, 71.7, 7.8, HOUSE); wall(-22.6, -40, -22.6, -37.2, 71.7, 7.8, HOUSE); row(-23, -44, -12, -40, 74, 6, 'c', [[-23, -19.4, 0, 1.1], [-19.1, -15.6, 0, -0.8], [-15.3, -12, 0, 0.5]], 7); house(-12, -44, -4, -40, 68, 7, 'e');
// The shoemaker's: open, dark, swept.
boards(-4, -44, 4, -36, 68); wall(-4, -44, -4, -36, 68, 4, HOUSE); wall(4, -44, 4, -36, 68, 4, HOUSE); wall(-4, -36, 4, -36, 68, 4, HOUSE); wall(-4, -44, 4, -44, 68, 4, { ...HOUSE, gaps: [[2.6, 5.4, 2.8]] }); pad(-4.4, -44.4, 4.4, -35.6, 72, 'roof'); block(-3, -37.4, 3, -36.4, 68, 1.4, 'unseen'); t.prop('p-lasts', 0, 68, -36.92, 180); sign('look-lasts', 0, 68, -38.2, 180); item('neighbours', 'neighbours', 3, 68, -42.8);
shop('b', 4, -44, 15, -40, 68, 6, [[0, -1], 9, 10.8]); sign('look-rings', -8, 68, -47.2, 180); block(-9.4, -49.9, -6.6, -47.9, 68, 0.82, 'unseen'); t.prop('p-ringtable', -8, 68, -48.9); block(-30.6, -49.8, -27.4, -48.8, 74, 0.9, 'unseen'); t.prop('p-grindstone', -29, 74, -49.3); /* the grinder's, by the steps down to him */
// The lane on the south side. The first weigher is seen from the far end of it, before he has seen anybody.
boards(15, -44, 19, -36, 68); steps(19, -40, 31, -36, 62, 68, 'w'); boards(31, -44, 38, -35.6, 62); wall(35.6, -35.2, 38, -35.2, 62, 4, HOUSE); wall(15, -36, 31, -36, 62, 11, HOUSE); wall(15, -44, 15, -40, 68, 5, HOUSE); wall(15, -40, 15, -36, 68, 5, HOUSE); wall(19, -44, 19, -40, 62, 11, HOUSE); wall(19, -40, 31, -40, 62, 11, HOUSE); wall(31, -44, 31, -40, 62, 5, HOUSE); wall(31, -44, 38, -44, 62, 5, { ...HOUSE, gaps: [[1.4, 5.4, 4]] });
foe('weigh-1', 'weigher', 34.5, 62, -39.4, 0, { patrol: [[33.4, 62, -38.2], [36.4, 62, -41.6]] });

// A second row of houses hangs farther out, and between them there is a yard. Here all three are together for the first time: he who weighs walks along
// the far side, two hang on their lines across the middle, and there is no way round the boards.
boards(32, -50, 37, -44, 62, 0.5); steps(32, -58, 37, -50, 58, 62, 'n'); wall(31.6, -58, 31.6, -44.4, 58, 9, HOUSE); wall(37.4, -58, 37.4, -44.4, 58, 9, HOUSE);
boards(18, -78, 40, -58, 58, 0.5); house(18, -57.9, 31.2, -51, 58, 7, 'e', 0.5); for (const [q, r, w, h] of [[-78, -71.5, 14, 8.7], [-71.25, -64.4, 14.6, 6.8], [-64.15, -58, 14, 9.2]]) house(w, q, 18, r, 58, h, '', 0.5); wall(18, -78.4, 28, -78.4, 57.5, 5.5, HOUSE); low(28, -78, 40, -78, 58); low(40, -78, 40, -76, 58);
for (const [n, z, x, a, b] of [[4, -63, 34, 26, 39], [5, -67, 24, 19, 33]]) { block(18.4, z + 0.05, 39.8, z + 0.09, 60.4, 0.04, 'rope'); foe(`hung-${n}`, 'hungout', x, 58, z, 0, { patrol: [[a, 58, z], [b, 58, z]] }); }
for (const [x, z] of [[19.4, -63], [22, -63], [35, -67], [37.4, -67]]) { block(x, z - 0.04, x + 2.2, z + 0.04, 58.3, 2.1, 'unseen'); linen('sheet-short', x, 58.3, z); }
// He walks as far as the corner round which the way goes on: from where one comes in it cannot be seen.
foe('weigh-4', 'weigher', 24, 58, -73.4, 90, { patrol: [[23, 58, -73.4], [42.5, 58, -73.4]] }); foe('under-3', 'underfloor', 30.6, 58, -65, 0); foe('under-4', 'underfloor', 21, 58, -70, 0); item('crumbs-5', 'crumb', 19.6, 58, -76.6, { count: 8 });
boards(40, -76, 48, -70, 58, 0.5); steps(43, -70, 48, -58, 58, 62, 'n'); boards(43, -58, 48, -50, 62, 0.5); low(40, -76, 48, -76, 58); low(48, -76, 48, -70, 58); wall(48.4, -70, 48.4, -50.4, 57.5, 10, HOUSE);
// Over the lane between the two rows somebody has washing out, small things, high enough to walk under.
for (const [z, y, all] of [[-54.2, 66, [[44.3, 0.45], [45.7, 0.34]]], [-64.6, 64.3, [[43.9, 0.36], [46.2, 0.47]]]]) { block(42.7, z - 0.02, 48.2, z + 0.02, y, 0.04, 'rope'); for (const [x, k] of all) t.prop('p-sheet-short', x + 2.2 * k, y - 2.1 * k, z, 0, [k, k, 1]); }
house(40.2, -69.9, 43, -58, 58, 9, 'b', 0.5); house(38, -58, 43, -50.4, 58, 9, '', 0.5); foe('under-5', 'underfloor', 45, 58, -72.4, 0); t.data.airs.push({ air: 'air-well', at: [29, 60, -68], r: 12 });

// ───── 6. The windy corner. No mist here: one looks down on the low pan and sees how it sinks.
road(38, -50, 50, -36, 62); low(38, -50, 50, -50, 62, { gaps: [[5.4, 9.6]] }); low(50, -50, 50, -45, 62); rail(50, -45, 50, -38, 62, 62); low(50, -38, 50, -36, 62); wall(38, -50, 38, -35.9, 62, 4, { ...HOUSE, gaps: [[8, 9.9, 2.9]] }); t.door('lane', 38, -41.95, 38, -40.15, 62, 2.85, [39.4, 62, -41]); shop('c', 38, -36, 44, -32, 62, 7, [[0, -1], 40.2, 42]);
t.rest('corner', 41.4, 62, -47, 60, [39.8, 62, -46.8, 50]); sign('board-hems', 46.6, 62, -49, 180); t.data.airs.push({ air: 'air-turn', at: [44, 63, -43], r: 9 }, { air: 'air-turn', at: [43, 57, -12], r: 13 }); item('hem-notes', 'hem-notes', 39, 62, -42.6);

// ───── 7. The bell. Under it the floor is polished by feet; two weighers wait there.
steps(44, -36, 50, -24, 56, 62, 's'); road(36, -24, 50, 0, 56); rail(50, -36, 50, -24, 62, 56, 'low'); house(38, -32, 44, -24, 58, 8, 'a', 3);
low(50, -24, 50, -12, 56); wall(50, -12, 50, -4, 56, 5, HOUSE); block(50.1, -11, 50.6, -5, 56, 4, 'door'); sign('look-landgate', 48.6, 56, -8, 90);
// Once the scale stands level the low pan lies before it: the third berth (berth.mjs).
block(49.3, -11, 49.6, -5, 56, 4, 'unseen'); t.prop('p-landgate', 49.59, 56, -8, 270); for (const q of [...t.data.walls.slice(-3), t.data.signs.at(-1), t.data.props.at(-1)]) q.when = [0, 1, 2]; { const n = t.data.walls.length; wall(50, -12, 50, -4, 56, 5, { ...HOUSE, gaps: [[2.5, 5.5, 3.4]] }); for (const q of t.data.walls.slice(n)) q.when = [3]; }
pad(50, -9.5, 50.8, -6.5, 56, 'planks', { thick: 1 }); t.data.floors.at(-1).when = [3]; berth(t, ...GATE, 'w', [3]); low(50, -4, 50, 0, 56); wall(36, -24, 38, -24, 56, 5, HOUSE); for (const [q, r, h] of [[-24, -16.4, 7.7], [-16.4, -7.2, 5.8], [-7.2, 2, 7.2]]) wall(36, q, 36, r, 56, h, HOUSE);
for (const [x, z] of [[39, -15], [39, -10]]) block(x - 0.3, z - 0.3, x + 0.3, z + 0.3, 56, 5, 'unseen'); t.prop('p-bellframe', 39, 56, -12.5); block(38.7, -15.3, 39.3, -9.7, 61, 0.5, 'unseen'); block(38.2, -13.4, 39.8, -11.6, 58.4, 2, 'unseen'); sign('board-bell', 40.8, 56, -16.6, 270); block(36.5, -4.5, 39.5, -2.5, 56, 3, 'unseen'); t.prop('p-hornstand', 38, 56, -3.5, 90); sign('look-horn', 40.7, 56, -3.5, 270);
foe('weigh-2', 'weigher', 42, 56, -8, 180, { patrol: [[42, 56, -8], [42, 56, -18]] }); foe('weigh-3', 'weigher', 46, 56, -14, 180, { patrol: [[46, 56, -14], [46, 56, -4]] }); item('hand-scale', 'hand-scale', 37.2, 56, -21); item('crumbs-4', 'crumb', 48.8, 56, -2, { count: 6 });
// The house of the rope, for one day.
road(36, 0, 44, 8, 56); wall(36, 2, 36, 8, 56, 7, HOUSE); wall(36, 8, 44, 8, 56, 7, HOUSE); wall(44, 1, 44, 8, 51, 5.6, HOUSE); wall(44, 1, 44, 8, 56.6, 6.4, { ...HOUSE, gaps: [[1.1, 3.4, 4.6]] }); /* where the cable comes in */ wall(36, 1, 44, 1, 56, 7, { ...HOUSE, gaps: [[4, 7, 3]] }); pad(35.6, 0.6, 44.4, 8.4, 63, 'roof'); sign('look-cable', 40, 56, 5, 0);
// The rope hangs behind where one lands (chain.mjs, cable), and the straw that they still lay there lies under both.
for (const y of [55, 59]) t.prop('p-rope-taut', 40, y, 6.5); block(39.88, 6.38, 40.12, 6.62, 56, 3, 'unseen');
for (const [x, z, yaw] of [[39, 4.1, 3], [40.9, 4.2, -5], [39.1, 4.95, -4], [41, 5, 2], [38.95, 5.8, 6], [40.9, 5.75, -2], [39.05, 6.6, -3], [40.95, 6.55, 5]]) t.prop('p-strawmat', x, 56.01, z, yaw);

// ───── 8. Down to the slide. A scale as large as a house stands before it, and one has to stand on it.
steps(44, 0, 50, 24, 44, 56, 's'); rail(50, 0, 50, 24, 56, 44, 'low'); rail(44, 8, 44, 24, 52, 44, 'low'); road(36, 24, 50, 48, 44); low(50, 24, 50, 48, 44); low(36, 24, 44, 24, 44); wall(36, 24, 36, 44, 44, 6, HOUSE); wall(36, 48, 50, 48, 44, 6, HOUSE);
/* The floor lies a hair under the pan that is seen: it rings like iron. */ pad(40.05, 32.05, 45.95, 37.95, 44.1, 'pan', { thick: 0.08 }); t.prop('p-greatscale', 43, 44, 35); for (const z of [30.6, 38.8]) block(42.7, z, 43.3, z + 0.6, 44, 7, 'unseen'); block(42.6, 30.6, 43.4, 39.4, 51, 0.7, 'unseen'); for (const x of [40.1, 45.8]) for (const z of [32.1, 37.8]) block(x, z, x + 0.16, z + 0.16, 44.12, 0.9, 'unseen'); for (const [x, y, z, yaw] of [[45, 0, 37.2, 0], [45.6, 0, 37.1, 0], [45, 0, 36.7, 0], [45.55, 0, 36.6, 8], [45.3, 0.45, 37.1, 90], [45.25, 0.45, 36.6, 90]]) t.prop('p-burden', x, 44.12 + y, z, yaw); block(44.7, 36.4, 45.8, 37.4, 44.12, 0.9, 'unseen'); block(40, 34.8, 46, 35.2, 49.5, 0.3, 'unseen'); sign('board-chute', 37.2, 44, 42, 270);
foe('lead-1', 'leadback', 47.6, 44, 42, 180, { patrol: [[47.6, 44, 42], [47.6, 44, 27]] });
road(26, 44, 36, 54, 44); wall(26, 44, 26, 54, 44, 5, HOUSE); wall(26, 44, 36, 44, 44, 5, HOUSE); wall(26, 54, 36, 54, 44, 5, HOUSE); pad(25.6, 43.6, 36.4, 54.4, 49, 'roof'); wall(36, 44, 36, 48, 44, 5, { ...HOUSE, gaps: [[0.4, 3.6, 3.4]] }); wall(36, 48, 36, 50, 44, 5, HOUSE);
slope(36, 50, 78, 54, 11.2, 44, 'w', 'slide', { thick: 0.8 });
const N = 6; for (let i = 0; i < N; i++) { const a = 36 + 42 * i / N, b = 36 + 42 * (i + 1) / N, y = 44 - 32.8 * (i + 1) / N; for (const z of [49.8, 54.2]) wall(a, z, b === 78 ? 77.4 : b, z, y - 0.6, 9.2, { ...ROCK, t: 0.4 }); }
slope(36, 49.4, 77.4, 54.6, 14.9, 47.2, 'w', 'roof');
// Over its mouth the wall of the room comes down as far as its roof: a hole one can go into, and not a dark board leaning there. The lead goes from the great scale into it, and some of it was dropped.
wall(36, 50, 36, 54, 47.2, 1.8, HOUSE);
for (const [x, z, q] of [[41.2, 41.6, 1], [39.3, 44.2, 0], [37.2, 46.9, 1], [34.4, 47.3, 0], [33.2, 49.4, 1], [34.7, 51.3, 0], [35.3, 53.1, 0]]) block(x - (q ? 0.2 : 0.38), z - (q ? 0.38 : 0.2), x + (q ? 0.2 : 0.38), z + (q ? 0.38 : 0.2), 44, 0.262, 'pan');
t.data.ways = [{ to: 'chain', at: [40, 92, 3.4], when: [2, 3] }]; // The rope comes down from the broken link: it is written down there. Said high up on it, so that at the third step the berth beside its foot is the nearer one.
t.data.seams = [{ to: 'pillar', a: [-3, 21], b: [3, 21], y0: 96, y1: 100, near: 14 }, { to: 'foundry', a: [77.6, 50], b: [77.6, 54], y0: 11.2, y1: 14.6, one: true }, { to: 'high', a: [-54, 14.5], b: [-54, 17.5], y0: 92, y1: 95.4, near: 24, when: [2, 3] }, ...(BEAM ? [{ to: 'beam', a: [23.2, 34.6], b: [26, 34.6], y0: 112, y1: 115.3, when: [3] }] : [])];

// ───── Behind the lit windows. The last one speaks only once the great one in the low pan is down, and is the first on the way back into the street.
lit('lighter', -23, 97.6, 43.8); lit('steps', -41.5, 93.6, 43.8); lit('coat', -43.8, 93.4, 28); lit('same', -43.8, 93.6, 16); lit('sum', -32, 75.6, -44.2); lit('paint', -8, 69.6, -44.2); lit('horn', 41, 59.6, -23.8);
item('slip-street', 'slip-street', -17.4, 96, 49); item('crumbs-2', 'crumb', -48.8, 92, -0.6, { count: 6 }); item('crumbs-3', 'crumb', -40.8, 74, -48.8, { count: 6 });

// ───── Who lives here (docs/PEOPLE.md, part twelve). She works in the shop that hangs low; the other measures the street where her cord meets its own beginning.
t.person('grinder', 'grinder', -24.5, 72.5, -38.8, 180); t.body(-24.5, 72.5, -38.8, 180, 1.6, -0.5, 1, 1.3);
t.person('pair', 'pair-street', 8, 68, -48.4, 0); /* From the Chain, once they have been pulled up: people.ts says from when. */
t.person('measurer', 'measurer-street', -22, 96, 47.4, 120); t.body(-22, 96, 47.4, 120, 0.7, -0.3, 0.3, 1.7);

// ───── One thing of its own before every door, never the same as next door. Whoever hides something has had to put something else outside; before the
// new painted doors nothing stands any more, and it is swept. Where a scale or a table stands already, that is it.
{
  /** `w`, `d`: half its width and half its depth as it stands; without them it is only lain on. `lean`: against the wall. */
  const own = (what, x, y, z, yaw, w, d, high) => { t.prop('p-' + what, x, y, z, yaw); if (w) block(x - w, z - d, x + w, z + d, y, high, 'unseen'); };
  own('clock', 1.45, 96, 41.6, 270, 0.32, 0.32, 2); own('mat', 19.35, 104, 44.75, 2);
  // She sweeps all day (home-b): the mat, and nothing else, not a crumb.
  own('mat', -21.7, 96, 44.6, 1); own('mirror', -34.7, 92, 44.5, 4, 0.36, 0.26, 1.7);
  // The old leaf no longer went into the frame, since the sill sank.
  own('leaf', -42.7, 92, 44.16, 0, 0.55, 0.12, 2.2); own('chair', -44.7, 92, 40.7, 250, 0.42, 0.42, 1); own('mat', -45.4, 92, 30.05, 90);
  // The floor in there is up: the wardrobe has had to go out for so long.
  own('wardrobe', -44.4, 92, 23.35, 270, 0.32, 0.56, 2.1);
  // Where the gallery ends nobody passes: here one can sleep outside without being asked for anything, and somebody does.
  own('strawmat', -38.2, 96, -23.6, 90); own('chair', -36.2, 96, -25.2, 300, 0.42, 0.42, 1); own('mirror', -35.85, 96, -9.4, 270, 0.26, 0.36, 1.7); own('mat', -36.5, 96, -9.4, 90);
  // The chair she rocks him in stands inside (home-f); outside stands the one for whoever used to sit beside it.
  own('chair', -44.6, 92, 19.1, 290, 0.42, 0.42, 1); own('clock', -44.05, 92, 12.75, 270, 0.32, 0.32, 2);
  own('leaf', -44.04, 92, 5.2, 90, 0.12, 0.55, 2.2); own('leaf', -44.3, 92, 5.0, 94, 0.12, 0.55, 2.2);
  own('chair', -35.5, 74, -44.7, 170, 0.42, 0.42, 1); own('chair', -32.9, 74, -44.7, 196, 0.42, 0.42, 1); own('wardrobe', -28.75, 74, -44.42, 180, 0.56, 0.32, 2.1); own('mirror', -22.65, 74, -44.5, 184, 0.36, 0.26, 1.7);
  // Behind the shop: the clock that was put out first. Under the floors: a chair nobody above knows of. In the room beside the great scale: the little ones from the doors that were painted anew, hung in a row, with room for more.
  own('clock', -20.45, 96, 36.1, 90, 0.32, 0.32, 2); t.item('crumbs-7', 'crumb', -21.5, 96, 36.3, { count: 2 });
  own('chair', -36.3, 88, -20.9, 320, 0.42, 0.42, 1); t.item('crumbs-8', 'crumb', -37.6, 88, -21.2, { count: 3 });
  for (const z of [45.4, 46.3, 47.2, 48.1, 49, 51.7]) own('housescale', 26.42, 45.8, z, 90); t.item('crumbs-9', 'crumb', 27.2, 44, 50, { count: 4 });
  own('clock', -11.5, 68, -44.45, 180, 0.32, 0.32, 2); own('chair', 43.7, 62, -54.4, 80, 0.42, 0.42, 1); own('mat', 39.5, 62, -49.7, 0); own('clock', 41.4, 56, -23.5, 0, 0.32, 0.32, 2);
}

// ───── What one is to see.
sight([49.4, 63.7, -42], [215, -75, 0], 'all of the low pan, from the windy corner');
sight([-53.6, 93.7, 16], [-150, 4, -40], 'the plain with the furniture, from the window'); t.data.sights.at(-1).when = [0, 1];
sight([-47, 93.7, 42], [-47, 93, 0], 'along the street of sunk thresholds');
sight([-37.4, 75.6, -26], [-41, 95, -31], 'the patch of sky over the yard');

// What the flask can become (docs/GUIDE.md, part eight): of either thing one in every area. An end of rope, and salt where somebody sat.
t.item('flask-more', 'flask-more', 24.6, 104, 49); t.item('flask-better', 'flask-better', -37.5, 90.5, 41.4);

t.data.joins = [{ id: 'street-berth', to: 'low', at: 'low-berth-3', ...line(...GATE), when: [3] }]; t.data.seams.push({ to: 'low', ...line(...GATE), y1: line(...GATE).y0 + 3.4, when: [3] });
t.soffits();
// Beside the little scales: here one of the weighers was at home.
item('apron-head', 'apron-head', 37.4, 56, -5.8);
export default t.data;
