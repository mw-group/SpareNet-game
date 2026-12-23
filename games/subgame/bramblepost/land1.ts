// Bramblepost, the first land: a green valley round a high crag, with a village, a lagoon and the sea in the south. Its shape,
// its roads, what stands on it and where something happens. The tools are in land.ts and things.ts.

import { EDGE, hash, inField, near, mix, noise, roadAt, soft, type Field, type Ground, type Kind, type Pad, type Road } from './land';
import { rules } from './valley';
import { from, T, type Nest, type Piece, type Put, type Region, type Spot } from './things';

const PADS: Record<string, Pad> = {
  station: { x: -128, z: -122, r: 13, soft: 34, y: 23 },
  village: { x: -38, z: -52, r: 30, soft: 22, y: 9.5 },
  top: { x: 22, z: 48, r: 21, soft: 5, y: 46 },
  sorting: { x: 132, z: 92, r: 27, soft: 15, y: 19 },
  light: { x: 158, z: -142, r: 9, soft: 6, y: 15 },
  hermit: { x: 104, z: -52, r: 7, soft: 10, y: 2.6 },
  shepherd: { x: -146, z: 18, r: 9, soft: 14, y: 21 },
  campWood: { x: -112, z: 112, r: 12, soft: 12, y: 24 },
  campHill: { x: 66, z: -8, r: 11, soft: 10, y: 15 },
  campShore: { x: 34, z: -138, r: 11, soft: 12, y: 4.5 },
  stones: { x: -62, z: 58, r: 10, soft: 14, y: 17 },
  gate: { x: 62, z: 176, r: 10, soft: 10, y: 27 },
};

const ROADS: Road[] = [
  // From the station to the village, on to the tower, round the mesa up to its top.
  { wide: 1.9, points: [[-120, -118], [-96, -106], [-74, -84], [-56, -66], [-38, -52]] },
  { wide: 1.9, points: [[-38, -52], [-16, -36], [8, -22], [34, -14, 12], [58, 2, 15], [74, 28, 19], [73, 56, 24], [55, 82, 29], [24, 92, 33.5], [-7, 80, 38], [-20, 54, 42], [-8, 42, 45], [8, 45, 46]] },
  { wide: 1.8, points: [[74, 28, 19], [96, 48], [112, 74], [130, 84]] },
  { wide: 1.7, points: [[55, 82, 29], [68, 112], [58, 142], [62, 172]] },
  { wide: 1.7, points: [[-38, -52], [-62, -28], [-92, -10], [-122, 4], [-142, 16]] },
  { wide: 1.6, points: [[-62, -28], [-70, 10], [-64, 52], [-84, 84], [-108, 104]] },
  { wide: 1.8, points: [[-38, -52], [-22, -84], [2, -112], [30, -132], [70, -146], [112, -142], [154, -140]] },
  { wide: 1.5, points: [[-128, -122], [-150, -96], [-158, -60], [-156, -20], [-146, 14]] },
];

/** The land before anybody built on it. */
function wild(x: number, z: number): number {
  const w = (noise(x, z, 46, 1) - 0.5) * 26, x1 = x + w, z1 = z + (noise(x, z, 46, 2) - 0.5) * 26;
  let h = 9 + (noise(x1, z1, 92, 3) - 0.5) * 15 + (noise(x, z, 34, 4) - 0.5) * 6 + (noise(x, z, 13, 5) - 0.5) * 1.5;
  // The land climbs to the north and west.
  h += soft(-60, 200, z) * 11 + soft(0, -190, x) * 9;
  // The mesa in the middle: a steep wall with a step half way up.
  const m = Math.hypot(x1 - 22, (z1 - 48) * 1.06) + (noise(x, z, 9, 6) - 0.5) * 3;
  h = Math.max(h, mix(h, 31, soft(47, 40, m)), mix(h, 46 + (noise(x, z, 17, 7) - 0.5) * 2, soft(33, 27.5, m)));
  // Three crags to climb, each with a flat head.
  for (const [cx, cz, r, top] of [[-92, 44, 9, 34], [168, 24, 11, 32], [-20, 148, 13, 41], [-168, -62, 8, 30]] as const) {
    const d = Math.hypot(x1 - cx, z1 - cz) + (noise(x, z, 7, 8) - 0.5) * 3;
    h = Math.max(h, mix(h, top, soft(r + 5, r, d)));
  }
  // The lagoon, its way out to the sea, and the sea to the south and east.
  const lake = Math.hypot((x1 - 104) * 0.86, z1 + 52);
  h = mix(h, -3.6, soft(54, 34, lake));
  const river = near(x1, z1, { wide: 0, points: [[120, -80], [140, -98], [168, -104], [205, -100]] }).d;
  h = mix(h, -2.6, soft(19, 7, river));
  h = mix(h, -7, soft(-158, -188, z1 + (noise(x, z, 30, 9) - 0.5) * 14));
  h = mix(h, -7, soft(172, 194, x1 + (noise(x, z, 30, 10) - 0.5) * 12) * soft(150, 60, z));
  // Walls of rock in the north and west.
  h += soft(166, 188, z + (noise(x, z, 24, 11) - 0.5) * 16) * 34;
  h += soft(-172, -190, x + (noise(x, z, 24, 12) - 0.5) * 14) * soft(-176, -120, z) * 30;
  return h;
}

const FIELDS: Field[] = [
  { x: -84, z: -48, w: 20, d: 15, ry: 14, crop: 'wheat' }, { x: -66, z: -96, w: 17, d: 13, ry: -32, crop: 'wheat' }, { x: 4, z: -62, w: 15, d: 13, ry: 8, crop: 'cabbage' },
];
/** Where the grass stands long, 0 to 1, in broad patches with short turf between them. */
const lush = (x: number, z: number): number => soft(0.54, 0.64, noise(x, z, 27, 60));
/** Where flowers grow together, 0 to 1. */
const blooms = (x: number, z: number): number => soft(0.62, 0.7, noise(x, z, 14, 61));
/** How much of a wood stands here, 0 to 1. */
function woods(x: number, z: number): number {
  let k = 0;
  for (const [cx, cz, r] of [[-112, 118, 66], [-150, 158, 40], [118, 150, 40], [-150, -78, 20], [40, -100, 24], [168, 62, 20]]) k = Math.max(k, soft(r, r * 0.55, Math.hypot(x - cx, z - cz) + (noise(x, z, 22, 30) - 0.5) * 26));
  return k;
}

/** What the ground is made of, from its height, its steepness and where it lies. */
function kind(x: number, z: number, y: number, steep: number): Kind {
  if ((z > 178 && Math.abs(x - 62) > 13 && y > 36) || (x < -184 && y > 26)) return 'thorn';
  if (steep > 1.15) return 'rock';
  if (y < 1.5 + noise(x, z, 14, 20) * 0.9) return 'sand';
  const v = Math.hypot(x - PADS.sorting.x, z - PADS.sorting.z);
  if (v < 20 + noise(x, z, 6, 21) * 5) return 'stone';
  if (roadAt(x, z) < 0.25 + (noise(x, z, 3, 22) - 0.5)) return 'path';
  for (const f of FIELDS) if (inField(f, x, z)) return 'field';
  if (woods(x, z) > 0.5) return 'wood';
  return noise(x, z, 40, 23) > 0.6 ? 'dry' : 'grass';
}


/** Everything built by people. */
const BUILT: Piece[] = [
  ...from(PADS, 'station', [['station', -7.5, 8, 142], ['fence', 5, -12.5, 20], ['fence', 8, -11, 35], ['cart', 4.5, 10.5, 15], ['crate', -10.5, 2.4, 12], ['crate', -11, 3.8, 40], ['hay', -11, -4, 0]]),
  ...from(PADS, 'village', [['house-a', -15, 12, 125], ['house-b', -2, 19, 180], ['house-c', 14, 14, 215], ['house-a', -19, -5, 80], ['house-b', 17, -11, 290], ['house-c', -6, -19, 8], ['mill', 24, 5, 230], ['well', 1, 1, 0], ['stall', 8, -4, 250], ['stall', -8, 5, 100],
    ['fence', -11, -16, 40], ['fence', -13.4, -14, 40], ['fence', 9, 20, 10], ['fence', 6, 20.5, 10], ['hay', 20, 13, 0], ['hay', 21.8, 12, 0], ['crate', 9.8, -7, 20], ['crate', -21, 1, 5], ['sign', 6, 7, 40]]),
  ...from(PADS, 'top', [['tower', 0, 0, 0], ['wall-low', -11, 8, 60], ['stub', 9, -9, 0], ['stub', -9, -10, 0], ['stub', 10, 9, 0]]),
  ...from(PADS, 'light', [['light', 0, 0, 0], ['hut', -7.5, 4, 120], ['crate', -4, -5, 20]]),
  ...from(PADS, 'hermit', [['hut', 2, 2, 200], ['crate', -2.6, 2.4, 30]]),
  ...from(PADS, 'shepherd', [['house-c', 1, 5, 175], ['fence', 8, 0, 90], ['fence', 8, -3, 90], ['fence', 6.6, -4.6, 0], ['fence', 3.6, -4.6, 0], ['hay', 6, 0, 0]]),
  ...from(PADS, 'sorting', [
    ['hall', 0, 12, 0], ['hall-roof', 0, 12, 0],
    ['wall-long', -14, -14, 0], ['wall-low', -8, -14, 0], ['wall-long', 14, -14, 0], ['wall-low', 8, -14.2, 0], ['wall-end', -17, -8, 90], ['wall-long', -17, -1, 90], ['wall-long', -17, 6, 90], ['wall-end', 17, -9, 90], ['wall-long', 17, 1, 90], ['wall-low', 17, 8, 90],
    ['pillar', -7, -5, 0], ['pillar', 7, -5, 0], ['stub', -7, 1, 0], ['pillar', 7, 1, 0], ['stub', 0, -8, 0], ['plinth', -12, 2, 0, 1.4], ['pillar', 12, -8, 0, 0.8]]),
  ...from(PADS, 'stones', Array.from({ length: 7 }, (_, i): [string, number, number, number, number] => ['menhir', Math.sin(i * 0.9) * 7, Math.cos(i * 0.9) * 7, i * 51, 0.8 + ((i * 3) % 5) * 0.12])),
  // The jumping board of the post office: from here the kite goes far over the land.
  { model: 'pier', x: -112.5, y: 22.25, z: -125.2, ry: 100, size: 1 },
  // Brambles as high as houses look over the northern and western walls.
  ...([[-176, 182, 20, 1.5], [-128, 186, 70, 1.2], [-84, 183, 140, 1.6], [-40, 187, 10, 1.25], [4, 184, 95, 1.5], [30, 189, 40, 1.1], [98, 185, 160, 1.45], [140, 187, 60, 1.2], [180, 180, 110, 1.6], [-193, 128, 30, 1.4], [-190, 74, 100, 1.2], [-194, 22, 160, 1.5], [-191, -30, 60, 1.2]] as const).map(([x, z, ry, size]) => ({ model: 'briar', x, y: 0, z, ry, size })),
  { model: 'pier', x: 88, y: 0, z: -14, ry: 160, size: 1 }, { model: 'pier', x: 100, y: 0, z: -42, ry: 170, size: 1 },
  { model: 'bridge', x: 160, y: -0.3, z: -107.8, ry: 0, size: 1.4 },
  { model: 'cart', x: -88, y: 0, z: -90, ry: 200, size: 1 }, { model: 'sign', x: -98, y: 0, z: -103, ry: 60, size: 1 }, { model: 'sign', x: 32, y: 0, z: -18, ry: 20, size: 1 }, { model: 'sign', x: -64, y: 0, z: -24, ry: 300, size: 1 },
  { model: 'old', x: 142, y: 0, z: -30, ry: 0, size: 1 },
];


const SPOTS: Spot[] = [
  { id: 'box-station', kind: 'letterbox', x: -119.4, z: -127.6, ry: 280 }, { id: 'box-village', kind: 'letterbox', x: -31, z: -46, ry: 200 }, { id: 'box-top', kind: 'letterbox', x: 14, z: 39, ry: 200 },
  { id: 'box-light', kind: 'letterbox', x: 150, z: -137, ry: 250 }, { id: 'box-sorting', kind: 'letterbox', x: 126, z: 70, ry: 180 }, { id: 'box-shepherd', kind: 'letterbox', x: -141, z: 12, ry: 140 }, { id: 'box-gate', kind: 'letterbox', x: 57, z: 164, ry: 160 },
  { id: 'odila', kind: 'person', x: -122.8, z: -123.4, ry: 240 }, { id: 'tobit', kind: 'person', x: -19, z: -50, ry: 230 }, { id: 'pim', kind: 'person', x: -36, z: -48, ry: 150 }, { id: 'hanne', kind: 'person', x: -31.5, z: -57.5, ry: 300 },
  { id: 'runa', kind: 'person', x: -145, z: 16, ry: 160 }, { id: 'ansgar', kind: 'person', x: 103, z: -49.5, ry: 200 }, { id: 'maren', kind: 'person', x: 153, z: -141, ry: 270 },
  { id: 'dummy-1', kind: 'dummy', x: -125.2, z: -117.4, ry: 200 }, { id: 'dummy-2', kind: 'dummy', x: -122.4, z: -115.4, ry: 215 },
  { id: 'horn', kind: 'horn', x: 22, z: 48, y: 66.4 },
  { id: 'chest-top', kind: 'chest', x: 25.5, z: 44.5, ry: 220, y: 53, what: 'stamps' }, { id: 'chest-wood', kind: 'chest', x: -118, z: 118, ry: 140, what: 'ribbon' }, { id: 'chest-hill', kind: 'chest', x: 71, z: -5, ry: 230, what: 'stamps' },
  { id: 'chest-shore', kind: 'chest', x: 34, z: -146, ry: 0, what: 'ribbon' }, { id: 'chest-hall', kind: 'chest', x: 132, z: 107.4, ry: 180, what: 'blade' }, { id: 'chest-crag', kind: 'chest', x: 168, z: 24, ry: 250, what: 'ribbon' }, { id: 'chest-west', kind: 'chest', x: -168, z: -62, ry: 90, what: 'stamps' },
  { id: 'heart-wood', kind: 'heart', x: -112, z: 113 }, { id: 'heart-hill', kind: 'heart', x: 67, z: -8 }, { id: 'heart-shore', kind: 'heart', x: 35, z: -139 },
  // On the high plinth, on a pillar and on the wall of the sorting house.
  { id: 'bell-1', kind: 'bell', x: 120, z: 94, y: 20.54 }, { id: 'bell-2', kind: 'bell', x: 144, z: 84, y: 22.52 }, { id: 'bell-3', kind: 'bell', x: 149, z: 93, y: 22.4 },
  { id: 'door-hall', kind: 'door', x: 132, z: 99, ry: 0 }, { id: 'gate-north', kind: 'gate', x: 62, z: 181, ry: 0 },
  { id: 'vent-0', kind: 'vent', x: -92, z: -128 }, { id: 'vent-1', kind: 'vent', x: -8, z: 14 }, { id: 'vent-2', kind: 'vent', x: 98, z: 66 }, { id: 'vent-3', kind: 'vent', x: -96, z: 26 }, { id: 'vent-4', kind: 'vent', x: 150, z: -122 }, { id: 'vent-5', kind: 'vent', x: -8, z: 128 },
  // Letters that got away: folded birds which fly up when somebody comes near, and settle a little further on.
  { id: 'stray-1', kind: 'stray', x: -104, z: -128 }, { id: 'stray-2', kind: 'stray', x: -92, z: 44 }, { id: 'stray-3', kind: 'stray', x: -62, z: 58 }, { id: 'stray-4', kind: 'stray', x: -20, z: 148 },
  { id: 'stray-5', kind: 'stray', x: 142, z: -26 }, { id: 'stray-6', kind: 'stray', x: 84, z: 124 }, { id: 'stray-7', kind: 'stray', x: 60, z: -92 }, { id: 'stray-8', kind: 'stray', x: -158, z: -92 },
  { id: 'stray-9', kind: 'stray', x: -156, z: 92 }, { id: 'stray-10', kind: 'stray', x: -40, z: -128 }, { id: 'stray-11', kind: 'stray', x: 22, z: 16 }, { id: 'stray-12', kind: 'stray', x: 134, z: 40 },
];


/** Where the brambles live. A camp with a heart comes back until the heart is broken; the others after a rest at a letterbox. */
const NESTS: Nest[] = [
  { id: 'heart-wood', x: -112, z: 112, foes: [['thornling', -5, 3], ['thornling', 5, 4], ['thornling', 1, -6], ['stump', 0, 5]] },
  { id: 'heart-hill', x: 66, z: -8, foes: [['thornling', -4, -4], ['thornling', 5, -3], ['thornling', -3, 5]] },
  { id: 'heart-shore', x: 34, z: -138, foes: [['thornling', -5, 1], ['thornling', 5, 2], ['stump', 0, -5]] },
  { id: 'way-0', x: -99, z: -108, foes: [['thornling', 0, 0]] }, { id: 'way-1', x: -78, z: -80, foes: [['thornling', 0, 0], ['thornling', 4, 3]] }, { id: 'way-2', x: -100, z: -20, foes: [['thornling', 2, 0], ['thornling', -3, 2]] }, { id: 'way-3', x: 98, z: 62, foes: [['thornling', 0, 0], ['thornling', 4, 3]] },
  { id: 'court', x: 132, z: 86, foes: [['thornling', -5, 2], ['thornling', 6, -3]] }, { id: 'hall', x: 132, z: 95, foes: [['stump', 0, 0]] }, { id: 'north', x: 62, z: 146, foes: [['stump', 0, 0], ['thornling', 5, 2], ['thornling', -5, 2]] },
  { id: 'crag', x: 168, z: 60, foes: [['thornling', 0, 0], ['thornling', 4, -3]] }, { id: 'west', x: -152, z: -40, foes: [['thornling', 0, 0], ['thornling', 3, 3]] }, { id: 'stones', x: -50, z: 74, foes: [['stump', 0, 0]] },
];


function nature(g: Ground, put: Put, free: (x: number, z: number, room: number) => boolean): void {
  const step = 5.2, n = Math.floor((2 * EDGE - 8) / step);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const r = (k: number): number => hash(i, j, 100 + k), x = -EDGE + 4 + (i + 0.15 + r(0) * 0.7) * step, z = -EDGE + 4 + (j + 0.15 + r(1) * 0.7) * step, y = g.at(x, z), s = g.slope(x, z, 1.2), steep = Math.hypot(s.x, s.z), w = woods(x, z), ry = r(2) * 360, p = r(3);
    if (z > 176 && Math.abs(x - 62) > 13 && y > 30) { if (p < 0.5) put('snag', x, z, ry, 1.1 + r(4) * 0.9, -0.3); continue; }
    if (y < 0.1) { if (y > -0.9 && noise(x, z, 18, 40) > 0.45 && p < 0.75) put('reed', x, z, ry, 0.8 + r(4) * 0.5); continue; }
    if (steep > 0.95) { if (p < 0.05 && steep < 1.6) put('rock-b', x, z, ry, 0.8 + r(4) * 0.7, -0.2); continue; }
    // Nothing high stands before the post office: the whole land lies open from its door.
    const vx = x + 131, vz = z + 127, open = Math.hypot(vx, vz) < 62 && Math.abs(Math.atan2(vx, vz) / T - 66) < 58;
    if (!open && y > 1.6 && p < 0.026 + 0.72 * w + 0.05 * soft(0.62, 0.8, noise(x, z, 30, 41)) && free(x, z, 2.6)) {
      const high = soft(12, 26, y) + (noise(x, z, 40, 42) - 0.5), k = r(5);
      put(high > 0.45 ? (k < 0.86 ? 'pine' : 'birch') : k < 0.62 ? 'oak' : k < 0.85 ? 'birch' : 'pine', x, z, ry, 0.8 + r(4) * 0.5, -0.1);
      continue;
    }
    const q = r(6);
    if (q < 0.022 && free(x, z, 2.2)) put(q < 0.005 ? 'rock-c' : q < 0.012 ? 'rock-a' : 'rock-b', x, z, ry, 0.75 + r(4) * 0.6, -0.15);
    else if (y > 1.6 && q < 0.07 + 0.3 * w && free(x, z, 1.4)) put(w > 0.4 && r(7) < 0.7 ? 'fern' : 'bush', x, z, ry, 0.75 + r(4) * 0.5);
  }
  for (const f of FIELDS) {
    const c = Math.cos(f.ry * T), s = Math.sin(f.ry * T), gap = f.crop === 'wheat' ? 1.5 : 1.35;
    for (let v = -f.d / 2 + 0.8; v < f.d / 2 - 0.5; v += gap) for (let u = -f.w / 2 + 0.8; u < f.w / 2 - 0.5; u += gap) { const x = f.x + u * c + v * s, z = f.z + v * c - u * s; put(f.crop, x, z, f.ry + (f.crop === 'wheat' ? 0 : hash(u * 9, v * 9) * 360), 0.9 + hash(u * 10, v * 10, 3) * 0.25); }
  }
}

export const first: Region = {
  id: 1, rules, flock: [-84, -84], pads: PADS, roads: ROADS, fields: FIELDS, wild, kind, woods, lush, blooms, built: BUILT, spots: SPOTS, nests: NESTS, nature, own: /^(pier|bridge)$/,
  start: { x: -129.5, y: 23, z: -128, yaw: 65 }, exits: [{ x: 62, z: 193, r: 6, to: 2, at: { x: 0, y: 20, z: -180, yaw: 0 } }],
  briars: { 'heart-wood': [-118, 132, 30], 'heart-hill': [80, -23, 120], 'heart-shore': [20, -155, 75] },
};
