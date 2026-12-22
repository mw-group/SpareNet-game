// What every event on the course looks like in particles: chips of light, water, honey, confetti.
// The course is bright, so most of it is plain colour and only gold glows. Short bursts, nothing flickers.
import type { ParticleDef } from '../../../../engine/api/fx';

export const shot: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.3, size: [24, 96], grow: 'out', sizeVary: 0, color: '#ffffff', alpha: [0.8, 0] },
  { look: 'smoke', count: 4, life: [0.3, 0.5], speed: [30, 90], drag: 3, size: [18, 40], color: '#c9b48c', alpha: [0.5, 0] },
];
/** Behind a ball in full run. */
export const rush: ParticleDef = { look: 'soft', life: [0.16, 0.26], size: [24, 6], color: '#ffffff', alpha: [0.45, 0] };
export const wall: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.16, size: [30, 54], sizeVary: 0, color: '#ffffff', alpha: [0.8, 0] },
  { look: 'spark', count: [4, 6], life: [0.16, 0.28], speed: [120, 260], drag: 3, size: [26, 8], color: ['#ffffff', '#ffd96a'], face: 'flight' },
];
export const boing: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.4, size: [50, 170], grow: 'out', sizeVary: 0, color: '#f2689f', alpha: [0.8, 0] },
  { look: 'star', count: [6, 8], life: [0.4, 0.7], speed: [90, 230], drag: 2.4, size: [26, 4], color: ['#f2689f', '#ffc42e', '#ffffff'], pickColor: true, alpha: [1, 1, 0], spin: [40, 140] },
];
export const wet: ParticleDef[] = [
  { look: 'drop', count: [12, 16], life: [0.35, 0.65], speed: [110, 300], angle: 90, spread: 150, gravity: 820, size: [18, 8], color: ['#d9f3ff', '#3aa6e8'], alpha: [1, 0.9, 0], face: 'flight' },
  { look: 'ring', count: 1, life: 0.55, size: [24, 130], grow: 'out', sizeVary: 0, color: '#ffffff', alpha: [0.8, 0] },
];
export const sticky: ParticleDef[] = [
  { look: 'dot', count: [9, 12], life: [0.35, 0.6], speed: [50, 170], drag: 2.4, gravity: 260, size: [16, 5], color: ['#ffd166', '#f0a020', '#c67a0c'], pickColor: true, alpha: [1, 1, 0] },
  { look: 'ring', count: 1, life: 0.5, size: [24, 90], grow: 'out', sizeVary: 0, color: '#f0a020', alpha: [0.7, 0] },
];
export const pull: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.5, size: [30, 130], grow: 'out', sizeVary: 0, color: '#e8433f', alpha: [0.8, 0] },
  { look: 'ring', count: 1, life: 0.5, size: [30, 130], grow: 'out', sizeVary: 0, color: '#3d6fe0', alpha: [0.8, 0], delay: 0.14 },
  { look: 'spark', count: 8, life: [0.2, 0.4], speed: [80, 200], drag: 2, size: [26, 8], color: ['#e8433f', '#3d6fe0'], pickColor: true, alpha: [1, 0], face: 'flight' },
];
export const wiped: ParticleDef = { look: 'smoke', count: 8, life: [0.4, 0.8], speed: [30, 110], drag: 2, size: [20, 44], color: ['#ffffff', '#ffd3e0'], alpha: [0.9, 0.6, 0], spin: [10, 50] };
export const whoosh: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.4, size: [30, 120], grow: 'out', sizeVary: 0, color: '#27a968', alpha: [0.9, 0] },
  { look: 'smoke', count: 6, life: [0.35, 0.6], speed: [50, 140], drag: 3, size: [18, 46], color: ['#ffffff', '#8fe3b8'], alpha: [0.8, 0] },
];
export const opened: ParticleDef = { look: 'shard', count: 14, life: [0.4, 0.8], speed: [80, 260], gravity: 500, area: 50, size: [20, 8], color: ['#7a5cc9', '#c9b9f5', '#54408f'], pickColor: true, alpha: [1, 1, 0], spin: [60, 240] };
export const fell: ParticleDef = { look: 'smoke', count: 6, life: [0.5, 0.8], speed: [20, 80], drag: 2, gravity: -40, size: [24, 64], color: '#5b6388', alpha: [0, 0.6, 0], spin: [8, 30] };
/** The ball drops into the cup: light first, then paper from all four colours of brick. */
export const holed: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.6, size: [100, 260], grow: 'out', sizeVary: 0, color: '#ffc42e', alpha: [0.8, 0], glow: true },
  { look: 'star', count: 8, life: [0.5, 0.9], speed: [70, 210], drag: 1.8, size: [30, 0], color: ['#ffffff', '#ffc42e'], spin: [30, 100] },
  { look: 'paper', count: [30, 38], life: [1.1, 2], speed: [180, 520], angle: 90, spread: 120, drag: 1.6, gravity: 420, size: [20, 15], color: ['#ef4f4f', '#2f86e0', '#ffc42e', '#27a968'], pickColor: true, alpha: [1, 1, 1, 0], spin: [80, 260] },
];
/** A won star lands. */
export const starLands: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.45, size: [110, 230], grow: 'out', sizeVary: 0, color: '#ffc42e', alpha: [0.7, 0] },
  { look: 'star', count: 6, life: [0.6, 1], speed: [50, 170], drag: 1.8, gravity: 90, size: [24, 0], color: ['#ffffff', '#ffc42e'], spin: [30, 90] },
];
/** Dust in the sunlight of the playroom. */
export const motes: ParticleDef = { look: 'soft', life: [5, 8], speed: [4, 14], area: 340, size: [9, 7], color: '#ffffff', alpha: [0, 0.55, 0.55, 0] };
