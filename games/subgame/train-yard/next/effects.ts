// What every event in the yard looks like in particles: steam, sawdust, paper in the colours of the trains.
// The mat is bright, so most of it is plain colour and only gold glows. Short bursts, nothing flickers.
import type { ParticleDef } from '../../../../engine/api/fx';

/** Steam from the chimney of a running engine. */
export const steam: ParticleDef = { look: 'smoke', life: [0.7, 1.1], speed: [8, 24], angle: 90, spread: 60, gravity: -20, area: 3, size: [12, 34], color: '#ffffff', alpha: [0, 0.55, 0], spin: [6, 20] };
/** A switch falls into place. */
export const turned: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.4, size: [60, 150], grow: 'out', sizeVary: 0, color: '#ffc83d', alpha: [0.9, 0] },
  { look: 'star', count: 4, life: [0.3, 0.55], speed: [60, 150], drag: 2.4, size: [20, 0], color: ['#ffffff', '#ffc83d'], spin: [30, 100] },
];
export const lamp = (color: string): ParticleDef => ({ look: 'soft', count: 1, life: 0.45, size: [50, 120], grow: 'out', sizeVary: 0, color: color, alpha: [0.8, 0] });
/** A waggon is coupled to the train. */
export const coupled: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.35, size: [30, 110], grow: 'out', sizeVary: 0, color: '#ffffff', alpha: [0.9, 0] },
  { look: 'dot', count: 7, life: [0.3, 0.55], speed: [60, 170], drag: 1.5, gravity: 320, size: [10, 4], color: ['#e8bb7c', '#fff1cc', '#b98547'], pickColor: true, alpha: [1, 1, 0] },
];
/** A train comes home. */
export const home: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.55, size: [90, 210], grow: 'out', sizeVary: 0, color: '#ffc83d', alpha: [0.75, 0], glow: true },
  { look: 'paper', count: [14, 18], life: [0.8, 1.4], speed: [140, 360], angle: 90, spread: 110, drag: 1.6, gravity: 420, size: [18, 13], color: ['#e5484d', '#2f7de0', '#f2b01e', '#2fa561', '#8b5fd0'], pickColor: true, alpha: [1, 1, 1, 0], spin: [80, 240] },
  { look: 'star', count: 6, life: [0.5, 0.9], speed: [60, 180], drag: 2, size: [26, 0], color: ['#ffffff', '#ffc83d'], spin: [30, 90] },
];
export const wrong: ParticleDef = { look: 'smoke', count: 6, life: [0.6, 1], speed: [20, 80], drag: 1.6, gravity: -40, area: 24, size: [30, 76], color: '#7a8296', alpha: [0, 0.6, 0], spin: [6, 24] };
/** Two trains meet: one flash, splinters, a cloud. */
export const crash: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.25, size: [110, 220], sizeVary: 0, color: ['#ffffff', '#ffd98a'], alpha: [0.9, 0] },
  { look: 'ring', count: 1, life: 0.45, size: [50, 240], grow: 'out', sizeVary: 0, color: '#ff9838', alpha: [0.8, 0] },
  { look: 'shard', count: [14, 18], life: [0.5, 0.9], speed: [140, 420], gravity: 620, size: [20, 8], color: ['#e8bb7c', '#a8753a', '#fff1cc', '#e5484d'], pickColor: true, alpha: [1, 1, 0], spin: [90, 320] },
  { look: 'smoke', count: 8, life: [0.8, 1.3], speed: [30, 110], drag: 1.6, gravity: -40, area: 20, size: [44, 120], color: ['#ffffff', '#9aa2b4'], alpha: [0, 0.6, 0], spin: [6, 30], delay: 0.06 },
];
export const heartLost: ParticleDef = { look: 'shard', count: 7, life: [0.4, 0.7], speed: [60, 190], gravity: 620, area: 10, size: [14, 7], color: ['#ff5d6c', '#c22a38'], pickColor: true, alpha: [1, 1, 0], spin: [80, 240] };
export const starLands: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.45, size: [110, 230], grow: 'out', sizeVary: 0, color: '#ffc83d', alpha: [0.7, 0] },
  { look: 'star', count: 6, life: [0.6, 1], speed: [50, 170], drag: 1.8, gravity: 90, size: [24, 0], color: ['#ffffff', '#ffc83d'], spin: [30, 90] },
];
/** Dust in the sunlight of the playroom. */
export const motes: ParticleDef = { look: 'soft', life: [5, 8], speed: [4, 14], area: 340, size: [9, 7], color: '#ffffff', alpha: [0, 0.55, 0.55, 0] };
