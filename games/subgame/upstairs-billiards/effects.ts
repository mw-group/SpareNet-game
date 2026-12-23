// Upstairs Billiards, particles: chalk dust, a warm glint when a ball falls, paper scraps for the winner. All slow and small.

import type { ParticleDef } from '../../../engine/api/fx';

export const chalk: ParticleDef[] = [{ look: 'smoke', count: 7, life: [0.5, 1.1], speed: [8, 40], angle: 90, spread: 300, drag: 2.5, size: [5, 26], color: ['#9cc4e6', '#6f9cc4'], alpha: [0.34, 0.2, 0] }];
export const breaking: ParticleDef[] = [
  { look: 'smoke', count: 14, life: [0.6, 1.3], speed: [20, 90], spread: 360, drag: 2.6, size: [8, 46], color: ['#f4ead2', '#b9c9b4'], alpha: [0.2, 0.12, 0] },
  { look: 'dot', count: 16, life: [0.5, 1.1], speed: [40, 150], spread: 360, drag: 2.2, size: [4, 1], color: ['#fff3cf', '#ffd98a'], alpha: [0.8, 0.5, 0], glow: true },
];
export const potted: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.9, size: [26, 118], grow: 'out', color: '#ffdf94', alpha: [0.55, 0.25, 0], glow: true },
  { look: 'soft', count: 1, life: 0.8, size: [96, 130], color: '#ffc55a', alpha: [0.36, 0.2, 0], glow: true },
  { look: 'spark', count: [9, 13], life: [0.6, 1.2], speed: [40, 130], angle: 90, spread: 150, gravity: 130, drag: 1.4, size: [9, 2], color: ['#fff6cf', '#ffc95c', '#e08a35'], alpha: [1, 0.8, 0], glow: true },
];
export const fallen: ParticleDef[] = [{ look: 'smoke', count: 8, life: [0.7, 1.2], speed: [10, 46], spread: 360, drag: 2, size: [12, 46], color: ['#e9dfca', '#8d9a92'], alpha: [0.34, 0.2, 0] }];
export const motes: ParticleDef = { look: 'soft', life: [6, 11], area: 640, speed: [3, 10], angle: 80, spread: 140, size: [4, 7], color: ['#ffe7b0', '#ffcf80'], alpha: [0, 0.34, 0.26, 0], glow: true };
export const confetti: ParticleDef[] = [
  { look: 'paper', count: 46, life: [2.6, 4.4], area: 60, speed: [150, 420], angle: 90, spread: 130, gravity: 190, drag: 1.5, size: [15, 13], color: ['#ffcf6e', '#c8443a', '#3d8a63', '#fff0d2', '#3f77b0'], pickColor: true, alpha: [1, 1, 1, 0], spin: [40, 150] },
  { look: 'star', count: 9, life: [1, 1.8], area: 80, speed: [60, 190], angle: 90, spread: 160, gravity: 60, drag: 1.4, size: [22, 5], color: ['#fff6cf', '#ffd35e'], alpha: [1, 0.9, 0], glow: true, spin: 40 },
];
