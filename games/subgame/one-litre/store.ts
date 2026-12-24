// What is remembered: which roads are done and with how little, the barrel, the parts, the stones along the endless road.
import type { Ctx } from '../../../engine/api/core';
import { PRICES, ROADS, type Part } from './roads';
import type { Driver } from './lines';
import type { Kit } from './truck';

export interface Memory { /** Millilitres burnt at best, for roads that are done. */ used: Record<string, number>; /** Where the engine burnt on that best drive. */ lines: Record<string, [number, number][]>; /** Roads on which old Qin burnt more; 2 = with the plain truck. */ qin: Record<string, number>; tries: Record<string, number>; dry: Record<string, number>; barrel: number; kit: Kit; lamps: number; /** Drive without the parts. */ plain: boolean; flags: Driver | ''; stones: { m: number; day: string }[]; told: string[] }
const PLAIN: Memory = { used: {}, lines: {}, qin: {}, tries: {}, dry: {}, barrel: 0, kit: { tyres: 0, nose: 0, body: 0 }, lamps: 0, plain: false, flags: '', stones: [], told: [] };
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...(JSON.parse(JSON.stringify(PLAIN)) as Memory), ...ctx.save.get<Partial<Memory>>('road', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('road', memory(ctx)); }
export const won = (m: Memory, i: number): boolean => m.used[i] !== undefined;
export const isOpen = (m: Memory, i: number): boolean => i === 0 || won(m, i - 1);
export const nextRoad = (m: Memory): number => ROADS.findIndex((_, i) => !won(m, i));
export const price = (m: Memory, p: Part): number | null => PRICES[p][m.kit[p]] ?? null;
export const fitted = (m: Memory): boolean => (['tyres', 'nose', 'body'] as Part[]).every((p) => price(m, p) === null);
export const canBuy = (m: Memory): boolean => (['tyres', 'nose', 'body'] as Part[]).some((p) => (price(m, p) ?? 1e9) <= m.barrel);
export const LAMPS = 12;
export const beaten = (m: Memory): number => Object.keys(m.qin).length;
export const looks = (m: Memory, load = false): string => (m.plain ? 'truck-00' : `truck-${m.kit.nose}${m.kit.body}`) + (load ? '-load' : '');
