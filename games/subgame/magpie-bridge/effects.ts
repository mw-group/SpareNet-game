// What every event on the river looks like in particles: star dust, ripples, feathers, moonlight.
// The night is dark, so most of it glows. Everything drifts like water and fades softly; nothing flickers.
import type { ParticleDef } from '../../../engine/api/fx';

/** A stone of the bridge turns into light. */
export const lit = (hue: string): ParticleDef[] => [
  { look: 'soft', count: 1, life: 0.45, size: [70, 150], grow: 'out', sizeVary: 0, color: hue, alpha: [0.7, 0], glow: true },
  { look: 'star', count: [4, 6], life: [0.6, 1.1], speed: [40, 170], drag: 1.8, gravity: -50, area: 16, size: [24, 0], color: ['#ffffff', hue], spin: [20, 90], glow: true },
];
/** Dust behind a flying magpie, and now and then a feather. */
export const wake: ParticleDef = { look: 'soft', life: [0.5, 0.9], speed: [4, 20], size: [14, 3], color: ['#fff6e0', '#9db4ff'], alpha: [0.8, 0], glow: true };
export const feathers: ParticleDef = { look: 'leaf', count: [5, 7], life: [1.4, 2.2], speed: [40, 150], angle: 90, spread: 160, drag: 1.4, gravity: 90, area: 180, size: [20, 16], color: ['#dfe6ff', '#8fa2ea', '#ffffff'], pickColor: true, alpha: [1, 0.9, 0], spin: [20, 80] };
/** A stone comes to rest on the river bed. */
export const ripple: ParticleDef[] = [
  { look: 'ring', count: 1, life: 0.55, size: [30, 104], grow: 'out', sizeVary: 0, color: '#9db4ff', alpha: [0.5, 0], glow: true },
  { look: 'soft', count: 3, life: [0.4, 0.7], speed: [30, 90], angle: 90, spread: 140, drag: 2, area: 20, size: [12, 3], color: '#dfe6ff', alpha: [0.8, 0], glow: true },
];
/** Someone is glad to be touched. */
export const fond: ParticleDef = { look: 'leaf', count: 4, life: [0.9, 1.3], speed: [24, 60], angle: 90, spread: 60, drag: 1, area: 14, size: [20, 12], color: ['#ff9db8', '#ffc7d6'], pickColor: true, alpha: [0, 1, 0] };
/** A stone sinks to its place at once and leaves a line of light. */
export const plunge: ParticleDef = { look: 'soft', life: [0.35, 0.6], speed: [2, 10], area: 10, size: [22, 4], color: ['#ffffff', '#9db4ff'], alpha: [0.55, 0], glow: true };
/** The bank answers when stones of one colour hold on to it. */
export const hold: ParticleDef = { look: 'star', count: 4, life: [0.7, 1.1], speed: [16, 60], drag: 1.5, area: 24, size: [20, 0], color: ['#ffffff', '#b8ffe6'], spin: [20, 60], glow: true };
/** Something falls beside a cloud. */
export const puff: ParticleDef = { look: 'smoke', count: 3, life: [0.6, 0.9], speed: [16, 50], drag: 1.6, area: 24, size: [26, 60], color: ['#c6cdf0', '#8088b8'], alpha: [0, 0.4, 0], spin: [4, 16] };
/** A cloud is blown away. */
export const blown: ParticleDef = { look: 'smoke', count: 7, life: [0.6, 1.1], speed: [30, 120], drag: 1.6, area: 20, size: [40, 100], color: ['#c6cdf0', '#8088b8'], alpha: [0, 0.6, 0], spin: [6, 26] };
/** The falling stones change into moon stones. */
export const moonlight: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.6, size: [80, 200], grow: 'out', sizeVary: 0, color: '#fff3b8', alpha: [0.8, 0], glow: true },
  { look: 'star', count: 6, life: [0.6, 1], speed: [40, 150], drag: 1.8, size: [24, 0], color: ['#ffffff', '#fff3b8'], spin: [20, 80], glow: true },
];
/** The two meet: petals and light. */
export const meeting: ParticleDef[] = [
  { look: 'soft', count: 1, life: 1, size: [140, 420], grow: 'out', sizeVary: 0, color: '#ff9db8', alpha: [0.7, 0], glow: true },
  { look: 'leaf', count: [22, 28], life: [1.4, 2.4], speed: [80, 330], angle: 90, spread: 160, drag: 1.4, gravity: 160, size: [24, 18], color: ['#ffb7cf', '#ff8fb0', '#ffe9a8', '#ffffff'], pickColor: true, alpha: [1, 1, 0.8, 0], spin: [30, 120] },
  { look: 'star', count: 10, life: [0.8, 1.4], speed: [60, 240], drag: 1.6, size: [28, 0], color: ['#ffffff', '#ffd15c'], spin: [20, 90], glow: true },
];
export const starLands: ParticleDef[] = [
  { look: 'soft', count: 1, life: 0.45, size: [110, 230], grow: 'out', sizeVary: 0, color: '#ffc83d', alpha: [0.7, 0] },
  { look: 'star', count: 6, life: [0.6, 1], speed: [50, 170], drag: 1.8, gravity: 90, size: [24, 0], color: ['#ffffff', '#ffc83d'], spin: [30, 90] },
];
/** Star dust drifting down the river, and over the whole sky. */
export const current: ParticleDef = { look: 'soft', life: [5, 8], speed: [14, 34], angle: 270, spread: 24, area: 300, size: [9, 7], color: ['#dfe6ff', '#9db4ff'], alpha: [0, 0.5, 0.5, 0], glow: true };
export const sky: ParticleDef = { look: 'star', life: [5, 8], speed: [2, 8], area: 420, size: [15, 13], color: ['#ffffff', '#ffe9a8'], pickColor: true, alpha: [0, 0.7, 0.7, 0], glow: true };
