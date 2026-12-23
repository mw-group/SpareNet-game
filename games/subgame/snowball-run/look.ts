// Colours and 3D models. Everything with a shape of its own was made in Blender (blender/slope.py) and lies in assets/*.glb;
// tracks, shadows, steam and other see-through things are built here from simple parts.
// One unit is about one metre: x right, y up, z down the slope.
import type { Mood, Part, Stage3D } from '../../../engine/api/stage3d';

export const W = 540;
export const H = 960;
export const PAL = { ink: '#1d2b4f', paper: '#ffffff', gold: '#ffd257', dim: '#c4d3ee', main: '#e4593f', mainInk: '#741d14', side: '#33538c', bar: '#1d2b4fd9', small: '#56c8b4', wood: '#d39a5b', ice: '#7cc4f5' };

/** The slope drops this much per metre. Things on the ground are tipped by LEAN degrees. */
export const DROP = 0.2;
export const LEAN = (Math.atan(DROP) * 180) / Math.PI;
export const groundY = (z: number): number => -DROP * z;
export const TILE = 24;

/** Morning, noon, sunset, night: three slopes each. */
export const MOODS: Mood[] = [
  { sky: { top: '#3f8fe6', horizon: '#bcdcfb', bottom: '#d3e6fb' }, fog: { color: '#cfe3fb', near: 50, far: 90 }, tint: '#ffffff' },
  { sky: { top: '#2f86de', horizon: '#c8e8ff', bottom: '#dcefff' }, fog: { color: '#c4e2fb', near: 52, far: 90 }, tint: '#ffffff' },
  { sky: { top: '#5a4fa3', horizon: '#ffa684', bottom: '#f2b7b0' }, fog: { color: '#f0b5b0', near: 47, far: 88 }, tint: '#ffdfd6' },
  { sky: { top: '#0c1740', horizon: '#48659f', bottom: '#33497f' }, fog: { color: '#3c5488', near: 44, far: 86 }, tint: '#a3b4ea' },
];

/** Things that turn from red to green when the ball is big (or small) enough; the green one has 'Go' after its name. */
const CHANGE = ['fence', 'fenceGo', 'ice', 'iceGo', 'crate', 'crateGo', 'lampNo', 'lampGo'];
/** The files from Blender, by the names the stage uses. */
export const MODELS: Record<string, string> = Object.fromEntries([
  'ground0', 'ground1', 'ground2', 'powder', 'warm', 'ball', ...CHANGE, 'wall', 'rock', 'bell', 'goldBell', 'pine', 'house0', 'house1', 'post', 'arch', 'head', 'twig', 'rider',
].map((name) => [name, name + '.glb']));

type V = [number, number, number];
const box = (size: V, at: V, color: string, more: Partial<Extract<Part, { kind: 'box' }>> = {}): Part => ({ kind: 'box', size, at, color, ...more });
const ball = (radius: number, at: V, color: string, more: Partial<Extract<Part, { kind: 'sphere' }>> = {}): Part => ({ kind: 'sphere', radius, at, color, ...more });


/** One tree of a wood: metres along the slope from the start of the wood, how far out, how it is turned, its size. */
export interface Tree { z: number; x: number; ry: number; k: number }
/** Trees stand in woods of this many metres, one model each: a slope full of single trees is slow to draw. */
export const WOOD_LONG = 13.5;
const noise = (n: number): number => { const v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
export const WOODS: Tree[][] = [0, 1, 2, 3, 4].map((w) => [0, 1, 2].filter((i) => w === 0 || i !== w - 1 || w > 3).map((i) => {
  const n = w * 40 + i * 7;
  return { z: i * 4.5 + noise(n) * 3 - 1.5, x: 9.6 + noise(n + 1) * noise(n + 2) * 20, ry: noise(n + 3) * 360, k: 0.8 + noise(n + 4) * 0.7 };
}));

/** Makes the models that are not files. */
export function makeModels(s: Stage3D): void {
  WOODS.forEach((trees, w) => { for (const side of [-1, 1]) s.model(`wood${w}${side}`, trees.map((t): Part => ({ kind: 'glb', name: 'pine', bright: true, at: [side * t.x, groundY(t.z) + 0.2, t.z], turn: [0, t.ry, 0], scale: t.k }))); });
  // The grounds have two materials that differ only in their gloss: one piece each.
  for (const name of ['ground0', 'ground1', 'ground2', 'wall']) s.model(name, [{ kind: 'glb', name, bright: true }]);
  // Only models built here can take each other's place, so the files that do are worked into one each.
  for (const name of CHANGE) s.model('+' + name, [{ kind: 'glb', name, bright: true }], name.startsWith('lamp') ? 'shine' : 'solid');
  s.model('track', [box([1, 0.02, 1.53], [0, 0.035, 0], '#93b9ee', { bright: true }), ...[-0.5, 0.5].map((x) => box([0.09, 0.03, 1.53], [x, 0.045, 0], '#d9e9ff', { bright: true }))]);
  s.model('shadow', [1, 0.88, 0.74].map((k, i): Part => ({ kind: 'cylinder', radius: k, height: 0.01, sides: 24, at: [0, i * 0.008, 0], color: '#27407820', bright: true })), 'clear');
  // The ball turns; a still, see-through shell carries light and shade.
  s.model('ballShade', [{ kind: 'sphere', radius: 1.04, detail: 14, color: '#8fb0ea30' }], 'clear');
  s.model('puff', [ball(0.5, [0, 0, 0], '#ffffff55', { detail: 6, bright: true })], 'clear');
}
