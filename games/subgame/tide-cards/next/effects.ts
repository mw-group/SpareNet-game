// What every event on the beach looks like in particles: spray, foam, sand, a little gold.
// The beach is bright, so only gold glows. Everything is slow like water; nothing flickers.
import type { ParticleDef } from '../../../../engine/api/fx';

/** A card leaves the sand. */
export const taken: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.35, size: [80, 170], grow: 'out', sizeVary: 0, color: '#ffffff', alpha: [0.6, 0] },
  { look: 'dot', count: 9, life: [0.35, 0.65], speed: [50, 180], angle: 90, spread: 200, gravity: 480, area: 40, size: [8, 3], color: ['#e2bd7c', '#fff1cc', '#c99b56'], pickColor: true, alpha: [1, 1, 0] },
];
/** The light behind a card on its way to the open pile. */
export const wake: ParticleDef = { look: 'soft', life: [0.2, 0.34], size: [54, 10], color: ['#ffffff', '#ffe9a8'], alpha: [0.4, 0] };
/** The edge of the sea after it moved, once for every few steps along it. */
export const surf: ParticleDef[] = [
  { look: 'drop', count: [4, 6], life: [0.4, 0.75], speed: [70, 210], angle: 90, spread: 70, gravity: 640, area: 50, size: [15, 7], color: ['#ffffff', '#9ddcf4'], alpha: [1, 0.9, 0], face: 'flight' },
  { look: 'smoke', count: 2, life: [0.5, 0.9], speed: [10, 40], area: 50, size: [30, 80], color: '#ffffff', alpha: [0, 0.4, 0], spin: [5, 20] },
];
/** A finger on a wet card. */
export const drops: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.6, size: [24, 130], grow: 'out', sizeVary: 0, color: '#ffffff', alpha: [0.7, 0] },
  { look: 'drop', count: 8, life: [0.35, 0.6], speed: [100, 260], angle: 90, spread: 110, gravity: 800, size: [16, 7], color: ['#ffffff', '#8bd6f2'], alpha: [1, 0.9, 0], face: 'flight' },
];
/** The bucket is emptied into the sand. */
export const poured: ParticleDef[] = [
  { look: 'drop', count: 18, life: [0.45, 0.8], speed: [160, 400], angle: 90, spread: 80, gravity: 980, area: 20, size: [22, 9], color: ['#e6f8ff', '#43b4e4'], alpha: [1, 0.9, 0], face: 'flight' },
  { look: 'ring', count: 1, life: 0.6, size: [40, 190], grow: 'out', sizeVary: 0, color: '#bfeaff', alpha: [0.8, 0] },
];
/** Five in a row: a full bucket. */
export const gift: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.5, size: [120, 250], grow: 'out', sizeVary: 0, color: '#ffc83d', alpha: [0.7, 0], glow: true },
  { look: 'star', count: 9, life: [0.6, 1], speed: [60, 200], drag: 1.8, gravity: 60, size: [28, 0], color: ['#ffffff', '#ffc83d'], spin: [30, 90], glow: true },
];
export const starLands: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.45, size: [110, 230], grow: 'out', sizeVary: 0, color: '#ffc83d', alpha: [0.7, 0] },
  { look: 'star', count: 6, life: [0.6, 1], speed: [50, 170], drag: 1.8, gravity: 90, size: [24, 0], color: ['#ffffff', '#ffc83d'], spin: [30, 90] },
];
/** Bubbles that rise through the water, and sun dust above the sand. */
export const bubbles: ParticleDef = { look: 'ring', life: [2.4, 4], speed: [14, 34], angle: 90, spread: 30, area: 300, size: [9, 16], color: '#ffffff', alpha: [0, 0.6, 0.6, 0] };
export const motes: ParticleDef = { look: 'soft', life: [5, 8], speed: [4, 14], area: 330, size: [9, 7], color: '#ffffff', alpha: [0, 0.6, 0.6, 0] };
