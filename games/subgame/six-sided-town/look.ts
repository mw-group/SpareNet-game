// Colours and 3D models. Everything with a shape of its own was made in Blender (blender/town.py, blender/man.py) and lies
// in assets/*.glb; the ground of a side is put together here from those pieces. One block of the town is 1 unit.
import type { Mood, Part, Stage3D } from '../../../engine/api/stage3d';
import { NORMALS, type Ground, type V } from './rules';
import { dot, frame, type Frame } from './space';

export const W = 540;
export const H = 960;
export const PAL = { ink: '#2a2350', paper: '#ffffff', gold: '#ffd257', dim: '#cfc8ee', main: '#ee5a52', mainInk: '#7a1a1c', side: '#5a4a9c', bar: '#2a2350d9' };

/** The sky changes every six levels. */
export const MOODS: Mood[] = [
  { sky: { top: '#58a6ee', horizon: '#a9defb', bottom: '#86cdf6' } },
  { sky: { top: '#7a78dd', horizon: '#ffc4c0', bottom: '#f8a9a8' } },
  { sky: { top: '#2f9fa8', horizon: '#8fe0cf', bottom: '#6fcfc0' } },
  { sky: { top: '#10143a', horizon: '#1f2a66', bottom: '#263474' } },
];
export const LIGHT = { dir: [0.45, -1, 0.5] as V, sun: 0.36, ambient: 0.55 };

/** The files from Blender, by the names the stage uses. */
export const MODELS: Record<string, string> = Object.fromEntries([
  ...[0, 1, 2, 3, 4, 5].flatMap((side) => ['ground' + side + 0, 'ground' + side + 1, 'tree' + side]),
  ...['a', 'b', 'c'].flatMap((kind) => ['door-' + kind, 'parcel-' + kind, 'home-' + kind]),
  'water', 'ice', 'pad', 'posts', 'crate', 'bridge', 'button', 'buttonOn', 'gate', 'gateOpen', 'man', 'cloud',
].map((name) => [name, name + '.glb']));
/** The postman is this much smaller than in his file. */
export const MAN = 0.4;

export const KINDS = { a: '#ee4540', b: '#2f7be0', c: '#f4b400' };
export const RISE = 0.09; // the ground lies this much above the core

/** For each side the frame its model is built in. */
export const SIDE_FRAMES: Frame[] = NORMALS.map((n) => frame(n, n[1] ? [0, 0, 1] : [0, 1, 0]));

type P = [number, number, number];
const box = (size: P, at: P, color: string, more: Partial<Extract<Part, { kind: 'box' }>> = {}): Part => ({ kind: 'box', size, at, color, ...more });
const rod = (radius: number, height: number, at: P, color: string, more: Partial<Extract<Part, { kind: 'cylinder' }>> = {}): Part => ({ kind: 'cylinder', radius, height, at, color, ...more });

/** What grows (or, below the town, is built) on each side, and what falls from it when someone walks into it. */
export const TREES: { stiff?: boolean; leaves: string[] }[] = [
  { leaves: ['#5fae4a', '#8fd45f', '#ee5a52'] }, { leaves: ['#4f9d5a', '#ff9ac0', '#fff0b0'] }, { leaves: ['#ffb3d1', '#ffd9e8', '#ffffff'] },
  { leaves: ['#ffffff', '#e4f4ff', '#3f8f6a'] }, { leaves: ['#ee5a52', '#fff3dc', '#f7b0a0'] }, { stiff: true, leaves: ['#ffffff', '#ffe08a', '#d8cfe8'] },
];

/** Everything on one side that never moves, as one model. `cells` are the places, seen from the town's middle. */
export function sideModel(s: Stage3D, name: string, side: number, cells: { c: V; dark: boolean; ground: Ground; door?: 'a' | 'b' | 'c' }[]): void {
  const [r, , f] = SIDE_FRAMES[side], list: Part[] = [];
  cells.forEach(({ c, dark, ground, door }, i) => {
    // Turned a little differently from place to place, so that the pattern does not repeat.
    const put = (piece: string, turn = 0, scale = 1): void => { list.push({ kind: 'glb', name: piece, at: [dot(c, r), RISE, dot(c, f)], turn: [0, turn, 0], scale }); };
    if (ground === 'w') return put('water', (i % 4) * 90);
    if (ground === 'i') return put('ice', (i % 2) * 180);
    put('ground' + side + (dark ? 1 : 0), side === 1 ? (i % 2) * 180 : ((i * 7) % 4) * 90);
    if (ground === 'p') put('pad');
    if (ground === 'g') put('posts');
    if (door) put('door-' + door);
  });
  s.model(name, list);
}

export function coreModel(s: Stage3D, size: V): void { s.model('core', [box([size[0] - 0.02, size[1] - 0.02, size[2] - 0.02], [0, 0, 0], '#a88560', { bevel: 0.04 })]); }

/** Things that move or change their looks, made out of the files so that they take the light; their names begin with '+'. */
export function makeModels(s: Stage3D): void {
  for (const name of ['crate', 'bridge', 'button', 'buttonOn', 'gate', 'gateOpen', ...['a', 'b', 'c'].flatMap((k) => ['parcel-' + k, 'home-' + k]), ...NORMALS.map((_, i) => 'tree' + i)]) s.model('+' + name, [{ kind: 'glb', name }]);
  s.model('shadow', [0.3, 0.255, 0.2].map((radius, i) => rod(radius, 0.004, [0, 0.008 + i * 0.004, 0], '#2a235022', { sides: 18, bright: true })), 'clear');
}
