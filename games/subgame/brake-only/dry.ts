// Eight riddles without water, found and solved by dry-make.mjs: who stands where, where they go, and the fewest stops.
import type { Kind } from './lift';

export const DRY: { floors: number; stops: number; /** Where the left car stops, one way that works. */ way: number[]; people: [Kind, number, number][] }[] = [
  { floors: 4, stops: 4, way: [1, 2, 3, 1], people: [['lady', 3, 1], ['man', 3, 0], ['baker', 2, 0], ['student', 2, 1]] },
  { floors: 4, stops: 4, way: [3, 2, 1, 3], people: [['lady', 0, 1], ['man', 1, 0], ['baker', 3, 1], ['lady', 3, 0], ['student', 0, 1]] },
  { floors: 4, stops: 6, way: [1, 2, 0, 1, 2, 3], people: [['student', 3, 1], ['baker', 1, 3], ['piano', 3, 0], ['piano', 2, 0], ['lady', 0, 1], ['baker', 2, 1]] },
  { floors: 6, stops: 5, way: [1, 3, 2, 1, 0], people: [['lady', 5, 3], ['man', 4, 2], ['student', 3, 2], ['lady', 3, 0], ['baker', 3, 1]] },
  { floors: 6, stops: 6, way: [4, 3, 4, 2, 1, 0], people: [['student', 5, 2], ['baker', 2, 1], ['man', 4, 2], ['student', 2, 3], ['dog', 2, 0], ['balloon', 1, 4]] },
  { floors: 6, stops: 7, way: [1, 3, 4, 2, 1, 3, 5], people: [['balloon', 4, 2], ['student', 2, 0], ['piano', 4, 1], ['balloon', 3, 4], ['man', 4, 2], ['baker', 3, 2], ['piano', 5, 3]] },
  { floors: 8, stops: 7, way: [2, 3, 4, 5, 6, 3, 1], people: [['man', 7, 2], ['dog', 2, 5], ['balloon', 4, 3], ['lady', 3, 1], ['piano', 5, 1], ['baker', 3, 4]] },
  { floors: 8, stops: 7, way: [1, 2, 3, 4, 5, 6, 7], people: [['balloon', 0, 6], ['baker', 5, 2], ['student', 4, 0], ['lady', 1, 5], ['student', 5, 4], ['student', 1, 4], ['piano', 7, 5], ['dog', 6, 2]] },
];
