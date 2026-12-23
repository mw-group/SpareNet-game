// Bramblepost, the third land: the drowned coast. Dunes with sea pines in the south, a village on stilts, then flats that the
// sea covers and leaves again, with the leaning sea-mark, the toll house on its rock and a crag; deep water in the north, and
// behind it the cliff from which stairs climb to the high pass; a long bar of sand leads there at low water. How the tide works stands in coast.ts.
//
// The sea stands at 0 when it is low and at HIGH when it is full. Whatever lies between is ground now and water then.

import { EDGE, hash, mix, noise, roadAt, soft, type Ground, type Kind, type Pad, type Road } from './land';
import { from, type Nest, type Piece, type Put, type Region, type Spot } from './things';

export const HIGH = 1.6;
const PADS: Record<string, Pad> = {
  entry: { x: 10, z: -178, r: 8, soft: 12, y: 14 },
  dune: { x: -18, z: -92, r: 13, soft: 12, y: 3.6 },
  stilts: { x: -12, z: -50, r: 17, soft: 9, y: 0.15 },
  mirre: { x: -98, z: -88, r: 9, soft: 10, y: 4.2 },
  wreck: { x: -152, z: -66, r: 10, soft: 10, y: 2.4 },
  slip: { x: -62, z: -77, r: 8, soft: 7, y: 1.95 },
  bank: { x: -36, z: -16, r: 9, soft: 9, y: 0.95 },
  rocks: { x: -158, z: 14, r: 10, soft: 10, y: 0.9 },
  seamark: { x: 34, z: -4, r: 8, soft: 6, y: 0 },
  perch: { x: 51, z: -13, r: 5, soft: 5, y: 2.3 },
  toll: { x: -92, z: 6, r: 15, soft: 7, y: 2.2 },
  ebb: { x: -71.5, z: 1, r: 5.5, soft: 4, y: 0.1 },
  foot: { x: 98, z: -20, r: 5.5, soft: 5, y: 2.3 },
  crag: { x: 128, z: 14, r: 11, soft: 3, y: 11 },
  reef: { x: -58, z: 104, r: 13, soft: 11, y: 3.2 },
  isle: { x: 18, z: 98, r: 5, soft: 9, y: 2.4 },
  rock: { x: 116, z: 98, r: 6, soft: 5, y: 6.5 },
  landing: { x: 60, z: 158, r: 9, soft: 7, y: 2.6 },
  gate: { x: 60, z: 186, r: 9, soft: 5, y: 15 },
};
const ROADS: Road[] = [
  { wide: 1.9, points: [[10, -199, 14], [10, -178, 14], [2, -150], [-14, -122], [-18, -92]] },
  { wide: 1.6, points: [[-18, -92], [-18, -76, 1.6], [-14, -62, 0.35], [2, -40, 0.35], [18, -22, 0.35], [36, -16, 0.35], [51, -13, 2.3]] },
  // Across the flats, from stake to stake: to the toll house and to the crag.
  { wide: 1.5, points: [[-14, -62, 0.35], [-38, -40, 0.35], [-60, -20, 0.35], [-70, -8, 0.35], [-80, -2, 2.2]] },
  { wide: 1.5, points: [[36, -16, 0.35], [62, -30, 0.35], [84, -28, 0.35], [98, -20, 2.3]] },
  { wide: 1.7, points: [[-18, -92], [-50, -96], [-98, -88], [-126, -80], [-152, -66]] },
  { wide: 1.7, points: [[-18, -92], [24, -96], [64, -84], [90, -58, 1.4], [84, -28, 0.35]] },
  // To the outermost rocks, where Mirre counts, and over the long bar to the stairs in the cliff.
  { wide: 1.4, points: [[-98, -88], [-108, -72, 1.7], [-120, -48, 0.3], [-136, -20, 0.3], [-150, 6, 0.9]] },
  { wide: 2.6, points: [[62, -30, 0.35], [70, -4, 0.35], [66, 28, 0.35], [70, 60, 0.3], [62, 96, 0.3], [66, 128, 0.35], [60, 146, 0.6], [60, 158, 2.6]] },
  // Round the crag to its top.
  { wide: 1.7, points: [[98, -20, 2.3], [116, -16, 3.2], [140, -12, 5], [154, 6, 7], [152, 28, 8.6], [138, 36, 9.8], [128, 24, 11]] },
  // From the landing up to the gate.
  { wide: 1.8, points: [[60, 158, 2.6], [38, 164, 5], [34, 176, 8.4], [48, 180, 12], [60, 186, 15], [60, 199, 15]] },
];

/** Where the beach begins, south of the flats. */
const shore = (x: number): number => -70 + (noise(x, 5, 70, 201) - 0.5) * 26 * soft(40, 95, Math.abs(x + 16));
function wild(x: number, z: number): number {
  const w = (noise(x, z, 40, 210) - 0.5) * 22, d = shore(x) - z;
  // The flats: almost level, with bars of sand that the full sea just leaves, and creeks one can wade through.
  let h = 0.25 + (noise(x, z, 15, 202) - 0.5) * 0.4 + soft(0.66, 0.8, noise(x, z, 32, 203)) * 1.7;
  h -= soft(0.045, 0.01, Math.abs(noise(x + w, z, 48, 204) - 0.5)) * 1.0;
  // Beach and dunes: long backs that lie across the wind.
  const back = 1 - Math.abs(2 * noise(x * 0.7 + w * 0.5, z + w * 0.5, 27, 205) - 1);
  h = mix(h, 2.4 + (noise(x, z, 12, 206) - 0.5) * 0.7, soft(0, 15, d)) + soft(14, 78, d) * 7 + back * back * 5.5 * soft(11, 32, d);
  h += soft(-174, -190, z + (noise(x, z, 22, 207) - 0.5) * 12) * soft(9, 20, Math.abs(x - 10)) * 24;
  h += soft(174, 190, Math.abs(x) + (noise(x, z, 22, 208) - 0.5) * 12) * soft(4, 26, d) * 20;
  // To the sides the flats sink into the open sea, to the north into deep water.
  h = mix(h, -5, soft(170, 188, Math.abs(x) + w * 0.3) * soft(6, -10, d));
  h = mix(h, -6.5, soft(0, 17, z - 46 - w * 0.6));
  // The crag stands on the flats in two steps.
  const c = Math.hypot(x - 128, z - 14) + (noise(x, z, 8, 211) - 0.5) * 3;
  h = Math.max(h, mix(h, 5, soft(33, 29, c)), mix(h, 11, soft(20, 16, c)));
  // The far shore: a strip of beach below cliffs.
  const n = z - 152 - (noise(x, 9, 50, 209) - 0.5) * 12;
  h = mix(h, 1.9, soft(-10, 0, n)); h = mix(h, 14 + (noise(x, z, 24, 212) - 0.5) * 5, soft(7, 17, n));
  return h + soft(178, 190, z) * soft(9, 18, Math.abs(x - 60)) * 24;
}

function woods(x: number, z: number): number {
  let k = 0;
  for (const [cx, cz, r] of [[-70, -142, 44], [62, -140, 40], [140, -120, 40], [-150, -120, 36], [120, 178, 26], [-40, 176, 30]]) k = Math.max(k, soft(r, r * 0.5, Math.hypot(x - cx, z - cz) + (noise(x, z, 22, 230) - 0.5) * 26));
  return k;
}
/** Dune grass in broad patches, and a few shells. */
const lush = (x: number, z: number): number => soft(0.42, 0.58, noise(x, z, 24, 260)), blooms = (x: number, z: number): number => soft(0.66, 0.74, noise(x, z, 13, 261));
function kind(x: number, z: number, y: number, steep: number): Kind {
  if (z > 178 && Math.abs(x - 60) > 11 && y > 17) return 'thorn';
  if (steep > 1.05) return 'rock';
  const v = Math.hypot(x - PADS.toll.x, z - PADS.toll.z); if (v < 14 + noise(x, z, 6, 221) * 4 && y > 1.8) return 'stone';
  if (y < 2.9 + noise(x, z, 14, 220) * 1.4) return 'sand';
  if (roadAt(x, z) < 0.25 + (noise(x, z, 3, 222) - 0.5)) return 'path';
  if (woods(x, z) > 0.5) return 'wood';
  return lush(x, z) > 0.35 || noise(x, z, 40, 223) > 0.5 ? 'dry' : 'sand';
}

/** Where the sea-mark, the rooms of the toll house and the places for the boat are; coast.ts reads them too. */
export const MARK = { x: PADS.seamark.x, z: PADS.seamark.z, y: 0.01 };
export interface Room { id: string; x: number; z: number; y: number; ry: number; /** Opens at low water, at high water, or when both wheels have turned. */ when: 'low' | 'high' | 'wheels' }
export const ROOMS: Room[] = [
  { id: 'room-ebb', x: PADS.ebb.x, z: PADS.ebb.z, y: 0.1, ry: 90, when: 'low' }, { id: 'room-flood', x: -92, z: 15, y: 2.2, ry: 180, when: 'high' }, { id: 'room-vault', x: -101, z: 3, y: 2.2, ry: 90, when: 'wheels' },
];
/** Where a boat lies: water at high tide; the last three also when the sea is low. */
export const MOORINGS: { x: number; z: number; ry: number }[] = [{ x: -40.5, z: -67, ry: 90 }, { x: -92, z: 27.5, ry: 90 }, { x: 92, z: -11, ry: 0 }, { x: -58, z: 82, ry: 90 }, { x: 48, z: 141, ry: 90 }, { x: 18, z: 85, ry: 90 }];

const jetty = (x: number, z: number, ry: number, y = 0.01): Piece => ({ model: 'm3-jetty', x, y, z, ry, size: 1 });
const BUILT: Piece[] = [
  ...from(PADS, 'entry', [['m3-stack-a', -9, 6, 0, 0.8], ['m3-stack-c', 8, 8, 60, 1.1], ['m3-buoy', 6.6, 3, 20]]),
  ...from(PADS, 'dune', [['m3-net', -10.5, 5, 25], ['m3-net', -9, -8, 100], ['m3-rowboat', 9, 3, 30], ['m3-trap', 6, -5, 20], ['m3-trap', 7.2, -4.2, 70], ['m3-trap', 6.5, -4.6, 40, 0.9], ['m3-buoy', -4.5, -8, 0], ['m3-drift', 11, -3, 80], ['sign', 7.5, 9.5, 0]]),
  // Houses that stand in the water twice a day. One gets from deck to deck on planks laid over jetties.
  ...from(PADS, 'stilts', [['m3-house-b', -9, 4, 165], ['m3-house-a', 4, 8, 190], ['m3-house-a', 13, -3, 250], ['m3-house-b', -15, -9, 80], ['m3-trap', -2, -4, 10], ['m3-trap', -3.2, -3.4, 60], ['m3-buoy', 7, -9, 0]]).map((p) => (p.model === 'm3-buoy' ? { ...p, y: 0.2 } : p)),
  // From the beach to Femke's deck.
  jetty(-19.05, -53.2, 165), jetty(-17, -60.9, 165), jetty(-14.9, -68.6, 165), jetty(-40.5, -75, 0), jetty(PADS.toll.x + 4, 25.5, 0), jetty(93.2, -13.5, 330), jetty(-58, 88, 0), jetty(48, 148.5, 0),
  { model: 'm3-seamark', ...MARK, ry: 0, size: 1 },
  ...from(PADS, 'perch', [['m3-stack-c', 3.4, 2, 0, 0.9], ['m3-drift', -2.8, -2.6, 60, 0.8]]),
  // The toll house: an open court with two rooms, a third below at the water.
  ...ROOMS.map((r): Piece => ({ model: 'm3-room', x: r.x, y: r.y, z: r.z, ry: r.ry, size: 1 })),
  ...from(PADS, 'toll', [['m3-gate', 11, -7, 300], ['m3-wall-long', 3, -12, 10], ['m3-wall-end', -3.6, -12, 0], ['m3-wall-low', -9, -9, 330], ['m3-wall-long', 12, 5, 90], ['m3-wall-low', 9, 11.5, 40], ['m3-wall-end', -9, 11.5, 320], ['m3-trap', 5, 8, 20], ['m3-buoy', -4, -8, 0]]),
  ...from(PADS, 'mirre', [['m3-house-a', -3, -4, 40], ['m3-net', 6, 2, 30], ['m3-snail', 4, -4, 0], ['m3-drift', -6, 5, 20]]).map((p) => (p.model === 'm3-house-a' ? { ...p, y: p.y - 2.2 } : p)),
  // Mirre's bottles: a week in every row. The old ferry, or most of it. Joost's slip with his last boat.
  ...Array.from({ length: 21 }, (_, i): Piece => ({ model: i % 7 === 2 ? 'm3-trap' : 'm3-shells', x: -90 + (i % 7) * 1.5, y: 0, z: -79 + Math.floor(i / 7) * 2.2, ry: i * 47, size: i % 7 === 2 ? 0.6 : 0.8 })),
  { model: 'm3-wreck', x: -156, y: 2.2, z: -57, ry: 60, size: 1.15 }, { model: 'm3-drift', x: -141, y: 0, z: -72, ry: 10, size: 1 },
  ...from(PADS, 'slip', [['m3-net', -8, -5, 20], ['m3-net', 7, -7, 330], ['m3-drift', -4, 6, 80], ['m3-drift', 3, 6, 100]]),
  ...from(PADS, 'rocks', [['m3-stack-b', -9, 5, 0, 0.9], ['m3-stack-a', 9, 6, 60], ['m3-stack-a', -8, -7, 100, 0.9], ['m3-stack-c', 8, -7, 0], ['m3-stack-b', 2, 13, 200, 1.1]]),
  // Two seats at the jetty; shells lie round only one of them.
  { model: 'm3-trap', x: -43.2, y: 0, z: -82.5, ry: 5, size: 1 }, { model: 'm3-trap', x: -44.6, y: 0, z: -82.3, ry: 350, size: 1 }, { model: 'm3-shells', x: -43.4, y: 0, z: -81.4, ry: 90, size: 0.7 },
  ...from(PADS, 'foot', [['m3-stack-c', 3.6, -3, 0], ['m3-trap', -3.5, -2, 30]]),
  ...from(PADS, 'crag', Array.from({ length: 5 }, (_, i): [string, number, number, number, number] => ['m3-stack-a', Math.sin(i * 1.05 + 2.4) * 9.6, Math.cos(i * 1.05 + 2.4) * 9.6, i * 70, 0.8 + ((i * 3) % 5) * 0.1])),
  ...from(PADS, 'reef', [['m3-wall-end', -8, 5, 40], ['m3-wall-low', -5, 9, 20], ['m3-stack-a', 9, 4, 0, 0.9]]),
  ...from(PADS, 'landing', [['m3-rowboat', -6, -2, 100], ['m3-net', 6, 2, 60], ['m3-stack-a', 9, 6, 0]]),
  // Stakes and buoys show the way over the flats when the sea hides it.
  ...([[-27, -50], [-48, -30], [-65, -13], [10, -31], [27, -19], [50, -23.5], [73, -29.5]] as const).map(([x, z], i) => ({ model: 'm3-stake', x, y: 0, z, ry: i * 40, size: 1 })),
  // Rocks in the deep water.
  ...([[-120, 72, 'b', 1.3], [-14, 78, 'a', 1.6], [48, 112, 'b', 1.2], [150, 82, 'b', 1.6], [84, 74, 'a', 1.5], [-104, 118, 'b', 1.1], [-150, 130, 'b', 1.5]] as const).map(([x, z, k, size], i) => ({ model: 'm3-stack-' + k, x, y: -0.6, z, ry: i * 50, size })),
];

const SPOTS: Spot[] = [
  { id: 'box3-stilts', kind: 'letterbox', x: -11, z: -90, ry: 200 }, { id: 'box3-mark', kind: 'letterbox', x: 53, z: -16, ry: 320 }, { id: 'box3-toll', kind: 'letterbox', x: -87, z: -3, ry: 40 }, { id: 'box3-bottles', kind: 'letterbox', x: -92, z: -92, ry: 330 },
  { id: 'box3-slip', kind: 'letterbox', x: -50, z: -88, ry: 300 }, { id: 'box3-stairs', kind: 'letterbox', x: 65, z: 155, ry: 250 },
  { id: 'femke', kind: 'person', x: -19.4, z: -48.6, y: 3.15, ry: 165 }, { id: 'joost', kind: 'person', x: -39, z: -83.5, ry: 200 }, { id: 'mirre', kind: 'person', x: -95, z: -85, ry: 30 },
  // Somebody lives in the green letterbox. After the letter the courier can rest there as at any other.
  { id: 'tenant', kind: 'person', x: 101, z: -17, ry: 230 }, { id: 'box3-tenant', kind: 'letterbox', x: 101, z: -17, ry: 230 },
  // The posts by which the sea is called, one at every place where one could wait for it.
  { id: 'tide-dune', kind: 'tidepost', x: -15.5, z: -82.5, ry: 0 }, { id: 'tide-perch', kind: 'tidepost', x: 48.4, z: -11.4, ry: 0 }, { id: 'tide-toll', kind: 'tidepost', x: -86, z: 9, ry: 0 }, { id: 'tide-foot', kind: 'tidepost', x: 95.6, z: -18, ry: 0 }, { id: 'tide-reef', kind: 'tidepost', x: -62, z: 98, ry: 0 }, { id: 'tide-landing', kind: 'tidepost', x: 56, z: 153, ry: 0 },
  { id: 'tide-bell', kind: 'tidebell', x: MARK.x - 1.54, z: MARK.z, y: 11.66 },
  { id: 'wheel-ebb', kind: 'wheel', x: PADS.ebb.x - 1.7, z: PADS.ebb.z, y: 0.16, ry: 90 }, { id: 'wheel-flood', kind: 'wheel', x: -92, z: 16.7, y: 2.26, ry: 180 },
  { id: 'chest3-mark', kind: 'chest', x: MARK.x - 1.6, z: MARK.z + 0.9, y: 15.16, ry: 180, what: 'stamps' }, { id: 'chest-toll', kind: 'chest', x: -102.6, z: 3, y: 2.26, ry: 90, what: 'post' },
  { id: 'chest3-crag', kind: 'chest', x: 122, z: 8, ry: 40, what: 'ribbon' }, { id: 'chest3-wreck', kind: 'chest', x: -159, z: -70, ry: 60, what: 'stamps' }, { id: 'chest3-reef', kind: 'chest', x: -66, z: 110, ry: 130, what: 'ribbon' }, { id: 'chest3-rock', kind: 'chest', x: 117, z: 100, ry: 200, what: 'stamps' }, { id: 'chest3-wood', kind: 'chest', x: 146, z: -128, ry: 300, what: 'stamps' },
  { id: 'heart-slip', kind: 'heart', x: -62, z: -78 }, { id: 'heart-bank', kind: 'heart', x: -36, z: -16 }, { id: 'heart-rocks', kind: 'heart', x: -158, z: 15 },
  { id: 'read3-post', kind: 'read', what: 'box3-stilts', x: -21, z: -80, ry: 0, model: 'sign' }, { id: 'read3-toll', kind: 'read', what: 'box3-toll', x: -77, z: -6, ry: 220, model: 'sign' }, { id: 'read3-book', kind: 'read', what: 'box3-toll', x: PADS.ebb.x - 1.2, z: PADS.ebb.z + 1.9, y: 0.16, ry: 120, model: 'm3-trap' }, { id: 'read3-owed', kind: 'read', what: 'box3-toll', x: -102.4, z: 5, y: 2.26, ry: 90, model: 'm3-trap' },
  { id: 'read3-wreck', kind: 'read', what: 'wreck3', x: -150, z: -60, ry: 120, model: 'm3-drift' }, { id: 'read3-mark', kind: 'read', what: 'box3-mark', x: MARK.x - 0.4, z: MARK.z - 1.3, y: 15.16, ry: 0, model: 'm3-roll' }, { id: 'read3-bottle', kind: 'read', what: 'bottle3', x: 122, z: -78, ry: 40, model: 'm3-shells' }, { id: 'read3-stairs', kind: 'read', what: 'box3-stairs', x: 56.5, z: 149, ry: 180, model: 'sign' }, { id: 'read3-times', kind: 'read', what: 'box3-jetty', x: -36.5, z: -81, ry: 180, model: 'sign' },
  { id: 'read3-reef', kind: 'read', what: 'board', x: -53, z: 100, ry: 200, model: 'sign' }, { id: 'read3-isle', kind: 'read', what: 'bottle3', x: 20.5, z: 99, ry: 0, model: 'm3-shells' },
  { id: 'gate-stairs', kind: 'gate', x: 60, z: 191, ry: 0 },
  { id: 'vent3-0', kind: 'vent', x: 40, z: -112 }, { id: 'vent3-1', kind: 'vent', x: 25, z: -10 }, { id: 'vent3-2', kind: 'vent', x: 120, z: -24 }, { id: 'vent3-3', kind: 'vent', x: -80, z: 20 }, { id: 'vent3-4', kind: 'vent', x: 18, z: 100 }, { id: 'vent3-5', kind: 'vent', x: 74, z: 160 },
  { id: 'stray3-1', kind: 'stray', x: 34, z: -156 }, { id: 'stray3-2', kind: 'stray', x: -62, z: -122 }, { id: 'stray3-3', kind: 'stray', x: 118, z: -88 }, { id: 'stray3-4', kind: 'stray', x: -160, z: -108 },
  { id: 'stray3-5', kind: 'stray', x: -101, z: -2 }, { id: 'stray3-6', kind: 'stray', x: 148, z: 4 }, { id: 'stray3-7', kind: 'stray', x: 16, z: 96 }, { id: 'stray3-8', kind: 'stray', x: 92, z: 160 },
];

/** Those that live on the flats are crabs: when the sea comes they shut their boxes and wait. */
const NESTS: Nest[] = [
  { id: 'way3-0', x: -6, z: -136, foes: [['thornling', 0, 0], ['gull', 5, 4]] }, { id: 'way3-1', x: -76, z: -104, foes: [['gull', 0, 0], ['gull', 5, 3]] }, { id: 'way3-2', x: 40, z: -92, foes: [['pincer', 0, 0]] }, { id: 'way3-3', x: 78, z: -66, foes: [['gull', 0, 0], ['thornling', 4, 2]] },
  { id: 'flat-1', x: 8, z: -30, foes: [['pincer', 0, 0]] }, { id: 'flat-2', x: -52, z: -22, foes: [['pincer', 0, 0], ['pincer', 6, 4]] }, { id: 'flat-3', x: 70, z: -26, foes: [['pincer', 0, 0], ['gull', 4, 4]] },
  { id: 'toll', x: -92, z: 4, foes: [['pincer', 0, 0], ['gull', 3, -5]] },
  { id: 'heart-slip', x: -62, z: -77, foes: [['thornling', -4, 4], ['thornling', 5, 2], ['gull', 0, -6]] }, { id: 'heart-bank', x: -36, z: -16, foes: [['gull', -5, 3], ['gull', 5, 3], ['gull', 0, -6]] }, { id: 'heart-rocks', x: -158, z: 14, foes: [['pincer', -4, -5], ['pincer', 6, -2], ['gull', 0, 7]] },
  { id: 'wreck', x: -150, z: -68, foes: [['pincer', 0, 0], ['gull', 4, -5]] }, { id: 'crag', x: 130, z: 12, foes: [['gull', -4, 3], ['gull', 5, 3], ['pincer', 0, -5]] }, { id: 'reef', x: -58, z: 104, foes: [['pincer', -5, -3], ['gull', 5, 4]] },
  { id: 'bar', x: 66, z: 62, foes: [['pincer', 0, 0], ['gull', 3, 5]] }, { id: 'stairs', x: 38, z: 166, foes: [['gull', 0, 0], ['thornling', 3, -2]] }, { id: 'pines', x: 138, z: -118, foes: [['thornling', 0, 0], ['thornling', 4, 3], ['gull', -3, 5]] },
];

function nature(g: Ground, put: Put, free: (x: number, z: number, room: number) => boolean): void {
  const step = 5.4, n = Math.floor((2 * EDGE - 8) / step);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const r = (k: number): number => hash(i, j, 500 + k), x = -EDGE + 4 + (i + 0.15 + r(0) * 0.7) * step, z = -EDGE + 4 + (j + 0.15 + r(1) * 0.7) * step, y = g.at(x, z), s = g.slope(x, z, 1.2), steep = Math.hypot(s.x, s.z), w = woods(x, z), ry = r(2) * 360, p = r(3), q = r(6);
    if (z > 177 && Math.abs(x - 60) > 12 && y > 16) { if (p < 0.5) put('snag', x, z, ry, 1.1 + r(4) * 0.9, -0.3); continue; }
    if (steep > 0.9 || y < -1.5) continue;
    if (y < 1.6) {
      // The flats: weed in the wet places, here and there a shell, a rock or a piece of wood.
      if (y < 0.2 ? p < 0.3 : p < 0.05) put('m3-weed', x, z, ry, 0.8 + r(4) * 0.6);
      else if (q < 0.012 && free(x, z, 2.4)) put('m3-stack-c', x, z, ry, 0.6 + r(4) * 0.6, -0.2); else if (q < 0.02 && free(x, z, 2)) put('m3-snail', x, z, ry, 0.5 + r(4) * 0.4); else if (q < 0.07) put('m3-shells', x, z, ry, 0.7 + r(4) * 0.5);
      continue;
    }
    if (y > 3 && p < 0.014 + 0.6 * w && free(x, z, 2.8)) { put('m3-pine', x, z, ry, 0.8 + r(4) * 0.45, -0.1); continue; }
    if (q < 0.014 && free(x, z, 2.6)) put(q < 0.005 ? 'm3-stack-a' : 'm3-stack-c', x, z, ry, 0.6 + r(4) * 0.5, -0.2);
    else if (y < 3.2 && q < 0.04 && free(x, z, 2.2)) put('m3-drift', x, z, ry, 0.7 + r(4) * 0.4);
    else if (y > 3 && w > 0.3 && q < 0.3 && free(x, z, 1.4)) put('fern', x, z, ry, 0.8 + r(4) * 0.4);
  }
}

export const third: Region = {
  id: 3, pads: PADS, roads: ROADS, fields: [], wild, kind, woods, lush, blooms, built: BUILT, spots: SPOTS, nests: NESTS, nature,
  start: { x: 10, y: 14, z: -180, yaw: 0 }, exits: [{ x: 10, z: -193, r: 6, to: 2, at: { x: 10, y: 44, z: 180, yaw: 180 } }],
  briars: { 'heart-slip': [-68, -90, 40], 'heart-bank': [-46, -8, 100], 'heart-rocks': [-172, 26, 10] },
};
