// The Pillar, third area (docs/PILLAR.md). A hollow shaft, x and z -20 .. 20, from the old level ground at y 24 up to y 96. The way winds
// up its walls, five metres wide, round an open middle in which the needle hangs. Whoever built it built each storey by the nought of the
// one below: level at the foot, then one, two, three, four degrees, all to the same side, and level again only where the needle's keeper
// stands. Nothing moves; only what hangs shows it.
//
//   y 24        foot: lamp, hollow, tip of the needle. South the gate, west the way down to the plain, east a door that does not open
//   y 24 > 46   1 degree   the first noughts: north side, west side, south side
//   y 46 > 62   2 degrees  the props: a floor on the east side, north side, west side
//   y 62 > 84   3 degrees  the stairs of the callers: south, east, north
//   y 84        4 degrees  the keepers' room, west, with a window over the plain
//   y 84 > 96   south side, to the top; the plumb falls from there to the lamp
import { area } from '../build.mjs';
import { Land } from '../ground.ts';

const t = area('pillar', ['gate', 'field', 'street', 'foundry']);
t.data.sees = ['field'];
const { pad, slope, wall, low, block, foe, item, person, prop, sight, sign } = t;
const THICK = { thick: 1 }, HUNG = { thick: 0.8 }, SHAFT = { look: 'shaft', t: 1.2 }, T = (deg) => Math.tan(deg / 57.29578), T1 = T(1), T2 = T(2), T3 = T(3), T4 = T(4);

/** A piece of gallery over the rectangle: its height at x is y + tilt·x. Along the way it may rise: y0, k0 where it begins, y1, k1 where it ends. */
const flat = (x0, z0, x1, z1, y, k, look = 'ledge', more = HUNG) => t.floor([[x0, z0, y + k * x0], [x1, z0, y + k * x1], [x1, z1, y + k * x1], [x0, z1, y + k * x0]], look, more);
/** The hanging flights, whose undersides are shut at the end of this file: floors are only ever added behind the others. */
const flights = [];
/** Stairs along x from xa to xb: across they are level, so the tilt may change on them. */
const alongX = (xa, xb, z0, z1, y0, k0, y1, k1) => { const a = y0 + k0 * xa, b = y1 + k1 * xb; if (xa < xb) t.floor([[xa, z0, a], [xb, z0, b], [xb, z1, b], [xa, z1, a]], 'steps', HUNG); flights.push([[xa, z0, a], [xa, z1, a], [xb, z1, b], [xb, z0, b]]); if (xa > xb) t.floor([[xb, z0, b], [xa, z0, a], [xa, z1, a], [xb, z1, b]], 'steps', HUNG); };
/** Stairs along z from za to zb, tilted sideways like the storey they belong to. */
const alongZ = (za, zb, x0, x1, y0, y1, k) => { const f = za < zb, lo = Math.min(za, zb), hi = Math.max(za, zb), a = f ? y0 : y1, b = f ? y1 : y0; t.floor([[x0, lo, a + k * x0], [x1, lo, a + k * x1], [x1, hi, b + k * x1], [x0, hi, b + k * x0]], 'steps', HUNG); flights.push([[x0, za, y0 + k * x0], [x1, za, y0 + k * x1], [x1, zb, y1 + k * x1], [x0, zb, y1 + k * x0]]); };
/** The parapet along the open side. */
const edge = (xa, za, xb, zb, ya, yb = ya) => t.rail(xa, za, xb, zb, ya, yb, 'low');

// ───── The shaft. In storeys, each with its own openings.
pad(-20.8, -20.8, 20.8, 20.8, 24, 'tiles', THICK);
wall(-20.6, -20.6, 20.6, -20.6, 24, 10, { ...SHAFT, gaps: [[23.6, 28.6, 5]] }); wall(-20.6, 20.6, 20.6, 20.6, 24, 10, SHAFT);
wall(-20.6, -20.6, -20.6, 20.6, 24, 10, { ...SHAFT, gaps: [[17.6, 23.6, 5]] }); wall(20.6, -20.6, 20.6, 20.6, 24, 10, { ...SHAFT, gaps: [[18.6, 22.6, 4]] });
for (const [a, b, c, d] of [[-20.6, -20.6, 20.6, -20.6], [-20.6, 20.6, 20.6, 20.6], [20.6, -20.6, 20.6, 20.6]]) wall(a, b, c, d, 34, 60, SHAFT);
wall(-20.6, -20.6, -20.6, 20.6, 34, 48, SHAFT); wall(-20.6, -20.6, -20.6, 20.6, 82, 12, { ...SHAFT, gaps: [[16.6, 24.6, 5.4]] });
wall(-20.6, -20.6, 20.6, -20.6, 94, 11, SHAFT); wall(-20.6, -20.6, -20.6, 20.6, 94, 11, SHAFT); wall(20.6, -20.6, 20.6, 20.6, 94, 11, SHAFT); wall(-20.6, 20.6, 20.6, 20.6, 94, 11, { ...SHAFT, gaps: [[17.6, 23.6, 7]] });
// Above the shell round it the shaft stands free: there it has its windows, and all the light comes from them.
const SLITS = [[8, 10.4, 8], [15, 17.4, 8], [23.8, 26.2, 8], [30.8, 33.2, 8]];
for (const [a, b, c, d] of [[-20.6, -20.6, 20.6, -20.6], [-20.6, -20.6, -20.6, 20.6], [20.6, -20.6, 20.6, 20.6], [-20.6, 20.6, 20.6, 20.6]]) wall(a, b, c, d, 105, 9.4, { ...SHAFT, gaps: SLITS });
// Its outside, as the plain and the weighing gate see it.
wall(-34, -34, 34, -34, 0, 23.97, { ...SHAFT, t: 2 }); wall(-34, -34, 34, -34, 23.97, 80.03, { ...SHAFT, t: 2, gaps: [[36.8, 42.2, 6.23]] }); /* under the tiles of the passage, not level with them */ wall(-34, 34, 34, 34, 0, 95.97, { ...SHAFT, t: 2 }); wall(-34, 34, 34, 34, 95.97, 8.03, { ...SHAFT, t: 2, gaps: [[21.6, 25.4, 4.6]] }); wall(34, -34, 34, 34, 0, 23.97, { ...SHAFT, t: 2 }); wall(34, -34, 34, 34, 23.97, 80.03, { ...SHAFT, t: 2, gaps: [[31.6, 36.4, 4.4]] });
wall(-34, -34, -34, 34, 26, 56.3, { ...SHAFT, t: 2, gaps: [[30, 38, 5.5]] }); wall(-34, -34, -34, 34, 82.3, 21.7, { ...SHAFT, t: 2, gaps: [[29.6, 38.4, 4.6]] }); pad(-45, -36, -33, 34, 26, 'roof', THICK);
for (const [a, b, c, d] of [[-35, -35, 35, -20.6], [-35, 20.6, 35, 35], [-35, -20.6, -20.6, 20.6], [20.6, -20.6, 35, 20.6]]) pad(a, b, c, d, 104.4, 'roof');
// The needle, and the place where it ought to end.
// It ends in a point: only from two metres up is it as thick as it looks.
block(-0.35, -0.35, 0.35, 0.35, 24.5, 89.3, 'needle'); block(-0.7, -0.7, 0.7, 0.7, 26.5, 2.5, 'unseen'); block(-1.02, -1.02, 1.02, 1.02, 29, 84.8, 'unseen');
// What they put under it, on the side to which everything leans.
// Wide at the foot, a single beam at the top. The file shows its x the other way round, so 315 is north-east.
prop('p-bracing', 0.18, 24, 0.18, 315); for (const [y, high, far, t] of [[24, 4, 9.25, 6.4], [28, 5, 6.45, 4.6], [33, 5, 4.05, 2.6]]) { const k = Math.SQRT1_2; wall(1.05 * k, 1.05 * k, far * k, far * k, y, high, { t, look: 'unseen' }); }
sign('look-hollow', -1.7, 24, 0, 270); sign('board-needle', 4.6, 24, -6.6, 180);
t.rest('foot', -4.2, 24, 2.6, 120, [-4.02, 24, 4.12, 155]);
pad(-1.55, -0.06, -0.1, 0.06, 24.03, 'cord', { thick: 0.05 }); // her cord, from the hollow to the tip: one step
person('measurer', 'measurer', 1.2, 24, -1.7, 320); t.body(1.2, 24, -1.7, 320, 0.7, -0.3, 0.3, 1.2, { door: 'left-measurer' });

// ───── From the city gate: a passage with a bend.
pad(-8, -46, 0, -37, 24, 'tiles', THICK); pad(0, -43.5, 8, -37, 24, 'tiles', THICK); pad(3, -37, 8, -20.8, 24, 'tiles', THICK);
wall(-8, -46, -8, -37, 24, 6); wall(-8, -37, 3, -37, 24, 6); wall(0, -46, 0, -43.5, 24, 6); wall(0, -43.5, 8, -43.5, 24, 6); wall(8, -43.5, 8, -21, 24, 6); wall(3, -37, 3, -21, 24, 6);
pad(-8.4, -46, 0.4, -36.6, 30.4, 'roof'); pad(0.4, -43.9, 8.4, -36.6, 30.4, 'roof'); pad(2.6, -36.6, 8.4, -21, 30.4, 'roof');
t.cliff(-7.2, -46, -7.2, -35, 16, 24); t.cliff(7.2, -43.5, 7.2, -35, 16, 24); t.cliff(0, -42.7, 7.2, -42.7, 16, 24);
t.data.seams = [{ to: 'gate', a: [-8, -46], b: [0, -46], y0: 24, y1: 30 }, { to: 'field', a: [-46, -2], b: [-46, 2], y0: 0, y1: 4.4 }];

// ───── The east door. Lead goes through it, and nobody on foot.
t.door('eastdoor', 20.6, -2, 20.6, 2, 24, 4, [24, 24, 0], { to: 'foundry' }); sign('board-east', 19, 24, 3.4, 270);

// A window lets the day in, or the way down would be a black hole in a black wall: one sees it from the lamp.
wall(-33.4, -4.2, -28.1, -2.85, 25.7, 6.2); wall(-33.4, 4.2, -28.1, 2.85, 25.7, 6.2);
// ───── Down to the west gate: two long flights behind the wall. The wind comes up here, and chairs have come in with it.
// One stands in the middle of the opening: from the lamp it is what tells this bright hole from the other, by which one came in.
pad(-28, -3, -20.8, 3, 24, 'stone', THICK); slope(-28, 3, -23, 27, 12, 24, 's', 'steps', THICK); pad(-36, 27, -23, 33, 12, 'stone', THICK); slope(-36, 3, -31, 27, 0.06, 12, 'n', 'steps', THICK); pad(-36, -3, -31, 3, 0.06, 'stone', THICK); pad(-46, -2.4, -36, 2.4, 0.06, 'stone', { thick: 0.6 });
wall(-28, -3, -21, -3, 24, 6); wall(-23, 3, -21, 3, 24, 6); wall(-28, -3, -28, 3, 16, 9.9); wall(-28, -3, -28, 3, 25.9, 4.1, { gaps: [[0.4, 5.6, 3.5]] }); wall(-30.8, 27.2, -28.2, 27.2, -1, 18); wall(-28.2, 3, -28.2, 27, 11, 19); wall(-22.8, 3, -22.8, 33, 11, 19); wall(-36, 33.2, -22.8, 33.2, 11, 6); wall(-36.2, 27, -36.2, 33, 11, 6);
wall(-36.2, 2.4, -36.2, 27, -1, 18); wall(-30.8, -3, -30.8, 27, -1, 18); wall(-36.2, -3, -30.8, -3, 0, 6); wall(-36.2, -3, -36.2, -2.4, 0, 6); wall(-45, 2.6, -36.2, 2.6, 0, 4.4); wall(-45, -2.6, -36.2, -2.6, 0, 4.4);
pad(-28.4, -3.2, -21, 3.2, 30, 'roof'); pad(-28.4, 3.2, -22.6, 27, 30, 'roof'); pad(-36.4, 27, -22.6, 33.4, 17, 'roof'); pad(-36.4, 2.6, -30.6, 27, 17, 'roof'); pad(-36.4, -3.2, -30.6, 2.6, 6, 'roof'); pad(-45, -2.8, -36.4, 2.8, 4.4, 'roof');
// Where a roof steps down to the next one, the step is shut.
wall(-28.2, 27, -22.8, 27, 12, 17.9, { gaps: [[0, 5.4, 4.7]] }); wall(-36.2, 2.8, -30.8, 2.8, 0, 16.9, { gaps: [[0, 5.4, 5.7]] }); wall(-36.2, -2.6, -36.2, 2.6, 0, 6.3, { gaps: [[0, 5.2, 4.3]] });
// Pushed open from either side. Whoever has gone through it finds her out on the plain.
t.door('westgate', -40, -2.4, -40, 2.4, 0.06, 4.3, undefined, { to: 'field' });
foe('lead-1', 'leadback', -33.4, 12, 30, 90, { patrol: [[-33.4, 12, 30], [-25.6, 12, 30]] });
sign('board-west', -21.8, 24, 2.2, 200); item('crumbs-1', 'crumb', -35, 0.06, -2, { count: 4 });
for (const [x, z, y, yaw] of [[-24, 31.6, 12, 30], [-20, 0, 24, 60], [-32.2, -2, 0.06, 30]]) { block(x - 0.35, z - 0.35, x + 0.35, z + 0.35, y, 0.8, 'chair'); prop('p-chair', x, y, z, yaw); }

// ───── 1 degree. The first noughts: they begin where the stairs begin, and go up with them.
alongX(10, -10, 15, 20, 24, 0, 34, T1); for (let i = 1; i < 10; i++) block(8 - i * 2, 15.1, 10 - i * 2, 19.9, 24, i - 0.7, 'ledge');
edge(8, 15, -10, 15, 25, 34 - T1 * 10); sign('look-noughts', 11.6, 24, 18.6, 180);
flat(-20, 15, -10, 20, 34, T1); edge(-10, 15, -15, 15, 34 - T1 * 10, 34 - T1 * 15);
flat(-20, 9, -15, 15, 34, T1); alongZ(9, -3, -20, -15, 34, 40, T1); flat(-20, -15, -15, -3, 40, T1); edge(-15, 15, -15, 9, 33.74); edge(-15, 9, -15, -3, 33.74, 39.74); edge(-15, -3, -15, -9, 39.74); edge(-15, -11.4, -15, -15, 39.74);
flat(-20, -20, -3, -15, 40, T1); edge(-15, -15, -3, -15, 39.74, 39.95);
alongX(-3, 9, -20, -15, 40, T1, 46, T2); edge(-3, -15, 0.6, -15, 39.95, 41.8); edge(2.8, -15, 7.1, -15, 43, 45.29); // it ends under the floor above, whose own parapet goes on over it
// One sits and looks up, before there is anybody to hear it. Then the wall with the first of the masons, seen from across the shaft.
foe('call-0', 'caller', -18.4, 34, 13, 180, { calls: ['pillar-carve-1'] });
foe('carve-1', 'recarver', -9, 41.5, -19.3, 0); foe('lead-2', 'leadback', -17.5, 40, -6, 180);
block(-19.8, -13.4, -18.6, -10.6, 39.6, 1, 'counter'); item('reports', 'needle-reports', -18, 40, -12); item('bills', 'mason-bills', -5, 40, -16);
item('rivet-1', 'rivet', -18.8, 34, 18.8);

// ───── 2 degrees. The props: a wide floor, wide enough to put one's shoulder to it.
flat(9, -20, 20, -15, 46, T2); flat(5, -15, 20, 14, 46, T2, 'wood'); flat(15, 14, 20, 20, 46, T2);
edge(9, -15, 5, -15, 46.3, 46.2); edge(5, -15, 5, 0, 46.17); edge(5, 5, 5, 14, 46.17); edge(5, 14, 15, 14, 46.17, 46.52);
for (const z of [-12, -10.2, -8.6, -6.8, -5, -3.2, 7, 8.8, 10.6, 12.4]) { const k = 5.2 / Math.hypot(5.2, z * 0.5); t.wall(4.8, z, 4.8 - 2.8 * k, z - z * 0.25, 46.6, 0.35, { t: 0.3, look: 'beam' }); }
for (const z of [-0.6, 1.8, 4]) t.wall(2.2, z * 0.4, 1.1, z * 0.15, 46.6, 0.35, { t: 0.3, look: 'beam' });
// Where the railing ends: whoever pushes on lands on the ring below, and so may one who jumps after him. A step leads back to the stairs.
flat(0.9, -15, 5.2, 7, 42, T1, 'ledge'); edge(0.9, -14.6, 0.9, -5, 42.02);
// Broken props have piled up on its rim, right below the gap: whoever is pushed over flies against them and not past.
wall(0.9, -5, 0.9, 7, 41.8, 3.6, { t: 0.4, look: 'beam' }); edge(0.9, 7, 5.2, 7, 42.02); block(4.6, -14.6, 5.4, 6.96, 41, 0.6, 'ledge');
item('dial', 'dial', 3.4, 42, 5.6); item('crumbs-2', 'crumb', 2, 42, -12.6, { count: 5 });
foe('lean-1', 'leaner', 16, 46, 2.4, 270); foe('lean-2', 'leaner', 11.6, 46, 9.6, 90); foe('carve-2', 'recarver', 19.3, 47.5, -9, 270);
t.data.airs = [{ air: 'props', at: [4, 46, -4], r: 8 }];
sign('look-props', 6.4, 46, -8.6, 270); sign('look-feet', 9.4, 46, -3, 270);
// Two rows of them stood here and pushed, for so long that the boards have worn under their feet. The toes point to the needle.
for (const x of [6.6, 8.2]) for (let i = 0; i < 6; i++) prop('p-feet', x + 0.16, Math.round((46.012 + T2 * (x + 0.16)) * 1000) / 1000, Math.round((-6.4 + i * 1.05) * 100) / 100, 270);
 sign('look-rail', 5.8, 46, 5.8, 270); item('orders', 'prop-orders', 18.6, 46, 12.6);
alongX(15, -1, 15, 20, 46, T2, 54, T2); edge(15, 15, -1, 15, 46.5, 54);
flat(-20, 15, -1, 20, 54, T2); edge(-1, 15, -15, 15, 53.97, 53.48); flat(-20, 10, -15, 15, 54, T2); alongZ(10, -6, -20, -15, 54, 62, T2); flat(-20, -15, -15, -6, 62, T2); edge(-15, 15, -15, 10, 53.48); edge(-15, 10, -15, -6, 53.48, 61.48); edge(-15, -6, -15, -6.6, 61.48); edge(-15, -8.8, -15, -11.2, 61.48); edge(-15, -13.4, -15, -15, 61.48);
foe('lean-3', 'leaner', -12, 54, 17.5, 90); foe('carve-3', 'recarver', -19.3, 55.5, 12.4, 90); item('crumbs-3', 'crumb', -18.8, 54, 18.8, { count: 5 }); item('rivet-2', 'rivet', -18.8, 62, -13.4);

// ───── 3 degrees. The callers, one to a storey, each looking up to the next. Unheard, one finds the others with their backs turned.
flat(-20, -20, -12, -15, 62, T2); edge(-15, -15, -12, -15, 61.48, 61.58);
alongX(-12, 2, -20, -15, 62, T2, 69, T3); edge(-12, -15, 2, -15, 61.6, 69.1); flat(2, -20, 20, -15, 69, T3); edge(2, -15, 15, -15, 69.1, 69.79);
flat(15, -15, 20, -12, 69, T3); alongZ(-12, 2, 15, 20, 69, 76, T3); flat(15, 2, 20, 20, 76, T3); edge(15, -15, 15, -12, 69.79); edge(15, -12, 15, 2, 69.79, 76.79); edge(15, 2, 15, 15, 76.79);
flat(12, 15, 15, 20, 76, T3); edge(15, 15, 12, 15, 76.79, 76.63); alongX(12, -4, 15, 20, 76, T3, 84, T4); edge(12, 15, -4, 15, 76.63, 83.72); flat(-20, 15, -4, 20, 84, T4); edge(-4, 15, -15, 15, 83.72, 82.95);
sign('board-stairs', -13.4, 62, -19, 0); sign('board-call', 4, 69, -19, 0);
foe('call-1', 'caller', 18, 69, -18, 300, { calls: ['pillar-lean-4', 'pillar-carve-4'] }); foe('teth-1', 'tethered', 9, 69, -18.6, 270);
foe('lean-4', 'leaner', 17.5, 76, 9, 0, { watch: 180 }); foe('carve-4', 'recarver', 19.3, 77.5, 5, 270);
foe('call-2', 'caller', 18.4, 76, 18.4, 200, { calls: ['pillar-lean-5', 'pillar-carve-5', 'pillar-teth-2'] });
foe('lean-5', 'leaner', -9, 84, 17.5, 270, { watch: 90 }); foe('carve-5', 'recarver', -13, 85, 19.3, 180); foe('teth-2', 'tethered', -17, 84, 17, 270, { watch: 90 });
item('crumbs-4', 'crumb', 18.8, 76, 3.4, { count: 6 }); item('rivet-3', 'rivet', -18.8, 84, 18.6);

// ───── 4 degrees. The room of those who watched. Everything in it has been set level with something put under it, but for the lamp that hangs.
flat(-20, -15, -15, 15, 84, T4); edge(-15, 15, -15, 1.4, 82.95); edge(-15, -1.4, -15, -6.4, 82.95); edge(-15, -8.6, -15, -15, 82.95); flat(-33.6, -10, -20, 10, 84, T4, 'wood');
wall(-33, -10.2, -21.2, -10.2, 80.8, 9.6); wall(-33, 10.2, -21.2, 10.2, 80.8, 9.6); pad(-33, -10.4, -21.2, 10.4, 90.4, 'roof');
block(-27.4, -1.4, -24.6, 0.6, 81.8, 1, 'table'); prop('p-slivers', -25.02, 82.62, -0.12, 35);
// The beds stand level: their high side on the floor, bricks under the two feet of the low one.
for (const x of [-23.6, -27, -30.4]) { const y = Math.round((84 + T4 * (x + 2)) * 1000) / 1000; block(x, 7, x + 2, 9.6, y, 0.8, 'bed'); for (const z of [7.15, 9.45]) prop('p-bricks', x + 0.12, Math.round((y - 0.13) * 1000) / 1000, z, 90); }
// What rolls ends at the lowest side.
prop('p-keepsakes', -31.7, Math.round((84 + T4 * -31.7) * 1000) / 1000, 6.7, 90);
 block(-32.4, -9.6, -30.4, -8.8, 81.8, 1.1, 'counter');
// The lamp over the table hangs from the roof. Nobody had to put anything under that.
block(-26.03, -0.43, -25.97, -0.37, 84.5, 5.9, 'rope'); block(-26.18, -0.58, -25.82, -0.22, 84.1, 0.45, 'lead');
sign('look-wedges', -26, 84, -2.2, 180); sign('look-corner', -31.7, 84, 6.1, 90);
item('robe-head', 'robe-head', -22.6, 84, 6.2); item('robe-body', 'robe-body', -26, 84, 6.2); item('robe-arms', 'robe-arms', -29.4, 84, 6.2); item('robe-legs', 'robe-legs', -23, 84, -8.6); item('line', 'plumb', -31.4, 84, -8); item('crumbs-5', 'crumb', -28, 84, -8.8, { count: 4 });
flat(-20, -20, -12, -15, 84, T4); edge(-15, -15, -12, -15, 82.95, 83.16);
alongX(-12, 12, -20, -15, 84, T4, 96, 0); pad(12, -20, 20, -15, 96, 'ledge', HUNG);

// ───── Two baskets on ropes, in which wedges and stone went up to those who built. Each is let down from above once, and then goes both ways;
// they come down beside the lamp. There is only that one lamp, and the plumb is still the way from the top.
for (const [n, z, y] of [['basket-low', -12.3, 62 - 15 * T2], ['basket-high', -7.5, 84 - 15 * T4]]) {
  pad(-15, z - 1.1, -12.4, z + 1.1, y, 'planks', { thick: 0.2 });
  for (const [a, b, c, d] of [[-14.8, z - 1.1, -12.4, z - 1.1], [-14.8, z + 1.1, -12.4, z + 1.1], [-12.4, z - 1.1, -12.4, z + 1.1]]) t.rail(a, b, c, d, y, y);
  t.lift(n, [-13.5, 24, z], [-13.5, Math.round(y * 1000) / 1000, z], 90, { first: 'high' });
}

// ───── The top. The needle in the middle, light from the windows, and a new nought with the dust still under it.
pad(-20, -15, 20, -1.8, 96, 'tiles', THICK); pad(-20, 1.8, 20, 20, 96, 'tiles', THICK); pad(-20, -1.8, -2.9, 1.8, 96, 'tiles', THICK); pad(1.6, -1.8, 20, 1.8, 96, 'tiles', THICK);
wall(-20, -14.7, 14, -14.7, 96, 4.4, { t: 0.6 });
for (const [a, b, c, d] of [[-20, 12, -12, 20], [12, 20, 20, 12], [-20, -7, -12, -15]]) wall(a, b, c, d, 96, 18, SHAFT);
low(-2.9, -1.8, 1.6, -1.8, 96); low(-2.9, 1.8, 1.6, 1.8, 96); low(1.6, -1.8, 1.6, 1.8, 96); low(-2.9, -1.8, -2.9, -0.9, 96); low(-2.9, 0.9, -2.9, 1.8, 96);
// The plate by the plumb hangs in the hole; the hollow it falls into is the one beside the lamp, and nothing is in between.
pad(-2.9, -0.9, -1.12, 0.9, 96, 'planks', { thick: 0.2 }); t.rail(-2.9, -0.9, -1.12, -0.9, 96, 96); t.rail(-2.9, 0.9, -1.12, 0.9, 96, 96); t.rail(-1.12, -0.9, -1.12, 0.9, 96, 96);
t.door('hatch', -2.9, -0.9, -2.9, 0.9, 96, 1.1, [-4.2, 96, 0], { key: 'rule' });
t.lift('plumb', [-1.7, 24, 0], [-1.7, 96, 0], 90, { first: 'high', alone: true, falls: [0.35, 1.15] });
foe('straightener', 'straightener', -6, 96, 9, 150, { room: 'pillar-top' });
t.room('top', 'straightener', [[-19.4, -14.4], [19.4, -14.4], [19.4, 19.4], [-19.4, 19.4]], 95, 114, [{ a: [14, -15], b: [20, -15], y0: 96, y1: 101 }], { gives: 'rule' });
sign('look-newest', 9.6, 96, 17.4, 200);
// The door to the street that winds round the pillar outside. Without that area it is a body and no door (map/make-areas.mjs): nothing opens
// it, one can only read what is heard. Its name must stay: older journeys know it.
t.door('street', -3, 20.6, 3, 20.6, 96, 5, undefined, { to: 'street' }); sign('look-stairs', 0, 96, 19.2, 180);
pad(-4, 20, 4, 20.75, 96, 'tiles', THICK);
pad(-21, -21, 21, 21, 114, 'roof');

// ───── What shows it. On every storey a door frame, built by the floor it stands on, and in it a line with a weight, which hangs as it must.
// Leaning by one, two, three and four degrees; the jambs stand upright here and lean once the parts are there.
const frame = (x0, x1, z, y, k) => {
  block(x0, z - 0.2, x0 + 0.35, z + 0.2, y + k * x0 - 0.3, 3.6, 'beam'); block(x1 - 0.35, z - 0.2, x1, z + 0.2, y + k * x1 - 0.3, 3.6, 'beam');
  flat(x0, z - 0.25, x1, z + 0.25, y + 3.6, k, 'beam', { thick: 0.35 }); const x = x0 + 0.62;
  block(x - 0.03, z - 0.03, x + 0.03, z + 0.03, y + k * x + 0.9, 2.4, 'rope'); block(x - 0.11, z - 0.11, x + 0.11, z + 0.11, y + k * x + 0.6, 0.34, 'lead');
};
// The first is upright: without it there is nothing to hold the others against. It stands before the lowest step.
for (const z of [15, 19.65]) block(11.2, z, 11.6, z + 0.35, 23.9, 3.7, 'beam'); pad(11.15, 15, 11.65, 20, 27.6, 'beam', { thick: 0.35 }); block(11.37, 15.59, 11.43, 15.65, 24.9, 2.4, 'rope'); block(11.29, 15.51, 11.51, 15.73, 24.6, 0.34, 'lead');
frame(-20, -15.03, 11.6, 34, T1); frame(-20, -15, -10.4, 62, T2); frame(15, 20, 11.6, 76, T3); frame(-20, -15, 12.4, 84, T4);
// The noughts: cut into the wall beside the way, each struck out and the next one cut beside it, from the first step to the top.
const NOUGHTS = [[8, 19.98, 25, -18, 19.98, 34, 180], [-19.98, 17, 34, -19.98, -18, 40, 90], [-17, -19.98, 40, 18, -19.98, 46, 0], [19.98, -17, 46, 19.98, 18, 46, 270], [13, 19.98, 47, -18, 19.98, 54, 180], [-19.98, 8, 55, -19.98, -18, 62, 90], [-17, -19.98, 62, 18, -19.98, 69, 0], [19.98, -14, 70, 19.98, 18, 76, 270], [12, 19.98, 76, -18, 19.98, 84, 180], [-19.98, 17, 83, -19.98, 11, 83, 90], [-17, -19.98, 84, 10, -19.98, 95, 0]];
prop('p-nought-new', 9.6, 97.7, 19.98, 180); prop('p-powder', 9.6, 96, 19.97, 180);

// ───── What one is to see.
sight([-3, 25.7, 3], [-1.3, 60, 1.3], 'the needle, going up into the light');
sight([-15.3, 41.6, -10.2], [-4.2, 25.6, 2.6], 'the lamp, from the first gallery');
sight([-15.3, 63.2, -7.7], [-4.2, 25.6, 2.6], 'the lamp, before the stairs of the callers');
sight([-15.3, 84.9, 0], [-4.2, 25.6, 2.6], 'the lamp, from before the keepers\' room');
sight([-32.4, 84, 1], [-190, 3, -62], 'the plain and the rope, from the window');
sight([-16.4, 35.8, 14], [-9, 42, -19], 'the first mason, across the shaft');

// ───── Under the flights. The painted stairs come in pieces of four metres, each with a level bottom; a slab in their slope shuts what is between.
for (const [a, b, c, d] of flights) {
  const long = Math.hypot(d[0] - a[0], d[1] - a[1]), n = Math.round(long / 4), rise = Math.abs(d[2] - a[2]) / n, wide = Math.hypot(b[0] - a[0], b[1] - a[1]), in0 = 0.03 / wide;
  const at = (u, v) => { const p = [0, 1, 2].map((i) => { const lo = a[i] + (b[i] - a[i]) * v, hi = d[i] + (c[i] - d[i]) * v; return lo + (hi - lo) * u; }); return [p[0], p[1], p[2] - 0.04]; };
  const q = [at(1 / n, in0), at(1 / n, 1 - in0), at(1, 1 - in0), at(1, in0)], turn = q.reduce((m, p, i) => m + p[0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * p[1], 0);
  t.floor((turn > 0 ? q : q.reverse()).map((p) => p.map((v) => Math.round(v * 1000) / 1000)), 'ledge', { thick: Math.round(rise * 1000) / 1000 });
}

// What the flask can become (docs/GUIDE.md, part eight): of either thing one in every area. An end of rope, and salt where somebody sat.
t.item('flask-more', 'flask-more', 2, 42, -4); t.item('flask-better', 'flask-better', 11.4, 96, 19.2);

t.soffits(); pad(-33.9, -4.4, -28.1, 4.4, 25.9, 'ledge', { thick: 0.3 }); slope(-33.9, -4.4, -28.1, 4.4, 29.65, 31.8, 'w', 'roof', { thick: 0.25 });
// And one more line with a weight wherever one first sets foot on a storey: before the props, on the south side above them, and by the callers.
frame(15, 20, -13.4, 46, T2); frame(-20, -15, 14.2, 54, T2); frame(15, 20, -13.4, 69, T3);
// Everything that stands on a tilted floor is set down on it.
{
  const land = new Land([t.data]), down = (at, more = 0) => { const y = land.floorAt(at[0], at[2], at[1] + 1.2); if (y !== null) at[1] = Math.round((y + more) * 1000) / 1000; };
  for (const list of [t.data.items, t.data.people, t.data.signs, t.data.rests]) for (const o of list) down(o.at);
  let cut = 0; for (const [xa, za, ya, xb, zb, yb, yaw] of NOUGHTS) {
    const n = Math.round(Math.hypot(xb - xa, zb - za) / 2.6), s = Math.sin(yaw / 57.29578), c = Math.cos(yaw / 57.29578);
    // Measured one by one, by different hands and years apart: two close together, then a stretch with none, one a hand higher than the next.
    for (let i = 0; i <= n; i++) { cut++; if (i && i < n && [3, 8, 10, 15].includes(cut % 17)) continue; const u = Math.min(1, Math.max(0, (i + [0, 0.24, -0.2, 0.08, -0.27, 0.16, -0.05][cut % 7]) / n)), x = xa + (xb - xa) * u, z = za + (zb - za) * u, about = ya + (yb - ya) * u, y = land.floorAt(x + s, z + c, about + 4.5); if (y !== null && y > about - 2.5) prop('p-nought', Math.round(x * 100) / 100, Math.round((y + 1.7 + [0, -0.16, 0.1, 0.22, -0.07][cut % 5]) * 100) / 100, Math.round(z * 100) / 100, yaw); }
  }
  // The masons hang a metre and a half up.
  for (const o of t.data.foes) { down(o.at); for (const p of o.patrol ?? []) down(p); }
}

// And one where the first long stairs end. (Down here, because floors are only ever added at the end.)
frame(-20, -15, -9, 40, T1);
// Before the gate to the weighing they waited for whoever had gone in: one chair on each side of the way, not at the same time.
for (const [x, z, yaw] of [[-7.2, -42.6, 92], [7.2, -31.4, 268]]) { block(x - 0.4, z - 0.4, x + 0.4, z + 0.4, 24, 1, 'unseen'); prop('p-chair', x, 24, z, yaw); }
// In the far corner of the foot somebody has levelled a chair with bricks, to sit straight for once.
block(-11, 18.2, -10.2, 19, 24, 1.1, 'unseen'); prop('p-chair', -10.6, 24.13, 18.6, 200); for (const x of [-10.85, -10.35]) prop('p-bricks', x, 24, 18.85, 90); item('crumbs-9', 'crumb', -12.4, 24, 18.6, { count: 3 });
// What the officers of the needle wore, where they wore it out.
item('apron-legs', 'apron-legs', 18.6, 46.65, 17.6);
export default t.data;
