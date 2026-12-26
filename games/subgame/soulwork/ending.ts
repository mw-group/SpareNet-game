// What is shown once when all the great ones of the lands there are lie down: the road ends here for now, and how he came this far.

import type { Screen } from './kit';
import { reading } from './menu';
import type { Deeds } from './types';

/** The great ones by their places in the areas. */
const GREAT = ['gate-swallower', 'field-household', 'pillar-straightener'];
/** The mark in the deeds that it has been shown. */
const TOLD = 'road-end';

/** Whether it is to be shown now. */
export const due = (d: Deeds): boolean => !d.done.includes(TOLD) && GREAT.every((g) => d.done.includes(g));

export function ending(s: Screen, d: Deeds, done: () => void): void {
  d.done.push(TOLD);
  // Saves from before the time was counted have none.
  const min = Math.floor(d.time / 60), word = `word-${s.lang}-end`, lines = [min ? s.say('endTime', Math.floor(min / 60), min % 60) : '', s.say('endFalls', d.deaths), s.say('endWeight', d.weight)].filter(Boolean);
  void s.take(word).then(() => { reading(s, s.say('end'), done, lines, word); s.give(word); }, () => reading(s, s.say('end'), done, lines));
}
