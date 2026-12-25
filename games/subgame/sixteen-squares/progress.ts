// Sixteen Squares of Me, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { AREA, BEST, DOORS, LEVELS } from './levels';
import type { Item } from './run';
export interface Own { items: Item[]; walked: number }
/** best: squares brought home (0 not yet walked); open: doors filled; little: walks done with the least; times in seconds. */
export interface Progress { best: number[]; open: number; little: number[]; times: number[]; told: string[]; ended: boolean; steps: number; own: Own[] }
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { best: LEVELS.map((_, i) => p.best?.[i] ?? 0), open: p.open ?? 0, little: p.little ?? [], times: LEVELS.map((_, i) => p.times?.[i] ?? 0), told: p.told ?? [], ended: p.ended ?? false, steps: p.steps ?? 0, own: [0, 1, 2].map((i) => p.own?.[i] ?? { items: [], walked: 0 }) }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const done = (p: Progress): number => { const i = p.best.indexOf(0); return i < 0 ? LEVELS.length : i; };
export const finished = (p: Progress): boolean => done(p) >= LEVELS.length;
export const home = (p: Progress): number => p.best.reduce((a, b) => a + b, 0);
export const spent = (n: number): number => DOORS.slice(0, n).reduce((a, d) => a + d.need, 0);
/** Squares lying on the wall, not yet put into a door. */
export const loose = (p: Progress): number => home(p) - spent(p.open);
/** The door that stands before walk k, or -1. */
export const doorAt = (p: Progress, k: number): number => { const i = DOORS.findIndex((d) => d.at === k); return i >= 0 && i >= p.open ? i : -1; };
export const ALL = BEST.reduce((a, b) => a + b.left, 0);
export const quarter = (p: Progress): number => Math.min(3, Math.max(0, AREA.findIndex((e) => done(p) < e)) );
