// Tide Solitaire, the look: everything drawn from shapes around its centre.
// A name listed in IMAGES is drawn from its file instead.

/** Pictures by name. A name that is missing here is drawn from shapes. */
export const IMAGES: Record<string, string> = {};

/** One shape: circle [x, y, radius, colour] or box [x, y, width, height, colour, corner radius, angle]. */
export type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string];

const INK = '#23344d';
/** Card size on the beach. */
export const CARD_W = 100;
export const CARD_H = 140;
export const RED_SUIT = '#d6263b';
export const BLACK_SUIT = '#1b2436';

const ART: Record<string, Part[]> = {
  back: [['r', 0, -3, CARD_W, CARD_H, '#12516f', 12], ['r', 0, 0, CARD_W, CARD_H, '#ffffff', 12], ['r', 0, 0, CARD_W - 12, CARD_H - 12, '#1f8fc4', 9], ['c', 0, 0, 32, '#6cc6e8'], ['c', -9, 0, 22, '#1f8fc4'], ['c', 28, 42, 6, '#6cc6e8'], ['c', -28, -42, 6, '#6cc6e8'], ['c', -28, 42, 4, '#6cc6e8'], ['c', 28, -42, 4, '#6cc6e8']],
  shell: [['c', -22, 6, 15, '#ff9d86'], ['c', 22, 6, 15, '#ff9d86'], ['c', -12, 18, 16, '#ffb39f'], ['c', 12, 18, 16, '#ffb39f'], ['c', 0, 22, 16, '#ffc7b7'], ['r', 0, 0, 40, 34, '#ffb39f', 10], ['r', 0, -18, 26, 16, '#ff9d86', 6], ['r', -10, 6, 4, 34, '#f07f66', 2, 16], ['r', 0, 8, 4, 38, '#f07f66', 2], ['r', 10, 6, 4, 34, '#f07f66', 2, -16]],
  bucket: [['r', 0, 38, 84, 9, '#8b98ad', 4], ['r', -38, 22, 8, 36, '#8b98ad', 4], ['r', 38, 22, 8, 36, '#8b98ad', 4], ['r', 0, -14, 68, 62, '#c93a48', 12], ['r', 0, -8, 80, 44, '#e8505b', 10], ['r', 0, 12, 92, 16, '#ff7e83', 8], ['r', 0, 14, 74, 8, '#43b4e4', 4], ['r', -22, -14, 9, 36, '#ff9ba0', 4]],
  star: [['r', 0, 0, 34, 34, '#ffc83d', 6], ['r', 0, 0, 34, 34, '#ffc83d', 6, 45]],
  nostar: [['r', 0, 0, 34, 34, '#d3dce6', 6], ['r', 0, 0, 34, 34, '#d3dce6', 6, 45]],
  starfish: [['c', 0, 0, 15, '#f7936f'], ['r', 0, 17, 13, 30, '#f7936f', 6], ['r', 16, 5, 13, 30, '#f7936f', 6, -72], ['r', -16, 5, 13, 30, '#f7936f', 6, 72], ['r', 10, -14, 13, 30, '#f7936f', 6, 36], ['r', -10, -14, 13, 30, '#f7936f', 6, -36], ['c', 0, 0, 4, '#ffd2bf'], ['c', 0, 16, 3, '#ffd2bf'], ['c', 14, 4, 3, '#ffd2bf'], ['c', -14, 4, 3, '#ffd2bf']],
  crab: [['r', -34, 0, 22, 7, '#c93a48', 3, 25], ['r', 34, 0, 22, 7, '#c93a48', 3, -25], ['r', -32, -14, 22, 7, '#c93a48', 3, 40], ['r', 32, -14, 22, 7, '#c93a48', 3, -40], ['c', -38, 24, 13, '#e8505b'], ['c', 38, 24, 13, '#e8505b'], ['c', -38, 31, 6, '#f5dfb3'], ['c', 38, 31, 6, '#f5dfb3'], ['r', 0, 0, 62, 42, '#e8505b', 20], ['c', -11, 24, 8, '#ffffff'], ['c', 11, 24, 8, '#ffffff'], ['c', -10, 25, 4, INK], ['c', 12, 25, 4, INK], ['r', 0, -6, 18, 4, '#a92836', 2]],
};

/** Size on screen of every picture, whatever the size of its file. */
export const SIZES: Record<string, { width: number; height: number }> = {
  back: { width: CARD_W, height: CARD_H + 4 }, shell: { width: 78, height: 70 }, bucket: { width: 96, height: 92 },
  star: { width: 50, height: 50 }, nostar: { width: 50, height: 50 }, starfish: { width: 66, height: 66 }, crab: { width: 106, height: 76 },
};

export function look(name: string): Part[] {
  return IMAGES[name] ? [['i', name]] : ART[name] ?? [];
}

/** A suit, about 34 high at scale 1: 0 spades, 1 hearts, 2 clubs, 3 diamonds. */
export function suit(n: number, x: number, y: number, k = 1): Part[] {
  const c = n % 2 ? RED_SUIT : BLACK_SUIT;
  const at = (parts: [number, number, number][], boxes: [number, number, number, number, number][]): Part[] => [
    ...boxes.map(([bx, by, w, h, a]): Part => ['r', x + bx * k, y + by * k, w * k, h * k, c, 2 * k, a]),
    ...parts.map(([cx, cy, r]): Part => ['c', x + cx * k, y + cy * k, r * k, c]),
  ];
  if (n === 1) return at([[-8, 6, 9.2], [8, 6, 9.2]], [[0, 0, 22, 22, 45]]);
  if (n === 3) return at([], [[0, 0, 25, 25, 45]]);
  if (n === 0) return at([[-8, -3, 9.2], [8, -3, 9.2]], [[0, 3, 22, 22, 45], [0, -12, 6, 14, 0]]);
  return at([[-9, -3, 8.6], [9, -3, 8.6], [0, 9, 8.6]], [[0, -9, 6, 18, 0], [0, 0, 10, 8, 0]]);
}
export const RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K'];
