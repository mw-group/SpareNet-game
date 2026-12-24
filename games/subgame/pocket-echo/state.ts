// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import { none, type Lines } from './rules';
import { NAMES, T, say, type Lang } from './words';

export interface Kept { at: number; stars: Record<string, number>; spent: number; tools: string[]; /** The lines at the beginning of each night. */ habit: Record<number, Lines>; name: number; pages: number; ended: boolean; seen: string[]; /** How often each kind of remark was made, and the last few. */ said: Record<string, number>; recent: string[]; /** The last small move of the echo. */ move: string }
const NEW: Kept = { at: 0, stars: {}, spent: 0, tools: [], habit: { 0: none() }, name: -1, pages: 0, ended: false, seen: [], said: {}, recent: [], move: '' };
export function load(ctx: Ctx): Kept { return JSON.parse(JSON.stringify({ ...NEW, ...ctx.save.get<Partial<Kept>>('valley', {}) })) as Kept; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('valley', k);
export const has = (k: Kept, tool: string): boolean => k.tools.includes(tool);
export const purse = (k: Kept): number => Object.values(k.stars).reduce((a, b) => a + b, 0) - k.spent;
export const nameOf = (k: Kept, lang: Lang): string => (k.name >= 0 ? say(NAMES[k.name], lang) : say(T.it, lang));
