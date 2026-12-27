// The top of the Pillar and the Beam, tenth area (docs/BEAM.md), once the scale stands level. Up between the outer wall and the core of the
// pillar, a room at every corner, and the stairs from one to the next narrower each time. On the last landing a door, behind the door paper,
// and nobody. Then out on to the beam: one level line, and nothing on it but a pan and who sits in it.
//
//   y 112 > 238   round the pillar two times and a quarter: nine flights, ten corners. In five of them one from every place he has been to
//   y 238         north-west: the last door, first lamp. South of it the room full of paper
//   y 238 > 254   outside, along the south side of the beam, up to the axle house, x -73..-62, second lamp
//   y 254         x -300..300, z -2..2  the beam. In its middle the pan; under the rim of that, the pin; at its east end the nail
import { area } from '../build.mjs';

const t = area('beam', ['street']), r3 = (v) => Math.round(v * 1000) / 1000;
const { pad, slope, wall, walls, low, block, foe, item, sign, sight, door } = t;
t.data.when = [3]; t.data.sees = []; t.data.airs = [];
const SHAFT = { look: 'shaft', t: 0.5 }, SLAB = { thick: 0.6 }, UP = 14, FIRST = 112, TOP = 254, HALF = 5.5, IN = 22.5;
const CORNER = [[28, 28], [-28, 28], [-28, -28], [28, -28]], level = (k) => FIRST + UP * k, wide = (k) => 4.4 - 0.3 * k, RUNS = 9;
/** On which side of its corner a flight begins, and where it goes to: west, south, east, north. */
const GOES = ['w', 's', 'e', 'n'], BACK = { w: 'e', e: 'w', n: 's', s: 'n' };
const middleOf = (k) => { const [x, z] = CORNER[k % 4]; return [x, level(k), z]; };

// ───── 1. The corners and the flights.
for (let k = 0; k <= RUNS; k++) {
  const [x, z] = CORNER[k % 4], y = level(k), out = k < RUNS ? GOES[k % 4] : null, from = k ? BACK[GOES[(k - 1) % 4]] : null, gaps = {};
  for (const [side, q] of [[out, k], [from, k - 1]]) if (side) { const c = side === 'w' || side === 'e' ? z : x, w = wide(q) / 2 + 0.03; gaps[side] = [[c - w, c + w, 4]]; }
  if (k === 0) gaps.n = [[23.2, 26, 3.4]]; if (k === RUNS) gaps.s = [[x - 1, x + 1, 2.9]];
  // The window on the way up is that of the first landing: the plain, and the crooked storeys below.
  if (k === 1) gaps.w = [[z - 1.53, z + 1.53, 3.2]];
  pad(x - HALF, z - HALF, x + HALF, z + HALF, y, k > 6 ? 'planks' : 'stone', SLAB); walls(x - HALF, z - HALF, x + HALF, z + HALF, y, 6, { ...SHAFT, gaps }); pad(x - HALF - 0.3, z - HALF - 0.3, x + HALF + 0.3, z + HALF + 0.3, y + 6.2, 'roof', { thick: 0.4 });
  if (k === RUNS) break;
  const w = wide(k) / 2, along = k % 4 % 2 === 0, to = GOES[k % 4], s = to === 'w' || to === 's' ? -1 : 1, N = 9;
  if (along) slope(-IN, z - w, IN, z + w, y, y + UP, to, 'steps', SLAB); else slope(x - w, -IN, x + w, IN, y, y + UP, to, 'steps', SLAB);
  if (along) slope(-IN, z - w - 0.3, IN, z + w + 0.3, y + 4.4, y + UP + 4.4, to, 'roof', { thick: 0.3 }); else slope(x - w - 0.3, -IN, x + w + 0.3, IN, y + 4.4, y + UP + 4.4, to, 'roof', { thick: 0.3 });
  for (let i = 0; i < N; i++) for (const d of [-w - 0.25, w + 0.25]) {
    const a = s * (-IN + 2 * IN * i / N + (i ? 0 : 0.05)), b = s * (-IN + 2 * IN * (i + 1) / N - (i < N - 1 ? 0 : 0.05)), h = y + UP * i / N; if (along) wall(a, z + d, b, z + d, h - 0.6, UP / N + 5, SHAFT); else wall(x + d, a, x + d, b, h - 0.6, UP / N + 5, SHAFT);
  }
}
// From the street: over the ladder in the gatehouse and through the outer wall.
pad(23.2, 33.5, 26, 36.4, FIRST, 'stone', SLAB); wall(23, 33.8, 23, 35.5, FIRST - 0.6, 4.2, SHAFT); wall(26.2, 33.8, 26.2, 35.5, FIRST - 0.6, 4.2, SHAFT); pad(22.8, 33.8, 26.4, 35.6, FIRST + 3.6, 'roof', { thick: 0.3 });

// Whom he meets: one of every place, in the order he met them. Then those who write.
const at = (k, dx, dz) => { const [x, y, z] = middleOf(k); return [x + dx, y, z + dz]; };
foe('last-1', 'tethered', ...at(1, -2, -2), 90); foe('last-2', 'catcher', ...at(2, -2, -2), 0); foe('last-3', 'leaner', ...at(3, 2.4, 1), 270); foe('last-4', 'weigher', ...at(4, 1.6, 2), 180); foe('last-5', 'striker', ...at(5, -1, -1), 90);
foe('copy-1', 'copyist', ...at(6, -2.4, -2.4), 45); foe('copy-2', 'copyist', ...at(7, 2.6, -2), 300);
// One of them sits beside what it has written, and it is not what the others write.
foe('copy-3', 'copyist-still', ...at(8, 2.6, 2.4), 225);
/** Reports, sheet on sheet, as the walls in the last room: only the sides that `sides` names are ever seen. */
const pile = (x0, z0, x1, z1, y, high, sides) => {
  block(x0 + 0.28, z0 + 0.28, x1 - 0.28, z1 - 0.28, y, r3(high - 0.06), 'paper'); block(x0, z0, x1, z1, y, high, 'unseen');
  for (const s of sides) { const run = s === 'n' || s === 's', [a, b] = run ? [x0, x1] : [z0 + 0.3, z1 - 0.3], n = Math.max(1, Math.round((b - a) / 2.6)), w = (b - a) / n, at = s === 'n' ? z1 - 0.3 : s === 's' ? z0 + 0.3 : s === 'e' ? x1 - 0.3 : x0 + 0.3; for (let i = 0; i < n; i++) { const c = a + w * (i + 0.5); t.prop('p-paperwall', r3(run ? c : at), y, r3(run ? at : c), { n: 0, e: 90, s: 180, w: 270 }[s], [r3(w / 4), r3(high / 3.2 * (1 - 0.05 * ((i + sides.length) % 2))), 1]); } }
};
// Where they write it goes up in all the corners, in steps, higher in every room; only the way through stays free.
for (const [k, tall] of [[6, 2.7], [7, 4], [8, 5.3]]) for (const [i, [dx, dz]] of [[1, 1], [-1, 1], [-1, -1], [1, -1]].entries()) {
  const [x, y, z] = middleOf(k), W = 5.22, u = 'ew'[dx > 0 ? 1 : 0], v = 'ns'[dz > 0 ? 1 : 0], put = (a, b, c, d, h, sides) => pile(r3(x + Math.min(dx * a, dx * b)), r3(z + Math.min(dz * c, dz * d)), r3(x + Math.max(dx * a, dx * b)), r3(z + Math.max(dz * c, dz * d)), y, r3(h), sides), far = 1 - 0.12 * ((i * 3 + k) % 4);
  put(3.6, W, 3.6, W, tall * far, u + v); put(3.9, W, 2.1 + 0.3 * (i % 2), 3.6, tall * far * 0.62, u + v); put(2.2 + 0.25 * (k % 2), 3.6, 4.05, W, tall * far * 0.4, u + v);
}
item('crumbs-1', 'crumb', ...at(3, -3.6, -3.6), { count: 8 }); item('crumbs-2', 'crumb', ...at(5, 3.8, 3.8), { count: 10 }); sign('board-under', ...at(8, -4.6, 0), 90);
sight([-27, level(1) + 1.7, 28], [-60, level(1) + 1, 28], 'the plain, through the one window');

// ───── 2. The last door. So far they all came, and here they knelt.
const Y = level(RUNS), PX = -28;
t.rest('lastdoor', PX - 3.4, Y, 30.6, 130, [PX - 4.2, Y, 29, 100]); sign('look-kneel', PX, Y, 24.7, 0); sign('board-silence', PX + 2.2, Y, 23.2, 0); item('flask-better', 'flask-better', PX - 1.6, Y, 23.8);
pile(PX + 2.6, 31.4, PX + 5.2, 33.2, Y, 2.3, 'sw'); pile(PX + 3.4, 30, PX + 5.2, 31.4, Y, 1.2, 'sw'); item('flask-more', 'flask-more', PX + 2, Y, 31);
door('paper', PX - 1, 22.25, PX + 1, 22.25, Y, 2.9, null); t.prop('p-doorpaper', PX, Y, 22.39); t.prop('p-kneelstone', PX, Y, 23.9); pad(PX - 0.7, 23.4, PX + 0.7, 24.4, Y + 0.17, 'worn', { thick: 0.15, felt: true });
// The room: paper on both sides up to the ceiling, and a way through no wider than one who had come in would have trodden. Nobody has.
pad(PX - HALF, 6, PX + HALF, 22.5, Y, 'planks', SLAB); walls(PX - HALF, 6, PX + HALF, 22, Y, 5, { ...SHAFT, gaps: { n: [[PX - 1, PX + 1, 2.9]], /* the wall of the room south of it */ s: false } }); pad(PX - HALF - 0.3, 5.9, PX + HALF + 0.3, 22.3, Y + 5.2, 'roof', { thick: 0.4 });
// Along the way stand the walls of sheets, none as high as the next, and behind them it goes on to the ceiling.
for (const [i, [a, b, c, d]] of [[-5.2, 6.4, -1.5, 13], [-5.2, 13.2, -2.2, 21.6], [1.4, 6.4, 5.2, 11], [2.3, 11.2, 5.2, 16.6], [1.6, 16.8, 5.2, 21.6]].entries()) {
  const west = a < 0, long = d - b - 0.6, n = Math.max(1, Math.round(long / 4)), front = west ? c - 0.3 : a + 0.3; block(PX + a + (west ? 0 : 0.3), b, PX + c - (west ? 0.3 : 0), d, Y, 5, 'paper'); block(west ? PX + c - 0.3 : PX + a, b, west ? PX + c : PX + a + 0.3, d, Y, 3, 'unseen');
  for (let k = 0; k < n; k++) t.prop('p-paperwall', r3(PX + front), Y, r3(b + 0.3 + long * (k + 0.5) / n), west ? 90 : 270, [r3(long / n / 4), [1.16, 0.9, 1.3, 1, 1.22, 0.86, 1.1][(i * 2 + k) % 7], 1]);
}
sign('look-heap', PX + 1.2, Y, 14, 90); item('last-report', 'last-report', PX - 1.4, Y, 14.6); t.data.airs.push({ air: 'air-paper', at: [PX, Y, 14], r: 8.5 });

// ───── 3. Behind it no other room, only the way out: up along the side of the beam to the axle house.
pad(PX - HALF, -9, PX + HALF, 6, Y, 'planks', SLAB); walls(PX - HALF, -9, PX + HALF, 6, Y, 6, { ...SHAFT, gaps: { n: [[PX - 1, PX + 1, 2.9]], w: [[-8.23, -5.77, 4]] } }); pad(PX - HALF - 0.3, -9.3, PX + HALF + 0.3, 5.7, Y + 6.2, 'roof', { thick: 0.4 });
pad(-36, -8.2, PX - HALF, -5.8, Y, 'planks', SLAB); slope(-62, -8.2, -36, -5.8, Y, TOP, 'w', 'ironstairs', { thick: 0.5 }); t.rail(-36, -8.4, -62, -8.4, Y, TOP, 'low'); t.rail(-36, -5.6, -62, -5.6, Y, TOP, 'low'); low(-36, -8.4, -33.6, -8.4, Y); low(-36, -5.6, -33.6, -5.6, Y);
pad(-73, -9, -62, 5, TOP, 'iron', { thick: 7 }); walls(-73, -9, -62, 3, TOP, 5, { ...SHAFT, gaps: { e: [[-8.23, -5.77, 3.4], [-1.3, 1.3, 3.2]], w: [[-1.3, 1.3, 3.2]] } }); pad(-73.4, -9.4, -61.6, 3.4, TOP + 5.2, 'roof', { thick: 0.4 });
t.rest('axle', -65.6, TOP, -3.4, 60, [-67, TOP, -4, 60]); door('out', -62, -1.3, -62, 1.3, TOP, 3.2, null); low(-73, 5, -62, 5, TOP); low(-73, 3.2, -73, 5, TOP); low(-62, 3.2, -62, 5, TOP);
// The axle: on one side it goes on into the wall, on the other into a pier.
t.prop('p-axle', -71.1, TOP, -6.3, 90); block(-72.7, -8.7, -69.6, -3.8, TOP, 3, 'unseen'); block(-72.7, -4.2, -69.4, -3.6, TOP, 5, 'shaft');

// ───── 4. The beam. No foe, no thing, no word, no wind.
const END = 297.5, WAY = { thick: 3, felt: true };
for (let x = -300; x < 300; x += 20) if (x !== -80 && x !== -20 && x !== 0) pad(Math.max(-END, x), -2, Math.min(END, x + 20), 2, TOP, 'beam', WAY);
for (const [a, b] of [[-END, -73], [-62, -11], [11, END]]) { const n = Math.round((b - a) / 12), long = (b - a) / n; for (let i = 0; i < n; i++) t.prop('p-beampiece', r3(a + long * (i + 0.5)), TOP, 0, 0, [r3(long / 12), 1, 1]); }
pad(-80, -2, -73, 2, TOP, 'beam', WAY); pad(-62, -2, -60, 2, TOP, 'beam', WAY);
{
  /** The rim of dark iron from a to b. */
  const rim = (x, z, X, Z, y) => { const long = Math.hypot(X - x, Z - z), n = Math.max(1, Math.round(long / 2)), yaw = Math.atan2(z - Z, X - x) * 180 / Math.PI; for (let i = 0; i < n; i++) t.prop('p-panrim', r3(x + (X - x) * (i + 0.5) / n), y, r3(z + (Z - z) * (i + 0.5) / n), r3(yaw), [r3(long / n / 2), 1, 1]); };
  rim(-END + 0.2, 2, -END + 0.2, -2, TOP); rim(END - 0.2, -2, END - 0.2, -0.42, TOP); rim(END - 0.2, 0.42, END - 0.2, 2, TOP);
  // The pan: eight-sided, a rim round it, open to both arms of the beam and to the few steps down to the pin.
  const R = 11, k = R * Math.tan(Math.PI / 8), P = [[k, -R], [R, -k], [R, k], [k, R], [-k, R], [-R, k], [-R, -k], [-k, -R]], y = TOP;
  t.floor(P.map(([x, z]) => [x, z, y]), 'pan', { thick: 0.6 }); pad(-20, -2, -R, 2, TOP, 'beam', WAY); pad(R, -2, 20, 2, TOP, 'beam', WAY); block(-2.4, -2.4, 2.4, 2.4, TOP - 8, 7.3, 'iron');
  P.forEach(([x, z], i) => { const [X, Z] = P[(i + 1) % 8], long = Math.hypot(X - x, Z - z), open = { 1: 2, 5: 2, 3: 1.2 }[i]; low(x, z, X, Z, y, { t: 0.3, look: 'unseen', gaps: open ? [[long / 2 - open, long / 2 + open]] : [] });
    for (const [p, q] of open ? [[0, long / 2 - open], [long / 2 + open, long]] : [[0, long]]) rim(x + (X - x) * p / long, z + (Z - z) * p / long, x + (X - x) * q / long, z + (Z - z) * q / long, y); });
  // Outside the north rim the pointer, in its yoke, and beside it the horn that calls every morning. Who sits in the pan has both before him.
  block(-1.3, -13.8, 4.4, -R - 0.35, y - 1.6, 1.4, 'iron'); for (const x of [-0.75, 0.6]) block(x, -12, x + 0.15, -11.8, y - 0.2, 4.7, 'iron'); block(-0.75, -12, 0.75, -11.8, y + 4.5, 0.14, 'iron');
  t.prop('p-pointer', 0, y - 0.2, -11.9); t.data.props.at(-1).when = ['!end-needle'];
  t.prop('p-horn', 3, y + 1.9, -12.3, 270); t.data.props.at(-1).when = ['!end-needle']; for (const x of [2.4, 3.45]) block(x, -13.7, x + 0.15, -13.55, y - 0.2, 2.1, 'iron');
  // What holds it all together, one storey down, on the axle itself.
  slope(-1.17, R, 1.17, 17, TOP - 3, TOP, 's', 'ironstairs', { thick: 0.3 }); pad(-1.2, 17, 1.2, 19.4, TOP - 3, 'iron', { thick: 0.4 }); pad(1.2, 12, 4.4, 19.4, TOP - 3, 'iron', { thick: 0.4 });
  t.rail(-1.4, R, -1.4, 17, TOP, TOP - 3); t.rail(1.4, R, 1.4, 17, TOP, TOP - 3); t.rail(-1.4, 17, -1.4, 19.6, TOP - 3, TOP - 3); t.rail(-1.4, 19.6, -0.6, 19.6, TOP - 3, TOP - 3); t.rail(0.6, 19.6, 4.6, 19.6, TOP - 3, TOP - 3); t.rail(4.6, 12, 4.6, 19.6, TOP - 3, TOP - 3);
  block(1.6, 11.2, 4.2, 11.96, TOP - 3.4, 2.4, 'iron'); sign('look-release', 2.9, TOP - 3, 13.1, 180); t.prop('p-panpin', 2.55, TOP - 3, 12.33); block(2.2, 11.98, 2.9, 12.68, TOP - 3, 1.6, 'unseen');
  foe('shadow', 'shadow', 0, y, 0, 90, { room: 'beam-pan' }); sign('look-lastline', -R + 1.2, y, 3.2, 270); t.person('ahead', 'ahead-beam', 7.4, y, -4.4, 300);
  const q = P.map(([x, z]) => [x * 0.96, z * 0.96]); t.room('pan', 'shadow', q, y - 1, y + 7, [{ a: [-R, -2], b: [-R, 2], y0: y, y1: y + 4 }, { a: [R, -2], b: [R, 2], y0: y, y1: y + 4 }, { a: [-1.2, R], b: [1.2, R], y0: y, y1: y + 4 }]);
}
// The heads: in the west nothing, in the east the nail.
sign('look-westend', -295.4, TOP, 0, 270); for (const x of [-END + 0.2, END - 0.2]) low(x, -2, x, 2, TOP, { look: 'unseen', t: 0.3 }); t.prop('p-beamend', 296.75, TOP, 0, 180); t.data.props.at(-1).when = ['!end-cut']; block(296.35, -0.4, 297.15, 0.4, TOP, 2.4, 'unseen'); t.data.walls.at(-1).when = ['!end-cut']; sign('look-lastpin', 295.4, TOP, 0, 90); t.data.signs.at(-1).when = ['!end-cut'];
sight([-60, TOP + 1.7, 0], [-9, TOP + 1.6, 0], 'who sits in the pan, from the door of the axle house'); sight([0, TOP + 1.7, -9], [290, TOP + 1, 0], 'the east end, from the pan');

// ───── 5. From outside: the pillar goes on up as it is, under the beam. In it that one window, and the hole for the stairs.
{
  const O = 35.3, y0 = 126, y1 = 246.4, OUT = { look: 'shaft', t: 0.4 }; wall(-O, O, O, O, y0, y1 - y0, OUT); wall(-O, -O, O, -O, y0, y1 - y0, OUT); wall(O, -O, O, O, y0, y1 - y0, OUT);
  wall(-O, -O, -O, O, y0, 6, { ...OUT, gaps: [[O + 26.47, O + 29.53, 3.2]] }); wall(-O, -O, -O, O, y0 + 6, Y - y0 - 6.6, OUT); wall(-O, -O, -O, O, Y - 0.6, y1 - Y + 0.6, { ...OUT, gaps: [[O - 8.7, O - 5.3, 5.6]] });
  for (const z of [26.3, 29.7]) wall(-O, z, -33.5, z, y0 - 0.2, 3.8, OUT); pad(-O, 26.3, -33.5, 29.7, y0, 'stone', SLAB); pad(-O, 26.1, -33.4, 29.9, y0 + 3.5, 'roof', { thick: 0.3 }); low(-O + 0.1, 26.5, -O + 0.1, 29.5, y0);
}
// Its roof, under the beam: four slopes that meet at the axle. Whoever steps off the beam here lands on it, and finds the rungs up to the pin.
{ const O = 35.2, e = 246.5, m = 249.4; for (const [a, b, c, d] of [[-O, -O, O, -O], [O, -O, O, O], [O, O, -O, O], [-O, O, -O, -O]]) t.floor([[a, b, e], [c, d, e], [0, 0, m]], 'roof-mist', { thick: 0.5 }); const z = 20.1; wall(-0.8, 19.4, 0.8, 19.4, 247.2, 3.35, { look: 'iron', t: 0.36 }); t.ladder('roof', [0, Math.round((m - (m - e) * z / O) * 1000) / 1000, z], [0, TOP - 3, 18.7], 180); }
t.data.seams = [{ to: 'street', a: [23.2, 34.6], b: [26, 34.6], y0: FIRST, y1: FIRST + 3.3 }];
t.soffits();
// What is over an opening lies a finger behind the wall on both sides of it: painted walls reach a little past their ends, and would lie in one plane there.
for (const w of t.data.walls) if (w.look === 'shaft' && t.data.walls.some((o) => o !== w && o.look === 'shaft' && o.y0 < w.y0 - 2 && o.y1 === w.y1 && (o.a[0] === w.b[0] && o.a[1] === w.b[1] || o.b[0] === w.a[0] && o.b[1] === w.a[1]) && Math.abs((o.b[0] - o.a[0]) * (w.b[1] - w.a[1]) - (o.b[1] - o.a[1]) * (w.b[0] - w.a[0])) < 0.01)) w.t = Math.round((w.t - 0.03) * 100) / 100;
export default t.data;
