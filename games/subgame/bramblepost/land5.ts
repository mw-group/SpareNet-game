// Bramblepost, the last land: the Heart of the Brambles. From the pass the road leads through a wood of paper trees, single
// letters lying on it; a deep cleft cuts the land in two; behind it, under the oldest bramble, stands the Great Sorting Hall.
// The way on is the way to the hall, and there is no way out behind it. Three roots hold its gate, and each has its heart:
// one in the forecourt, one in the yard in the west, one in the hollow in the east. What happens in the hall stands in heart.ts.

import { rules } from './heart';
import { EDGE, hash, mix, noise, roadAt, soft, type Ground, type Kind, type Pad, type Road } from './land';
import { from, type Nest, type Piece, type Put, type Region, type Spot } from './things';

/** The hall: its middle line x 0, from the gate at z 60 to the wall at z 116; height of its floor; the round place where the last fight is. */
export const HALL = { z0: 60, z1: 116, half: 15.25, y: 26.48 }, RING = { x: 0, z: 98, r: 12 };
/** The desk of the one who sorts. */
export const DESK = { x: -7.6, z: 76 };
/** The oldest bramble. */
export const OLDEST = { x: 4, z: 150, y: 27 };

const PADS: Record<string, Pad> = {
  entry: { x: -30, z: -178, r: 8, soft: 12, y: 20 },
  grove: { x: 4, z: -94, r: 13, soft: 12, y: 22.5 },
  brink: { x: 2, z: -42, r: 7, soft: 8, y: 25 },
  far: { x: 0, z: 9, r: 8, soft: 8, y: 23 },
  court: { x: 0, z: 40, r: 20, soft: 12, y: 26 },
  hall: { x: 0, z: 88, r: 38, soft: 9, y: 26 },
  oldest: { x: OLDEST.x, z: OLDEST.z, r: 14, soft: 18, y: OLDEST.y },
  yard: { x: -108, z: 44, r: 16, soft: 14, y: 27 },
  crest: { x: 118, z: -92, r: 11, soft: 10, y: 37 },
  hollow: { x: 112, z: 78, r: 12, soft: 14, y: 21 },
};
/** Middle of the cleft that cuts the land in two. */
export const cleft = (x: number): number => -16 + 9 * Math.sin(x / 46) + 4 * Math.sin(x / 17 + 1);
const ROADS: Road[] = [
  { wide: 1.9, points: [[-30, -199, 20], [-30, -178, 20], [-24, -152], [6, -124], [4, -94, 22.5], [16, -68], [2, -42, 25]] },
  { wide: 1.9, points: [[0, 9, 23], [0, 26, 25], [0, 40, 26], [0, 55, 26]] },
  { wide: 1.6, points: [[16, -68], [58, -80], [92, -98, 32], [118, -92, 37]] },
  { wide: 1.6, points: [[-16, 38, 26], [-54, 30], [-92, 42, 27], [-108, 44, 27]] }, { wide: 1.6, points: [[16, 38, 26], [60, 42], [88, 66], [112, 78, 21]] },
  // Whoever has fallen into the cleft walks out of it in the east.
  { wide: 1.8, points: [[70, cleft(70), 4.6], [96, cleft(96) + 1, 6], [124, 14, 12], [112, 34, 18], [84, 40, 21]] },
];

function wild(x: number, z: number): number {
  const w = (noise(x, z, 44, 401) - 0.5) * 22, x1 = x + w, z1 = z + (noise(x, z, 44, 402) - 0.5) * 22;
  let h = 21 + soft(-170, 40, z1) * 5 + (noise(x1, z1, 68, 403) - 0.5) * 13 + (noise(x, z, 24, 404) - 0.5) * 4 + (noise(x, z, 10, 405) - 0.5) * 0.9;
  // Steps of rock, as if paper lay in layers.
  h += soft(0.6, 0.65, noise(x1, z1 * 1.6, 46, 406)) * 4.2 + soft(0.7, 0.74, noise(x1, z1 * 1.6, 46, 406)) * 3.4;
  h = mix(h, 4.4 + (noise(x, z, 15, 407) - 0.5) * 2.6, soft(17, 11.5, Math.abs(z - cleft(x)) + (noise(x, z, 9, 408) - 0.5) * 3));
  // Walls all round; the only way in is the road from the pass.
  h += (soft(170, 190, Math.abs(x) + (noise(x, z, 22, 409) - 0.5) * 12) + soft(172, 190, z + (noise(x, z, 22, 410) - 0.5) * 12)) * 32;
  return h + soft(-174, -190, z + (noise(x, z, 22, 411) - 0.5) * 10) * soft(10, 21, Math.abs(x + 30)) * 28;
}
function woods(x: number, z: number): number {
  let k = 0;
  for (const [cx, cz, r] of [[4, -104, 50], [-66, -120, 44], [84, -138, 38], [-128, -70, 38], [150, -30, 28], [-70, 78, 34], [70, 100, 26], [-136, 118, 40], [128, 128, 36]]) k = Math.max(k, soft(r, r * 0.45, Math.hypot(x - cx, z - cz) + (noise(x, z, 20, 430) - 0.5) * 26));
  return k * soft(9, 14, Math.abs(z - cleft(x)));
}
/** Dry grass in patches; loose letters, thicker and thicker towards the hall and thickest on the road. */
const lush = (x: number, z: number): number => soft(0.46, 0.62, noise(x, z, 26, 440));
const blooms = (x: number, z: number): number => soft(5, 0, roadAt(x, z)) * soft(-170, 40, z) * 0.95 + soft(0.62, 0.72, noise(x, z, 13, 441)) * soft(-120, 60, z) * 0.7;
function kind(x: number, z: number, y: number, steep: number): Kind {
  if (z > 176 && y > 32) return 'thorn';
  if (Math.hypot(x - OLDEST.x, z - OLDEST.z) < 25 + noise(x, z, 9, 420) * 8 && z > 121) return 'thorn';
  if (steep > 1) return 'rock';
  if (Math.abs(x) < 16 && z > 57 && z < 118) return 'stone';
  if (roadAt(x, z) < 0.2 + (noise(x, z, 3, 421) - 0.5)) return 'path';
  if (y < 9) return 'sand';
  if (woods(x, z) > 0.35) return 'wood';
  return noise(x, z, 38, 422) > 0.56 ? 'dry' : 'grass';
}

const F = HALL.y, hall = (model: string, x: number, z: number, ry: number, y = F, size = 1): Piece => ({ model, x, y, z, ry, size });
const nine = [0, 1, 2, 3, 4, 5, 6, 7, 8];
const BUILT: Piece[] = [
  // At the rim of a place the ground falls away: these stand on it by themselves, not at the height of the place.
  { model: 'm5-root-a', x: -30, y: 18.75, z: -166, ry: 0, size: 1 }, { model: 'm5-root-b', x: -39, y: 19.77, z: -173.5, ry: 30, size: 1 }, { model: 'm5-root-b', x: -22, y: 19.6, z: -172, ry: 200, size: 0.8 },
  { model: 'm5-root-a', x: 10, y: 22.4, z: -77.5, ry: 335, size: 1 }, { model: 'm5-root-a', x: -10, y: 16.32, z: -139, ry: 48, size: 0.9 },
  // The first letter lies alone, then three, then there is no counting them.
  ...([[-29, -166, 1], [-25, -151, 1], [-15, -145, 1], [-6, -134, 1.1], [7, -121, 1.2]] as const).map(([x, z, s], i): Piece => ({ model: 'm5-loose', x, y: 0, z, ry: i * 77, size: s })),
  ...([[9, -82], [17, -69.5], [9, -53], [-3, -45]] as const).map(([x, z], i): Piece => ({ model: 'm5-heap-a', x, y: 0, z, ry: i * 60, size: 0.9 + i * 0.12 })),
  ...from(PADS, 'grove', [['m5-wall-low', -11, 6, 70], ['m5-pillar', -8, 10, 0], ['m5-pillar', 10, 8, 0, 0.7], ['m5-trolley', 7, 3, 40], ['m5-heap-a', 5.4, 4.4, 0]]),
  ...from(PADS, 'brink', [['m5-pillar', -6, 3, 0, 0.8], ['m5-pillar', 6, 3, 0], ['m5-wall-low', 11, -1, 20]]),
  ...from(PADS, 'far', [['m5-pillar', -5.5, -3, 0], ['m5-pillar', 5.5, -3, 0, 0.7]]),
  // The forecourt.
  ...from(PADS, 'court', [['m5-arch', 0, -15, 0], ['m5-wall-long', -6.6, -15.4, 0], ['m5-wall-end', -12, -14, 340], ['m5-wall-low', 6.4, -15.4, 0], ['m5-wall-long', 12.6, -13, 330], ['m5-pillar', -10, 0, 0], ['m5-pillar', 10, 0, 0], ['m5-pillar', -10, 9, 0, 0.75], ['m5-pillar', 10, 9, 0],
    ['m5-heap-b', -14, 8, 0], ['m5-heap-a', 13.4, 4, 40], ['m5-heap-b', 15, 13, 80, 0.8], ['m5-trolley', -13, -4, 70], ['m5-root-b', 17, -3, 100, 1.1], ['m5-root-b', -17.6, 3, 280]]),
  // The hall itself: the front, floors, walls, two of them broken by the bramble.
  hall('m5-front', 0, HALL.z0, 180, 26), hall('m5-wall-high', -12.2, 60.6, 0, 26), hall('m5-wall-high', 12.2, 60.6, 0, 26),
  ...nine.flatMap((j) => [-12, -6, 0, 6, 12].map((x) => hall('m5-floor', x, 65 + j * 6, 0))),
  ...nine.flatMap((j) => [-1, 1].map((s) => hall((j * 2 + s + 1) % 7 === 4 ? 'm5-wall-long' : 'm5-wall-high', s * HALL.half, 65 + j * 6, s * -90, 26))),
  hall('m5-wall-high', -12, HALL.z1 + 0.6, 180, 26), hall('m5-wall-long', -6, HALL.z1 + 0.6, 180, 26), hall('m5-root-c', 0, HALL.z1 + 0.6, 0, 26), hall('m5-wall-long', 6, HALL.z1 + 0.6, 180, 26), hall('m5-wall-high', 12, HALL.z1 + 0.6, 180, 26),
  // Shelves along both sides; the third row is by far the longest.
  ...[68.4, 73, 81.6].map((z) => hall('m5-shelf', -14, z, 90)), ...[88, 92.3, 96.6, 100.9, 105.2].map((z) => hall('m5-shelf', -14, z, 90)), hall('m5-shelf', -10.6, 111, 40),
  hall('m5-shelf-low', 9.6, 64.2, 0), hall('m5-shelf-low', 14, 70.6, 270), ...[75.2, 90, 94.3, 98.6, 102.9, 107.2].map((z) => hall('m5-shelf', 14, z, 270)), hall('m5-chute', 13, 82.4, 270), hall('m5-heap-b', 10.4, 82.2, 0, F, 0.8), hall('m5-heap-a', 12, 79.6, 50),
  hall('m5-gallery', -14.7, 75, 90, F + 0.96), hall('m5-gallery', -14.7, 69, 90, F + 0.96), hall('m5-desk', DESK.x, DESK.z, 270), hall('m5-heap-b', -10.6, 71.6, 20, F, 0.7), hall('m5-heap-a', -5.4, 72, 90), hall('m5-heap-a', -11.4, 80, 30), hall('m5-trolley', -4.4, 79.4, 20), hall('m5-trolley', 6.4, 69.4, 100),
  hall('m5-pillar', -9, 85, 0), hall('m5-pillar', 9, 85, 0), hall('m5-heap-b', 11.6, 111.6, 0, F, 1.1), hall('m5-heap-a', -13, 113.8, 0, F, 1.2),
  { model: 'm5-oldest', x: OLDEST.x, y: OLDEST.y - 1, z: OLDEST.z, ry: 180, size: 1 },
  // An outer yard in the west, a watch on the crest, a paper mill's rest in the hollow.
  ...from(PADS, 'yard', [['m5-arch', 13, -1, 90], ['m5-wall-long', 13, 5, 90], ['m5-wall-high', 0, 14, 180], ['m5-wall-long', 6, 14, 180], ['m5-wall-end', -6, 13.4, 170], ['m5-wall-high', -14, 3, 90], ['m5-wall-low', -13.6, -4, 80], ['m5-shelf', 0, 12.6, 180], ['m5-shelf-low', 5, 12.6, 180], ['m5-desk', -9, 6, 90], ['m5-heap-b', -9, -7, 0], ['m5-trolley', 6, -7, 30], ['m5-pillar', 5, 3, 0, 0.8]]),
  ...from(PADS, 'crest', [['m5-pillar', -5, -5, 0], ['m5-pillar', 5, -5, 0, 0.8], ['m5-pillar', 5, 5, 0], ['m5-wall-low', -6, 5, 120], ['m5-heap-a', 3, 0, 0]]),
  ...from(PADS, 'hollow', [['m5-root-a', 0, -9, 60], ['m5-root-b', 8, 6, 0, 1.2], ['m5-root-b', -8, 6, 120], ['m5-heap-b', 2, 8, 0, 1.2], ['m5-wall-end', -9, -2, 70]]),
];

const SPOTS: Spot[] = [
  { id: 'box5-edge', kind: 'letterbox', x: -35, z: -165, ry: 110 }, { id: 'box5-grove', kind: 'letterbox', x: -3, z: -89, ry: 140 }, { id: 'box5-front', kind: 'letterbox', x: -6.4, z: 30, ry: 60 }, { id: 'box5-hall', kind: 'letterbox', x: 4.6, z: 64.4, y: F, ry: 0 },
  { id: 'heart-front', kind: 'heart', x: 0, z: 45 }, { id: 'heart-yard', kind: 'heart', x: -109, z: 47 }, { id: 'heart-hollow', kind: 'heart', x: 114, z: 79 },
  { id: 'jorun', kind: 'person', x: DESK.x - 1.9, z: DESK.z + 2.6, y: F, ry: 110 }, { id: 'odila', kind: 'person', model: 'odila', x: DESK.x + 2.4, z: DESK.z - 2.6, y: F, ry: 330 },
  { id: 'middle', kind: 'middle', x: RING.x, z: RING.z, y: F }, { id: 'answers', kind: 'answers', x: 9.6, z: 65.3, y: F },
  { id: 'chest5-top', kind: 'chest', x: 0.9, z: 60.4, y: 39.32, ry: 180, what: 'ribbon' }, { id: 'chest5-yard', kind: 'chest', x: -112, z: 52, ry: 160, what: 'stamps' }, { id: 'chest5-crest', kind: 'chest', x: 121, z: -88, ry: 230, what: 'stamps' }, { id: 'chest5-hollow', kind: 'chest', x: 113, z: 84, ry: 190, what: 'ribbon' },
  { id: 'chest5-cleft', kind: 'chest', x: -96, z: cleft(-96), ry: 90, what: 'stamps' }, { id: 'chest5-hall', kind: 'chest', x: -13.6, z: 76.8, y: F + 4.36, ry: 180, what: 'stamps' },
  { id: 'read5-sapling', kind: 'read', x: -19, z: -150.6, ry: 200, what: 'look', model: 'm5-sapling' }, { id: 'read5-gate', kind: 'read', x: 5.2, z: 54.2, ry: 180, model: 'note' }, { id: 'read5-shelves', kind: 'read', x: 12.6, z: 74, y: F, what: 'look' }, { id: 'read5-bed', kind: 'read', x: -12.6, z: 112.6, y: F, what: 'look' },
  { id: 'read5-calendar', kind: 'read', x: DESK.x - 4.8, z: DESK.z + 1.7, y: F, what: 'look' }, { id: 'read5-glove', kind: 'read', x: -12.9, z: 82.4, y: F, what: 'look' }, { id: 'read5-stamp', kind: 'read', x: -12.9, z: 88.8, y: F, what: 'look' }, { id: 'read5-chute', kind: 'read', x: 10.6, z: 80.2, y: F, what: 'look' },
  // Up out of the cleft, right where the road breaks off, and in two more places.
  { id: 'vent5-0', kind: 'vent', x: 2, z: cleft(2), y: 8 }, { id: 'vent5-1', kind: 'vent', x: -48, z: cleft(-48), y: 6 }, { id: 'vent5-2', kind: 'vent', x: 44, z: cleft(44), y: 6 }, { id: 'vent5-3', kind: 'vent', x: 104, z: -78 }, { id: 'vent5-4', kind: 'vent', x: -16, z: 52 },
  { id: 'stray5-1', kind: 'stray', x: 26, z: -152 }, { id: 'stray5-2', kind: 'stray', x: -72, z: -104 }, { id: 'stray5-3', kind: 'stray', x: 74, z: -56 }, { id: 'stray5-4', kind: 'stray', x: -124, z: -40 },
  { id: 'stray5-5', kind: 'stray', x: 34, z: cleft(34) }, { id: 'stray5-6', kind: 'stray', x: -58, z: 48 }, { id: 'stray5-7', kind: 'stray', x: 96, z: 92 }, { id: 'stray5-8', kind: 'stray', x: 0, z: 113.4, y: F },
];

/** All kinds that were on the way, two or three together. */
const NESTS: Nest[] = [
  { id: 'way5-0', x: -14, z: -134, foes: [['thornling', 0, 0], ['owl', 4, 4]] }, { id: 'way5-1', x: 18, z: -92, foes: [['crab', 0, 0], ['thornling', -3, 4]] }, { id: 'way5-2', x: 14, z: -60, foes: [['boar', 0, 0], ['gull', 5, 3]] },
  { id: 'way5-3', x: 0, z: 17, foes: [['thornling', -3, 0], ['thornling', 3, 2]] }, { id: 'heart-front', x: 0, z: 44, foes: [['stump', -7, -3], ['lantern', 7, 2], ['pincer', 6, -8], ['owl', -6, 6]] },
  { id: 'cleft-1', x: 30, z: cleft(30), foes: [['pincer', 0, 0], ['lantern', 4, 0]] }, { id: 'cleft-2', x: -84, z: cleft(-84), foes: [['boar', 0, 0], ['lantern', -8, 2]] },
  { id: 'heart-yard', x: -106, z: 42, foes: [['stump', -3, 4], ['gull', 5, -4], ['gull', 0, -8]] }, { id: 'crest', x: 116, z: -94, foes: [['owl', 0, 0], ['owl', 4, 5]] }, { id: 'heart-hollow', x: 111, z: 77, foes: [['crab', 0, 0], ['boar', -5, 6], ['thornling', 5, -3]] },
];

function nature(g: Ground, put: Put, free: (x: number, z: number, room: number) => boolean): void {
  const step = 5.4, n = Math.floor((2 * EDGE - 8) / step);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const r = (k: number): number => hash(i, j, 900 + k), x = -EDGE + 4 + (i + 0.15 + r(0) * 0.7) * step, z = -EDGE + 4 + (j + 0.15 + r(1) * 0.7) * step, y = g.at(x, z), s = g.slope(x, z, 1.2), steep = Math.hypot(s.x, s.z), w = woods(x, z), ry = r(2) * 360, p = r(3), q = r(6), old = Math.hypot(x - OLDEST.x, z - OLDEST.z);
    if ((z > 178 && y > 34) || (old > 13 && old < 30 && z > 122)) { if (p < 0.5) put(r(5) < 0.3 ? 'm5-root-b' : 'snag', x, z, ry, 1.1 + r(4) * 0.9, -0.3); continue; }
    if (steep > 0.9 || (Math.abs(x) < 19 && z > 54 && z < 120)) continue;
    if (y > 12 && p < 0.01 + 0.55 * w && free(x, z, 2.6)) { put('m5-tree', x, z, ry, 0.85 + r(4) * 0.5, -0.1); continue; }
    if (q < 0.012 && free(x, z, 2.6)) put(q < 0.006 ? 'm5-root-b' : 'rock-a', x, z, ry, 0.7 + r(4) * 0.5, -0.2 - steep * 0.6);
    else if (z > -70 && q < 0.012 + 0.02 * soft(-70, 80, z) && free(x, z, 2)) put('m5-heap-a', x, z, ry, 0.7 + r(4) * 0.5, -0.5 * steep);
    else if (w > 0.3 && q > 0.95 && free(x, z, 1.4)) put('m5-sapling', x, z, ry, 0.8 + r(4) * 0.5);
  }
}

export const fifth: Region = {
  id: 5, rules, cast: [1.05, 0.95, 0.93], flock: [0, 88], pads: PADS, roads: ROADS, fields: [], wild, kind, woods, lush, blooms, built: BUILT, spots: SPOTS, nests: NESTS, nature,
  start: { x: -30, y: 20, z: -180, yaw: 0 }, exits: [{ x: -30, z: -193, r: 6, to: 4, at: { x: -30, y: 22, z: 180, yaw: 180 } }],
  briars: { 'heart-front': [0, 56.4, 0], 'heart-yard': [-121, 46, 90], 'heart-hollow': [124, 84, 80] },
};
