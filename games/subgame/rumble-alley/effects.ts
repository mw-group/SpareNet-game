// The effects of the alley, as data for the engine's particle module. Short and soft; the picture never shakes.
import type { ParticleDef } from '../../../engine/api/fx';

const WHITE = '#ffffff', GOLD = '#ffe08a';

/** The light that follows the finger while it swipes. */
export const SWIPE: ParticleDef[] = [{ look: 'soft', count: 1, life: 0.45, size: [44, 14], color: [WHITE, GOLD], alpha: [0.55, 0], glow: true, sizeVary: 0 }];
/** Ball or pin knocks against a pin: `size` 0.3 is a touch, 1 the ball breaking into the full rack. */
export const knock = (size: number): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.22, size: [60 * size, 150 * size], grow: 'out', color: [WHITE, GOLD], alpha: [0.75 * size, 0], glow: true, sizeVary: 0 },
  { look: 'shard', count: [Math.round(2 * size), Math.round(8 * size)], life: [0.35, 0.65], speed: [120 * size, 420 * size], angle: 90, spread: 200, gravity: 700, size: [13, 6], color: ['#fffaf0', '#e8c48a', '#d8332e'], pickColor: true, alpha: [1, 1, 0], spin: [120, 420] },
];
/** Dust where the ball touches down or falls into the gutter. */
export const DUST: ParticleDef[] = [{ look: 'smoke', count: [3, 4], life: [0.35, 0.6], speed: [30, 90], angle: 90, spread: 170, drag: 2.5, area: 16, size: [18, 52], color: '#fff1d8', alpha: [0.45, 0.25, 0], spin: [10, 40] }];
/** All ten: light and paper from the pins. `n` is how many strikes in a row. */
export const strike = (n: number): ParticleDef[] => [
  { look: 'ring', count: 1, life: 0.7, size: [90, 520], grow: 'out', color: GOLD, alpha: [0.9, 0.4, 0], sizeVary: 0 },
  { look: 'soft', count: 1, life: 0.6, size: [160, 520], grow: 'out', color: [WHITE, GOLD], alpha: [0.7, 0], glow: true, sizeVary: 0 },
  { look: 'paper', count: 24 + Math.min(4, n) * 9, life: [1.4, 2.5], speed: [260, 760], angle: 90, spread: 130, drag: 1.7, gravity: 420, area: 50, size: [18, 14], color: ['#e4493f', '#ffd257', '#35b3ad', '#8a63d0', '#ffffff'], pickColor: true, alpha: [1, 1, 1, 0], spin: [120, 380] },
];
export const SPARE: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.55, size: [70, 320], grow: 'out', color: '#a9f0e2', alpha: [0.85, 0.4, 0], sizeVary: 0 },
  { look: 'paper', count: 16, life: [1.1, 1.8], speed: [200, 520], angle: 90, spread: 120, drag: 1.8, gravity: 420, area: 40, size: [15, 12], color: ['#35b3ad', '#ffffff', '#ffd257'], pickColor: true, alpha: [1, 1, 0], spin: [120, 380] },
];
/** A total or a winner lights up. */
export const SHINE: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.4, size: [60, 170], color: [WHITE, GOLD], alpha: [0.7, 0], glow: true, sizeVary: 0 },
  { look: 'dot', count: [8, 11], life: [0.4, 0.8], speed: [80, 240], drag: 2.2, size: [10, 3], color: [WHITE, GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** What floats in the air of each place: warm dust, snow, sparks, pollen. */
export const AIR: ParticleDef[][] = ['#ffe2ad', '#e6fbff', '#ffd9a0', '#fff6cf'].map((color, i) => [
  { look: i === 1 ? 'dot' : 'soft', count: 1, life: [6, 10], speed: [8, i === 1 ? 46 : 22], angle: i === 1 ? 268 : 90, spread: 60, area: 300, size: [i === 1 ? 6 : 10, i === 1 ? 6 : 8], sizeVary: 0.5, color, alpha: [0, 0.55, 0.55, 0] },
]);
