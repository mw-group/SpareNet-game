// Bramblepost, the fourth land: the high pass. From the south the road climbs through firs to a hamlet of three houses, then to
// the old cable station on the saddle. East of the station the ground falls into the gulf; the cable goes over it, from needle to
// needle, to a far side nobody can walk to. In the west a frozen fall, in the north-east the ridge with the crooked mast; north
// of the saddle everything goes downhill to the gate. How cable, levers and sledge work stands in pass.ts.
//
// There is no water here. What lies round the land and far below it is a sea of clouds; no ground reaches down to it.

import { EDGE, hash, mix, near, noise, roadAt, soft, type Ground, type Kind, type Pad, type Road } from './land';
import { rules } from './pass';
import { CABIN, FOUR, LINE_Z, ROPE, ropeAt, SLOPE } from './rope';
import { from, type Nest, type Piece, type Put, type Region, type Spot } from './things';

/** Feet of the masts that stand on needles of rock in the gulf. */
const foot = (i: number): number => ROPE[i][1] - 9.6;
const PADS: Record<string, Pad> = {
  entry: { x: 60, z: -178, r: 8, soft: 12, y: 18 },
  hamlet: { x: 14, z: -66, r: 21, soft: 18, y: 36 },
  spring: { x: 54, z: -88, r: 9, soft: 9, y: 29 },
  summit: { x: -50, z: -80, r: 7, soft: 8, y: 45 },
  foot: { x: -146, z: -148, r: 13, soft: 12, y: 14 },
  station: { x: -26, z: 30, r: 15, soft: 8, y: 56 },
  saddle: { x: -8, z: 80, r: 10, soft: 14, y: 62 },
  shelf: { x: 48, z: 96, r: 9, soft: 7, y: 62 },
  ridge: { x: 98, z: 116, r: 10, soft: 4, y: 78 },
  fall: { x: -112, z: 22, r: 9, soft: 12, y: 50 },
  tarn: { x: -141, z: 22, r: 11.5, soft: 2.4, y: 59.1 },
  whirls: { x: -112, z: 122, r: 13, soft: 24, y: 47 },
  needle1: { x: ROPE[1][0], z: LINE_Z, r: 4.4, soft: 4, y: foot(1) },
  needle2: { x: ROPE[2][0], z: LINE_Z, r: 4.4, soft: 4, y: foot(2) },
  needle3: { x: ROPE[3][0], z: LINE_Z, r: 4.4, soft: 4, y: foot(3) },
  ledge: { x: 171, z: LINE_Z, r: 9, soft: 3, y: 69.5 },
  gulf: { x: 66, z: 4, r: 8, soft: 10, y: 28 },
  gate: { x: -30, z: 186, r: 9, soft: 6, y: 22 },
};
const ROADS: Road[] = [
  { wide: 1.9, points: [[60, -199, 18], [60, -178, 18], [50, -146], [30, -112], [14, -66]] },
  // Up to the station.
  { wide: 1.8, points: [[14, -66], [-10, -40, 41], [-34, -20, 46.5], [-44, 4, 51.5], [-32, 20, 56]] },
  { wide: 1.8, points: [[-28, 36, 56], [-26, 56, 58.5], [-8, 80, 62]] },
  { wide: 1.6, points: [[-8, 80, 62], [20, 92, 62], [48, 96, 62]] },
  // Down to the gate, for those who would rather walk.
  { wide: 1.8, points: [[-8, 80, 62], [-34, 100, 54], [-6, 122, 46], [-44, 142, 36], [-30, 164, 27], [-30, 199, 22]] },
  { wide: 1.6, points: [[14, -66], [36, -76, 33], [54, -88, 29]] }, { wide: 1.5, points: [[14, -66], [-20, -80, 41], [-50, -80, 45]] },
  // Round the east into the gulf.
  { wide: 1.6, points: [[54, -88, 29], [96, -84, 31], [128, -52, 30.5], [106, -24, 29], [66, 4, 28]] },
  // To the frozen fall and the snowfield behind it.
  { wide: 1.6, points: [[-44, 4, 51.5], [-78, 6, 50.5], [-112, 22, 50]] }, { wide: 1.5, points: [[-34, 100, 54], [-72, 108], [-112, 122]] },
  SLOPE,
];

/** The gulf: 0 outside, 1 on its floor. */
const gulf = (x: number, z: number): number => { const w = (noise(x, z, 26, 301) - 0.5) * 14; return soft(1, 0.86, Math.hypot((x - 74 + w) / 84, (z - 27 + w) / 46)); };
function wild(x: number, z: number): number {
  const w = (noise(x, z, 46, 302) - 0.5) * 24, x1 = x + w, z1 = z + (noise(x, z, 46, 303) - 0.5) * 24;
  // Up from the south, a broad saddle, down again to the north.
  let h = 19 + soft(-170, -60, z1) * 16 + soft(-60, 34, z1) * 22 + soft(30, 80, z1) * 5 - soft(86, 172, z) * 39;
  h += (noise(x1, z1, 70, 304) - 0.5) * 12 + (noise(x, z, 27, 305) - 0.5) * 4 + (noise(x, z, 11, 306) - 0.5) * 0.9;
  // The west side of the south sinks towards the foot of the long slope.
  h -= soft(-30, -120, x) * soft(-50, -120, z) * 14;
  // Rock breaks through in steps.
  h += soft(0.6, 0.66, noise(x1, z1 * 1.8, 48, 307)) * 4.5 * soft(150, 130, z);
  h = mix(h, 28 + (noise(x, z, 18, 308) - 0.5) * 4, gulf(x, z));
  // One way in, from the south-east.
  h = mix(h, 29 + (noise(x, z, 18, 308) - 0.5) * 3, soft(26, 15, Math.hypot(x - 112, (z + 34) * 0.62)));
  // A wall in the west, over which the frozen water hangs.
  h = Math.max(h, mix(h, 59 + (noise(x, z, 16, 309) - 0.5) * 4, soft(-126, -131, x + (noise(x, z, 14, 310) - 0.5) * 5) * soft(-22, -10, z) * soft(66, 52, z)));
  // The ridge of the crooked mast.
  const r = Math.hypot((x1 - 104) * 0.72, z - 116) + (noise(x, z, 9, 311) - 0.5) * 4;
  h = Math.max(h, mix(h, 78, soft(17, 12.5, r)), mix(h, 66, soft(29, 24, r)));
  // Mountains all round, open where the roads and the cable go.
  const e = soft(174, 192, x + (noise(x, z, 22, 312) - 0.5) * 12) * soft(8, 15, Math.abs(z - LINE_Z)), v = soft(-172, -192, x + (noise(x, z, 22, 313) - 0.5) * 12);
  h += (e + v) * 34 + soft(-174, -190, z + (noise(x, z, 22, 314) - 0.5) * 12) * soft(9, 20, Math.abs(x - 60)) * 28;
  return Math.max(9, h) + soft(178, 192, z) * soft(9, 18, Math.abs(x + 30)) * 24;
}

function woods(x: number, z: number): number {
  let k = 0;
  for (const [cx, cz, r] of [[118, -138, 48], [8, -146, 34], [-60, -150, 30], [-88, -56, 32], [150, -40, 24], [-70, 62, 20], [40, 148, 32], [-104, 164, 32], [120, 172, 30]]) k = Math.max(k, soft(r, r * 0.5, Math.hypot(x - cx, z - cz) + (noise(x, z, 22, 330) - 0.5) * 24));
  return k * soft(SLOPE.wide + 1, SLOPE.wide + 5, near(x, z, SLOPE).d);
}
/** Tufts that look out of the snow, and stars of the mountains on the lee side of rocks. */
const lush = (x: number, z: number): number => soft(0.55, 0.68, noise(x, z, 24, 360)) * 0.7, blooms = (x: number, z: number): number => soft(0.68, 0.76, noise(x, z, 14, 361)) * 0.5;
function kind(x: number, z: number, y: number, steep: number): Kind {
  if (z > 180 && Math.abs(x + 30) > 11 && y > 25) return 'thorn';
  if (steep > 1.02) return 'rock';
  if (near(x, z, SLOPE).d < SLOPE.wide) return 'snow';
  if (Math.hypot(x - PADS.tarn.x, z - PADS.tarn.z) < 8 + noise(x, z, 6, 320) * 3 || Math.hypot(x - PADS.spring.x, z - PADS.spring.z) < 5 + noise(x, z, 5, 321) * 3) return 'ice';
  if (roadAt(x, z) < 0.2 + (noise(x, z, 3, 322) - 0.5)) return 'path';
  return 'snow';
}

const S = PADS.station, HALL = S.y + 5.35, STATION = { x: ROPE[0][0], z: LINE_Z };
/** Snowmen up the road, each a little smaller: Tove has practised. */
const ROW: Piece[] = [[43, -132], [37, -123], [31, -112], [26.6, -101], [21.5, -91]].map(([x, z], i) => ({ model: 'm4-snowman', x: x - 3.4, y: 0, z, ry: 120 + i * 9, size: 1.1 - i * 0.13 }));
/** Where the ground falls away at the rim of a place: these stand on it by themselves, not at the height of the place. */
const RIM: Piece[] = [{ model: 'm4-flags', x: -13, y: 60.01, z: 85, ry: 20, size: 1 }, { model: 'm4-flags', x: -44.4, y: 44.25, z: -80, ry: 90, size: 0.8 }, { model: 'm4-fence', x: -47.5, y: 44.99, z: -74.1, ry: 0, size: 1 }, { model: 'm4-rock-b', x: -157, y: 13.79, z: -155, ry: 40, size: 0.7 }, { model: 'm4-rock-a', x: -17, y: 61.89, z: 78, ry: 0, size: 1 }];
const BUILT: Piece[] = [
  ...from(PADS, 'entry', [['m4-rock-a', -8, 5, 0], ['m4-rock-c', 7, 6, 40], ['m4-flags', 0, 11, 0]]), ...ROW, ...RIM,
  // Three houses round a well-trodden place; the bakery stands above its spring.
  ...from(PADS, 'hamlet', [['m4-house-b', 14, -4, 285], ['m4-house-a', -13, 8, 130], ['m4-house-a', -9, -13, 40, 0.92], ['m4-fence', 5, 16, 10], ['m4-fence', 9.2, 15, 15], ['m4-fence', -18, -2, 90], ['m4-drift', -15, 0, 20], ['m4-drift', 17, 7, 100], ['sign', 3.4, -17, 0]]),
  ...from(PADS, 'spring', [['m4-rock-a', -6.5, 5, 30], ['m4-rock-c', 7, 4, 0], ['m4-rock-a', 7.5, -5, 80, 0.9], ['m4-icicles', -5.6, 3.4, 130]]),
  ...from(PADS, 'summit', [['m4-fence', -1.4, 6.4, 0]]),
  ...from(PADS, 'foot', [['m4-drift', -9, 4, 30, 1.6], ['m4-drift', -7, 9, 80, 1.4], ['m4-rock-a', 9, -9, 0]]),
  // The old station: the hall still stands; round it the walls of what was a hotel once.
  { model: 'm4-station', ...STATION, y: S.y, ry: 90, size: 1 },
  ...from(PADS, 'station', [['m4-gate', -8, -13, 20], ['m4-wall-long', -14, -8, 70], ['m4-wall-end', -14.6, -1, 90], ['m4-wall-low', -13.5, 7, 80], ['m4-pillar', -9, 12, 0], ['m4-pillar', -2, 13.5, 0, 0.8], ['m4-wall-low', 6.5, 12.6, 350], ['m4-drift', -10, 4, 20]]),
  // Three benches in a row, swept clean of snow.
  ...[0, 1, 2].map((i): Piece => ({ model: 'crate', x: S.x - 5 + i * 2, y: 0, z: S.z - 8.6, ry: 90 + i * 17, size: 0.7 })),
  ...from(PADS, 'saddle', [['m4-cairn', 4, 2.5, 0, 1.2], ['m4-cairn', 6.2, 1.4, 60, 0.6]]),
  ...from(PADS, 'shelf', [['m4-rock-c', -6, 5, 0], ['m4-flags', -3, -7.4, 0, 0.9]]),
  ...from(PADS, 'fall', [['m4-rock-a', -7, -8, 20], ['m4-rock-b', -8.4, 9.6, 0, 0.8], ['m4-icicles', -13.6, -5.4, 90]]), { model: 'm4-fall', x: -127.6, y: 50, z: 22, ry: 90, size: 1 },
  ...from(PADS, 'whirls', [['m4-rock-b', 4, 6, 60], ['m4-rock-a', -8, 3, 0], ['m4-rock-c', -3, -9, 0]]),
  ...[1, 2, 3].map((i): Piece => ({ model: 'm4-mast', x: ROPE[i][0], y: PADS['needle' + i].y, z: LINE_Z, ry: 90, size: 1 })), { model: 'm4-gate', x: 184, y: ropeAt(184).y - 4.72, z: LINE_Z - 2.7, ry: 90, size: 1 }, { model: 'm4-gate', x: 184, y: ropeAt(184).y - 4.72, z: LINE_Z + 2.7, ry: 90, size: 1 },
  { model: 'sign', x: 8, y: 0, z: -48, ry: 0, size: 1 },
];

const n1 = PADS.needle1, n2 = PADS.needle2;
const SPOTS: Spot[] = [
  { id: 'box4-hut', kind: 'letterbox', x: 20, z: -76, ry: 330 }, { id: 'box4-slope', kind: 'letterbox', x: -46, z: -76, ry: 200 }, { id: 'box4-station', kind: 'letterbox', x: -33, z: 14, ry: 160 }, { id: 'box4-saddle', kind: 'letterbox', x: -13, z: 76, ry: 60 },
  { id: 'box4-mast', kind: 'letterbox', x: 45, z: 100, ry: 180 }, { id: 'box4-fall', kind: 'letterbox', x: -106, z: 27, ry: 220 }, { id: 'box4-gate', kind: 'letterbox', x: -25, z: 182, ry: 270 },
  { id: 'halvar', kind: 'person', x: S.x - 1.6, z: S.z - 7.4, ry: 200 }, { id: 'signe', kind: 'person', x: 22.4, z: -70, ry: 250 }, { id: 'tove', kind: 'person', x: 5.4, z: -62.8, ry: 100 }, { id: 'postman', kind: 'person', model: 'm4-snowman', x: 3.4, z: -65.4, ry: 95 },
  { id: 'lever-1', kind: 'lever', x: STATION.x + 0.6, z: LINE_Z + 2.62, y: HALL, ry: 90 }, { id: 'lever-2', kind: 'lever', x: n1.x + 0.9, z: LINE_Z + 1.02, y: n1.y + 6.2, ry: 90 }, { id: 'lever-3', kind: 'lever', x: n2.x + 0.9, z: LINE_Z + 1.02, y: n2.y + 6.2, ry: 90 },
  { id: 'sledge', kind: 'sledge', x: -54.6, z: -84.4, ry: 229 },
  { id: 'chest-four', kind: 'chest', x: FOUR + 0.95, z: LINE_Z - 2.7, y: ropeAt(FOUR).y + CABIN.roof, ry: 270, what: 'post' },
  { id: 'chest4-fall', kind: 'chest', x: -146, z: 26, ry: 110, what: 'ribbon' }, { id: 'chest4-ledge', kind: 'chest', x: 174, z: LINE_Z + 6.4, ry: 200, what: 'ribbon' }, { id: 'chest4-gulf', kind: 'chest', x: 128, z: 12, ry: 250, what: 'stamps' }, { id: 'chest4-whirls', kind: 'chest', x: -108.3, z: 128.3, y: 53.2, ry: 220, what: 'stamps' }, { id: 'chest4-wood', kind: 'chest', x: 142, z: -146, ry: 300, what: 'stamps' }, { id: 'chest4-foot', kind: 'chest', x: -158, z: -152, ry: 70, what: 'stamps' },
  { id: 'heart-spring', kind: 'heart', x: 54, z: -88 }, { id: 'heart-slope', kind: 'heart', x: -148, z: -154 }, { id: 'heart-mast', kind: 'heart', x: 100, z: 119 },
  { id: 'read4-board', kind: 'read', x: STATION.x - 1.7, z: LINE_Z + 2.66, y: HALL, ry: 180, model: 'sign' }, { id: 'read4-code', kind: 'read', x: STATION.x + 2.1, z: LINE_Z - 2.62, y: HALL, ry: 0, model: 'note' }, { id: 'read4-guests', kind: 'read', x: S.x - 6.4, z: S.z - 8.4, ry: 180, what: 'leaf', model: 'note' },
  { id: 'read4-four', kind: 'read', x: n2.x + 1.25, z: LINE_Z - 1.2, y: n2.y + 6.2, ry: 270, model: 'note' }, { id: 'read4-mast', kind: 'read', x: n1.x - 1.25, z: LINE_Z + 1.2, y: n1.y + 6.2, ry: 90, model: 'note' }, { id: 'read4-prices', kind: 'read', x: 17.4, z: -65, ry: 260, model: 'sign' }, { id: 'read4-top', kind: 'read', x: -4, z: 82.5, ry: 200, what: 'look', model: 'm4-rock-c' }, { id: 'read4-flags', kind: 'read', x: -10.4, z: 84, ry: 200, what: 'look' },
  { id: 'gate-pass', kind: 'gate', x: -30, z: 191, ry: 0 },
  // The gulf gives everybody back who falls into it; two more lead up to the ridge.
  { id: 'vent4-0', kind: 'vent', x: -1, z: 16, y: 35 }, { id: 'vent4-1', kind: 'vent', x: 25, z: 42, y: 35 }, { id: 'vent4-2', kind: 'vent', x: 58, z: 20, y: 36 }, { id: 'vent4-3', kind: 'vent', x: 104, z: 40, y: 38 },
  { id: 'vent4-4', kind: 'vent', x: 62, z: 101, y: 63 }, { id: 'vent4-5', kind: 'vent', x: -104, z: 114 }, { id: 'vent4-6', kind: 'vent', x: -30, z: 112 }, { id: 'vent4-7', kind: 'vent', x: -116, z: 31 },
  { id: 'stray4-1', kind: 'stray', x: 84, z: -158 }, { id: 'stray4-2', kind: 'stray', x: -34, z: -132 }, { id: 'stray4-3', kind: 'stray', x: -100, z: -58 }, { id: 'stray4-4', kind: 'stray', x: 140, z: -66 },
  { id: 'stray4-5', kind: 'stray', x: 36, z: 6 }, { id: 'stray4-6', kind: 'stray', x: -146, z: 14 }, { id: 'stray4-7', kind: 'stray', x: 108, z: 110 }, { id: 'stray4-8', kind: 'stray', x: 34, z: 142 },
];

const NESTS: Nest[] = [
  { id: 'way4-0', x: 40, z: -140, foes: [['thornling', 0, 0], ['thornling', 4, 2]] }, { id: 'way4-1', x: -50, z: -2, foes: [['owl', 0, 0], ['thornling', -4, 2]] }, { id: 'way4-2', x: 104, z: -74, foes: [['boar', 0, 0]] }, { id: 'way4-3', x: -80, z: 8, foes: [['owl', 0, 0]] },
  { id: 'heart-spring', x: 54, z: -88, foes: [['owl', -5, 3], ['owl', 5, 3], ['thornling', 0, -6]] }, { id: 'heart-slope', x: -146, z: -150, foes: [['boar', -5, 6], ['boar', 8, 2]] }, { id: 'heart-mast', x: 98, z: 117, foes: [['owl', -5, 2], ['owl', 5, 2], ['owl', 0, -6]] },
  { id: 'gulf', x: 74, z: 10, foes: [['boar', 0, 0], ['owl', 8, 6]] }, { id: 'gulf-2', x: 112, z: 14, foes: [['boar', 0, 0]] }, { id: 'fall', x: -110, z: 18, foes: [['boar', 0, 0], ['thornling', 5, 4]] }, { id: 'whirls', x: -112, z: 120, foes: [['owl', -4, 0], ['boar', 5, 0]] },
  { id: 'wood', x: 134, z: -138, foes: [['thornling', 0, 0], ['thornling', 4, 3], ['boar', -4, 4]] }, { id: 'down', x: -40, z: 142, foes: [['owl', 0, 0], ['thornling', -3, -1]] }, { id: 'gate4', x: -18, z: 160, foes: [['boar', 0, 0]] },
];

function nature(g: Ground, put: Put, free: (x: number, z: number, room: number) => boolean): void {
  const step = 5.4, n = Math.floor((2 * EDGE - 8) / step);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const r = (k: number): number => hash(i, j, 700 + k), x = -EDGE + 4 + (i + 0.15 + r(0) * 0.7) * step, z = -EDGE + 4 + (j + 0.15 + r(1) * 0.7) * step, y = g.at(x, z), s = g.slope(x, z, 1.2), steep = Math.hypot(s.x, s.z), w = woods(x, z), ry = r(2) * 360, p = r(3), q = r(6);
    if (z > 180 && Math.abs(x + 30) > 12 && y > 25) { if (p < 0.5) put('snag', x, z, ry, 1.1 + r(4) * 0.9, -0.3); continue; }
    if (steep > 0.9) continue;
    // How much lower the ground lies `far` metres away: things with a broad foot sink by it, so that no edge hangs in the air.
    const dip = (far: number): number => y - Math.min(g.at(x + far, z), g.at(x - far, z), g.at(x, z + far), g.at(x, z - far));
    if (p < 0.012 + 0.56 * w && free(x, z, 2.8)) { put('m4-fir', x, z, ry, 0.8 + r(4) * 0.6, -0.1); continue; }
    if (q < 0.016 && free(x, z, 3)) put(q < 0.004 ? 'm4-rock-b' : q < 0.009 ? 'm4-rock-a' : 'm4-rock-c', x, z, ry, 0.55 + r(4) * 0.5, -0.2 - dip(1.6) * 0.7);
    else if (q < 0.05 && steep < 0.5 && free(x, z, 1.8) && dip(2) < 0.9) put('m4-drift', x, z, ry, 0.7 + r(4) * 0.6, -0.08 - dip(2) * 0.8);
  }
}

export const fourth: Region = {
  id: 4, rules, sea: '#eef2f8f0', cast: [0.96, 0.99, 1.05], flock: [-26, 30], pads: PADS, roads: ROADS, fields: [], wild, kind, woods, lush, blooms, built: BUILT, spots: SPOTS, nests: NESTS, nature,
  start: { x: 60, y: 18, z: -180, yaw: 0 }, exits: [{ x: 60, z: -193, r: 6, to: 3, at: { x: 60, y: 15, z: 180, yaw: 180 } }, { x: -30, z: 193, r: 6, to: 5, at: { x: -30, y: 20, z: -180, yaw: 0 } }],
  briars: { 'heart-spring': [66, -98, 40], 'heart-slope': [-161, -166, 30], 'heart-mast': [110, 128, 10] },
};
