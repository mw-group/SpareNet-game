// The High Pan (docs/HIGHPAN.md), where it hangs once the scale has moved twice: its floor at y 100, the bottom of its basket straight over
// the knot in the Dropfields. Written round its own middle, x east, z north, y from its floor; moved to its place at the very end.
//
//   y 26        x 60.. 78, z -78..-56  the winch house: up from the plain, first lamp. A ladder from the yard comes down behind it
//   y 26        x-52.. 60, z -76..-71  the rim: a road along the outer edge, and in its railing the gaps
//   y 26 > 34   x-52..  6, z -71..-58  the street with cupboards still in it; over it, for the light, the roofs (y 32 > 40)
//   y 34        x  6.. 44, z -66..-38  the yard: no roof, only ropes going up
//   y 40 > 48   x-44.. 44, z -38..  4  the good families: every room larger than the one before, and emptier
//   y 50        x-20.. 20, z -20.. 20  under the dome: second lamp; east the nailed window with the bridge to the street, north his home
//   y 50 >  8   x-12.. 12, z -12.. 12  the well of the ropes, three and a half times round
//   y  8 >  0   x-24..-12, z -12.. 10  round behind the wall, and a basket straight up to the lamp
//   y  0        x-15.. 15, z -15.. 15  the winch, and he who sits on it; east of it the one rope that goes on downwards
import { area } from '../build.mjs';

const t = area('high', ['field', 'street']);
const { pad, slope, wall, low, rail, cliff, block, foe, item, sign, sight, door, ladder, lift, prop } = t;
const AT = [-270, 100, 0], THICK = { thick: 1 }, SLAB = { thick: 0.5 }, HOUSE = { look: 'house', t: 0.8 }, SHAFT = { look: 'shaft', t: 0.8 }, THIN = { look: 'house', t: 0.5 };
t.data.when = [2, 3]; t.data.sees = []; t.data.rings = []; t.data.ropes = []; t.data.airs = [];
/** An iron ring in the ground, and the rope that stands straight up from it: tied round somebody who floats, never hanging down. */
const tied = (n, x, y, z, high, more = {}) => { t.data.rings.push([x, y, z]); t.data.ropes.push({ id: `high-${n}`, at: [x, y, z], high, ...more }); };
/** The wall of a house under a roof that rises from y0 to y1 along x: a piece to every metre of it, from `base` up to just under its edge. */
const under = (x0, x1, z, base, y0, y1, thick = 0.4) => { const n = Math.max(1, Math.round(Math.abs(y1 - y0))); for (let i = 0; i < n; i++) { const a = y0 + (y1 - y0) * i / n, b = y0 + (y1 - y0) * (i + 1) / n; wall(x0 + (x1 - x0) * i / n, z, x0 + (x1 - x0) * (i + 1) / n, z, base, Math.min(a, b) - 0.15 - base, { look: 'house', t: thick }); } };
/** A mat with a rope at each corner: whoever is light it carries up, whoever is not it leaves where he stands. */
/** A board that comes up beside a floor: it lies a little higher than the stone, or both would show at once. */
const mat = (n, x, z, y0, top) => { const y1 = top + 0.04; pad(x - 1.2, z - 1.2, x + 1.2, z + 1.2, y1, 'planks', { thick: 0.2 }); lift(n, [x, y0, z], [x, y1, z], 0, { needs: 2, self: true, floats: true }); };

// ───── 1. The winch house. One comes up in the dark among coils of rope; the door opens, and everything is white.
pad(60, -78, 78, -56, 26, 'stone', THICK); wall(60, -78, 78, -78, 26, 6, HOUSE); wall(78, -78, 78, -56, 26, 6, HOUSE); wall(60, -56, 78, -56, 26, 6, HOUSE);
wall(60, -78, 60, -56, 26, 6, { ...HOUSE, gaps: [[2.6, 5.4, 3], [17, 19.4, 3]] }); pad(59.4, -78.6, 78.6, -55.4, 32, 'roof');
cliff(60, -77.4, 78, -77.4, -1.4, 26); cliff(77.4, -78, 77.4, -56, -1.4, 26); cliff(60, -56.6, 78, -56.6, -1.4, 26);
block(64.7, -66, 67.9, -64, 26, 2.2, 'unseen'); prop('p-winch', 66.3, 26, -65, 180);
// The rope of those who went up is kept, coiled, a basket for each: three by three, and room left for more.
for (const [i, [x, z]] of [[62.4, -76.4], [65, -76.6], [76, -58.4], [73.6, -57.8]].entries()) { block(x - 0.95, z - 0.9, x + 0.95, z + 0.9, 26, 0.8, 'unseen'); for (const [k, [dx, dz]] of [[-0.48, -0.42], [0.47, -0.36], [i % 2 ? 0.4 : -0.38, 0.45]].entries()) prop('p-ropebasket', x + dx, 26, z + dz, (i * 83 + k * 131) % 360); }
t.rest('winch', 64, 26, -72.4, 60, [62.6, 26, -71.6, 60]); door('way', 60, -75.3, 60, -72.7, 26, 2.95, [61.4, 26, -74]); sign('board-greet', 61, 26, -70.6, 90); item('house-rules', 'house-rules', 75.6, 26, -76);

// ───── 2. The rim. Outside of it there is nothing. Where the railing stops, the ground is worn in lines that all lead outwards.
pad(-52, -76, 60, -71, 26, 'stone', THICK); pad(28, -80, 38, -76, 26, 'stone', THICK); cliff(-52, -75.4, 60, -75.4, -1.4, 26); cliff(28, -79.4, 38, -79.4, 12, 26); cliff(28.6, -80, 28.6, -76, 12, 26); cliff(37.4, -80, 37.4, -76, 12, 26); cliff(-51.4, -76, -51.4, -54, -1.4, 26);
const GAPS = [15, -9, -31]; low(-52, -76, 28, -76, 26, { look: 'unseen', gaps: GAPS.map((x) => [x + 51.4, x + 52.6]) }); low(38, -76, 60, -76, 26, { look: 'unseen' });
// The rail is laid in pieces of two metres; where it stops a slab lies, polished by all who went over it.
for (let x = -51; x < 60; x += 2) if (x < 28 || x > 38) prop(GAPS.includes(x) ? 'p-rimgap' : 'p-rimrail', x, 26, -76); low(28, -80, 38, -80, 26); low(28, -80, 28, -75.8, 26); low(38, -80, 38, -75.8, 26); low(-52, -76, -52, -71, 26); low(-52, -58, -52, -54, 26);
for (const x of GAPS) for (const d of [-0.5, 0, 0.45]) pad(x + d - 0.05, -74.97, x + d + 0.05, -73.7 - d, 26.015, 'worn', { thick: 0.03 });
sign('look-firstday', 35.4, 26, -78.8, 180); sign('board-weekly', 11, 26, -71.9, 180); item('crumbs-1', 'crumb', 29.4, 26, -79, { count: 2 }); prop('p-broom', 8.6, 26, -71.42, 180); for (const x of [13.4, -10.8]) block(x - 0.1, -76.3, x + 0.1, -76.1, 26, 1.7, 'wood');
// An empty cupboard on its way to the edge. Two of them see to it that nothing stays.
block(1.4, -74.6, 2.4, -73.4, 26, 1.9, 'wardrobe'); foe('sweep-1', 'sweeper', 6, 26, -73.4, 270, { patrol: [[6, 26, -73.4], [22, 26, -73.4]] }); foe('sweep-2', 'sweeper', -24, 26, -73.4, 90, { patrol: [[-24, 26, -73.4], [-40, 26, -73.4]] });
block(-46, -71, 44, -66.4, 0, 32.6, 'house'); wall(44, -71, 60, -71, 26, 5, HOUSE);

// ───── 3. The street that still has cupboards. Below a passage with a ceiling, above it the roofs, and the wind.
pad(-52, -71, -46, -58, 26, 'stone', THICK); wall(-52, -58, -46, -58, 26, 6, HOUSE); wall(-52, -71, -46, -71, 26, 5.4, { ...HOUSE, gaps: [[1.6, 4.4, 3]] }); pad(-52, -70.6, -46, -61.8, 32, 'stone', SLAB); /* the rest of it, round the hole for the mat: at the end */
wall(-52, -71, -52, -58, 26, 5.5, THIN); mat('mat-1', -49, -60.6, 26, 32); sign('board-floor', -47, 26, -68.6, 270);
pad(-46, -66, -30, -58, 26, 'stone', THICK); slope(-30, -66, -22, -58, 26, 30, 'e', 'steps', THICK); pad(-22, -66, -2, -58, 30, 'stone', THICK); slope(-2, -66, 6, -58, 30, 34, 'e', 'steps', THICK);
wall(-46, -58, -22, -58, 26, 9.8, HOUSE); wall(-22, -58, 6, -58, 30, 9.8, HOUSE); cliff(-46, -58.4, 6, -58.4, -1.4, 26);
// The roofs over it: the same way, four steps higher, and nothing on either side but a line for the washing.
pad(-46, -66, -30, -58, 32, 'stone', SLAB); slope(-30, -66, -22, -58, 32, 36, 'e', 'steps', SLAB); pad(-22, -66, -2, -62.2, 36, 'stone', SLAB); slope(-2, -66, 6, -58, 36, 40, 'e', 'steps', SLAB);
low(-52, -58, -46, -58, 32); low(-52, -70.6, -52, -58, 32); low(-52, -70.6, -46, -70.6, 32); wall(-46, -70.6, -46, -66.2, 32, 1.6, { ...HOUSE, t: 0.4 });
wall(-46, -66.2, -30, -66.2, 32, 1.1, { t: 0.4, look: 'low' }); rail(-30, -66.2, -22, -66.2, 32, 36, 'low'); low(-22, -66.2, -2, -66.2, 36); rail(-2, -66.2, 6, -66.2, 36, 40, 'low'); low(-46, -58, -30, -58, 35.8); 
under(-30, -22, -66.2, 31, 32, 36); under(-22, -2, -66.2, 31, 36, 36); under(-2, 6, -66.2, 31, 36, 40);
// Rooms open on the passage: white oblongs where pictures hung, chairs nailed to the ceiling.
block(-44, -66, -41.6, -65.2, 26, 2.2, 'wardrobe'); block(-37, -59.2, -34.6, -58.4, 26, 2.2, 'wardrobe'); block(-20, -66, -17.4, -65, 30, 0.7, 'bed'); block(-10.4, -59.4, -8, -58.4, 30, 2.2, 'wardrobe'); wall(-13, -66, -13, -61, 30, 5.5, { ...THIN, gaps: [[1.5, 3.7, 3]] }); /* A door as they used it: the threshold is above. */ prop('p-high-door', -13, 30, -63.4, 90); for (const z of [-64.35, -62.45]) block(-13.15, z - 0.15, -12.85, z + 0.15, 30, 2.6, 'unseen');
sign('look-ceiling', -40, 26, -62, 90); foe('up-1', 'inverted', -34, 26, -62, 270); foe('up-2', 'inverted', -6, 30, -62, 270); /* Where those hang who never came down again, the ceiling comes down to them: the old boards, trodden dark. */ pad(-38, -65.9, -30, -58.3, 29.8, 'planks', { thick: 0.2 }); pad(-12.6, -65.9, -2.4, -58.3, 33.8, 'planks', { thick: 0.2 }); item('plain-legs', 'plain-legs', -20.4, 30, -58.9); item('flask-better', 'flask-better', -11.8, 30, -65.2);
// Nailed to the ceiling, feet up, as they were last used; and the rail they held on to.
for (const [n, x, y, z, yaw] of [['chair', -43.6, 31.5, -60.2, 200], ['chair', -36.6, 31.5, -64.6, 20], ['table', -40.4, 31.5, -64.6, 90], ['chair', -19.4, 35.5, -59.8, 170], ['chair', -14, 35.5, -59.4, 215], ['bed', -5.6, 35.5, -60.2, 90], ['chair', 41, 46.6, -35.6, 300], ['chair', 26.6, 46.6, -22.8, 40]]) prop(`p-${n}`, x, y, z, yaw, 1, 180);
for (const x of [-44, -40, -20]) prop('p-rail', x, x < -30 ? 31.5 : 35.5, -61.1, 0, 1, 180);
mat('mat-2', -16, -61, 30, 36); item('plain-head', 'plain-head', -4, 36, -65); item('crumbs-2', 'crumb', -50.8, 32, -69.4, { count: 2 }); for (const x of [-40, -8]) tied(`gown-${x}`, x, x < -20 ? 32 : 36, -64, 9);

// ───── 4. The yard. Only ropes, going up into the white. The heavy go under the arcade, the light on top of it.
pad(6, -66, 44, -38, 34, 'stone', THICK); cliff(6.6, -58, 6.6, -38, 0, 34); cliff(43.4, -66, 43.4, -38, 0, 34); wall(6, -58, 6, -38, 34, 9, HOUSE); wall(6, -66, 44, -66, 32, 7.5, HOUSE);
pad(6, -66, 44, -61, 40, 'ledge', SLAB); for (const x of [6.6, 14, 21.4, 28.8, 36.2]) block(x, -61.8, x + 0.8, -61, 34, 5.5, 'pillar'); wall(6, -66.2, 44, -66.2, 40, 1.1, { t: 0.4, look: 'low' }); low(6, -60.8, 39, -60.8, 40); wall(6, -61.2, 39, -61.2, 38.5, 0.95, { look: 'house', t: 0.4 }); wall(39.2, -61, 39.2, -38, 38.5, 0.95, { look: 'house', t: 0.4 });
pad(39, -61, 44, -38, 40, 'ledge', SLAB); for (const z of [-54.6, -46.6, -39]) block(39, z, 39.8, z + 0.8, 34, 5.5, 'pillar'); low(38.8, -61, 38.8, -38, 40); low(44, -66, 44, -38, 40);
wall(44, -66, 44, -38, 34, 5.5, { ...HOUSE, gaps: [[8, 11, 3]] });
for (const [n, x, z, h] of [[1, 25, -49, 30], [2, 16, -45, 26], [3, 33, -54, 28], [4, 12, -56, 24], [5, 35, -45.6, 32]]) if (n > 1) tied(`yard-${n}`, x, 34, z, h); else t.data.rings.push([x, 34, z]);
item('flask-more', 'flask-more', 25, 34, -48.2); sign('board-ring', 9, 34, -40.2, 180);
foe('knot-1', 'knotter', 28, 34, -51, 270); foe('up-3', 'inverted', 41.6, 34, -48, 270); pad(39.4, -50.4, 43.8, -45.6, 37.8, 'planks', { thick: 0.2 }); item('push-board', 'push-board', 42, 34, -64); item('loose-end', 'loose-end', 42.6, 40, -64.6);
// In the darkest corner of the arcade somebody has hidden what he should have thrown down: a cupboard, and a chair turned to the wall.
block(42.9, -41.3, 43.55, -39.2, 34, 2.2, 'wardrobe'); prop('p-chair', 41.5, 34, -39.1, 20); block(41.1, -39.5, 41.9, -38.7, 34, 1, 'unseen'); item('empty-pan', 'empty-pan', 42.9, 34, -38.5);
// Down a rope ladder, back to the first lamp.
pad(44, -61, 60, -53, 26, 'stone', THICK); cliff(44, -53.6, 60, -53.6, -1.4, 26); low(44, -53, 60, -53, 26); wall(44, -61, 60, -61, 26, 5, HOUSE); block(44, -71, 60, -61.4, 0, 31, 'house');
ladder('down', [44.55, 26, -56.5], [43, 34, -56.5], 270, { first: 'high' });
// Up to the good families.
slope(16, -42, 28, -38, 34, 40, 'e', 'steps', THICK); pad(28, -42, 34, -38, 40, 'stone', THICK); rail(16, -42.2, 28, -42.2, 34, 40, 'low'); low(28, -42.2, 34.2, -42.2, 40); low(34.2, -42.2, 34.2, -38, 40); cliff(16, -41.4, 28, -41.4, 33, 34.2); block(20, -41.7, 34, -38, 34, 1.6, 'house'); block(24, -41.7, 34, -38, 35.6, 2, 'house'); block(28, -41.7, 34, -38, 37.6, 1.6, 'house');

// ───── 5. The good families. A room with a table, a hall with a bed, a hall with nothing; and the best of all.
pad(24, -38, 44, -21, 40, 'stone', THICK); wall(6, -38, 24, -38, 34, 5.8, HOUSE); wall(24, -38, 44, -38, 34, 13, { ...HOUSE, gaps: [[5, 8.6, 9.4], [15.4, 18.6, 9.4]] });
wall(24, -21, 44, -21, 40, 7, HOUSE); wall(44, -38, 44, -21, 40, 7, { ...HOUSE, gaps: [[7, 10, 4.4]] }); low(44, -31, 44, -28, 40); wall(24, -38, 24, -21, 40, 14, { ...HOUSE, gaps: [[4, 11, 6.55]] }); pad(24, -38.4, 44.6, -20.6, 47, 'roof'); cliff(43.4, -38, 43.4, -21, 0, 40); cliff(24, -21.6, 44, -21.6, 0, 40); cliff(24.6, -36.5, 24.6, -21, 0, 40); cliff(16, -33.4, 24, -33.4, 0, 40.4); cliff(16, -27.6, 24, -27.6, 0, 40.4);
/* Somebody sleeps over the bed that is no longer there; and in every room a lamp was taken down. */ tied('house', 37.4, 40, -34.4, 5.4, { lid: true }); for (const [x, y, z] of [[34, 46.6, -29.5], [6, 52.6, -29.5], [-28, 57.6, -29.5], [-34, 57.6, -13]]) prop('p-lamphook', x, y, z, (x * 31 + 360) % 360);
block(38, -26, 41, -23.4, 40, 0.8, 'table'); block(25, -23, 27, -21.8, 40, 2.4, 'wardrobe'); foe('sweep-3', 'sweeper', 30, 40, -29, 90);
slope(16, -34, 24, -27, 40, 44, 'w', 'steps', THICK); wall(16, -34.2, 24, -34.2, 40, 13, THIN); wall(16, -26.8, 24, -26.8, 40, 13, THIN);
pad(-4, -38, 16, -21, 44, 'stone', THICK); wall(-4, -38, 16, -38, 44, 9, HOUSE); wall(-4, -21, 16, -21, 44, 9, HOUSE); wall(16, -38, 16, -21, 44, 9, { ...HOUSE, gaps: [[4, 11, 5]] }); wall(-4, -38, -4, -21, 44, 9, { ...HOUSE, gaps: [[4, 11, 8.4]] }); pad(-12, -38.6, 24, -20.4, 53, 'roof'); cliff(-4, -21.6, 16, -21.6, 0, 44); cliff(-4, -37.4, 16, -37.4, 0, 44); cliff(15.4, -38, 15.4, -21, 0, 44); cliff(-3.4, -38, -3.4, -21, 0, 44); cliff(-12, -33.4, -4, -33.4, 0, 44.4); cliff(-12, -27.6, -4, -27.6, 0, 44.4); cliff(-12.6, -38, -12.6, -21, 0, 48);
block(9, -23.6, 13.4, -21.6, 44, 0.7, 'bed'); foe('knot-2', 'knotter', 2, 44, -24.6, 90); t.data.rings.push([6, 44, -30]); foe('up-4', 'inverted', 8, 44, -36.4, 0); // under the gallery
// For the light a gallery along the wall, and from it a door over the heads of the others.
pad(-4, -38, 16, -35, 48, 'planks', SLAB); low(-4, -34.8, 13.2, -34.8, 48); mat('mat-3', 14.6, -33.4, 44, 48); pad(13.4, -35, 15.8, -34.6, 48, 'planks', { thick: 0.2 }); item('rope-spool', 'rope-spool', -2.6, 48, -36.8);
slope(-12, -34, -4, -27, 44, 48, 'w', 'steps', THICK); wall(-12, -34.2, -4, -34.2, 44, 9, THIN); wall(-12, -26.8, -4, -26.8, 44, 9, THIN);
pad(-44, -38, -12, -21, 48, 'stone', THICK); wall(-44, -38, -12, -38, 48, 10, { ...HOUSE, gaps: [[4, 9, 7], [14, 19, 7]] }); wall(-40, -38, -35, -38, 48, 1.1, { t: 0.78, look: 'low' }); wall(-30, -38, -25, -38, 48, 1.1, { t: 0.78, look: 'low' }); wall(-44, -38, -44, 4, 48, 10, { ...HOUSE, gaps: [[6, 11, 7], [30, 35, 7]] }); wall(-44, -32, -44, -27, 48, 1.1, { t: 0.78, look: 'low' }); wall(-44, -8, -44, -3, 48, 1.1, { t: 0.78, look: 'low' }); wall(-12, -38, -12, -21, 48, 10, { ...HOUSE, gaps: [[4, 11, 5]] }); wall(-44, -21, -12, -21, 48, 10, { ...HOUSE, gaps: [[8, 14, 6]] }); pad(-44.6, -38.6, -11.4, 4.6, 58, 'roof');
cliff(-44, -37.4, -12, -37.4, 0, 48); cliff(-43.4, -38, -43.4, 4, 0, 48); cliff(-24.6, -21, -24.6, 4, 0, 48); cliff(-44, 3.4, -24, 3.4, 0, 48); cliff(-24, -21.6, -12, -21.6, 0, 48);
foe('sweep-4', 'sweeper', -17, 48, -33, 180); pad(-25, -27, -13, -21.3, 51.8, 'planks', { thick: 0.2 }); foe('knot-3', 'knotter', -38, 48, -29.6, 90); foe('up-5', 'inverted', -19, 48, -24, 90); for (const [n, x, z] of [[1, -24, -30], [2, -36, -25]]) t.data.rings.push([x, 48, z]); prop('p-broom', -28.6, 48, -21.82, 180); item('plain-body', 'plain-body', -42, 48, -36); item('plain-arms', 'plain-arms', -14, 48, -36.4); item('crumbs-3', 'crumb', -13.6, 48, -22.6, { count: 3 });
// The best of all: an iron ring.
pad(-44, -21, -24, 4, 48, 'stone', THICK); wall(-44, 4, -24, 4, 48, 10, HOUSE); wall(-24, -21, -24, 4, 48, 10, { ...HOUSE, gaps: [[15, 19, 5]] }); tied('best', -34, 48, -7, 9, { lid: true }); sign('look-bareroom', -34, 48, -8.4, 0);
slope(-24, -6, -20, -2, 48, 50, 'e', 'steps', THICK); wall(-24, -6.2, -20, -6.2, 44, 10.4, THIN); wall(-24, -1.8, -20, -1.8, 44, 10.4, THIN); pad(-23.6, -6.6, -20.4, -1.4, 54.4, 'roof');

// What the good families paid for: round stones in every doorway and window (docs/ARCHES.md). Outside, along the rim, the arches are walled up.
for (const [x, y, z, yaw, w, h] of [[24, 40, -30.5, 90, 7, 6.55], [-4, 44, -30.5, 90, 7, 8.4], [-33, 48, -21, 0, 6, 6], [-24, 48, -4, 90, 4, 5], [-20, 50, -4, 90, 4, 4.4]]) prop('p-higharch', x, y, z, yaw, [w / 7, h / 8.4, 1]);
for (const [x, y, z, yaw, w, h] of [[-44, 49.1, -29.5, 90, 5, 5.9], [-27.5, 49.1, -38, 0, 5, 5.9], [-37.5, 49.1, -38, 0, 5, 5.9], [-44, 49.1, -5.5, 90, 5, 5.9], [44, 41.1, -29.5, 90, 3, 3.3]]) prop('p-highround', x, y, z, yaw, [w / 5, h / 5.9, 1]);
for (const x of [-32, -18, -4, 10, 24, 38]) prop('p-highblind', x, 26, -71, 180);

// ───── 6. Under the dome. Nobody. From all sides the ropes come in, and all of them go down.
for (const [a, b, c, d] of [[-20, -20, 20, -12], [-20, 12, 20, 20], [-20, -12, -12, 12], [12, -12, 20, 12]]) pad(a, b, c, d, 50, 'stone', THICK);
// Its walls go down to where the houses round it hide them; an opening begins at the floor.
wall(-20, -20, 20, -20, 6, 60, HOUSE); for (const [a, b, c, d, y, gap] of [[-20, 20, 20, 20, 6, [18.4, 21.6, 3.6]], [-20, -20, -20, 20, 14, [14, 18, 4.4]], [20, -20, 20, 20, 6, [34.5, 37.5, 3.4]]]) { wall(a, b, c, d, y, 49.4 - y, HOUSE); wall(a, b, c, d, 50, 16, { ...HOUSE, gaps: [gap] }); }
for (const [a, b, c, d] of [[-20.6, -20.6, 20.6, -7], [-20.6, 7, 20.6, 20.6], [-20.6, -7, -7, 7], [7, -7, 20.6, 7]]) pad(a, b, c, d, 66, 'roof', THICK);
block(-1.1, -1.1, 1.1, 1.1, 5, 72, 'unseen'); /* The ropes themselves: ROPES in models.ts. */ t.rest('dome', -15.6, 50, 16, 150, [-14.2, 50, 16.8, 170]);
low(-12.2, -12.2, 12.2, -12.2, 50); low(-12.2, -12.2, -12.2, 12.2, 50); low(-12.2, 12.2, 8, 12.2, 50); low(12.2, -12.2, 12.2, 12.2, 50); sign('look-stamp', 16.4, 50, -16.8, 90); block(17, -17.6, 18.6, -16, 50, 0.9, 'table');
// The window that was nailed shut from this side, and behind it the bridge: a hundred and ninety metres down to the street where hands sell things.
door('farwindow', 20, 14.6, 20, 17.4, 50, 3.3, [18.6, 50, 16]); sign('look-farwindow', 18.8, 50, 13.6, 90);
{ const N = 10, X = (i) => 20.4 + (210 - 20.4) * i / N, Y = (i) => 50 - 58 * i / N; for (let i = 0; i < N; i++) slope(X(i), 14.5, X(i + 1), 17.5, Y(i + 1), Y(i), 'w', 'planks', { thick: 0.3 }); for (const z of [14.4, 17.6]) { rail(20.4, z, 210, z, 50, -8); rail(210, z, 215.8, z, -8, -8); } pad(210, 14.5, 216, 17.5, -8, 'planks', { thick: 0.3 }); /* level where it meets the street */ pad(20, 14.5, 20.4, 17.5, 50, 'planks', { thick: 0.3 }); }
// Out of the dome to the north: a passage of doors. The second on the right is his. For once he had it right.
pad(-3, 20, 3, 40, 50, 'stone', THICK); wall(-3, 20.4, -3, 40, 50, 5, HOUSE); wall(3, 20.4, 3, 40, 50, 5, { ...HOUSE, gaps: [[9, 11.4, 2.95]] }); wall(-3, 40, 3, 40, 50, 5, { ...HOUSE, gaps: [[1.5, 4.5, 3.6]] }); low(-3, 40, 3, 40, 50); pad(-3.6, 20.4, 3.6, 40.6, 55, 'roof');
block(3.3, 22.6, 3.5, 24.8, 50, 2.8, 'door'); prop('p-high-door', 2.5, 50, 23.7, 270); prop('p-high-leaf', 2.5, 50, 24.5, 270); door('home', 3, 29.4, 3, 31.8, 50, 2.9, null); pad(3, 26, 15, 36, 50, 'stone', THICK); wall(3, 26, 15, 26, 50, 5, HOUSE); wall(3, 36, 15, 36, 50, 5, HOUSE); wall(15, 26, 15, 36, 50, 5, { ...HOUSE, gaps: [[3.4, 6.6, 3.6]] }); low(15, 26, 15, 36, 50); pad(3.6, 25.4, 15.6, 36.6, 55, 'roof', { thick: 0.5 });
sign('look-chairmark', 11.6, 50, 31, 90); item('recall-slip', 'recall-slip', 13.4, 50, 34.4); cliff(-2.4, 20, -2.4, 40, 0, 50); cliff(-3, 39.4, 3, 39.4, 0, 50); cliff(2.4, 36, 2.4, 40, 0, 50); cliff(3, 26.6, 15, 26.6, 0, 50); cliff(3, 35.4, 15, 35.4, 0, 50); cliff(14.4, 26, 14.4, 36, 0, 50); cliff(2.4, 20, 2.4, 26, 0, 50);

// ───── 7. The well of the ropes: down round them, twelve metres in every turn, and they grow thicker and darker.
const CORNER = [[8, 8], [8, -12], [-12, -12], [-12, 8]], ROUND = 14, DOWN = 3;
for (let i = 0; i <= ROUND; i++) {
  const [x, z] = CORNER[i % 4], y = 50 - DOWN * i, Z = z > 0 ? 8 : -8; pad(x, z, x + 4, z + 4, y, 'planks', SLAB); if (i === ROUND) { low(x, Z, x + 4, Z, y); break; }
  // Along the wall of the well, always to the right.
  const [a, b, c, d, to] = [[8, -8, 12, 8, 'n'], [-8, -12, 8, -8, 'e'], [-12, -8, -8, 8, 's'], [-8, 8, 8, 12, 'w']][i % 4]; slope(a, b, c, d, y - DOWN, y, to, 'planks', SLAB);
  if (i % 4 === 0) rail(8, 8, 8, -8, y, y - DOWN, 'low'); if (i % 4 === 1) rail(8, -8, -8, -8, y, y - DOWN, 'low'); if (i % 4 === 2) rail(-8, -8, -8, 8, y, y - DOWN, 'low'); if (i % 4 === 3) rail(-8, 8, 8, 8, y, y - DOWN, 'low');
}
low(8, 8.2, 8, 12, 50); 
wall(12.4, -12.8, 12.4, 12.8, 7, 42.2, SHAFT); wall(-12.8, -12.4, 12.8, -12.4, 7, 42.2, SHAFT); wall(-12.8, 12.4, 12.8, 12.4, 7, 42.2, SHAFT); wall(-12.4, -12.8, -12.4, 12.8, 7, 42.2, { ...SHAFT, gaps: [[1, 4.6, 5]] });
foe('knot-4', 'knotter', 10, 38, 10.4, 270); foe('knot-5', 'knotter', -10, 17, 10.4, 180); foe('up-6', 'inverted', 10, 26, 10, 180); pad(8.1, 8.1, 12.1, 12.1, 29.8, 'planks', { thick: 0.2 }); for (const p of [[10, 38, 9], [-10, 17, 9]]) t.data.rings.push(p); item('crumbs-4', 'crumb', 11, 11, -10, { count: 3 });

// ───── Round behind the wall, down to him; and beside it a basket that goes straight up to the lamp, once it has been let go from here.
pad(-24, -12, -12, -8, 8, 'stone', THICK); slope(-24, -8, -19, 6, 0, 8, 's', 'steps', THICK); pad(-24, 6, -15, 14, 0, 'stone', THICK);
wall(-24, -12, -12.8, -12, 6, 6, HOUSE); wall(-24, -12, -24, 14, 0, 12, HOUSE); wall(-19, -8, -12.8, -8, 7, 5, HOUSE); wall(-19, -8, -19, 6, -0.5, 12.5, THIN); wall(-24, 14, -15.4, 14, 0, 12, HOUSE); wall(-19, 6, -15.4, 6, 0, 6, THIN); wall(-15.6, 9.6, -15.6, 14, 0, 6, HOUSE);
pad(-24.4, -12.4, -12.8, 5.6, 12.2, 'roof'); pad(-24.4, 5.6, -19.6, 14.4, 12.2, 'roof'); wall(-19.4, 9.6, -19.4, 14.2, 12.2, 1.9, SHAFT); /* above it the wall of the dome is the side of the shaft: more room for the eye */ for (const [a, b, c, d] of [[-19.4, 14, -12.8, 14], [-19.4, 9.8, -12.8, 9.8]]) wall(a, b, c, d, 12.2, 36.6, SHAFT); lift('basket', [-17.6, 0, 11.8], [-17.6, 50, 11.8], 90, { first: 'low' }); /* Three studs, each at the end of a way one need not go (docs/NUMBERS.md 18). */ item('rivet-1', 'rivet', 39.5, 40, -22); item('rivet-2', 'rivet', -43, 48, -22); item('rivet-3', 'rivet', 31.5, 0, -0.5);
item('own-line', 'own-line', -21.6, 8, -8.8);

// ───── 8. The middle. He sits on the winch and has grown into it.
pad(-15, -15, 15, 15, 0, 'stone', THICK); const OCT = [[-15, -10], [-10, -15], [10, -15], [15, -10], [15, 10], [10, 15], [-10, 15], [-15, 10]];
for (const [i, [x, z]] of OCT.entries()) { const [X, Z] = OCT[(i + 1) % 8]; if (i === 7) { wall(-15.4, 10, -15.4, -10.2, 0, 6.6, { ...SHAFT, gaps: [[0.4, 3.6, 4]] }); continue; } if (i === 3) { wall(15.4, -10.2, 15.4, 10.2, 0, 6.6, { ...SHAFT, gaps: [[8.6, 11.8, 4]] }); continue; } wall(x, z, X, Z, 0, 6.6, SHAFT); }
for (const [a, b, c, d] of [[-15.8, -15.8, 15.8, -8], [-15.8, 8, 15.8, 15.8], [-15.8, -8, -8, 8], [8, -8, 15.8, 8]]) pad(a, b, c, d, 7, 'roof', { thick: 0.4 });
foe('gatherer', 'gatherer', 0, 0, 0, 270, { room: 'high-middle' }); for (const [i, [x, z]] of [[-9, -6], [-9.6, 1], [9, -7], [10.4, 3.4], [-3, 11], [4, -11]].entries()) tied(`other-${i + 1}`, x, 0, z, 5.9, { out: [Math.max(-6.5, Math.min(6.5, x)), Math.max(-6.5, Math.min(6.5, z))] });
// On the rim two who went over it were caught, and tied to it: far apart, not at one height.
tied('rim-1', -18.4, 26, -75.2, 6.5); tied('rim-2', 46.8, 26, -75, 10.5);
t.room('middle', 'gatherer', [[-14.6, -9.8], [-9.8, -14.6], [9.8, -14.6], [14.6, -9.8], [14.6, 9.8], [9.8, 14.6], [-9.8, 14.6], [-14.6, 9.8]], -1, 7, [{ a: [-15.4, 6.4], b: [-15.4, 9.6], y0: 0, y1: 4 }, { a: [15.4, -1.6], b: [15.4, 1.6], y0: 0, y1: 4 }]);
// One rope goes out from under him and on, through a hole in the floor of the city, down to those who hold it.
pad(15, -3, 32, 3, 0, 'stone', THICK); wall(15.8, -3, 38, -3, 0, 5, SHAFT); wall(15.8, 3, 38, 3, 0, 5, SHAFT); wall(38, -3, 38, 3, 0, 5, SHAFT); pad(15.8, -3.4, 38.4, 3.4, 5, 'roof'); wall(32, -3, 32, -0.2, 0, 0.35, { look: 'beam', t: 0.3 }); wall(32, 0.2, 32, 3, 0, 0.35, { look: 'beam', t: 0.3 }); cliff(31.4, -3, 31.4, 3, -3, 0, 0.8); sign('look-tautrope', 31, 0, 0, 90); t.data.signs.at(-1).when = ['high-gatherer']; block(34.9, -0.12, 35.15, 0.12, -100, 100.1, 'rope');

// ───── The bottom of the pan, for whoever looks over a railing or up from the plain; and the white roofs between the ways.
for (const [a, b, c, d] of [[-46, -74.8, 46, -60], [-64, -60, 64, -3.6], [-64, 3.6, 64, 60], [-46, 60, 46, 75], [-64, -3.6, 32, 3.6], [38, -3.6, 64, 3.6], [-78, -46, -64, 46], [64, -46, 78, 46], [59.6, -78.4, 78.4, -55.6]]) pad(a, b, c, d, -1.2, 'roof', { thick: 2 });
for (const [a, b, c, d, h] of [[-64, -50, -52, -20, 30], [-70, -12, -50, 14, 36], [-60, 22, -36, 44, 41], [-30, 26, -8, 50, 44], [-20, 54, 12, 70, 34], [20, 40, 44, 58, 38], [24, -18, 40, -4.4, 34], [46, -44, 62, -24, 30], [48, -14, 70, 6, 24], [30, 22, 52, 36, 30], [58, 24, 74, 40, 24], [61, -55.2, 77, -46, 21]]) block(a, b, c, d, -1, h, 'house');

// ───── What one is to hear (sound/README.md). One family after the other wishes a good morning through its ceiling.
const air = (what, x, y, z, r) => t.data.airs.push({ air: what, at: [x, y, z], r });
air('air-court', 25, 36, -52, 19); air('air-dome', 0, 52, 0, 22); for (const y of [44, 32, 20, 10]) air('air-ropes', 0, y, 0, 15);
air('morning', -36, 27, -62, 5); air('morning-light', -12, 31, -62, 5); air('morning', 34, 41, -29, 6); air('morning', 6, 45, -29, 6); air('morning', -36, 49, -30, 6); air('morning-lost', -18, 49, -30, 5);

// ───── What one is to see.
sight([37.2, 27.7, -79.4], [270, -80, -200], 'the Weighing Gate, from the rim');
sight([-15, 51.7, 14], [0, 60, 2], 'all the ropes, from the lamp under the dome');
sight([31.5, 1.7, 0.8], [80, -92, 0.8], 'the plain, where the taut rope goes out');

// Every ring, with or without somebody at the end of a rope.
for (const [i, p] of t.data.rings.entries()) prop('p-ring', ...p, (i * 67) % 360);

t.soffits(['p-higharch', 'p-highround']);
// The rest of the two roofs with a hole for a mat in them: the board over the hole is laid by `mat`. Last, so that no floor of an old save changes its number.
for (const [x0, x1, z0, z1, a, b, y] of [[-52, -46, -61.8, -58, -50.2, -47.8, 32], [-22, -2, -62.2, -58, -17.2, -14.8, 36]]) { const end = z0 + 2.4; pad(x0, z0, a, end, y, 'stone', SLAB); pad(b, z0, x1, end, y, 'stone', SLAB); pad(x0, end, x1, z1, y, 'stone', SLAB); }

// ───── To its place in the world.
{
  const [X, Y, Z] = AT, r = (v) => Math.round(v * 1000) / 1000, p3 = (p) => [r(p[0] + X), r(p[1] + Y), r(p[2] + Z), ...p.slice(3)], p2 = (p) => [r(p[0] + X), r(p[1] + Z)], h = (o) => { o.y0 = r(o.y0 + Y); o.y1 = r(o.y1 + Y); }, d = t.data;
  for (const f of d.floors) f.p = f.p.map(([x, z, y]) => [r(x + X), r(z + Z), r(y + Y)]);
  for (const w of d.walls) { w.a = p2(w.a); w.b = p2(w.b); h(w); }
  for (const key of ['rests', 'foes', 'items', 'people', 'doors', 'signs', 'props', 'lamps', 'ropes', 'airs']) for (const o of d[key]) { o.at = p3(o.at); if (o.guide) o.guide = p3(o.guide); if (o.side) o.side = p3(o.side); if (o.patrol) o.patrol = o.patrol.map(p3); }
  for (const r of d.ropes) if (r.out) r.out = p2(r.out);
  for (const l of d.links) { l.low = p3(l.low); l.high = p3(l.high); } d.rings = d.rings.map(p3);
  for (const o of d.rooms) { o.p = o.p.map(p2); h(o); for (const m of o.mist) { m.a = p2(m.a); m.b = p2(m.b); h(m); } }
  for (const s of d.sights) { s.from = p3(s.from); s.to = p3(s.to); }
}
// The bridge meets the street's west window; the basket from the plain (map/areas/field.mjs) comes up among the coils of rope.
t.data.ways = [{ to: 'field', at: [-197.6, 126, -65] }];
t.data.seams = [{ to: 'street', a: [-54, 14.5], b: [-54, 17.5], y0: 92, y1: 95.4, near: 24 }];
export default t.data;
