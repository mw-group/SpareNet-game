// What is shown once when all the great ones of the lands there are lie down: the road ends here for now, and how he came this far.

import { INK, L, Sheet, type Screen } from './kit';
import type { Deeds } from './types';

/** The great ones by their places in the areas. */
const GREAT = ['gate-swallower', 'field-household', 'pillar-straightener'];
/** The mark in the deeds that it has been shown. */
const TOLD = 'road-end';

/** Whether it is to be shown now. */
export const due = (d: Deeds): boolean => !d.done.includes(TOLD) && GREAT.every((g) => d.done.includes(g));

export function ending(s: Screen, d: Deeds, done: () => void): void {
  d.done.push(TOLD);
  const back = (): void => { sheet.close(); done(); }, sheet: Sheet = new Sheet(s, '', [{ label: s.say('endOn'), fn: back }], back, { y: -210, w: 216, shade: 0.94 });
  // Saves from before the time was counted have none.
  const min = Math.floor(d.time / 60), lines = [min ? s.say('endTime', Math.floor(min / 60), min % 60) : '', s.say('endFalls', d.deaths), s.say('endWeight', d.weight)].filter(Boolean);
  sheet.add(s.title(0, 110, s.say('end'), 64, INK, L.sheet, { width: 1160 }), ...lines.map((l, i) => s.text(0, 0 - i * 44, l, 26, INK, L.sheet)));
}
