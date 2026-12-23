// What happens in the sky, in particles: short, soft, nothing flickers. The bullets have to stay the clearest thing.
import type { ParticleDef } from '../../../engine/api/fx';

/** An own shot reaches tin. */
export const hit: ParticleDef = { look: 'spark', count: 2, life: [0.1, 0.18], speed: [90, 220], drag: 3, size: [18, 6], color: ['#ffffff', '#bfe9ff'], face: 'flight' };
/** A small machine falls apart. */
export const pop: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.26, size: [50, 130], grow: 'out', sizeVary: 0, color: ['#fff6da', '#ffc46a'], alpha: [0.75, 0] },
  { look: 'ring', count: 1, life: 0.34, size: [30, 120], grow: 'out', sizeVary: 0, color: '#fff1cf', alpha: [0.6, 0] },
  { look: 'shard', count: [4, 6], life: [0.35, 0.7], speed: [90, 240], gravity: 260, size: [17, 7], color: ['#d9b26a', '#7f8f98', '#b86a3e'], pickColor: true, spin: [90, 300], alpha: [1, 1, 0] },
  { look: 'smoke', count: 3, life: [0.4, 0.7], speed: [20, 70], area: 14, size: [30, 70], color: '#e8e4da', alpha: [0.45, 0.25, 0] },
];
/** A big one. */
export const crash: ParticleDef[] = [
  { look: 'soft', count: 2, life: [0.4, 0.6], area: 30, size: [120, 300], grow: 'out', color: ['#fff6da', '#ffb45a'], alpha: [0.75, 0] },
  { look: 'ring', count: 1, life: 0.6, size: [60, 380], grow: 'out', sizeVary: 0, color: '#fff1cf', alpha: [0.6, 0] },
  { look: 'shard', count: [16, 20], life: [0.6, 1.2], speed: [120, 380], drag: 0.8, gravity: 240, area: 40, size: [26, 10], color: ['#d9b26a', '#7f8f98', '#b86a3e', '#35566b'], pickColor: true, spin: [90, 300], alpha: [1, 1, 0] },
  { look: 'smoke', count: [8, 10], life: [0.7, 1.3], speed: [20, 110], area: 40, size: [60, 150], color: '#e8e4da', alpha: [0.5, 0.3, 0] },
];
/** A bullet turns into clear air. */
export const melt: ParticleDef = { look: 'soft', count: 1, life: [0.25, 0.4], speed: [10, 40], angle: 90, spread: 90, size: [26, 40], grow: 'out', color: '#d6f2ff', alpha: [0.6, 0] };
export const graze: ParticleDef = { look: 'spark', count: 1, life: 0.18, speed: [40, 90], size: [22, 8], color: '#fff6c4', face: 'flight', alpha: [0.9, 0] };
export const sun: ParticleDef = { look: 'star', count: 1, life: 0.28, size: [30, 6], color: '#ffe27a', alpha: [0.9, 0] };
export const power: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.45, size: [40, 190], grow: 'out', sizeVary: 0, color: '#ffe27a', alpha: [0.8, 0] },
  { look: 'star', count: 8, life: [0.4, 0.8], speed: [80, 200], drag: 2, size: [26, 4], color: ['#ffffff', '#ffd25a'], spin: [30, 90] },
];
export const lost: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.7, size: [40, 460], grow: 'out', sizeVary: 0, color: '#ffffff', alpha: [0.7, 0] },
  { look: 'soft', count: 1, life: 0.5, size: [90, 220], grow: 'out', sizeVary: 0, color: '#ffd9a8', alpha: [0.8, 0] },
  { look: 'shard', count: 9, life: [0.6, 1.1], speed: [100, 260], gravity: 300, size: [20, 8], color: ['#fff6e2', '#69bdf0', '#ff9d4a'], pickColor: true, spin: [60, 200], alpha: [1, 1, 0] },
  { look: 'smoke', count: 6, life: [0.8, 1.3], speed: [20, 80], area: 20, size: [40, 100], color: '#ffffff', alpha: [0.6, 0.3, 0] },
];
/** The weather of the eight places. It lies under the machines. */
export const WEATHER: { drops: ParticleDef; rate: number }[] = [
  { rate: 16, drops: { look: 'spark', life: [0.7, 0.9], speed: [900, 1050], angle: -98, spread: 2, area: 700, size: [34, 34], color: '#cfe6f5', alpha: [0.3, 0.3, 0.3], face: 'flight' } },
  { rate: 0.7, drops: { look: 'smoke', life: [7, 9], speed: [20, 50], angle: -80, spread: 60, area: 620, size: [420, 620], color: '#dfe9ee', alpha: [0, 0.22, 0.22, 0] } },
  { rate: 6, drops: { look: 'leaf', life: [2.4, 3.6], speed: [260, 420], angle: -20, spread: 24, area: 640, size: [18, 18], color: ['#c98fb4', '#e0bcd0', '#a9b46a'], pickColor: true, spin: [60, 160], alpha: [0, 0.6, 0.6, 0] } },
  { rate: 12, drops: { look: 'dot', life: [4, 6], speed: [60, 130], angle: -90, spread: 50, area: 680, size: [9, 9], color: '#ffffff', alpha: [0, 0.5, 0.5, 0] } },
  { rate: 5, drops: { look: 'soft', life: [2, 3.4], speed: [15, 50], angle: 90, spread: 60, area: 640, size: [26, 60], color: '#ffdc9a', alpha: [0, 0.18, 0] } },
  { rate: 18, drops: { look: 'spark', life: [0.6, 0.8], speed: [1000, 1200], angle: -100, spread: 2, area: 720, size: [36, 36], color: '#c9c6ee', alpha: [0.3, 0.3, 0.3], face: 'flight' } },
  { rate: 20, drops: { look: 'spark', life: [0.6, 0.8], speed: [1000, 1300], angle: -122, spread: 6, area: 760, size: [40, 40], color: '#c4e2ea', alpha: [0.3, 0.3, 0.3], face: 'flight' } },
  { rate: 4, drops: { look: 'dot', life: [4, 6], speed: [20, 60], angle: 90, spread: 120, area: 680, size: [8, 4], color: '#ffe9b0', alpha: [0, 0.6, 0.6, 0] } },
];
export const motes: ParticleDef = { look: 'soft', life: [4, 7], speed: [8, 26], angle: 90, spread: 80, area: 480, size: [10, 20], color: '#fff2c4', alpha: [0, 0.5, 0] };
