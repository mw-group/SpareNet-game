// What is remembered: the three badges of each day, tips, what was bought, who rode how often, riddles, the endless day.
import type { Ctx } from '../../../engine/api/core';
import { DAYS, type Owned } from './days';

/** `days`: bit 1 enough people, 2 nobody took the stairs, 4 little water. `dry`: fewest stops of each riddle. */
export interface Memory { days: Record<string, number>; tries: Record<string, number>; money: number; own: Owned; rides: Record<string, number>; dry: Record<string, number>; long: number; told: string[]; music: boolean }
const PLAIN: Memory = { days: {}, tries: {}, money: 0, own: { pipe: 0, seat: 0, brake: 0, door: 0 }, rides: {}, dry: {}, long: 0, told: [], music: true };
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...(JSON.parse(JSON.stringify(PLAIN)) as Memory), ...ctx.save.get<Partial<Memory>>('house', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('house', memory(ctx)); }
export const won = (m: Memory, i: number): boolean => !!((m.days[i] ?? 0) & 1);
export const isOpen = (m: Memory, i: number): boolean => i === 0 || won(m, i - 1);
/** The first day not yet won, or -1. */
export const nextDay = (m: Memory): number => DAYS.findIndex((_, i) => !won(m, i));
export const badges = (m: Memory): number => Object.values(m.days).reduce((s, n) => s + (n & 1) + ((n >> 1) & 1) + ((n >> 2) & 1), 0);
/** So many rides, and a neighbour smiles on the photograph. */
export const FRIEND = 5;
