// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { FIELDS, KINDS, PRICE, RULE, Watch, type Count, type Kind, type Kit, type Log, type Up } from './night';

/** A field left in the middle: noted every morning. */
export interface Snap { n: number; day: number; fence: number; have: Count; took: Count; gone: Kind[]; log: Log[] }
export interface Kept { won: boolean[]; seals: boolean[]; lost: number[]; money: number; kit: Kit; /** Pictures of the guide: full, hungry, with young. */ seen: Partial<Record<Kind, [boolean, boolean, boolean]>>; snap: Snap | null; tips: string[]; sound: boolean; finals: number }
export const COUNT = FIELDS.length;
export const fresh = (): Kept => ({ won: FIELDS.map(() => false), seals: FIELDS.map(() => false), lost: FIELDS.map(() => 0), money: 0, kit: { force: 0, glass: 0, stick: 0 }, seen: {}, snap: null, tips: [], sound: true, finals: 0 });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('fields', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('fields', k);
export const front = (k: Kept): number => { const i = k.won.indexOf(false); return i < 0 ? COUNT : i; };
export const isOpen = (k: Kept, n: number): boolean => k.won[n] || n === front(k);
export const affordable = (k: Kept): boolean => (Object.keys(PRICE) as Up[]).some((u) => (PRICE[u][k.kit[u]] ?? 1e9) <= k.money);
/** Which of the three pictures a kind has at all: who eats nobody is always full, who only passes through has no young. */
export const poses = (k: Kind): [boolean, boolean, boolean] => [true, RULE[k].eats > 0, RULE[k].per > 0];
export const TOTAL = KINDS.reduce((n, k) => n + poses(k).filter(Boolean).length, 0);
export const pictures = (k: Kept): number => KINDS.reduce((n, q) => n + poses(q).filter((p, i) => p && k.seen[q]?.[i]).length, 0);
export const note = (w: Watch): Snap => ({ n: w.n, day: w.day, fence: w.fence, have: { ...w.have }, took: { ...w.took }, gone: [...w.gone], log: w.log });
export const back = (s: Snap, kit: Kit): Watch => { const w = new Watch(s.n, kit); w.day = s.day; w.fence = s.fence; w.have = { ...s.have }; w.took = { ...s.took }; w.gone = [...s.gone]; w.log = [...s.log]; return w; };
/** What Sheaf cut into the trees: how many of the first kind on the order she left, night by night. */
export const MARKS: number[][] = [[6, 5, 3, 2], [9, 7, 5, 2], [4, 6, 6, 6, 6, 6, 7], [10, 10, 9, 8], [8, 4, 4], [8, 9, 4, 3], [4, 4, 4, 4, 2, 2], [6, 3, 2], [13, 7, 6], [8, 10, 10], [6, 5, 4], [14, 12, 9, 8], [9, 11, 10, 13], [11, 6, 6]];
export const MARKED: Kind[] = ['slime', 'slime', 'rabbit', 'slime', 'bug', 'slime', 'rabbit', 'rabbit', 'bug', 'slime', 'rabbit', 'slime', 'slime', 'slime'];
