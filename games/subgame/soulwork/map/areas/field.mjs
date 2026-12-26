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

const t = area('field', ['gate', 'pillar']);
const { pad, slope, wall, walls, low, block, foe, item, person, prop, sight, sign } = t;
const THICK = { thick: 1 }, HEAP = { look: 'heap', t: 2 }, EARTH = { look: 'earth', t: 0.8 }, falls = t.data.falls = [];
/** Rows of tipped chairs: they stop the feet and not the eye. */
const chairs = (x0, z0, x1, z1) => wall(x0, z0, x1, z1, 0, 1.1, { look: 'chairs', t: 0.9 });
/** Furniture heaped up solid, from y0 to y1. */
const heap = (x0, z0, x1, z1, y0, y1) => block(x0, z0, x1, z1, y0, y1 - y0, 'heap');
/** Something that falls: where it lands, how wide its shadow gets. */
const drop = (n, x, z, r, more = {}) => falls.push({ id: 'field-' + n, at: [x, 0, z], r, ...more });

// ───── The plain. Larger than one can walk: beyond the rows of chairs there are more chairs.
pad(-230, 0, -45, 75, 0, 'earth', THICK); pad(-230, -28, -146, 0, 0, 'earth', THICK); pad(-146, -28, -136, -20, 0, 'earth', THICK); pad(-146, -15, -136, 0, 0, 'earth', THICK); pad(-104, -28, -45, 0, 0, 'earth', THICK); pad(-230, -110, -45, -28, 0, 'earth', THICK);
pad(-230, -114, -70, -110, 0, 'earth', THICK); pad(-230, -160, -34, -114, 0, 'earth', THICK); pad(-45, -110, -34, -28, 0, 'earth', THICK);

// ───── 1. Under the west gate. A roof, a lamp, and nobody on any of the chairs.
wall(-45, -36, -45, 34, 0, 26, { look: 'cliff', t: 2, gaps: [[34, 38, 4.4]] }); pad(-57, -6, -46, 6, 0.06, 'stone', { thick: 0.3 }); pad(-57.4, -6.4, -45.6, 6.4, 5.4, 'roof');
for (const z of [-5.4, 5.4]) block(-56.9, z - 0.5, -55.9, z + 0.5, 0, 5.4, 'pillar'); wall(-46.2, -6, -46.2, 6, 0, 5.4, { t: 0.6, gaps: [[4, 8, 4.4]] });
t.rest('porch', -50, 0.06, 3, 270);
// The plain of the chairs. Each looks the same way, to the edge of the high pan, and is tipped back as one tips a chair to look up.
for (const [x, z] of [[-62, 9], [-65, 13], [-69, 8], [-63, 19], [-72, 16], [-76, 21], [-67, 24], [-79, 12], [-74, 3], [-61, -9], [-66, -14], [-71, -19], [-62, -22], [-77, -26], [-69, -28], [-58, -28], [-80, 1], [-55, 17], [-53, 25], [-55, -16]]) { block(x - 0.35, z - 0.35, x + 0.35, z + 0.35, 0, 0.8, 'chair'); prop('p-chair', x, 0, z, 268); }
person('boaster', 'boaster', -72, 0, -7, 80); t.body(-72, 0, -7, 80, 0.7, -0.4, 0.3, 1.3);
sign('look-chairs', -59, 0, 4.5, 270); sign('board-shadow', -64, 0, 2, 90);
chairs(-46, 30, -84, 30); chairs(-46, -34, -88, -34);
// The first thing that falls does so where nobody can stand, and everybody looks.
drop('first', -80, 38, 2.4, { first: true });

// ───── 2. The doors. Each stands by itself. One can go round every one of them, and nobody who lives here does.
chairs(-84, 30, -84, 46); chairs(-84, 46, -160, 46);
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
for (const z of [22.4, 23.7, 25]) block(-98.3, z - 0.55, -97.7, z + 0.55, 0, 2.1, 'wardrobe');
foe('shut-1', 'shutin', -98, 0, 26.4, 90);
foe('shut-2', 'shutin', -107.4, 0, 41.6, 160); block(-109.4, 41.4, -108.3, 42, 0, 2.1, 'wardrobe'); item('rivet-1', 'rivet', -110.4, 0, 43.6);
sign('look-wardrobe', -96.9, 0, 22.4, 90); sign('look-mat', -88.4, 0, 24, 90);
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
item('gown-head', 'gown-head', -118.8, 0.05, 38.4); item('gown-body', 'gown-body', -127.8, 0.05, 38.4); item('gown-arms', 'gown-arms', -118.8, 0.05, 12.6); item('gown-legs', 'gown-legs', -127.8, 0.05, 12.6);
// Right third bed. Under the left third there is nothing.
item('keys', 'house-keys', -139.8, 0.05, 39.4); item('letter-up', 'letter-up', -141.4, 0.05, 37.2); item('jam', 'jam', -155.2, 0.05, 20.4);
sign('board-ours', -114.6, 0, 24.4, 90); sign('look-table5', -148.4, 0.05, 25.8, 90); sign('look-marks', -146.4, 0.05, 32.4, 90); sign('look-clocks', -155.4, 0.05, 31.6, 90);
chairs(-160, 46, -160, -34);

// ───── 4. The heap. Light, one goes over it by the boards; heavy, one learns what is under them.
// Its sides.
heap(-146, -4, -125, 2, -1, 8); heap(-143.4, -3.4, -127.4, 1.4, 8, 11.4); heap(-140, -2.8, -131, 0.8, 11.4, 14.2); heap(-125, -4, -120, 2, -1, 2.6); heap(-120, -4, -113.4, 2, -1, 7.4); heap(-113.4, -4, -110.6, 2, 2.4, 7.4); heap(-110.6, -4, -109, 2, -1, 6.4); heap(-125, 0.4, -120, 2, 2.6, 6.2);
heap(-109, -4, -99, 2, -1, 6.7); heap(-104, -12, -90, -4, -1, 6.2); heap(-99, -4, -88, 2, 0, 5.6);
heap(-146, -36, -126, -20, -1, 5.8); heap(-126, -36, -107, -28, -1, 3.8); heap(-107, -36, -97, -28, -1, 4.2);
heap(-146, -15, -134, -12, -1, 4.6); heap(-146, -6, -134, -4, -1, 5.2); heap(-146, -20, -136, -15, 2.4, 6.4);
// The foot of the heap, where the ways part: up over it, or in under it.
person('measurer', 'measurer-field', -150, 0, -3, 300); t.body(-150, 0, -3, 300, 0.7, -0.3, 0.3, 1.7);
slope(-146, -12, -140, -6, 0, 3, 'e', 'steps', { thick: 0.8 }); pad(-140, -12, -134, -6, 3, 'junk', { thick: 0.6 }); wall(-134.2, -12, -134.2, -6, -1, 3.4, { look: 'heap', t: 0.6 });
slope(-146, -20, -136, -15, -1, 0, 'w', 'earth', THICK);
wall(-160, -35, -146, -35, 0, 5, HEAP);
// Round the corner, away from the way: three of them have found a new place to look.
foe('rum-10', 'rummager', -156, 0, -28, 90); foe('rum-11', 'rummager', -153, 0, -30.4, 0); foe('rum-12', 'rummager', -157.6, 0, -31, 45); item('rivet-2', 'rivet', -158.4, 0, -32.8); item('crumbs-4', 'crumb', -148.4, 0, -32.6, { count: 5 });
foe('shut-4', 'shutin', -158.6, 0, 10, 100); block(-158.9, 11.4, -158.3, 12.5, 0, 2.1, 'wardrobe'); block(-158.9, 7.4, -158.3, 8.5, 0, 2.1, 'wardrobe');
sign('board-planks', -139.2, 3, -6.8, 135);
// Below: the floor of the rummagers.
pad(-136, -28, -104, 0, -1, 'earth', THICK);
// Above: boards laid from one heap to the next. The first three hold whoever is not laden; the fourth gives.
const board = (x0, z0, x1, z1, bears) => pad(x0, z0, x1, z1, 3, 'planks', { thick: 0.2, bears }), stand = (x0, z0, x1, z1) => { pad(x0, z0, x1, z1, 3, 'junk', { thick: 0.6 }); heap(x0 + 0.5, z0 + 0.5, x1 - 0.5, z1 - 0.5, -1, 2.5); };
board(-134, -10, -130, -8.6, 1); stand(-130, -11, -127.4, -7.4); board(-127.4, -10, -123.4, -8.6, 1); stand(-123.4, -11, -120, -7.4);
board(-122.4, -15, -121, -11, 1); stand(-123.4, -18.6, -120, -15); board(-120, -17.6, -115.2, -16.2, 0); stand(-115.2, -19, -112.4, -14.6); board(-112.4, -17.6, -107.6, -16.2, 0);
// To the side: an umbrella in a hollow of the north bank, and a shelf to the south.
board(-122.4, -7.4, -121, -4, 0); pad(-125, -4, -120, 0.4, 3, 'junk', { thick: 0.6 }); item('umbrella', 'umbrella', -124, 3, -0.6);
board(-114.5, -23.2, -113.1, -19, 0); stand(-116, -26, -111.4, -23.2); item('crumbs-1', 'crumb', -112.2, 3, -25.2, { count: 6 });
// The far side of the boards, and from there the top.
pad(-107.6, -20, -104, -12, 3, 'junk', { thick: 0.6 }); wall(-104.2, -20, -104.2, -12, -1, 3.4, { look: 'heap', t: 0.6 });
slope(-108, -12, -104, -4, 3, 7, 'n', 'steps', { thick: 1.2 }); for (let i = 0; i < 4; i++) heap(-108.4, -12 + i * 2, -104, -10 + i * 2, -1, 2.95 + i); pad(-109, -4, -99, 1.4, 7, 'junk', { thick: 0.6 });
low(-109, 1.4, -99, 1.4, 7, { look: 'chairs' }); wall(-109, -4, -109, 1.4, 7, 2.6, { look: 'heap', t: 0.8 }); low(-99, -4, -99, 1.4, 7, { look: 'chairs' }); low(-104, -4, -99, -4, 7, { look: 'chairs' }); low(-108, -12, -108, -4, 3, { look: 'heap' });
pad(-101.4, -1.6, -99.6, 0.6, 7.45, 'junk', { thick: 0.6 }); item('star', 'beam-star', -100.4, 7.45, -0.4);
person('ahead', 'ahead-field', -107.4, 7, 0, 140); t.body(-107.4, 7, 0, 140, 0.8, -0.23, 1, 1, { door: 'left-ahead-field' }); item('notches', 'notch-board', -105.6, 7, 0.6);
// Who looks up hears the boards. The others do not look up.
foe('catch-1', 'catcher', -118, -1, -11, 270);
foe('rum-1', 'rummager', -126, -1, -14, 200, { patrol: [[-126, -1, -14], [-131, -1, -8], [-131, -1, -16]] }); foe('rum-2', 'rummager', -124.6, -1, -16.4, 100, { patrol: [[-124.6, -1, -16.4], [-117.6, -1, -20], [-124, -1, -22]] });
foe('rum-3', 'rummager', -110, -1, -21, 20, { patrol: [[-110, -1, -21], [-109, -1, -10.6], [-117, -1, -7]] }); foe('rum-4', 'rummager', -118, -1, -24.6, 60); foe('rum-5', 'rummager', -110, -1, -13, 180); foe('rum-6', 'rummager', -131, -1, -7, 90);
sign('look-wanted', -132.6, -1, -18.6, 45); item('pillow-1', 'pillow', -125.2, -1, -26); item('pillow-2', 'pillow', -117.4, -1, -5); item('thimble', 'thimble', -119.2, -1, -27); item('crumbs-2', 'crumb', -133, -1, -5, { count: 4 });
// Behind the locked door: steps down, and in the corner the best thing down here.
slope(-113, -3, -111, 0, -1, 0, 'n', 'steps', { thick: 0.4 }); pad(-113, 0, -111, 0.9, 0, 'earth', { thick: 0.9 }); item('coat-stand', 'coat-stand', -112, -1, -5.4); item('rivet-3', 'rivet', -134.8, -1, -18.4);
// Out of the dark again, to the place where both ways meet.
slope(-106, -28, -96, -24, -1, 4, 'e', 'steps', { thick: 0.8 }); heap(-104, -24, -96, -22, -1, 5.4);

// ───── 5. The gable. The only wall of a house on the whole plain, with a window in it, and nothing behind.
slope(-104, -20, -102, -12, 3, 4, 'e', 'steps', { thick: 0.8 }); pad(-102, -22, -96, -12, 4, 'junk', THICK); pad(-96, -28, -90, -12, 4, 'junk', THICK);
wall(-89.4, -36, -89.4, -21.2, -1, 4.6, { look: 'heap', t: 1.2 }); wall(-89.4, -21.2, -89.4, -12.8, -1, 4, { look: 'heap', t: 1.2 }); wall(-89.4, -12.8, -89.4, 2, -1, 4.6, { look: 'heap', t: 1.2 }); wall(-89.4, -28, -89.4, -21.2, 3.6, 4, { look: 'heap', t: 1.2 }); wall(-89.4, -12.8, -89.4, -4, 3.6, 4, { look: 'heap', t: 1.2 });
t.door('gable', -89.4, -21.2, -89.4, -12.8, 3.6, 9.4, [-91, 4, -17]); t.data.walls.at(-1).y0 = 3;
slope(-90, -21, -81, -13, 0, 4, 'w', 'plaster', { thick: 0.4, door: 'field-gable' });
foe('shut-3', 'shutin', -91.6, 4, -25.6, 300); item('crumbs-3', 'crumb', -100.8, 4, -20.8, { count: 5 });
// Down on the other side.
slope(-96, -36, -91, -28, 0, 4, 'n', 'steps', { thick: 0.8 }); wall(-96.4, -36.4, -96.4, -28, 0, 4.2, { look: 'heap', t: 0.8 });

// ───── 6. Where things fall. Flat, and nothing to hide behind.
wall(-164, -36.6, -96.4, -36.6, 0, 3.4, { look: 'heap', t: 1.6 }); wall(-90, -86, -90, -36, 0, 4.4, HEAP); wall(-166, -85, -90, -85, 0, 4, { look: 'earth', t: 1.6 });
wall(-165, -86, -165, -66, 0, 4, HEAP); wall(-165, -58, -165, -36, 0, 4, HEAP);
for (const [x, z] of [[-108, -58], [-127, -70], [-145, -52]]) { block(x - 2.6, z - 2, x + 2.6, z + 2, 0, 0.9, 'bed'); }
drop('fall-1', -108, -58, 2.4); drop('mattress-2', -127, -70, 2.4); drop('clock-3', -145, -52, 2.4); drop('fall-4', -117, -46, 2); drop('mattress-5', -136, -61, 2); drop('fall-6', -154, -70, 2.2);
foe('catch-2', 'catcher', -113, 0, -62, 30); foe('catch-3', 'catcher', -131, 0, -65, 200); foe('catch-4', 'catcher', -141, 0, -56, 120);
foe('catch-5', 'catcher', -156, 0, -58, 80); foe('shut-5', 'shutin', -162.8, 0, -76, 90); block(-163.1, -79, -162.5, -77.9, 0, 2.1, 'wardrobe'); block(-163.1, -74.6, -162.5, -73.5, 0, 2.1, 'wardrobe');
foe('rum-7', 'rummager', -104, 0, -78, 90, { patrol: [[-104, 0, -78], [-120, 0, -79], [-112, 0, -72]] }); foe('rum-8', 'rummager', -106.5, 0, -80, 60); foe('rum-9', 'rummager', -101.6, 0, -76.6, 200);
sign('look-mattress', -111.6, 0, -56, 90); sign('board-cup', -97.6, 0, -44, 200); sign('board-missing', -126, 0, -43, 180); sign('board-morning', -150, 0, -66, 100);
block(-140.6, -42.4, -139, -40.8, 0, 2.6, 'clock'); item('pendulum', 'pendulum', -139.8, 0, -43.6); item('rivet-4', 'rivet', -162.6, 0, -82.6); item('crumbs-5', 'crumb', -162, 0, -39, { count: 6 });
block(-97, -82.6, -94, -80.4, 0, 1.4, 'crate'); item('mover-head', 'mover-head', -98.2, 0, -82.6); item('mover-body', 'mover-body', -98.2, 0, -81); item('mover-arms', 'mover-arms', -96.4, 0, -79.2); item('mover-legs', 'mover-legs', -94.4, 0, -79.2); item('list-monday', 'list-monday', -99.6, 0, -81.8);

// ───── 7. The rope that holds the city down, and those who sit on its knot.
wall(-168, -66, -165, -66, 0, 4, EARTH); wall(-168, -58, -165, -58, 0, 4, EARTH);
wall(-168, -82, -168, -66, 0, 3.4, HEAP); wall(-168, -58, -168, -42, 0, 3.4, HEAP); wall(-206, -42, -168, -42, 0, 3.4, HEAP); wall(-206, -82, -206, -42, 0, 3.4, HEAP); wall(-206, -82, -190, -82, 0, 3.4, HEAP); wall(-184, -82, -168, -82, 0, 3.4, HEAP);
block(-205, -64.4, -200.2, -59.6, 0, 60, 'rope'); sign('look-rope', -199.4, 0, -58.4, 90); sign('look-names', -173.4, 0, -56, 90);
foe('household', 'household', -190, 0, -62, 90, { room: 'field-knot', carry: [-178, 0, -62] });
t.room('knot', 'household', [[-205, -81], [-169, -81], [-169, -43], [-205, -43]], -1, 16, [{ a: [-168, -66], b: [-168, -58], y0: 0, y1: 5 }, { a: [-190, -82], b: [-184, -82], y0: 0, y1: 5 }]);
drop('fall-7', -180, -50, 2.2); drop('fall-8', -181, -74, 2.2); drop('fall-9', -196, -49, 2.2);
sign('look-seat', -187, 0, -67, 0);

// ───── 8. Home. Nobody, and nothing to pick up.
chairs(-198, -84, -198, -114); chairs(-198, -84, -190, -84); chairs(-184, -84, -176, -84); chairs(-176, -84, -176, -109);
t.rest('table', -192.6, 0, -88, 0);
walls(-196, -103, -190, -97, 0, 0.7, { look: 'chairs', t: 0.2 }); pad(-195.8, -102.8, -190.2, -97.2, 0.04, 'mud', { thick: 0.1 }); sign('look-plot', -189, 0, -100, 90);
sign('look-path', -174, 0, -111, 270);
// One person wide to the eye, four metres to the feet. It is straight; the plain lies on both sides, and nobody has walked there.
wall(-176, -109.6, -70, -109.6, 0, 1.2, EARTH); wall(-198, -114.4, -70, -114.4, 0, 1.2, EARTH);
slope(-70, -114, -34, -110, -9, 0, 'w', 'earth', THICK); slope(-34, -114, -30, -110, -10, -9, 'w', 'earth', THICK); pad(-30, -114, -24, -110, -10, 'earth', THICK);
wall(-70, -109.6, -24, -109.6, -11, 12.2, EARTH); wall(-70, -114.4, -24, -114.4, -11, 12.2, EARTH);
t.data.seams = [{ to: 'gate', a: [-24, -113.8], b: [-24, -110.2], y0: -10, y1: -6 }, { to: 'pillar', a: [-46, -2], b: [-46, 2], y0: 0, y1: 4.4 }];

// ───── What one is to see.
sight([-52, 1.8, 0], [-89.4, 9, -17], 'the gable on the heap, from the lamp');
sight([-60, 1.8, 0], [-215, 180, 0], 'the edge of the high pan, one step out from under the roof');
sight([-86, 1.7, 27], [-136, 7.8, 1.9], 'the heap over the doors');
sight([-104, 8.8, -1], [-190, 5, -62], 'the house on the knot, from the top');
sight([-104, 8.8, -1], [-215, 180, 0], 'the pan from the top');
sight([-93.5, 5.7, -27], [-145, 1, -52], 'mattresses, before one goes down to them');
sight([-121.7, 4.7, -13], [-118, 0.5, -11], 'who stands below the boards');
sight([-174, 1.7, -112], [-72, 1, -112], 'the path, straight to its end');

export default t.data;
