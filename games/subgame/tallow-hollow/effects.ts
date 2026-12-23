// The Last Night of Tallow Hollow, particles drawn over the stage where something happens in it.
// Sizes are for something four metres away; scene.ts scales them with the distance. Nothing flickers or shakes.
import type { ParticleDef } from '../../../engine/api/fx';

const WAX = ['#fff3d2', '#efdcae', '#d3b87c'];

/** A bullet breaks wax off: crumbs and a warm puff, no blood. */
export const chips: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.18, size: [26, 64], color: '#ffe2a0', alpha: [0.8, 0], glow: true },
  { look: 'shard', count: [6, 9], life: [0.35, 0.7], speed: [90, 280], angle: 90, spread: 230, drag: 1.4, gravity: 620, size: [15, 6], color: WAX, pickColor: true, alpha: [1, 1, 0], spin: [60, 260] },
];
/** The candle on the head is hit: it goes out in a small bright shower. */
export const snuffed: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.3, size: [50, 130], color: '#ffcf70', alpha: [0.9, 0], glow: true },
  { look: 'spark', count: [9, 12], life: [0.35, 0.7], speed: [120, 340], drag: 2, gravity: 380, size: [30, 8], color: ['#ffffff', '#ffd98a', '#ff9a3a'], face: 'flight', glow: true },
  { look: 'shard', count: [6, 8], life: [0.4, 0.8], speed: [80, 260], drag: 1.4, gravity: 620, size: [14, 5], color: WAX, pickColor: true, alpha: [1, 1, 0], spin: [60, 260] },
];
/** Hard wax keeps the bullet off. */
export const clink: ParticleDef[] = [{ look: 'spark', count: [5, 7], life: [0.15, 0.3], speed: [160, 360], drag: 3, size: [30, 8], color: ['#ffffff', '#cfe6ff'], face: 'flight', glow: true }];
/** The shell falls off in big pieces. */
export const crack: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.35, size: [80, 210], color: '#fff0c8', alpha: [0.8, 0], glow: true },
  { look: 'shard', count: [16, 20], life: [0.6, 1.1], speed: [120, 380], angle: 90, spread: 300, drag: 1.1, gravity: 640, area: 40, size: [30, 14], color: WAX, pickColor: true, alpha: [1, 1, 0], spin: [40, 200] },
];
/** Someone sinks back into a puddle: slow warm smoke from where the flame was. */
export const rest: ParticleDef[] = [
  { look: 'smoke', count: [4, 5], life: [1.2, 2], speed: [14, 46], angle: 90, spread: 50, drag: 0.6, gravity: -30, area: 14, size: [26, 90], color: ['#d8cbb0', '#8f8798'], alpha: [0, 0.4, 0.2, 0], spin: [6, 24] },
  { look: 'soft', count: [5, 7], life: [0.8, 1.5], speed: [16, 60], angle: 90, spread: 90, drag: 0.8, gravity: -46, area: 24, size: [12, 2], color: ['#ffe9b0', '#ffb04a'], glow: true },
];
const dust: ParticleDef = { look: 'smoke', count: 3, life: [0.35, 0.6], speed: [16, 60], drag: 2, area: 4, size: [14, 44], color: '#b9b1b6', alpha: [0.6, 0], spin: [10, 40] };
/** A shot into a wall or the ground: dust and grit. */
export const wall: ParticleDef[] = [dust, { look: 'shard', count: [4, 6], life: [0.3, 0.6], speed: [70, 200], angle: 90, spread: 200, drag: 1.2, gravity: 620, size: [9, 4], color: ['#d8cfcf', '#9b9199', '#6f6872'], pickColor: true, alpha: [1, 1, 0], spin: [60, 240] }];
/** Into wood: long splinters. */
export const wood: ParticleDef[] = [
  { ...dust, count: 2, color: '#b08a62', alpha: [0.5, 0] },
  { look: 'shard', count: [7, 10], life: [0.4, 0.8], speed: [80, 260], angle: 90, spread: 220, drag: 1.2, gravity: 600, size: [17, 8], color: ['#e2b27a', '#b07a45', '#7c4e2c'], pickColor: true, alpha: [1, 1, 0], spin: [60, 260] },
];
/** Into iron: sparks that spring off. */
export const iron: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.16, size: [18, 48], color: '#ffe2a0', alpha: [0.8, 0], glow: true },
  { look: 'spark', count: [7, 10], life: [0.2, 0.45], speed: [140, 340], drag: 2.4, gravity: 420, size: [24, 6], color: ['#ffffff', '#ffd98a', '#ff9a3a'], face: 'flight', glow: true },
];
export const glass: ParticleDef[] = [{ look: 'shard', count: [12, 16], life: [0.5, 1], speed: [60, 240], angle: 90, spread: 240, drag: 0.8, gravity: 640, area: 12, size: [18, 8], color: ['#f2fbff', '#a9d4ee', '#ffdf9a'], pickColor: true, alpha: [0.95, 0.9, 0], spin: [60, 260] }];
/** A crate falls apart. */
export const planks: ParticleDef[] = [
  { ...dust, count: 6, life: [0.7, 1.3], speed: [30, 110], area: 40, size: [50, 150], color: '#a88b6c', alpha: [0, 0.45, 0.2, 0] },
  { look: 'shard', count: [18, 24], life: [0.5, 1], speed: [110, 380], angle: 90, spread: 260, drag: 1, gravity: 640, area: 40, size: [26, 12], color: ['#e2b27a', '#b07a45', '#7c4e2c'], pickColor: true, alpha: [1, 1, 0], spin: [60, 260] },
];
/** Smoke from the barrel after a shot, thin enough to aim through. */
export const barrel: ParticleDef[] = [{ look: 'smoke', count: 3, life: [0.8, 1.4], speed: [16, 40], angle: 90, spread: 40, drag: 0.8, gravity: -50, area: 4, size: [16, 74], color: ['#e8dcc8', '#9a97a8'], alpha: [0, 0.5, 0.24, 0], spin: [6, 24] }];
export const barrels: ParticleDef[] = [{ ...barrel[0], count: 5, life: [0.9, 1.6], speed: [20, 70], spread: 80, area: 10, size: [26, 130] }];
/** Fire from the barrel: a few bright streaks forward and up. */
export const fire: ParticleDef[] = [{ look: 'spark', count: [4, 6], life: [0.08, 0.16], speed: [260, 520], angle: 110, spread: 90, drag: 5, size: [40, 12], color: ['#ffffff', '#ffd98a', '#ff9a3a'], face: 'flight', glow: true }];
/** A burning head bursts. */
export const burst: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.4, size: [150, 420], grow: 'out', color: ['#fff3c8', '#ffa040'], alpha: [0.9, 0], glow: true },
  { look: 'soft', count: [12, 16], life: [0.4, 0.9], speed: [90, 330], drag: 2.4, area: 24, size: [80, 14], color: ['#fff0b8', '#ffb347', '#e25a2a'], alpha: [1, 0.8, 0], glow: true },
  { look: 'shard', count: [12, 16], life: [0.6, 1.1], speed: [160, 460], angle: 90, spread: 260, drag: 1, gravity: 640, size: [24, 10], color: WAX, pickColor: true, alpha: [1, 1, 0], spin: [60, 240] },
  { look: 'smoke', count: [5, 6], life: [1, 1.8], speed: [20, 80], drag: 1.2, gravity: -40, area: 30, size: [70, 190], color: ['#6d5a5a', '#3c3440'], alpha: [0, 0.45, 0.25, 0], spin: [6, 24], delay: 0.1 },
];
/** Hot wax from the Chandler's ladle lands. */
export const splash: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.3, size: [70, 190], color: '#ffc45a', alpha: [0.8, 0], glow: true },
  { look: 'drop', count: [12, 16], life: [0.4, 0.8], speed: [120, 340], angle: 90, spread: 130, gravity: 760, size: [18, 8], color: ['#fff0b8', '#ffbe50'], face: 'flight', alpha: [1, 1, 0] },
];
/** The arc lamp on wax: drops that boil away. */
export const melt: ParticleDef[] = [{ look: 'soft', count: 2, life: [0.25, 0.5], speed: [20, 90], angle: 90, spread: 160, gravity: 60, area: 14, size: [26, 6], color: ['#e8fcff', '#8fe6ff', '#ffd98a'], glow: true }];
export const taken: ParticleDef[] = [{ look: 'ring', count: 1, life: 0.4, size: [30, 130], grow: 'out', sizeVary: 0, color: '#ffe2a0', alpha: [0.7, 0], glow: true }, { look: 'star', count: 6, life: [0.4, 0.8], speed: [40, 150], drag: 2, gravity: -60, size: [20, 0], color: ['#ffffff', '#ffd98a'], spin: [20, 90], glow: true }];
/** A candle takes the flame: the light the player stands in. */
export const kindled: ParticleDef[] = [
  { look: 'soft', count: 1, life: 1.1, size: [80, 360], grow: 'out', color: '#ffc45a', alpha: [0.6, 0], glow: true },
  { look: 'soft', count: [14, 18], life: [1, 2], speed: [16, 90], angle: 90, spread: 120, drag: 0.7, gravity: -50, area: 36, size: [15, 2], color: ['#fff6dc', '#ffc45a'], glow: true },
];
/** Specks that float in lamp light, over the whole picture. */
export const motes: ParticleDef = { look: 'soft', life: [5, 8], speed: [3, 12], area: 620, size: [7, 5], color: ['#ffe2a8', '#c9d6ff'], pickColor: true, alpha: [0, 0.22, 0.22, 0], glow: true };
