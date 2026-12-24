// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { ROADS } from './maps';
import { SLIPS } from './road';
import { WAYS } from './ways';

export interface Best { steps: number; slips: number; time: number }
export interface Kept { best: (Best | null)[]; coins: number; sole: number; pants: number; clog: number; seen: string[]; runs: number; days: Record<string, Best & { prints: [number, number][][] }>; ended: boolean; sound: boolean }
export const fresh = (): Kept => ({ best: ROADS.map(() => null), coins: 0, sole: 0, pants: 0, clog: 0, seen: [], runs: 0, days: {}, ended: false, sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('road', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('road', k);
/** Steps allowed for the first stamp: the fewest there are, and one more for every map. */
export const par = (n: number): number => ROADS[n].reduce((a, m) => a + WAYS[m][0] + 1, 0);
export const few = (k: Kept, n: number): boolean => !!k.best[n] && k.best[n]!.steps <= par(n);
export const dry = (k: Kept, n: number): boolean => !!k.best[n] && k.best[n]!.slips === 0;
export const stamps = (k: Kept): number => ROADS.reduce((a, _, n) => a + (few(k, n) ? 1 : 0) + (dry(k, n) ? 1 : 0), 0);
export const CLOG_AT = [0, 3, 6, 10, 14, 19, 25, 32, 40];
/** The three lowest roads not walked yet are open together. */
export function open(k: Kept, n: number): boolean { if (k.best[n]) return true; let b = 0; for (let i = 0; i < n; i++) if (!k.best[i]) b++; return b < 3; }
export const next = (k: Kept): number => k.best.findIndex((b) => !b);
export const slipsOf = (k: Kept): number => SLIPS + k.pants;
export const DAY_AFTER = 11, dayOpen = (k: Kept): boolean => k.best.slice(0, DAY_AFTER).every(Boolean);
/** The day as it is called in the save, and its three maps: always the same three for a day, none twice. */
export const today = (back = 0): string => { const d = new Date(Date.now() - back * 864e5); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
export function dayMaps(day: string): number[] { let h = 7; for (const c of day) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; const pots = [[1, 2, 3, 4, 5, 6], [7, 9, 10, 12, 13, 14, 15, 17], [8, 11, 16, 18, 19, 20, 21, 22]]; return pots.map((p) => { h = Math.imul(h ^ (h >>> 15), 2246822519) >>> 0; return p[h % p.length]; }); }
/** Every slip counts as one whole turn. */
export const total = (b: Best): number => b.time + b.slips * 2.4;
