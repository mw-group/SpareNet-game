// The Low Pan, with the foot of the pillar that leads to it (docs/LOWPAN.md). The pan is written down where it hangs at the first step of the
// scale, its floor at y -120, and never moves: what changes is where its one berth leads to (docs/SCALE.md, part two).
//
//   y  -60  x -14.. 14  the foot of the pillar, and half a berth in its east door
//   y  -75  x 205..238  the berth and the mooring gate: first lamp. The middle of the pan is seen over the roofs
//   y  -78 > -81        the fifth street, north; in it the sinking floor
//   y  -79 > -81        over the eaves, for the light; or y -90, the fourth street, for whoever sinks
//   y  -90 > -98        east: under the props
//   y  -98              south and west: the wellhead, second lamp, a ladder up to the first
//   y  -98 > -106       down to the middle
//   y -106, -111, -116  x 286..314  the place of the Bearer: three round floors, one under the other
import { area } from '../build.mjs';
import { berth, line } from './berth.mjs';

/** MUD=1: with the Mud Bed (mud.mjs), from where the dead wall is opened. */
const MUD = !!process.env.MUD;
const t = area('low', ['foundry', 'chain', 'street', ...(MUD ? ['mud'] : [])]);
const { pad, slope, wall, low, rail, cliff, block, foe, item, sign, sight, prop } = t;
const THICK = { thick: 1 }, ROCK = { look: 'cliff', t: 1.2 }, HOUSE = 'house', BED = -121;
t.data.sees = [];

const HERE = [0, 0, 0], THERE = [188, -15, 2.5];

// ───── 1. The foot of the pillar. The oldest stone, rubbed bright at the height of a shoulder.
pad(-14, -34, 14, -6, -60, 'stone', THICK); pad(14, -26, 22, -23, -60, 'stone', THICK);
t.walls(-14, -34, 14, -6, -60, 12, { look: 'shaft', t: 1.2, gaps: { e: [[-26, -23, 2.8], [-14, -11, 3.4]], ...(MUD && { w: [[-21.5, -18.5, 3.4]] }) } }); pad(-14.6, -34.6, 14.6, -5.4, -48, 'roof', THICK);
wall(14.6, -26, 22, -26, -60, 2.8, ROCK); wall(14.6, -23, 22, -23, -60, 2.8, ROCK); pad(14.6, -26.6, 22, -22.4, -57.2, 'roof');
for (const [x, z] of [[-7, -27], [7, -27], [-7, -13], [7, -13]]) block(x - 1.2, z - 1.2, x + 1.2, z + 1.2, -60, 12, 'pillar');
// The dead wall: it will be opened from the mud, one day.
if (MUD) t.door('root', -13.1, -21.5, -13.1, -18.5, -60, 3.4, [-15.4, -60, -20]); else block(-13.4, -22, -12.8, -18, -60, 3.6, 'stone'); sign('look-root', -11.6, -60, -20, 270); if (MUD) t.data.signs.at(-1).when = ['!low-root'];
foe('foot-1', 'leadback', 0, -60, -20, 90, { patrol: [[0, -60, -20], [10, -60, -20]] });
berth(t, ...HERE, 'w');

// ───── 2. The mooring gate. The lamp stands where one sees all of it: lights, and every one of them in the ground.
berth(t, ...THERE, 'e');
pad(218, -14, 238, 14, -75, 'stone', THICK); wall(218, -14, 218, 14, -75, 7, { look: HOUSE, t: 1, gaps: [[12.5, 15.5, 3.4]] });
low(218, -14, 229.6, -14, -75); low(232.4, -14, 238, -14, -75); low(238, -14, 238, 14, -75); wall(218, 14, 226, 14, -75, 4, { look: HOUSE }); low(236, 14, 238, 14, -75);
cliff(218, -13.4, 238, -13.4, BED, -75); cliff(237.4, -14, 237.4, 14, BED, -75); cliff(218.6, -14, 218.6, 14, BED, -75);
t.rest('mooring', 224, -75, -7, 60, [222.4, -75, -6.8, 60]); sign('board-mooring', 219.4, -75, 4, 270);

// ───── 3. The fifth street, laid on the roofs of the fourth: half doors, signs at one's knees, windows in the ground.
pad(226, 14, 236, 30, -75, 'stone', THICK); slope(226, 30, 236, 42, -78, -75, 's', 'steps', THICK); pad(226, 42, 244, 60, -78, 'stone', THICK); slope(244, 48, 256, 60, -81, -78, 'w', 'steps', THICK);
wall(226, 14, 226, 60, -78, 8, { look: HOUSE, t: 1 }); wall(226, 60, 292, 60, -81, 9, { look: HOUSE, t: 1 }); wall(236, 14, 236, 42, -78, 4.1, { look: HOUSE, t: 1 }); wall(236, 42, 244, 42, -78, 1.1, { look: 'low', t: 0.4 }); wall(244, 42, 244, 48, -78, 1.1, { look: 'low', t: 0.4 }); wall(244, 48, 262, 48, -81, 4.1, { look: HOUSE, t: 1 });
for (const [a, b, c, d, y] of [[226.6, 14, 226.6, 60, -76], [226, 59.4, 262, 59.4, -79], [235.4, 14, 235.4, 42, -76], [236, 42.6, 244, 42.6, -78], [243.4, 42, 243.4, 48, -78], [244, 48.6, 262, 48.6, -79]]) cliff(a, b, c, d, BED, y);
sign('look-halfdoor', 234.8, -75, 22, 90); sign('board-roof', 227.2, -75, 20, 270); sign('look-pane', 235, -78, 50, 0); item('rivet-1', 'rivet', 242.6, -78, 43.4); item('fifth-street', 'fifth-street', 227.4, -75, 27);
foe('pave-1', 'paving', 252, -80, 54, 270); foe('pave-2', 'paving', 262, -81, 51, 270);
// The sinking floor: three metres square, in the middle of the way. Whoever is heavy goes down with it to the fourth street.
pad(256, 48, 271, 60, -81, 'stone', THICK); pad(271, 48, 275, 52, -81, 'stone', THICK); pad(271, 56, 275, 60, -81, 'stone', THICK); pad(275, 48, 292, 60, -81, 'ledge', THICK);
pad(271, 52, 275, 56, -81, 'planks', { thick: 0.3 }); t.lift('sink-1', [273, -90, 54], [273, -81, 54], 90, { needs: 2, self: true });
low(262, 48, 292, 48, -81); low(292, 48, 292, 54, -81); low(292, 58, 292, 60, -81);

// ───── 4. For the light: from roof to roof, boards between, the whole pan in sight.
pad(292, 54, 302, 58, -81, 'planks', { thick: 0.3 }); slope(302, 54, 308, 58, -81, -79, 'e', 'planks', { thick: 0.3 }); pad(308, 53, 322, 59, -79, 'planks', { thick: 0.3 }); slope(322, 54, 328, 58, -81, -79, 'w', 'planks', { thick: 0.3 }); pad(328, 54, 334, 58, -81, 'planks', { thick: 0.3 }); slope(334, 54, 350, 58, -90, -81, 'w', 'steps', THICK);
rail(292, 54, 302, 54, -81, -81); rail(308, 53, 322, 53, -79, -79); rail(308, 59, 322, 59, -79, -79); rail(334, 54, 350, 54, -81, -90); rail(334, 58, 350, 58, -81, -90);
for (let i = 0; i < 14; i++) block(334 + i, 54.04, 335 + i, 57.96, -90, 7.95 - i * 0.5625, 'ledge');
foe('turn-1', 'turntaker', 316, -79, 56, 270); item('carry-strap', 'carry-strap', 320.6, -79, 53.8);
// For the heavy: the fourth street. Doors on both sides, the fifth street for a sky.
// The lead lies across the whole street, twice; in the second there is a stone one can stand on.
for (const [a, b, c, d] of [[262, 48, 300, 62], [308, 48, 316, 62], [328, 48, 350, 62], [320.5, 53.4, 323.7, 56.6]]) pad(a, b, c, d, -90, 'stone', THICK);
for (const [a, b, c, d] of [[300, 48, 308, 62], [316, 48, 320.5, 62], [323.7, 48, 328, 62], [320.5, 48, 323.7, 53.4], [320.5, 56.6, 323.7, 62]]) pad(a, b, c, d, -90.25, 'lead', THICK);
wall(262, 48, 262, 62, -90, 8, { look: HOUSE, t: 1 }); wall(262, 62, 350, 62, -90, 18, { look: HOUSE, t: 1 }); wall(262, 47.4, 292, 47.4, -90, 8, { look: HOUSE, t: 1 }); wall(292, 47.4, 350, 47.4, -90, 5, { look: HOUSE, t: 1 });
for (const [x, z] of [[276, 49], [288, 49], [276, 60.4], [288, 60.4]]) block(x, z, x + 0.8, z + 0.8, -90, 8, 'pillar');
for (const x of [298, 310, 319.8, 331]) for (const z of [53.4, 58.4]) block(x, z, x + 0.5, z + 0.5, x === 319.8 ? -90.3 : -90, x === 310 ? 10.6 : x === 319.8 ? 10.9 : 8.6, 'beam');
foe('sunk-1', 'sunk', 303.4, -90.25, 55, 270); foe('sunk-2', 'sunk', 325.8, -90.25, 55, 270); item('paving-shield', 'paving-shield', 322.8, -90, 55); item('crumbs-2', 'crumb', 264, -90, 60, { count: 6 });
cliff(262, 61.4, 350, 61.4, BED, -90);

// ───── 5. Under the props: a roof on posts, on it a street, on that a roof. South along the east side, always a little lower.
pad(350, 30, 364, 62, -90, 'stone', THICK); slope(350, 18, 364, 30, -94, -90, 'n', 'steps', THICK); pad(350, -2, 364, 18, -94, 'stone', THICK); slope(350, -14, 364, -2, -98, -94, 'n', 'steps', THICK); pad(350, -60, 364, -14, -98, 'stone', THICK);
wall(364, -60, 364, 62, -98, 16, { look: HOUSE, t: 1 }); wall(350, 62, 364, 62, -90, 8, { look: HOUSE, t: 1 }); wall(350, 30, 350, 48, -98, 16, { look: HOUSE, t: 1 }); wall(350, -46, 350, 30, -98, 16, { look: HOUSE, t: 1 }); pad(349.4, -60.6, 364.6, 48, -82, 'roof', THICK);
for (const z of [40, 24, 12, 4, -20, -30, -40, -50]) for (const x of [353.4, 360]) { const y = z > 30 ? -90 : z > 18 ? -94 : z > -2 ? -94 : -98; block(x, z, x + 0.6, z + 0.6, y, -83 - y, 'brace'); }
for (const [z0, z1, y] of [[-46, -18, -88.4], [2, 16, -87.4]]) pad(350.5, z0, 363.5, z1, y, 'planks', THICK);
cliff(363.4, -60, 363.4, 62, BED, -98); cliff(350.6, -46, 350.6, 46, BED, -98); cliff(350.6, 46, 350.6, 62, BED, -90); sign('board-props', 351.4, -90, 34, 270); sign('look-layers', 354.8, -94, 8, 90);
foe('pave-3', 'paving', 356.6, -98, -22, 0); foe('turn-2', 'turntaker', 357.4, -98, -27, 0); item('bearer-body', 'bearer-body', 362.4, -98, -58.6); item('bearer-legs', 'bearer-legs', 351.6, -98, -58.8); item('bearer-arms', 'bearer-arms', 362.6, -94, 0); item('bearer-head', 'bearer-head', 351.4, -90, 60.6); item('turns', 'turns', 362.6, -98, -36);

// ───── 6. West again along the south side, and the wellhead: dry ground, lead on three sides of it.
pad(262, -60, 350, -46, -98, 'stone', THICK); wall(262, -60, 364, -60, -98, 9, { look: HOUSE, t: 1 }); wall(288, -46, 350, -46, -98, 5, { look: HOUSE, t: 1 }); cliff(222, -59.4, 350, -59.4, BED, -98); cliff(262, -46.6, 350, -46.6, BED, -98);
block(318, -56, 324, -52, -98, 3, HOUSE); block(296, -60, 302, -54, -98, 4, HOUSE);
foe('turn-3', 'turntaker', 308, -98, -50, 90); foe('pave-4', 'paving', 330, -98, -49, 90);
const pool = (x0, z0, x1, z1) => pad(x0, z0, x1, z1, -98.25, 'lead', THICK);
pad(222, -44, 262, -14, -98, 'stone', THICK); pool(222, -60, 262, -52); pad(240, -52, 262, -44, -98, 'stone', THICK); pool(222, -52, 240, -44);
wall(222, -60, 222, -14, -98, 5, { look: HOUSE, t: 1 }); wall(222, -60, 262, -60, -98, 5, { look: HOUSE, t: 1 }); wall(238, -14, 262, -14, -98, 5, { look: HOUSE, t: 1 }); wall(262, -30, 262, -14, -98, 1.1, { look: 'low', t: 0.4 }); cliff(222.6, -60, 222.6, -14, BED, -98); cliff(222, -14.6, 254, -14.6, BED, -98); cliff(259, -14.6, 262, -14.6, BED, -98); cliff(254, -14.6, 259, -14.6, -112.6, -98); cliff(261.4, -30, 261.4, -14, BED, -98);
t.rest('wellhead', 246, -98, -24, 120, [246.2, -98, -22.4, 130]);
t.ladder('up', [231, -98, -14.4], [231, -75, -12.4], 0, { first: 'low' });
foe('sunk-3', 'sunk', 252, -98.25, -56, 0); foe('sunk-4', 'sunk', 232, -98.25, -56, 0); foe('sunk-5', 'sunk', 228, -98.25, -47, 0); sign('look-swept', 250, -98, -40, 90);
// What lies here lies on the far side of the lead.
item('prop-post', 'prop-post', 224.6, -98.25, -58); item('crumbs-3', 'crumb', 260.4, -98.25, -58.4, { count: 5 }); item('put-it-here', 'put-it-here', 260.4, -98, -16);

// ───── 7. Everything slides towards the middle. The bearers walk here one by one, set down what they carry, and turn round. They do not fight.
pad(262, -46, 270, -30, -98, 'stone', THICK); slope(270, -44, 288, -32, -104, -98, 'w', 'steps', THICK); pad(288, -45, 312, -32, -104, 'stone', THICK); slope(295, -32, 305, -20, -106, -104, 's', 'steps', THICK); pad(295, -20, 305, -14.5, -106, 'stone', THICK);
low(270, -30, 262, -30, -98); wall(270, -46, 288, -46, -104, 11, { look: HOUSE, t: 1 }); wall(288, -45, 312, -45, -104, 7, { look: HOUSE, t: 1 }); wall(312, -45, 312, -32, -104, 5, { look: HOUSE, t: 1 }); rail(270, -44.2, 288, -44.2, -98, -104, 'low'); rail(270, -31.8, 288, -31.8, -98, -104, 'low'); low(270, -46, 270, -44.2, -98); low(270, -31.8, 270, -30, -98);
low(288, -32, 295, -32, -104); low(305, -32, 312, -32, -104); rail(294.8, -32, 294.8, -20, -104, -106, 'low'); rail(305.2, -32, 305.2, -20, -104, -106, 'low'); wall(294.8, -20, 294.8, -13.6, -106, 4, ROCK); wall(305.2, -20, 305.2, -13.6, -106, 4, ROCK);
for (const [a, b, c, d, y] of [[262, -30.6, 270, -30.6, -98], [270, -32.6, 288, -32.6, -104], [288, -32.6, 295, -32.6, -104], [305, -32.6, 312, -32.6, -104], [269.4, -46, 269.4, -30, -98], [270, -43.4, 288, -43.4, -104], [288, -43.4, 312, -43.4, -104], [295.6, -20, 295.6, -15.2, -106], [304.4, -20, 304.4, -15.2, -106], [295.6, -32, 295.6, -20, -106], [304.4, -32, 304.4, -20, -106]]) cliff(a, b, c, d, BED, y);
sign('board-load', 306.6, -104, -34, 60); sign('look-nolist', 311, -104, -39, 90);

// He has come down to take back his own piece. They all look the same.
t.person('claimer', 'claimer', 308.4, -104, -37.4, 300); t.body(308.4, -104, -37.4, 300, 0.7, -0.3, 0.3, 1.6);
for (const [x, z, w, d, h] of [[309.4, -36.6, 1.4, 1, 0.7], [309.6, -38.6, 1, 1.2, 0.9], [307.6, -35, 1.2, 0.9, 0.5], [306.6, -39.4, 0.9, 0.9, 0.6]]) block(x, z, x + w, z + d, -104, h, 'lead');

// ───── 8. The middle. Three round floors, one straight under the other, no edge left of the two upper ones: whoever stands anywhere falls.
const round = (r, n = 16) => Array.from({ length: n }, (_, i) => { const a = (i + 0.5) / n * 2 * Math.PI; return [300 + Math.sin(a) * r / Math.cos(Math.PI / n), Math.cos(a) * r / Math.cos(Math.PI / n)]; });
/** A wall round the middle; between two sides nothing is built where `open` says so. */
const ring = (r, y, high, open = () => false) => round(r).forEach(([x, z], i, all) => { const [X, Z] = all[(i + 1) % 16]; if (!open((x + X) / 2, (z + Z) / 2)) wall(x, z, X, Z, y, high, { ...ROCK, t: 1 }); });
const disc = (r, y, look, more) => t.floor(round(r).map(([x, z]) => [x, z, y]), look, { thick: 1, ...more });
disc(14.5, -106, 'stone', { layer: 1 }); disc(14.46, -111, 'stone', { layer: 2 }); disc(14.46, -116, 'lead');
// Down to the bed all round: open in the south where he comes in, and in the west at the bottom.
const south = (x, z) => z < -14 && Math.abs(x - 300) < 1, west = (x, z) => x < 286 && Math.abs(z) < 1;
ring(14.5, BED - 5, -96 - BED, (x, z) => south(x, z) || west(x, z)); ring(14.5, -112.4, 11.4, (x, z) => !west(x, z)); ring(14.5, BED - 5, -101.6 - BED, (x, z) => !south(x, z)); ring(14.5, BED - 5, -112.1 - BED, (x, z) => !west(x, z));
// What is left over at the entrance, beside the opening of one side of the ring.
for (const [a, b] of [[295, 297.2], [302.8, 305]]) wall(a, -14.1, b, -14.1, -106, 4, ROCK);
// `things`: what can still be told apart in the lowest floor; he takes care not to step on it.
foe('bearer', 'allbearer', 300, -106, 4, 180, { room: 'low-middle', things: [[296, 5], [304.6, 4], [306.6, -1.6], [303, -5.8], [296.6, -5], [293.6, 1.6], [300.6, 7.2]] });
t.room('middle', 'allbearer', round(13.6), -122, -98, [{ a: [297, -14.7], b: [303, -14.7], y0: -106, y1: -101 }], { gives: 'shoe-tag' });
// The way out, at the bottom: a door that yields to who has the tag, a passage, a hoist beside the second lamp.
pad(258, -1.5, 285.54, 1.5, -116, 'ledge', THICK); pad(255, -26, 258, 1.5, -116, 'ledge', THICK);
wall(258, 1.5, 285.6, 1.5, -116, 3, ROCK); wall(258, -1.5, 285.6, -1.5, -116, 3, ROCK); wall(254.4, 1.5, 258, 1.5, -116, 3, ROCK); wall(255, -26, 255, 1.5, -116, 3, ROCK); wall(258, -26, 258, -1.5, -116, 3, ROCK); wall(255, -26, 258, -26, -116, 3, ROCK);
pad(258, -2.1, 285, 2.1, -113, 'roof'); pad(254.4, -21.6, 258.6, 2.1, -113, 'roof');
t.door('bottom', 283.6, -0.95, 283.6, 0.95, -116, 2.9, [286.2, -116, 0], { key: 'shoe-tag' });
wall(255, -26, 255, -21.6, -113, 14.4, ROCK); wall(258, -26, 258, -21.6, -113, 14.4, ROCK); wall(255, -26, 258, -26, -113, 14.4, ROCK); wall(255, -21.6, 258, -21.6, -113, 14.4, ROCK);
t.lift('out', [256.5, -116, -23.6], [256.5, -98, -23.6], 0, { first: 'low' });
sign('look-oldcast', 293, -116, 5, 0); sign('look-firstlead', 306, -116, -4, 90);
// The bed of the pan, for whoever looks over a railing.
for (const [x0, z0, x1, z1] of [[222, -84, 262, 84], [262, 16, 380, 84], [262, -84, 380, -16], [316, -16, 380, 16]]) pad(x0, z0, x1, z1, BED, 'lead', THICK);
// The houses between the ways: low enough that the middle is seen from the first lamp.
for (const [x0, z0, x1, z1, top] of [[246, 18, 282, 40, -87], [286, 20, 344, 44, -95], [320, -28, 344, 16, -90], [240, -8, 258, 12, -86], [262, -26, 284, 14, -101]]) { const y = x0 < 270 && z0 < 0 ? -112.6 : BED; block(x0, z0, x1, z1, y, top - y, HOUSE); }

t.data.seams = [{ to: 'foundry', a: [22, -26], b: [22, -23], y0: -60, y1: -57.2 }];
t.data.joins = [{ id: 'low-berth-3', to: 'street', at: 'street-berth', ...line(...THERE), when: [3] }, { id: 'deep-berth', to: 'low', at: 'low-berth-1', ...line(...HERE), when: [1] }, { id: 'low-berth-1', to: 'low', at: 'deep-berth', ...line(...THERE), when: [1] },
  { id: 'low-berth-2', to: 'foundry', at: 'foundry-berth', ...line(...THERE), when: [2] }];
t.data.seams.push({ to: 'foundry', ...line(...THERE), y1: -71.6, when: [2] });

// ───── What one is to see.
sight([237.4, -73.3, 0], [300, -101, 0], 'the middle, from before the first lamp');
sight([261.4, -96.3, -28], [300, -100.4, 0], 'his back, from the wellhead');
sight([314, -77.3, 53.6], [300, -101, 4], 'the middle, from the eaves');
sight([273, -88.3, 50], [312, -88.4, 52], 'along the fourth street');

// What the flask can become (docs/GUIDE.md, part eight): of either thing one in every area. An end of rope, and salt where somebody sat.
t.item('flask-more', 'flask-more', -12.6, -60, -32.4); t.item('flask-better', 'flask-better', 290.8, -81, 59);

// ───── That there are streets under the street (docs/LOWPAN.md, part two). Painted parts of sw-low-1; what is not made yet is not drawn.
// The light comes out of the ground: at the mooring, before one has taken a step, and on every roof between here and the middle.
for (const [x, z, yaw] of [[229.4, 2.6, 12], [234.2, -4.2, 95], [224.2, 9.4, 0]]) prop('p-pane', x, -75, z, yaw);
for (const [x, y, z, yaw] of [[251, -87, 22, 0], [257.6, -87, 33.4, 90], [268.4, -87, 25, 90], [276, -87, 36, 0], [246, -86, 3.4, 0], [252.4, -86, -4, 90], [269, -101, -9, 90], [277, -101, 4.6, 0], [296, -95, 27, 0], [311, -95, 38, 90], [330.4, -95, 26, 0], [327.4, -90, 6, 0], [337, -90, -11, 90]]) prop('p-pane', x, y, z, yaw);
prop('p-pane-dark', 263.4, -87, 30.4, 0); prop('p-pane-dark', 320.4, -95, 32, 90);
// The first twenty metres of the fifth street: two half doors, three windows, not evenly.
prop('p-halfdoor', 235.5, -75, 22, 270); prop('p-lowsign', 235.15, -75, 23.7, 270); prop('p-halfdoor', 226.5, -75, 16.6, 90); prop('p-lowwindow', 226.5, -75, 23.4, 90);
prop('p-pane', 231.6, -75, 18, 5); prop('p-pane', 229.4, -75, 25.4, 85); prop('p-pane-dark', 233, -75, 28.2, 0);
// The one that is wiped from below. Three metres round it there is no other.
prop('p-pane-clean', 235, -78, 50, 0); prop('p-pane', 229.4, -78, 55.6, 90); prop('p-pane-dark', 241.8, -78, 57, 0);
prop('p-lowwindow', 226.5, -78, 48.6, 90); prop('p-halfdoor', 238.6, -78, 59.5, 180); prop('p-lowsign', 240.4, -78, 59.15, 180);
prop('p-halfdoor', 259.4, -81, 48.5, 0); prop('p-lowwindow', 266, -81, 59.5, 180); prop('p-halfdoor', 283.2, -81, 59.5, 180); prop('p-pane', 264.4, -81, 56.8, 90); prop('p-pane', 279.4, -81, 51, 0);
// The fourth, older: here the doors have sunk as well, and more of the windows are dark.
prop('p-halfdoor', 270.4, -90, 61.5, 180); prop('p-lowwindow', 283, -90, 61.5, 180); prop('p-halfdoor', 281.6, -90, 47.9, 0); prop('p-lowsign', 283.4, -90, 48.25, 0); prop('p-halfdoor', 312, -90, 61.5, 180); prop('p-lowwindow', 340, -90, 61.5, 180); prop('p-lowwindow', 335.4, -90, 47.9, 0);
prop('p-pane', 267.4, -90, 52, 0); prop('p-pane-dark', 284.4, -90, 56.4, 90); prop('p-pane', 295.4, -90, 51.4, 0); prop('p-pane-dark', 337, -90, 59.4, 0);
// East, under the props: a slab, a post, the edge of a roof, and again a slab and a post. Three such layers are seen beside one.
for (const [z0, z1, y] of [[2, 16, -91], [-46, -18, -94.6], [-46, -18, -91.4]]) for (const [x0, x1] of [[350.5, 353], [361, 363.5]]) pad(x0, z0, x1, z1, y, 'roof', { thick: 0.35 });
// Lead dust and scraps lie everywhere by the wellhead, but for one round place, as large as somebody who sits.
for (let i = 0; i < 46; i++) {
  const a = i * 2.39996, far = 1.25 + Math.sqrt(i / 46) * 2.6, x = 250 + Math.sin(a) * far, z = -40 + Math.cos(a) * far, wide = 0.1 + ((i * 7) % 5) * 0.045, n = 3 + (i % 3);
  t.floor(Array.from({ length: n }, (_, k) => { const b = a + k / n * 2 * Math.PI; return [x + Math.sin(b) * wide, z + Math.cos(b) * wide * (0.6 + (i % 4) * 0.15), -97.985 + (i % 5) * 0.004]; }), 'lead', { thick: 0.04 });
}

// ───── The chain that holds the pan (docs/CHAIN.md). Once nobody down here carries everything any more, a basket goes up along it, out of the
// middle and through the open air to a landing at the lowest link, and through the same porch as elsewhere into the chain itself.
{
  const from = [t.data.floors.length, t.data.walls.length], when = [2, 3];
  pad(310.4, -3, 322, 3, -72, 'planks', { thick: 0.4 }); low(310.4, -3.1, 322, -3.1, -72); low(310.4, 3.1, 322, 3.1, -72); low(310.3, -3, 310.3, 3, -72); wall(322, -3.2, 322, -1.8, -72, 3.4, ROCK); wall(322, 1.8, 322, 3.2, -72, 3.4, ROCK);
  for (const q of [...t.data.floors.slice(from[0]), ...t.data.walls.slice(from[1])]) q.when = when;
  berth(t, 308, -12, 12.5, 'w', when); t.lift('chainbasket', [312, -116, 0], [312, -72, 0], 90, { when });
  t.data.seams.push({ to: 'chain', ...line(308, -12, 12.5), y1: -68.6, when });
  t.data.joins.push({ id: 'low-porch', to: 'chain', at: 'chain-porch', ...line(308, -12, 12.5), when });
}

if (MUD) { pad(-14.6, -21.5, -14, -18.5, -60, 'stone', { thick: 1 }); berth(t, -44.6, 0, -17.5, 'e'); t.data.joins.push({ id: 'low-rootporch', to: 'mud', at: 'mud-rootporch', ...line(-44.6, 0, -17.5) }); }
t.soffits();
export default t.data;
