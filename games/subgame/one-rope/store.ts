// What is remembered: the lit windows of each house, the best of the long day, the delay of the loudspeaker.
import type { Ctx } from '../../../engine/api/core';
import { DAYS, GIFTS } from './days';

/** `windows`: bit 1 all calls rung, 2 a quarter of the time left, 4 few pulls. */
export interface Memory { windows: Record<string, number>; tries: Record<string, number>; best: Record<string, number>; long: number; clap: boolean; told: string[]; delay: number }
const PLAIN: Memory = { windows: {}, tries: {}, best: {}, long: 0, clap: false, told: [], delay: 0 };
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...(JSON.parse(JSON.stringify(PLAIN)) as Memory), ...ctx.save.get<Partial<Memory>>('tower', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('tower', memory(ctx)); }
const bits = (n = 0): number => (n & 1) + ((n >> 1) & 1) + ((n >> 2) & 1);
export const lights = (m: Memory): number => Object.values(m.windows).reduce((s, n) => s + bits(n), 0);
export const won = (m: Memory, i: number): boolean => !!((m.windows[i] ?? 0) & 1);
export const isOpen = (m: Memory, i: number): boolean => i === 0 || won(m, i - 1);
/** The first day not yet won, or -1. */
export const nextDay = (m: Memory): number => DAYS.findIndex((_, i) => !won(m, i));
export type Gift = keyof typeof GIFTS;
export const has = (m: Memory, g: Gift): boolean => lights(m) >= GIFTS[g];
/** The next thing that the street will open, and how many windows are missing. */
export function coming(m: Memory): { gift: Gift; left: number } | null { const n = lights(m), g = (Object.keys(GIFTS) as Gift[]).find((k) => GIFTS[k] > n); return g ? { gift: g, left: GIFTS[g] - n } : null; }
