// Twelve days of a year. `calls` are the boards that are held up, `seconds` until people go home, `pulls` how few are a
// good job. All proved by check.mjs.
export interface Day { calls: number[][]; seconds: number; pulls: number; /** Boards come in this order only. */ fixed?: boolean; /** Bell with a sleeping dove, for each call. */ doves?: (number | null)[]; /** Nothing counts before that second. */ wait?: number; /** After every call the snow must be shaken off by holding the rope. */ snow?: boolean; look: 'morning' | 'noon' | 'evening' | 'autumn' | 'snow' | 'night' }
export const DAYS: Day[] = [
  { calls: [[2], [1]], seconds: 25, pulls: 17, look: 'morning' },
  { calls: [[1], [2], [0]], seconds: 36, pulls: 26, look: 'noon' },
  { calls: [[0, 2], [1], [2]], seconds: 40, pulls: 28, look: 'morning' },
  { calls: [[1, 3], [2], [0]], seconds: 40, pulls: 25, look: 'evening' },
  { calls: [[2], [0], [3], [1]], seconds: 48, pulls: 36, fixed: true, doves: [null, 2, null, 3], look: 'noon' },
  { calls: [[2, 3], [1], [0, 2]], seconds: 52, pulls: 34, look: 'autumn' },
  { calls: [[0, 1, 2], [1, 2], [0, 1]], seconds: 64, pulls: 34, wait: 9, look: 'noon' },
  { calls: [[1, 2, 3], [0, 3], [1, 3]], seconds: 54, pulls: 33, look: 'autumn' },
  { calls: [[0, 1, 2], [2, 3]], seconds: 66, pulls: 38, snow: true, look: 'snow' },
  { calls: [[1, 3, 4], [2, 3], [1, 2, 3], [2, 4]], seconds: 58, pulls: 35, look: 'evening' },
  { calls: [[0, 1, 2], [1, 2, 4], [1, 3], [1, 2, 3]], seconds: 76, pulls: 44, look: 'snow' },
  { calls: [[0, 1, 2, 3], [1, 3, 4], [0, 3]], seconds: 88, pulls: 52, look: 'night' },
];
/** What the lit windows of the street open. */
export const GIFTS = { free: 6, long: 14, masters: 24, all: 36 };
/** The long day: who comes as number n, what they want and how many seconds they wait. Three who left end it. */
export function visitor(n: number, rnd: () => number): { set: number[]; wait: number } {
  const one = Math.max(0.2, 0.7 - n * 0.05), top = n < 6 ? 4 : 5, wait = Math.max(18, 45 - n * 1.5);
  if (rnd() < one) return { set: [Math.floor(rnd() * top)], wait };
  const pairs = [[0, 2], [1, 3], [1, 2], [2, 3], [0, 1], [3, 4], [2, 4]], sets = [...pairs.slice(0, n < 6 ? 5 : 7), ...(n > 8 ? [[0, 1, 2], [1, 2, 3], [1, 3, 4]] : [])]; return { set: sets[Math.floor(rnd() * sets.length)], wait };
}
/** How many boards stand in the street at once. */
export const crowd = (n: number): number => (n < 2 ? 1 : n < 6 ? 2 : n < 12 ? 3 : 4);
