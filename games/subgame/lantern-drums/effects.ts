// The effects of the evening as data for the engine's particle module: warm light, never a flash over the whole picture.
import type { ParticleDef } from '../../../engine/api/fx';

/** A lantern catches light in its ring. */
export const lit = (color: string, perfect: boolean, size = 1): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.28, size: [70 * size, 150 * size], grow: 'out', color, alpha: [0.7, 0], glow: true, sizeVary: 0 },
  ...(perfect ? [
    { look: 'ring', count: 1, life: 0.34, size: [70 * size, 170 * size], grow: 'out', color: '#fff0b8', alpha: [0.9, 0], sizeVary: 0 } as ParticleDef,
    { look: 'dot', count: [6, 9], life: [0.35, 0.7], speed: [90 * size, 260 * size], drag: 2.4, gravity: -60, size: [9 * size, 2], color: ['#ffffff', color], alpha: [1, 0.8, 0], glow: true } as ParticleDef,
  ] : []),
];
/** The skin of the drum answers. */
export const thump = (size: number): ParticleDef[] => [{ look: 'ring', count: 1, life: 0.26, size: [60 * size, 210 * size], grow: 'out', color: '#ffe7b0', alpha: [0.35, 0], sizeVary: 0 }];
/** Fifty in a row: sparks rise from the lane. */
export const STREAK: ParticleDef[] = [{ look: 'dot', count: 26, life: [0.9, 1.7], speed: [80, 300], angle: 90, spread: 70, drag: 1.2, gravity: -40, area: 90, size: [10, 3], color: ['#fff3c0', '#ffb54d', '#ff8a5c'], pickColor: true, alpha: [0, 1, 0.8, 0], glow: true }];
/** Embers over the stalls. */
export const AIR: ParticleDef[] = [{ look: 'soft', count: 1, life: [5, 9], speed: [8, 24], angle: 90, spread: 50, area: 420, size: [7, 5], sizeVary: 0.5, color: '#ffc27a', alpha: [0, 0.5, 0.4, 0], glow: true }];
/** Everything is lit. */
export const FEAST: ParticleDef[] = [{ look: 'paper', count: 54, life: [2, 3.4], speed: [200, 700], angle: 90, spread: 120, drag: 1.6, gravity: 300, area: 80, size: [16, 13], color: ['#d8452c', '#ffd257', '#8df0ff', '#ff9fc0', '#ffffff'], pickColor: true, alpha: [1, 1, 1, 0], spin: [90, 300] }];
