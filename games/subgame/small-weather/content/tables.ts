// Small Weather, the numbers: what each food, thing in the air and tune does, and where each weather lies.
// The platform keeps this (docs/内容迁移说明.md); it is not in the game's files.
import type { Effect, FoodId, FormId, MoteId, PlaceId, Tables, TuneId } from '../rules';

const foods: Record<FoodId, Effect> = {
  dew: { wet: 4 }, tea: { warm: 3, wet: 2 }, candle: { warm: 3, wet: -2 }, ice: { warm: -5 }, fizz: { wild: 4 }, camomile: { wild: -3, wet: -3 },
};
const motes: Record<MoteId, Effect> = {
  sun: { warm: 0.8 }, frost: { warm: -1 }, dew: { wet: 0.8 }, ember: { wet: -0.8 }, gust: { wild: 0.8 }, feather: { wild: -0.8 }, note: { joy: 1.5 },
};
/** What drifts over a place, by share. */
const drift: Record<PlaceId, Partial<Record<MoteId, number>>> = {
  meadow: { sun: 4, dew: 4, feather: 4, note: 1 }, harbour: { gust: 5, dew: 4, ember: 2, note: 1 },
  town: { ember: 5, sun: 4, gust: 2, note: 1 }, hill: { frost: 5, feather: 3, ember: 3, note: 1 },
};
const tunes: Record<TuneId, Effect> = { lull: { wild: -4, bond: 1 }, march: { wild: 4, joy: 1 }, waltz: { joy: 6 } };
/** On which mornings the first and the second story of a life go on. */
const storyDays: number[][] = [[4, 12, 21], [7, 16, 26]];
/** Where each weather lies on the three scales: warm, wet, wild. */
const near: [FormId, number, number, number][] = [
  ['fair', 0.05, 0.05, 0], ['rain', 0.15, 0.8, -0.3], ['thunder', 0.7, 0.45, 0.7], ['snow', -0.75, 0.55, -0.3], ['wind', 0, -0.35, 0.85],
  ['glow', 0.8, -0.5, -0.25], ['hail', -0.7, 0.3, 0.7], ['frost', -0.75, -0.6, -0.3],
];
/** Steps from the first note, and how long each lasts in beats. The melodies are our own. */
const songs: Record<TuneId, { beat: number; notes: [number, number][] }> = {
  lull: { beat: 0.62, notes: [[7, 2], [4, 1], [5, 2], [2, 1], [4, 1], [2, 1], [-1, 1], [0, 2]] },
  march: { beat: 0.44, notes: [[0, 1], [0, 1], [4, 1], [7, 2], [4, 1], [5, 1], [9, 1], [7, 2], [12, 1]] },
  waltz: { beat: 0.46, notes: [[4, 2], [7, 1], [12, 2], [11, 1], [9, 2], [5, 1], [7, 2], [4, 1], [0, 2]] },
};

const tables: Tables = { foods, motes, drift, tunes, storyDays, near, songs };
export default tables;
