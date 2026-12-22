// Toybox Golf, the look: everything drawn from shapes around its centre.
// A name listed in IMAGES is drawn from its file instead.

import type { Coat } from './rules';

/** Pictures by name. A name that is missing here is drawn from shapes. */
export const IMAGES: Record<string, string> = {};

/** One shape: circle [x, y, radius, colour] or box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string];

const INK = '#33384d';
export const COATS: Record<Coat, string> = { dry: '#ffffff', wet: '#49b6f2', honey: '#f0a020', magnet: '#e8433f' };
const BRICKS: [face: string, side: string, stud: string][] = [
  ['#ef4f4f', '#b93238', '#ff7a74'], ['#2f86e0', '#1f5fa8', '#62a9f0'], ['#ffc42e', '#d1930f', '#ffdb75'], ['#27a968', '#187a48', '#55c78c'],
];

// The coat shows on the whole ball: blue with a shine, amber with drips, or red and blue like a magnet.
const ART: Record<string, Part[]> = {
  'ball-dry': [['c', 0, 0, 16, '#b9c2d3'], ['c', 0, 1, 14.5, '#ffffff'], ['c', -5, 6, 3, '#e3e8f0'], ['c', 5, 3, 2, '#d5dce8'], ['c', 0, -5, 2, '#d5dce8']],
  'ball-wet': [['c', 0, 0, 20, '#bfe8ff'], ['c', 0, 0, 16, '#1f86c9'], ['c', 0, 1, 14.5, '#49b6f2'], ['c', -5, 6, 4.5, '#ffffff'], ['c', 6, -5, 2, '#d9f3ff']],
  'ball-honey': [['c', -11, -10, 7, '#f0a020'], ['c', 12, -9, 6, '#f0a020'], ['c', 1, -15, 6, '#f0a020'], ['c', 0, 0, 17, '#c67a0c'], ['c', 0, 1, 15, '#f0a020'], ['c', -5, 6, 4, '#ffe2a0'], ['c', 5, -3, 3, '#ffc95a']],
  'ball-magnet': [['c', 0, 0, 17, INK], ['r', 0, 7, 24, 13, '#e8433f', 6], ['r', 0, -7, 24, 13, '#3d6fe0', 6], ['r', 0, 0, 30, 5, '#ffffff'], ['c', -5, 9, 2.5, '#ffc1bd']],
// A horseshoe on a dark disc.
  magnet: [['c', 0, -4, 28, '#23273a'], ['c', 0, 0, 28, '#4a5270'], ['c', 0, 4, 18, '#e8433f'], ['c', 0, 4, 7, '#4a5270'], ['r', 0, -7, 14, 22, '#4a5270'], ['r', -12.5, -5, 11, 18, '#e8433f'], ['r', 12.5, -5, 11, 18, '#e8433f'], ['r', -12.5, -14, 11, 9, '#ffffff'], ['r', 12.5, -14, 11, 9, '#ffffff']],
  pipe: [['c', 0, 0, 34, '#187a48'], ['c', 0, 2, 32, '#3cc47f'], ['c', 0, 0, 24, '#123b2b']],
  mouth: [['c', 0, 0, 30, '#187a48'], ['c', 0, 2, 28, '#8fe3b8'], ['c', 0, 0, 20, '#187a48']],
  button: [['c', 0, 0, 34, '#5f667d'], ['c', 0, 1, 31, '#dfe4ee'], ['c', 0, 0, 22, '#7a5cc9'], ['c', -6, 7, 5, '#b7a3ee']],
  pressed: [['c', 0, 0, 34, '#5f667d'], ['c', 0, 1, 31, '#dfe4ee'], ['c', 0, 0, 22, '#54408f']],
  cup: [['c', 0, 0, 27, '#8a93a8'], ['c', 0, -1, 24, '#23273a']],
  flag: [['r', 0, 40, 5, 84, '#8a93a8', 2], ['r', 20, 68, 38, 25, '#ef4f4f', 4], ['r', 20, 68, 38, 7, '#ff8a84', 2]],
  star: [['r', 0, 0, 34, 34, '#ffc42e', 5], ['r', 0, 0, 34, 34, '#ffc42e', 5, 45]],
  nostar: [['r', 0, 0, 34, 34, '#d6dbe6', 5], ['r', 0, 0, 34, 34, '#d6dbe6', 5, 45]],
};

/** Size on screen of every picture, whatever the size of its file. */
export const SIZES: Record<string, { width: number; height: number }> = {
  'ball-dry': { width: 34, height: 34 }, 'ball-wet': { width: 42, height: 42 }, 'ball-honey': { width: 42, height: 42 }, 'ball-magnet': { width: 36, height: 36 },
  magnet: { width: 56, height: 60 }, pipe: { width: 70, height: 70 }, mouth: { width: 62, height: 62 }, button: { width: 70, height: 70 }, pressed: { width: 70, height: 70 },
  cup: { width: 56, height: 56 }, flag: { width: 84, height: 180 }, star: { width: 50, height: 50 }, nostar: { width: 50, height: 50 },
};

export function look(name: string): Part[] {
  return IMAGES[name] ? [['i', name]] : ART[name] ?? [];
}

/** Things of any size. */
export function brick(w: number, h: number, color: number): Part[] {
  const [face, side, stud] = BRICKS[color % BRICKS.length];
  const out: Part[] = [['r', 4, -10, w, h, '#33384d2e', 8], ['r', 0, -4, w, h, side, 7], ['r', 0, 2, w, h - 4, face, 7]];
  const nx = Math.max(1, Math.round(w / 48)), ny = Math.max(1, Math.round(h / 48));
  for (let i = 0; i < nx; i++) for (let k = 0; k < ny; k++) {
    const x = ((i + 0.5) / nx - 0.5) * w, y = ((k + 0.5) / ny - 0.5) * h + 2;
    const r = Math.min(12, w / nx / 2.9, h / ny / 2.9);
    out.push(['c', x, y - 2, r, side], ['c', x, y + 1, r, stud]);
  }
  return out;
}
export const puddle = (w: number, h: number): Part[] => [['r', 0, 0, w, h, '#2f9fe0', Math.min(w, h) / 2.4], ['r', 0, 2, w - 10, h - 12, '#69c9f7', Math.min(w, h) / 2.6], ['r', -w * 0.18, h * 0.17, w * 0.34, 7, '#d9f3ff', 3], ['r', w * 0.2, -h * 0.15, w * 0.2, 6, '#a9e2fd', 3]];
export const honey = (w: number, h: number): Part[] => [['r', 0, 0, w, h, '#d08410', Math.min(w, h) / 2.8], ['r', 0, 2, w - 10, h - 12, '#f6b23a', Math.min(w, h) / 3], ['c', -w * 0.3, h * 0.12, Math.min(12, h / 7), '#ffdc8c'], ['c', w * 0.22, -h * 0.14, Math.min(9, h / 9), '#ffdc8c'], ['c', w * 0.34, h * 0.2, Math.min(6, h / 12), '#ffdc8c']];
export function tape(w: number, h: number): Part[] {
  const out: Part[] = [['r', 0, 0, w, h, '#4a4f63', 6]];
  const n = Math.max(2, Math.round(w / 40));
  for (let i = 0; i < n; i++) out.push(['r', ((i + 0.5) / n - 0.5) * w, 0, w / n - 8, h - 20, i % 2 ? '#3d6fe0' : '#e8433f', 4]);
  return out;
}
export function towel(w: number, h: number): Part[] {
  const out: Part[] = [['r', 0, -3, w + 4, h + 4, '#e58ba6', 11], ['r', 0, 0, w, h, '#ffffff', 10]];
  for (const k of [-0.32, 0, 0.32]) out.push(['r', 0, k * h, w, h * 0.13, '#ff9fbc']);
  for (let i = 0; i < 9; i++) for (const e of [-1, 1]) out.push(['r', ((i + 0.5) / 9 - 0.5) * w, e * (h / 2 + 4), 5, 10, '#e58ba6', 2]);
  return out;
}
export const pit = (w: number, h: number): Part[] => [['r', 0, 0, w, h, '#1f2336', 16], ['r', 0, -5, w - 12, h - 14, '#363c58', 12], ['r', 0, -12, w - 26, h - 34, '#2a2f47', 9]];
export const drum = (r: number): Part[] => [['c', 4, -9, r, '#33384d2e'], ['c', 0, -4, r, '#c23b74'], ['c', 0, 1, r, '#f2689f'], ['c', 0, 1, r * 0.76, '#fff0d6'], ['c', 0, 1, r * 0.3, '#f2689f']];
export function door(w: number, h: number): Part[] {
  const out: Part[] = [['r', 0, -3, w, h, '#54408f', 6], ['r', 0, 1, w, h - 4, '#7a5cc9', 6]];
  const n = Math.max(2, Math.round(w / 46));
  for (let i = 0; i < n; i++) out.push(['r', ((i + 0.5) / n - 0.5) * w, 1, 9, h - 10, '#c9b9f5', 3]);
  return out;
}
export function train(w: number, h: number): Part[] {
  const out: Part[] = [['r', 4, -10, w, h, '#33384d2e', 12]];
  for (let i = 0; i < 4; i++) for (const e of [-1, 1]) out.push(['c', ((i + 0.5) / 4 - 0.5) * w * 0.9, e * (h / 2 - 2), 7, INK]);
  out.push(['r', 0, 0, w, h - 6, '#e07a1f', 11], ['r', 0, 3, w - 6, h - 14, '#ff9d42', 9], ['r', -w * 0.28, 2, w * 0.26, h - 18, '#33384d', 6], ['r', w * 0.1, 2, w * 0.3, h - 22, '#ffd9a8', 6], ['c', w * 0.36, 2, 8, '#fff3c4']);
  return out;
}
