// What is remembered: how many calls were answered in time, lessons, the best tracks of each call, snow, lamps, who sits where.
import type { Ctx } from '../../../engine/api/core';
import type { Node } from './city';
import type { Setup } from './play';

export interface Best { time: number; hits: number; gold: number; track: number[]; route: Node[] }
export interface Memory { done: number; skill: number[]; best: Record<number, Best>; snow: Record<number, number>; lit: number[]; seat: number; tries: Record<string, number>; moved: number }
let now: Memory | null = null;
export const FRAME = 0.7;
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ done: 0, skill: [0, 0, 0], best: {}, snow: {}, lit: [], seat: 0, tries: {}, moved: 0 }, ...ctx.save.get<Partial<Memory>>('tail', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('tail', memory(ctx)); }
/** Lessons that are not used yet: one for each call in time, eleven at most. */
export const points = (m: Memory): number => Math.min(11, m.done) - m.skill.reduce((a, q) => a + q, 0);
/** Every second place of a track is enough for the picture on the wall. */
const thin = (t: number[]): number[] => t.filter((_, i) => Math.floor(i / 4) % 2 === 0);
export function finish(ctx: Ctx, s: Setup, r: { won: boolean; time: number; hits: number; gold: number; track: number[] }): { framed: boolean; all: boolean } {
  const m = memory(ctx), key = `${s.mode}${s.n}`; let framed = false, all = false; if (!r.won) m.tries[key] = (m.tries[key] ?? 0) + 1; else if (s.mode === 'story') { const old = m.best[s.n]; framed = r.gold >= FRAME && !(old && old.gold >= FRAME); if (!old || r.gold > old.gold) m.best[s.n] = { time: r.time, hits: r.hits, gold: r.gold, track: thin(r.track), route: s.route }; if (m.done === s.n) m.done++; } else if (s.mode === 'snow') m.snow[s.n] = Math.min(m.snow[s.n] ?? 1e9, Math.round(r.time)); else if (!m.lit.includes(s.n)) { m.lit.push(s.n); all = m.lit.length === 30; } keep(ctx); return { framed, all };
}
