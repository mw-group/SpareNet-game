// Colours and every 3D model, built from simple parts. Nothing is imported. One block of the town is 1 unit.
import type { Mood, Part, Stage3D } from '../../../engine/api/stage3d';
import { NORMALS, type Ground, type V } from './rules';
import { dot, frame, type Frame } from './space';

export const W = 540;
export const H = 960;
export const PAL = { ink: '#2a2350', paper: '#ffffff', gold: '#ffd257', dim: '#cfc8ee', main: '#ee5a52', side: '#5a4a9c', bar: '#2a2350d9' };

/** The sky changes every six levels. */
export const MOODS: Mood[] = [
  { sky: { top: '#58a6ee', horizon: '#a9defb', bottom: '#86cdf6' } },
  { sky: { top: '#7a78dd', horizon: '#ffc4c0', bottom: '#f8a9a8' } },
  { sky: { top: '#2f9fa8', horizon: '#8fe0cf', bottom: '#6fcfc0' } },
  { sky: { top: '#10143a', horizon: '#1f2a66', bottom: '#263474' } },
];
export const LIGHT = { dir: [0.45, -1, 0.5] as V, sun: 0.4, ambient: 0.68 };

/** The six sides: two ground colours each. */
const SIDES: [string, string][] = [['#8fd45f', '#83c955'], ['#ffd978', '#f8cd66'], ['#ffb3cb', '#fba4c0'], ['#eef4ff', '#dfe9fb'], ['#c3a8f2', '#b89aec'], ['#ffa869', '#f99b5a']];
export const KINDS = { a: '#ee4540', b: '#2f7be0', c: '#f4b400' };
export const RISE = 0.09; // the ground lies this much above the core

/** For each side the frame its model is built in. */
export const SIDE_FRAMES: Frame[] = NORMALS.map((n) => frame(n, n[1] ? [0, 0, 1] : [0, 1, 0]));

type P = [number, number, number];
const box = (size: P, at: P, color: string, more: Partial<Extract<Part, { kind: 'box' }>> = {}): Part => ({ kind: 'box', size, at, color, ...more });
const rod = (radius: number, height: number, at: P, color: string, more: Partial<Extract<Part, { kind: 'cylinder' }>> = {}): Part => ({ kind: 'cylinder', radius, height, at, color, ...more });
const ball = (radius: number, at: P, color: string, more: Partial<Extract<Part, { kind: 'sphere' }>> = {}): Part => ({ kind: 'sphere', radius, at, color, detail: 7, ...more });

/** The mark of a kind, lying flat: disc, square, triangle. So the kinds differ without colour too. */
function mark(kind: 'a' | 'b' | 'c', size: number, y: number, color: string): Part {
  if (kind === 'a') return rod(size, 0.02, [0, y, 0], color, { bright: true, sides: 18 });
  if (kind === 'b') return box([size * 1.75, 0.02, size * 1.75], [0, y, 0], color, { bright: true });
  return { kind: 'plate', points: [[-size * 1.15, -size * 0.8], [size * 1.15, -size * 0.8], [0, size * 1.2]], depth: 0.02, at: [0, y, 0], turn: [90, 0, 0], color, bright: true };
}

/** What stands in the way, in the style of the side. */
function tree(side: number, k: number): Part[] {
  const s = 0.92 + (k % 3) * 0.08;
  if (side === 1) return [rod(0.13, 0.75 * s, [0, 0.4, 0], '#3fa36c', { sides: 9 }), ball(0.13, [0, 0.78 * s, 0], '#3fa36c'), rod(0.07, 0.26, [0.2, 0.42, 0], '#4db47b', { sides: 7 }), rod(0.06, 0.2, [0.13, 0.32, 0], '#4db47b', { sides: 7, turn: [0, 0, 90] }), rod(0.07, 0.2, [-0.2, 0.52, 0], '#4db47b', { sides: 7 }), rod(0.06, 0.2, [-0.13, 0.44, 0], '#4db47b', { sides: 7, turn: [0, 0, 90] }), ball(0.07, [0, 0.92 * s, 0], '#ff6f91', { bright: true })];
  if (side === 2) return [rod(0.07, 0.4, [0, 0.2, 0], '#8a5a55', { sides: 7 }), ball(0.28 * s, [0, 0.6, 0], '#ff7fae'), ball(0.2 * s, [0.2, 0.48, 0.06], '#ff97bd'), ball(0.2 * s, [-0.19, 0.5, -0.06], '#f86fa2'), ball(0.16, [0.03, 0.78, 0.08], '#ffc0d8')];
  if (side === 3) return [rod(0.07, 0.24, [0, 0.1, 0], '#7d5a45', { sides: 7 }), rod(0.33, 0.36, [0, 0.34, 0], '#3b8f86', { top: 0.1, sides: 9 }), rod(0.25, 0.34, [0, 0.56, 0], '#3b8f86', { top: 0.06, sides: 9 }), rod(0.17, 0.3, [0, 0.78 * s, 0], '#ffffff', { top: 0, sides: 9 })];
  if (side === 4) return [rod(0.1, 0.42, [0, 0.21, 0], '#fff4e6', { top: 0.08, sides: 9 }), ball(0.32 * s, [0, 0.42, 0], '#7d4fd0', { scale: [1, 0.72, 1] }), ball(0.07, [0.14, 0.6, -0.1], '#ffffff', { bright: true }), ball(0.06, [-0.15, 0.56, -0.12], '#ffffff', { bright: true }), ball(0.06, [0, 0.62, 0.12], '#ffffff', { bright: true })];
  if (side === 5) return [box([0.62, 0.42, 0.56], [0, 0.21, 0], '#fff1dc'), { kind: 'plate', points: [[-0.42, 0], [0, 0.34 * s], [0.42, 0]], depth: 0.68, at: [0, 0.41, 0], color: '#b9463c' }, box([0.14, 0.24, 0.02], [0, 0.13, -0.285], '#80502c'), box([0.12, 0.12, 0.02], [0.19, 0.25, -0.285], '#ffdf7e', { bright: true }), box([0.1, 0.24, 0.1], [0.2, 0.68, 0.1], '#8a5a55')];
  return [rod(0.07, 0.34, [0, 0.17, 0], '#8a5f3c', { sides: 7 }), ball(0.31 * s, [0, 0.55, 0], '#3f9f55'), ball(0.2 * s, [0.12, 0.74, 0.04], '#55b567'), ball(0.05, [-0.2, 0.6, -0.2], '#ff5a4d', { bright: true }), ball(0.05, [0.1, 0.52, -0.29], '#ff5a4d', { bright: true })];
}

/** Everything on one side that never moves, as one model. `cells` are the places, seen from the town's middle. */
export function sideModel(s: Stage3D, name: string, side: number, cells: { c: V; dark: boolean; ground: Ground; door?: 'a' | 'b' | 'c' }[]): void {
  const [r, , f] = SIDE_FRAMES[side], list: Part[] = [], [one, two] = SIDES[side];
  cells.forEach(({ c, dark, ground, door }, i) => {
    const x = dot(c, r), z = dot(c, f);
    const put = (parts: Part[], y = RISE): void => { for (const p of parts) list.push({ ...p, at: [(p.at?.[0] ?? 0) + x, (p.at?.[1] ?? 0) + y, (p.at?.[2] ?? 0) + z] }); };
    if (ground === 'w') {
      put([box([0.95, 0.1, 0.95], [0, -0.06, 0], '#b9a68c'), box([0.8, 0.02, 0.8], [0, -0.005, 0], '#1f7fd6', { bright: true }), box([0.3, 0.01, 0.05], [-0.14, 0.01, 0.14], '#8fd0ff', { bright: true }), box([0.24, 0.01, 0.05], [0.16, 0.01, -0.12], '#8fd0ff', { bright: true }), box([0.14, 0.01, 0.05], [0.02, 0.01, 0.0], '#8fd0ff', { bright: true })]);
      return;
    }
    if (ground === 'i') {
      put([box([0.97, 0.1, 0.97], [0, -0.045, 0], '#7fdcf5', { bright: true }), ...[-0.2, 0.02, 0.17].map((k, j) => box([0.05, 0.01, [0.4, 0.62, 0.26][j]], [k, 0.011, k * 0.4], '#f2feff', { bright: true, turn: [0, 38, 0] }))]);
      return;
    }
    put([box([0.96, 0.12, 0.96], [0, -0.06, 0], dark ? two : one, { bevel: 0.03 })]);
    if (ground === 't') put(tree(side, i));
    if (ground === 'p') put([rod(0.4, 0.04, [0, 0.01, 0], '#6a6488', { sides: 18 })]);
    if (ground === 'g') put([-1, 1].flatMap((k) => [-1, 1].map((m) => rod(0.06, 0.62, [k * 0.41, 0.28, m * 0.41], '#6a6488', { sides: 7 }))));
    if (door) {
      const color = KINDS[door];
      put([box([0.8, 0.03, 0.8], [0, 0.01, 0], '#ffffff', { bright: true }), box([0.7, 0.03, 0.7], [0, 0.018, 0], color, { bright: true }), mark(door, 0.2, 0.042, '#ffffff')]);
      // A balloon on a string shows the place from over the horizon.
      put([rod(0.05, 0.12, [0.42, 0.05, 0.42], '#ffffff', { sides: 7 }), rod(0.012, 1.1, [0.42, 0.6, 0.42], '#ffffff', { sides: 4, bright: true }), ball(0.2, [0.42, 1.28, 0.42], color, { scale: [1, 1.15, 1], detail: 9 }), ball(0.05, [0.35, 1.38, 0.31], '#ffffff', { bright: true, detail: 5 })]);
    }
  });
  s.model(name, list);
}

export function coreModel(s: Stage3D, size: V): void { s.model('core', [box([size[0] - 0.02, size[1] - 0.02, size[2] - 0.02], [0, 0, 0], '#a88560', { bevel: 0.04 })]); }

export function makeModels(s: Stage3D): void {
  for (const kind of ['a', 'b', 'c'] as const) {
    const color = KINDS[kind];
    const parcel = (paper: string): Part[] => [
      box([0.62, 0.52, 0.62], [0, 0.27, 0], paper, { bevel: 0.05 }), box([0.64, 0.53, 0.14], [0, 0.27, 0], color), box([0.14, 0.53, 0.64], [0, 0.27, 0], color),
      rod(0.25, 0.02, [0, 0.54, 0], '#ffffff', { bright: true, sides: 18 }), mark(kind, 0.15, 0.556, color),
    ];
    s.model('parcel-' + kind, parcel('#d9a566'));
    s.model('home-' + kind, [...parcel('#ffe08a'), ...[-1, 1].map((k) => ball(0.12, [k * 0.13, 0.62, 0], color, { scale: [1.2, 0.7, 0.6] }))]);
  }
  s.model('crate', [box([0.64, 0.5, 0.64], [0, 0.26, 0], '#8d5f36', { bevel: 0.03 }), ...[-0.22, 0, 0.22].map((z) => box([0.7, 0.07, 0.17], [0, 0.52, z], '#c58d55', { bevel: 0.02 })), ...[-0.24, 0.24].map((x) => box([0.09, 0.42, 0.69], [x, 0.26, 0], '#c58d55')), ...[-0.24, 0.24].map((x) => box([0.09, 0.06, 0.6], [x, 0.57, 0], '#a87040'))]);
  s.model('bridge', [...[-0.31, 0, 0.31].map((z) => box([0.88, 0.08, 0.27], [0, 0.01, z], '#c58d55', { bevel: 0.02 })), ...[-0.3, 0.3].map((x) => box([0.09, 0.04, 0.9], [x, 0.06, 0], '#a87040'))]);
  s.model('button', [rod(0.3, 0.12, [0, 0.07, 0], '#ff5d8f', { sides: 18, top: 0.28 }), rod(0.16, 0.02, [0, 0.135, 0], '#ffffff', { sides: 14, bright: true })]);
  s.model('buttonOn', [rod(0.3, 0.05, [0, 0.03, 0], '#5fd38a', { sides: 18 }), rod(0.16, 0.02, [0, 0.06, 0], '#ffffff', { sides: 14, bright: true })]);
  s.model('gate', [...[-0.27, -0.09, 0.09, 0.27].flatMap((k) => [rod(0.035, 0.52, [k, 0.26, -0.27], '#ff5d8f', { sides: 6 }), rod(0.035, 0.52, [k, 0.26, 0.27], '#ff5d8f', { sides: 6 }), rod(0.035, 0.52, [-0.27, 0.26, k], '#ff5d8f', { sides: 6 }), rod(0.035, 0.52, [0.27, 0.26, k], '#ff5d8f', { sides: 6 })]), box([0.7, 0.07, 0.7], [0, 0.52, 0], '#ff86ab', { bevel: 0.02 })]);
  s.model('gateOpen', [...[-0.27, -0.09, 0.09, 0.27].flatMap((k) => [rod(0.045, 0.03, [k, 0.01, -0.27], '#5fd38a', { sides: 6 }), rod(0.045, 0.03, [k, 0.01, 0.27], '#5fd38a', { sides: 6 }), rod(0.045, 0.03, [-0.27, 0.01, k], '#5fd38a', { sides: 6 }), rod(0.045, 0.03, [0.27, 0.01, k], '#5fd38a', { sides: 6 })])]);
  // The postman looks along +z.
  s.model('man', [
    ...[-0.1, 0.1].map((x) => box([0.13, 0.08, 0.2], [x, 0.04, 0.02], '#3a2f55', { bevel: 0.02 })), rod(0.21, 0.36, [0, 0.27, 0], '#2f6fd0', { top: 0.15, sides: 12 }), rod(0.215, 0.05, [0, 0.13, 0], '#ffd257', { sides: 12 }),
    box([0.1, 0.24, 0.3], [0.22, 0.25, -0.02], '#a5633a', { bevel: 0.03 }), box([0.05, 0.36, 0.05], [0, 0.32, 0.17], '#a5633a', { turn: [0, 0, 38] }),
    ball(0.21, [0, 0.6, 0], '#ffd9b8', { detail: 10 }), ball(0.035, [-0.08, 0.62, 0.19], '#2a2350', { detail: 5 }), ball(0.035, [0.08, 0.62, 0.19], '#2a2350', { detail: 5 }), ball(0.04, [0, 0.56, 0.21], '#f2a988', { detail: 5 }),
    rod(0.225, 0.13, [0, 0.74, 0], '#2f6fd0', { top: 0.24, sides: 14 }), box([0.3, 0.03, 0.18], [0, 0.69, 0.2], '#1f4f9c', { bevel: 0.01 }), ball(0.05, [0, 0.76, 0.22], '#ffd257', { detail: 6, bright: true }), rod(0.19, 0.08, [0, 0.43, 0], '#ee4540', { sides: 12 }),
  ]);
  s.model('shadow', [rod(0.27, 0.01, [0, 0.012, 0], '#2a235044', { sides: 16, bright: true })], 'clear');
  s.model('spark', [ball(0.07, [0, 0, 0], '#ffe37a', { detail: 4, bright: true })]);
  s.model('drop', [ball(0.07, [0, 0, 0], '#8fd0ff', { detail: 4, bright: true })]);
  s.model('cloud', [ball(0.7, [0, 0, 0], '#ffffff'), ball(0.5, [0.7, -0.1, 0], '#ffffff'), ball(0.45, [-0.7, -0.12, 0.1], '#ffffff'), box([1.9, 0.3, 0.7], [0, -0.35, 0], '#ffffff', { bevel: 0.14 })]);
}
