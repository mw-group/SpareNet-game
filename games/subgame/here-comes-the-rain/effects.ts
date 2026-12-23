// The effects on the roof, as data for the engine's particle module: drops, steam, wind, coins.
// Everything is short and soft; nothing shakes. The white pictures (w-…) are tinted here.
import type { Color } from '../../../engine/api/core';
import type { ParticleDef } from '../../../engine/api/fx';

const GOLD = '#ffe08a';

/** Water bursts, in its own colour. `size` 1 is a drop, 2.4 the storm. */
export const burst = (color: Color, size = 1): ParticleDef[] => [
  { image: 'w-splash', count: 1, life: 0.34, size: [26 * size, 62 * size], grow: 'out', color: ['#ffffff', color], alpha: [0.95, 0.75, 0], sizeVary: 0.1 },
  { image: 'w-drop', count: [5 * size, 6 * size], life: [0.3, 0.6], speed: [70 * size, 170 * size], angle: 90, spread: 220, gravity: 420, size: [11, 6], color: ['#ffffff', color], alpha: [1, 0.9, 0] },
];
/** The town gets wet. */
export const FLOOD: ParticleDef[] = [
  { image: 'w-foam', count: 1, life: 0.6, size: [60, 170], grow: 'out', color: '#cfeaff', alpha: [0.85, 0.5, 0], spin: 20, sizeVary: 0 },
  { image: 'w-splash', count: 1, life: 0.45, size: [70, 150], grow: 'out', color: ['#ffffff', '#7fc4f0'], alpha: [0.95, 0.8, 0], sizeVary: 0 },
  { image: 'w-drop', count: [10, 12], life: [0.4, 0.8], speed: [130, 300], angle: 90, spread: 150, gravity: 600, size: [15, 8], color: ['#ffffff', '#7fc4f0'], alpha: [1, 0.9, 0] },
];
/** An umbrella strikes: a quick bright line from the tool to the drop. */
export const strike = (angle: number, far: number): ParticleDef[] => [
  { look: 'spark', count: 1, life: 0.12, speed: Math.max(60, far) / 0.12, angle, spread: 0, size: [52, 40], sizeVary: 0, color: ['#ffffff', '#ffd2b8'], alpha: [0.9, 0.9, 0.3], face: 'flight', glow: true },
];
export const TOUCH: ParticleDef[] = [{ look: 'ring', count: 1, life: 0.2, size: [10, 40], grow: 'out', color: '#ffffff', alpha: [0.8, 0], sizeVary: 0 }];
/** The stove breathes out, as wide as it reaches. */
export const heat = (radius: number): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.45, size: [radius * 0.8, radius * 2.3], grow: 'out', color: ['#ffd08a', '#ff7a35'], alpha: [0.5, 0.3, 0], glow: true, sizeVary: 0 },
  { look: 'ring', count: 1, life: 0.42, size: [radius * 0.6, radius * 2.05], grow: 'out', color: '#ff9a4a', alpha: [0.75, 0], sizeVary: 0 },
];
export const STEAM: ParticleDef[] = [{ image: 'w-steam', count: 1, life: [0.7, 1.1], speed: [26, 52], angle: 90, spread: 40, area: 10, size: [16, 44], color: '#ffffff', alpha: [0, 0.65, 0], spin: [5, 20] }];
/** The fan blows along `angle`. */
export const gust = (angle: number): ParticleDef[] => [
  { image: 'w-gust', count: 3, life: [0.35, 0.5], speed: [210, 330], angle, spread: 16, area: 20, size: [34, 66], color: '#eaffff', alpha: [0, 0.85, 0], face: 'flight' },
  { look: 'soft', count: [3, 4], life: [0.3, 0.45], speed: [180, 340], angle, spread: 24, area: 18, size: [9, 4], color: '#eaffff', alpha: [0.8, 0.6, 0] },
];
/** A tool is set down, a gate turns. */
export const PLACE: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.35, size: [24, 92], grow: 'out', color: '#fff4dc', alpha: [0.8, 0], sizeVary: 0 },
  { look: 'smoke', count: [4, 5], life: [0.3, 0.5], speed: [40, 110], drag: 4, area: 12, size: [14, 32], color: '#e9dfd0', alpha: [0.5, 0.3, 0], spin: [10, 40] },
];
export const GAIN: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.35, size: [30, 110], color: ['#ffffff', GOLD], alpha: [0.7, 0], glow: true, sizeVary: 0 },
  { image: 'w-glint', count: [7, 9], life: [0.4, 0.8], speed: [60, 170], drag: 2, gravity: -60, size: [24, 6], color: ['#ffffff', GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** The wheel pays. */
export const COIN: ParticleDef[] = [
  { image: 'ic-coin', count: [2, 3], life: [0.5, 0.7], speed: [120, 200], angle: 90, spread: 60, gravity: 420, size: [18, 14], alpha: [1, 1, 0], spin: [60, 200] },
  { image: 'w-glint', count: 3, life: [0.3, 0.6], speed: [40, 110], drag: 2, size: [20, 5], color: ['#ffffff', GOLD], alpha: [1, 0.8, 0], glow: true },
];
export const WIN: ParticleDef[] = [
  { look: 'paper', count: [40, 46], life: [1.6, 2.6], speed: [240, 560], angle: 90, spread: 130, drag: 1.7, gravity: 340, area: 60, size: [15, 12], color: ['#ffce4a', '#7fe0a0', '#e8604c', '#5cc0f2', '#ffffff'], pickColor: true, alpha: [1, 1, 1, 0], spin: [120, 380] },
  { image: 'w-glint', count: [8, 10], life: [0.7, 1.3], speed: [80, 260], drag: 1.6, size: [36, 8], color: ['#ffffff', GOLD], alpha: [1, 0.9, 0], glow: true },
];
/** A star lands on the result. */
export const STAR: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.35, size: [50, 130], color: ['#ffffff', GOLD], alpha: [0.7, 0], glow: true, sizeVary: 0 },
  { image: 'w-glint', count: [6, 8], life: [0.4, 0.8], speed: [80, 220], drag: 2.2, size: [28, 6], color: ['#ffffff', GOLD], alpha: [1, 0.9, 0], glow: true },
];

// ───────── what stands on the roof ─────────

/** A chimney that is ready smokes a little. */
export const SMOKE: ParticleDef[] = [{ image: 'w-steam', life: [1.4, 2], speed: [14, 24], angle: 80, spread: 24, area: 3, size: [10, 34], color: '#f1e9e2', alpha: [0, 0.42, 0], spin: [4, 14] }];
/** Its one big breath. */
export const PUFF: ParticleDef[] = [
  { image: 'w-steam', count: [12, 14], life: [0.8, 1.3], speed: [90, 230], drag: 1.6, area: 10, size: [26, 84], color: ['#fff3e2', '#ffd9b0'], alpha: [0.2, 0.62, 0], spin: [5, 25] },
  { look: 'ring', count: 1, life: 0.6, size: [60, 380], grow: 'out', color: '#ffc58a', alpha: [0.6, 0], sizeVary: 0 },
];
/** The roof window opens and light falls over the tools. */
export const LIGHT = (radius: number): ParticleDef[] => [
  { look: 'soft', count: 1, life: 1.1, size: [radius * 0.8, radius * 2.4], grow: 'out', color: ['#fff2c0', GOLD], alpha: [0.5, 0.35, 0], glow: true, sizeVary: 0 },
  { image: 'w-glint', count: [8, 10], life: [0.7, 1.2], speed: [60, 170], drag: 1.4, size: [24, 6], color: ['#ffffff', GOLD], alpha: [0, 1, 0], glow: true },
];
/** The cat's paw. */
export const SWIPE: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.3, size: [20, 84], grow: 'out', color: '#ffffff', alpha: [0.85, 0], sizeVary: 0 },
  { look: 'spark', count: 3, life: 0.2, speed: [260, 330], angle: 200, spread: 50, size: [46, 26], color: '#ffffff', alpha: [0.9, 0], face: 'flight' },
];
/** The plant drinks. */
export const LEAVES: ParticleDef[] = [{ look: 'paper', count: [7, 9], life: [0.6, 1], speed: [60, 150], drag: 2, gravity: 120, size: [11, 8], color: ['#6fbf5a', '#93d673', '#ff9ec0'], pickColor: true, alpha: [1, 1, 0], spin: [60, 200] }];

// ───────── answers to what the player and the tools do ─────────

/** One drop flies from the water into the sponge. */
export const suck = (angle: number, far: number, color: Color): ParticleDef[] => [{ image: 'w-drop', count: 1, life: 0.3, speed: far / 0.3, angle, spread: 0, area: 4, size: [12, 6], color: ['#ffffff', color], alpha: [0.9, 0.9, 0.2] }];
/** A coin for water that was dried. */
export const PAID: ParticleDef[] = [{ image: 'ic-coin', count: 1, life: 0.6, speed: 60, angle: 90, spread: 0, drag: 1.2, size: [15, 13], sizeVary: 0, alpha: [0, 1, 0] }];
/** A tool goes back into the box. */
export const SOLD: ParticleDef[] = [
  { look: 'smoke', count: [7, 8], life: [0.35, 0.6], speed: [40, 120], drag: 3, area: 14, size: [20, 44], color: '#f3ead9', alpha: [0.6, 0.35, 0], spin: [10, 40] },
  { image: 'ic-coin', count: [4, 5], life: [0.5, 0.75], speed: [120, 210], angle: 90, spread: 70, gravity: 420, size: [18, 14], alpha: [1, 1, 0], spin: [60, 200] },
];
/** It does not fit here, or the coins are not enough. */
export const CANNOT: ParticleDef[] = [{ look: 'ring', count: 1, life: 0.4, size: [62, 40], color: '#ff7b6b', alpha: [0.9, 0.7, 0], sizeVary: 0 }];
/** A cloud lets go of a drop. */
export const POUR: ParticleDef[] = [{ image: 'w-drop', count: [2, 3], life: [0.25, 0.4], speed: [30, 80], angle: -90, spread: 90, area: 12, gravity: 200, size: [10, 6], color: ['#ffffff', '#9fd4f2'], alpha: [0.9, 0.7, 0] }];
/** The rain is over and the sun comes out. */
export const SUNNY: ParticleDef[] = [{ look: 'soft', count: 1, life: 1.8, size: [120, 620], grow: 'out', color: ['#fff6d0', GOLD], alpha: [0, 0.5, 0.3, 0], glow: true, sizeVary: 0 }];
