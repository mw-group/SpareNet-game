// What is remembered between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Taste } from './art';
import { JOBS, STORY, type Job, type Signs } from './town';

/** The three records of a business: fewest signs, most delivered, done without taking turns. */
export interface Best { few: number; many: number; plain: boolean }
export interface Yard { job: Job; signs: Signs; /** Who each walker is: a number of FOLK, -1 for the goose. */ who: number[]; /** The task as letters, once all its lamps were lit, and with how many signs. */ proof: { code: string; signs: number } | null }
export interface Kept { best: (Best | null)[]; coins: number; owned: string[]; signs: Record<number, [Signs, Signs]>; draft: number; tools: Record<string, boolean>; taste: Taste; tastes: string[]; yard: Yard; tips: string[]; invited: number; resigned: boolean; sound: boolean; last: number }

const LAND = ['.......', '.#.#.#.', '.......', '.#...#.', '.......', '.#...#.', '.......', '.#.#.#.', '.......'], WIDE = ['.........', '.#.#.#.#.', '.........', '.#.#.#.#.', '.........', '.#.....#.', '.........', '.#.....#.', '.........', '.#.#.#.#.', '.........', '.........'];
export const newYard = (wide = false): Yard => ({ job: { w: wide ? 9 : 7, h: wide ? 12 : 9, map: wide ? [...WIDE] : [...LAND], src: [], dst: [], people: [] }, signs: {}, who: [], proof: null });
export const fresh = (): Kept => ({ best: JOBS.map(() => null), coins: 0, owned: [], signs: {}, draft: 0, tools: {}, taste: { roof: 'r0', tree: 't0', lamp: 'l0' }, tastes: ['r0', 't0', 'l0'], yard: newYard(), tips: [], invited: 0, resigned: false, sound: true, last: 0 });
export function load(ctx: Ctx): Kept { return { ...fresh(), ...ctx.save.get<Partial<Kept>>('town', {}) }; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('town', k);
export const doneCount = (k: Kept): number => k.best.slice(0, STORY).filter(Boolean).length;
/** The three lowest undone things are open at once; the mayor's two come when all others are done. */
export function open(k: Kept, n: number): boolean { if (k.best[n]) return true; if (n >= STORY) return doneCount(k) === STORY; let before = 0; for (let i = 0; i < n; i++) if (!k.best[i]) before++; return before < 3; }
/** Who can move in: one for every finished thing, two for the bigger ones, and those who were invited. */
export const guests = (k: Kept): number => Math.min(20, k.best.reduce((a, b, n) => a + (b ? ([2, 7, 8, 9, 12].includes(n) ? 2 : 1) : 0), 0) + k.invited);
