// What happens in the tower, in particles. Short and bright at the start, then drifting away; nothing flickers.
import type { ParticleDef } from '../../../engine/api/fx';

/** The sword strikes. `power` grows from 1 to about 2. */
export const strike = (power: number): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.22, size: [50 * power, 110 * power], grow: 'out', sizeVary: 0, color: ['#ffffff', '#ffd98a'], alpha: [0.75, 0], glow: true },
  { look: 'spark', count: Math.round(5 * power), life: [0.18, 0.34], speed: [160 * power, 330 * power], drag: 3, size: [28, 8], color: ['#ffffff', '#ffc857'], face: 'flight', glow: true },
];
/** The hero is hit. */
export const hurt: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.3, size: [60, 120], grow: 'out', sizeVary: 0, color: '#ff6a58', alpha: [0.5, 0], glow: true },
  { look: 'shard', count: [3, 5], life: [0.3, 0.5], speed: [90, 200], gravity: 420, size: [14, 6], color: ['#ff8a76', '#b8372c'], spin: [80, 240] },
];
/** The shield takes everything. */
export const block: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.35, size: [40, 100], grow: 'out', sizeVary: 0, color: '#a9c8ff', alpha: [0.8, 0], glow: true },
  { look: 'spark', count: 5, life: [0.18, 0.32], speed: [140, 260], drag: 3, size: [20, 7], color: ['#ffffff', '#7aa7f0'], face: 'flight', glow: true },
];
/** A lost thing remembers whose it is and goes home: it dissolves into rising light. */
export const home = (big = 1): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.7, size: [80 * big, 190 * big], grow: 'out', sizeVary: 0, color: '#ffe6a3', alpha: [0.7, 0], glow: true },
  { look: 'star', count: Math.round(8 * big), life: [0.7, 1.3], speed: [30, 110 * big], angle: 90, spread: 80, gravity: -60, drag: 1, area: 26 * big, size: [22, 4], color: ['#ffffff', '#ffd15c'], spin: [20, 80], glow: true },
  { look: 'smoke', count: Math.round(3 * big), life: [0.5, 0.8], speed: [20, 60], area: 30 * big, size: [40, 90], color: '#e9dcff', alpha: [0, 0.35, 0] },
];
export const pickup = (color: string): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.4, size: [50, 120], grow: 'out', sizeVary: 0, color: color, alpha: [0.6, 0], glow: true },
  { look: 'dot', count: [6, 8], life: [0.4, 0.8], speed: [30, 90], angle: 90, spread: 90, gravity: -40, area: 20, size: [11, 2], color: ['#ffffff', color], glow: true },
];
export const splinters: ParticleDef[] = [
  { look: 'shard', count: [9, 12], life: [0.4, 0.8], speed: [80, 230], gravity: 620, area: 26, size: [18, 8], color: ['#8a5a34', '#c08a52', '#5d3a22'], pickColor: true, spin: [80, 260] },
  { look: 'smoke', count: 4, life: [0.4, 0.7], speed: [20, 60], area: 34, size: [40, 90], color: '#e8d8bc', alpha: [0, 0.4, 0] },
];
export const rubble: ParticleDef[] = [
  { look: 'shard', count: [12, 16], life: [0.5, 0.9], speed: [70, 230], gravity: 680, area: 30, size: [24, 12], color: ['#8d9aa0', '#6a767c', '#b9c2c4'], pickColor: true, spin: [60, 200] },
  { look: 'smoke', count: 6, life: [0.6, 1], speed: [20, 70], area: 40, size: [60, 130], color: '#cfd5d3', alpha: [0, 0.45, 0] },
];
export const dust: ParticleDef = { look: 'smoke', count: 2, life: [0.3, 0.5], speed: [10, 40], angle: 90, spread: 160, area: 10, size: [14, 34], color: '#e8dcc6', alpha: [0, 0.32, 0] };
export const arrive: ParticleDef[] = [{ look: 'ring', count: 1, life: 0.5, size: [40, 130], grow: 'out', sizeVary: 0, color: '#fff0c4', alpha: [0.6, 0], glow: true }];
export const motes: ParticleDef = { look: 'soft', life: [5, 8], speed: [6, 16], angle: 90, spread: 90, area: 330, size: [7, 4], color: '#ffe9b8', alpha: [0, 0.45, 0], glow: true };
