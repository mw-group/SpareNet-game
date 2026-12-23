// Bramblepost, the second land: Slatemoor. Violet heather and blue slate; a flooded quarry in the west with terraces down to
// the mouth of the mine, a bog full of fog in the middle, the winding tower above it, a crag of standing slates in the east,
// and in the north a gorge that only the kite can cross.

import { hash, mix, noise, roadAt, soft, EDGE, type Ground, type Kind, type Pad, type Road } from './land';
import { from, type Nest, type Piece, type Put, type Region, type Spot } from './things';

const PADS: Record<string, Pad> = {
  entry: { x: 0, z: -178, r: 8, soft: 12, y: 20 },
  moor: { x: -26, z: -112, r: 24, soft: 22, y: 17 },
  orlo: { x: 36, z: -86, r: 8, soft: 12, y: 11 },
  winder: { x: 52, z: 84, r: 17, soft: 24, y: 29 },
  pump: { x: -92, z: 94, r: 20, soft: 13, y: 28 },
  goats: { x: -26, z: 16, r: 9, soft: 10, y: 27 },
  peat: { x: 132, z: -64, r: 11, soft: 14, y: 8 },
  slates: { x: 138, z: 64, r: 15, soft: 4, y: 46 },
  brink: { x: 10, z: 136, r: 9, soft: 10, y: 36 },
  gate: { x: 10, z: 186, r: 9, soft: 5, y: 44 },
  campBog: { x: 102, z: -26, r: 9, soft: 9, y: 2.8 },
  campQuarry: { x: -150, z: 2, r: 6, soft: 3, y: 18 },
};
/** The quarry: a point at a distance and an angle from its middle. */
export const PIT = { x: -100, z: 6 };
const round = (r: number, a: number, y: number): [number, number, number] => [PIT.x + r * Math.cos((a * Math.PI) / 180), PIT.z + r * Math.sin((a * Math.PI) / 180), y];
const ROADS: Road[] = [
  { wide: 1.9, points: [[0, -199, 20], [0, -178, 20], [-6, -150], [-26, -112]] },
  { wide: 1.8, points: [[-26, -112], [6, -100], [36, -86]] },
  // The causeway through the bog, from lamp to lamp.
  { wide: 1.5, points: [[36, -86], [44, -62], [60, -42], [43, -18], [62, 0], [85, 16], [66, 40], [56, 62], [52, 84]] },
  { wide: 1.3, points: [[62, 0], [82, -14], [102, -26]] },
  { wide: 1.7, points: [[52, 84], [38, 110], [10, 136]] },
  { wide: 1.8, points: [[-26, -112], [-34, -70], [-28, -30], [-26, 16]] },
  { wide: 1.6, points: [[-26, 16], [2, 50], [30, 74], [52, 84]] },
  { wide: 1.6, points: [[-26, 16], [-32, 56], [-58, 84], [-92, 94]] },
  { wide: 1.6, points: [[36, -86], [82, -90], [132, -64]] },
  // Up to the standing slates, once round the crag.
  { wide: 1.7, points: [[132, -64], [146, -24], [116, 16, 24], [106, 48, 30], [116, 88, 35], [138, 96, 38], [162, 86, 41], [169, 64, 44], [152, 58, 46]] },
  // Down into the quarry, along its terraces.
  { wide: 2.1, points: [[-26, 16], round(61, 8, 26.5), round(53, 30, 22), round(50, 60, 18), round(50, 120, 18), round(48, 160, 17), round(43, 190, 13), round(36, 215, 9), round(35, 280, 9), round(31, 320, 5), round(25, 350, 0), round(18, 380, -5), round(10, 400, -6.8)] },
];
const BOG = { x: 66, z: -12, r: 60 };

/** The middle line of the gorge, and the islands on its floor. */
const gorge = (x: number): number => 161 + (noise(x, 3, 60, 111) - 0.5) * 12, ISLES = [-120, -56, 10, 76, 136];
function wild(x: number, z: number): number {
  const w = (noise(x, z, 46, 101) - 0.5) * 24, x1 = x + w, z1 = z + (noise(x, z, 46, 102) - 0.5) * 24;
  let h = 15 + (noise(x1, z1, 88, 103) - 0.5) * 17 + (noise(x, z, 33, 104) - 0.5) * 6 + (noise(x, z, 13, 105) - 0.5) * 1.4;
  h += soft(10, 150, z) * 15 + soft(70, 190, x) * 6;
  // Slate breaks through in long low steps.
  h += soft(0.6, 0.66, noise(x1, z1 * 2.2, 52, 106)) * 4.2;
  // The bog lies low and level, with pools in it.
  h = mix(h, 1 + (noise(x, z, 9, 107) - 0.5) * 3.2, soft(BOG.r + 8, BOG.r - 9, Math.hypot(x1 - BOG.x, z1 - BOG.z)));
  // The quarry: a rim, two terraces, a floor under water.
  const q = Math.hypot(x - PIT.x, z - PIT.z) + (noise(x, z, 12, 108) - 0.5) * 3;
  h = mix(h, 26 + (noise(x, z, 20, 109) - 0.5) * 2, soft(80, 64, q)); h = mix(h, 18, soft(60, 57, q)); h = mix(h, 9, soft(44, 41, q)); h = mix(h, -7, soft(30.5, 26.5, q));
  // The crag of the standing slates.
  const c = Math.hypot(x1 - 138, z1 - 64) + (noise(x, z, 8, 110) - 0.5) * 3;
  h = Math.max(h, mix(h, 35, soft(38, 33, c)), mix(h, 46, soft(23, 19, c)));
  // The gorge right across the north, and the high ground behind it.
  const g = Math.abs(z - gorge(x));
  h = mix(h, 36, soft(138, 148, z)); h = mix(h, 44 + (noise(x, z, 24, 112) - 0.5) * 4, soft(168, 174, z)); h = mix(h, -11, soft(17, 11.5, g));
  // Islands on its floor, each with a wind that carries up again whoever fell.
  for (const i of ISLES) h = Math.max(h, mix(-11, 1.6, soft(7.5, 5, Math.hypot(x - i, z - gorge(i)))));
  // Walls of slate all round, open only where the road comes in.
  h += (soft(174, 190, x + (noise(x, z, 22, 113) - 0.5) * 12) + soft(-174, -190, x + (noise(x, z, 22, 114) - 0.5) * 12)) * 30 * soft(17, 24, g);
  h += soft(-174, -190, z + (noise(x, z, 22, 115) - 0.5) * 12) * soft(9, 20, Math.abs(x)) * 28;
  return h;
}

function woods(x: number, z: number): number {
  let k = 0;
  for (const [cx, cz, r] of [[-96, -120, 40], [-150, -86, 44], [96, -140, 38], [-10, 92, 26], [-150, 140, 36], [92, 118, 26], [24, 30, 18]]) k = Math.max(k, soft(r, r * 0.5, Math.hypot(x - cx, z - cz) + (noise(x, z, 22, 130) - 0.5) * 24));
  return k;
}
/** Heather in broad patches, cotton grass in groups between them. */
const lush = (x: number, z: number): number => soft(0.46, 0.6, noise(x, z, 30, 160)), blooms = (x: number, z: number): number => soft(0.64, 0.72, noise(x, z, 15, 161)) + 0.8 * soft(BOG.r + 12, BOG.r - 6, Math.hypot(x - BOG.x, z - BOG.z)) * soft(0.45, 0.62, noise(x, z, 12, 162));
function kind(x: number, z: number, y: number, steep: number): Kind {
  if (z > 178 && Math.abs(x - 10) > 11 && y > 40) return 'thorn';
  if (steep > 1.1) return 'rock';
  if (roadAt(x, z) < 0.25 + (noise(x, z, 3, 122) - 0.5)) return 'path';
  if (Math.hypot(x - PIT.x, z - PIT.z) < 60) return 'slate';
  if (Math.hypot(x - BOG.x, z - BOG.z) < BOG.r && y < 0.7 + noise(x, z, 7, 120)) return 'peat';
  if (y < 0.5) return 'peat';
  if (Math.hypot(x - PADS.pump.x, z - PADS.pump.z) < 17 + noise(x, z, 6, 121) * 5) return 'stone';
  if (woods(x, z) > 0.5) return 'wood';
  return lush(x, z) > 0.5 ? 'heath' : noise(x, z, 40, 123) > 0.55 ? 'dry' : 'grass';
}

const rail = (n: number, x: number, y: number, z: number): Piece[] => Array.from({ length: n }, (_, i) => ({ model: 'm2-rail', x: x + i * 6, y, z, ry: 90, size: 1 }));
const BUILT: Piece[] = [
  ...from(PADS, 'entry', [['m2-gatepost', 0, 9, 0], ['m2-slab-a', -8, 5, 20], ['m2-slab-b', 7.5, 8, 200], ['m2-slab-b', -10, -2, 80]]),
  ...from(PADS, 'moor', [
    ['m2-house-b', -13, 13, 145], ['m2-house-a', 5, 18, 190], ['m2-house-a', -19, -6, 75], ['m2-house-b', 17, 7, 240], ['m2-crane', 11, -13, 30], ['m2-saw', 7, -16.5, 100], ['m2-heap', 19, -14, 0], ['m2-heap', 24, -9, 60, 0.8],
    ['m2-peat', -3, 16, 0], ['m2-peat', -1.2, 17, 40], ['m2-peat', -21, 2, 10], ['m2-lamp', -4, 5, 0], ['m2-lamp', 8, -4, 120], ['m2-lamp', -10, -12, 30], ['m2-tub-full', 13, -9, 70]]),
  ...from(PADS, 'orlo', [['m2-house-a', -5, -4, 40], ['m2-peat', 0.8, -5.6, 0], ['m2-lamp', -7, 3.4, 0]]),
  ...from(PADS, 'winder', [['m2-winder', 0, 0, 180], ['m2-heap', -14, 7, 0], ['m2-heap', -11.5, 12, 90, 0.8], ['m2-tub-full', 6, -10, 90], ['m2-tub', 9.6, -10, 90], ['m2-slab-b', 13, 9, 40], ['m2-peat', -9, -8, 0], ['m2-lamp', -7, -9.5, 0]]),
  ...rail(4, 40, 29, 74),
  ...from(PADS, 'goats', [['m2-house-a', 4, 5, 215], ['fence', 7, -4, 70], ['fence', 5, -7, 20], ['hay', -4, 6, 0], ['m2-gorse', 8, -9, 0], ['m2-lamp', -8, -7, 90]]),
  ...from(PADS, 'peat', [['m2-house-a', 5, 5, 215], ['m2-peat', -4, 5, 0], ['m2-peat', -5.8, 3.6, 40], ['m2-peat', -4.2, 2.4, 80], ['m2-peat', 7, -5, 0], ['m2-lamp', -1, 7.5, 180]]),
  // The pump house: an open court, three channels that run south to the quarry.
  ...from(PADS, 'pump', [
    ['m2-pump', 0, 8, 180], ['m2-wall-long', -11, 16, 0], ['m2-wall-end', -4, 16.5, 0], ['m2-wall-low', 5, 16.4, 0], ['m2-wall-long', 12, 15.6, 0], ['m2-wall-long', 17, 8, 90], ['m2-wall-low', 17.4, 1, 90], ['m2-wall-long', -17, 9, 90], ['m2-wall-end', -17.4, 2, 90],
    ['m2-pier', -9, 3, 0], ['m2-pier', 9, 3, 0], ['m2-pier', -14, -9, 0, 0.7], ['m2-pier', 14, -8, 0, 0.8], ['m2-trough', -7, -12, 0], ['m2-trough', 0, -12, 0], ['m2-trough', 7, -12, 0], ['m2-trough', -7, -18, 0], ['m2-trough', 0, -18, 0], ['m2-trough', 7, -18, 0]]),
  // Slates that stand on end, set up by nobody knows whom.
  ...from(PADS, 'slates', Array.from({ length: 7 }, (_, i): [string, number, number, number, number] => [i % 2 ? 'm2-slab-a' : 'm2-slab-c', Math.sin(i * 0.9 + 0.5) * 11.5, Math.cos(i * 0.9 + 0.5) * 11.5, i * 51 + 28, 0.75 + ((i * 3) % 5) * 0.09])),
  // The floor of the quarry, under water until the pump has run.
  { model: 'm2-mouth', x: -124.4, y: -7, z: 6, ry: 90, size: 1 }, ...rail(4, -118, -7, 6), { model: 'm2-tub-full', x: -104, y: -7, z: 6, ry: 90, size: 1 }, { model: 'm2-tub', x: -97, y: -7, z: 12, ry: 40, size: 1 }, { model: 'm2-heap', x: -96, y: -7, z: -8, ry: 0, size: 1.1 },
  { model: 'm2-crane', x: -78, y: 18, z: 52, ry: 200, size: 1.2 }, { model: 'm2-saw', x: -72, y: 18, z: 49, ry: 60, size: 1 }, { model: 'm2-crane', x: -126, y: 9, z: -19, ry: 40, size: 1.1 }, { model: 'm2-slab-b', x: -132, y: 18, z: 45, ry: 130, size: 1 }, { model: 'm2-slab-c', x: -86, y: 9, z: -28, ry: 20, size: 0.6 },
  { model: 'm2-slab-c', x: 22, y: 0, z: 128, ry: 30, size: 0.8 }, { model: 'm2-slab-a', x: -4, y: 0, z: 140, ry: 100, size: 1 }, { model: 'pier', x: 10, y: 35.2, z: 145, ry: 0, size: 1 },
  { model: 'sign', x: -31, y: 0, z: -86, ry: 90, size: 1 }, { model: 'sign', x: 40, y: 0, z: -78, ry: 0, size: 1 },
];

const SPOTS: Spot[] = [
  { id: 'box2-moor', kind: 'letterbox', x: -17, z: -106, ry: 200 }, { id: 'box2-orlo', kind: 'letterbox', x: 29, z: -82, ry: 60 }, { id: 'box2-winder', kind: 'letterbox', x: 40, z: 81, ry: 200 }, { id: 'box2-goats', kind: 'letterbox', x: -21, z: 9, ry: 240 },
  { id: 'box2-pump', kind: 'letterbox', x: -73.5, z: 84, ry: 250 }, { id: 'box2-peat', kind: 'letterbox', x: 126, z: -58, ry: 180 }, { id: 'box2-brink', kind: 'letterbox', x: 17, z: 131, ry: 230 },
  { id: 'berthe', kind: 'person', x: -23, z: -113, ry: 170 }, { id: 'orlo', kind: 'person', x: 40.5, z: -84, ry: 230 }, { id: 'nils', kind: 'person', x: -28, z: 13, ry: 200 }, { id: 'pepper', kind: 'person', x: -31, z: 17, ry: 120 }, { id: 'ebba', kind: 'person', x: 130, z: -61, ry: 230 },
  { id: 'lamp-0', kind: 'lamp', x: 39.5, z: -74, ry: 180 }, { id: 'lamp-1', kind: 'lamp', x: 62.5, z: -44, ry: 230 }, { id: 'lamp-2', kind: 'lamp', x: 40.4, z: -18, ry: 90 }, { id: 'lamp-3', kind: 'lamp', x: 60.4, z: 3, ry: 150 }, { id: 'lamp-4', kind: 'lamp', x: 87.6, z: 16.5, ry: 270 }, { id: 'lamp-5', kind: 'lamp', x: 63.4, z: 40, ry: 90 },
  { id: 'chest-winder', kind: 'chest', x: 51.6, z: 84.6, y: 46.51, ry: 180, what: 'post' }, { id: 'chest-mine', kind: 'chest', x: -119.6, z: 9.5, y: -7, ry: 90, what: 'gust' },
  { id: 'chest2-slates', kind: 'chest', x: 138, z: 71, ry: 180, what: 'ribbon' }, { id: 'chest2-pump', kind: 'chest', x: -103, z: 107, ry: 130, what: 'stamps' }, { id: 'chest2-bog', kind: 'chest', x: 106, z: -31, ry: 300, what: 'stamps' }, { id: 'chest2-quarry', kind: 'chest', x: -152, z: 8, ry: 100, what: 'stamps' }, { id: 'chest2-wood', kind: 'chest', x: -158, z: -96, ry: 60, what: 'stamps' },
  { id: 'heart-bog', kind: 'heart', x: 103, z: -26 }, { id: 'heart-quarry', kind: 'heart', x: -151, z: 1 }, { id: 'heart-slates', kind: 'heart', x: 138, z: 63 },
  { id: 'sluice-west', kind: 'sluice', x: -99, z: 85, ry: 180 }, { id: 'sluice-mid', kind: 'sluice', x: -92, z: 85, ry: 180 }, { id: 'sluice-east', kind: 'sluice', x: -85, z: 85, ry: 180 },
  { id: 'gate-gorge', kind: 'gate', x: 10, z: 192, ry: 0 },
  { id: 'vent2-0', kind: 'vent', x: -86, z: -8, y: 0 }, { id: 'vent2-1', kind: 'vent', x: 14, z: -10 }, { id: 'vent2-2', kind: 'vent', x: 72, z: 62 }, { id: 'vent2-3', kind: 'vent', x: 96, z: 76 }, { id: 'vent2-4', kind: 'vent', x: -64, z: -74 },
  ...ISLES.map((x, i): Spot => ({ id: 'vent2-g' + i, kind: 'vent', x, z: gorge(x), y: 9 })),
  // Boards and leaves to read; their words stand in words2.ts.
  { id: 'read2-village', kind: 'read', x: -31, z: -86 }, { id: 'read2-lamps', kind: 'read', x: 40, z: -78 }, { id: 'read2-winder', kind: 'read', x: 53.3, z: 85.3, y: 46.51, ry: 200, what: 'leaf', model: 'note' }, { id: 'read2-pump', kind: 'read', x: -89.4, z: 87, ry: 180, model: 'note' },
  { id: 'read2-hooks', kind: 'read', x: -120.4, z: 2.6, y: -7, ry: 90, what: 'look', model: 'note' }, { id: 'read2-glove', kind: 'read', x: -117.4, z: 12, y: -7, ry: 90, what: 'leaf', model: 'note' }, { id: 'read2-out', kind: 'read', x: 76, z: gorge(76) + 2.6, ry: 180, what: 'leaf', model: 'note' }, { id: 'read2-slates', kind: 'read', x: 133.4, z: 58, ry: 150, what: 'look', model: 'note' },
  { id: 'read2-goat', kind: 'read', x: -17, z: 15, ry: 240, what: 'leaf', model: 'note' }, { id: 'read2-sack', kind: 'read', x: 136.8, z: -66.6, ry: 200, what: 'leaf', model: 'note' }, { id: 'read2-brink', kind: 'read', x: 12.6, z: 141.6, ry: 180, model: 'note' },
  { id: 'stray2-1', kind: 'stray', x: 14, z: -142 }, { id: 'stray2-2', kind: 'stray', x: -96, z: -112 }, { id: 'stray2-3', kind: 'stray', x: 100, z: -132 }, { id: 'stray2-4', kind: 'stray', x: 160, z: -2 },
  { id: 'stray2-5', kind: 'stray', x: -146, z: 128 }, { id: 'stray2-6', kind: 'stray', x: 4, z: 78 }, { id: 'stray2-7', kind: 'stray', x: 96, z: 112 }, { id: 'stray2-8', kind: 'stray', x: -118, z: 48 },
];

const NESTS: Nest[] = [
  { id: 'way2-0', x: -8, z: -140, foes: [['thornling', 0, 0], ['thornling', 4, 2]] }, { id: 'way2-1', x: -32, z: -58, foes: [['crab', 0, 0]] }, { id: 'way2-2', x: 88, z: -92, foes: [['thornling', 0, 0], ['crab', 5, 3]] },
  { id: 'bog-1', x: 50, z: -32, foes: [['lantern', 0, 0]] }, { id: 'bog-2', x: 78, z: 10, foes: [['lantern', 0, 0], ['thornling', -4, 4]] }, { id: 'bog-3', x: 62, z: 52, foes: [['thornling', 0, 0], ['thornling', 4, 2]] },
  { id: 'heart-bog', x: 102, z: -26, foes: [['lantern', -5, 4], ['lantern', 5, 3], ['thornling', 0, -6]] }, { id: 'heart-quarry', x: -149, z: 3, foes: [['crab', 1, 9], ['thornling', 2, -8], ['thornling', 4, 4]] }, { id: 'heart-slates', x: 138, z: 64, foes: [['crab', 0, -6], ['lantern', -6, 4], ['lantern', 6, 4]] },
  { id: 'pump', x: -92, z: 90, foes: [['crab', 0, 6], ['thornling', -6, 6], ['thornling', 7, 6]] }, { id: 'mine', x: -106, z: 2, foes: [['crab', -6, 0], ['crab', 0, 8], ['lantern', 6, -6]], after: 'drained' },
  { id: 'slates-way', x: 114, z: 80, foes: [['thornling', 0, 0], ['lantern', 3, 6]] }, { id: 'brink', x: 26, z: 118, foes: [['lantern', 0, 0], ['crab', -4, 2]] }, { id: 'moss', x: -146, z: -84, foes: [['thornling', 0, 0], ['thornling', 4, 3], ['crab', -4, 4]] },
];

function nature(g: Ground, put: Put, free: (x: number, z: number, room: number) => boolean): void {
  const step = 5.4, n = Math.floor((2 * EDGE - 8) / step);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const r = (k: number): number => hash(i, j, 300 + k), x = -EDGE + 4 + (i + 0.15 + r(0) * 0.7) * step, z = -EDGE + 4 + (j + 0.15 + r(1) * 0.7) * step, y = g.at(x, z), s = g.slope(x, z, 1.2), steep = Math.hypot(s.x, s.z), w = woods(x, z), ry = r(2) * 360, p = r(3);
    if (z > 177 && Math.abs(x - 10) > 12 && y > 38) { if (p < 0.5) put('snag', x, z, ry, 1.1 + r(4) * 0.9, -0.3); continue; }
    const pit = Math.hypot(x - PIT.x, z - PIT.z);
    if (y < 0.1) { if (y > -0.9 && pit > 60 && noise(x, z, 14, 140) > 0.42 && p < 0.8) put('reed', x, z, ry, 0.8 + r(4) * 0.5); continue; }
    if (steep > 0.9) continue;
    if (y > 1.4 && pit > 64 && p < 0.012 + 0.6 * w && free(x, z, 2.6)) { put('m2-bent', x, z, ry, 0.85 + r(4) * 0.5, -0.1); continue; }
    const q = r(6);
    if (q < 0.03 && free(x, z, 2.8)) put(q < 0.005 ? 'm2-slab-c' : q < 0.013 ? 'm2-slab-a' : 'm2-slab-b', x, z, ry, 0.55 + r(4) * 0.5, -0.3);
    else if (y > 1 && pit > 62 && q < 0.075 + 0.1 * w && free(x, z, 1.4)) put('m2-gorse', x, z, ry, 0.8 + r(4) * 0.5);
    else if (y > 1 && w > 0.3 && q < 0.35 && free(x, z, 1.4)) put('fern', x, z, ry, 0.8 + r(4) * 0.4);
  }
}

export const second: Region = {
  id: 2, pads: PADS, roads: ROADS, fields: [], wild, kind, woods, lush, blooms, built: BUILT, spots: SPOTS, nests: NESTS, nature,
  start: { x: 0, y: 20, z: -180, yaw: 0 }, exits: [{ x: 0, z: -193, r: 6, to: 1, at: { x: 62, y: 27, z: 178, yaw: 180 } }],
  briars: { 'heart-bog': [112, -42, 40], 'heart-quarry': [-163, -10, 100], 'heart-slates': [138, 82, 10] },
};
/** How thick the fog of the bog would lie here if no lamp burned, 0 to 1. */
export const bogAt = (x: number, z: number): number => soft(BOG.r + 14, BOG.r - 12, Math.hypot(x - BOG.x, z - BOG.z));
