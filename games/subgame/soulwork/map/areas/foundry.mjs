// The Cold Foundry (docs/FOUNDRY.md). It hangs on the cliff east of the pillar, half in the rock, half over the void. Five storeys lie
// round one well, x 100 .. 126, z 36 .. 68, in which the ladles hang on one chain; the only lamp is on the middle storey.
//
//   y   8   the slide from the street ends here; first shelf; a ladler across the well; the channel; stairs in the rock, east
//   y  -8   the hall in the north, from which one looks down through a railing; stairs west
//   y -16   the lamp, in the west; the south side open to the light; from the east side the flights go down round the well
//   y -24   a landing: through the rock and out along the cliff, three metres wide, and back to a ladder below the lamp
//   y -32   the wide floor under the lamp; then the cutting tables, along the south, down to y -40
//   y -40   the loading mouth, east; the broken quay; the lead road, y -40 > -52, back west under everything to the lift and the pillar
//   y -50   the pool at the bottom of the well, and a ladder out of it
import { area } from '../build.mjs';
import { berth, line, QUAY } from './berth.mjs';

const t = area('foundry', ['pillar', 'street', 'low']);
const { pad, slope, wall, low, rail, cliff, block, foe, item, sight } = t;
const THICK = { thick: 1 }, ROCK = { look: 'cliff', t: 1.2 }, SHAFT = { look: 'shaft', t: 1 };
/** Cold lead one wades through: a hand below the floor round it. */
const lead = (x0, z0, x1, z1, y) => pad(x0, z0, x1, z1, y - 0.25, 'lead', THICK);

// ───── The well: its walls, its roof, the chain with the ladles, the pool.
wall(94, 68, 126, 68, -50, 42, SHAFT); wall(94, 68, 126, 68, -8, 16, { ...SHAFT, gaps: [[3, 11, 5], [19, 27, 5]] }); wall(94, 68, 132, 68, 8, 16, SHAFT);
wall(126, 36, 126, 68, -50, 26, SHAFT); wall(126, 36, 126, 68, -24, 32, { ...SHAFT, gaps: [[24, 27, 3.4]] });
wall(94, 36, 126, 36, -50, 34, SHAFT); wall(94, 36, 126, 36, -16, 40, { ...SHAFT, gaps: [[2, 8, 7], [11, 13, 3], [16, 22, 7], [24, 30, 7]] }); for (const x of [96, 110, 118]) low(x, 36, x + 6, 36, -16); wall(126, 36, 132, 36, 8, 16, SHAFT);
wall(100, 36, 100, 68, -50, 17.4, SHAFT);
wall(94, 36, 94, 68, -16, 24, { ...SHAFT, gaps: [[6, 12, 5.5], [15, 21, 5.5]] }); wall(94, 36, 94, 68, 8, 16, { ...SHAFT, gaps: [[14, 20, 5]] });
wall(132, 36, 132, 68, 8, 16, { ...SHAFT, gaps: [[0.6, 5.4, 4.5]] }); pad(93.4, 35.4, 132.6, 68.6, 24.4, 'roof');
pad(100, 36, 126, 68, -50, 'lead', THICK);
block(111.9, 51.9, 112.1, 52.1, -36, 60, 'rope'); for (const y of [2, -9, -20, -31]) block(110.6, 50.6, 113.4, 53.4, y, 2.2, 'lead');
t.ladder('pool', [100.8, -50, 48], [99, -32, 48], 270); item('crumbs-pool', 'crumb', 122, -50, 40, { count: 6 }); item('rivet-1', 'rivet', 124, -50, 66);

// ───── 1. Where the slide ends, three metres up in the west wall: whoever has come down it does not go back.
pad(78, 44, 94, 60, 8, 'stone', THICK); wall(78, 44, 78, 60, 8, 9, { ...ROCK, gaps: [[6, 10, 5.8]] }); wall(78, 50, 78, 54, 8, 3.2, ROCK); wall(78, 44, 93.5, 44, -7.4, 24.4, ROCK); wall(78, 60, 93.5, 60, 8, 9, ROCK); pad(77.4, 43.4, 93.5, 60.6, 17, 'roof');
slope(78.6, 49, 82.6, 55, 8, 8.7, 'w', 'lead', { thick: 0.6 }); pad(78, 50, 78.7, 54, 11.2, 'slide', { thick: 0.6 }); for (const z of [48.8, 55.2]) wall(78.6, z, 82.6, z, 8, 0.4, { t: 0.4, look: 'low' });
pad(94, 36, 100, 68, 8, 'ledge', THICK); pad(100, 62, 120, 68, 8, 'ledge', THICK); low(100, 36, 100, 62, 8); low(100, 62, 120, 62, 8);

// ───── 2. The east side: the channel lies across it from the wall almost to the edge. Behind it the ladler with its basin.
pad(120, 53, 132, 68, 8, 'ledge', THICK); pad(120, 36, 132, 50, 8, 'ledge', THICK); pad(120, 50, 121.6, 53, 8, 'ledge', THICK); lead(121.6, 50, 132, 53, 8); low(120, 36, 120, 62, 8);
block(127.6, 43, 131.4, 47, 8, 0.8, 'counter'); item('crumbs-1', 'crumb', 122, 8, 38, { count: 3 });
// Down through the rock.
pad(132, 36, 138, 42, 8, 'stone', THICK); slope(132, 42, 138, 74, -8, 8, 's', 'steps', THICK); pad(132, 74, 138, 80, -8, 'stone', THICK);
wall(132, 68, 132, 74, -8, 22, ROCK); wall(132, 42, 132, 68, -8, 15.4, ROCK); wall(138, 36, 138, 80, -8, 22, ROCK); wall(132.5, 36, 138, 36, 6, 8, ROCK); wall(132, 80, 138, 80, -8, 22, ROCK); wall(132, 74, 132, 80, 0, 14, ROCK); pad(131.4, 35.4, 138.6, 80.6, 14, 'roof');

// ───── 3. The hall in the north. Through its two arches one sees the well, and through the railing the floor one is going to.
pad(94, 68, 132, 80, -8, 'stone', THICK); pad(94, 62, 126, 68, -8, 'ledge', THICK); pad(88, 74, 94, 80, -8, 'stone', THICK); low(94, 62, 126, 62, -8);
wall(88, 80, 132, 80, -8, 8, ROCK); wall(88, 74, 88, 80, -8, 8, ROCK); wall(126.5, 68, 132, 68, -8, 8, ROCK); pad(94, 68.5, 132, 80.6, 0, 'roof'); pad(87.4, 74, 94, 80.6, 0, 'roof');
block(108, 73, 112, 77, -8, 1.2, 'counter'); item('crumbs-2', 'crumb', 130, -8, 70, { count: 3 });
slope(88, 58, 94, 74, -16, -8, 'n', 'steps', THICK); wall(88, 58, 88, 74, -16, 16, ROCK); wall(94, 68.5, 94, 74, -16, 16, SHAFT); pad(87.4, 57.4, 94.6, 74, -0.1, 'roof', { thick: 0.6 });

// ───── The lamp. One black wall behind it, the well before it.
pad(80, 40, 94, 58, -16, 'stone', THICK); wall(80, 40, 80, 58, -16, 9, ROCK); wall(80, 40, 93.5, 40, -16, 9, ROCK); wall(80, 58, 94, 58, -16, 15.6, { ...ROCK, gaps: [[8, 14, 5]] }); pad(79.4, 39.4, 93.5, 57.4, -7, 'roof');
pad(94, 36, 100, 62, -16, 'ledge', THICK); pad(100, 36, 126, 42, -16, 'ledge', THICK); low(100, 42, 100, 62, -16); low(94, 62, 100, 62, -16, { gaps: [[2.1, 3.9]] }); low(100, 42, 120, 42, -16);
t.rest('well', 85, -16, 49, 90, [83.4, -16, 49.3, 80]);


// ───── 4. Down round the well.
slope(120, 42, 126, 58, -24, -16, 's', 'steps', THICK); pad(120, 58, 126, 68, -24, 'ledge', THICK); slope(104, 62, 120, 68, -32, -24, 'e', 'steps', THICK); pad(100, 62, 104, 68, -32, 'ledge', THICK);
rail(120, 42, 120, 58, -16, -24, 'low'); low(120, 58, 120, 62, -24); rail(120, 62, 104, 62, -24, -32, 'low'); low(100, 62, 104, 62, -32);
// The wide floor right under the lamp: here the first of the miscast is to stand alone.
pad(84, 36, 100, 68, -32, 'stone', THICK); wall(84, 36, 84, 68, -32, 15, ROCK); wall(84, 68, 94, 68, -32, 15, ROCK); wall(84, 36, 94, 36, -32, 15, { ...ROCK, gaps: [[2, 9.5, 5]] }); low(100, 36, 100, 62, -32, { gaps: [[11.1, 12.9]] }); pad(83.4, 35.4, 94, 68.6, -17, 'roof', { thick: 0.5 });
 item('ladle', 'ladle', 85.4, -32, 38); item('half-mold', 'half-mold', 86, -32, 57.6);

// From here straight up to the lamp, once it has been let down.
wall(95.4, 61.5, 98.6, 61.5, -32, 14.8, { ...ROCK, t: 1 }); t.ladder('floor-ladder', [97, -32, 62.3], [97, -16, 60.4], 180, { first: 'low' });

// ───── 5. Out on the cliff: boards on brackets, wind, the quay on the left below and the weighing gate across the void.
pad(126, 60, 142, 63, -24, 'stone', THICK); wall(125.44, 60, 142, 60, -24, 3.4, ROCK); wall(125.44, 63, 145.4, 63, -24, 3.4, ROCK); pad(126.5, 59.4, 142, 63.6, -20.6, 'roof', THICK);
cliff(126.5, 60.4, 142, 60.4, -34, -24); pad(142, 24, 145, 63, -24, 'planks', { thick: 0.5 }); wall(142, 23, 142, 60, -30, 20, ROCK); wall(142, 60, 142, 63, -20.6, 10.6, ROCK); low(145, 24, 145, 62.4, -24);
pad(140, 12, 150, 24, -24, 'planks', { thick: 0.5 }); rail(145.2, 24, 150, 24, -24, -24); rail(150, 12, 150, 24, -24, -24); low(140, 12, 150, 12, -24); low(140, 12, 140, 20, -24);
pad(104, 20, 140, 23, -24, 'planks', { thick: 0.5 }); low(104, 20, 140, 20, -24); low(112, 23, 140, 23, -24); low(140, 23, 142, 23, -24);
pad(104, 23, 112, 36, -24, 'stone', { thick: 0.5 }); low(104, 20, 104, 36, -24); low(112, 23, 112, 36, -24);
for (const z of [30, 40, 50]) block(142.4, z, 145, z + 0.5, -26, 1.5, 'beam'); for (const x of [118, 126, 134]) block(x, 20, x + 0.5, 23.4, -26, 1.5, 'beam');
 item('crumbs-4', 'crumb', 148, -24, 22, { count: 4 });
t.ladder('lamp-ladder', [106, -24, 35.2], [106, -16, 37.4], 0, { first: 'low' });

// ───── 6. The cutting tables. Open to the south between piers; not a crumb on the floor.
pad(84, 24, 100, 36, -32, 'stone', THICK); slope(100, 24, 108, 36, -36, -32, 'w', 'steps', THICK); pad(108, 24, 124, 36, -36, 'stone', THICK); slope(124, 24, 132, 36, -40, -36, 'w', 'steps', THICK); pad(132, 24, 140, 36, -40, 'stone', THICK);
wall(84, 24, 84, 36, -32, 7, ROCK); wall(126, 36, 140, 36, -40, 15, ROCK); cliff(132, 35.6, 140, 35.6, -52, -40); pad(83.4, 23.4, 140.6, 36, -24.6, 'roof');
low(84, 24, 100, 24, -32); rail(100, 24, 108, 24, -32, -36, 'low'); low(108, 24, 124, 24, -36); rail(124, 24, 132, 24, -36, -40, 'low'); low(132, 24, 140, 24, -40);
for (const [x, y] of [[88, -32], [98, -32], [110, -36], [122, -36], [134, -40]]) block(x, 23.6, x + 1, 24.6, y, -24.8 - y, 'pillar');
cliff(84, 24.7, 100, 24.7, -90, -32); cliff(100, 24.7, 108, 24.7, -90, -36); cliff(108, 24.7, 124, 24.7, -90, -36); cliff(124, 24.7, 132, 24.7, -90, -40); cliff(132, 24.7, 164, 24.7, -90, -40); cliff(84.6, 24, 84.6, 36, -48.8, -32);
block(110, 28.6, 116, 30.4, -36, 1, 'counter'); block(118, 28.6, 122, 30.4, -36, 1, 'counter'); block(88, 29, 94, 31, -32, 1, 'counter');
 item('rivet-2', 'rivet', 130, -8, 78); item('caster-body', 'caster-body', 85.4, -32, 26); item('seventeen', 'seventeen', 96, -32, 34.8); item('caster-arms', 'caster-arms', 109.4, -36, 34.8); item('caster-head', 'caster-head', 122.6, -36, 34.8); item('caster-legs', 'caster-legs', 139, -40, 25.4);

// The blade of the bench itself, taken out and given a grip, leans against the end of it.
item('lead-cutter', 'lead-cutter', 94.4, -32, 30, { yaw: 0 });

// ───── 7. The loading mouth. The last hard fight of this place.
pad(140, 24, 164, 48, -40, 'stone', THICK); wall(140, 36, 140, 48, -40, 9.8, { ...ROCK, gaps: [[5, 8, 2.8]] }); wall(140, 48, 164, 48, -40, 9.8, ROCK); wall(164, 24, 164, 48, -40, 9.8, { ...ROCK, gaps: [[7, 17, 6]] }); wall(140, 24, 164, 24, -40, 9.8, { ...ROCK, gaps: [[3, 9, 6], [14, 20, 6]] }); low(143, 24, 149, 24, -40); low(154, 24, 160, 24, -40);
pad(139.4, 23.4, 164.6, 48.6, -30.2, 'roof', { thick: 0.6 }); cliff(163.4, 24, 163.4, 48, -90, -40);


// ───── 8. The broken quay: nobody on it. Two grooves run out to where it ends.
pad(164, 30, 208, 42, -40, 'stone', THICK); low(164.6, 30, 208, 30, -40); low(164.6, 42, 208, 42, -40); low(208, 30, 208, 34, -40); low(208, 38, 208, 42, -40);
// Once the pan has come up it lies here: where the grooves end there is a door, and one sees that the quay was never broken.
berth(t, ...QUAY, 'w', [2]);
cliff(164, 30.6, 208, 30.6, -64, -40, 0.8); cliff(164, 41.4, 208, 41.4, -52, -40, 0.8); cliff(207.4, 30, 207.4, 42, -52, -40, 0.8); for (const x of [172, 184, 196]) for (const z of [32, 40]) block(x - 1, z - 1, x + 1, z + 1, -96, 55, 'pillar');
item('casting-spike', 'casting-spike', 206, -40, 36); item('crumbs-6', 'crumb', 206.6, -40, 40.8, { count: 6 });
item('gate-short', 'gate-short', 130.4, 8, 66.4); item('square-order', 'square-order', 124.6, -8, 78.6);

// ───── 9. The lead road. Low, dark, too narrow for two; under the cutting tables and on to the pillar.
slope(131, 41, 140, 44, -46, -40, 'e', 'steps', THICK); pad(128, 41, 131, 44, -46, 'stone', THICK); pad(128, 30, 131, 41, -46, 'stone', THICK); pad(128, 27, 131, 30, -46, 'stone', THICK); slope(116, 27, 128, 30, -52, -46, 'e', 'stone', THICK); pad(46, 27, 116, 30, -52, 'stone', THICK); pad(46, 6, 49, 27, -52, 'stone', THICK);
wall(131, 41, 139.4, 41, -46, 8.8, ROCK); wall(128, 44, 139.4, 44, -46, 8.8, ROCK); wall(128, 30, 128, 44, -46, 3.4, ROCK); wall(131, 27, 131, 41, -46, 3.4, ROCK); wall(116, 27, 131, 27, -52, 8.8, ROCK); wall(116, 30, 128, 30, -52, 8.8, ROCK); wall(46, 30, 116, 30, -52, 2.8, ROCK); wall(49, 27, 116, 27, -52, 2.8, ROCK); wall(46, 6, 46, 30, -52, 2.8, ROCK); wall(49, 6, 49, 27, -52, 2.8, ROCK);
slope(131, 40.4, 139.4, 44.6, -42.3, -37.1, 'e', 'roof'); pad(127.4, 26.4, 131, 44.6, -42.6, 'roof'); slope(116, 26.4, 127.4, 30.6, -49.2, -42.9, 'e', 'roof'); pad(45.4, 26.4, 116, 30.6, -49.2, 'roof'); pad(45.4, 6, 49.6, 26.4, -49.2, 'roof');
// The rock between the storeys, where one sees it from the cliff.
wall(126.5, 36, 138, 36, -28, 35.8, ROCK); wall(138, 36, 138, 60, -28, 20, ROCK); wall(138, 63, 138, 80, -25, 17, ROCK); wall(138, 60, 138, 63, -21, 13, ROCK); wall(142, 48.6, 142, 63, -50, 25.4, ROCK); wall(131, 36.2, 139.4, 36.2, -46, 5.6, ROCK);

// The lift to the pillar's east door. Its head stands in the open: over one's head hangs the washing of the street.
pad(36, -6, 50, 6, -52, 'stone', THICK); wall(36, -6, 36, 6, -52, 75, ROCK); wall(50, -6, 50, 6, -52, 6, ROCK); wall(36, 6, 50, 6, -52, 6, { ...ROCK, gaps: [[10, 13, 2.8]] }); wall(36, -6, 50, -6, -52, 6, { ...ROCK, gaps: [[8, 11, 2.8]] });
pad(43.4, -6.6, 50.6, 6.6, -45.6, 'roof', THICK); wall(43.4, -4, 43.4, 4, -46, 69, ROCK); wall(36, 4, 43.4, 4, -46, 69, ROCK); wall(36, -4, 43.4, -4, -46, 69, ROCK); pad(35.4, 4, 43.4, 6.6, -45.6, 'roof', THICK); pad(35.4, -6.6, 43.4, -4, -45.6, 'roof', THICK);
t.lift('millift', [39.6, -52, 0], [39.6, 24, 0], 270, { first: 'low' });
pad(35, -8, 46, 8, 24, 'stone', THICK); low(46, -8, 46, 8, 24); low(35, 8, 46, 8, 24); low(35, -8, 46, -8, 24); cliff(35, -7.4, 46, -7.4, 0, 24); cliff(35, 7.4, 46, 7.4, 0, 24); cliff(45.4, -8, 45.4, 8, 0, 24);
pad(20.8, -2, 35, 2, 24, 'stone', THICK); low(33, 2.2, 35, 2.2, 24); low(33, -2.2, 35, -2.2, 24); wall(21.2, 2.2, 33, 2.2, 24, 4, { t: 0.4 }); wall(21.2, -2.2, 33, -2.2, 24, 4, { t: 0.4 }); pad(21.2, -2.4, 33, 2.4, 28, 'roof');
// On to the foot of the pillar: two bends, downhill.
slope(44, -22, 47, -6, -60, -52, 'n', 'steps', THICK); pad(44, -26, 47, -22, -60, 'stone', THICK); pad(22, -26, 44, -23, -60, 'stone', THICK);
wall(47, -26, 47, -6.6, -60, 10.8, ROCK); wall(44, -23, 44, -6.6, -60, 10.8, ROCK); wall(22, -26, 47, -26, -60, 2.8, ROCK); wall(22, -23, 44, -23, -60, 2.8, ROCK);
slope(43.4, -22, 47.6, -6.6, -57.2, -49.5, 'n', 'roof'); pad(22, -26.6, 47.6, -22, -57.2, 'roof');
t.data.sees = [];
t.data.joins = [{ id: 'foundry-berth', to: 'low', at: 'low-berth-2', ...line(...QUAY), when: [2] }];
t.data.seams = [{ to: 'low', ...line(...QUAY), y1: -36.6, when: [2] }, { to: 'street', a: [78, 50], b: [78, 54], y0: 11.2, y1: 13.8, one: false }, { to: 'pillar', a: [33.4, -2], b: [33.4, 2], y0: 24, y1: 28 }, { to: 'pillar', a: [21.4, -2], b: [21.4, 2], y0: 24, y1: 28, near: 20 }, { to: 'low', a: [22, -26], b: [22, -23], y0: -60, y1: -57.2, near: 18 }];

// Sits where the groove breaks off and waits for a boat.
t.person('ahead', 'ahead-foundry', 206.2, -40, 32.4, 90); t.body(206.2, -40, 32.4, 90, 0.8, -0.23, 1, 1);

// ───── What one is to see.
sight([99, 9.7, 52], [125, 9, 45], 'the ladler across the well, from the first gallery');
sight([97, -6.3, 62.5], [97, -15, 51], 'the storey of the lamp, through the railing of the second');
sight([99.4, -14.3, 58], [118, -23.6, 65], 'the way down round the well, from beside the lamp');
sight([148, -22.3, 14], [36, 9, -200], 'the cliff of the weighing gate, from the lookout');
sight([149.4, -22.3, 18], [206, -36, 36], 'the end of the quay, from the lookout');
sight([207.4, -38.3, 36], [236, -74, 8], 'down to where the low pan lies'); t.data.sights.at(-1).when = [0, 1];

// ───── Who is here (docs/FOUNDRY.md, part five). Only the lead-bearer walks the road: he goes on into the pillar.
// A ladler kneels at its basin, the first point of its round, and never goes far from it. The two strikers stand face to face over their block.
const ladler = (n, x, y, z, yaw) => foe(n, 'ladler', x, y, z, yaw, { patrol: [[x, y, z]] });
ladler('ladler-1', 126.6, 8, 45, 90);
foe('trimmer-1', 'trimmer', 124, -8, 76, 270); foe('teth-1', 'tethered', 102, -8, 71, 90);
foe('lead-1', 'leadback', 100, -8, 77, 90); foe('trimmer-2', 'trimmer', 116, -16, 39, 270);
foe('miscast-1', 'miscast', 92, -32, 54, 60);
block(108.6, 29.6, 111.4, 32.6, -24, 0.8, 'counter'); ladler('ladler-2', 107.6, -24, 31, 90); foe('teth-2', 'tethered', 147, -24, 16, 300);
foe('trimmer-3', 'trimmer', 97.4, -32, 32.6, 270); foe('trimmer-4', 'trimmer', 118, -36, 33, 270); foe('trimmer-5', 'trimmer', 122, -36, 26.4, 270); foe('miscast-2', 'miscast', 113, -36, 26.4, 270);
block(161.4, 41.6, 163.4, 44.4, -40, 0.8, 'counter'); ladler('ladler-3', 160.6, -40, 43, 90);
for (const [n, x, z] of [[1, 146, 29], [3, 157, 43]]) { block(x - 0.6, z - 0.6, x + 0.6, z + 0.6, -40, 0.9, 'counter'); foe(`strike-${n}`, 'striker', x, -40, z - 1.5, 0, { pose: 'work' }); foe(`strike-${n + 1}`, 'striker', x, -40, z + 1.5, 180, { pose: 'work' }); }
// Only three metres wide, and he comes here with all the lead of the foundry on him: no leadback here (docs/NUMBERS.md 17).
foe('road-1', 'tethered', 84, -52, 28.5, 90);

// ───── The same six things on every storey, always in the same order; on the second and the fourth nothing is said about them.
const { sign } = t;
for (const [x0, z0, x1, z1, y] of [[84, 58.6, 92, 59.4, 8], [130.6, 56, 131.4, 62, 8], [112, 78.6, 120, 79.4, -8], [83, 40.6, 91, 41.4, -16], [84.6, 44, 85.4, 52, -32], [148, 46.6, 156, 47.4, -40]]) block(x0, z0, x1, z1, y, 2, 'shelf');
sign('look-shelf1', 88, 8, 57.8, 0); sign('look-gap', 129.8, 8, 59, 90); sign('look-shelf3', 87, -16, 42.2, 180); sign('look-shelf5', 152, -40, 45.8, 0);
sign('look-makeup', 110, -8, 72.2, 0); sign('look-block', 144.6, -40, 29, 90); sign('look-back', 162.6, -40, 45.4, 90); sign('look-grooves', 190, -40, 35, 90);
sign('board-square', 95.2, 8, 46, 270); sign('board-chain', 104, -8, 63.2, 180); sign('board-dots', 113, -36, 27.8, 0); sign('board-pier', 162.8, -40, 29.6, 90);

// What the flask can become (docs/GUIDE.md, part eight): of either thing one in every area. An end of rope, and salt where somebody sat.
t.item('flask-more', 'flask-more', 149, -24, 13); t.item('flask-better', 'flask-better', 48.6, -52, -4.6);

// ───── What they work with, where it was put down last: along the walls and at the feet of the piers, never two alike side by side. The middle stays free.
/** A thing with its body: half its width and half its depth as it stands. */
const put = (what, x, y, z, yaw, w, d, high) => { t.prop('p-' + what, x, y, z, yaw); block(x - w, z - d, x + w, z + d, y, high, 'unseen'); };
/** Pigs of lead somebody took off his back here: three or four, the last one on top of the others. */
const pigs = (x, y, z, turn = 0) => { [[-0.32, 0, 0, 12], [0.27, 0, 0.1, -31], [-0.06, 0.45, 0.04, 64], [0.2, 0, -0.44, 80]].slice(turn % 2, 4).forEach(([u, h, v, yaw]) => t.prop('p-burden', x + u, y + h, z + v, yaw + turn * 37)); block(x - 0.5, z - 0.5, x + 0.5, z + 0.5, y, 0.8, 'unseen'); };
/** Square pigs, all of one size, as they come out of the simplest form there is: [along, up, across, whether turned]. */
const squares = (x, y, z, list) => { for (const [u, h, v, q] of list) block(...(q ? [x + u - 0.2, z + v - 0.38, x + u + 0.2, z + v + 0.38] : [x + u - 0.38, z + v - 0.2, x + u + 0.38, z + v + 0.2]), y + h * 0.27, 0.262 + (h % 2) * 0.004, 'lead'); };
const HEAP = [[-0.8, 0, -0.42, 0], [0.02, 0, -0.47, 0], [0.86, 0, -0.38, 0], [-0.74, 0, 0.03, 0], [0.1, 0, 0.01, 0], [-0.62, 0, 0.5, 0], [-0.55, 1, -0.2, 1], [0.3, 1, -0.24, 0], [-0.1, 1, 0.1, 1], [0.05, 2, -0.17, 0], [1.3, 0, 0.45, 1]], FEW = [[0, 0, 0, 0], [0.1, 0, 0.46, 0], [0.04, 1, 0.2, 1], [-0.75, 0, 0.3, 1]];
// Above, forms for every kind of thing, whole and in order. Further down fewer; at the bottom nothing is cast any more but squares. It is never said.
put('molds', 90.9, 8, 46.6, 88, 2.1, 2.1, 1.2); put('trim', 86, 8, 45.6, 172, 1.1, 0.9, 1); pigs(80.2, 8, 58.6, 10); pigs(131, 8, 38, 11);
put('trim', 102.4, -8, 78.4, 8, 1.1, 0.9, 1); put('block', 96.8, -8, 78.6, 24, 0.6, 0.6, 0.9); put('ladle', 108.6, -8, 70.1, 215, 1.3, 1.3, 2); pigs(111, -8, 69.4, 3); pigs(131, -8, 73.4, 4);
put('trim', 81.8, -16, 55, 86, 0.9, 1.1, 1); pigs(92.4, -16, 41.4, 5);
put('ladle', 90.9, -32, 65.9, 30, 1.2, 1.2, 2); put('trim', 86, -32, 65.6, 97, 0.9, 1.1, 1); pigs(96.4, -32, 60.4, 1); pigs(85.2, -32, 55.2, 2); squares(86.4, -32, 62.6, FEW);
put('ladle', 113.6, -36, 34.2, 160, 1.3, 1.2, 2); squares(119.6, -36, 34.6, FEW); pigs(109, -36, 25.2, 6); put('trim', 135.4, -40, 34.3, 176, 1.1, 0.9, 1); squares(138.4, -40, 34.5, FEW);
squares(142.3, -40, 38.4, HEAP); squares(142.6, -40, 36.9, FEW); put('ladle', 151.6, -40, 26.2, 340, 1.2, 1.3, 2); squares(162.4, -40, 25.6, FEW); squares(145.8, -40, 46.9, HEAP); squares(162.6, -40, 39.6, [[0, 0, 0, 1], [0.02, 1, 0.05, 1]]);
// What they carry down to the lead road they lose on the way there: from the block of the first two to the low hole in the west wall.
// The grooves and the daylight draw everybody out to the quay, and the hole lies behind one's back: this and its new timber say that somebody still goes in there.
for (const [x, z, q, y] of [[144.5, 32.9, 1, -40], [143.9, 34.6, 0, -40], [142.9, 40.6, 0, -40], [141.3, 44.5, 1, -40]]) squares(x, y, z, [[0, 0, 0, q]]);
// And one at the very edge of the grooves: whoever follows those with his eyes comes past it.
squares(149.9, -40, 34.2, [[0, 0, 0, 0]]);
for (const z of [40.72, 44]) block(140.5, z, 140.86, z + 0.28, -40, 2.8, 'beam'); block(140.5, 40.5, 140.9, 44.5, -37.2, 0.34, 'beam');
// On every table lies a bar with a clean cut through it; the other half is gone, and there is not a crumb on the floor.
for (const [x, y, z, l] of [[111.3, -36, 29.7, 0.62], [115.2, -36, 29.3, 0.4], [119.4, -36, 29.6, 0.7], [121.3, -36, 29.2, 0.35], [89.2, -32, 30.2, 0.66], [92.6, -32, 29.8, 0.45], [102.3, -8, 78.3, 0.5], [135.6, -40, 34.3, 0.55]]) block(x - l, z - 0.17, x + l, z + 0.17, y + 1.0, 0.16, 'lead');
// The two grooves begin at the block where the two of them strike, go to the door and out to where the quay breaks off.
for (const [i, [x, z, yaw]] of [[164, 36, 90], [160, 36, 90], [156, 36, 55.4], [152.7, 33.73, 55.4], [149.4, 31.46, 55.4]].entries()) t.prop('p-groove', x, -40 + 0.003 * (i % 2), z, yaw);
// The sill of the door over the lamp's ladder: the wall below ends there.
pad(105, 35.45, 107, 36, -16, 'ledge', { thick: 0.5 });

// ───── At the end of every way there is something. They used to sit down before the shelves: a chair in the corner, turned to what stands on them.
const seat = (x, y, z, yaw) => put('chair', x, y, z, yaw, 0.38, 0.38, 1);
seat(79.2, 8, 45.2, 25); seat(81.4, -16, 43.6, 60);
put('block', 95.2, 8, 37.4, 12, 0.6, 0.6, 0.9); item('crumbs-7', 'crumb', 96.6, 8, 37.4, { count: 3 });
// On the balcony over the well: carried to the edge, and then not thrown in.
sign('look-fullladle', 125.4, -8, 65.6, 215); squares(95.4, -8, 63.2, FEW); put('ladle', 124.2, -8, 64, 70, 1.2, 1.2, 2);
// Out on the boards: set down where the wind is least, and never fetched. And a chair from which one sees nothing but the way out.
pigs(105, -24, 21.1, 7); seat(141.2, -24, 13.2, 135);
// At the foot of the long stairs one sits down before going up again. And in the low passage, where two cannot pass, whoever could not go on has let one bar down at the wall.
seat(136.7, -8, 78.6, 230); pigs(135.2, -8, 79, 3);
for (const [x, y, z, yaw] of [[58.4, -52, 29.1, 84], [77.2, -52, 27.9, 97], [98.6, -52, 29.12, 88], [130.05, -46, 27.95, 40], [130.1, -45.55, 27.95, 122]]) t.prop('p-burden', x, y, z, yaw);
// What has gone over the edge of the balcony lies in the pool, square, as ordered.
squares(102.2, -50, 38, HEAP); squares(102.4, -50, 66, HEAP); item('crumbs-8', 'crumb', 102, -50, 39.8, { count: 4 });
t.soffits();
// At the gate the last apron hangs on nobody. And who took the lead coat off, took it off one piece at a time: the arms down in the pool.
item('apron-arms', 'apron-arms', 130.6, 8, 64.6); item('plate-arms', 'plate-arms', 107, -50, 65.6);
export default t.data;
