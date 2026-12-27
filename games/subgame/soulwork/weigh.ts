// What would be better, worse, heavier or slower if he took this: one line for the bag, for the hands in the windows and for the work at the lamp.
// No picture and no change of anything: two ways the hero could be, and what is different between them.

import * as gear from './gear/gear';
import type { Screen } from './kit';
import type { Deeds } from './types';

/** Shown from the fourth area on, and from then on everywhere. For the first three it waits for the user's word (docs/CONTRACT.md, 12-27). */
export const fromFourth = (d: Deeds, here: string): boolean => [here, ...d.lit].some((id) => !!id && !/^(gate|pillar|field)(-|$)/.test(id));

/** What a thing keeps off by itself: clothes of every blow, a shield while it is held up. In hundredths; null for all else. */
export function keepsOff(d: Deeds, id: string): { word: 'w-less' | 'w-keeps'; n: number } | null {
  const slot = gear.slotOf(id), cloth = gear.tables().clothes[id];
  if (cloth) return { word: 'w-less', n: Math.round((cloth.less + (cloth.laden?.[gear.tier(d).id] ?? 0)) * 100) };
  return slot === 'left' ? { word: 'w-keeps', n: guards(gear.wear(d, 'left', id)) } : null;
}
const guards = (d: Deeds): number => Math.round((gear.build(d).shield?.keeps ?? 0) * 100);
const apart = (s: Screen, by: number, unit = ''): string => (by ? s.say(by < 0 ? 'd-less' : 'd-more') + Math.abs(by) + unit : s.say('d-same'));

/** How much faster or slower he would walk and run. */
export const pace = (s: Screen, a: Deeds, b: Deeds): string => `${s.say('w-pace')} ${apart(s, Math.round((gear.pace(b) / gear.pace(a) - 1) * 100), '%')}`;

/** Everything that is different between the two. `walk`: with his pace, where nothing else on the paper says it. `same`: weight and pace also when they stay as they are. `heavy`: not where the weight is told beside it. */
export function weigh(s: Screen, a: Deeds, b: Deeds, { walk = false, same = true, heavy = true } = {}): string {
  const A = gear.build(a), B = gear.build(b), m = A.moves.light1, n = B.moves.light1, out: string[] = [], add = (word: string, by: number, unit = ''): void => { if (by) out.push(`${s.say(word)} ${apart(s, by, unit)}`); };
  if (!n !== !m) add('w-hard', n ? n.damage : -m.damage);
  if (m && n) { add('w-hard', Math.round(n.damage - m.damage)); add('w-quick', Math.round(((m.next ?? m.free) / (n.next ?? n.free) - 1) * 100), '%'); const far = Math.round((n.reach - m.reach) * 10) / 10; if (far) out.push(`${s.say('w-far')} ${s.say('d-metre', Math.abs(far).toFixed(1), s.say(far < 0 ? 'd-less' : 'd-more'))}`); }
  add('w-less', Math.round((B.absorb - A.absorb) * 100), '%'); add('w-keeps', guards(b) - guards(a), '%');
  const more = gear.wornWeight(b) - gear.wornWeight(a); if (heavy && (same || more)) out.push(`${s.say('w-heavy')} ${apart(s, more)}`); if (walk && (same || gear.pace(a) !== gear.pace(b))) out.push(pace(s, a, b));
  return out.join('　');
}
