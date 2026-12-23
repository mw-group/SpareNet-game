// The effects of the tide run, as data for the engine's particle module: water, foam, warm lantern light.
// Everything is short and soft; the picture itself never shakes. The white pictures (w-…) are tinted here.
import type { ParticleDef } from '../../../engine/api/fx';

const FOAM = '#f4feff', SEA = '#7fe0ea', DEEP = '#2c9fb8', LIGHT = '#fff3b8', AMBER = '#ffb84a', CORAL = '#ff8a72';

/** One light is taken: it opens like a small lamp and its glow drifts up. */
export const TAKE: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.24, size: [34, 92], color: [LIGHT, AMBER], alpha: [0.65, 0], glow: true, sizeVary: 0.1 },
  { image: 'w-glint', count: 1, life: 0.3, size: [30, 74], grow: 'out', color: LIGHT, alpha: [0.95, 0], glow: true, sizeVary: 0.15 },
  { look: 'soft', count: [2, 3], life: [0.35, 0.6], speed: [40, 130], drag: 2, gravity: -160, area: 10, size: [11, 2], color: [LIGHT, AMBER], glow: true },
];
/** A foot, a hand or the whole child meets water. `size` 1 is a puddle, 3 the sea. */
export const splash = (size: number): ParticleDef[] => [
  { image: 'w-splash', count: 1, life: 0.42, size: [70 * size, 128 * size], grow: 'out', color: [FOAM, SEA], alpha: [0.95, 0.8, 0], sizeVary: 0.1 },
  { image: 'w-foam', count: 1, life: 0.7, size: [50 * size, 170 * size], grow: 'out', color: FOAM, alpha: [0.7, 0.5, 0], spin: 20, sizeVary: 0.1 },
  { image: 'w-drop', count: [6 * size, 9 * size], life: [0.4, 0.8], speed: [150, 330 + size * 60], angle: 90, spread: 95, gravity: 900, size: [15, 8], color: [FOAM, SEA], alpha: [1, 0.9, 0] },
];
/** Landing after a jump: fine spray and sand to both sides. */
export const LAND: ParticleDef[] = [
  { look: 'smoke', count: [5, 6], life: [0.3, 0.5], speed: [60, 170], angle: 90, spread: 175, drag: 5, area: 10, size: [16, 44], color: '#fff2dc', alpha: [0.55, 0.3, 0], spin: [10, 50] },
];
/** One step on the sandy stones. */
export const STEP: ParticleDef[] = [{ look: 'smoke', count: [1, 2], life: [0.22, 0.36], speed: [20, 70], angle: 110, spread: 120, drag: 4, area: 4, size: [8, 24], color: '#fff2dc', alpha: [0.38, 0.2, 0], spin: [10, 40] }];
/** Pushing off, for a jump or to the side: sand flies the other way. */
export const PUSH = (angle: number): ParticleDef[] => [
  { look: 'smoke', count: [4, 5], life: [0.28, 0.46], speed: [90, 230], angle, spread: 60, drag: 4, area: 8, size: [12, 40], color: '#fff2dc', alpha: [0.55, 0.3, 0], spin: [10, 50] },
  { look: 'soft', count: [3, 4], life: [0.3, 0.5], speed: [110, 240], angle, spread: 70, drag: 2, gravity: 500, size: [6, 4], color: '#e8cf9e', alpha: [0.9, 0.8, 0] },
];
/** Something was cleared in the last moment: a short breath of light. */
export const CLEAR: ParticleDef[] = [{ image: 'w-glint', count: [4, 5], life: [0.35, 0.6], speed: [70, 190], angle: 90, spread: 140, drag: 2.2, size: [24, 6], color: [FOAM, SEA], alpha: [0.95, 0.8, 0], glow: true }];
/** Behind the boots while sliding. */
export const SLIDE: ParticleDef = { look: 'smoke', count: 1, life: [0.25, 0.45], speed: [40, 120], angle: 90, spread: 150, drag: 4, area: 14, size: [18, 50], color: '#fff2dc', alpha: [0.5, 0.3, 0], spin: [10, 50] };
/** Something was hit: a coral burst of light, foam, a few splinters. */
export const HIT: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.28, size: [90, 210], color: ['#ffffff', CORAL], alpha: [0.7, 0], glow: true, sizeVary: 0 },
  { image: 'w-foam', count: 1, life: 0.5, size: [60, 210], grow: 'out', color: ['#ffffff', CORAL], alpha: [0.85, 0.5, 0], spin: 30, sizeVary: 0 },
  { look: 'shard', count: [7, 9], life: [0.4, 0.75], speed: [170, 400], drag: 1.6, gravity: 700, size: [20, 10], color: ['#c98a55', '#8a5a3a', '#ffd9a0'], pickColor: true, alpha: [1, 1, 0], spin: [120, 420] },
];
export const POP: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.35, size: [130, 270], grow: 'out', color: '#c8f4ff', alpha: [0.85, 0], sizeVary: 0 },
  { image: 'w-drop', count: [12, 15], life: [0.35, 0.7], speed: [160, 380], drag: 1.5, gravity: 500, size: [17, 7], color: ['#ffffff', '#9fe6ff', '#ffc6ea'], pickColor: true, alpha: [1, 1, 0] },
];
/** A gift is taken; `color` is the gift's own. */
export const gift = (color: string): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.4, size: [90, 240], color: ['#ffffff', color], alpha: [0.75, 0], glow: true, sizeVary: 0 },
  { look: 'ring', count: 1, life: 0.5, size: [50, 280], grow: 'out', color, alpha: [0.8, 0], glow: true, sizeVary: 0 },
  { image: 'w-glint', count: [9, 11], life: [0.5, 0.95], speed: [110, 300], drag: 2.4, gravity: -90, size: [38, 8], color: ['#ffffff', color], alpha: [1, 0.9, 0], glow: true },
];
/** The lamp of the lighthouse catches fire: light opens over the bay. */
export const LAMP: ParticleDef[] = [
  { look: 'soft', count: 1, life: 1.1, size: [160, 760], grow: 'out', color: ['#ffffff', AMBER], alpha: [0.8, 0.35, 0], glow: true, sizeVary: 0 },
  { look: 'ring', count: 2, life: [0.9, 1.2], size: [60, 900], grow: 'out', color: LIGHT, alpha: [0.6, 0.3, 0], glow: true, sizeVary: 0.2 },
  { image: 'w-glint', count: [18, 22], life: [0.9, 1.8], speed: [90, 420], drag: 1.6, gravity: 60, size: [44, 6], color: [LIGHT, AMBER], alpha: [1, 0.9, 0], glow: true },
];
/** The tide closes over the child. */
export const DROWN: ParticleDef[] = [
  ...splash(3),
  { image: 'w-foam', count: 3, life: [0.9, 1.4], size: [140, 620], grow: 'out', area: 60, color: [FOAM, SEA], alpha: [0.85, 0.6, 0], spin: 16, delay: 0.1 },
  { look: 'soft', count: 1, life: 1.2, size: [200, 700], color: [DEEP, DEEP], alpha: [0, 0.4, 0], delay: 0.1, sizeVary: 0 },
];
/** Drifting sparks of lantern light in the evening air. */
export const MOTES: ParticleDef = { look: 'soft', count: 1, life: [2.5, 4.5], speed: [8, 30], angle: 90, spread: 120, area: 280, size: [9, 3], color: [LIGHT, AMBER], alpha: [0, 0.7, 0.7, 0], glow: true };
/** Spray that the tide throws up at the lower edge when it is near. */
export const SPRAY: ParticleDef[] = [
  { image: 'w-drop', count: 1, life: [0.5, 0.9], speed: [220, 460], angle: 90, spread: 50, area: 240, gravity: 800, size: [18, 9], color: [FOAM, SEA], alpha: [0.9, 0.8, 0] },
  { look: 'smoke', count: 1, life: [0.6, 1], speed: [30, 90], angle: 90, spread: 70, area: 260, size: [60, 130], color: FOAM, alpha: [0, 0.4, 0], spin: [10, 30] },
];
/** Behind the kite. */
export const WIND: ParticleDef = { look: 'spark', count: 1, life: [0.3, 0.5], speed: [380, 620], angle: 270, spread: 16, area: 230, size: [40, 70], color: '#ffffff', alpha: [0, 0.45, 0], face: 'flight' };
export const PEARLS: ParticleDef = { image: 'w-glint', count: 1, life: [1, 1.8], speed: [30, 120], angle: 270, spread: 60, area: 260, size: [26, 8], color: [LIGHT, AMBER], alpha: [0, 1, 0], glow: true };
