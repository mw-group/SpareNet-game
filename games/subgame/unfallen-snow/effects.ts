// The Unfallen Snow, the particles: threads, dust and flakes, soft and few.
import type { ParticleDef } from '../../../engine/api/fx';

export const hit: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.16, size: [60, 90], color: '#fff6df', alpha: [0.8, 0] },
  { look: 'shard', count: [5, 7], life: [0.25, 0.45], speed: [140, 320], drag: 3, gravity: 380, size: [15, 5], color: ['#fbf4e4', '#cdb98a'], pickColor: true, spin: [80, 240] },
];
export const heavy: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.22, size: [90, 170], color: '#fff6df', alpha: [0.85, 0] },
  { look: 'ring', count: 1, life: 0.4, size: [40, 230], grow: 'out', color: '#fbf4e4', alpha: [0.6, 0], sizeVary: 0 },
  { look: 'shard', count: [9, 12], life: [0.35, 0.7], speed: [180, 460], drag: 2.4, gravity: 480, size: [20, 6], color: ['#fbf4e4', '#cdb98a', '#8fa6b3'], pickColor: true, spin: [80, 300] },
];
export const block: ParticleDef[] = [{ look: 'ring', count: 1, life: 0.3, size: [60, 130], grow: 'out', color: '#b9d3e0', alpha: [0.8, 0], sizeVary: 0 }];
export const shield: ParticleDef[] = [{ look: 'ring', count: 1, life: 0.5, size: [90, 190], grow: 'out', color: '#b9d3e0', alpha: [0, 0.7, 0], sizeVary: 0 }];
export const mend: ParticleDef[] = [{ look: 'soft', count: [8, 10], life: [0.6, 1], speed: [20, 70], gravity: -90, area: 50, size: [16, 4], color: ['#e9f3c8', '#a9c97a'], alpha: [0, 0.9, 0] }];
/** A word kept: the thread shines. */
export const kept: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.5, size: [80, 200], color: '#ffe3a8', alpha: [0.6, 0], glow: true },
  { look: 'spark', count: [10, 13], life: [0.5, 0.9], speed: [80, 260], drag: 2, size: [40, 10], color: ['#fff1cf', '#e8b75a'], face: 'flight', glow: true },
];
/** A promise comes undone: loose threads float off. */
export const untie: ParticleDef[] = [
  { look: 'spark', count: [14, 18], life: [0.9, 1.6], speed: [30, 130], drag: 1, gravity: -50, area: 60, size: [44, 16], color: ['#dfe7ea', '#9db1bb', '#c9bd9c'], pickColor: true, alpha: [0, 0.9, 0], face: 'flight' },
  { look: 'soft', count: [6, 8], life: [0.8, 1.4], speed: [10, 60], gravity: -40, area: 60, size: [22, 6], color: '#fbf4e4', alpha: [0, 0.6, 0] },
];
/** What drifts through a place, a little at a time. */
export const air: Record<string, ParticleDef[]> = {
  dust: [{ look: 'soft', count: 1, life: [5, 8], speed: [4, 14], area: 60, size: [6, 6], color: '#fff3d6', alpha: [0, 0.35, 0.35, 0] }],
  leaves: [{ look: 'leaf', count: 1, life: [6, 9], speed: [20, 50], angle: 200, spread: 40, gravity: 9, area: 90, size: [17, 15], color: ['#b98a3e', '#8f7a3d', '#7d6a45'], pickColor: true, alpha: [0, 1, 1, 0], spin: [20, 70] }],
  snow: [{ look: 'soft', count: 1, life: [6, 9], speed: [20, 50], angle: 250, spread: 40, gravity: 12, area: 90, size: [11, 9], color: '#ffffff', alpha: [0, 0.9, 0.9, 0] }],
  threads: [{ look: 'spark', count: 1, life: [4, 7], speed: [20, 50], angle: 30, spread: 60, gravity: -4, area: 90, size: [36, 26], color: ['#c9d3d8', '#8fa3ad'], pickColor: true, alpha: [0, 0.6, 0.6, 0], face: 'flight' }],
  mist: [{ look: 'smoke', count: 1, life: [9, 13], speed: [8, 22], angle: 0, spread: 20, area: 160, size: [260, 380], color: '#dfe8ec', alpha: [0, 0.13, 0.13, 0], spin: [0, 3] }],
};
