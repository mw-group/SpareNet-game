// What is remembered: trips made, thanks saved up, the bays one has dug, the children's drawings.
import type { Ctx } from '../../../engine/api/core';
import { NATURE, OLD } from './lane';
import { DIG, MOST, TRIPS } from './trips';

export interface Memory { /** Best seconds of trips that were in time. */ best: Record<string, number>; /** Trips without going back a metre. */ clean: Record<string, boolean>; tries: Record<string, number>; /** Thanks not yet spent. */ thanks: number; total: number; bays: number[]; old: number[]; /** Where one had to go back lately. */ marks: number[]; daily: Record<string, number>; oldBest: number; told: string[] }
const PLAIN: Memory = { best: {}, clean: {}, tries: {}, thanks: 0, total: 0, bays: [], old: [], marks: [], daily: {}, oldBest: 0, told: [] };
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...(JSON.parse(JSON.stringify(PLAIN)) as Memory), ...ctx.save.get<Partial<Memory>>('road', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('road', memory(ctx)); }
export const won = (m: Memory, i: number): boolean => m.best[i] !== undefined;
export const isOpen = (m: Memory, i: number): boolean => i === 0 || won(m, i - 1);
export const nextTrip = (m: Memory): number => TRIPS.findIndex((_, i) => !won(m, i));
export const allBays = (m: Memory, old: boolean): number[] => (old ? [...OLD, ...m.old] : [...NATURE, ...m.bays]);
export const canDig = (m: Memory, old: boolean): boolean => m.thanks >= DIG && allBays(m, old).length < MOST;
export const oldOpen = (m: Memory): boolean => nextTrip(m) < 0 && allBays(m, false).length >= MOST;
export const today = (): string => { const d = new Date(); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; };
export const dayNumber = (): number => { const d = new Date(); return d.getFullYear() * 400 + d.getMonth() * 32 + d.getDate(); };
