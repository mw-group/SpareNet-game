// The effects of the slope, as data for the engine's particle module: powder snow, splinters, bell light.
// Everything is short and soft; the picture never shakes. The white pictures (w-…) are tinted here.
import type { ParticleDef } from '../../../engine/api/fx';

const SNOW = '#ffffff', BLUE = '#cfe2ff', GOLD = '#ffe08a';

/** Snow flies up: `size` 1 is a dent in the ball, 1.6 the ball breaking. */
export const powder = (size: number): ParticleDef[] => [
  { image: 'w-powder', count: 2, life: [0.4, 0.6], size: [70 * size, 210 * size], grow: 'out', area: 14 * size, color: [SNOW, BLUE], alpha: [0.95, 0.6, 0], spin: [5, 25] },
  { look: 'dot', count: [12 * size, 16 * size], life: [0.45, 0.85], speed: [130, 380], angle: 90, spread: 170, gravity: 800, size: [17, 7], color: [SNOW, BLUE], alpha: [1, 1, 0] },
  { image: 'w-flake', count: [4, 6], life: [0.8, 1.3], speed: [60, 190], drag: 1.6, gravity: 60, size: [24, 14], color: SNOW, alpha: [1, 0.9, 0], spin: [30, 120] },
];
/** Fluffy snow thrown to both sides while the ball grows. */
export const PLOUGH: ParticleDef[] = [
  { look: 'smoke', count: 1, life: [0.3, 0.5], speed: [50, 150], angle: 90, spread: 170, drag: 3, area: 26, size: [22, 60], color: SNOW, alpha: [0.8, 0.5, 0], spin: [10, 40] },
  { look: 'dot', count: 1, life: [0.3, 0.55], speed: [110, 260], angle: 90, spread: 130, area: 26, gravity: 700, size: [10, 5], color: SNOW, alpha: [1, 0.9, 0] },
];
/** A turn: the ball throws snow outwards, along `angle`. */
export const CURVE = (angle: number): ParticleDef[] => [
  { look: 'smoke', count: [1, 2], life: [0.28, 0.45], speed: [90, 230], angle, spread: 46, drag: 3, area: 12, size: [14, 44], color: SNOW, alpha: [0.7, 0.4, 0], spin: [10, 40] },
  { look: 'dot', count: [1, 2], life: [0.3, 0.5], speed: [150, 300], angle, spread: 50, area: 12, gravity: 600, size: [9, 4], color: SNOW, alpha: [1, 0.9, 0] },
];
/** The ball has reached a size at which it can do something else. */
export const SIZE = (bigger: boolean): ParticleDef[] => [
  { look: 'ring', count: 1, life: 0.6, size: bigger ? [110, 300] : [260, 90], grow: 'out', color: bigger ? '#fff3c4' : '#a9f0e2', alpha: [0.85, 0.5, 0], sizeVary: 0 },
  { image: 'w-glint', count: [6, 8], life: [0.4, 0.8], speed: [90, 230], drag: 2.2, size: [26, 6], color: [SNOW, bigger ? GOLD : '#a9f0e2'], alpha: [1, 0.9, 0], glow: true },
];
/** Behind the runners of the sledge. */
export const SLEDGE: ParticleDef[] = [{ look: 'smoke', count: 1, life: [0.25, 0.4], speed: [20, 60], angle: 100, spread: 120, area: 16, size: [8, 26], color: SNOW, alpha: [0.6, 0.35, 0], spin: [10, 40] }];
/** Snow falls from a tree that the ground shook. */
export const SHED: ParticleDef[] = [{ look: 'smoke', count: [4, 5], life: [0.5, 0.9], speed: [20, 70], angle: 270, spread: 80, area: 26, gravity: 160, size: [14, 34], color: SNOW, alpha: [0.8, 0.5, 0], spin: [10, 40] }];
/** Warm stones melt the ball. */
export const STEAM: ParticleDef[] = [
  { look: 'smoke', count: 1, life: [0.5, 0.9], speed: [40, 90], angle: 90, spread: 60, area: 34, size: [24, 70], color: '#fff4e6', alpha: [0, 0.55, 0], spin: [8, 30] },
];
const splinters = (colors: string[]): ParticleDef[] => [
  { image: 'w-powder', count: 1, life: 0.45, size: [90, 230], grow: 'out', color: SNOW, alpha: [0.8, 0.45, 0], spin: 15 },
  { look: 'shard', count: [12, 15], life: [0.5, 0.9], speed: [170, 460], angle: 90, spread: 190, gravity: 800, area: 36, size: [27, 14], color: colors, pickColor: true, alpha: [1, 1, 0], spin: [120, 420] },
];
export const WOOD: ParticleDef[] = splinters(['#d39a5b', '#a8713c', '#f0c78c']);
export const ICE: ParticleDef[] = [...splinters(['#a8dcfd', '#ffffff', '#7cc4f5']), { image: 'w-glint', count: [6, 8], life: [0.4, 0.8], speed: [90, 260], drag: 1.5, size: [28, 6], color: [SNOW, '#a8dcfd'], alpha: [1, 0.9, 0], glow: true }];
/** A bell rings: `gold` ones shine wider. */
export const ring = (gold: boolean): ParticleDef[] => [
  { look: 'ring', count: 1, life: 0.4, size: [24, gold ? 190 : 110], grow: 'out', color: gold ? '#ffb3c6' : GOLD, alpha: [0.8, 0], sizeVary: 0 },
  { image: 'w-glint', count: gold ? [9, 11] : [4, 5], life: [0.35, 0.7], speed: [70, gold ? 260 : 170], drag: 2.2, gravity: -70, size: [gold ? 32 : 24, 6], color: [SNOW, gold ? '#ffb3c6' : GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** The snowman gets the body he asked for. */
export const CHEER: ParticleDef[] = [
  { look: 'paper', count: [32, 38], life: [1.6, 2.6], speed: [260, 640], angle: 90, spread: 110, drag: 1.7, gravity: 380, area: 50, size: [17, 14], color: ['#e4593f', '#ffd257', '#56c8b4', '#7cc4f5', '#ffffff'], pickColor: true, alpha: [1, 1, 1, 0], spin: [120, 380] },
  { image: 'w-glint', count: [8, 10], life: [0.8, 1.4], speed: [90, 300], drag: 1.6, size: [40, 8], color: [SNOW, GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** A star is won. */
export const STAR: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.35, size: [50, 130], color: [SNOW, GOLD], alpha: [0.7, 0], glow: true, sizeVary: 0 },
  { image: 'w-glint', count: [6, 8], life: [0.4, 0.8], speed: [80, 220], drag: 2.2, size: [28, 6], color: [SNOW, GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** Snow falling behind the menus. */
export const FALL: ParticleDef[] = [
  { image: 'w-flake', count: 1, life: [9, 13], speed: [55, 95], angle: 268, spread: 24, area: 330, size: [20, 20], sizeVary: 0.5, color: SNOW, alpha: [0, 0.9, 0.9, 0.9, 0], spin: [10, 40] },
  { look: 'soft', count: 1, life: [9, 13], speed: [45, 80], angle: 272, spread: 24, area: 330, size: [9, 9], sizeVary: 0.5, color: SNOW, alpha: [0, 0.9, 0.9, 0.9, 0] },
];
