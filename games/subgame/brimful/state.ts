// What is kept: roads walked, copper buttons, mends, lost things, sunny roads, marks, the run in one breath.

import type { Ctx } from '../../../engine/api/core';
import { bare, type Kit } from './world';

export interface Saved { v: 1; kit: Kit; coins: number; at: number; last: number; items: boolean[]; sunny: boolean[]; marks: boolean[]; bell: number; pattern: number; breath: { i: number; t: number } | null; best: number; told: string[] }
let state: Saved | null = null;
const no = (n: number): boolean[] => Array(n).fill(false) as boolean[];
/** `at` roads done; `last` the road the shop sends her to; `bell` the sound of opening and `pattern` the cloth she chose. */
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, kit: bare(), coins: 0, at: 0, last: 0, items: no(25), sunny: no(25), marks: no(10), bell: 0, pattern: -1, breath: null, best: 0, told: [], ...ctx.save.get<Partial<Saved>>('roofs', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('roofs', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
/** Every five lost things Sue sews on one heart more, three at most. */
export const giftOf = (g: Saved): number => Math.min(3, Math.floor(g.items.filter((v) => v).length / 5));
