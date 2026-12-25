// What is remembered between visits: the walk up the river, what was given to whom, what they have done since.
import type { Ctx } from '../../../engine/api/core';
import { type Kit, type Place, type Stroke } from './river';

export interface Kept {
  begun: boolean; /** 0 to 8; 9 when the river has been walked to its source. */ land: number; part: 'road' | 'duel'; /** Which of the encounters on the road comes next. */ wave: number; kit: Kit; iron: number; round: number;
  /** The eighteen affairs, the eighty-one pictures [pupil * 9 + stroke], the lands reached in any walk. */ done: boolean[]; pics: boolean[]; far: number; ended: boolean;
  /** One woman, nine strokes: where she stands, how far she ever got. */ solo: { on: boolean; land: number; part: 'road' | 'duel'; wave: number; best: number; hand: (Place | null)[] };
  tips: string[]; sound: boolean;
}
export const bare = (): Kit => ({ night: 0, stone: 0, tea: 0, given: Array<number>(9).fill(-1), hand: [{ own: 0 }, { own: 3 }, { own: 2 }], deep: Array<boolean>(9).fill(false) });
export const fresh = (): Kept => ({ begun: false, land: 0, part: 'road', wave: 0, kit: bare(), iron: 0, round: 1, done: Array<boolean>(18).fill(false), pics: Array<boolean>(81).fill(false), far: 0, ended: false, solo: { on: false, land: 0, part: 'road', wave: 0, best: 0, hand: [{ own: 0 }, { own: 3 }, { own: 2 }] }, tips: [], sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('river', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('river', k);
/** Where the walk that is being played stands: the common one, or hers alone. */
export const walk = (k: Kept): { land: number; part: 'road' | 'duel'; wave: number } => (k.solo.on ? k.solo : k);
export const kitNow = (k: Kept): Kit => (k.solo.on ? { ...k.kit, given: Array<number>(9).fill(-1), hand: k.solo.hand } : k.kit);
/** The strokes that are still in her own hands. */
export const left = (k: Kit): Stroke[] => k.given.flatMap((g, s) => (g < 0 ? [s as Stroke] : []));
/** Gives a stroke away; the button that held it now calls the pupil. */
export function give(k: Kit, s: Stroke, who: number): void { k.given[s] = who; let at = k.hand.findIndex((h) => h && 'own' in h && h.own === s); if (at < 0) at = k.hand.findIndex((h) => !h); if (at < 0) at = k.hand.findIndex((h) => h && 'own' in h); if (at < 0) at = 2; k.hand[at] = { pupil: who }; const own = left(k); k.hand = k.hand.map((h) => (h && 'own' in h && k.given[h.own] >= 0 ? (own.length ? { own: own.find((o) => !k.hand.some((q) => q && 'own' in q && q.own === o)) ?? own[0] } : null) : h)); }
/** Never two of the same, never something she has no more. */
export function mend(k: Kit): void { const seen = new Set<string>(); k.hand = [0, 1, 2].map((i) => k.hand[i] ?? null).map((h) => { if (!h) return null; const id = JSON.stringify(h); if (seen.has(id) || ('own' in h ? k.given[h.own] >= 0 : !k.given.includes(h.pupil))) return null; seen.add(id); return h; }); for (const o of left(k)) { const i = k.hand.indexOf(null); if (i < 0) break; if (!k.hand.some((h) => h && 'own' in h && h.own === o)) k.hand[i] = { own: o }; } }
