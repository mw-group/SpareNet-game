// Hedgehog's Basket, the look: everything drawn from shapes around its centre.
// A name listed in IMAGES is drawn from its file instead.

/** Pictures by name. A name that is missing here is drawn from shapes. */
export const IMAGES: Record<string, string> = {};

/** One shape: circle [x, y, radius, colour] or box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string];

/** Width of a place at scale 1. Small boards are drawn larger. */
export const CELL = 94;
const DARK = '#2b1d15';
const GOODS = '#c8641a';
const POISON = '#6a3fa0';

const leaf = (face: string, side: string, vein: string): Part[] => [
  ['r', 0, -5, 86, 84, side, 30], ['r', 0, 1, 86, 84, face, 30], ['r', 0, 0, 78, 5, vein, 2, 45],
  ['r', -4, 17, 30, 4, vein, 2, 90], ['r', 16, -4, 30, 4, vein, 2, 0], ['r', -22, -1, 24, 4, vein, 2, 90], ['r', -3, -22, 24, 4, vein, 2, 0],
];
const spikes = (r: number, size: number, from: number, to: number, n: number, color: string): Part[] => Array.from({ length: n }, (_, i): Part => {
  const a = from + ((to - from) * i) / (n - 1), t = (a * Math.PI) / 180;
  return ['r', Math.cos(t) * r, Math.sin(t) * r, size, size, color, 2, a + 45];
});

const ART: Record<string, Part[]> = {
  leaf0: leaf('#e2852f', '#ac5a17', '#f3b167'),
  leaf1: leaf('#cf4f33', '#952f1d', '#e88a6d'),
  leaf2: leaf('#e0ac2d', '#a97a12', '#f4d272'),
  leaf3: leaf('#93a13c', '#657020', '#bcc870'),
  // Good: a wide smooth cap. Poisonous: a steep pointed cap with spots.
  good: [['r', 0, -15, 22, 30, '#d9b98a', 9], ['r', 0, -13, 20, 28, '#f7e3bf', 9], ['c', -15, 6, 17, '#a24c10'], ['c', 15, 6, 17, '#a24c10'], ['r', 0, 8, 62, 26, '#a24c10', 13], ['r', 0, 13, 56, 26, GOODS, 13], ['c', 0, 17, 17, GOODS], ['r', -12, 20, 18, 7, '#eb9a55', 3, 20]],
  bad: [['r', 0, -18, 14, 28, '#b7a6cf', 5], ['r', 0, -17, 11, 26, '#e9dff5', 5], ['r', 0, 2, 44, 44, '#43237a', 6, 45], ['r', 0, -13, 66, 12, '#43237a', 6], ['r', 0, 6, 38, 38, POISON, 5, 45], ['r', 0, -9, 56, 10, POISON, 5], ['c', 0, 18, 6, '#ffffff'], ['c', -13, 0, 5, '#ffffff'], ['c', 13, 1, 6, '#ffffff'], ['c', 0, -4, 4, '#ffffff']],
  sign: [['r', 0, -20, 9, 40, '#7a4a22', 3], ['r', 0, 9, 45, 45, '#ffffff', 7, 45], ['r', 0, 9, 37, 37, POISON, 5, 45], ['r', 0, 15, 7, 20, '#ffffff', 3], ['c', 0, -3, 4.5, '#ffffff']],
  stone: [['r', 0, -8, 78, 58, '#7d8279', 26], ['r', 0, -2, 76, 56, '#a3a89d', 26], ['r', -10, 8, 36, 18, '#c3c8bb', 9], ['c', 20, -14, 6, '#8b9086']],
  cross: [['r', 0, 0, 58, 13, '#ffffff', 5, 45], ['r', 0, 0, 58, 13, '#ffffff', 5, -45], ['r', 0, 0, 52, 7, '#e02f3a', 3, 45], ['r', 0, 0, 52, 7, '#e02f3a', 3, -45]],
  heart: [['c', -8, 5, 10, '#ff5d6c'], ['c', 8, 5, 10, '#ff5d6c'], ['r', 0, -1, 22, 22, '#ff5d6c', 3, 45], ['c', -9, 7, 3, '#ffc2c8']],
  noheart: [['c', -8, 5, 10, '#4a2b16'], ['c', 8, 5, 10, '#4a2b16'], ['r', 0, -1, 22, 22, '#4a2b16', 3, 45]],
  star: [['r', 0, 0, 34, 34, '#ffc83d', 6], ['r', 0, 0, 34, 34, '#ffc83d', 6, 45]],
  nostar: [['r', 0, 0, 34, 34, '#dccfb8', 6], ['r', 0, 0, 34, 34, '#dccfb8', 6, 45]],
  basket: [['r', 0, 12, 50, 44, '#7a4a22', 22], ['r', 0, 11, 38, 34, '#f3e3c0', 17], ['r', 0, -11, 62, 34, '#7a4a22', 10], ['r', 0, -9, 58, 30, '#b9793a', 9], ['r', 0, -4, 58, 4, '#8f5a27', 2], ['r', 0, -14, 58, 4, '#8f5a27', 2], ['r', -14, -9, 4, 28, '#8f5a27', 2], ['r', 14, -9, 4, 28, '#8f5a27', 2]],
  hedgehog: [
    ['r', -34, -52, 24, 16, '#8a5a38', 7], ['r', 26, -52, 24, 16, '#8a5a38', 7],
    ...spikes(56, 26, 28, 262, 13, '#4a3226'), ['c', -6, 0, 54, '#5d4030'], ...spikes(38, 16, 40, 250, 8, '#7b5742'), ...spikes(20, 13, 60, 240, 5, '#7b5742'),
    ['c', 30, -16, 34, '#f0cfa0'], ['r', 56, -20, 34, 24, '#f0cfa0', 11, -8], ['c', 74, -19, 8, DARK], ['c', 38, -4, 6, DARK], ['c', 40, -2, 2, '#ffffff'], ['c', 28, -28, 7, '#f0a58a'], ['c', 8, 16, 11, '#d9ac7a'], ['c', 9, 15, 6, '#f0a58a'],
  ],
};

/** Size on screen of every picture, whatever the size of its file. */
export const SIZES: Record<string, { width: number; height: number }> = {
  leaf0: { width: 90, height: 90 }, leaf1: { width: 90, height: 90 }, leaf2: { width: 90, height: 90 }, leaf3: { width: 90, height: 90 },
  good: { width: 68, height: 66 }, bad: { width: 68, height: 72 }, sign: { width: 66, height: 82 }, stone: { width: 82, height: 66 },
  heart: { width: 40, height: 36 }, noheart: { width: 40, height: 36 }, star: { width: 50, height: 50 }, nostar: { width: 50, height: 50 },
  basket: { width: 66, height: 66 }, hedgehog: { width: 156, height: 136 },
};

export const look = (name: string): Part[] => (IMAGES[name] ? [['i', name]] : ART[name] ?? []);

/** The ground of a number: round for good mushrooms, a diamond for poisonous ones. */
export function chip(kind: 'good' | 'bad', state: 'full' | 'zero' | 'unknown', x = 0): Part[] {
  const color = state === 'zero' ? '#e6d2a4' : state === 'unknown' ? '#8d8272' : kind === 'good' ? GOODS : POISON;
  return kind === 'good' ? [['c', x, 0, 21, color]] : [['r', x, 0, 32, 32, color, 5, 45]];
}
