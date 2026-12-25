// Sixteen Squares of Me, the twenty walks in four quarters, and the doors between them.
import type { Item } from './run';
const g = (n: number): Item => ['gap', n], w = (n: number): Item => ['wall', n], s = (n: number): Item => ['shaft', n], p = (n: number): Item => ['pick', n], f = (n: number): Item => ['wind', n], c: Item = ['cat'];
export const LEVELS: readonly (readonly Item[])[] = [
  [g(5)], [g(5), g(9)], [w(3), g(6)], [w(6), w(3)],
  [g(9), s(3)], [g(12), s(2), g(7)], [s(3), w(8), g(6)], [g(14), p(3), w(7)],
  [g(12), f(9), g(8)], [g(9), f(12), s(2), w(6)], [w(10), p(2), g(14)], [g(18), p(4), w(9), p(3), g(9)],
  [c, g(9)], [f(13), g(9), s(2), p(5), f(9)], [g(22), w(4)], [w(16), p(4), g(9)], [g(14), p(5), f(12), w(10)], [s(2), p(4), g(14), c], [g(26), p(6), w(9), c], [f(16), w(14), p(5), g(14), f(6), c, w(4)],
];
export const AREA = [4, 8, 12, 20];
export const area = (k: number): number => AREA.findIndex((e) => k < e);
/** A door stands before the walk `at` and needs `need` squares from the wall. */
export const DOORS = [{ at: 4, need: 20 }, { at: 8, need: 30 }, { at: 12, need: 34 }, { at: 16, need: 46 }];
/** Written by check.mjs --write: the most that can be left, the least one can start with, and the least before each thing. */
export const BEST: readonly { left: number; least: number; need: readonly number[] }[] = [
  { left: 15, least: 3, need: [3] },
  { left: 13, least: 3, need: [3, 3] },
  { left: 14, least: 3, need: [3, 3] },
  { left: 12, least: 3, need: [3, 2] },
  { left: 12, least: 3, need: [3, 2] },
  { left: 7, least: 5, need: [5, 3, 3] },
  { left: 8, least: 4, need: [4, 4, 3] },
  { left: 13, least: 4, need: [4, 2, 3] },
  { left: 11, least: 11, need: [11, 9, 3] },
  { left: 7, least: 14, need: [14, 12, 3, 3] },
  { left: 11, least: 4, need: [4, 2, 4] },
  { left: 14, least: 5, need: [5, 2, 4, 2, 3] },
  { left: 3, least: 3, need: [3, 3] },
  { left: 14, least: 13, need: [13, 5, 4, 4, 9] },
  { left: 9, least: 6, need: [6, 2] },
  { left: 12, least: 5, need: [5, 2, 3] },
  { left: 11, least: 10, need: [10, 7, 12, 4] },
  { left: 4, least: 2, need: [2, 2, 4, 2] },
  { left: 4, least: 7, need: [7, 2, 4, 2] },
  { left: 3, least: 16, need: [16, 7, 4, 9, 6, 2, 2] },
];
