// The Last Night of Tallow Hollow, every solid thing. The dead, the guns, doors, furniture and what lies about are
// made in Blender by the scripts in blender/ and lie in assets/*.glb; a few plain shapes are built here.
// A model stands on y 0 and faces z (north), in metres.

import type { Part, Stage3D } from '../../../engine/api/stage3d';

type P3 = [number, number, number];

/** Figures with bones; blender/dead.py says what they can do. */
export const FIGURES = ['walker0', 'walker1', 'walker2', 'walker3', 'drip', 'wick', 'crust', 'chandler'];
/** Where the light comes out of a gun. The grip is at 0 and the barrel lies along z. */
export const MUZZLE: Record<'pistol' | 'coach' | 'arc', P3> = { pistol: [0, 0.062, 0.42], coach: [0, 0.07, 0.7], arc: [0, 0.065, 0.45] };
const ITEMS = ['ammo-pistol', 'ammo-coach', 'ammo-arc', 'heal', 'key', 'note', 'candle', 'valve', 'seal', 'great'];
export const DOORS = ['wood', 'iron', 'gate', 'wax'];
const FURNITURE = ['crate', 'barrel', 'counter', 'bench', 'table', 'shelf', 'pillar', 'vat', 'boiler', 'well', 'tomb', 'stone', 'pew', 'altar', 'cart', 'press', 'tree', 'cabin', 'bed', 'stove', 'lamppost', 'lantern', 'candles', 'bell'];

/** The files, for the asset list. */
export const FILES: Record<string, string> = Object.fromEntries(
  [...FIGURES, ...Object.keys(MUZZLE).flatMap((g) => ['gun-' + g, 'hold-' + g]), ...[...ITEMS, ...FURNITURE, ...DOORS.map((d) => 'door-' + d)].map((n) => 'p-' + n)].map((n) => [n, n + '.glb']));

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
  stage.model('ring', [{ kind: 'ring', radius: 1, thick: 0.05, color: '#ff9a4a', sides: 24 }], 'glow');
}
