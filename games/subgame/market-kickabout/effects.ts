// Market Kickabout, particles: spray from wet stone, splinters from the crates, paper scraps for a goal. Small and short.

import type { ParticleDef } from '../../../engine/api/fx';

export const spray: ParticleDef[] = [
  { look: 'drop', count: [5, 8], life: [0.3, 0.6], speed: [60, 170], angle: 90, spread: 130, gravity: 420, size: [8, 3], color: ['#d9ecff', '#a9c9e6'], alpha: [0.8, 0.6, 0], face: 'flight' },
  { look: 'smoke', count: 3, life: [0.4, 0.8], speed: [10, 40], angle: 90, spread: 160, drag: 2, size: [14, 42], color: '#d5dbe8', alpha: [0.22, 0.12, 0] },
];
export const kick: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.32, size: [16, 78], grow: 'out', color: '#fff2c4', alpha: [0.7, 0.3, 0], glow: true },
  { look: 'spark', count: [6, 9], life: [0.25, 0.5], speed: [90, 260], spread: 360, drag: 2.5, size: [10, 2], color: ['#fff6cf', '#ffb84a'], alpha: [1, 0.7, 0], glow: true, face: 'flight' },
];
export const touch: ParticleDef[] = [{ look: 'smoke', count: 4, life: [0.3, 0.6], speed: [14, 50], spread: 360, drag: 2.4, size: [8, 28], color: '#e6e2dc', alpha: [0.3, 0.16, 0] }];
export const board: ParticleDef[] = [
  { look: 'shard', count: [5, 8], life: [0.4, 0.8], speed: [60, 210], angle: 90, spread: 180, gravity: 460, size: [9, 5], color: ['#d9a35f', '#a86a34', '#f0c98d'], pickColor: true, alpha: [1, 1, 0], spin: [120, 320] },
  { look: 'smoke', count: 4, life: [0.4, 0.8], speed: [14, 54], spread: 360, drag: 2.4, size: [12, 40], color: '#e9d6b4', alpha: [0.32, 0.18, 0] },
];
export const post: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.6, size: [18, 130], grow: 'out', color: '#ffffff', alpha: [0.8, 0.3, 0], glow: true },
  { look: 'spark', count: 12, life: [0.4, 0.8], speed: [80, 260], spread: 360, drag: 2, size: [11, 2], color: ['#ffffff', '#ffd98a'], alpha: [1, 0.7, 0], glow: true, face: 'flight' },
];
export const trail: ParticleDef[] = [{ look: 'soft', count: 1, life: 0.32, size: [34, 8], color: ['#ffffff', '#ffb35c'], alpha: [0.55, 0.28, 0], glow: true }];
export const goal = (color: string): ParticleDef[] => [
  { look: 'paper', count: 60, life: [2.2, 3.8], area: 60, speed: [160, 460], angle: 90, spread: 120, gravity: 200, drag: 1.4, size: [15, 13], color: [color, '#fff4dc', '#ffd15c', color], pickColor: true, alpha: [1, 1, 1, 0], spin: [40, 150] },
  { look: 'star', count: 10, life: [0.9, 1.6], area: 60, speed: [80, 220], angle: 90, spread: 180, gravity: 80, drag: 1.4, size: [26, 6], color: ['#fff6cf', '#ffd35e'], alpha: [1, 0.9, 0], glow: true, spin: 40 },
];
export const motes: ParticleDef = { look: 'soft', life: [6, 11], area: 640, speed: [3, 10], angle: 80, spread: 140, size: [4, 7], color: ['#ffe7b0', '#ffcf80'], alpha: [0, 0.3, 0.22, 0], glow: true };
