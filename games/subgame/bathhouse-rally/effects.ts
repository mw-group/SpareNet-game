// The effects at the table, as data for the engine's particle module. Short and soft; the picture never shakes.
import type { ParticleDef } from '../../../engine/api/fx';

const WHITE = '#ffffff', GOLD = '#ffe08a';

/** The light that follows the finger while it swipes. */
export const SWIPE: ParticleDef[] = [{ look: 'soft', count: 1, life: 0.32, size: [34, 10], color: [WHITE, GOLD], alpha: [0.5, 0], glow: true, sizeVary: 0 }];
/** The bat meets the ball. `grade` 0 is just right, `pace` how hard, `color` shows the spin. */
export const hit = (grade: number, pace: number, color: string): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.2, size: [30 + 40 * pace, 70 + 110 * pace], grow: 'out', color: [WHITE, color], alpha: [0.75, 0], glow: true, sizeVary: 0 },
  ...(grade === 0 ? [
    { look: 'ring', count: 1, life: 0.36, size: [26, 130 + 60 * pace], grow: 'out', color: GOLD, alpha: [0.95, 0], sizeVary: 0 } as ParticleDef,
    { look: 'dot', count: [7, 10], life: [0.25, 0.5], speed: [120, 330], drag: 3, size: [9, 2], color: [WHITE, GOLD], alpha: [1, 0], glow: true } as ParticleDef,
  ] : []),
  ...(pace > 0.72 ? [{ look: 'shard', count: 9, life: [0.25, 0.5], speed: [240, 560], drag: 2.5, size: [16, 4], color: [WHITE, color], pickColor: true, alpha: [1, 0], spin: [120, 420] } as ParticleDef] : []),
];
/** A little water jumps up where the ball comes down: everybody has just had a bath. */
export const bounce = (color: string): ParticleDef[] => [
  { look: 'ring', count: 1, life: 0.3, size: [12, 62], grow: 'out', color, alpha: [0.6, 0], sizeVary: 0 },
  { look: 'dot', count: [3, 5], life: [0.22, 0.4], speed: [50, 140], angle: 90, spread: 120, gravity: 420, size: [6, 2], color: '#e6fbff', alpha: [0.8, 0] },
];
/** The ball touches the net or the floor. */
export const PUFF: ParticleDef[] = [{ look: 'smoke', count: [3, 4], life: [0.3, 0.5], speed: [20, 70], angle: 90, spread: 170, drag: 2.5, size: [12, 38], color: '#fff6e6', alpha: [0.45, 0.2, 0], spin: [10, 40] }];
/** A point is won: steam and a few warm sparks. `big` for a long rally. */
export const won = (big: number): ParticleDef[] => [
  { look: 'ring', count: 1, life: 0.6, size: [60, 260 + 120 * big], grow: 'out', color: GOLD, alpha: [0.8, 0.35, 0], sizeVary: 0 },
  { look: 'smoke', count: [5, 7], life: [0.7, 1.2], speed: [40, 130], angle: 90, spread: 140, drag: 1.5, area: 50, size: [30, 100], color: '#ffffff', alpha: [0.35, 0.2, 0], spin: [6, 24] },
  { look: 'dot', count: Math.round(10 + 14 * big), life: [0.6, 1.2], speed: [120, 420], angle: 90, spread: 150, drag: 1.8, gravity: 260, size: [11, 3], color: [WHITE, GOLD, '#ff9d6c'], pickColor: true, alpha: [1, 1, 0], glow: true },
];
/** The end of a match: paper from the ceiling lamps. */
export const FEAST: ParticleDef[] = [{ look: 'paper', count: 60, life: [1.8, 3.2], speed: [260, 820], angle: 90, spread: 130, drag: 1.6, gravity: 380, area: 60, size: [18, 14], color: ['#d8432f', '#ffd257', '#5f8fe0', '#b8f0c8', '#ffffff'], pickColor: true, alpha: [1, 1, 1, 0], spin: [120, 380] }];
/** What floats in the air of each place: warm dust, snow, sparks from the fire, evening pollen. */
export const AIR: ParticleDef[][] = ['#ffe2ad', '#ffffff', '#ffb46a', '#fff0c0'].map((color, i) => [
  { look: i === 1 ? 'dot' : 'soft', count: 1, life: [6, 10], speed: [8, i === 1 ? 46 : 22], angle: i === 1 ? 262 : 90, spread: 60, area: 300, size: [i === 1 ? 6 : 9, i === 1 ? 5 : 7], sizeVary: 0.5, color, alpha: [0, 0.5, 0.5, 0] },
]);
