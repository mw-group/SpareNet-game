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

/** MUD=0 leaves out; otherwise with the Mud Bed (mud.mjs), from where the dead wall is opened. */
const MUD = process.env.MUD !== '0';
const t = area('low', ['foundry', 'chain', 'street', ...(MUD ? ['mud'] : [])]);
const { pad, slope, wall, low, rail, cliff, block, foe, item, sign, sight, prop } = t;
const THICK = { thick: 1 }, ROCK = { look: 'cliff', t: 1.2 }, HOUSE = 'house', BED = -121;
t.data.sees = [];

const r3 = (v) => Math.round(v * 1000) / 1000;
const HERE = [0, 0, 0], THERE = [188, -15, 2.5];

// ───── 1. The foot of the pillar. The oldest stone, rubbed bright at the height of a shoulder.
pad(-14, -34, 14, -6, -60, 'stone', THICK); pad(14, -26, 22, -23, -60, 'stone', THICK);
t.walls(-14, -34, 14, -6, -60, 12, { look: 'shaft', t: 1.2, gaps: { e: [[-26, -23, 2.8], [-14, -11, 3.4]], ...(MUD && { w: [[-21.5, -18.5, 3.4]] }) } }); pad(-14.6, -34.6, 14.6, -5.4, -48, 'roof', THICK);
wall(14.6, -26, 22, -26, -60, 2.8, ROCK); wall(14.6, -23, 22, -23, -60, 2.8, ROCK); pad(14.6, -26.6, 22, -22.4, -57.2, 'roof');
for (const [x, z] of [[-7, -27], [7, -27], [-7, -13], [7, -13]]) block(x - 1.2, z - 1.2, x + 1.2, z + 1.2, -60, 12, 'pillar');
// The dead wall: it will be opened from the mud, one day.
if (MUD) { t.door('root', -13.1, -21.5, -13.1, -18.5, -60, 3.4, [-15.4, -60, -20]); t.data.walls.at(-1).look = 'unseen'; } else block(-13.4, -22, -12.8, -18, -60, 3.6, 'unseen'); prop('p-deadwall', -13.09, -60, -20, 90); if (MUD) t.data.props.at(-1).when = ['!low-root']; sign('look-root', -11.6, -60, -20, 270); if (MUD) t.data.signs.at(-1).when = ['!low-root'];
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
for (const [a, b, c, d, y] of [[226.6, 14, 226.6, 60, -78], [226, 59.4, 262, 59.4, -81], [235.4, 14, 235.4, 42, -78], [236, 42.6, 244, 42.6, -78], [243.4, 42, 243.4, 48, -78], [244, 48.6, 262, 48.6, -81]]) cliff(a, b, c, d, BED, y);
sign('look-halfdoor', 234.8, -75, 22, 90); sign('board-roof', 227.2, -75, 20, 270); sign('look-pane', 235, -78, 50, 0); item('rivet-1', 'rivet', 242.6, -78, 43.4); item('fifth-street', 'fifth-street', 227.4, -75, 27);
foe('pave-1', 'paving', 240, -78, 52, 270); foe('pave-2', 'paving', 262, -81, 51, 270);
// The sinking floor: three metres square, in the middle of the way. Whoever is heavy goes down with it to the fourth street.
pad(256, 48, 271, 60, -81, 'stone', THICK); pad(271, 48, 275, 52, -81, 'stone', THICK); pad(271, 56, 275, 60, -81, 'stone', THICK); pad(275, 48, 292, 60, -81, 'ledge', THICK);
pad(271, 52, 275, 56, -81, 'planks', { thick: 0.3, felt: true }); /* what is seen there is the plate that sinks (scene.ts) */ t.lift('sink-1', [273, -90, 54], [273, -81, 54], 90, { needs: 2, self: true });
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
foe('sunk-1', 'sunk', 303.4, -90.25, 55, 270); foe('sunk-2', 'sunk', 325.8, -90.25, 55, 270); item('paving-shield', 'paving-shield', 322.8, -90, 55); /* folded, before the bed that was made for the last time */ item('quilt', 'quilt', 331.6, -90, 58.9); item('crumbs-2', 'crumb', 264, -90, 60, { count: 6 });
cliff(262, 61.4, 350, 61.4, BED, -90.5);

// ───── 5. Under the props: a roof on posts, on it a street, on that a roof. South along the east side, always a little lower.
pad(350, 30, 364, 62, -90, 'stone', THICK); slope(350, 18, 364, 30, -94, -90, 'n', 'steps', THICK); pad(350, -2, 364, 18, -94, 'stone', THICK); slope(350, -14, 364, -2, -98, -94, 'n', 'steps', THICK); pad(350, -60, 364, -14, -98, 'stone', THICK);
wall(364, -60, 364, 62, -98, 16, { look: HOUSE, t: 1 }); wall(350, 62, 364, 62, -90, 8, { look: HOUSE, t: 1 }); wall(350, 30, 350, 48, -98, 16, { look: HOUSE, t: 1 }); wall(350, -46, 350, 30, -98, 16, { look: HOUSE, t: 1 }); pad(349.4, -60.6, 364.6, 48, -82, 'roof', THICK);
// What is seen of the posts are props one on the other (models.ts, LOW).
for (const z of [40, 24, 12, 4, -20, -30, -40, -50]) for (const x of [353.4, 360]) { const y = z > 30 ? -90 : z > 18 ? -94 : z > -2 ? -94 : -98; block(x, z, x + 0.6, z + 0.6, y, -83 - y, 'unseen'); }
for (const [z0, z1, y] of [[-46, -18, -88.4], [2, 16, -87.4]]) pad(350.5, z0, 363.5, z1, y, 'planks', THICK);
cliff(363.4, -60, 363.4, 62, BED, -98); cliff(350.6, -46, 350.6, 46, BED, -98); cliff(350.6, 46, 350.6, 62, BED, -90); sign('board-props', 351.4, -90, 34, 270); sign('look-layers', 354.8, -94, 8, 90);
foe('pave-3', 'paving', 356.6, -98, -22, 0); foe('turn-2', 'turntaker', 357.4, -98, -27, 0); item('bearer-body', 'bearer-body', 362.4, -98, -58.6); item('bearer-legs', 'bearer-legs', 351.6, -98, -58.8); item('bearer-arms', 'bearer-arms', 362.6, -94, 0); item('bearer-head', 'bearer-head', 351.4, -90, 60.6); item('turns', 'turns', 362.6, -98, -36);

// ───── 6. West again along the south side, and the wellhead: dry ground, lead on three sides of it.
pad(262, -60, 350, -46, -98, 'stone', THICK); wall(262, -60, 364, -60, -98, 9, { look: HOUSE, t: 1 }); wall(288, -46, 350, -46, -98, 5, { look: HOUSE, t: 1 }); cliff(222, -59.4, 262, -59.4, BED, -98.5); cliff(262, -59.4, 350, -59.4, BED, -98); cliff(262, -46.6, 350, -46.6, BED, -98);
block(318, -56, 324, -52, -98, 3, HOUSE); block(296, -60, 302, -54, -98, 4, HOUSE);
foe('turn-3', 'turntaker', 308, -98, -50, 90); foe('pave-4', 'paving', 330, -98, -49, 90);
const pool = (x0, z0, x1, z1) => pad(x0, z0, x1, z1, -98.25, 'lead', THICK);
pad(222, -44, 262, -14, -98, 'stone', THICK); pool(222, -60, 262, -52); pad(240, -52, 262, -44, -98, 'stone', THICK); pool(222, -52, 240, -44);
wall(222, -60, 222, -14, -98, 5, { look: HOUSE, t: 1 }); wall(222, -60, 262, -60, -98, 5, { look: HOUSE, t: 1 }); wall(238, -14, 262, -14, -98, 5, { look: HOUSE, t: 1 }); wall(262, -30, 262, -14, -98, 1.1, { look: 'low', t: 0.4 }); cliff(222.6, -60, 222.6, -44, BED, -98.5); cliff(222.6, -44, 222.6, -14, BED, -98); cliff(222, -14.6, 254, -14.6, BED, -98); cliff(259, -14.6, 262, -14.6, BED, -98); cliff(254, -14.6, 259, -14.6, -112.6, -98); cliff(261.4, -30, 261.4, -14, BED, -98);
// Lead lies lower than paving: beside it the walls go down as far.
for (const [a, b, c, d, y] of [[222, -60, 222, -44, -98], [222, -60, 262, -60, -98], [262, 62, 350, 62, -90], [262, 48, 262, 62, -90]]) wall(a, b, c, d, y - 1, 1, { look: HOUSE, t: 1 }); wall(262, 47.4, 350, 47.4, -112, 22, { look: HOUSE, t: 1 });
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

// Here stands who has come down to take back his own piece (content/people.ts, claimer).
t.person('claimer', 'claimer', 308.4, -104, -37.4, 300); t.body(308.4, -104, -37.4, 300, 0.7, -0.35, 0.7, 1.6);
// They all look the same.
for (const [x, z, across] of [[309.9, -36.3, 1], [310.1, -38.1, 0], [308.1, -34.7, 0], [307, -39, 1]]) { const [w, d] = across ? [0.2, 0.38] : [0.38, 0.2]; block(x - w, z - d, x + w, z + d, -104, 0.262, 'lead'); }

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
// Above the passage the shaft is wider by its walls: room for the eye behind whoever rides.
wall(253.8, -27.2, 253.8, -20.4, -113, 14.4, ROCK); wall(259.2, -27.2, 259.2, -20.4, -113, 14.4, ROCK); wall(253.8, -27.2, 259.2, -27.2, -113, 14.4, ROCK); wall(253.8, -20.4, 259.2, -20.4, -113, 14.4, ROCK);
t.lift('out', [256.5, -116, -23.6], [256.5, -98, -23.6], 0, { first: 'low' });
// Over the shaft the frame its rope runs over: two posts and a bar, as over any well.
for (const x of [254.1, 258.6]) block(x, -23.75, x + 0.3, -23.45, -98, 4.75, 'beam'); block(253.8, -23.72, 259.2, -23.48, -93.5, 0.28, 'beam');
sign('look-oldcast', 293, -116, 5, 0); /* The first things that were ever cast; somebody has given each a place of its own. */ prop('p-firstcast-left', 298.3, -116, 4.6, 285); prop('p-firstcast-mid', 305.4, -116, -6.4, 40); prop('p-firstcast-right', 294.3, -116, -3.6, 60); prop('p-firstlead', 306.9, -116, -4, 20); sign('look-firstlead', 306, -116, -4, 90);
// The bed of the pan, for whoever looks over a railing.
for (const [x0, z0, x1, z1] of [[222, -84, 262, 84], [262, 16, 380, 84], [262, -84, 380, -16], [316, -16, 380, 16]]) pad(x0, z0, x1, z1, BED, 'lead', THICK);
// The houses between the ways: low enough that the middle is seen from the first lamp.
for (const [x0, z0, x1, z1, top] of [[246, 18, 282, 40, -87], [286, 20, 344, 44, -95], [320, -28, 344, 16, -90], [240, -8, 258, 12, -86], [262, -26, 284, 14, -101]]) { const y = x0 < 270 && z0 < 0 ? -112.6 : BED; block(x0, z0, x1, z1, y, top - y, HOUSE); }

t.data.seams = [{ to: 'foundry', a: [22, -26], b: [22, -23], y0: -60, y1: -57.2, near: 18 }];
t.data.joins = [{ id: 'low-berth-3', to: 'street', at: 'street-berth', ...line(...THERE), when: [3] }, { id: 'deep-berth', to: 'low', at: 'low-berth-1', ...line(...HERE), when: [1] }, { id: 'low-berth-1', to: 'low', at: 'deep-berth', ...line(...THERE), when: [1] },
  { id: 'low-berth-2', to: 'foundry', at: 'foundry-berth', ...line(...THERE), when: [2] }];
t.data.seams.push({ to: 'foundry', ...line(...THERE), y1: -71.6, when: [2] }, { to: 'street', ...line(...THERE), y1: -71.6, when: [3] });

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
prop('p-halfdoor', 259.4, -81, 48.5, 0); prop('p-lowwindow', 266, -81, 59.5, 180); prop('p-halfdoor', 283.2, -81, 59.5, 180); prop('p-pane', 264.4, -81, 56.8, 90); prop('p-pane', 278, -81, 52.4, 0);
// The fourth, older: here the doors have sunk as well, and more of the windows are dark.
prop('p-halfdoor', 270.4, -90, 61.5, 180); prop('p-lowwindow', 283, -90, 61.5, 180); prop('p-halfdoor', 281.6, -90, 47.9, 0); prop('p-lowsign', 283.4, -90, 48.25, 0); prop('p-halfdoor', 312, -90, 61.5, 180); prop('p-lowwindow', 340, -90, 61.5, 180); prop('p-lowwindow', 335.4, -90, 47.9, 0);
prop('p-pane', 267.4, -90, 52, 0); prop('p-pane-dark', 284.4, -90, 56.4, 90); prop('p-pane', 295.4, -90, 51.4, 0); prop('p-pane-dark', 337, -90, 59.4, 0);
// Over the doors that have sunk they have moved up: a lit window here and there in the long walls along the way, never two at one height.
for (const [x, y, z, yaw] of [[226.5, -71.9, 19.7, 90], [226.5, -72.3, 33.4, 90], [226.5, -74.5, 53, 90], [245.4, -77.4, 59.5, 180], [259.8, -77.9, 59.5, 180], [280.2, -77.2, 59.5, 180], [276.4, -86.3, 61.5, 180], [309.8, -86.9, 61.5, 180], [329, -86.2, 61.5, 180]]) prop('p-lowwindow', x, y, z, yaw);
// East, under the props: a slab, a post, the edge of a roof, and again a slab and a post. Three such layers are seen beside one.
for (const [z0, z1, y] of [[2, 16, -91], [-46, -18, -94.6], [-46, -18, -91.4]]) for (const [x0, x1] of [[350.5, 353], [361, 363.5]]) pad(x0, z0, x1, z1, y, 'roof', { thick: 0.35 });
// Lead dust and scraps lie everywhere by the wellhead, but for one round place, as large as somebody who sits.
for (let i = 0; i < 46; i++) {
  const a = i * 2.39996, far = 1.25 + Math.sqrt(i / 46) * 2.6, x = 250 + Math.sin(a) * far, z = -40 + Math.cos(a) * far, wide = 0.1 + ((i * 7) % 5) * 0.045, n = 3 + (i % 3);
  t.floor(Array.from({ length: n }, (_, k) => { const b = a + k / n * 2 * Math.PI; return [x + Math.sin(b) * wide, z + Math.cos(b) * wide * (0.6 + (i % 4) * 0.15), -97.985 + (i % 5) * 0.004]; }), 'lead', { thick: 0.04 });
}

// ───── Who lives here. The first look at all of it: he steps off the boat on to roofs, and light comes out of every one of them.
for (const [x, z, yaw] of [[221.6, -2.4, 92], [225.8, 1.2, 4], [227.2, -4.8, 85], [231.6, -1.2, 8], [235.6, 1.8, 96], [232.4, 5.4, 0], [227.4, 6.4, 88], [235.2, 9.6, 10], [230.6, 9.4, 95], [230.6, -7.6, 0], [235.4, -9.4, 84], [226.4, -11.8, 6], [231.4, -11.6, 90]]) prop('p-pane', x, -75, z, yaw);
prop('p-pane-dark', 221.4, -75, 6.4, 2);
/** Small houses on the old roofs: from, to, and the roof they stand on. */
const HUTS = [[247.5, 30, 258, 36, -87], [262, 33, 274, 38.5, -87], [250, 20.5, 256, 27.5, -87], [288, 37, 299, 42.5, -95], [306, 38, 316, 43, -95], [325, 35, 337, 41, -95], [333, 23, 340, 32, -95], [335, 3, 341.5, 14, -90], [334, -14, 341, -3, -90], [326, -26, 338, -20.5, -90], [241.5, 4.5, 250, 10.5, -86], [264, 6, 273, 12, -101], [264, -12, 270, -2, -101], [266, -24, 276, -18.5, -101]];
// And over the railing the roofs go on down to the middle: windows in all of them, two or three to a house, some dark, never a row.
for (const [x0, z0, x1, z1, y] of [[246, 18, 282, 40, -87], [286, 20, 344, 44, -95], [320, -28, 344, 16, -90], [240, -8, 258, 12, -86], [262, -26, 284, 14, -101]]) for (let i = 0; i * 5.2 < x1 - x0 - 3; i++) for (let k = 0; k * 4.7 < z1 - z0 - 3; k++) {
  const n = (i * 37 + k * 61 + Math.round(x0)) % 23, x = x0 + 2 + i * 5.2 + (n % 5) * 0.32, z = z0 + 1.9 + k * 4.7 + (n % 7) * 0.21; if (n % 4 === 3 || HUTS.some((h) => x > h[0] - 1.2 && x < h[2] + 1.2 && z > h[1] - 1.2 && z < h[3] + 1.2) || t.data.props.some((q) => /^p-pane/.test(q.model) && Math.abs(q.at[1] - y) < 0.1 && Math.hypot(q.at[0] - x, q.at[2] - z) < 2.4)) continue;
  prop(n % 6 === 1 ? 'p-pane-dark' : 'p-pane', x, y, z, (n % 2) * 90 + (n % 3) * 4 - 4);
}
// And on the old roofs the next street has already begun: small houses with a roof of their own (roof.ts), none in the way of whoever looks for the middle.
for (const [i, [x0, z0, x1, z1, y]] of HUTS.entries()) {
  block(x0, z0, x1, z1, y, 2, HOUSE); pad(x0, z0, x1, z1, y + 2.3, 'roof', { thick: 0.3 }); const mx = (x0 + x1) / 2, mz = (z0 + z1) / 2;
  for (const [x, z, yaw] of [[mx - 1.2, z0, 180], [mx + 1.6, z1, 0], [x0, mz + 0.9, 270], [x1, mz - 1.1, 90]]) if ((i + yaw / 90) % 3) prop((i + yaw / 90) % 3 > 1 ? 'p-halfdoor' : 'p-lowwindow', x, y + 0.02, z, yaw);
}
// Each of them is several streets, one on the other: as often as it was buried, the edge of an old roof goes round it, and over that stand doors and windows of those who moved up.
for (const [x0, z0, x1, z1, top] of [[246, 18, 282, 40, -87], [286, 20, 344, 44, -95], [320, -28, 344, 16, -90], [240, -8, 258, 12, -86], [262, -26, 284, 14, -101]]) for (const [a, b, off, yaw] of [[x0, x1, z1, 0], [x0, x1, z0, 180], [z0, z1, x1, 90], [z0, z1, x0, 270]]) for (let k = 0, y = top; k < 3 && y > -108; k++, y -= 5.6 + (Math.abs(x0) % 3) * 0.4) {
  const n = Math.round((b - a) / 5.5), long = (b - a) / n, at = (u, out) => (yaw % 180 ? [off + (yaw === 90 ? out : -out), u] : [u, off + (yaw ? -out : out)]);
  for (let i = 0; i < n; i++) { const [x, z] = at(r3(a + long * (i + 0.5)), 0); prop('p-eaves', x, r3(y - 0.17), z, yaw, [r3(long / 4), 1, 1]); const m = (i * 7 + k * 5 + yaw / 90 * 3 + Math.round(x0)) % 5; if (k && m < 3) { const [p, q] = at(r3(a + long * (i + 0.3 + m * 0.2)), 0); prop(m === 1 ? 'p-halfdoor' : 'p-lowwindow', p, r3(y + 0.02), q, yaw); } }
}
/** A thing with its body: half its width and half its depth as it stands. */
const put = (what, x, y, z, yaw, w, d, high) => { prop('p-' + what, x, y, z, yaw); block(x - w, z - d, x + w, z + d, y, high, 'unseen'); };
/** What has been set down, neatly: bars, two courses and one. `up`: how many such lie on each other. */
const load = (x, y, z, yaw = 0, up = 1) => { // More than one: the lower ones have been set close and level, and only the last is a heap.
  if (up > 1) { const [p, q] = yaw % 180 ? [0.62, 1] : [1, 0.62]; block(x - p, z - q, x + p, z + q, y, up - 1, 'pigs'); } prop('p-load', x, y + up - 1, z, yaw); const w = yaw % 180 ? 0.62 : 1; block(x - w, z - (yaw % 180 ? 1 : 0.62), x + w, z + (yaw % 180 ? 1 : 0.62), y, up, 'unseen'); };
/** Pigs of lead somebody took off his back here. */
const pigs = (x, y, z, turn = 0) => { [[-0.32, 0, 0, 12], [0.27, 0, 0.1, -31], [-0.06, 0.45, 0.04, 64], [0.2, 0, -0.44, 80]].slice(turn % 2, 4).forEach(([u, h, v, yaw]) => prop('p-burden', x + u, y + h, z + v, yaw + turn * 37)); block(x - 0.5, z - 0.5, x + 0.5, z + 0.5, y, 0.8, 'unseen'); };
/** Doors and windows of the buried houses: [what, x, y, z, yaw]. */
const fronts = (l) => { for (const [what, x, y, z, yaw] of l) prop('p-' + what, x, y, z, yaw); };
// The edge of the old roofs one walks over, seen from the fourth street below.
for (const [x0, x1, z, y] of [[308, 322, 53, -79], [308, 322, 59, -79], [292, 302, 54, -81], [292, 302, 58, -81]]) { const n = Math.round((x1 - x0) / 3.6), long = (x1 - x0) / n; for (let i = 0; i < n; i++) prop('p-eaves', Math.round((x0 + long * (i + 0.5)) * 1000) / 1000, y - 0.17, z, z < 56 ? 180 : 0, [long / 4, 1, 1]); }
// The long walls have an edge as well. [along x or z, face, looks to, from, to, height]
for (const [dir, off, yaw, from, to, y] of [['z', 226.5, 90, 14, 59.4, -70], ['x', 59.5, 180, 226.6, 292, -72], ['z', 218.5, 90, -14, 7.4, -68],
  ['z', 222.5, 90, -60, -14, -93], ['x', -59.5, 0, 222.6, 262, -93], ['x', -14.5, 180, 238, 262, -93],
  ['x', 47.9, 0, 292.4, 349.4, -85], ['x', 47.9, 0, 262.6, 292, -82], ['x', -46.5, 180, 288.4, 349.4, -93], ['x', -59.5, 0, 262.4, 349.4, -89]]) {
  const n = Math.max(1, Math.round((to - from) / 7)), long = (to - from) / n; for (let i = 0; i < n; i++) { const u = r3(from + long * (i + 0.5)), v = r3(y - 0.17 - ((i * 5) % 3) * 0.05); prop('p-eaves', dir === 'x' ? u : off, v, dir === 'x' ? off : u, yaw, [r3(long / 4 - 0.004), 1, 1]); }
}
// What two posts carry together: over the street, and under each floor between.
for (const [z, y] of [[40, -83.4], [24, -83.4], [-50, -83.4], [12, -88.4], [4, -88.4], [-20, -89.4], [-30, -89.4], [-40, -89.4]]) prop('p-crossbeam', 357, y - 0.43, z + 0.3, z % 20 ? 0 : 180);
const seat = (x, y, z, yaw) => put('chair', x, y, z, yaw, 0.35, 0.35, 1);

// The foot of the pillar: they rest their backs before the last stretch, and some leave it at that.
pigs(11.8, -60, -31.6, 1); pigs(-12.2, -60, -8.6, 2);
// The mooring: what goes into the next street, and when it is laid the lamp will have to move up again.
load(236.7, -75, -12.2, 90); load(236.7, -75, 11.8, 90); load(219.6, -75, 9.6, 90);

// The fifth street, opened yesterday. Everybody has carried up what stands before a door: a mat, a seat, a clock that was set again.
fronts([['lowwindow', 235.5, -75, 17.4, 270], ['halfdoor', 226.5, -75, 28, 90], ['halfdoor', 226.5, -78, 55.4, 90], ['lowwindow', 232.4, -78, 59.5, 180], ['lowwindow', 253.6, -81, 59.5, 180], ['halfdoor', 258.6, -81, 59.5, 180], ['lowwindow', 274.4, -81, 59.5, 180], ['lowwindow', 289.2, -81, 59.5, 180]]);
prop('p-mat', 227.15, -75, 16.6, 90); seat(227.1, -75, 18.4, 80); load(234.8, -75, 27, 90); seat(227.2, -78, 53.6, 100); prop('p-mat', 227.15, -78, 55.4, 92);
put('clock', 242.2, -78, 59.05, 180, 0.32, 0.32, 2); prop('p-mat', 258.6, -81, 58.85, 181); put('bed', 280.6, -81, 49.75, 90, 1.5, 1, 0.9); prop('p-mat', 282.9, -81, 49.8, 90); prop('p-mat', 283.2, -81, 58.85, 178);
// On the eaves one seat, turned to the middle. Whoever sits here has seen it go down five times.
seat(310.2, -79, 53.9, 180);

// The fourth street. "Those of the fourth, please go through the window": so the mats lie under the windows now, with a chair to step on, and before the doors stands whatever was too large for a window.
fronts([['lowwindow', 265.2, -90, 61.5, 180], ['lowwindow', 268, -90, 47.9, 0], ['halfdoor', 292.8, -90, 61.5, 180], ['halfdoor', 295.6, -90, 47.9, 0], ['lowwindow', 304.2, -90.25, 61.5, 180], ['lowwindow', 304.6, -90.25, 47.9, 0], ['halfdoor', 312.4, -90, 47.9, 0], ['lowwindow', 318.4, -90.25, 61.5, 180], ['lowwindow', 325.6, -90.25, 47.9, 0], ['halfdoor', 331.6, -90, 61.5, 180], ['halfdoor', 343.4, -90, 47.9, 0], ['lowwindow', 347.4, -90, 61.5, 180]]);
prop('p-mat', 283, -90, 60.75, 182); seat(284.4, -90, 60.9, 200); prop('p-mat', 268, -90, 48.65, 3); seat(269.3, -90, 48.4, 10); prop('p-mat', 340, -90, 60.75, 177); seat(338.7, -90, 60.9, 170); prop('p-mat', 335.4, -90, 48.65, 0);
put('wardrobe', 281.6, -90, 48.42, 0, 0.56, 0.32, 2.1); load(312, -90, 60.65); put('clock', 296.9, -90, 48.3, 0, 0.32, 0.32, 2); put('wardrobe', 292.6, -90, 60.95, 180, 0.56, 0.32, 2.1); put('bed', 331.6, -90, 60.35, 90, 1.5, 1, 0.9); put('mirror', 313.8, -90, 48.3, 0, 0.36, 0.26, 1.7); pigs(344, -90, 48.9, 3);

// Under the props. What is not a post has become one: a wardrobe, two beds with a load on top, and the bars themselves, one load on the other.
fronts([['halfdoor', 363.5, -90, 56, 270], ['lowwindow', 363.5, -90, 44.6, 270], ['halfdoor', 350.5, -90, 44.8, 90], ['lowwindow', 350.5, -90, 38.4, 90], ['halfdoor', 363.5, -94, 4.6, 270], ['lowwindow', 363.5, -94, 13.6, 270], ['lowwindow', 350.5, -94, 10.6, 90], ['halfdoor', 350.5, -98, -24, 90], ['lowwindow', 350.5, -98, -36, 90], ['lowwindow', 363.5, -98, -20, 270], ['halfdoor', 363.5, -98, -46.6, 270], ['lowwindow', 363.5, -98, -54, 270], ['halfdoor', 357.6, -98, -59.5, 0]]);
// At the ends of the longest ways round there is something to read (docs/ENDS.md).
sign('look-outbed', 360.7, -90, 51, 90); sign('look-litfoot', 362.7, -98, -53.4, 90);
put('bed', 362.3, -90, 50.6, 0, 1, 1.5, 0.9); prop('p-mat', 360.6, -90, 50.4, 0); seat(362.8, -90, 47.6, 250); pigs(362.4, -90, 58.8, 4); block(361.98, 8.64, 362.62, 9.76, -94, 2.6, 'unseen'); prop('p-mat', 362.8, -94, 4.6, 268);
for (const [i, w] of [[0, 90], [1, 270]]) prop('p-bed', 362.3, -98 + i * 1.16, -42, w === 90 ? 0 : 180); for (const x of [361.4, 363.08]) for (const z of [-43.38, -40.74]) block(x, z, x + 0.12, z + 0.12, -98, 1.08, 'beam'); pad(361.3, -43.5, 363.3, -40.5, -96.86, 'planks', { thick: 0.06 }); prop('p-load', 362.3, -96.16, -42, 90); block(361.3, -43.5, 363.3, -40.5, -98, 3.3, 'unseen'); load(351.7, -98, -29.6, 90, 3); load(362.3, -98, -28.6, 90, 3);
// Two who took turns, up to the lamp: two seats face to face, and one bed, for one of them was always under way.
seat(362.7, -98, -33.9, 180); seat(362.7, -98, -38.1, 0); put('bed', 352, -98, -52, 0, 1, 1.5, 0.9); prop('p-mat', 357.6, -98, -58.75, 4);

// The south side: here they live between two loads, and each house has kept one thing out of doors.
fronts([['halfdoor', 343.6, -98, -46.5, 180], ['lowwindow', 335.4, -98, -46.5, 180], ['halfdoor', 312.6, -98, -46.5, 180], ['lowwindow', 304.4, -98, -46.5, 180], ['lowwindow', 292.4, -98, -46.5, 180], ['halfdoor', 339, -98, -59.5, 0], ['lowwindow', 331.2, -98, -59.5, 0], ['lowwindow', 310.2, -98, -59.5, 0], ['halfdoor', 288.6, -98, -59.5, 0], ['lowwindow', 280.4, -98, -59.5, 0], ['halfdoor', 268.4, -98, -59.5, 0],
  ['halfdoor', 321.4, -98, -52, 0], ['lowwindow', 318, -98, -54, 270], ['halfdoor', 302, -98, -57, 90], ['lowwindow', 299, -98, -54, 0]]);
prop('p-pane', 341.6, -98, -54.6, 0); prop('p-pane', 326.6, -98, -50.4, 90); prop('p-pane-dark', 313, -98, -52, 4); prop('p-pane', 292, -98, -51.6, 86); prop('p-pane', 284, -98, -55.4, 0); prop('p-pane-dark', 274.4, -98, -50, 92);
put('clock', 345.1, -98, -46.95, 180, 0.32, 0.32, 2); prop('p-mat', 339, -98, -58.75, 2); seat(337.4, -98, -59, 20); seat(311.2, -98, -47.1, 150); seat(314, -98, -47.2, 205); prop('p-mat', 321.4, -98, -51.25, 3); put('wardrobe', 288.6, -98, -58.95, 0, 0.56, 0.32, 2.1); load(270.8, -98, -58.7); seat(302.8, -98, -55.4, 100);

// The wellhead. Whoever looks after the lamp sleeps beside it; the rest of them live on the far side of the lead.
fronts([['halfdoor', 222.5, -98, -31.6, 90], ['lowwindow', 222.5, -98, -22, 90], ['halfdoor', 243.4, -98, -14.5, 180], ['lowwindow', 253.6, -98, -14.5, 180], ['halfdoor', 238.4, -98.25, -59.5, 0], ['lowwindow', 246.6, -98.25, -59.5, 0], ['lowwindow', 222.5, -98.25, -51, 90]]);
for (const [x, z, yaw] of [[229, -22, 4], [236.4, -31.4, 88], [228.6, -39.6, 0], [257, -32.6, 92]]) prop('p-pane', x, -98, z, yaw); prop('p-pane-dark', 252.8, -98, -48.6, 0); prop('p-pane-dark', 244.6, -98, -47.4, 90);
put('bed', 224, -98, -27, 0, 1, 1.5, 0.9); prop('p-mat', 223.25, -98, -31.6, 90); put('mirror', 245, -98, -15.1, 180, 0.36, 0.26, 1.7);
// The neighbours' axe stands on its head beside their door.
item('kindling-axe', 'kindling-axe', 242.3, -98, -14.75, { yaw: 90 });
// "Put it with me": so they did, beginning beside the board, and it goes on all the way down to him. Bars at first, whole things nearer to him.
load(260.6, -98, -18.8, 90, 2); pigs(260.2, -98, -21.6, 2); load(268.6, -98, -44.6); load(290, -104, -43.6, 0, 2); load(292.8, -104, -43.7); load(296.6, -104, -43.6, 0, 3); load(299.4, -104, -43.7, 0, 2); load(303.2, -104, -43.6); load(289.4, -104, -34.4, 90);
load(296.1, -106, -18.6, 90, 2); load(304, -106, -18.4, 90); seat(304.2, -106, -16.2, 260); put('clock', 296, -106, -16.2, 90, 0.32, 0.32, 2);
// The lowest floor, trodden flat: an umbrella, a window, a kettle, a chair.
for (const [i, [x, z]] of [[296, 5], [304.6, 4], [306.6, -1.6], [303, -5.8], [296.6, -5], [293.6, 1.6], [300.6, 7.2]].entries()) prop('p-oldfloor', x, -116, z, (i * 3 % 4) * 90);
// Where paving ends and lead begins, the lead has come over the edge.
const lap = (a, c, b, d, y, nx, nz) => { const long = Math.hypot(b - a, d - c), n = Math.round(long / 0.9), at = (i, out) => { const u = i / n; return [a + (b - a) * u + nx * out, c + (d - c) * u + nz * out, y + 0.014]; }; for (let i = 0; i < n; i += 5) { const m = Math.min(n, i + 5), top = Array.from({ length: m - i + 1 }, (_, k) => at(i + k, 0.12 + ((i + k) * 7 % 5) * 0.09 + ((i + k) % 3) * 0.05)); for (let k = 0; k + 1 < top.length; k++) t.floor([at(i + k, -0.02), at(i + k + 1, -0.02), top[k + 1], top[k]], 'lead', { thick: 0.262 }); } };
for (const [x, way] of [[300, -1], [308, 1], [316, -1], [328, 1]]) lap(x, 48.6, x, 61.4, -90, way, 0);
lap(222.6, -44, 240, -44, -98, 0, 1); lap(240, -52, 262, -52, -98, 0, 1);

// Piers where a wall ends in the open or two of unequal height meet.
block(294.1, -20.5, 295.5, -19.8, -106, 4.2, HOUSE); block(304.5, -20.5, 305.9, -19.8, -106, 4.2, HOUSE); block(291.6, 46.9, 292.4, 48, -90, 8.2, HOUSE);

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

// The way out runs through the first street of all: here too somebody has left the light on. And where the boat lands they sat and looked out for it.
fronts([['halfdoor', 255.5, -116, -8.6, 90], ['lowwindow', 257.5, -116, -13.6, 270], ['lowwindow', 255.5, -116, -18.2, 90]]); seat(12.7, -60, -9.4, 262); pigs(15.1, -60, -11.6, 1); // Not in the passage itself: it is built twice (berth.mjs), and what stands in one half is gone at the first step over the line.
// ───── At the end of every way there is something. Beside the first lamp: what one of them would not take aboard. Under the ladder: he waited till it was let down.
load(220.2, -75, -12.9); item('crumbs-4', 'crumb', 222.2, -75, -13, { count: 2 }); seat(223.4, -98, -15.8, 60); pigs(224.8, -98, -15.6, 5);
if (MUD) { pad(-14.6, -21.5, -14, -18.5, -60, 'stone', { thick: 1 }); berth(t, -44.6, 0, -17.5, 'e'); t.data.joins.push({ id: 'low-rootporch', to: 'mud', at: 'mud-rootporch', ...line(-44.6, 0, -17.5) }); t.data.seams.push({ to: 'mud', ...line(-44.6, 0, -17.5), y1: -56.6 }); }
t.soffits();
// The head of the lead coat lies beyond the pool with three in it, the legs behind the stairs of the sunken street, where nobody comes who is light.
// And at the very bottom, beside a door that still stands in its frame, one that was taken off.
item('plate-head', 'plate-head', 223.6, -98.25, -46.2); item('plate-legs', 'plate-legs', 348, -90, 60.2); item('door', 'door', 256.1, -116, -7.2);
export default t.data;
