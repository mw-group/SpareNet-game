// Small Weather, the particles: soft, few and slow. Nothing flashes.
import type { ParticleDef } from '../../../engine/api/fx';

export const PUFF: ParticleDef[] = [{ look: 'smoke', count: [12, 15], life: [0.7, 1.3], speed: [40, 170], drag: 2, area: 40, size: [70, 150], color: '#fffdf7', alpha: [0, 0.6, 0.4, 0], spin: [0, 14] }];
export const GLAD: ParticleDef[] = [{ look: 'star', count: [7, 9], life: [0.7, 1.2], speed: [50, 150], drag: 1.6, gravity: -30, area: 60, size: [26, 8], color: ['#ffd978', '#ffb9a6', '#a9dfe0'], pickColor: true, alpha: [0, 1, 0.8, 0], spin: [20, 80] }];
export const PURR: ParticleDef[] = [{ look: 'soft', count: 2, life: [0.8, 1.2], speed: [30, 60], angle: 90, spread: 80, area: 50, size: [20, 7], color: ['#ffc6b8', '#ffe2a6'], pickColor: true, alpha: [0, 0.8, 0] }];
export const CRUMBS: ParticleDef[] = [{ look: 'soft', count: [6, 8], life: [0.4, 0.8], speed: [50, 140], gravity: 160, area: 24, size: [14, 5], color: ['#ffffff', '#bfe3f2', '#ffe2a6'], pickColor: true, alpha: [0.9, 0.7, 0] }];
export const SWIRL: ParticleDef[] = [{ look: 'spark', count: [8, 10], life: [0.5, 0.9], speed: [120, 260], drag: 2, size: [46, 14], color: ['#ffffff', '#bfe9e6'], pickColor: true, alpha: [0, 0.8, 0], face: 'flight' }];
/** What a cloud does without thinking of it, by the way it leans. One at a time. */
export const LEAN: Record<string, ParticleDef[]> = {
  wet: [{ look: 'drop', count: 1, life: [0.8, 1.1], speed: [60, 90], angle: 270, spread: 4, gravity: 260, area: 80, size: [15, 13], color: ['#7fb6e6', '#a5d0ee'], pickColor: true, alpha: [0, 0.9, 0.9, 0] }],
  cold: [{ look: 'soft', count: 1, life: [2.4, 3.4], speed: [18, 34], angle: 270, spread: 50, area: 100, size: [13, 9], color: '#ffffff', alpha: [0, 1, 0.9, 0] }],
  warm: [{ look: 'soft', count: 1, life: [1.8, 2.6], speed: [16, 34], angle: 90, spread: 60, area: 110, size: [18, 8], color: ['#ffd978', '#ffbf9c'], pickColor: true, alpha: [0, 0.75, 0] }],
  wild: [{ look: 'spark', count: 1, life: [0.7, 1], speed: [70, 130], drag: 1, area: 90, size: [34, 12], color: ['#fff0b0', '#d3c4f2'], pickColor: true, alpha: [0, 0.8, 0], face: 'flight' }],
};
export const DUST: ParticleDef[] = [{ look: 'soft', count: 1, life: [5, 8], speed: [5, 14], area: 260, size: [8, 7], color: '#fff6da', alpha: [0, 0.5, 0.5, 0] }];
export const STARS: ParticleDef[] = [{ look: 'star', count: 1, life: [3, 5], speed: [2, 6], area: 240, size: [12, 9], color: '#fff3c4', alpha: [0, 0.8, 0.8, 0] }];
