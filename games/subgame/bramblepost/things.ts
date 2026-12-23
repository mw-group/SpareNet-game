// Bramblepost, what stands on the land: trees, rocks, houses, walls, and the places where something happens. The rules
// bump into the solids listed here, scene.ts draws the pieces, make-world.mjs darkens the ground below them.

import { EDGE, FIELDS, hash, inField, noise, PADS, roadAt, soft, woods, type Ground } from './land';

/** Something one cannot walk through. `y1` is its flat top; with `ridge` it is a roof that falls from there to y1 at its long sides. */
export interface Solid { round: boolean; x: number; z: number; /** radius, or half sizes */ a: number; b: number; ry: number; y0: number; y1: number; ridge?: number; /** Cannot be climbed. */ slick?: boolean; /** Leaves round a trunk: radius, from, to. Only the eye minds them. */ leaf?: [number, number, number]; /** Taken away by the game, as a door that opens. */ id?: string; gone?: boolean }
/** One piece of scenery: a model at a place. */
export interface Piece { model: string; x: number; y: number; z: number; ry: number; size: number }

type Shape = [kind: 'box' | 'round' | 'roof', u: number, v: number, a: number, b: number, y0: number, y1: number, ridge?: number];
/** The solids of every model, in its own space: box and roof have half sizes, round has a radius. */
export const SHAPES: Record<string, Shape[]> = {
  'house-a': [['box', 0, 0, 3.5, 2.7, -1, 2.9], ['roof', 0, 0, 3.9, 3.2, 2.7, 2.75, 5.7]],
  'house-b': [['box', 0, 0, 2.8, 2.5, -1, 4.3], ['roof', 0, 0, 3.2, 3, 4.1, 4.15, 6.9]],
  'house-c': [['box', 0, 0, 4.4, 2.6, -1, 2.6], ['roof', 0, 0, 4.8, 3.1, 2.4, 2.45, 5.2]],
  station: [['box', 0, 0, 4, 2.8, -1, 3], ['roof', 0, 0, 4.5, 3.4, 2.8, 2.85, 6], ['round', 4.6, 3.6, 0.13, 0, -1, 3], ['round', -4.6, 3.6, 0.13, 0, -1, 3]],
  // Two feet of every hoop, as they stand in blender/things.py; placed files are mirrored in x.
  briar: [[0, 0, 7.5, 17, 0.2], [3, 2, 5.5, 12, 1.3], [-4, -1, 6, 14, 2.3], [6, -2, 4, 8, 0.7], [-7, 2, 3.5, 7, 2.8]].flatMap(([x, z, r, h, a], i) => [1, -1].map((q): Shape => ['round', -(x + q * r * Math.cos(a)), z + q * (r * Math.sin(a) + 1.2 * Math.sin(i)), 0.4 + 0.04 * h, 0, -3, 4])),
  mill: [['round', 0, 0, 3.1, 0, -1, 8.2]],
  tower: [['box', 0, 0, 4, 4, -2, 7], ['box', 0, 0, 3, 3, 7, 14], ['box', 0, 0, 2.05, 2.05, 14, 20.4]],
  light: [['round', 0, 0, 2.7, 0, -1, 5], ['round', 0, 0, 1.7, 0, 5, 12]],
  'wall-long': [['box', 0, 0, 3, 0.5, -1, 3.4]], 'wall-low': [['box', 0, 0, 2.5, 0.5, -1, 1.5]], 'wall-end': [['box', 0, 0, 1.6, 0.5, -1, 4.6]],
  pillar: [['round', 0, 0, 0.62, 0, -1, 4.4]], stub: [['round', 0, 0, 0.62, 0, -1, 1.6]], plinth: [['box', 0, 0, 1.5, 1.5, -1, 1.1]],
  hall: [['box', -4.5, 0, 0.6, 5, -1, 5], ['box', 4.5, 0, 0.6, 5, -1, 5], ['box', 0, 5, 5.1, 0.6, -1, 5], ['box', -3.05, -5, 2.05, 0.6, -1, 5], ['box', 3.05, -5, 2.05, 0.6, -1, 5]],
  'hall-roof': [['box', 0, 0, 5.1, 5.6, 5, 5.6]],
  menhir: [['round', 0, 0, 0.75, 0, -1, 3.1]],
  well: [['round', 0, 0, 1.05, 0, -1, 0.95]], cart: [['box', 0, 0, 0.9, 1.6, -0.5, 1.15]], stall: [['box', 0, 0, 1.5, 0.8, -0.5, 1.05]],
  fence: [['box', 0, 0, 1.5, 0.12, -0.5, 1]], hut: [['round', 0, 0, 2.3, 0, -1, 2.6]], crate: [['box', 0, 0, 0.5, 0.5, -0.5, 1]], hay: [['round', 0, 0, 0.8, 0, -0.5, 1.3]],
  letterbox: [['round', 0, 0, 0.34, 0, -0.5, 1.5]], sign: [['round', 0, 0, 0.15, 0, -0.5, 2]], bridge: [['box', 0, 0, 1.5, 7.5, 1.2, 1.75]], pier: [['box', 0, 0, 1.2, 5, -2, 0.9]],
  oak: [['round', 0, 0, 0.42, 0, -1, 4.5]], pine: [['round', 0, 0, 0.36, 0, -1, 7]], birch: [['round', 0, 0, 0.26, 0, -1, 5]], old: [['round', 0, 0, 1.3, 0, -1, 9]],
  'rock-a': [['round', 0, 0, 1.25, 0, -1, 1.25]], 'rock-b': [['round', 0, 0, 0.85, 0, -1, 0.8]], 'rock-c': [['round', 0, 0, 2.1, 0, -1, 3]],
  snag: [['round', 0, 0, 1.5, 0, -1, 1.7]],
};

/** The crowns of the trees: radius, from, to. */
const LEAVES: Record<string, [number, number, number]> = { oak: [2.1, 2.6, 6], pine: [1.9, 1.3, 7], birch: [1.4, 2.8, 6] };
const T = Math.PI / 180;
export function solidsOf(model: string, x: number, y: number, z: number, ry: number, size = 1, id?: string): Solid[] {
  const c = Math.cos(ry * T), s = Math.sin(ry * T);
  return (SHAPES[model] ?? []).map(([kind, u, v, a, b, y0, y1, ridge]) => ({
    round: kind === 'round', x: x + (u * c + v * s) * size, z: z + (v * c - u * s) * size, a: a * size, b: (b || a) * size, ry, y0: y + y0 * size, y1: y + y1 * size,
    ...(ridge !== undefined ? { ridge: y + ridge * size } : {}), ...(model === 'snag' || model === 'briar' ? { slick: true } : {}), ...(LEAVES[model] ? { leaf: [LEAVES[model][0] * size, y + LEAVES[model][1] * size, y + LEAVES[model][2] * size] as [number, number, number] } : {}), ...(id ? { id } : {}),
  }));
}

/** The middle of a place, with everything around it told from there. */
const from = (pad: string, list: [model: string, dx: number, dz: number, ry: number, size?: number][]): Piece[] => list.map(([model, dx, dz, ry, size]) => ({ model, x: PADS[pad].x + dx, y: PADS[pad].y, z: PADS[pad].z + dz, ry, size: size ?? 1 }));

/** Everything built by people. */
export const BUILT: Piece[] = [
  ...from('station', [['station', -7.5, 8, 142], ['fence', 5, -12.5, 20], ['fence', 8, -11, 35], ['cart', 4.5, 10.5, 15], ['crate', -10.5, 2.4, 12], ['crate', -11, 3.8, 40], ['hay', -11, -4, 0]]),
  ...from('village', [['house-a', -15, 12, 125], ['house-b', -2, 19, 180], ['house-c', 14, 14, 215], ['house-a', -19, -5, 80], ['house-b', 17, -11, 290], ['house-c', -6, -19, 8], ['mill', 24, 5, 230], ['well', 1, 1, 0], ['stall', 8, -4, 250], ['stall', -8, 5, 100],
    ['fence', -11, -16, 40], ['fence', -13.4, -14, 40], ['fence', 9, 20, 10], ['fence', 6, 20.5, 10], ['hay', 20, 13, 0], ['hay', 21.8, 12, 0], ['crate', 9.8, -7, 20], ['crate', -21, 1, 5], ['sign', 6, 7, 40]]),
  ...from('top', [['tower', 0, 0, 0], ['wall-low', -11, 8, 60], ['stub', 9, -9, 0], ['stub', -9, -10, 0], ['stub', 10, 9, 0]]),
  ...from('light', [['light', 0, 0, 0], ['hut', -7.5, 4, 120], ['crate', -4, -5, 20]]),
  ...from('hermit', [['hut', 2, 2, 200], ['crate', -2.6, 2.4, 30]]),
  ...from('shepherd', [['house-c', 1, 5, 175], ['fence', 8, 0, 90], ['fence', 8, -3, 90], ['fence', 6.6, -4.6, 0], ['fence', 3.6, -4.6, 0], ['hay', 6, 0, 0]]),
  ...from('sorting', [
    ['hall', 0, 12, 0], ['hall-roof', 0, 12, 0],
    ['wall-long', -14, -14, 0], ['wall-low', -8, -14, 0], ['wall-long', 14, -14, 0], ['wall-low', 8, -14.2, 0], ['wall-end', -17, -8, 90], ['wall-long', -17, -1, 90], ['wall-long', -17, 6, 90], ['wall-end', 17, -9, 90], ['wall-long', 17, 1, 90], ['wall-low', 17, 8, 90],
    ['pillar', -7, -5, 0], ['pillar', 7, -5, 0], ['stub', -7, 1, 0], ['pillar', 7, 1, 0], ['stub', 0, -8, 0], ['plinth', -12, 2, 0, 1.4], ['pillar', 12, -8, 0, 0.8]]),
  ...from('stones', Array.from({ length: 7 }, (_, i): [string, number, number, number, number] => ['menhir', Math.sin(i * 0.9) * 7, Math.cos(i * 0.9) * 7, i * 51, 0.8 + ((i * 3) % 5) * 0.12])),
  // The jumping board of the post office: from here the kite goes far over the land.
  { model: 'pier', x: -112.5, y: 22.25, z: -125.2, ry: 100, size: 1 },
  // Brambles as high as houses look over the northern and western walls.
  ...([[-176, 182, 20, 1.5], [-128, 186, 70, 1.2], [-84, 183, 140, 1.6], [-40, 187, 10, 1.25], [4, 184, 95, 1.5], [30, 189, 40, 1.1], [98, 185, 160, 1.45], [140, 187, 60, 1.2], [180, 180, 110, 1.6], [-193, 128, 30, 1.4], [-190, 74, 100, 1.2], [-194, 22, 160, 1.5], [-191, -30, 60, 1.2]] as const).map(([x, z, ry, size]) => ({ model: 'briar', x, y: 0, z, ry, size })),
  { model: 'pier', x: 88, y: 0, z: -14, ry: 160, size: 1 }, { model: 'pier', x: 100, y: 0, z: -42, ry: 170, size: 1 },
  { model: 'bridge', x: 160, y: -0.3, z: -107.8, ry: 0, size: 1.4 },
  { model: 'cart', x: -88, y: 0, z: -90, ry: 200, size: 1 }, { model: 'sign', x: -98, y: 0, z: -103, ry: 60, size: 1 }, { model: 'sign', x: 32, y: 0, z: -18, ry: 20, size: 1 }, { model: 'sign', x: -64, y: 0, z: -24, ry: 300, size: 1 },
  { model: 'old', x: 142, y: 0, z: -30, ry: 0, size: 1 },
];

export type SpotKind = 'letterbox' | 'chest' | 'stray' | 'vent' | 'bell' | 'heart' | 'gate' | 'door' | 'person' | 'horn' | 'dummy';
/** A place where something happens. It stands on the ground, or at the height `y`. */
export interface Spot { id: string; kind: SpotKind; x: number; z: number; y?: number; ry?: number; what?: string }
export const SPOTS: Spot[] = [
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

export type FoeKind = 'thornling' | 'stump';
export interface Nest { id: string; x: number; z: number; foes: [FoeKind, number, number][] }
/** Where the brambles live. A camp with a heart comes back until the heart is broken; the others after a rest at a letterbox. */
export const NESTS: Nest[] = [
  { id: 'heart-wood', x: -112, z: 112, foes: [['thornling', -5, 3], ['thornling', 5, 4], ['thornling', 1, -6], ['stump', 0, 5]] },
  { id: 'heart-hill', x: 66, z: -8, foes: [['thornling', -4, -4], ['thornling', 5, -3], ['thornling', -3, 5]] },
  { id: 'heart-shore', x: 34, z: -138, foes: [['thornling', -5, 1], ['thornling', 5, 2], ['stump', 0, -5]] },
  { id: 'way-0', x: -99, z: -108, foes: [['thornling', 0, 0]] }, { id: 'way-1', x: -78, z: -80, foes: [['thornling', 0, 0], ['thornling', 4, 3]] }, { id: 'way-2', x: -100, z: -20, foes: [['thornling', 2, 0], ['thornling', -3, 2]] }, { id: 'way-3', x: 98, z: 62, foes: [['thornling', 0, 0], ['thornling', 4, 3]] },
  { id: 'court', x: 132, z: 86, foes: [['thornling', -5, 2], ['thornling', 6, -3]] }, { id: 'hall', x: 132, z: 95, foes: [['stump', 0, 0]] }, { id: 'north', x: 62, z: 146, foes: [['stump', 0, 0], ['thornling', 5, 2], ['thornling', -5, 2]] },
  { id: 'crag', x: 168, z: 60, foes: [['thornling', 0, 0], ['thornling', 4, -3]] }, { id: 'west', x: -152, z: -40, foes: [['thornling', 0, 0], ['thornling', 3, 3]] }, { id: 'stones', x: -50, z: 74, foes: [['stump', 0, 0]] },
];

/** Trees, rocks and bushes of the region: the same every time. */
export function nature(g: Ground): Piece[] {
  const out: Piece[] = [], put = (model: string, x: number, z: number, ry: number, size: number, dy = 0): void => { out.push({ model, x, y: g.at(x, z) + dy, z, ry, size }); };
  const free = (x: number, z: number, room: number): boolean => {
    if (roadAt(x, z) < room) return false;
    for (const k of Object.keys(PADS)) { const p = PADS[k]; if (Math.hypot(x - p.x, z - p.z) < p.r + 1.5 + room * 0.5) return false; }
    for (const f of FIELDS) if (inField(f, x, z, room)) return false;
    for (const s of SPOTS) if (Math.hypot(x - s.x, z - s.z) < room + 2) return false;
    return true;
  };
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
  return out;
}

/** What people built, set on the ground where no height is given. */
export function built(g: Ground): Piece[] { return BUILT.map((p) => (p.y ? p : { ...p, y: p.model === 'pier' || p.model === 'bridge' ? 0 : g.at(p.x, p.z) })); }

/** Finds solids near a point quickly. */
export class Solids {
  private cells = new Map<number, Solid[]>();
  readonly all: Solid[] = [];
  static readonly SIZE = 10;
  private static none: Solid[] = [];
  private key(i: number, j: number): number { return (i + 500) * 1000 + j + 500; }
  add(list: Solid[]): void {
    const S = Solids.SIZE;
    for (const s of list) {
      this.all.push(s);
      const r = Math.max(s.leaf?.[0] ?? 0, s.round ? s.a : Math.hypot(s.a, s.b)) + 1;
      for (let i = Math.floor((s.x - r) / S); i <= Math.floor((s.x + r) / S); i++) for (let j = Math.floor((s.z - r) / S); j <= Math.floor((s.z + r) / S); j++) { const k = this.key(i, j), c = this.cells.get(k); if (c) c.push(s); else this.cells.set(k, [s]); }
    }
  }
  near(x: number, z: number): readonly Solid[] { return this.cells.get(this.key(Math.floor(x / Solids.SIZE), Math.floor(z / Solids.SIZE))) ?? Solids.none; }
  open(id: string, gone = true): void { for (const s of this.all) if (s.id === id) s.gone = gone; }
}
/** Where a point lies in the space of a solid. */
export function inside(s: Solid, x: number, z: number): [u: number, v: number] { const dx = x - s.x, dz = z - s.z; if (s.round || !s.ry) return [dx, dz]; const a = s.ry * T, c = Math.cos(a), q = Math.sin(a); return [dx * c - dz * q, dx * q + dz * c]; }
/** Height of its top above a point that lies over it. */
export function topOf(s: Solid, v: number): number { return s.ridge === undefined ? s.y1 : s.ridge + (s.y1 - s.ridge) * Math.min(1, Math.abs(v) / s.b); }
