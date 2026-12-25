// What is remembered: the voyage under way with the morning its sea began, things fished out, parks on the shore.
import type { Ctx } from '../../../engine/api/core';
import { fresh, type State } from './ice';

export interface Park { cells: [number, number, string][]; route: number; days: number }
export interface Memory { rest: { state: State; from: string } | null; meet: string; things: string[]; parks: Park[]; seen: string[]; cm: boolean; trips: number }
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ rest: null, meet: '', things: [], parks: [], seen: [], cm: false, trips: 0 }, ...ctx.save.get<Partial<Memory>>('floe', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('floe', memory(ctx)); }
/** Whether something was explained before; with `set` it is from now on. */
export function seen(ctx: Ctx, key: string, set = false): boolean { const m = memory(ctx), was = m.seen.includes(key); if (set && !was) { m.seen.push(key); keep(ctx); } return was; }
/** Casts off. The first voyage south is the same for everybody, later ones have their own weather. */
export function cast(ctx: Ctx, route: number): void { const m = memory(ctx), s = fresh(route, route ? 100 + m.trips : m.trips + 1); m.trips++; m.meet = ''; m.rest = { state: s, from: JSON.stringify(s) }; keep(ctx); }
/** The floe reaches the harbour and becomes a park; eight of them have room. */
export function land(ctx: Ctx, s: State): void { const m = memory(ctx); m.parks.push({ cells: s.cells.map((c) => [c.q, c.r, c.item]), route: s.route, days: s.all }); if (m.parks.length > 8) m.parks.shift(); m.rest = null; keep(ctx); }
