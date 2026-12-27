// The Dropfields, second area (docs/FIELD.md). x east, z north, the plain at y 0. A wide and empty place under the edge of the high pan:
// what grew heavy up there falls here. One walks round the heap once: along its north side through doors and rooms without walls, over
// it or under it back to the east, down its south side to where things fall, west to the rope, and a long straight path home to the pit.
//
//   x -84 ..  -46, z -34 .. 30   porch, first lamp, the chairs. The gable stands on the bank to the west and falls towards the lamp
//   x -112 .. -84, z   4 .. 46   the field of doors
//   x -160 .. -112, z  6 .. 46   the homes without walls, right and left of a lane that runs west
//   x -146 .. -90, z -36 ..  2   the heap: decks at y 3 and boards above, floor at y -1 below, top at y 7, the gable at y 4
//   x -164 .. -92, z -84 .. -37  where things fall
//   x -206 .. -168, z -82 .. -42 the rope and the household
//   x -198 .. -24, z -114 .. -110 the path, straight east, at last down to y -10 and to the low door of the pit
import { area } from '../build.mjs';

const t = area('field', ['gate', 'pillar', 'high']);
const { pad, slope, wall, walls, low, block, foe, item, person, prop, sight, sign } = t;
const THICK = { thick: 1 }, EARTH = { look: 'earth', t: 0.8 }, falls = t.data.falls = [];
/** The same numbers every time, or the map would be another one after each run. */
let dice = 7; const roll = () => (dice = dice * 16807 % 2147483647) / 2147483647, r2 = (v) => Math.round(v * 100) / 100;
/** A chair wherever somebody left it: it looks where it looks, and about half of them have fallen over, to one side or the other. */
const seats = [], seat = (x, z, y = 0, least = 0.95) => { if (seats.some((q) => q[2] === y && Math.hypot(q[0] - x, q[1] - z) < least)) return false; seats.push([x, z, y]); const down = roll() < 0.5 ? (roll() < 0.5 ? 90 : -90) : 0; prop('p-chair', r2(x), down ? y + 0.31 : y, r2(z), Math.floor(roll() * 360), 1, down); return true; };
/** Tipped chairs pushed together: they stop the feet and not the eye. No two alike, and no row: here three in a heap, there one that rolled away. */
const tangle = (x0, z0, x1, z1, y = 0, wide = 0.75) => { const l = Math.hypot(x1 - x0, z1 - z0), ux = (x1 - x0) / l, uz = (z1 - z0) / l; for (let u = 0.3; u < l - 0.2; u += 0.45 + roll() * 0.75) { const v = (roll() - 0.5) * 2 * wide; seat(x0 + ux * u - uz * v, z0 + uz * u + ux * v, y, 0.7); } };
/** `out`: to which side the plain goes on, and more of them stand about there, fewer the farther one looks. */
const chairs = (x0, z0, x1, z1, out = 0) => {
  wall(x0, z0, x1, z1, 0, 1.1, { look: 'unseen', t: 0.9 }); tangle(x0, z0, x1, z1);
  if (out) for (let x = Math.min(x0, x1) + 1, end = Math.max(x0, x1); x < end; x += 0.8 + roll() * 2.6) seat(x, z0 + out * (1.6 + roll() * roll() * 13), 0, 1.3);
};
/** Furniture heaped up solid, from y0 to y1. */
/** Something long and thin that lies on the plain, from point to point: a cord, a trodden path. A path is so wide that its pieces have to go on
 *  a little round the bends; each second one lies a hair higher. */
const line = (points, wide, look, y = 0.03) => points.slice(1).forEach(([x1, z1], i) => { const [X, Z] = points[i], l = Math.hypot(x1 - X, z1 - Z), m = wide > 0.3 ? 0.13 / l : 0, x0 = X - (x1 - X) * m, z0 = Z - (z1 - Z) * m; x1 += (x1 - X) * m; z1 += (z1 - Z) * m; const y0 = y + (m ? i % 2 * 0.004 : 0), k = wide / 2 / Math.hypot(x1 - x0, z1 - z0), u = (z1 - z0) * k, v = (x0 - x1) * k; t.floor([[x0 + u, z0 + v, y0], [x1 + u, z1 + v, y0], [x1 - u, z1 - v, y0], [x0 - u, z0 - v, y0]], look, { thick: 0.05 }); });
const heap = (x0, z0, x1, z1, y0, y1) => block(x0, z0, x1, z1, y0, y1 - y0, 'heap');
/** A heap whose upper edge goes up and down: from end to end in pieces, each of its own height. `cuts`: where one ends and the next begins. */
const ragged = (x0, z0, x1, z1, y0, cuts, tops) => tops.forEach((y1, i) => heap(i ? cuts[i - 1] : x0, z0, cuts[i] ?? x1, z1, y0, y1));
/** The same for a bank of it: pieces of twelve metres or so, between 0.85 and 1.35 of the height. */
const bank = (x0, z0, x1, z1, y0, high, t = 2) => { const n = Math.max(1, Math.round(Math.hypot(x1 - x0, z1 - z0) / 12)), of = [1.1, 0.88, 1.28, 0.96, 1.18, 0.85, 1.35, 1.02], s = Math.abs(Math.round(x0 + z0 * 3)), at = (a, b, i) => Math.round((a + (b - a) * i / n) * 100) / 100; for (let i = 0; i < n; i++) wall(at(x0, x1, i), at(z0, z1, i), at(x0, x1, i + 1), at(z0, z1, i + 1), y0, Math.round(high * of[(s + i) % 8] * 100) / 100, { look: 'heap', t }); };
/** Something that falls: where it lands, how wide its shadow gets. */
const drop = (n, x, z, r, more = {}) => falls.push({ id: 'field-' + n, at: [x, 0, z], r, ...more });

// ───── The plain. Larger than one can walk: beyond the rows of chairs there are more chairs.
pad(-230, 0, -45, 75, 0, 'earth', THICK); pad(-230, -28, -146, 0, 0, 'earth', THICK); pad(-146, -28, -136, -20, 0, 'earth', THICK); pad(-146, -15, -136, 0, 0, 'earth', THICK); pad(-104, -28, -45, 0, 0, 'earth', THICK); pad(-230, -110, -45, -28, 0, 'earth', THICK);
pad(-230, -114, -70, -110, 0, 'earth', THICK); pad(-230, -160, -34, -114, 0, 'earth', THICK); pad(-45, -110, -34, -28, 0, 'earth', THICK);

// ───── 1. Under the west gate. A roof, a lamp, and nobody on any of the chairs.
wall(-45, -36, -45, 34, 0, 26, { look: 'cliff', t: 2, gaps: [[34, 38, 4.4]] }); for (const z of [-36, 34]) wall(-45, z, -34.6, z, 0, 25.96, { look: 'cliff', t: 1.2 }); /* and its ends, back to the tower */ pad(-57, -6, -46, 6, 0.06, 'stone', { thick: 0.3 }); // Half of the roof is left: a wardrobe came down on the rest. So the first thing one sees from the lamp is where it came from.
pad(-52.6, -6.4, -45.6, 6.4, 5.4, 'roof'); block(-56.9, 4.9, -55.9, 5.9, 0, 4.2, 'pillar'); block(-56.9, -5.9, -55.9, -4.9, 0, 1.1, 'pillar'); for (const z of [-5.4, 5.4]) block(-52.4, z - 0.5, -51.4, z + 0.5, 0, 5.4, 'pillar');
block(-60, -4.8, -57.9, -3.7, 0.08, 0.6, 'wardrobe'); wall(-46.2, -6, -46.2, 6, 0, 5.4, { t: 0.6, gaps: [[4, 8, 4.4]] });
t.rest('porch', -50, 0.06, 3, 270, [-48.9, 0.06, 1.95, 290]);
// The plain of the chairs. Each is tipped back as one tips a chair to look up, and each its own way: whoever sat there came and went alone.
for (const [x, z] of [[-62, 9], [-65, 13], [-69, 8], [-63, 19], [-72, 16], [-76, 21], [-67, 24], [-79, 12], [-74, 3], [-61, -9], [-66, -14], [-71, -19], [-62, -22], [-77, -26], [-69, -28], [-58, -28], [-80, 1], [-55, 17], [-53, 25], [-55, -16]]) { block(x - 0.35, z - 0.35, x + 0.35, z + 0.35, 0, 0.8, 'chair'); seat(x, z); }
person('boaster', 'boaster', -72, 0, -7, 80); t.body(-72, 0, -7, 80, 0.7, -0.4, 0.3, 1.3);
sign('look-chairs', -59, 0, 4.5, 270); sign('board-shadow', -64, 0, 2, 90);
chairs(-46, 30, -84, 30, 1); chairs(-46, -34, -88, -34, -1);
// The first thing that falls does so where nobody can stand, and everybody looks.
drop('first', -80, 38, 2.4, { first: true });

// ───── 2. The doors. Each stands by itself. One can go round every one of them, and nobody who lives here does.
chairs(-84, 30, -84, 46); chairs(-84, 46, -160, 46, 1);
{
  const leaf = (x, z, yaw, wide = 1.1) => { const c = Math.cos(yaw / 57.29578) * wide / 2, s = Math.sin(yaw / 57.29578) * wide / 2; wall(x - c, z + s, x + c, z - s, 0, 2.3, { t: 0.16, look: 'leaf' }); };
  // In rows as in a street: the way runs west between them, and they face it from both sides, a little askew.
  for (let i = 0; i < 6; i++) for (let k = 0; k < 6; k++) {
    const x = -87.5 - i * 4.3 - (k % 2) * 1.5, z = 8 + k * 7 + ((i * 5 + k * 3) % 4) * 0.7;
    if (Math.abs(x + 98) < 3.4 && z > 14 && z < 33) continue;
    leaf(x, z, ((i * 37 + k * 53) % 9) * 5 - 20);
  }
  for (let i = 0; i < 14; i++) leaf(-70 - i * 7.3, 50 + (i * 11 % 17), (i * 41) % 160);
}
// Four wardrobes side by side. Three are shut.
// Wherever one of those that are not empty stands, real ones stand about it, three or four of them, and never is it the first that one sees.
for (const z of [22.4, 23.7, 26.3]) block(-98.3, z - 0.55, -97.7, z + 0.55, 0, 2.1, 'wardrobe');
foe('shut-1', 'shutin', -98, 0, 25, 89);
foe('shut-2', 'shutin', -107.2, 0, 42.6, 178); block(-105.95, 41.6, -104.85, 42.2, 0, 2.1, 'wardrobe'); block(-104.25, 42.5, -103.15, 43.1, 0, 2.1, 'wardrobe'); block(-112.15, 41.9, -111.05, 42.5, 0, 2.1, 'wardrobe'); block(-109.7, 41.4, -108.5, 42, 0, 2.1, 'unseen'); prop('p-wardrobe-open', -109.1, 0, 41.7, 180); wall(-110.8, 41, -111.2, 40.2, 0, 2, { t: 0.08, look: 'leaf' }); item('rivet-1', 'rivet', -110.4, 0, 43.6);
sign('look-wardrobe', -108.8, 0, 40.4, 180); sign('look-mat', -88.4, 0, 24, 90); pad(-88.9, 23.4, -87.9, 24.6, 0.04, 'mat', { thick: 0.04 });
item('tomato', 'tomato', -86.4, 0, 33); item('doorbell', 'doorbell', -104.8, 0, 11.6); item('casement', 'casement', -91.6, 0, 43.6); item('crumbs-6', 'crumb', -109.6, 0, 6.2, { count: 4 });
// The one that is locked stands in the side of the heap. Behind it steps go down among the legs of the furniture.
t.door('larder', -113, 1.2, -111, 1.2, 0, 2.4, null, { key: 'house-keys' });

// ───── 3. The homes. Right and left of a lane three bedrooms each; what is inside a mat's edge has been swept.
{
  const mat = (x0, z0, x1, z1) => pad(x0, z0, x1, z1, 0.05, 'wood', { thick: 0.2 });
  for (const [i, x] of [-121, -130, -139].entries()) {
    mat(x - 4, 30, x + 4, 42); mat(x - 4, 9, x + 4, 21);
    block(x - 3.4, 38, x - 1.4, 41, 0.05, 0.6, 'bed'); block(x - 3.4, 10, x - 1.4, 13, 0.05, 0.6, 'bed');
    block(x + 1.4, 40.6, x + 3.4, 41.6, 0.05, 2, 'wardrobe'); block(x + 1.4, 9.4, x + 3.4, 10.4, 0.05, i === 1 ? 0.9 : 2, 'wardrobe');
  }
  // The kitchen and the good room lie across the end of the lane.
  mat(-157, 16, -146, 36); block(-153, 24, -150, 27.6, 0.05, 0.8, 'table');
  for (const [x, z] of [[-153.8, 25], [-153.8, 27], [-149.2, 24.6], [-149.2, 27]]) block(x - 0.3, z - 0.3, x + 0.3, z + 0.3, 0.05, 0.8, 'chair');
  block(-156.8, 18, -155.8, 23, 0.05, 1, 'counter'); for (let i = 0; i < 9; i++) block(-156.7, 27.4 + i * 0.9, -156.1, 28 + i * 0.9, 0.05, 1.1 + (i * 7 % 4) * 0.35, 'clock');
}
// Two of them have a mirror. There is no glass in it: one sees the plain.
for (const [x, z, yaw] of [[-126.6, 34.5, 270], [-142.4, 16, 90]]) { block(x - 0.15, z - 0.35, x + 0.15, z + 0.35, 0.05, 1.75, 'mirror'); prop('p-mirror', x, 0.05, z, yaw); }
item('gown-head', 'gown-head', -118.8, 0.05, 38.4); item('gown-body', 'gown-body', -127.8, 0.05, 38.4); item('gown-arms', 'gown-arms', -118.8, 0.05, 12.6); item('gown-legs', 'gown-legs', -127.8, 0.05, 12.6);
// Right third bed. Under the left third there is nothing.
item('keys', 'house-keys', -139.8, 0.05, 39.4); item('letter-up', 'letter-up', -141.4, 0.05, 37.2); item('jam', 'jam', -155.2, 0.05, 20.4);
sign('board-ours', -114.6, 0, 24.4, 90); sign('look-table5', -148.4, 0.05, 25.8, 90); sign('look-marks', -146.4, 0.05, 32.4, 90); wall(-146, 31.4, -146, 33.4, 0.05, 2.7, { t: 0.14, look: 'leaf', gaps: [[0.2, 1.8, 2.45]] }); sign('look-clocks', -155.4, 0.05, 31.6, 90);
// Behind the clocks lies the hand of one that is not among them. One sees it between two of them, and goes round their north end for it.
item('minute-hand', 'minute-hand', -158.4, 0, 30.85); block(-159.9, 26.4, -156.9, 27.2, 0, 1.9, 'wardrobe'); sight([-147, 1.75, 30.85], [-158.4, 0.6, 30.85], 'the minute hand, between two clocks');
chairs(-160, 46, -160, -34);

// ───── 4. The heap. Light, one goes over it by the boards; heavy, one learns what is under them.
// Its sides.
ragged(-146, -4, -125, 2, -1, [-143.4, -127.4], [6.8, 8, 9.2]); ragged(-143.4, -3.4, -127.4, 1.4, 8, [-140, -131], [10.1, 11.4, 12.6]); ragged(-140, -2.8, -131, 0.8, 11.4, [-136.6], [13.3, 15.4]); heap(-125, -4, -120, 2, -1, 2.6); heap(-120, -4, -113.4, 2, -1, 8.4); heap(-113.4, -4, -110.6, 2, 2.4, 6.8); heap(-110.6, -4, -109, 2, -1, 6.4); heap(-125, 0.4, -120, 2, 2.6, 6.2);
heap(-109, -4, -99, 2, -1, 6.7); ragged(-104, -12, -90, -4, -1, [-99.4, -94.6], [6.2, 7.6, 5.5]); ragged(-99, -4, -88, 2, 0, [-93.6], [6.4, 4.6]);
ragged(-146, -36, -126, -20, -1, [-139.4, -132.6], [6.7, 5, 7.4]); ragged(-126, -36, -107, -28, -1, [-119.4, -113], [4.7, 3.4, 4]); ragged(-107, -36, -97, -28, -1, [-102], [4.4, 4.2]);
heap(-146, -15, -134, -12, -1, 4.6); heap(-146, -6, -134, -4, -1, 5.2); ragged(-146, -20, -136, -15, 2.4, [-141.4], [7.1, 5.7]);
// The foot of the heap, where the ways part: up over it, or in under it.
person('measurer', 'measurer-field', -150, 0, -3, 300); t.body(-150, 0, -3, 300, 0.7, -0.3, 0.3, 1.7, { door: 'left-measurer-field' });
// Her cord, once round the heap: both ends lie at her feet. In the south the heap has grown over it since; the gable will come down on it.
line([[-149.4, -3.8], [-147.6, 4], [-85, 4], [-85, -38], [-150.6, -38], [-150.6, -4]], 0.12, 'cord');
slope(-146, -12, -140, -6, 0, 3, 'e', 'steps', { thick: 0.8 }); pad(-140, -12, -134, -6, 3, 'junk', { thick: 0.6 }); wall(-134.2, -12, -134.2, -6, -1, 3.4, { look: 'heap', t: 0.6 });
slope(-146, -20, -136, -15, -1, 0, 'w', 'earth', THICK);
bank(-160, -35, -146, -35, 0, 5);
// Round the corner, away from the way: three of them have found a new place to look.
foe('rum-10', 'rummager', -156, 0, -28, 90); foe('rum-11', 'rummager', -153, 0, -30.4, 0); foe('rum-12', 'rummager', -157.6, 0, -31, 45); item('rivet-2', 'rivet', -158.4, 0, -32.8); item('crumbs-4', 'crumb', -148.4, 0, -32.6, { count: 5 });
foe('shut-4', 'shutin', -158.8, 0, -17, 91); block(-158.5, -13.45, -157.9, -12.35, 0, 2.1, 'wardrobe'); block(-158.7, -21.75, -158.1, -20.65, 0, 2.1, 'wardrobe'); block(-158.9, -15.6, -158.3, -14.5, 0, 2.1, 'wardrobe'); block(-158.9, -19.6, -158.3, -18.5, 0, 2.1, 'wardrobe');
sign('board-planks', -139.2, 3, -6.8, 135);
// Below: the floor of the rummagers.
pad(-136, -28, -104, 0, -1, 'earth', THICK);
// Above: boards laid from one heap to the next. The first three hold whoever is not laden; the fourth gives.
const board = (x0, z0, x1, z1, bears) => pad(x0, z0, x1, z1, 3, 'planks', { thick: 0.2, bears }), stand = (x0, z0, x1, z1) => { pad(x0, z0, x1, z1, 3, 'junk', { thick: 0.6 }); heap(x0 + 0.5, z0 + 0.5, x1 - 0.5, z1 - 0.5, -1, 2.5); };
board(-134, -10, -130, -8.6, 1); stand(-130, -11, -127.4, -7.4); board(-127.4, -10, -123.4, -8.6, 1); stand(-123.4, -11, -120, -7.4);
board(-122.4, -15, -121, -11, 1); stand(-123.4, -18.6, -120, -15); board(-120, -17.6, -115.2, -16.2, 0); stand(-115.2, -19, -112.4, -14.6); board(-112.4, -17.6, -107.6, -16.2, 0);
// To the side: a hollow of the north bank, and a shelf to the south.
board(-122.4, -7.4, -121, -4, 0); pad(-125, -4, -120, 0.4, 3, 'junk', { thick: 0.6 }); item('rivet-3', 'rivet', -124, 3, -0.6);
board(-114.5, -23.2, -113.1, -19, 0); stand(-116, -26, -111.4, -23.2); item('crumbs-1', 'crumb', -112.2, 3, -25.2, { count: 6 });
// Where the way goes close by a face of the heap, single things stick out of it, wedged in as they fell: they break its straight edge.
for (const [what, x, y, z, yaw, lean] of [
  ['wardrobe', -132.7, 4.4, -4.4, 172, 74], ['chair', -130.6, 6.3, -4.5, 200, 105], ['chair', -129.2, 4.2, -4.45, 150, -62], ['chair', -127.9, 5.6, -4.5, 215, 160], ['wardrobe', -126.4, 6.3, -4.35, 190, -16],
  ['chair', -138.4, 4.6, -5.95, 165, 98], ['chair', -135.3, 4.8, -5.9, 205, -40], ['chair', -136.8, 4.1, -12.1, 20, 75],
  ['chair', -107.2, 5.2, -4.1, 160, -100], ['chair', -105.3, 6, -4.05, 210, 35], ['wardrobe', -116.4, 5.2, -4.4, 184, 63], ['chair', -118.6, 6.6, -4.5, 145, 120],
  // Beside the landing and along the boards, where one passes within a step of it: tall things too, from the foot of the face to over its edge.
  ['leaf', -137.2, 3.1, -6.1, 178, -14], ['clock', -139.1, 3.2, -6.2, 186, 26], ['mirror', -135.2, 4.4, -6.05, 172, -34], ['wardrobe', -138.7, 3.1, -12.05, 8, -22], ['leaf', -135.2, 3, -12, 4, 17], ['chair', -139.7, 4.4, -12.1, 30, 150], ['clock', -137, 3.7, -11.95, 354, -63],
  ['leaf', -131.4, 3.1, -4.15, 176, 19], ['table', -128.9, 5.2, -4.2, 180, 84], ['clock', -125.5, 3.3, -4.2, 170, -31], ['leaf', -119.5, 3, -4.1, 183, -16], ['mirror', -114.6, 3.4, -4.1, 176, 38], ['clock', -108.6, 3.6, -4.1, 190, 33], ['wardrobe', -106.3, 3.6, -4, 176, -81],
]) prop('p-' + what, x, y, z, yaw, 1, lean);
// What has slid down the banks round the place where the household lies stands and lies at their feet: no bank ends in one straight line.
for (const [what, x, y, z, yaw, lean] of [
  ['chair', -201.4, 0.1, -80.85, 20, 62], ['wardrobe', -198.3, -0.1, -80.95, 6, -21], ['leaf', -193.6, 0, -80.9, 356, 24], ['chair', -181.3, 0.3, -80.85, 340, 118], ['mirror', -177.6, 0, -80.9, 4, -28], ['chair', -171.8, 0.1, -80.85, 25, -70],
  ['clock', -200.7, 0, -43.1, 186, 27], ['chair', -195.2, 0.2, -43.15, 160, -95], ['leaf', -188.4, 0, -43.1, 183, -19], ['chair', -182.1, 0.1, -43.15, 205, 66], ['wardrobe', -174.9, -0.1, -43.05, 176, 18],
  ['chair', -204.85, 0.1, -75.7, 110, 64], ['leaf', -204.9, 0, -67.2, 87, -22], ['chair', -204.85, 0.3, -58.3, 75, 124], ['wardrobe', -204.95, -0.1, -50.4, 94, 20],
  ['chair', -169.15, 0.1, -77.3, 250, -66], ['clock', -169.1, 0, -69.4, 272, 29], ['leaf', -169.1, 0, -54.6, 268, -17], ['chair', -169.15, 0.2, -46.8, 290, 97],
]) prop('p-' + what, x, y, z, yaw, 1, lean);
// The far side of the boards, and from there the top.
pad(-107.6, -20, -104, -12, 3, 'junk', { thick: 0.6 }); wall(-104.2, -20, -104.2, -12, -1, 3.4, { look: 'heap', t: 0.6 });
slope(-108, -12, -104, -4, 3, 7, 'n', 'steps', { thick: 1.2 }); for (let i = 0; i < 4; i++) heap(-108.4, -12 + i * 2, -104, -10 + i * 2, -1, 2.45 + i); pad(-109, -4, -99, 1.4, 7, 'junk', { thick: 0.6 });
low(-109, 1.4, -99, 1.4, 7, { look: 'unseen' }); tangle(-108.6, 1.4, -99.2, 1.4, 7, 0.25); wall(-109, -4, -109, 1.4, 7, 2.6, { look: 'heap', t: 0.8 }); low(-99, -4, -99, 1.4, 7, { look: 'unseen' }); tangle(-99, -3.6, -99, 1, 7, 0.25); low(-104, -4, -99, -4, 7, { look: 'unseen' }); tangle(-103.8, -4, -99.4, -4, 7, 0.25); low(-108, -12, -108, -4, 3, { look: 'heap' });
pad(-101.4, -1.6, -99.6, 0.6, 7.45, 'junk', { thick: 0.6 }); item('star', 'beam-star', -100.4, 7.45, -0.4);
person('ahead', 'ahead-field', -107.4, 7, 0, 140); t.body(-107.4, 7, 0, 140, 0.8, -0.23, 1, 1, { door: 'left-ahead-field' }); item('notches', 'notch-board', -105.6, 7, 0.6);
// Who looks up hears the boards. The others do not look up.
foe('catch-1', 'catcher', -118, -1, -11, 270);
foe('rum-1', 'rummager', -126, -1, -14, 200, { patrol: [[-126, -1, -14], [-131, -1, -8], [-131, -1, -16]] }); foe('rum-2', 'rummager', -124.6, -1, -16.4, 100, { patrol: [[-124.6, -1, -16.4], [-117.6, -1, -20], [-124, -1, -22]] });
foe('rum-3', 'rummager', -110, -1, -21, 20, { patrol: [[-110, -1, -21], [-109, -1, -10.6], [-117, -1, -7]] }); foe('rum-4', 'rummager', -118, -1, -24.6, 60); foe('rum-5', 'rummager', -110, -1, -13, 180); foe('rum-6', 'rummager', -131, -1, -7, 90);
sign('look-wanted', -132.6, -1, -18.6, 45); item('pillow-1', 'pillow', -125.2, -1, -26); item('pillow-2', 'pillow', -117.4, -1, -5); item('thimble', 'thimble', -119.2, -1, -27); item('crumbs-2', 'crumb', -133, -1, -5, { count: 4 });
// Behind the locked door: steps down, and in the corner the best thing down here.
slope(-113, -3, -111, 0, -1, 0, 'n', 'steps', { thick: 0.4 }); pad(-113, 0, -111, 0.9, -0.03, 'earth', { thick: 0.87 }); item('coat-stand', 'coat-stand', -112, -1, -5.4); 
// The umbrella: one sees it from the boards, and has to go down for it.
item('umbrella', 'umbrella', -119, -1, -20.6); sight([-117.4, 4.9, -16.9], [-119, -0.6, -20.6], 'the umbrella, from the boards');
// Out of the dark again, to the place where both ways meet.
slope(-106, -28, -96, -24, -1, 4, 'e', 'steps', { thick: 0.8 }); heap(-104, -24, -96, -22, -1, 5.4);

// ───── 5. The gable. The only wall of a house on the whole plain, with a window in it, and nothing behind.
slope(-104, -20, -102, -12, 3, 4, 'e', 'steps', { thick: 0.8 }); pad(-102, -22, -96, -12, 4, 'junk', THICK); pad(-96, -28, -90, -12, 4, 'junk', THICK); pad(-90, -21.2, -89.4, -12.8, 4, 'junk', { thick: 0.9 }); // up to the leaf of the gable: nobody may step in between
wall(-89.4, -36, -89.4, -21.2, -1, 4.6, { look: 'heap', t: 1.2 }); wall(-89.4, -21.2, -89.4, -12.8, -1, 4, { look: 'heap', t: 1.2 }); wall(-89.4, -12.8, -89.4, 2, -1, 4.6, { look: 'heap', t: 1.2 }); wall(-89.4, -36, -89.4, -29, 3.6, 3, { look: 'heap', t: 1.2 }); wall(-89.4, -29, -89.4, -21.2, 3.6, 5, { look: 'heap', t: 1.2 }); wall(-89.4, -12.8, -89.4, -8.4, 3.6, 4.4, { look: 'heap', t: 1.2 }); wall(-89.4, -8.4, -89.4, -4, 3.6, 3, { look: 'heap', t: 1.2 });
t.door('gable', -89.4, -21.2, -89.4, -12.8, 3.6, 9.4, [-91, 4, -17]); t.data.walls.at(-1).y0 = 3;
slope(-90, -21, -81, -13, 0, 4, 'w', 'plaster', { thick: 0.4, door: 'field-gable' });
foe('shut-3', 'shutin', -90.9, 4, -25.4, 271); block(-91.3, -27.8, -90.7, -26.7, 4, 2.1, 'wardrobe'); block(-91.0, -24.1, -90.4, -23, 4, 2.1, 'wardrobe'); block(-95.8, -23.45, -95.2, -22.35, 4, 2.1, 'wardrobe'); block(-98.75, -21.8, -97.65, -21.2, 4, 2.1, 'wardrobe'); item('crumbs-3', 'crumb', -100.8, 4, -20.8, { count: 5 });
// Down on the other side.
slope(-96, -36, -90, -28, 0, 4, 'n', 'steps', { thick: 0.8 }); wall(-96.4, -36.4, -96.4, -28, 0, 4.2, { look: 'heap', t: 0.8 });

// ───── 6. Where things fall. Flat, and nothing to hide behind.
bank(-164, -36.6, -96.4, -36.6, 0, 2.75, 1.6); bank(-90, -86, -90, -36, 0, 4.4); wall(-166, -85, -90, -85, 0, 4, { look: 'earth', t: 1.6 });
bank(-165, -86, -165, -66, 0, 4); bank(-165, -58, -165, -36, 0, 4);
for (const [x, z] of [[-108, -58], [-127, -70], [-145, -52]]) { block(x - 2.6, z - 2, x + 2.6, z + 2, 0, 0.9, 'bed'); }
// What came down long ago and has not been carried off: taller than a man, so that one never sees the whole place at once, and has something
// to stand behind. None of it lies where things fall now.
block(-120.6, -62.6, -117.6, -61.2, 0, 3, 'wardrobe'); block(-134.4, -50.6, -132, -48.8, 0, 2.7, 'heap'); block(-147.4, -76.6, -144.6, -76, 0, 3.4, 'bed'); block(-103.6, -51.2, -102.2, -49.8, 0, 3.6, 'clock'); block(-122.6, -78.4, -119.8, -76.4, 0, 2.6, 'heap');
drop('fall-1', -108, -58, 2.4); drop('mattress-2', -127, -70, 2.4); drop('clock-3', -145, -52, 2.4); drop('fall-4', -117, -46, 2); drop('mattress-5', -136, -61, 2); drop('fall-6', -154, -70, 2.2);
foe('catch-2', 'catcher', -113, 0, -62, 30); foe('catch-3', 'catcher', -131, 0, -65, 200); foe('catch-4', 'catcher', -141, 0, -56, 120);
foe('catch-5', 'catcher', -156, 0, -58, 80); foe('shut-5', 'shutin', -163.6, 0, -76, 90); block(-163.7, -71.95, -163.1, -70.85, 0, 2.1, 'wardrobe'); block(-163.8, -80.95, -163.2, -79.85, 0, 2.1, 'wardrobe'); block(-164, -79, -163.4, -77.9, 0, 2.1, 'wardrobe'); block(-164, -74.6, -163.4, -73.5, 0, 2.1, 'wardrobe');
foe('rum-7', 'rummager', -104, 0, -78, 90, { patrol: [[-104, 0, -78], [-120, 0, -79], [-112, 0, -72]] }); foe('rum-8', 'rummager', -106.5, 0, -80, 60); foe('rum-9', 'rummager', -101.6, 0, -76.6, 200);
sign('look-mattress', -111.6, 0, -56, 90); sign('board-cup', -97.6, 0, -44, 200); sign('board-missing', -126, 0, -43, 180); sign('board-morning', -150, 0, -66, 100);
block(-141.2, -42.2, -138.6, -41.3, 0, 0.8, 'clock'); item('pendulum', 'pendulum', -139.8, 0, -43.6); item('rivet-4', 'rivet', -162.6, 0, -82.6); item('crumbs-5', 'crumb', -162, 0, -39, { count: 6 });
// The movers' case: it came down on one side, and that side is out. What it held lies in it and before it.
wall(-97, -82.8, -93.6, -82.8, 0, 1.5, { t: 0.14, look: 'wood' }); wall(-97, -80, -93.6, -80, 0, 1.5, { t: 0.14, look: 'wood' }); wall(-93.6, -82.8, -93.6, -80, 0, 1.5, { t: 0.14, look: 'wood' }); pad(-98.6, -82.6, -97.1, -80.2, 0.06, 'planks', { thick: 0.06 });
item('mover-head', 'mover-head', -99.4, 0, -82.9); item('mover-body', 'mover-body', -94.6, 0, -82); item('mover-arms', 'mover-arms', -97.8, 0.06, -80.8); item('mover-legs', 'mover-legs', -100.2, 0, -80.4); item('list-monday', 'list-monday', -95.8, 0, -80.9); item('tag', 'luggage-tag', -101.2, 0, -82);

// ───── 7. The rope that holds the city down, and those who sit on its knot.
wall(-168, -66, -165, -66, 0, 4, EARTH); wall(-168, -58, -165, -58, 0, 4, EARTH);
bank(-168, -82, -168, -66, 0, 3.6); bank(-168, -58, -168, -42, 0, 3.6); bank(-206, -42, -168, -42, 0, 3.6); bank(-206, -82, -206, -42, 0, 3.6); bank(-206, -82, -190, -82, 0, 3.6); bank(-184, -82, -168, -82, 0, 3.6);
// The rim of the pan hangs 26 m above its underside: the rope goes up to that.
block(-205, -64.4, -200.2, -59.6, 0, 95, 'rope'); prop('p-highpan', -290, 70, -183); sign('look-rope', -199.4, 0, -58.4, 90);
// Their door, with the names on it, leans before the way in.
wall(-163.6, -57.2, -163.6, -56, 0, 2.3, { t: 0.12, look: 'unseen' }); prop('p-leaf-names', -163.6, 0, -56.6, 90); sign('look-names', -163, 0, -56.6, 90);
foe('household', 'household', -190, 0, -62, 90, { room: 'field-knot', carry: [-178, 0, -62] });
t.room('knot', 'household', [[-205, -81], [-169, -81], [-169, -43], [-205, -43]], -1, 16, [{ a: [-168, -66], b: [-168, -58], y0: 0, y1: 5 }, { a: [-190, -82], b: [-184, -82], y0: 0, y1: 5 }], {
  // Once they lie still, the lamp behind the bank shines in through the way out: from the middle all four sides look alike.
  glow: [[-186.6, 0.06, -77.5, 9.4, 20], [-187, 0.04, -81.5, 8, 13]] });
drop('fall-7', -180, -50, 2.2); drop('fall-8', -181, -74, 2.2); drop('fall-9', -196, -49, 2.2);

// The basket that goes up beside the rope: once the pan has come down so far, and only for whoever is light.
t.lift('highbasket', [-197.6, 0, -65], [-197.6, 126, -65], 90, { to: 'high', when: [2, 3], needs: 2, floats: true });

// ───── 8. Home. Nobody, and nothing to pick up.
chairs(-198, -84, -198, -114); chairs(-198, -84, -190, -84); chairs(-184, -84, -176, -84); chairs(-176, -84, -176, -109);
t.rest('table', -192.6, 0, -88, 0, [-194.1, 0, -88.2, 35]);
block(-197, -93.2, -195, -89.8, 0, 0.8, 'table'); // The one that is drawn back stands alone on this side, clear of the table; the others were pushed away long ago.
for (const [x, z, yaw] of [[-200.3, -95.8, 290], [-201, -87.4, 215], [-193.9, -91.6, 250]]) { block(x - 0.3, z - 0.3, x + 0.3, z + 0.3, 0, 0.8, 'chair'); prop('p-chair', x, 0, z, yaw); } sign('look-seat', -193.2, 0, -91.6, 90);
walls(-196, -103, -190, -97, 0, 0.7, { look: 'chairs', t: 0.2 }); pad(-195.8, -102.8, -190.2, -97.2, 0.04, 'mud', { thick: 0.1 }); block(-191.05, -100.2, -190.95, -99.8, 0, 1.2, 'wood'); sign('look-plot', -189, 0, -100, 90);
sign('look-path', -174, 0, -111, 270);
sign('look-doornumber', -88.9, 0, 46.5, 0); sign('look-onechair', -159, 0, -0.5, 270);
// One person wide to the eye, four metres to the feet. It is straight; the plain lies on both sides, and nobody has walked there.
// What stops the feet is not seen; what is seen is a soft bank of earth, trodden up and slumped, nowhere as high as a knee for long.
wall(-176, -109.6, -24.4, -109.6, 0, 1.2, { t: 0.8, look: 'unseen' }); wall(-198, -114.4, -24.4, -114.4, 0, 1.2, { t: 0.8, look: 'unseen' });
const banks = () => { for (const [from, z, out] of [[-176, -110.1, 1], [-198, -113.9, -1]]) {
  const n = Math.round((-70 - from) / 11), high = [0.3, 0.52, 0.36, 0.6, 0.42, 0.28, 0.55, 0.38, 0.48], at = (i) => { const x = Math.round((from + (-70 - from) * i / n) * 100) / 100, h = i === n ? 0.5 : high[(i * 4 + (out > 0 ? 0 : 5)) % 9], side = ((i * 5) % 4) * 0.12; return [[x, z + out * side * 0.5, -0.02], [x, z + out * (1 + side), h], [x, z + out * (2.4 + side * 2), -0.02]]; };
  for (let i = 0; i < n; i++) { const [a, b, c] = at(i), [d, e, f] = at(i + 1); for (const p of [[a, d, e], [a, e, b], [b, e, f], [b, f, c]]) t.floor(out > 0 ? p : p.reverse(), 'earth', { thick: 0.3 }); }
} };
// Two things have fallen on it. The feet have gone round them ever since.
block(-141, -111.5, -139.4, -110.1, 0, 1, 'wardrobe'); block(-101.2, -113.9, -99.4, -112.5, 0, 0.8, 'table');
// The path is laid from pieces of four metres. The prints on every second one lead to the low door.
{
  const way = [[-178.4, -112], [-144, -112], [-141.6, -113], [-138.8, -113], [-136.4, -112], [-104, -112], [-101.8, -111], [-98.8, -111], [-96.4, -112], [-70, -112]];
  const on = (d) => { for (let i = 1; i < way.length; i++) { const [a, b] = [way[i - 1], way[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (d <= l || i === way.length - 1) return [a[0] + (b[0] - a[0]) * d / l, a[1] + (b[1] - a[1]) * d / l]; d -= l; } };
  for (let i = 0; i < 27; i++) { const [a, b] = [on(i * 4), on(i * 4 + 4)]; prop(i % 2 ? 'p-path-b' : 'p-path', Math.round((a[0] + b[0]) * 50) / 100, 0.015 + (i % 2) * 0.004, Math.round((a[1] + b[1]) * 50) / 100, Math.round(Math.atan2(b[1] - a[1], a[0] - b[0]) * 57.29578 * 10) / 10); }
}
slope(-70, -114, -34, -110, -9, 0, 'w', 'earth', THICK); slope(-34, -114, -30, -110, -10, -9, 'w', 'earth', THICK); pad(-30, -114, -24, -110, -10, 'earth', THICK);
// Five centimetres before the edges of the ground on either side.
wall(-70, -109.65, -24, -109.65, -11, 11.5, EARTH); wall(-70, -114.35, -24, -114.35, -11, 11.5, EARTH);
// Behind the painted rock, which has gaps, solid ground.
for (const z of [-108.9, -115.1]) wall(-70, z, -23.6, z, -11.4, 10.6, { t: 0.7, look: 'earth-back' });
// Near the pit the land beside it lies lower: there its banks are seen from behind.
for (const z of [-108.9, -115.1]) wall(-34.2, z, -24.4, z, -0.8, 1.15, { t: 0.7, look: 'earth-back' });
// And in the corners where it meets the rock of the pit, beside the low opening and over it.
block(-24.35, -115.4, -23.4, -113.25, -11.4, 11.6, 'earth-back'); block(-24.35, -110.75, -23.4, -108.6, -11.4, 11.6, 'earth-back'); block(-24.35, -113.25, -23.9, -110.75, -6.5, 6.7, 'earth-back');
// The feet are led to the middle a step before the rock: nobody stands where it will be once the pit is there.
wall(-26.6, -109.9, -24.1, -110.6, -10, 3.4, { t: 0.3, look: 'unseen' }); wall(-26.6, -114.1, -24.1, -113.4, -10, 3.4, { t: 0.3, look: 'unseen' });
// The rock under the weighing gate, from this side: it has split off in pillars of all heights, and the foot of it stands out into the plain.
for (const [x0, z0, x1, z1, high] of [[-30.5, -99.4, -24.9, -91, 15], [-28.2, -91.3, -24.8, -82, 19.6], [-31.6, -82.4, -24.9, -74, 11.5], [-28.8, -74.3, -24.8, -65, 17.2], [-33.4, -66, -29.5, -56, 13.2], [-31.7, -56.4, -29.4, -44, 17.6], [-34.2, -44.5, -29.5, -34.6, 9.8],
  // On either side of the low door at the end of the ditch.
  [-31.4, -107.8, -24.9, -99.1, 6.2], [-30.8, -124.6, -24.9, -116.2, 12.6], [-28.4, -121.4, -24.8, -117.4, 15.3], [-29.6, -133, -24.9, -124.2, 8.2]]) block(x0, z0, x1, z1, -0.6, high + 0.6, 'earth');
t.data.seams = [{ to: 'gate', a: [-24, -113.8], b: [-24, -110.2], y0: -10, y1: -6 }, { to: 'pillar', a: [-46, -2], b: [-46, 2], y0: 0, y1: 4.4 }];

// ───── What one is to see.
sight([-52, 1.8, 0], [-89.4, 9, -17], 'the gable on the heap, from the lamp');
sight([-50, 1.8, 2.4], [-280, 70, -175], 'the underside of the high pan, from the lamp'); sight([-47, 3.2, 3], [-280, 70, -175], 'the same, from behind whoever stands there');
sight([-86, 1.7, 27], [-136, 7.8, 1.9], 'the heap over the doors');
sight([-104, 8.8, -1], [-190, 5, -62], 'the house on the knot, from the top');
sight([-104, 8.8, -1], [-215, 70, -110], 'the pan from the top');
sight([-93.5, 5.7, -27], [-145, 1, -52], 'mattresses, before one goes down to them');
sight([-121.7, 4.7, -13], [-118, 0.5, -11], 'who stands below the boards');
sight([-104, 8.8, -1], [-24.6, 31.5, -80], 'the wall of the swallower\'s yard, once the gable is down');
sight([-174, 1.7, -112], [-72, 1, -112], 'the path, straight to its end');

// What the ground does not tell the ear (sound/README.md).
t.data.airs = [...[-121, -130, -139].flatMap((x) => [[x, 36], [x, 15]]).map(([x, z]) => ({ air: 'home', at: [x, 0.05, z], r: 6 })), { air: 'home', at: [-151.5, 0.05, 26], r: 9 }, { air: 'doors', at: [-98, 0, 26], r: 17 }, { air: 'air-below-pan', at: [-190, 0, -62], r: 24 }];

// What is left of the porch roof, under the wardrobe. Floors are only ever added behind the others.
pad(-60.6, -5.8, -57.3, -2.7, 0.08, 'planks', { thick: 0.08 });

// ───── At the ends of the plain, where one would turn back with nothing. Someone has set his door against the foot of the pillar, and a chair before it: from here it looks like home.
prop('p-leaf', -46.25, 0, 28, 90); wall(-46.25, 27.45, -46.25, 28.55, 0, 2.3, { t: 0.16, look: 'unseen' }); prop('p-mat', -47.1, 0, 28, 90); item('crumbs-7', 'crumb', -48, 0, 29.4, { count: 2 });
// And where one walked a long way past nothing: somebody has timed what falls, somebody has made himself fit to be seen, and two have sat out the noise under the edge.
prop('p-mat', -94.3, 0, -62, 88); prop('p-mat', -94, 0, -22.2, 4);
for (const [what, x, z, yaw, w, d, h] of [['clock', -120.4, -44, 200, 0.35, 0.35, 2], ['chair', -93.1, -62, 272, 0.4, 0.4, 1], ['clock', -93.2, -63.4, 266, 0.32, 0.32, 2], ['mirror', -94.1, -20.7, 183, 0.36, 0.26, 1.7], ['chair', -92.6, -21.4, 240, 0.42, 0.42, 1], ['chair', -135.4, -82.9, 96, 0.4, 0.4, 1], ['chair', -133.6, -82.8, 262, 0.4, 0.4, 1]]) { prop('p-' + what, x, 0, z, yaw); block(x - w, z - d, x + w, z + d, 0, h, 'unseen'); }
item('crumbs-8', 'crumb', -118.6, 0, -43.6, { count: 3 }); item('crumbs-9', 'crumb', -177, 0, -85, { count: 3 });

t.soffits(); banks();

export default t.data;
