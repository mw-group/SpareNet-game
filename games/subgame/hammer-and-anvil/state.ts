// What is kept between two runs. A street is written down at the door of every yard.
import type { Ctx } from '../../../engine/api/core';
import { NONE, pay, PRICES, type Gear, type Role, type Tool } from './rules';

export interface Run { street: number; yard: number; hearts: Record<Role, number> | null; time: number; tries: number; /** Yards walked as this or that. */ as: Record<Role, number> }
export interface Saved { parts: number; gear: Gear; /** Streets cleared so far. */ done: number; nails: Record<Role, number[]>; best: number[]; role: Role; two: boolean; at: number; run: Run | null; seen: string[]; ended: boolean }
const NEW: Saved = { parts: 0, gear: { ...NONE }, done: 0, nails: { hammer: [], anvil: [] }, best: [], role: 'hammer', two: false, at: 0, run: null, seen: [], ended: false };
const copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
export const load = (ctx: Ctx): Saved => ({ ...copy(NEW), ...copy(ctx.save.get<Partial<Saved>>('shop', {})) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('shop', s);
export const fresh = (): Saved => copy(NEW);
export const begin = (s: Saved, street: number): void => { s.at = street; s.run = { street, yard: 0, hearts: null, time: 0, tries: 0, as: { hammer: 0, anvil: 0 } }; };
export interface Prize { parts: number; first: boolean; nails: Role[]; time: number; faster: number }
/** The street is cleared: parts, nails, watch. */
export function finish(s: Saved): Prize {
  const r = s.run!, n = r.street, first = n >= s.done, parts = pay(n, first), old = s.best[n] ?? 0, mine: Role[] = s.two ? ['hammer', 'anvil'] : [r.as.hammer > r.as.anvil || (r.as.hammer === r.as.anvil && s.role === 'hammer') ? 'hammer' : 'anvil'], nails = mine.filter((q) => !s.nails[q].includes(n)); for (const q of nails) s.nails[q].push(n); s.parts += parts; if (first) s.done = n + 1; if (!old || r.time < old) s.best[n] = Math.round(r.time * 10) / 10; s.run = null; return { parts, first, nails, time: r.time, faster: old && r.time < old ? Math.round(old - r.time) : 0 };
}
export const price = (s: Saved, t: Tool): number | null => PRICES[t][s.gear[t]] ?? null;
export function buy(s: Saved, t: Tool): boolean { const p = price(s, t); if (p === null || p > s.parts) return false; s.parts -= p; s.gear[t]++; return true; }
export const clock = (t: number): string => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
