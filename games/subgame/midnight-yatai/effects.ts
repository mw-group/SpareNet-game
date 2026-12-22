// What every event of the stall looks like in particles. What each one should feel like: style.md.
// Short, small and bright at the start, then falling or drifting away; nothing flickers.
import type { ParticleDef } from '../../../engine/api/fx';

const EMBERS = ['#fff3c4', '#ffc65a', '#ff8a2e', '#b8371c'];

/** Three in a row: a drop of juice and a breath of steam. */
export const juice = (color: string, count: number): ParticleDef[] => [
  { look: 'drop', count: count, life: [0.28, 0.5], speed: [90, 270], drag: 1.2, gravity: 760, area: 12, size: [17, 5], color: color, alpha: [0.95, 0.9, 0], face: 'flight' },
  { look: 'soft', count: 1, life: 0.22, size: [70, 96], color: color, alpha: [0.5, 0], sizeVary: 0, glow: true },
];

export const steam = (count: number, size: number): ParticleDef => (
  { image: 'p-steam', count: count, life: [0.7, 1.2], speed: [16, 46], angle: 90, spread: 50, gravity: -30, area: 14, size: [size * 0.5, size], alpha: [0, 0.34, 0.18, 0], face: 'random', spin: [4, 14] }
);

/** A chain: sparks from a fire that burns higher with every beat. */
export const chain = (beat: number): ParticleDef => (
  { look: 'dot', count: Math.min(3 + beat, 8), life: [0.45, 0.9], speed: [40, 150], angle: 90, spread: 110, drag: 1.4, gravity: -110, area: 20, size: [9, 2], color: beat > 3 ? ['#ffd98a', '#ff7a2e', '#b8371c'] : ['#fff3c4', '#ffc65a', '#ff8a2e'], glow: true }
);

/** The whole board warms up for a moment. */
export const warmth: ParticleDef = { look: 'soft', count: 1, life: 0.7, size: [820, 980], sizeVary: 0, color: '#ff8a2e', alpha: [0, 0.32, 0], glow: true };

/** A skewer: one thin streak along the line, and what its two ends leave behind. */
export const streak = (length: number, across: boolean): ParticleDef[] => [
  { look: 'spark', count: 1, life: 0.34, speed: 1, angle: across ? 0 : 90, spread: 0, size: [length * 0.7, length * 1.25], grow: 'out', sizeVary: 0, color: ['#ffffff', '#ffd98a'], alpha: [0.95, 0.7, 0], face: 'flight', glow: true },
];
export const afterglow: ParticleDef[] = [
  { look: 'soft', life: [0.18, 0.3], size: [54, 10], color: ['#fff3c4', '#ff9d3a'], alpha: [0.75, 0], glow: true },
  { look: 'dot', life: [0.35, 0.7], speed: [10, 80], gravity: 160, area: 14, size: [10, 2], color: EMBERS, glow: true },
];

/** Charcoal bursting: one wave of heat, coals flying up, a last wisp of smoke. */
export const coals = (reach: number): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.3, size: [reach, reach * 1.9], grow: 'out', sizeVary: 0, color: ['#fff3c4', '#ff9d3a'], alpha: [0.85, 0], glow: true },
  { look: 'ring', count: 1, life: 0.45, size: [reach * 0.5, reach * 2.3], grow: 'out', sizeVary: 0, color: ['#ffd98a', '#ff7a2e'], alpha: [0.8, 0], glow: true },
  { look: 'shard', count: [10, 13], life: [0.4, 0.75], speed: [160, reach * 3], drag: 2.2, gravity: 620, size: [20, 8], color: ['#ffb04a', '#7a2a18', '#2b1c1a'], spin: [120, 360] },
  { look: 'dot', count: [16, 22], life: [0.6, 1.2], speed: [60, reach * 2.2], drag: 2.4, gravity: -140, area: 20, size: [11, 2], color: EMBERS, glow: true },
  { look: 'smoke', count: 3, life: [0.9, 1.3], speed: [20, 50], angle: 90, spread: 50, gravity: -30, area: 18, size: [50, 120], color: '#4a3b38', alpha: [0, 0.32, 0], spin: [6, 20], delay: 0.15 },
];

/** The lid comes off the pot. */
export const lid: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.35, size: [90, 240], sizeVary: 0, color: ['#fff3c4', '#ffb648'], alpha: [0.8, 0], glow: true },
  { image: 'p-steam', count: 7, life: [0.8, 1.4], speed: [40, 150], angle: 90, spread: 130, drag: 1.4, gravity: -50, area: 24, size: [60, 170], alpha: [0, 0.32, 0.18, 0], face: 'random', spin: [4, 16] },
];
/** A light that runs from the pot to an ingredient. */
export const thread: ParticleDef = { look: 'soft', life: [0.22, 0.36], size: [20, 3], color: ['#ffffff', '#ffc65a'], alpha: [0.85, 0], glow: true };

export const iceBreak: ParticleDef[] = [
  { image: 'p-ice', count: [5, 7], life: [0.4, 0.65], speed: [90, 260], angle: 90, spread: 200, gravity: 950, area: 20, size: [30, 18], alpha: [1, 1, 0], spin: [80, 260] },
  { look: 'smoke', count: 2, life: [0.45, 0.7], speed: [10, 40], area: 16, size: [50, 96], color: '#d8f1ff', alpha: [0, 0.35, 0] },
];
export const crateBreak: ParticleDef[] = [
  { image: 'p-wood', count: [6, 8], life: [0.4, 0.7], speed: [120, 330], angle: 90, spread: 180, gravity: 1000, area: 20, size: [34, 24], alpha: [1, 1, 0], spin: [120, 360] },
  { look: 'smoke', count: 3, life: [0.4, 0.7], speed: [20, 70], area: 18, drag: 2, size: [40, 88], color: '#c9a878', alpha: [0, 0.4, 0] },
];

/** A special ingredient appears, or an order is complete. */
export const bloom: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.4, size: [40, 150], grow: 'out', sizeVary: 0, color: '#ffd98a', alpha: [0.8, 0], glow: true },
  { look: 'star', count: [5, 7], life: [0.4, 0.7], speed: [60, 190], drag: 2.6, size: [24, 0], color: ['#ffffff', '#ffc65a'], spin: [30, 110], glow: true },
];
/** The warm light behind an ingredient on its way to the order. */
export const wake: ParticleDef = { look: 'soft', life: [0.18, 0.3], size: [46, 8], color: ['#ffe3a3', '#ff9d3a'], alpha: [0.38, 0], glow: true };
export const arrive: ParticleDef = { look: 'star', count: 3, life: [0.3, 0.5], speed: [50, 130], drag: 2.4, size: [20, 0], color: ['#ffffff', '#ffc65a'], spin: [30, 110], glow: true };

/** A won star lands. */
export const starLands: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.45, size: [120, 260], grow: 'out', sizeVary: 0, color: '#ffb648', alpha: [0.75, 0], glow: true },
  { look: 'spark', count: 10, life: [0.3, 0.5], speed: [200, 420], drag: 3, size: [24, 8], color: ['#ffffff', '#ffc65a'], face: 'flight', glow: true },
  { look: 'star', count: 6, life: [0.6, 1], speed: [50, 170], drag: 1.8, gravity: 90, size: [24, 0], color: ['#ffffff', '#ffd98a'], spin: [30, 90], glow: true },
];
/** Light around a burning lantern: overlapping slow swells, so it never flickers. */
export const lamplight: ParticleDef = { look: 'soft', life: 5, size: [250, 270], sizeVary: 0, color: '#ff8a3a', alpha: [0, 0.2, 0.2, 0], glow: true };

/** Cherry petals crossing the night. Emitted along the top edge. */
export const petals: ParticleDef = { image: 'p-petal', life: [4, 6], speed: [70, 130], angle: 255, spread: 40, area: 380, size: [30, 24], alpha: [0, 1, 1, 0], spin: [20, 70], face: 'random' };
