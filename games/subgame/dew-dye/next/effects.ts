// What every event in the garden looks like in particles: water in the colour of the drop, light, petals.
// The garden is bright, so only gold and white glow. Short bursts, nothing flickers.
import type { ParticleDef } from '../../../../engine/api/fx';
import { DEW } from './look';

/** A drop bursts: its water flies, a ring of light stays a moment. */
export const pop = (k: string): ParticleDef[] => {
  const [base, shade, light] = DEW[k];
  return [
    { look: 'ring', count: 1, life: 0.35, size: [40, 124], grow: 'out', sizeVary: 0, color: light, alpha: [0.9, 0] },
    { look: 'drop', count: [7, 9], life: [0.35, 0.65], speed: [110, 320], gravity: 760, area: 10, size: [20, 8], color: [light, base, shade], alpha: [1, 0.9, 0], face: 'flight' },
    { look: 'soft', count: 1, life: 0.2, size: [70, 100], sizeVary: 0, color: '#ffffff', alpha: [0.7, 0] },
  ];
};
/** Colour runs into a drop. */
export const dyed = (k: string): ParticleDef[] => [
  { look: 'smoke', count: 4, life: [0.35, 0.6], speed: [20, 70], area: 14, size: [30, 70], color: DEW[k][0], alpha: [0, 0.55, 0], spin: [6, 30] },
  { look: 'dot', count: 6, life: [0.3, 0.5], speed: [60, 160], drag: 2, size: [10, 3], color: [DEW[k][2], DEW[k][0]], alpha: [1, 0] },
];
/** Behind a flying shot. */
export const trail = (k: string): ParticleDef => ({ look: 'soft', life: [0.16, 0.28], size: [46, 8], color: [DEW[k][2], DEW[k][0]], alpha: [0.45, 0] });
/** The shot leaves the flower, or touches the edge. */
export const leaves: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.35, size: [50, 130], grow: 'out', sizeVary: 0, color: '#ffffff', alpha: [0.8, 0] },
  { look: 'dot', count: 6, life: [0.35, 0.6], speed: [60, 180], angle: 90, spread: 120, gravity: 200, size: [9, 3], color: ['#fff3bd', '#ffd447'], alpha: [1, 1, 0] },
];
export const edge: ParticleDef = { look: 'dot', count: 6, life: [0.25, 0.45], speed: [50, 170], gravity: 420, size: [10, 4], color: ['#ffffff', '#bfe6ee'], alpha: [1, 0] };
/** A ladybug opens its wings. */
export const awake: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.5, size: [80, 180], grow: 'out', sizeVary: 0, color: '#ffd76a', alpha: [0.7, 0], glow: true },
  { look: 'star', count: 6, life: [0.5, 0.9], speed: [50, 170], drag: 2, size: [24, 0], color: ['#ffffff', '#ffc93c'], spin: [30, 90] },
];
/** Behind a ladybug on its way to the others. */
export const gold: ParticleDef = { look: 'star', life: [0.4, 0.7], speed: [4, 24], size: [15, 3], color: ['#ffffff', '#ffc93c'], alpha: [0.9, 0], spin: [20, 80] };
/** An unused shot turns into points. */
export const spare: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.35, size: [60, 140], grow: 'out', sizeVary: 0, color: '#ffc93c', alpha: [0.6, 0] },
  { look: 'drop', count: 8, life: [0.5, 0.8], speed: [180, 400], angle: 90, spread: 90, gravity: 760, size: [18, 8], color: ['#f0605f', '#ffd447', '#4f97ea', '#57bd68'], pickColor: true, alpha: [1, 1, 0], face: 'flight' },
];
export const starLands: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.45, size: [110, 230], grow: 'out', sizeVary: 0, color: '#ffc93c', alpha: [0.7, 0] },
  { look: 'star', count: 6, life: [0.6, 1], speed: [50, 170], drag: 1.8, gravity: 90, size: [24, 0], color: ['#ffffff', '#ffc93c'], spin: [30, 90] },
];
/** Morning light in the air, and now and then a petal. */
export const motes: ParticleDef = { look: 'soft', life: [5, 8], speed: [4, 16], area: 340, size: [10, 8], color: '#fffbe0', alpha: [0, 0.6, 0.6, 0], glow: true };
export const petals: ParticleDef = { look: 'leaf', life: [8, 11], speed: [60, 100], angle: 262, spread: 36, area: 380, size: [22, 20], sizeVary: 0.35, color: ['#ffb7cf', '#ffd3e0', '#ffffff'], pickColor: true, alpha: [0, 0.9, 0.9, 0], spin: [14, 44], face: 'random' };
