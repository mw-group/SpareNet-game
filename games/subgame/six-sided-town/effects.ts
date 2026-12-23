// The effects of the town, as data for the engine's particle module: small puffs, a parcel at home, a bridge.
// Everything is short and soft; the picture never shakes. The white pictures (w-…) are tinted here.
import type { Color } from '../../../engine/api/core';
import type { ParticleDef } from '../../../engine/api/fx';

const GOLD = '#ffe08a';

/** A step on the ground, and a push. */
export const STEP: ParticleDef[] = [{ look: 'smoke', count: [2, 3], life: [0.25, 0.4], speed: [20, 60], angle: 90, spread: 180, drag: 4, area: 8, size: [10, 24], color: '#fff6e0', alpha: [0.45, 0.25, 0], spin: [10, 40] }];
/** A wall or a parcel that does not give way. */
export const BUMP: ParticleDef[] = [{ look: 'ring', count: 1, life: 0.25, size: [14, 60], grow: 'out', color: '#ffffff', alpha: [0.7, 0], sizeVary: 0 }];
/** Walked into a tree: a few leaves come down, in the colours of that side. */
export const leaves = (color: string[]): ParticleDef[] => [
  { look: 'leaf', count: [9, 11], life: [0.8, 1.3], speed: [60, 170], angle: 90, spread: 220, drag: 1.8, gravity: 170, area: 34, size: [25, 19], color: color as Color[], pickColor: true, alpha: [1, 1, 0], spin: [60, 180] },
];
/** Stopped at the water: a ring and a few drops. */
export const RIPPLE: ParticleDef[] = [
  { image: 'w-foam', count: 1, life: 0.7, size: [34, 120], grow: 'out', color: '#ffffff', alpha: [0.75, 0.45, 0], spin: 15, sizeVary: 0 },
  { image: 'w-drop', count: [4, 5], life: [0.3, 0.5], speed: [70, 160], angle: 90, spread: 90, gravity: 700, size: [10, 6], color: ['#ffffff', '#a9e4f7'], alpha: [1, 0.9, 0] },
];
/** A parcel or crate comes to rest after a push. */
export const LAND: ParticleDef[] = [{ look: 'smoke', count: [4, 5], life: [0.3, 0.5], speed: [50, 110], spread: 360, drag: 4, area: 16, size: [12, 30], color: '#fff6e0', alpha: [0.5, 0.3, 0], spin: [10, 40] }];
/** Sliding over ice. */
export const SLIDE: ParticleDef[] = [{ image: 'w-glint', count: 2, life: [0.25, 0.45], speed: [20, 70], area: 14, size: [16, 4], color: ['#ffffff', '#bfe9ff'], alpha: [1, 0.7, 0], glow: true }];
/** A button goes down. */
export const PRESS: ParticleDef[] = [{ look: 'ring', count: 1, life: 0.4, size: [24, 96], grow: 'out', color: '#a8f0c0', alpha: [0.8, 0], sizeVary: 0 }];
/** One step taken back: a ring that closes. */
export const BACK: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.3, size: [96, 26], color: '#d6ccff', alpha: [0, 0.8, 0], sizeVary: 0 },
  { image: 'w-glint', count: 3, life: [0.3, 0.45], speed: [20, 60], area: 18, size: [16, 5], color: ['#ffffff', '#d6ccff'], alpha: [1, 0.8, 0], glow: true },
];
/** Over the edge: the town turns. */
export const EDGE: ParticleDef[] = [{ image: 'w-glint', count: [4, 5], life: [0.3, 0.55], speed: [50, 130], drag: 2, size: [20, 5], color: ['#ffffff', '#d6ccff'], alpha: [1, 0.8, 0], glow: true }];
/** A parcel lies on its mat, in the colour of the parcel. */
export const home = (color: Color): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.4, size: [40, 150], color: ['#ffffff', color], alpha: [0.75, 0], glow: true, sizeVary: 0 },
  { look: 'ring', count: 1, life: 0.5, size: [30, 180], grow: 'out', color, alpha: [0.85, 0], sizeVary: 0 },
  { image: 'w-glint', count: [8, 10], life: [0.5, 0.9], speed: [80, 230], drag: 2.2, gravity: -60, size: [32, 7], color: ['#ffffff', GOLD], alpha: [1, 0.9, 0], glow: true },
  { look: 'paper', count: [8, 10], life: [0.7, 1.1], speed: [110, 280], angle: 90, spread: 130, drag: 1.6, gravity: 480, size: [12, 10], color: [color, '#ffffff', GOLD], pickColor: true, alpha: [1, 1, 0], spin: [120, 360] },
];
/** A crate goes into the water and becomes a bridge. */
export const SINK: ParticleDef[] = [
  { image: 'w-splash', count: 1, life: 0.42, size: [50, 120], grow: 'out', color: ['#ffffff', '#a9e4f7'], alpha: [0.95, 0.8, 0], sizeVary: 0 },
  { image: 'w-foam', count: 1, life: 0.6, size: [40, 130], grow: 'out', color: '#ffffff', alpha: [0.7, 0.45, 0], spin: 20, sizeVary: 0 },
  { image: 'w-drop', count: [7, 9], life: [0.35, 0.7], speed: [110, 280], angle: 90, spread: 100, gravity: 800, size: [13, 7], color: ['#ffffff', '#a9e4f7'], alpha: [1, 0.9, 0] },
];
/** The gate opens. */
export const OPEN: ParticleDef[] = [{ image: 'w-glint', count: [5, 6], life: [0.35, 0.6], speed: [40, 120], drag: 2, size: [24, 6], color: ['#ffffff', '#a8f0c0'], alpha: [1, 0.8, 0], glow: true }];
/** Everything is delivered: letters and confetti over the town. */
export const DONE: ParticleDef[] = [
  { look: 'paper', count: [40, 46], life: [1.8, 2.8], speed: [280, 700], angle: 90, spread: 110, drag: 1.7, gravity: 380, area: 70, size: [17, 14], color: ['#ee5a52', '#5fae4a', '#ffd257', '#8f7be0', '#ffffff'], pickColor: true, alpha: [1, 1, 1, 0], spin: [120, 380] },
  { image: 'w-glint', count: [9, 11], life: [0.8, 1.5], speed: [90, 320], drag: 1.6, size: [42, 8], color: ['#ffffff', GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** A star lands on the result. */
export const STAR: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.35, size: [50, 130], color: ['#ffffff', GOLD], alpha: [0.7, 0], glow: true, sizeVary: 0 },
  { image: 'w-glint', count: [6, 8], life: [0.4, 0.8], speed: [80, 220], drag: 2.2, size: [28, 6], color: ['#ffffff', GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** Bright specks in the evening air behind the menus. */
export const AIR: ParticleDef = { look: 'soft', count: 1, life: [4, 7], speed: [10, 30], angle: 80, spread: 60, area: 420, size: [9, 5], color: '#fff6d8', alpha: [0, 0.8, 0.8, 0], glow: true };
