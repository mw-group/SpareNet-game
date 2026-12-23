// What every event looks like in particles: soft light, felt fluff, a little dust.
// Bright at the start, then drifting away; nothing flickers.
import type { ParticleDef } from '../../engine/api/fx';

export const HUE: Record<string, string> = { star: '#ffd25e', comet: '#7fe3f2', plum: '#ffb0c4', heart: '#ff8a78', gift: '#fff5e2' };

/** A star drops into the basket. */
export const caught = (color: string, power: number): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.4, size: [80, 150 + 20 * power], grow: 'out', sizeVary: 0, color: color, alpha: [0.6, 0], glow: true },
  { look: 'star', count: 5 + power, life: [0.45, 0.85], speed: [70, 200], angle: 90, spread: 170, drag: 1.8, gravity: 140, area: 24, size: [24, 0], color: ['#ffffff', color], spin: [30, 100], glow: true },
];
/** The light that flies back up to its place. */
export const flight = (color: string): ParticleDef => ({ look: 'soft', life: [0.25, 0.5], size: [24, 3], color: color, alpha: [0.6, 0], glow: true });
export const placed = (color: string): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.6, size: [30, 90], grow: 'out', sizeVary: 0, color: color, alpha: [0.7, 0], glow: true },
  { look: 'dot', count: 5, life: [0.4, 0.8], speed: [15, 50], drag: 1.5, size: [7, 0], color: '#ffffff', glow: true },
];
export const trail = (color: string): ParticleDef => ({ look: 'soft', life: [0.35, 0.6], size: [30, 4], area: 8, color: color, alpha: [0.4, 0], glow: true });
/** The tail of a stone: ember light that turns into smoke. */
export const tail = (size: number, cold: boolean): ParticleDef[] => [
  { look: 'soft', life: [0.3, 0.5], area: size * 0.2, size: [size * 1.1, size * 0.3], color: cold ? ['#dff6ff', '#7fb8e6'] : ['#ffcf7a', '#e8604c'], alpha: [0.45, 0], glow: true },
  { look: 'smoke', life: [0.5, 0.9], area: size * 0.25, size: [size * 0.5, size], color: cold ? '#cfe6f5' : '#5a5560', alpha: [0, 0.22, 0], spin: [10, 40] },
];
export const landed = (power: number, dust: string[]): ParticleDef[] => [
  { look: 'smoke', count: Math.round(4 + 3 * power), life: [0.6, 1.1], speed: [40, 130 * power], angle: 90, spread: 160, drag: 2.4, size: [36 * power, 84 * power], color: dust, pickColor: true, alpha: [0.5, 0.3, 0], spin: [10, 50] },
  { look: 'shard', count: Math.round(4 * power), life: [0.4, 0.7], speed: [120, 260 * power], angle: 90, spread: 110, gravity: 700, size: [15, 7], color: ['#4a4650', '#7a6a66'], pickColor: true, alpha: [1, 1, 0], spin: [90, 260] },
];
export const icy: ParticleDef[] = [
  { look: 'shard', count: 8, life: [0.4, 0.8], speed: [90, 240], angle: 90, spread: 140, gravity: 520, size: [18, 8], color: ['#eafaff', '#9ad0ee'], pickColor: true, alpha: [1, 0.9, 0], spin: [60, 200] },
  { look: 'soft', count: 1, life: 0.5, size: [70, 150], grow: 'out', sizeVary: 0, color: '#bfe8ff', alpha: [0.5, 0], glow: true },
];
export const flame: ParticleDef[] = [
  { look: 'soft', life: [0.45, 0.8], speed: [40, 110], angle: 90, spread: 24, area: 40, size: [46, 8], color: ['#ffe08a', '#ff8a4a', '#c8402f'], alpha: [0, 0.7, 0], glow: true },
  { look: 'smoke', life: [0.8, 1.3], speed: [40, 90], angle: 90, spread: 20, area: 34, size: [24, 60], color: '#4a4650', alpha: [0, 0.16, 0] },
];
export const faded = (color: string): ParticleDef => ({ look: 'dot', count: 6, life: [0.5, 0.9], speed: [20, 80], angle: 90, spread: 120, gravity: 60, size: [9, 2], color: color, alpha: [0.8, 0], glow: true });
export const rush: ParticleDef = { look: 'spark', life: [0.18, 0.32], speed: [10, 40], area: 50, size: [70, 26], color: '#fff5e2', alpha: [0.5, 0], glow: true };
export const through: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.45, size: [60, 190], grow: 'out', sizeVary: 0, color: '#ffe9a8', alpha: [0.8, 0], glow: true },
  { look: 'star', count: 8, life: [0.4, 0.8], speed: [100, 260], drag: 2, size: [20, 0], color: ['#ffffff', '#ffd25e'], spin: [40, 120], glow: true },
];
export const bumped: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.45, size: [120, 260], grow: 'out', sizeVary: 0, color: '#ff8a78', alpha: [0.55, 0], glow: true },
  { look: 'star', count: 7, life: [0.6, 1], speed: [90, 230], angle: 90, spread: 160, gravity: 360, size: [26, 10], color: ['#ffd25e', '#ff8a78'], pickColor: true, alpha: [1, 1, 0], spin: [60, 160] },
];
export const mended: ParticleDef = { look: 'soft', count: 10, life: [0.6, 1.1], speed: [30, 90], angle: 90, spread: 60, gravity: -60, area: 50, size: [24, 4], color: ['#ffe3d6', '#ff8a78'], alpha: [0, 0.9, 0], glow: true };
export const popped: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.35, size: [80, 160], grow: 'out', sizeVary: 0, color: '#ffffff', alpha: [0.7, 0], glow: true },
  { look: 'dot', count: 9, life: [0.35, 0.7], speed: [90, 220], drag: 2, size: [11, 2], color: ['#ffffff', '#ffc8d6'], glow: true },
];
/** The picture in the sky is whole. */
export const whole: ParticleDef = { look: 'star', count: [18, 22], life: [1.2, 2.2], speed: [30, 170], drag: 1, gravity: 40, area: 190, size: [26, 2], color: ['#ffffff', '#ffd25e'], alpha: [0, 1, 0], spin: [20, 80], glow: true };
/** What hangs in the air of each place, almost nothing. */
export const AIR: ParticleDef[] = [
  { look: 'soft', life: [5, 8], speed: [6, 18], area: 360, size: [8, 5], color: '#ffe3a3', alpha: [0, 0.4, 0.4, 0], glow: true },
  { look: 'soft', life: [5, 8], speed: [10, 24], angle: 0, spread: 40, area: 360, size: [7, 5], color: '#d9f0f2', alpha: [0, 0.3, 0.3, 0], glow: true },
  { look: 'soft', life: [6, 9], speed: [30, 55], angle: 262, spread: 24, area: 380, size: [11, 9], color: '#ffffff', alpha: [0, 0.6, 0.6, 0] },
  { look: 'soft', life: [6, 9], speed: [6, 18], area: 380, size: [10, 6], color: '#ffd9c8', alpha: [0, 0.4, 0.4, 0], glow: true },
];
