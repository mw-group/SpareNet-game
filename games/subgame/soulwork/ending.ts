// What is shown once when all the great ones of the lands there are lie down: the road ends here for now, and how he came this far.

import type { Screen } from './kit';
import { reading } from './menu';
import type { Deeds } from './types';

/** The great ones by their places in the areas. The one in the pillar need not lie down where the road goes on: one can walk past him. */
const GREAT = ['gate-swallower', 'field-household', 'pillar-straightener'];
/** Where the road ends: the furthest land there is, what has to be done there besides, and the mark in the deeds that it has been shown. Each has its own mark, or whoever has seen an earlier end would not see the real one. */
const ENDS: [land: string, done: string, told: string][] = [['low', 'low-bearer', 'road-end-low'], ['foundry', 'foundry-millift', 'road-end-foundry'], ['', '', 'road-end']];
const endOf = (lands: string[]): typeof ENDS[0] => ENDS.find(([land]) => !land || lands.includes(land))!;

/** Whether it is to be shown now: never once the road goes on to its real end (last.ts); `lands`: the areas there are. */
export const due = (d: Deeds, lands: string[]): boolean => { const [, last, told] = endOf(lands); return !lands.includes('beam') && !d.done.includes(told) && [...GREAT, last].every((g) => !g || d.done.includes(g) || (g === 'pillar-straightener' && !!last)); };

export function ending(s: Screen, d: Deeds, lands: string[], done: () => void): void {
  d.done.push(endOf(lands)[2]);
  // Saves from before the time was counted have none.
  const min = Math.floor(d.time / 60), word = `word-${s.lang}-end`, lines = [min ? s.say('endTime', Math.floor(min / 60), min % 60) : '', s.say('endFalls', d.deaths), s.say('endWeight', d.weight)].filter(Boolean);
  void s.take(word).then(() => { reading(s, s.say('end'), done, lines, word); s.give(word); }, () => reading(s, s.say('end'), done, lines));
}
