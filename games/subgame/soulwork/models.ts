// Which bodies come from files. A sort that is not here is still made of blocks (puppet.ts, boxfoe.ts).
// The files are joined by art/join.mjs: one body with all its clips. They are fetched when the play begins, not with the title.

import type { Kit } from './dress';

/** Files under assets/models. */
export const MODELS: Record<string, string> = {
  hero: 'models/hero.glb',
  ...Object.fromEntries('arch arch-far lamp lamp-far pier pier-far road steps steps-far wall wall-far'.split(' ').map((n) => ['p-' + n, `parts/${n}.glb`])),
};
/** The pictures the painted parts share, one for each set (art/parts.mjs). */
export const IMAGES: Record<string, string> = { gate: 'sheets/gate.jpg', lit: 'sheets/lit.png' };
export const LATER = [...Object.keys(MODELS), ...Object.keys(IMAGES)];
/** Sort of a body: its file, its height in it is 1.8, and which meshes of it can be shown and hidden; as { hero: { model: 'hero', parts: ['sword', 'shield'] } }. */
export const FIGURES: Record<string, { model: string; parts: string[] }> = { hero: { model: 'hero', parts: ['sword'] } };

/** Painted parts of the land by area (dress.ts), and the picture they are painted on. An area without them stays blocks. */
export const KITS: Record<string, Kit> = { gate: { road: 'p-road', steps: 'p-steps', wall: 'p-wall', pier: 'p-pier', roads: ['stone', 'tiles'], walls: ['wall', 'cliff'], also: [{ model: 'p-arch', at: [11, 2, -161], yaw: 180 }] } };
export const SHEETS: Record<string, string> = { gate: 'gate' };
