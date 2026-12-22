// What every event of a duel looks like in particles: paper, glue, ink and a little gold.
// Short, small and bright at the start, then falling or drifting away; nothing flickers.
import type { ParticleDef } from '../../../../engine/api/fx';

const PAPER = ['#fffaf0', '#f1e6cf', '#dfe8f7'];

/** A sheet opens into an animal. */
export const unfold: ParticleDef[] = [
  { look: 'paper', count: [7, 9], life: [0.5, 0.9], speed: [90, 260], drag: 2.2, gravity: 320, area: 40, size: [16, 10], color: PAPER, pickColor: true, alpha: [1, 1, 0], spin: [60, 200] },
  { look: 'smoke', count: 3, life: [0.35, 0.6], speed: [20, 70], area: 40, size: [50, 100], color: '#fff3dc', alpha: [0, 0.3, 0] },
];
/** One more fold: gold runs along the crease. */
export const crease: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.4, size: [110, 200], grow: 'out', sizeVary: 0, color: '#ffc857', alpha: [0.55, 0], glow: true },
  { look: 'star', count: [5, 7], life: [0.45, 0.8], speed: [40, 150], angle: 90, spread: 200, drag: 1.8, area: 30, size: [22, 0], color: ['#ffffff', '#ffc857'], spin: [30, 100], glow: true },
];
/** The dart and what it leaves in the air. */
export const flight: ParticleDef = { look: 'soft', life: [0.16, 0.28], size: [26, 4], color: '#dfe8ff', alpha: [0.5, 0], glow: true };
/** A blow against the enemy. `power` grows from 1 to about 2 with the damage. */
export const blow = (power: number): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.2, size: [90 * power, 170 * power], grow: 'out', sizeVary: 0, color: ['#ffffff', '#ffd98a'], alpha: [0.75, 0], glow: true },
  { look: 'spark', count: Math.round(6 * power), life: [0.2, 0.38], speed: [220 * power, 420 * power], drag: 3, size: [34, 10], color: ['#ffffff', '#ffc857'], face: 'flight', glow: true },
  { look: 'paper', count: Math.round(5 * power), life: [0.5, 0.9], speed: [120, 300 * power], drag: 1.6, gravity: 520, size: [15, 9], color: PAPER, pickColor: true, alpha: [1, 1, 0], spin: [80, 260] },
];
/** Stopped by a shield. */
export const stopped: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.35, size: [60, 150], grow: 'out', sizeVary: 0, color: '#a9c8ff', alpha: [0.8, 0], glow: true },
  { look: 'spark', count: 6, life: [0.18, 0.32], speed: [160, 320], drag: 3, size: [24, 8], color: ['#ffffff', '#7aa7f0'], face: 'flight', glow: true },
];
export const guard: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.45, size: [60, 130], grow: 'out', sizeVary: 0, color: '#7aa7f0', alpha: [0.6, 0], glow: true },
  { look: 'dot', count: 6, life: [0.4, 0.7], speed: [20, 70], angle: 90, spread: 70, gravity: -60, area: 24, size: [9, 2], color: '#cfe0ff', glow: true },
];
export const mend: ParticleDef = { look: 'soft', count: [7, 9], life: [0.6, 1], speed: [30, 90], angle: 90, spread: 50, gravity: -50, area: 60, size: [22, 4], color: ['#e6ffd9', '#7fd08a'], alpha: [0, 0.85, 0], glow: true };
/** Paper that is hit, and paper that is torn to pieces. */
export const scraps = (colors: string[], count: number): ParticleDef => (
  { look: 'paper', count: count, life: [0.45, 0.85], speed: [80, 280], drag: 1.4, gravity: 620, area: 40, size: [18, 11], color: colors, pickColor: true, alpha: [1, 1, 0], spin: [80, 260] }
);
export const torn: ParticleDef[] = [
  scraps(PAPER, 22),
  { look: 'smoke', count: 4, life: [0.4, 0.7], speed: [20, 60], area: 50, size: [60, 120], color: '#fff3dc', alpha: [0, 0.3, 0] },
];
/** The player's own heart is hit. */
export const hurt: ParticleDef[] = [
  scraps(['#e0564a', '#a82f28'], 10),
  { look: 'soft', count: 1, life: 0.4, size: [120, 260], grow: 'out', sizeVary: 0, color: '#ff5a48', alpha: [0.5, 0], glow: true },
];
export const glue: ParticleDef = { look: 'drop', count: [8, 10], life: [0.4, 0.7], speed: [60, 190], gravity: 420, area: 30, size: [20, 12], color: '#fff3dc', alpha: [0.95, 0.9, 0], face: 'flight' };
export const wind: ParticleDef[] = [
  { look: 'spark', count: 7, life: [0.35, 0.6], speed: [260, 460], angle: 200, spread: 40, area: 90, size: [80, 40], color: '#a7dcd2', alpha: [0, 0.7, 0], face: 'flight', glow: true },
  scraps(PAPER, 5),
];
/** The enemy grows stronger. */
export const heat: ParticleDef = { look: 'dot', count: [12, 15], life: [0.6, 1.1], speed: [50, 170], angle: 90, spread: 80, drag: 1.2, gravity: -90, area: 60, size: [11, 2], color: ['#fff3c4', '#ff9d3a', '#c8342a'], glow: true };
export const soak: ParticleDef = { look: 'drop', count: 7, life: [0.35, 0.6], speed: [60, 170], angle: 90, spread: 140, gravity: 700, area: 20, size: [15, 7], color: '#8fc4f0', alpha: [0.95, 0.9, 0], face: 'flight' };
/** The blade of the scissors: one clean line. */
export const slash: ParticleDef = { look: 'spark', count: 1, life: 0.35, speed: 1, angle: 40, spread: 0, size: [250, 330], grow: 'out', sizeVary: 0, color: '#ffffff', alpha: [1, 0.6, 0], face: 'flight', glow: true };

/** A battle is won: coloured paper falls slowly past the lamp. */
export const confetti: ParticleDef = { look: 'paper', count: [16, 20], life: [1.3, 2.2], speed: [180, 460], angle: 90, spread: 130, drag: 1.7, gravity: 260, size: [18, 13], color: ['#e8503f', '#ffc857', '#4f8be0', '#5fb87a', '#fffaf0'], pickColor: true, alpha: [1, 1, 0], spin: [60, 220] };
/** Dust that hangs in the lamp light, almost nothing. */
export const motes: ParticleDef = { look: 'soft', life: [5, 8], speed: [4, 14], area: 330, size: [7, 5], color: '#ffe3a3', alpha: [0, 0.4, 0.4, 0], glow: true };
