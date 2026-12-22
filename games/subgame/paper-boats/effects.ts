// The effects of the race, as data for the engine's particle module: spray, foam, warm air, a place won.
// Everything is short and soft; the picture never shakes. The white pictures (w-…) are tinted here.
import type { ParticleDef } from '../../../engine/api/fx';

const FOAM = '#ffffff', SEA = '#a9e4f7', GOLD = '#ffe08a';

/** A boat meets rough water, a bank or the foot of a fall. `size` 1 is the player's own knock. */
export const splash = (size: number): ParticleDef[] => [
  { image: 'w-splash', count: 1, life: 0.4, size: [54 * size, 118 * size], grow: 'out', color: [FOAM, SEA], alpha: [0.95, 0.8, 0], sizeVary: 0.12 },
  { image: 'w-foam', count: 1, life: 0.6, size: [40 * size, 140 * size], grow: 'out', color: FOAM, alpha: [0.7, 0.45, 0], spin: 20, sizeVary: 0.1 },
  { image: 'w-drop', count: [5 * size, 8 * size], life: [0.35, 0.7], speed: [120, 300], angle: 90, spread: 100, gravity: 850, size: [13, 7], color: [FOAM, SEA], alpha: [1, 0.9, 0] },
];
/** Drops thrown up while riding white water. */
export const SPRAY: ParticleDef[] = [
  { image: 'w-drop', count: [2, 3], life: [0.3, 0.55], speed: [90, 230], angle: 90, spread: 120, area: 18, gravity: 700, size: [12, 6], color: [FOAM, SEA], alpha: [0.95, 0.8, 0] },
  { look: 'smoke', count: 1, life: [0.35, 0.55], speed: [10, 50], angle: 90, spread: 160, area: 14, size: [26, 62], color: FOAM, alpha: [0.4, 0.25, 0], spin: [10, 40] },
];
/** Warm air over paper that dries in the sun. */
export const STEAM: ParticleDef[] = [
  { look: 'smoke', count: 1, life: [0.8, 1.2], speed: [30, 60], angle: 90, spread: 30, area: 12, size: [16, 48], color: '#fffbe8', alpha: [0, 0.5, 0], spin: [8, 30] },
  { image: 'w-glint', count: 1, life: [0.4, 0.7], speed: [20, 60], angle: 90, spread: 60, area: 30, size: [18, 6], color: GOLD, alpha: [0, 1, 0], glow: true },
];
/** Dry again, a place won, or the slipstream caught: gold light round the boat. */
export const LIFT: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.45, size: [40, 190], grow: 'out', color: GOLD, alpha: [0.7, 0], sizeVary: 0 },
  { image: 'w-glint', count: [7, 9], life: [0.45, 0.8], speed: [70, 210], drag: 2, gravity: -80, size: [30, 7], color: ['#ffffff', GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** Over the finishing line: small paper cranes' worth of coloured paper. */
export const FINISH: ParticleDef[] = [
  { look: 'paper', count: [34, 40], life: [1.6, 2.6], speed: [260, 640], angle: 90, spread: 110, drag: 1.7, gravity: 380, area: 60, size: [17, 14], color: ['#ee4035', '#3f7fe0', '#f5b301', '#3fae5a', '#fff6dc'], pickColor: true, alpha: [1, 1, 1, 0], spin: [120, 380] },
  { image: 'w-glint', count: [8, 10], life: [0.8, 1.4], speed: [90, 300], drag: 1.6, size: [42, 8], color: ['#ffffff', GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** A star lands on the result. */
export const STAR: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.35, size: [50, 130], color: ['#ffffff', GOLD], alpha: [0.7, 0], glow: true, sizeVary: 0 },
  { image: 'w-glint', count: [6, 8], life: [0.4, 0.8], speed: [80, 220], drag: 2.2, size: [28, 6], color: ['#ffffff', GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** Petals drifting over the stream behind the menus. */
export const PETALS: ParticleDef = { look: 'leaf', count: 1, life: [5, 8], speed: [30, 60], angle: 250, spread: 40, area: 330, size: [15, 13], color: ['#ffd3e2', '#ffffff', '#ffe9a8'], pickColor: true, alpha: [0, 0.9, 0.9, 0], spin: [20, 70] };
