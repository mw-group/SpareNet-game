// What every event in the forest looks like in particles: leaves, earth, a little gold.
// Short, small and bright at the start, then falling or drifting away; nothing flickers.
import type { ParticleDef } from '../../../../engine/api/fx';

/** A leaf is lifted: crumbs of earth and scraps of leaf. */
export const lift: ParticleDef[] = [
  { image: 'p-leaf', count: 2, life: [0.5, 0.9], speed: [70, 170], angle: 90, spread: 160, drag: 1.6, gravity: 240, area: 26, size: [22, 14], alpha: [1, 1, 0], spin: [60, 200] },
  { look: 'dot', count: 4, life: [0.3, 0.55], speed: [60, 170], angle: 90, spread: 180, gravity: 620, area: 26, size: [9, 4], color: ['#6b4a30', '#4a3220'], pickColor: true, alpha: [1, 1, 0] },
];
/** A good mushroom comes out of the ground. */
export const found: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.4, size: [90, 170], grow: 'out', sizeVary: 0, color: '#ffd27a', alpha: [0.6, 0], glow: true },
  { look: 'star', count: [6, 8], life: [0.45, 0.8], speed: [60, 190], drag: 2.2, size: [22, 0], color: ['#ffffff', '#ffc83d'], spin: [30, 110], glow: true },
];
/** The light behind a mushroom on its way to the spines. */
export const wake: ParticleDef = { look: 'soft', life: [0.18, 0.3], size: [40, 6], color: ['#ffe3a3', '#ff9d3a'], alpha: [0.35, 0], glow: true };
/** The warning sign is pushed into the ground. */
export const planted: ParticleDef = { look: 'smoke', count: 3, life: [0.3, 0.5], speed: [30, 80], angle: 90, spread: 180, area: 14, size: [26, 54], color: '#c9a878', alpha: [0, 0.4, 0] };
/** A wrong step: purple spores and a lost heart. */
export const spores: ParticleDef[] = [
  { look: 'smoke', count: 5, life: [0.6, 1], speed: [20, 70], area: 24, gravity: -30, size: [40, 96], color: '#7a4fb0', alpha: [0, 0.4, 0], spin: [6, 20] },
  { look: 'dot', count: 10, life: [0.5, 0.9], speed: [40, 150], drag: 1.6, gravity: -20, area: 20, size: [10, 3], color: ['#d9b8ff', '#7a4fb0'], alpha: [1, 0.8, 0] },
];
export const heartLost: ParticleDef = { look: 'shard', count: 7, life: [0.4, 0.7], speed: [60, 190], gravity: 620, area: 10, size: [14, 7], color: ['#ff5d6c', '#c22a38'], pickColor: true, alpha: [1, 1, 0], spin: [80, 240] };
export const hint: ParticleDef = { look: 'soft', count: 7, life: [0.6, 1], speed: [20, 70], angle: 90, spread: 70, gravity: -40, area: 34, size: [18, 3], color: ['#fffbd0', '#ffe36a'], alpha: [0, 0.9, 0], glow: true };
/** A won star lands. */
export const starLands: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.45, size: [110, 230], grow: 'out', sizeVary: 0, color: '#ffc83d', alpha: [0.7, 0], glow: true },
  { look: 'star', count: 6, life: [0.6, 1], speed: [50, 170], drag: 1.8, gravity: 90, size: [24, 0], color: ['#ffffff', '#ffd98a'], spin: [30, 90], glow: true },
];
/** Leaves sailing down from the trees, emitted along the top edge. */
export const falling: ParticleDef = { image: 'p-leaf', life: [7, 10], speed: [70, 120], angle: 262, spread: 36, area: 380, size: [40, 36], sizeVary: 0.35, alpha: [0, 1, 1, 0], spin: [16, 50], face: 'random' };
/** Dust in the rays of the morning sun. */
export const motes: ParticleDef = { look: 'soft', life: [5, 8], speed: [4, 14], area: 330, size: [8, 6], color: '#fff0b8', alpha: [0, 0.45, 0.45, 0], glow: true };
