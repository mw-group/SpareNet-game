// The weighing gate, first area. x east, z north. The way winds round its own beginning: up out of the pit, round its
// rim to the south, through the hall, back north along the cliff, and into the yard right above the pit one woke in.
//
//   z  -46 ..  -66  y 24  passage to the pillar, second lamp
//   z  -66 ..  -98  y 24  yard of the swallower; its south edge looks down on the pit   | x 16..36  y 24  before the gate
//   z -101 .. -122  y -10 the pit, its rim at y 0                                       | x 26..30  stairs 16 > 24
//   z -122 .. -152  y 0   first lamp, the basket                                        | x 20..34  y 16  crane, narrow ledge
//   z -152 .. -190  y 0>2 yard, cellar to the west                                      | x 25..30  stairs 8 > 16
//   z -190 .. -226  y 2   weighing hall, gallery y 8                                    | x 16..32  y 8   first look down
import { existsSync } from 'node:fs';
import { area } from '../build.mjs';
import { berth, line } from './berth.mjs';

/** MUD=0 leaves out; otherwise with the Mud Bed (mud.mjs). The great pan hangs over its shaft, and out of the pit a hatch opens, from the inside, on the way up from there. */
const MUD = process.env.MUD !== '0';
const t = area('gate', MUD ? ['field', 'pillar', 'mud'] : ['field', 'pillar']);
const { pad, slope, wall, walls, low, rail, cliff, block, foe, item, person, prop, sight, sign } = t;
/** A part has a body only once it can be seen: until its file is there the place stays as it was. ALL=1 tries them all. */
const made = (part) => !!process.env.ALL || existsSync(new URL(`../../assets/parts/${part}.glb`, import.meta.url));
const ROCK = { look: 'cliff', t: 0.8 }, THICK = { thick: 1 };

// ───── 1. The pit. Rock all round, daylight above, a low door that will not open, foot holes up the north face.
{
  const y = -10, cx = -4, cz = -112, R = 10.5, k = R * Math.tan(Math.PI / 8);
  const ring = [[k, -R], [R, -k], [R, k], [k, R], [-k, R], [-R, k], [-R, -k], [-k, -R]].map(([x, z]) => [cx + x, cz + z]);
  t.floor(ring.map(([x, z]) => [x, z, y]), 'mud', THICK);
  // Sides: 0 south-east, 1 east, 2 north-east, 3 north, 4 north-west, 5 west, 6 south-west, 7 south.
  ring.forEach(([x, z], i) => {
    const [X, Z] = ring[(i + 1) % 8], long = Math.hypot(X - x, Z - z);
    // Earth as deep as the pit goes, rock from the rim up.
    wall(x, z, X, Z, y, i <= 2 ? 10 : 9.8, { ...ROCK, look: 'earth', gaps: i === 5 ? [[long / 2 - 1, long / 2 + 1, 1.95]] : MUD && i === 7 ? [[6.45, 8.45, 1.95]] : [] });
    if (i <= 2) wall(x, z, X, Z, 0, 23.6, ROCK);
    if (i > 2) low(x, z, X, Z, 0, { gaps: i === 3 ? [[long / 2 - 0.9, long / 2 + 0.9]] : [] });
  });
  // The rim one comes out on: north, west, and the two corners.
  pad(-20, -101.5, 6, -97.6, 0, 'rock', { thick: 1.6 }); pad(-20, -122.5, -14.5, -101.5, 0, 'rock', { thick: 1.6 });
  t.floor([[...ring[5], 0], [-14.5, -101.5, 0], [...ring[4], 0]], 'rock', { thick: 1.6 }); t.floor([[...ring[6], 0], [-14.5, -122.5, 0], [...ring[7], 0]], 'rock', { thick: 1.6 });
  wall(-24, -98, 16, -98, 0, 23, { look: 'cliff', t: 1.2 }); wall(6, -101.5, 6, -98, 0, 23.6, ROCK); low(-20, -122.5, -20, -97.6, 0);
  // The first thing the hand does: climb. The foot holes go on above, but there the railing is shut, from the other side.
  t.ladder('pitsteps', [cx, y, -102.4], [cx, 0, -100.6], 0);
  t.ladder('footholes', [cx, 0, -99], [cx, 24, -96.7], 0, { first: 'high', look: 'holes', door: 'gate-pitrail' });
  // The low door in the west wall: opens only from the field of fallen things.
  pad(-24, -113.5, -14.5, -110.5, y, 'mud', THICK); walls(-24, -113.5, -14.5, -110.5, y, 3.4, { look: 'earth', gaps: { e: false, w: false } }); pad(-24, -113.8, -14.9, -110.2, y + 3.4, 'roof');
  t.data.seams = [{ to: 'field', a: [-24, -113.5], b: [-24, -110.5], y0: y, y1: y + 3.4 }, { to: 'pillar', a: [-8, -46], b: [0, -46], y0: 24, y1: 30 }];
  t.door('pitdoor', -14.5, -113, -14.5, -111, y, 1.95, [-17, y, -112]);
  foe('pit-1', 'tethered', 0, y, -117, 160, { pose: 'kneel' });
  t.start(cx, y, cz, 0);
  item('hook', 'hook', 3.6, y, -108);
  sign('look-bowl', -10.6, y, -107); sign('look-blanket', -11.6, y, -109.4); sign('look-steps', -5.4, y, -102.6); sign('board-pit', -12.6, 0, -102.6, 135);
}
// ───── 2. Round the rim. At the corner the wall ends, and there the high city hangs in the open sky.
sign('board-ramp', -18.8, 0, -124.4, 0);
// Somebody has carried a chair up here and tipped it back: from it one has the whole balance before one, pillar, beam and high town. What was in his pocket still lies there.
block(-18.25, -126.35, -17.55, -125.65, 0, 0.8, 'chair'); prop('p-chair', -17.9, 0, -126, 325); item('crumbs-6', 'crumb', -18.9, 0, -126.9, { count: 3 }); sight([-17, 1.7, -124.8], [-105, 118, -1], 'the beam, from beside the chair');
block(-13, -128, -9.6, -125, 0, 2); foe('rim-1', 'tethered', -11.4, 0, -130, 330);
// ───── First lamp. The basket hangs above it from the first minute.
pad(-20, -152, 22, -122.5, 0, 'stone', THICK); low(-20, -160, -20, -122.5, 0); block(-19, -146, -15.4, -141, 0, 1.6); block(14, -132, 18, -129, 0, 2.2);
wall(0.4, -122.5, 16.4, -122.5, 0, 23.7, ROCK); wall(16.4, -122.5, 22, -122.5, 0, 15.8, ROCK); wall(22, -152, 22, -122.5, 0, 15.8, ROCK);
t.rest('lamp', 8, 0, -140, 200, [6.35, 0, -140.2, 150]);
person('bowls', 'bowls', 12, 0, -136, 210); t.body(12, 0, -136, 210, 0.6, -0.61, 0.3, 1.2); t.body(12, 0, -136, 210, 1.6, 0.4, 0.85, 0.57);
item('cloth', 'fish', -16, 0, -148, { chest: true });
pad(17.4, -147.2, 20, -144.8, 16, 'planks', { thick: 0.2 }); rail(17.4, -147.2, 17.4, -144.8, 16, 16); rail(17.4, -147.2, 19.97, -147.2, 16, 16); rail(17.4, -144.8, 19.97, -144.8, 16, 16);
t.lift('basket', [18.6, 0, -146], [18.6, 16, -146], 90, { first: 'high' });

// ───── 3. The yard before the hall: two lanes between the crates, a shed on the right. Few of them get up.
pad(-20, -156, 22, -152, 0, 'stone', THICK); slope(-17, -160, -11, -156, 0, 2, 's', 'steps', THICK); slope(8, -160, 14, -156, 0, 2, 's', 'steps', THICK);
wall(-20, -159.9, -17, -159.9, 0, 1.7, ROCK); wall(-11, -159.9, 8, -159.9, 0, 1.7, ROCK); wall(14, -159.9, 22, -159.9, 0, 1.7, ROCK);
for (const x of [-17, -11, 8, 14]) wall(x, -160, x, -156, 0, 1.6, { t: 0.4, look: 'low' });
pad(-20, -160, -17, -156, 0, 'stone', THICK); pad(-11, -160, 8, -156, 0, 'stone', THICK); pad(14, -160, 22, -156, 0, 'stone', THICK);
pad(-22, -190, 22, -160, 2, 'stone', { thick: 2.4 }); low(-11, -160, 6, -160, 2); low(16, -160, 22, -160, 2);
// The arch at the head of the right-hand stairs: seen from the lamp, it frames the yard. Its body is drawn by the part alone.
prop('p-arch', 11, 2, -161, 180); block(6.1, -161.9, 7.9, -160.1, 2, 8.5, 'unseen'); block(14.1, -161.9, 15.9, -160.1, 2, 8.5, 'unseen'); block(8, -161.9, 14, -160.1, 8.1, 2.4, 'unseen');
sight([8, 1.7, -142], [9, 3.5, -170], 'the yard through the arch, from the first lamp'); low(-22, -160, -17, -160, 2);
wall(22, -190, 22, -152, 0, 15.8, ROCK); wall(16.4, -190, 22, -190, 2, 13.8, ROCK); wall(-22, -190, -22, -160, 2, 1.1, { t: 0.4, look: 'low', gaps: [[4, 7]] });
block(-5, -184, -2.4, -172, 2, 3.2); block(-8, -173, -5, -170, 2, 2); block(-2.4, -178, 0, -174, 2, 1.8); block(-17, -169, -14, -166, 2, 2.4); block(2.4, -168, 5, -164, 2, 2.2);
// The shed: dark, and somebody long-armed in it.
pad(11, -188, 21.6, -175, 6, 'roof'); for (const [x, z] of [[11.4, -175.4], [11.4, -187.4]]) block(x - 0.3, z - 0.3, x + 0.3, z + 0.3, 2, 3.6, 'pillar'); wall(11, -188, 21.6, -188, 2, 3.6); wall(16, -175.2, 21.6, -175.2, 2, 3.6); block(18.6, -179, 21.2, -176, 2, 1.4); block(14, -187.4, 17, -185.4, 2, 1);
item('sword', 'sword', 6.4, 2, -166);
foe('yard-1', 'tethered', 9, 2, -170, 320, { pose: 'sit' });
foe('yard-2', 'tethered', 4, 2, -181, 60, { pose: 'sit' });
foe('yard-3', 'leadback', -13, 2, -180, 30, { patrol: [[-13, 2, -180], [-10, 2, -165]] });
foe('yard-4', 'hookarm', 19, 2, -182.4, 300);
item('crumbs-1', 'crumb', -20.4, 2, -162, { count: 3 }); item('slip-baker', 'slip-baker', 20.4, 2, -186.4);
sign('look-crates', -6.4, 2, -174.2, 180); sign('board-hall', -9, 2, -188.8, 0); sign('board-bearers', -20.8, 2, -181.4, 90);

// ───── Side way A: down to the cellar where the lead was counted.
slope(-38, -186, -22, -183, -4, 2, 'e', 'steps', THICK); for (const z of [-186, -183]) wall(-38, z, -22.2, z, -4, 9);
pad(-54, -188, -38, -170, -4, 'stone', THICK);
walls(-54, -188, -38, -170, -4, 4.4, { gaps: { e: [[-186, -183, 3]], s: [[-50, -47, 3]], w: [[-180.5, -177.5, 3]] } });
pad(-54.2, -188.2, -37.8, -169.8, 0.8, 'roof');
for (const [x, z] of [[-49, -182], [-49, -175], [-43, -175]]) block(x - 0.6, z - 0.6, x + 0.6, z + 0.6, -4, 4.4, 'pillar');
block(-45, -187.4, -41, -186.6, -4, 1, 'crate'); block(-53.4, -176.6, -52, -172.6, -4, 1.2, 'crate'); block(-42, -180, -40.6, -177, -4, 1.2, 'crate');
foe('cellar-1', 'leadback', -46, -4, -172, 120, { once: true });
foe('cellar-2', 'tethered', -52, -4, -185, 60);
item('maul', 'maul', -39.4, -4, -171.4); item('rivet-1', 'rivet', -52.6, -4, -171.4); item('bearer-terms', 'bearer-terms', -39.2, -4, -180);
// The first thing that wants weight: a hoist that goes down only under a laden body. Below lies nothing one needs.
pad(-58, -180.5, -54, -177.5, -4, 'planks', { thick: 0.3 }); wall(-58, -177.5, -54, -177.5, -4, 4.4); wall(-58, -180.5, -54, -180.5, -4, 4.4); wall(-58, -180.5, -58, -177.5, -4, 4.4); pad(-58.2, -180.8, -54.3, -177.2, 0.8, 'roof');
pad(-62, -184, -54, -174, -12, 'mud', THICK); walls(-62, -184, -54, -174, -12, 7.6, { look: 'cliff', t: 0.8 });
t.lift('hoist', [-56, -12, -179], [-56, -4, -179], 90, { needs: 2 });
item('plate-body', 'plate-body', -60.4, -12, -175.6); item('ankle-stone', 'ankle-stone', -60.6, -12, -182.6); sign('board-lift', -53.2, -4, -181.8, 90);
// On from the cellar: a passage under the hall's west side, and a door that only opens from here.
pad(-50, -206, -47, -188, -4, 'stone', THICK); wall(-50, -206, -50, -188, -4, 4); wall(-47, -203, -47, -188, -4, 4); wall(-50, -206, -47, -206, -4, 4); pad(-50.2, -206.2, -46.6, -188.3, 0, 'roof');
slope(-47, -206, -30, -203, -4, 2, 'e', 'steps', THICK); for (const z of [-206, -203]) wall(-47, z, -30, z, -4, 9.8);
pad(-30, -206, -24, -203, 2, 'stone', THICK); for (const z of [-206, -203]) wall(-30, z, -24.4, z, 2, 3.8); pad(-30.2, -206.2, -24.5, -202.6, 6.2, 'roof');
foe('cellar-3', 'hookarm', -48.4, -4, -204, 0);
t.door('cellardoor', -24, -205.5, -24, -203.5, 2, 3, [-26, 2, -204.4]);

// ───── 4. The weighing hall. The great pan stands in the only light.
// The great pan hangs in a pit, four rods go up from its corners to a beam, and all round it one sees the dark below. The owner said yes on 12-27.
pad(-24, -226, 16, -212.5, 2, 'tiles', THICK);
walls(-24, -226, 16, -190, 2, 12, { t: 0.8, gaps: { n: [[-6, -2, 5]], w: [[-205.5, -203.5, 3], [-216.5, -213.5, 3]], e: [[-206, -203, 9]] } });
pad(-24.4, -226.4, 16.4, -213, 14.4, 'roof'); pad(-24.4, -203, 16.4, -189.6, 14.4, 'roof'); pad(-24.4, -213, -9, -203, 14.4, 'roof'); pad(1, -213, 16.4, -203, 14.4, 'roof');
pad(-8, -212, 0, -204, 2.3, 'pan', { thick: 0.29 });
for (const [x, z] of [[-14, -198], [6, -198], [-14, -218], [6, -218]]) block(x - 0.8, z - 0.8, x + 0.8, z + 0.8, 2, 12, 'pillar');
block(-20, -196, -16, -193, 2, 2); block(-22, -201, -20, -197, 2, 1.2);
foe('hall-1', 'leadback', -16, 2, -219, 40);
foe('hall-2', 'tethered', 3, 2, -194.6, 250, { pose: 'sit' });
foe('hall-3', 'hookarm', 8.4, 2, -219, 330);
foe('hall-4', 'tethered', -17.5, 2, -199.5, 60);
item('pole', 'pole', -4, 2.3, -209.6);
sign('board-scale', -9, 2, -203, 0); sign('look-receipts', -11, 2, -207); sign('look-pan', 14.4, 2, -224.4);
// The counter of the one who keeps things, a small room to the west.
pad(-34, -219, -24, -211, 2, 'wood', THICK); walls(-34, -219, -24.4, -211, 2, 4, { gaps: { e: false } }); pad(-34.2, -219.2, -24.5, -210.8, 6.4, 'roof');
// Near enough to talk to him across it (2.2 m from his feet).
block(-29.6, -218.6, -28.8, -214.4, 2, 1.1, 'counter');
person('keeper', 'keeper', -30.5, 2, -216, 90); t.body(-30.5, 2, -216, 90, 0.7, -0.21, 0.35, 1.72);
item('lid', 'lid', -26, 2, -218);

// ───── 5. The gallery. Up the south wall, then north; the rail is broken above a heap of crates.
slope(-18, -225.6, -2, -222, 2, 8, 'e', 'steps', THICK); rail(-18, -222, -2, -222, 2, 8);
pad(-2, -225.6, 15.6, -221.6, 8, 'wood'); pad(11.6, -221.6, 15.6, -190.4, 8, 'wood'); pad(-2, -194.4, 11.6, -190.4, 8, 'wood');
pad(15.6, -206, 16.4, -203, 8, 'wood'); wall(16, -206, 16, -203, 2, 5.4, { t: 0.8 });
rail(-2, -221.6, 11.6, -221.6, 8, 8); rail(11.6, -221.6, 11.6, -213.6, 8, 8); rail(11.6, -210, 11.6, -194.4, 8, 8); rail(-2, -194.4, 11.6, -194.4, 8, 8); rail(-2, -194.4, -2, -190.4, 8, 8);
pad(7.6, -214, 11.2, -209.6, 4.6, made('stack') ? 'unseen' : 'crate', { thick: 2.58 }); if (made('stack')) prop('p-stack', 9.4, 2, -211.8, 0);
foe('gallery-1', 'tethered', 5, 8, -223.6, 270);
foe('gallery-2', 'hookarm', 13.6, 8, -197, 180);
item('apron', 'apron-body', 4, 8, -192.4); item('zero-sheet', 'zero-sheet', -0.8, 8, -191.6); item('crumbs-2', 'crumb', 14, 8, -224, { count: 4 }); item('weigher-rules', 'weigher-rules', 14.4, 8, -192);

// ───── 6. The cliff. Out of the dark, and everything below lies open.
pad(16.4, -212, 32, -198, 8, 'rock', THICK); wall(16.4, -212, 32, -212, 8, 7, ROCK); low(32, -212, 32, -207.6, 8); low(32, -202, 32, -198, 8); pad(32, -207, 36, -202.6, 8, 'planks', { thick: 0.3 }); low(30, -198, 32, -198, 8); cliff(31.2, -212, 31.2, -198, -60, 8);
foe('cliff-1', 'tethered', 27, 8, -200, 200);
sign('board-cliff', 24, 8, -199, 180);
slope(25, -198, 30, -182, 8, 16, 'n', 'steps', THICK); wall(25, -198, 25, -182, 8, 13, ROCK); wall(16.4, -198, 25, -198, 8, 13, ROCK); rail(30, -198, 30, -182, 8, 16, 'low'); cliff(29.2, -198, 29.2, -182, -60, 8);
pad(22, -182, 34, -168, 16, 'rock', THICK); wall(22, -182, 22, -168, 15.8, 7.2, ROCK); low(22, -182, 25, -182, 16); low(30, -182, 34, -182, 16); low(33.78, -178, 33.78, -168, 16); cliff(33.2, -182, 33.2, -168, -60, 16);
foe('cliff-2', 'tethered', 25, 16, -171, 160); foe('cliff-3', 'tethered', 32, 16, -170, 200); 
item('rivet-2', 'rivet', 23.2, 16, -180.8);
// The narrow ledge: three metres. A low wall where one has to roll aside from the laden one; behind him it is broken off, and one sees why.
low(31, -168, 31, -157, 16);
pad(28, -168, 31, -154, 16, 'rock', THICK); wall(28, -168, 28, -154, 15.5, 7.5, ROCK); cliff(30.2, -168, 30.2, -154, -60, 16);
wall(22, -168, 28, -168, 15.5, 7.5, ROCK); low(31, -168, 34, -168, 16);
// One laden body with its back to the comer; the hook waits round the corner behind it.
foe('cliff-4', 'leadback', 29.5, 16, -161, 0);
foe('ledge-1', 'hookarm', 22.8, 16, -150, 60);
// The crane: the other end of the rope that hangs above the lamp.
pad(20, -154, 34, -136, 16, 'rock', THICK); low(33.78, -154, 33.78, -150, 16); low(33.78, -141, 33.78, -136, 16); low(31, -154, 34, -154, 16); wall(20, -154, 28, -154, 15.5, 7.5, ROCK); cliff(33.2, -154, 33.2, -136, -60, 16);
low(20, -154, 20, -147.2, 16); low(20, -144.8, 20, -136, 16);
prop('crane', 23, 16, -146, 270);
foe('crane-1', 'leadback', 31, 16, -140, 200);
item('coat', 'coat-body', 21.4, 16, -152.4);

// ───── Side way B: under the edge. The bridge bears only who carries little.
pad(34, -182, 38.6, -178, 16, 'rock', { thick: 0.8 }); low(34, -182, 38.6, -182, 16); low(38.6, -182, 38.6, -178, 16); cliff(37.8, -182, 37.8, -178, -60, 16);
slope(35, -178, 38.6, -164, 9, 16, 's', 'steps', { thick: 0.8 }); wall(35, -178, 35, -164, 9, 6.6, ROCK); rail(38.6, -178, 38.6, -164, 16, 9, 'low'); cliff(37.8, -178, 37.8, -164, -60, 9);
pad(34.4, -164, 40, -154, 9, 'rock', THICK); wall(34.4, -164, 34.4, -154, 9, 5.8, ROCK); low(40, -164, 40, -154, 9); low(38.6, -164, 40, -164, 9); low(34.4, -154, 36, -154, 9); low(37.8, -154, 40, -154, 9); cliff(39.2, -164, 39.2, -154, -60, 9);
foe('under-1', 'tethered', 38.4, 9, -158, 190);
sign('board-bridge', 38.8, 9, -155.2, 180);
// Two ends of long ways round that had nothing: the corner outside the gallery, and the top of the wall beside the stairs, from where one sees the low pan.
sign('look-slip', 17.4, 8, -210.8); sign('look-pansight', 35, 15.6, -164.9);
pad(36, -154, 37.8, -138, 9, 'planks', { thick: 0.2, bears: 0 });
pad(33.4, -138, 42, -126, 9, 'rock', THICK); wall(33.4, -138, 33.4, -126, 9, 5.8, ROCK); low(42, -138, 42, -126, 9); low(33.4, -126, 42, -126, 9); low(37.8, -138, 42, -138, 9); low(33.4, -138, 36, -138, 9); cliff(41.2, -138, 41.2, -126, -60, 9);
person('scribe', 'scribe', 39.5, 9, -129, 250); t.body(39.5, 9, -129, 250, 0.82, -0.24, 0.4, 1.3); // one may walk over the papers
item('shears', 'shears', 40.6, 9, -133.4); item('rivet-3', 'rivet', 40.8, 9, -136.6); item('slip-last', 'slip-last', 40.8, 9, -127.2);
pad(33.4, -126, 38, -122.4, 9, 'rock', THICK); t.data.walls = t.data.walls.filter((w) => !(w.a[1] === -126 && w.b[1] === -126 && w.y0 === 9)); low(38, -126, 42, -126, 9); low(38, -126, 38, -120, 9); wall(33.4, -126, 33.4, -120, 9, 5.8, ROCK);
// The ladder leans on the rock that carries the ground before the gate.
t.ladder('underladder', [36, 9, -120.3], [36, 24, -118.9], 0, { first: 'low' });

// ───── 7. Up to the gate. From here on it is quiet.
slope(26, -136, 30, -120, 16, 24, 'n', 'steps', THICK); wall(26, -136, 26, -119.4, 10, 15, ROCK); wall(20, -136, 26, -136, 15.5, 9.3, ROCK); low(30, -136, 34, -136, 16); rail(30, -136, 30, -120, 16, 24, 'low'); cliff(29.2, -136, 29.2, -120, -60, 16);
foe('steps-1', 'tethered', 28, 24, -116, 180);
pad(16, -120, 36, -82, 24, 'stone', THICK); low(36, -116, 36, -113, 24); /* before the board it is let into the ground to knee height, so that one sees down over it; what stops the feet goes on */ wall(36, -113, 36, -108, 23.32, 1.1, { t: 0.4, look: 'low' }); wall(36, -113, 36, -108, 24, 1.1, { t: 0.4, look: 'unseen' }); low(36, -96, 36, -82, 24); low(30, -119.78, 35.4, -119.78, 24); low(36.6, -119.78, 38.6, -119.78, 24); low(16, -119.78, 26.4, -119.78, 24); low(16, -120, 16, -98, 24); wall(16, -82, 36, -82, 24, 1.1, { t: 0.4, look: 'low' });
cliff(35.2, -116.8, 35.2, -82, -60, 24);
// Over this low wall one has both at once: the white town up in the north-west, the dark one far down in the south-east, and the beam between them.
sign('look-view', 35.1, 24, -112, 90); sight([34.4, 25.7, -112], [-400, 70, -172], 'the high town, from before the gate'); sight([35.4, 25.7, -112], [80, 6.4, -30], 'towards the low town, from the same place');
person('ahead', 'ahead', 32, 24, -86, 230); t.body(32, 24, -86, 230, 0.8, -0.23, 1, 1, { door: 'left-ahead' }); // the sword beside them lies flat and stops nobody
item('rivet-4', 'rivet', 34.6, 24, -84); item('crumbs-3', 'crumb', 17.6, 24, -118.4, { count: 8 }); item('crumbs-4', 'crumb', 24, 16, -138, { count: 5 }); item('crumbs-5', 'crumb', -18.6, 0, -99, { count: 5 });

// ───── 8. The yard of the swallower. South: the pit, and the stool. North: the city.
pad(-24, -98, 16, -66, 24, 'tiles', THICK);
wall(-24, -66, 16, -66, 24, 14, { t: 1.2, gaps: [[17, 23, 6]] }); wall(-24, -98, -24, -66, 24, 8, { t: 1 });
wall(16, -98, 16, -66, 24, 8, { t: 1, gaps: [[4, 8, 5]] });
low(-24, -98, -7, -98, 24); low(-1, -98, 16, -98, 24); for (const x of [-7, -3]) wall(x, -98, x + 2, -98, 24, 0.4, { t: 0.3, look: 'low' });
t.door('pitrail', -5, -98, -3, -98, 24, 0.4, [-4, 24, -96.4], { key: 'bare-weight' });
foe('swallower', 'swallower', -4, 24, -90, 180, { room: 'gate-yard', carry: [4, 24, -95] });
t.room('yard', 'swallower', [[-24, -98], [16, -98], [16, -66], [-24, -66]], 23, 40, [{ a: [16, -94], b: [16, -90], y0: 24, y1: 29 }], { gives: 'bare-weight' });
block(-23.4, -72, -19, -67, 24, 3, 'crate'); block(11, -72, 15.4, -67, 24, 2.2, 'crate');
sign('look-stool', -1.6, 24, -96.6, 180);
t.door('citygate', -7, -66, -1, -66, 24, 6, [-4, 24, -68], { key: 'bare-weight' });

// ───── 9. Behind the gate: a passage into the foot of the pillar.
pad(-8, -66, 0, -46, 24, 'tiles', THICK); walls(-8, -66, 0, -46, 24, 6, { t: 0.8, gaps: { s: false, n: false } }); pad(-8.4, -65.4, 0.4, -46, 30.4, 'roof');
t.rest('lamp2', -6.9, 24, -50, 90, [-6.7, 24, -48.5, 125]); sign('board-leaving', -7, 24, -62, 90);

// ───── Great dark things that lean in from one side of the picture. Bodies a little smaller than the parts, so that neither a hero nor
// a camera goes through; the hanging ones begin above the heads.
for (const z of [-127, -131, -135]) { prop('p-gallery', 21.5, 5, z, -90); block(20, z - 1.9, 21.5, z + 1.9, 3.1, 5, 'unseen'); }
// The braces of a hoist reach 1.2 behind it: they have to end inside the wall.
prop('p-hoist', 21, 7, -139.5, -90); block(19.1, -140.6, 21.5, -138.4, 3.6, 6.7, 'unseen');
// Over the door of the hall, whose opening ends at 7.
for (const x of [-10, -6]) { prop('p-gallery', x, 9.1, -189.5, 0); block(x - 1.9, -189.5, x + 1.9, -188, 7.2, 5, 'unseen'); }
prop('p-hoist', -13.6, 9.1, -189, 0); block(-14.7, -189.5, -12.5, -187.1, 5.7, 6.7, 'unseen');
for (const z of [-172, -176]) { prop('p-gallery', 22.5, 20, z, 90); block(22.5, z - 1.9, 24, z + 1.9, 18.1, 5, 'unseen'); }
for (const x of [-17.4, -21.4]) { prop('p-gallery', x, 29.3, -66.7, 180); block(x - 1.9, -68.2, x + 1.9, -66.7, 27.4, 5, 'unseen'); }
prop('p-scale', -19.4, 2, -172, 90); block(-20.2, -174.7, -18.6, -169.3, 2, 4.6, 'unseen');
// In the yard of the swallower it stands in the corner with the crates: no way round it, so that nobody can lead him in circles.
prop('p-scale', 14.5, 24, -75, 90); block(13.7, -77.7, 15.3, -72.3, 24, 4.6, 'unseen');

// Structure on the long walls: high buttresses in the hall and beside the gate to the city, where the walls are high, a low one in the
// yard of the swallower; a breach in the lit wall under the gallery; nets from its edge.
if (made('buttress-high')) {
  for (const z of [-219, -209.5, -193.5]) { prop('p-buttress-high', -23.6, 2, z, 90); block(-23.6, z - 1.4, -21.7, z + 1.4, 2, 11.8, 'unseen'); }
  prop('p-buttress-high', -12, 2, -190.4, 180); block(-13.4, -192.3, -10.6, -190.4, 2, 11.8, 'unseen');
  for (const x of [-9.6, 1.6]) { prop('p-buttress-high', x, 24, -66.6, 180); block(x - 1.4, -68.5, x + 1.4, -66.6, 24, 11.8, 'unseen'); }
}
if (made('buttress')) { prop('p-buttress', -23.5, 24, -93, 90); block(-23.5, -94.2, -21.9, -91.8, 24, 7.6, 'unseen'); }
if (made('breach')) {
  prop('p-breach', 15.6, 1.94, -198.5, -90); block(14.3, -201.1, 15.6, -195.9, 2, 0.9, 'unseen');
  prop('p-breach', 8, 24, -66.6, 180); block(5.4, -67.9, 10.6, -66.6, 24, 0.9, 'unseen');
}
if (made('net')) {
  prop('p-net', 11.57, 7.7, -203, -90); block(11.05, -205.4, 11.55, -200.6, 2, 5.6, 'unseen');
  prop('p-net', 2.5, 7.7, -221.57, 0); block(0.1, -221.55, 4.9, -221.05, 2, 5.6, 'unseen');
}
if (made('weights')) { prop('p-weights', -23.5, 24, -81, 90); block(-23.5, -84.5, -21, -77.5, 24, 6.2, 'unseen'); }

// ───── The rock under all this. Whatever is ground stands on something: on every side that can be seen it goes down to where nobody sees.
// (Floors are only ever added at the end: saved games know the broken ones by their number.)
pad(33.4, -122.4, 38, -120, 9, 'rock', THICK);
cliff(16.6, -119.2, 29.2, -119.2, 14, 24); cliff(29.2, -119.2, 37.2, -119.2, -60, 24); cliff(37.2, -119.2, 37.2, -116.8, -60, 24); cliff(35.2, -116.8, 37.2, -116.8, -60, 24);
pad(36, -120, 38.6, -116, 24, 'stone', THICK); low(38.6, -120, 38.6, -116, 24); low(36, -116, 38.6, -116, 24); cliff(29.2, -136.8, 33.2, -136.8, -60, 16); cliff(30.2, -153.2, 33.2, -153.2, -60, 16); cliff(30.2, -168.8, 33.2, -168.8, -60, 16);
cliff(29.2, -181.2, 37.8, -181.2, -60, 16); cliff(29.2, -198.8, 31.2, -198.8, -60, 8); cliff(16.4, -211.2, 31.2, -211.2, -60, 8);
cliff(35.2, -154.8, 39.2, -154.8, -60, 9); cliff(36.8, -163.2, 39.2, -163.2, -60, 9); cliff(35.2, -164, 35.2, -154.8, -60, 9);
cliff(34.2, -137.2, 41.2, -137.2, -60, 9); cliff(37.2, -126.8, 41.2, -126.8, -60, 9); cliff(37.2, -126.8, 37.2, -119.2, -60, 9); cliff(34.2, -137.2, 34.2, -119.2, -60, 9);
// West of the walls the land goes on, a little lower, over the roofs of the cellar.
pad(-64, -183, -22, -160, 1.3, 'rock', { thick: 0.45 }); pad(-64, -203, -24.8, -186, 1.3, 'rock', { thick: 0.45 }); pad(-64, -232, -24.8, -206, 1.3, 'rock', { thick: 0.45 }); pad(-64, -186, -38, -183, 1.3, 'rock', { thick: 0.45 }); pad(-64, -206, -47, -203, 1.3, 'rock', { thick: 0.45 });
pad(-24, -160, -20, -97.6, -0.6, 'rock', THICK); pad(-34, -160, -24, -115, -0.6, 'rock', THICK); pad(-34, -109, -24, -97.6, -0.6, 'rock', THICK);
// The face of rock over the low door, and the mountain as one sees it from the plain in the west.
cliff(-24.2, -120, -24.2, -113.6, -11, 0.8); cliff(-24.2, -110.4, -24.2, -104, -11, 0.8); cliff(-24.2, -113.6, -24.2, -110.4, -6.6, 0.8);
pad(-34, -97.6, -24.6, -35, -0.1, 'rock', THICK); pad(-24.6, -97.6, -20, -95, -0.1, 'rock', THICK); cliff(-24.6, -98, -24.6, -65.4, -1, 24); cliff(-29.2, -65.4, -29.2, -35, -1, 20.6);
item('returned', 'slip-returned', -21.6, -10, -110.9); block(-22.6, -110.9, -22, -110.6, -10, 0.6, 'crate'); sign('look-bolt', -16.4, -10, -111, 0);
item('leek-1', 'leek', 35.8, 9, -156.4); item('leek-2', 'leek', 35.6, 9, -136.2); sign('look-cloth', -14.4, 0, -147, 270); cliff(-64, -160.8, -20, -160.8, -14, 1.3);
pad(-24.8, -190, -22, -186, 1.3, 'rock', { thick: 0.45 }); wall(-46.8, -206, -46.8, -203, -0.2, 1.4, { t: 0.4 });
// The rock between the pit, the lamp and the cliff: its top lies below the ground before the gate, and nobody gets there.
pad(6.5, -122.5, 16, -98, 23.2, 'rock', THICK); pad(6, -107.2, 6.5, -98, 23.2, 'rock', THICK); wall(16.4, -122.5, 16.4, -119.2, 15.4, 8, ROCK); t.floor([[0.35, -122.5, 23.2], [6.5, -122.5, 23.2], [6.5, -116.35, 23.2]], 'rock', THICK);
for (const [x0, z0, x1, z1] of [[16.4, -122.5, 22, -119.4], [22, -136, 26, -119.4], [22, -168, 28, -154], [22, -198, 25, -182], [16.4, -198, 22, -190]]) pad(x0, z0, x1, z1, 15.6, 'rock', THICK);
// Behind the corner of the pit the rim goes on to the rock.
t.floor([[0.35, -101.5, 0], [6, -107.15, 0], [6, -101.5, 0]], 'rock', THICK); wall(6, -107.2, 6, -101.5, 0, 23.6, ROCK);
// North of the gate the mountain goes on.
pad(17, -82, 36, -35, 20.6, 'rock', THICK); pad(-30, -65.4, 17, -35, 20.6, 'rock', THICK); cliff(35.2, -82, 35.2, -35, -60, 20.6);
cliff(15.2, -82, 15.2, -66.8, 16, 24); cliff(-0.8, -66.8, 15.2, -66.8, 16, 24); cliff(-0.8, -66, -0.8, -46.8, 16, 24); cliff(-8, -46.8, -0.8, -46.8, 16, 24); cliff(16.4, -82.8, 35.2, -82.8, 16, 24);
// Below the hoist: a ceiling, and under the stairs of the gallery a wall.
pad(-62.2, -184.2, -58.2, -173.8, -4.2, 'roof'); pad(-58.2, -184.2, -54, -180.7, -4.2, 'roof'); pad(-58.2, -177.3, -54, -173.8, -4.2, 'roof');
wall(-2.2, -225.6, -2.2, -222.4, 2, 5.4, { t: 0.4 });
for (let i = 1; i < 8; i++) wall(-18 + i * 2, -222.33, -16 + i * 2, -222.33, 2, i * 0.75 + 0.08, { t: 0.3 });

// ───── What is seen from here and lies in other places (heights with the balance as it stands at first).
sight([-17, 1.7, -108], [-300, 191, 0], 'the underside of the high city, at the corner of the rim');
sight([35, 9.7, -205], [300, -100, 0], 'lights far below: the low city');
sight([33, 17.7, -146], [135, -20, 40], 'the foundry and its broken quay');
sight([33.5, 17.7, -142], [40.6, 9.3, -133.4], 'the shears, from the open edge by the crane');
sight([33, 17.7, -140], [250, 112, 0], 'the beam, slanting down to the east');
sight([30, 25.7, -100], [60, 100, -68], 'windows upon windows: the street round the pillar');
sight([-4, 25.7, -97.5], [-4, -9.8, -112], 'from the yard of the swallower into the pit where one woke');
sight([8, 1.7, -140], [18.6, 15.6, -146], 'the basket above the first lamp');
sight([-4, -8.3, -117], [-4, 25.2, -98.4], 'from the pit up to the edge where he sits');

// Between the narrow ledge and the sunken stairs the rock is closed.
pad(33.98, -178, 35.42, -168, 15.64, 'rock', { thick: 0.74 }); pad(34.1, -168, 35.42, -163.98, 15.64, 'rock', { thick: 0.74 });
cliff(34.7, -168, 34.7, -164.6, -20, 15.3);
// Along the rim of the pit the painted earth stands a hand before the slab: a strip of rock shuts what is between them.
{
  const k = 10.5 * Math.tan(Math.PI / 8), ring = [[10.5, k], [k, 10.5], [-k, 10.5], [-10.5, k], [-10.5, -k], [-k, -10.5], [k, -10.5], [10.5, -k]], at = ([x, z], f) => [-4 + x * f, -112 + z * f, -0.1];
  for (let i = 0; i < 7; i++) t.floor([at(ring[i], 0.998), at(ring[i + 1], 0.998), at(ring[i + 1], 0.95), at(ring[i], 0.95)], 'rock', { thick: 0.3 });
}
// Under the rock over the low door.
pad(-24.75, -113.7, -24.02, -110.3, -6.55, 'roof', { thick: 0.2 });
{
  pad(-24, -203.5, 16, -190, 2, 'tiles', THICK); pad(-24, -212.5, -8.5, -203.5, 2, 'tiles', THICK); pad(0.5, -212.5, 16, -203.5, 2, 'tiles', THICK);
  // The feet do not go down into the slit.
  pad(-8.6, -212.6, 0.6, -203.4, 1.98, 'unseen', { thick: 0.1 }); if (!MUD) pad(-8.6, -212.6, 0.6, -203.4, 1.02, 'roof', { thick: 0.3 });
  for (const x of [-7.7, -0.3]) { for (const z of [-211.7, -204.3]) block(x - 0.07, z - 0.07, x + 0.07, z + 0.07, 2.3, 8.3, 'beam'); block(x - 0.14, -212, x + 0.14, -204, 10.6, 0.3, 'beam'); }
  block(-8.4, -208.3, 0.4, -207.7, 10.9, 0.55, 'beam'); block(-4.3, -213.2, -3.7, -202.8, 11.45, 0.6, 'beam');
  for (const z of [-213.2, -202.8]) block(-4.5, z - 0.3, -3.5, z + 0.3, 11.1, 3.3, 'beam');
}
if (MUD) {
  // Down with whoever is laden enough: two hundred metres.
  t.lift('scale', [-4, -210.4, -208], [-4, 2.3, -208], 90, { needs: 3, self: true, to: 'mud' }); t.data.ways = [...(t.data.ways ?? []), { to: 'mud', at: [-4, -210.4, -208] }];
  // From below: a passage with two bends, and a hatch in the south side of the pit.
  berth(t, -32.2, 50, -123.5, 'e'); t.data.joins = [{ id: 'gate-mudporch', to: 'mud', at: 'mud-pitporch', ...line(-32.2, 50, -123.5) }]; t.data.seams.push({ to: 'mud', ...line(-32.2, 50, -123.5), y1: line(-32.2, 50, -123.5).y0 + 3.4 });
  pad(-2.2, -127.5, 0.4, -122.5, -10, 'mud', THICK); wall(-2.2, -124.5, -2.2, -122.7, -10, 3.4, { look: 'earth' }); wall(0.4, -127.5, 0.4, -122.7, -10, 3.4, { look: 'earth' }); wall(-2.4, -127.7, 0.6, -127.7, -10, 3.4, { look: 'earth' });
  pad(-2.4, -127.9, 0.8, -122.6, -6.6, 'roof'); t.door('mudhatch', -1.9, -122.9, 0.1, -122.9, -10, 1.95, [-0.9, -10, -124.4]);
}
// ───── What the words speak of (lands.ts, SPOKEN, has the rest of it): the smallest pan of the hall in its corner, the doorkeeper's stool, a few receipts, the note on the cloth.
block(14, -225.8, 14.8, -224.45, 2, 2.2, 'unseen'); block(-1.8, -97.1, -1.4, -96.7, 24, 0.5, 'unseen');
prop('p-find-paper', -11.5, 2, -206.6, 20); prop('p-find-paper', -14.38, 0.09, -146.95, 100);
t.soffits();

export default t.data;
