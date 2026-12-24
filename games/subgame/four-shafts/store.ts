// What is remembered: cloths matched, drafts left on the loom, the wall of the shop, old charts.
import type { Ctx } from '../../../engine/api/core';
import type { Draft } from './cloth';

export interface Item { d: Draft; dye: string[]; cut: number }
export interface Memory { done: number[]; charts: number[]; days: number[]; /** Drafts one has left lying, by what they belong to. */ work: Record<string, { d: Draft; n: number }>; wall: Item[]; free: Item | null; told: string[]; visits: number }
const PLAIN: Memory = { done: [], charts: [], days: [], work: {}, wall: [], free: null, told: [], visits: 0 };
export const HOOKS = 24;
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...(JSON.parse(JSON.stringify(PLAIN)) as Memory), ...ctx.save.get<Partial<Memory>>('loom', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('loom', memory(ctx)); }
/** How many groups of two have at least one cloth matched, counted from the first without a gap. */
export function groups(m: Memory): number { let g = 0; while (g < 10 && (m.done.includes(g * 2) || m.done.includes(g * 2 + 1))) g++; return g; }
export const isOpen = (m: Memory, i: number): boolean => Math.floor(i / 2) <= groups(m);
export const nextCloth = (m: Memory, after = -1): number => { for (let k = 1; k <= 20; k++) { const i = (after + k + 20) % 20; if (isOpen(m, i) && !m.done.includes(i)) return i; } return -1; };
export const has = (m: Memory, what: 'free' | 'four' | 'sixteen' | 'charts'): boolean => groups(m) >= { free: 2, four: 5, sixteen: 8, charts: 10 }[what];
export const dayNumber = (): number => { const d = new Date(); return d.getFullYear() * 400 + d.getMonth() * 32 + d.getDate(); };
