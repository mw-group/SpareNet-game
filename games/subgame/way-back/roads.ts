// The ten roads. `few` is the fewest days without anything along (check.mjs proves it), `par` what somebody who thinks
// before setting out needs, `best` the fewest with the best of the four things.
import type { Good, Road } from './rules';

export interface Level extends Road { few: number; par: number; best: number }
const road = (way: string, cap: number, size: number, wind: number[], few: number, par: number, best: number): Level => ({ way: way, cap: cap, size: size, wind: wind, few: few, par: par, best: best });
export const ROADS: Level[] = [
  { ...road('chre', 5, 1, [], 8, 8, 6), start: [0, 1, 0, 0] }, road('crhre', 6, 2, [], 16, 16, 12), road('chrle', 6, 1, [5], 17, 21, 12), road('chlhre', 6, 1, [5, 8], 24, 28, 18), road('crhlre', 7, 2, [4, 9], 26, 30, 19),
  road('chrhre', 6, 2, [6, 7], 28, 30, 22), road('crhrlhe', 8, 2, [5, 12], 30, 34, 24), road('chlrhe', 6, 2, [5, 8], 32, 36, 24), road('crhrhlhre', 9, 1, [5, 11, 12, 19], 37, 37, 34), road('chrhrhre', 8, 2, [6, 13, 14], 43, 45, 33),
];
export const PRICE: Record<Good, number> = { whistle: 4, box: 5, tent: 6, bag: 8 };
export const GOODS: Good[] = ['whistle', 'box', 'tent', 'bag'];
/** A pin of copper for not more than this many days. */
export const copper = (o: { par: number }): number => o.par + 2;
