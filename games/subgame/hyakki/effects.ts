// The effects of the night parade, as data for the engine's particle module. Ink, paper, gold and spirit
// light; nothing shakes, nothing lasts long. The white pictures (w-…) are tinted here.
import type { Color } from '../../../engine/api/core';
import type { ParticleDef } from '../../../engine/api/fx';

const INK = '#0d1020', PAPER = '#fff2d2', GOLD = '#ffd777', JADE = '#7ff0d4', RED = '#e2483a';

/** A paper charm hits: a short warm flash, a drop of ink, two scraps of paper. */
export const HIT: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.16, size: [34, 66], color: '#ffe9b8', alpha: [0.75, 0], glow: true, sizeVary: 0.1 },
  { image: 'w-blot', count: 1, life: [0.22, 0.3], size: [16, 46], grow: 'out', color: INK, alpha: [0.75, 0.5, 0], face: 'random' },
  { image: 'w-scrap', count: [1, 2], life: [0.3, 0.5], speed: [90, 210], drag: 4, gravity: 160, size: [11, 7], color: PAPER, alpha: [1, 1, 0], spin: [120, 360] },
];

/** A spirit dissolves: its shape runs apart in ink and a little of its own light rises. */
export const dissolve = (color: Color, size: number): ParticleDef[] => [
  { image: 'w-blot', count: 1, life: 0.42, size: [size * 1.1, size * 1.9], grow: 'out', color: [color, INK], alpha: [0.85, 0.6, 0], face: 'random', sizeVary: 0.1 },
  { image: 'w-smoke', count: [3, 4], life: [0.5, 0.85], speed: [20, 70], drag: 2.2, gravity: -70, area: size * 0.3, size: [size * 0.6, size * 1.5], color: ['#2a2f52', INK], alpha: [0, 0.75, 0.45, 0], spin: [15, 60] },
  { look: 'soft', count: [3, 5], life: [0.45, 0.8], speed: [30, 120], drag: 2.5, gravity: -110, area: size * 0.25, size: [13, 3], color: ['#ffffff', color], alpha: [0.9, 0.8, 0], glow: true },
];

/** Thunder: the bolt stands for a moment, light lies on the ground, sparks fly low. The point is where it strikes. */
export const THUNDER: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.32, size: [170, 240], color: ['#fff8d0', '#8fb4ff'], alpha: [0.7, 0.35, 0], glow: true, sizeVary: 0 },
  { look: 'ring', count: 1, life: 0.38, size: [30, 190], grow: 'out', color: '#ffe9a0', alpha: [0.6, 0], glow: true, sizeVary: 0 },
  { look: 'spark', count: [6, 8], life: [0.2, 0.42], speed: [140, 340], drag: 3, size: [22, 6], color: ['#ffffff', '#ffe27a'], face: 'flight', glow: true },
  { image: 'w-smoke', count: 2, life: [0.5, 0.8], speed: [10, 30], gravity: -40, size: [40, 84], color: '#39406a', alpha: [0, 0.4, 0], spin: [10, 30], delay: 0.08 },
];
/** Burst half its height above the struck point, so its foot stands there. */
export const BOLT: ParticleDef = { image: 'w-bolt', count: 1, life: 0.26, size: 560, color: ['#ffffff', '#ffe27a'], alpha: [1, 0.85, 0], glow: true, sizeVary: 0 };

/** One wave of the soul bell, out to its reach. */
export const wave = (reach: number): ParticleDef[] => [{ look: 'ring', count: 1, life: 1.1, size: [50, reach * 2.2], grow: 'out', color: JADE, alpha: [0, 0.32, 0], glow: true, sizeVary: 0 }];

/** The barrier burns: a soft breath of light at its rim. */
export const rim = (size: number): ParticleDef[] => [{ look: 'ring', count: 1, life: 0.42, size: [size * 1.9, size * 2.25], color: JADE, alpha: [0, 0.3, 0], glow: true, sizeVary: 0 }];

export const SOUL: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.22, size: [18, 52], color: JADE, alpha: [0.55, 0], glow: true },
  { look: 'soft', count: [2, 3], life: [0.3, 0.5], speed: [30, 90], drag: 2, gravity: -130, size: [9, 2], color: ['#ffffff', JADE], glow: true },
];
/** What a flying charm leaves behind. */
export const TAIL: ParticleDef = { look: 'soft', count: 1, life: 0.2, size: [20, 4], color: ['#ffe9b8', RED], alpha: [0.5, 0], glow: true, sizeVary: 0.1 };

export const HEAL: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.5, size: [60, 150], color: '#ff9ab8', alpha: [0.45, 0], glow: true },
  { image: 'w-petal', count: [7, 9], life: [0.8, 1.3], speed: [40, 130], drag: 1.8, gravity: -50, area: 16, size: [16, 10], color: ['#ffd3de', '#ff9ab8'], pickColor: true, alpha: [1, 1, 0], spin: [60, 200] },
];
/** A new power: a golden brush circle opens, scraps of charms fly up. */
export const RISE: ParticleDef[] = [
  { image: 'w-enso', count: 1, life: 0.75, size: [70, 330], grow: 'out', color: ['#fff6d0', GOLD], alpha: [0.95, 0.7, 0], spin: 40, glow: true, sizeVary: 0 },
  { look: 'soft', count: 1, life: 0.45, size: [90, 210], color: GOLD, alpha: [0.6, 0], glow: true },
  { image: 'w-scrap', count: [9, 11], life: [0.6, 1.1], speed: [140, 330], drag: 2.4, gravity: 90, size: [14, 9], color: [PAPER, GOLD], pickColor: true, alpha: [1, 1, 0], spin: [120, 400] },
];
export const HURT: ParticleDef[] = [
  { image: 'w-blot', count: 1, life: 0.35, size: [40, 100], grow: 'out', color: RED, alpha: [0.7, 0.4, 0], face: 'random' },
  { look: 'soft', count: [4, 5], life: [0.25, 0.45], speed: [90, 230], drag: 4, size: [14, 3], color: ['#ffd0c4', RED], glow: true },
];
/** The hero falls: his charms scatter. */
export const FALL: ParticleDef[] = [
  { image: 'w-blot', count: 1, life: 1, size: [50, 200], grow: 'out', color: INK, alpha: [0.85, 0.7, 0], face: 'random' },
  { image: 'w-scrap', count: [18, 22], life: [0.9, 1.6], speed: [80, 320], drag: 2.2, gravity: 60, size: [18, 12], color: PAPER, alpha: [1, 1, 1, 0], spin: [90, 320] },
];
/** Ink rises where the Lord of the Night comes in, and follows him for a while. */
export const GLOOM: ParticleDef = { image: 'w-smoke', count: 1, life: [0.9, 1.5], speed: [20, 90], drag: 1, gravity: -30, area: 80, size: [90, 210], color: ['#5b3aa0', '#120c26'], alpha: [0, 0.6, 0.4, 0], spin: [10, 40] };
export const BANISH: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.6, size: [220, 520], color: ['#ffffff', '#c9a8ff'], alpha: [0.85, 0], glow: true },
  { image: 'w-enso', count: 1, life: 1.1, size: [160, 760], grow: 'out', color: ['#ffffff', GOLD], alpha: [0.9, 0.6, 0], spin: 25, glow: true, sizeVary: 0 },
  { image: 'w-blot', count: [5, 6], life: [0.7, 1.1], speed: [60, 220], drag: 2, area: 50, size: [80, 210], grow: 'out', color: ['#6a45c0', INK], alpha: [0.9, 0.7, 0], face: 'random' },
  { image: 'w-smoke', count: [9, 11], life: [1, 1.8], speed: [40, 190], drag: 1.4, gravity: -50, area: 60, size: [90, 220], color: ['#4a3288', INK], alpha: [0, 0.7, 0.5, 0], spin: [10, 50] },
  { look: 'soft', count: [18, 22], life: [0.8, 1.6], speed: [80, 360], drag: 1.8, gravity: -90, size: [22, 4], color: ['#ffffff', '#c9a8ff'], glow: true },
];
/** Blossom drifting over the picture. */
export const PETALS: ParticleDef = { image: 'w-petal', count: 1, life: [5, 7], speed: [30, 70], angle: 235, spread: 40, gravity: 6, area: 420, size: [15, 13], color: ['#ffe3ea', '#ffc0d0'], pickColor: true, alpha: [0, 0.9, 0.9, 0], spin: [20, 80] };
/** Fireflies over the yard. */
export const FIREFLIES: ParticleDef = { look: 'soft', count: 1, life: [2.6, 4], speed: [6, 24], area: 480, gravity: -4, size: [9, 12], color: ['#d8ff9a', '#9be86a'], alpha: [0, 0.75, 0.25, 0.75, 0], glow: true };
/** Small fires under the night sky of the title. */
export const EMBERS: ParticleDef = { look: 'soft', count: 1, life: [2.5, 4.5], speed: [14, 40], angle: 80, spread: 50, area: 300, size: [10, 3], color: ['#ffd08a', '#ff7a3c'], alpha: [0, 0.8, 0.5, 0], glow: true };
