// What is remembered: races made in time, best strips, Nova's strips, gear, who has led, the trail of one's own, and a race
// that is still under way.
import type { Ctx } from '../../../engine/api/core';
import { DOGS, MO, RACES, willing, type Course, type Kit, type Piece, type Race, type Spell, type State } from './race';

export type Kind = 'race' | 'week' | 'own' | 'school';
export interface Setup { kind: Kind; n: number; team: number[]; lead: number; state?: State; other?: State }
export interface Best { time: number; pieces: Piece[]; key?: string }
export interface Memory { done: number; best: Record<number, Best>; last: Record<number, Best>; miss: Record<number, number>; nova: number[]; coins: number; kit: Kit; led: number[]; team: number[]; own: { km: number; start: number; sky: number }; ownBest: Record<string, Best>; week: Best | null; rest: Setup | null; seen: string[] }
let now: Memory | null = null;
export function memory(ctx: Ctx): Memory { return (now ??= { ...{ done: 0, best: {}, last: {}, miss: {}, nova: [], coins: 0, kit: { sled: 0, boots: 0, straw: 0 }, led: [], team: [0, 1, 2, 5, 6, 7, 10, 11], own: { km: 120, start: 18, sky: 0 }, ownBest: {}, week: null, rest: null, seen: [] }, ...ctx.save.get<Partial<Memory>>('sled', {}) }); }
export function keep(ctx: Ctx): void { ctx.save.set('sled', memory(ctx)); }
/** Whether something was explained before; with `set` it is from now on. */
export function seen(ctx: Ctx, key: string, set = false): boolean { const m = memory(ctx), was = m.seen.includes(key); if (set && !was) { m.seen.push(key); keep(ctx); } return was; }
const FREE = 999, SKY: Spell[][] = [[], [{ from: 0, to: 12, by: -0.3 }], [{ from: 10, to: 999, by: 0.25 }], [{ from: 8, to: 18, by: -0.2, day: true }]], LOOKS = ['pine', 'coast', 'long', 'fog', 'white', 'river', 'town', 'lake'];
export const week = (): number => Math.floor((Date.now() / 864e5 + 3) / 7);
const woods = (km: number, seed: number): [number, number][] => { const l: [number, number][] = []; for (let a = 18 + (seed % 5) * 4; a < km - 14; a += 38 + ((seed * 7 + a) % 4) * 7) l.push([a, a + 8 + (a % 5)]); return l; };
export function courseOf(ctx: Ctx, s: { kind: Kind; n: number }): Course {
  if (s.kind === 'race') return RACES[s.n]; const m = memory(ctx); if (s.kind === 'school') return { id: 'school', km: 40, start: 21, limit: FREE, prize: 0, nova: 0, look: 'pine', woods: [[16, 24]], spells: [] }; if (s.kind === 'own') { const o = m.own; return { id: 'own', km: o.km, start: o.start, limit: FREE, prize: 0, nova: 0, look: ['coast', 'fog', 'long', 'white'][o.sky], woods: woods(o.km, o.start), spells: SKY[o.sky] }; }
  const k = week(); return { id: 'week', km: 100 + ((k * 5) % 9) * 20, start: (k * 7) % 24, limit: FREE, prize: 0, nova: 0, look: LOOKS[k % 8], woods: woods(180, k), spells: [...SKY[k % 4], { from: 14 + (k % 9), to: 22 + (k % 9), by: k % 2 ? 0.2 : -0.2 }] };
}
export const ownKey = (m: Memory): string => `${m.own.km}-${m.own.start}-${m.own.sky}`;
export interface End { won: boolean; time: number; prize: number; nova: boolean; led: number; last: boolean; old: Best | null; worst: number; misses: number }
/** The hour of running on the softest snow. */
function worst(r: Race): number { const { pieces, t } = r.s; let at = -1, v = 0.62; for (let q = 0.5; q < t - 0.5; q += 0.5) { let k = 0; while (k + 1 < pieces.length && pieces[k + 1].at <= q) k++; const keep = r.s.t; r.s.t = q; const soft = 1 - r.snow; r.s.t = keep; if (pieces[k].run && soft > v) { v = soft; at = q; } } return at; }
export function finish(ctx: Ctx, s: Setup, r: Race): End {
  const m = memory(ctx), c = r.c, time = r.s.t, won = time <= c.limit, b: Best = { time, pieces: r.s.pieces.map((q) => ({ at: +q.at.toFixed(2), run: q.run })) }; let prize = 0, nova = false, old: Best | null = null, last = false; const led = m.led.includes(r.s.lead) ? -1 : r.s.lead; if (led >= 0) m.led.push(led);
  if (s.kind === 'race') { old = m.last[s.n] ?? null; m.last[s.n] = b; prize = won ? c.prize : c.prize / 2; m.coins += prize; if (won) { if (m.done === s.n) { m.done++; last = s.n === 7; } if (!m.best[s.n] || time < m.best[s.n].time) m.best[s.n] = b; if (time <= c.nova && !m.nova.includes(s.n)) { m.nova.push(s.n); nova = true; } } else m.miss[s.n] = (m.miss[s.n] ?? 0) + 1; } else if (s.kind === 'own') { const k = ownKey(m); old = m.ownBest[k] ?? null; if (!old || time < old.time) m.ownBest[k] = b; } else if (s.kind === 'week') { const k = `${week()}`; old = m.week?.key === k ? m.week : null; if (!old || time < old.time) m.week = { ...b, key: k }; }
  m.rest = null; keep(ctx); return { won, time, prize, nova, led, last, old, worst: worst(r), misses: m.miss[s.n] ?? 0 };
}
/** The one who leads first: whoever leads most easily. */
export const leader = (team: number[]): number => { const l = team.filter(willing); return l.includes(0) ? 0 : l.sort((a, b) => DOGS[a].lead * DOGS[a].cost - DOGS[b].lead * DOGS[b].cost)[0] ?? team[0]; };
void MO;
