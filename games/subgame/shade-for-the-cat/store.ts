// What is remembered: paws of each day, fish, what the neighbours do for you, how the cats have been seen asleep.
import type { Ctx } from '../../../engine/api/core';
import { NAMES, POSES } from './art';
import { DAYS, PRICES, type Gift, type Gifts } from './days';
import type { Name } from './yard';

/** `paws`: bit 1 slept enough, 2 all in shade at once for long, 4 few things. */
export interface Memory { paws: Record<string, number>; tries: Record<string, number>; best: Record<string, number>; fish: number; gifts: Gifts; seen: Record<Name, number>; nap: number; five: Record<string, boolean>; told: string[] }
const PLAIN: Memory = { paws: {}, tries: {}, best: {}, fish: 0, gifts: { borrow: 0, quick: 0, rope: 0 }, seen: { sesame: 0, persimmon: 0, tofu: 0 }, nap: 0, five: {}, told: [] };
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...(JSON.parse(JSON.stringify(PLAIN)) as Memory), ...ctx.save.get<Partial<Memory>>('yard', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('yard', memory(ctx)); }
export const bits = (n = 0): number => { let s = 0; for (; n; n >>= 1) s += n & 1; return s; };
export const paws = (m: Memory): number => Object.values(m.paws).reduce((s, n) => s + bits(n), 0);
export const won = (m: Memory, i: number): boolean => !!((m.paws[i] ?? 0) & 1);
export const isOpen = (m: Memory, i: number): boolean => i === 0 || won(m, i - 1);
export const nextDay = (m: Memory): number => DAYS.findIndex((_, i) => !won(m, i));
export const price = (m: Memory, g: Gift): number | null => PRICES[g][m.gifts[g]] ?? null;
export const poses = (m: Memory): number => NAMES.reduce((s, n) => s + bits(m.seen[n]), 0);
export const ALL = NAMES.length * POSES;
export const solved = (m: Memory): number => Object.keys(m.five).length;
/** The riddles open after day 6, the long nap after day 12. */
export const fiveOpen = (m: Memory): boolean => won(m, 5);
export const napOpen = (m: Memory): boolean => won(m, 11);
