// The effects as data for the engine's particle module: light that swells and sinks, never a flash over the picture.
import type { ParticleDef } from '../../../engine/api/fx';
import type { Grade } from './judge';

/** An arrow pressed. */
export const spark = (color: string): ParticleDef[] => [{ look: 'soft', count: 1, life: 0.3, size: [50, 96], grow: 'out', color, alpha: [0.65, 0], glow: true, sizeVary: 0 }];
const wave = (color: string, size: number, alpha: number): ParticleDef => ({ look: 'ring', count: 1, life: 0.45, size: [40, size], grow: 'out', color, alpha: [alpha, 0], sizeVary: 0 });
/** The strike. */
export const SWELL: Record<Exclude<Grade, 'miss'>, ParticleDef[]> = {
  perfect: [wave('#ffffff', 170, 0.9), wave('#ff4fae', 260, 0.6), { look: 'dot', count: [12, 16], life: [0.5, 0.95], speed: [120, 330], angle: 90, spread: 150, drag: 2.2, gravity: -40, size: [9, 2], color: ['#ffffff', '#35f0ff', '#ff4fae'], pickColor: true, alpha: [1, 0.9, 0], glow: true }],
  good: [wave('#7df5c4', 150, 0.7)],
  fair: [wave('#b7a6ff', 110, 0.5)],
};
/** Slow specks in the air over the roof. */
export const AIR: ParticleDef[] = [{ look: 'soft', count: 1, life: [6, 10], speed: [6, 20], angle: 90, spread: 60, area: 460, size: [5, 4], sizeVary: 0.5, color: ['#8feeff', '#ff9ad6'], pickColor: true, alpha: [0, 0.4, 0.3, 0], glow: true }];
export const FEAST: ParticleDef[] = [{ look: 'dot', count: 44, life: [1.4, 2.6], speed: [140, 520], angle: 90, spread: 130, drag: 1.6, gravity: 120, area: 80, size: [10, 3], color: ['#ff4fae', '#35f0ff', '#ffd27a', '#ffffff'], pickColor: true, alpha: [1, 1, 0.8, 0], glow: true }];
