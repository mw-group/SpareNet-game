// The Last Night of Tallow Hollow, every solid thing. The dead, the guns, doors, furniture and what lies about are
// made in Blender by the scripts in blender/ and lie in assets/*.glb; a few plain shapes are built here.
// A model stands on y 0 and faces z (north), in metres.

import type { Part, Stage3D } from '../../../engine/api/stage3d';
import { WALLS } from './look';

type P3 = [number, number, number];

/** The friend in the game for two, made by blender/friend.py. */
export const FRIEND = 'friend';
/** Figures with bones; blender/dead.py says what they can do. */
export const FIGURES = ['walker0', 'walker1', 'walker2', 'walker3', 'drip', 'wick', 'crust', 'chandler'];
/** Where the light comes out of a gun. The grip is at 0 and the barrel lies along z. */
export const MUZZLE: Record<'pistol' | 'coach' | 'arc', P3> = { pistol: [0, 0.062, 0.42], coach: [0, 0.07, 0.7], arc: [0, 0.065, 0.45] };
const ITEMS = ['ammo-pistol', 'ammo-coach', 'ammo-arc', 'heal', 'key', 'note', 'candle', 'valve', 'seal', 'great'];
export const DOORS = ['wood', 'iron', 'gate', 'wax'];
const FURNITURE = ['crate', 'barrel', 'counter', 'bench', 'table', 'shelf', 'pillar', 'vat', 'boiler', 'well', 'tomb', 'stone', 'pew', 'altar', 'cart', 'press', 'tree', 'cabin', 'bed', 'stove', 'lamppost', 'lantern', 'candles', 'bell'];

/** The files, for the asset list. */
export const FILES: Record<string, string> = Object.fromEntries(
  [...FIGURES, FRIEND, ...Object.keys(MUZZLE).flatMap((g) => ['gun-' + g, 'hold-' + g]), ...[...ITEMS, ...FURNITURE, ...DOORS.map((d) => 'door-' + d)].map((n) => 'p-' + n)].map((n) => [n, n + '.glb']));

/** Everything of the town comes while one reads the title: the title itself is one picture. */
export const LATER = [...Object.keys(FILES), ...WALLS];

const WAX = '#d2ba86', WAX2 = '#a98550';

/** Everything that is placed on its own, by the names scene.ts uses. Its shade is in the file, so it is not lit again. */
export function buildModels(stage: Stage3D): void {
  const file = (name: string, from: string, at: P3 = [0, 0, 0]): void => stage.model(name, [{ kind: 'glb', name: from, at: at, bright: true }]);
  for (const n of ITEMS) file('item-' + n, 'p-' + n);
  for (const d of DOORS) file('door-' + d, 'p-door-' + d);
  for (const g of Object.keys(MUZZLE)) { file('hold-' + g, 'hold-' + g); file('item-gun-' + g, 'gun-' + g, [0, 0.55, -0.2]); }
  const pool = (at: P3, radius: number, color: string, scale: P3): Part => ({ kind: 'sphere', at: at, radius: radius, color: color, detail: 8, scale: scale });
  stage.model('puddle', [pool([0, 0.02, 0], 0.62, WAX2, [1, 0.07, 0.85]), pool([0.4, 0.015, 0.25], 0.3, WAX, [1, 0.09, 1]), pool([-0.42, 0.015, -0.2], 0.26, WAX, [1, 0.09, 1])]);
  stage.model('ball', [{ kind: 'sphere', radius: 0.24, color: '#ffc04a', bright: true, detail: 6 }, { kind: 'sphere', at: [0.04, 0.05, 0], radius: 0.2, color: '#fff0b8', bright: true, detail: 6 }], 'shine');
  stage.model('beam', [{ kind: 'box', at: [0, 0, 0.5], size: [0.09, 0.09, 1], color: '#5fd0ff50', bright: true }, { kind: 'box', at: [0, 0, 0.5], size: [0.035, 0.035, 1], color: '#e8fcffc0', bright: true }], 'glow');
  const wood = (at: P3, size: P3, color: string, turn: P3 = [0, 0, 0]): Part => ({ kind: 'box', at: at, size: size, color: color, turn: turn });
  // What a shot leaves behind: empty cases, holes in walls, cracks in windows, boards.
  stage.model('case-pistol', [{ kind: 'cylinder', radius: 0.0075, height: 0.024, color: '#d9a03c', sides: 10, smooth: true }, { kind: 'cylinder', at: [0, -0.012, 0], radius: 0.009, height: 0.003, color: '#a87526', sides: 10 }]);
  stage.model('case-coach', [{ kind: 'cylinder', at: [0, 0.01, 0], radius: 0.011, height: 0.04, color: '#cf4b3c', sides: 10, smooth: true }, { kind: 'cylinder', at: [0, -0.016, 0], radius: 0.012, height: 0.014, color: '#d9a03c', sides: 10, smooth: true }]);
  stage.model('board', [wood([0, 0, 0], [0.62, 0.035, 0.13], '#8a6038')]);
  stage.model('hole', [{ kind: 'cylinder', turn: [90, 0, 0], radius: 0.04, height: 0.008, color: '#4d464e', sides: 9, bright: true }, { kind: 'cylinder', at: [0, 0, 0.004], turn: [90, 0, 0], radius: 0.026, height: 0.008, color: '#120e13', sides: 9, bright: true }]);
  const crack = (deg: number, from: number, to: number): Part => { const a = (deg * Math.PI) / 180, m = (from + to) / 2; return { kind: 'box', at: [Math.cos(a) * m, Math.sin(a) * m, 0], size: [to - from, 0.02, 0.008], turn: [0, 0, deg], color: '#b4c8e0', bright: true }; };
  stage.model('cracks', [{ kind: 'cylinder', turn: [90, 0, 0], radius: 0.06, height: 0.01, color: '#0b0e18', sides: 7, bright: true },
    ...[8, 57, 101, 148, 196, 239, 283, 330].map((d, i) => crack(d, 0.04, [0.42, 0.27, 0.36, 0.31, 0.44, 0.25, 0.38, 0.29][i])), ...[30, 122, 215, 305].map((d) => crack(d + 90, -0.06, 0.06)).map((p, i): Part => { const a = ([30, 122, 215, 305][i] * Math.PI) / 180; return { ...p, at: [Math.cos(a) * 0.13, Math.sin(a) * 0.13, 0] }; })]);
  // Hanging things turn about the hook under the roof.
  stage.model('hang-lantern', [{ kind: 'glb', name: 'p-lantern', at: [0, -3.4, 0], bright: true }]);
  stage.model('hang-bell', [{ kind: 'glb', name: 'p-bell', at: [0, -2.36, 0], scale: 0.72, bright: true }]);
  stage.model('ring', [{ kind: 'ring', radius: 1, thick: 0.05, color: '#ff9a4a', sides: 24 }], 'glow');
}
