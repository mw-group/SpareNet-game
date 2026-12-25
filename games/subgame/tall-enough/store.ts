// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { PLACES, PRICE, type Kit, type Order, type Up } from './coat';

export interface Kept {
  /** Places passed. */ won: boolean[]; /** How often one was lost since it was last passed. */ lost: number[]; seals: boolean[]; /** Best time in seconds of every place for each of the three orders, 0 for none. */ best: number[][];
  money: number; kit: Kit; order: Order; who: 'one' | 'two'; finals: number; finals2: number; tips: string[]; sound: boolean; /** Lines already said in the coat. */ said: number;
}
export const COUNT = PLACES.length;
export const fresh = (): Kept => ({ won: PLACES.map(() => false), lost: PLACES.map(() => 0), seals: PLACES.map(() => false), best: PLACES.map(() => [0, 0, 0]), money: 0, kit: { buttons: 0, soles: 0, hat: 0 }, order: 0, who: 'one', finals: 0, finals2: 0, tips: [], sound: true, said: 0 });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('coat', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('coat', k);
/** The first place not yet passed; fifteen when all are. */
export const front = (k: Kept): number => { const i = k.won.indexOf(false); return i < 0 ? COUNT : i; };
/** Who is stuck twice may try the place behind it first. */
export const isOpen = (k: Kept, n: number): boolean => k.won[n] || n === front(k) || (n === front(k) + 1 && k.lost[front(k)] >= 2);
export const passed = (k: Kept): number => k.won.filter(Boolean).length;
/** Every third place something of Dad's turns up in the pocket. */
export const pocket = (k: Kept): number => Math.floor(passed(k) / 3);
export const affordable = (k: Kept): boolean => (Object.keys(PRICE) as Up[]).some((u) => (PRICE[u][k.kit[u]] ?? 1e9) <= k.money);
export const clock = (s: number): string => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
