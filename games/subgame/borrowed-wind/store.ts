// What is remembered: times, coins, parts, which balloon, the weekly sky.
import type { Ctx } from '../../../engine/api/core';
import { PLAIN, type Gear } from './wind';

export type Tool = 'ribbon' | 'bag' | 'rope' | 'glass';
export interface Memory { best: Record<number, number>; tries: Record<number, number>; coins: number; gear: Gear; skin: number; tools: Tool[]; weeks: Record<number, number>; calm: Record<number, number>; legs: Record<number, { t: number; fuel: number; set: number }>; told: string[] }
const FRESH: Memory = { best: {}, tries: {}, coins: 0, gear: { ...PLAIN }, skin: 0, tools: [], weeks: {}, calm: {}, legs: {}, told: [] };
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...(JSON.parse(JSON.stringify(FRESH)) as Memory), ...ctx.save.get<Partial<Memory>>('sky', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('sky', memory(ctx)); }
export const PRICES: Record<keyof Gear, number[]> = { climb: [90, 180, 320, 480], burner: [200, 420], vent: [110, 210, 330], basket: [180, 380] };
export const PARTS = Object.keys(PRICES) as (keyof Gear)[];
export const price = (m: Memory, p: keyof Gear): number | null => PRICES[p][m.gear[p]] ?? null;
export const canBuy = (m: Memory): boolean => PARTS.some((p) => (price(m, p) ?? 1e9) <= m.coins);
/** Races are done one after the other. */
export const reached = (m: Memory): number => { let n = 0; while (n < 16 && m.best[n]) n++; return n; };
export const GOOD = 0.92, SKINS = [0, 2, 5, 8, 12, 16];
/** After which race each tool comes. */
export const TOOLS: [Tool, number][] = [['ribbon', 3], ['bag', 7], ['rope', 9], ['glass', 10]];
export const owned = (m: Memory): Tool[] => TOOLS.filter(([, n]) => reached(m) >= n).map(([t]) => t);
export const weekNumber = (): number => Math.floor((Date.now() / 86400000 + 3) / 7);
