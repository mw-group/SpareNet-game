// Where the nine houses stand on each map and how the roads run between them. Screen coordinates: y up.
import type { Vec2 } from '../../../engine/api/core';
import { MAPS } from './maps';
import type { Town } from './rules';

/** Middle and size of the drawn map on the screen. */
export const MAP = { x: 0, y: 36, width: 704, height: 716 };

/** Which of the eight quarters a map belongs to; 8 is the blank sheet. */
const FIRST = [0, 3, 6, 8, 11, 14, 17, 20, 24];
export const quarterOf = (map: number): number => (map < 0 ? 8 : FIRST.findIndex((f, i) => map >= f && map < (FIRST[i + 1] ?? 99)));
export const mapsOf = (quarter: number): number[] => Array.from({ length: FIRST[quarter + 1] - FIRST[quarter] }, (_v, i) => FIRST[quarter] + i);

// Every quarter pushes its houses about a little, so that no two look like the same grid.
const PUSH: number[][] = [
  [0, 10, 0, -14, 0, 8, 8, -8, -10, 6, 0, 0, 0, 0, 0, 0, 0, 0],
  [10, -12, 0, 14, -8, -6, -6, 8, 6, -12, 4, 10, 0, 0, 0, 0, 0, 0],
  [8, 0, -14, 10, 0, -8, -6, 6, 14, -4, -4, 12, 4, 4, -10, -6, 6, 2],
  [0, 8, 12, -6, -6, 6, 6, -10, -10, 6, 0, -10, -2, 0, 12, 6, -6, 0],
  [12, -4, 0, 12, -10, -4, -8, -4, 0, -8, 10, 8, 10, 4, -8, -4, -2, 8],
  [-2, 4, 10, 10, 0, -8, 10, 6, -12, 4, -6, -10, 0, -2, 6, 4, -8, 4],
  [8, 8, -10, -4, -4, 8, -6, -10, 10, 4, 4, -4, 8, 0, 0, 10, -8, -2],
  [0, -6, 8, 8, 0, -6, 6, 6, -6, -6, -8, 6, 2, 4, 10, -4, -4, 4],
  [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
];
/** The middle of a house. Two rows on the first six maps, three on the others. */
export function houseAt(map: number, house: number): Vec2 {
  const q = quarterOf(map), low = q < 2, col = house % 3, row = Math.floor(house / 3), p = PUSH[q];
  return { x: MAP.x + (col - 1) * (low ? 236 : 238) + p[house * 2], y: MAP.y + (low ? 128 - row * 270 : 236 - row * 232) + p[house * 2 + 1] };
}
/** 25 points along a road, from its first house to its second. */
export function roadBetween(p: Vec2, q: Vec2, bend: number): Vec2[] {
  const dx = q.x - p.x, dy = q.y - p.y, far = Math.hypot(dx, dy), mx = (p.x + q.x) / 2 - dy / far * bend, my = (p.y + q.y) / 2 + dx / far * bend;
  return Array.from({ length: 25 }, (_v, i) => { const t = i / 24, s = 1 - t; return { x: s * s * p.x + 2 * s * t * mx + t * t * q.x, y: s * s * p.y + 2 * s * t * my + t * t * q.y }; });
}
export function roadShape(map: number, road: number, town: Town = MAPS[map]): Vec2[] {
  const [a, b, , slow] = town.roads[road];
  // Narrow lanes wind more than broad roads.
  const bend = (((a * 7 + b * 13 + Math.max(0, map) * 5) % 5) - 2) * (slow >= 1 ? 13 : 6);
  return roadBetween(houseAt(map, a), houseAt(map, b), bend);
}
