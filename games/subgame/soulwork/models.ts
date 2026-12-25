// Which bodies come from files. A sort that is not here is still made of blocks (puppet.ts, boxfoe.ts).
// The files are joined by art/join.mjs: one body with all its clips. They are fetched when the play begins, not with the title.

import type { Kit } from './dress';

/** Files under assets/models. */
export const MODELS: Record<string, string> = {
  hero: 'models/hero.glb', leadback: 'models/leadback.glb', swallower: 'models/swallower.glb',
  ...Object.fromEntries('arch arch-far lamp lamp-far pier pier-far road steps steps-far wall wall-far'.split(' ').map((n) => ['p-' + n, `parts/${n}.glb`])),
};
/** The pictures the painted parts share, one for each set (art/parts.mjs). */
export const IMAGES: Record<string, string> = { gate: 'sheets/gate.jpg', lit: 'sheets/lit.png', halo: 'sheets/halo.png' };
export const LATER = [...Object.keys(MODELS), ...Object.keys(IMAGES)];
export interface Shape {
  model: string;
  /** How high the file is, if the body in the game may have another height; else it is taken as it is. */
  tall?: number;
  /** Its meshes that can be shown and hidden. */
  parts: string[];
  /** A foe: its clips are called as its moves in content/foes.ts and are as long as those. */
  foe?: {
    /** Metres a second at which the feet of each clip do not slide. */
    pace: Record<string, number>;
    /** From phase to phase another body: which mesh, how its clips begin, what it walks with. `after`: it is seen from that second of that move on. */
    phases?: { show: string; prefix: string; walk: string; after?: [move: string, t: number] }[];
  };
}
export const FIGURES: Record<string, Shape> = {
  hero: { model: 'hero', tall: 1.8, parts: ['sword', 'shield'] },
  leadback: { model: 'leadback', parts: [], foe: { pace: { walk: 1.5 } } },
  swallower: { model: 'swallower', parts: ['heavy', 'light'], foe: { pace: { walk: 1.7, float: 1.7 }, phases: [{ show: 'heavy', prefix: '', walk: 'walk' }, { show: 'light', prefix: 'light-', walk: 'float', after: ['retch', 2.6] }] } },
};

/** Painted parts of the land by area (dress.ts), and the picture they are painted on. An area without them stays blocks. */
export const KITS: Record<string, Kit> = { gate: { road: 'p-road', steps: 'p-steps', wall: 'p-wall', pier: 'p-pier', mid: ['p-wall-mid-a', 'p-wall-mid-b'], top: 'p-wall-top', corner: 'p-corner', roads: ['stone', 'tiles'], walls: ['wall', 'cliff', 'earth'], other: { earth: { mid: ['p-earth'], top: 'p-earth-top' }, cliff: { mid: ['p-cliff'], top: 'p-cliff-top' } } } };
export const SHEETS: Record<string, string> = { gate: 'gate' };
