// What is kept between two evenings, a race in the middle included.
import type { Ctx } from '../../../engine/api/core';
import { dice, GIVEN, IDS, legsOf, legTime, RACES, START, teamAt, field, slots, thirdOf, type Id, type Leg, type Runner } from './rules';

/** One leg that has been run. */
export interface Row { id: Id; t: number; trace: number[]; blown: number; knot: boolean; /** Metres left when the breath was gone, and the share brought home. */ dry: number; rest: number; rank: number }
export interface Going { i: number; again: boolean; order: Id[]; rows: Row[]; /** Which roads the ten-leg run takes. */ ten?: [number, number][] }
export interface Saved {
  year: number; next: number; team: Runner[]; places: number[]; best: number[]; chairs: number; knots: number[];
  ran: Record<string, number>; trained: Record<string, number>; topped: Record<string, number>; seen: string[]; told: string[];
  orders: Id[][]; slots: number; go: Going | null; tap: boolean; names: Id[][]; gone: Id[]; ended: boolean; long: number[]; races: number;
}
const NEW: Saved = { year: 0, next: 0, team: START.slice(0, 5), places: [], best: [], chairs: 0, knots: [], ran: {}, trained: {}, topped: {}, seen: [], told: [], orders: [], slots: 0, go: null, tap: false, names: [['hatsu', 'umi', 'gaku', 'suzu', 'mei']], gone: [], ended: false, long: [], races: 0 };
const copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
export const load = (ctx: Ctx): Saved => ({ ...copy(NEW), ...copy(ctx.save.get<Partial<Saved>>('team', {})) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('team', s);
export const runner = (s: Saved, id: Id): Runner => s.team.find((w) => w.id === id) ?? s.team[0];
/** Who is in the team by now. */
export const crew = (s: Saved, i = s.next): Runner[] => (s.year ? s.team : teamAt(Math.min(9, i)).map((id) => runner(s, id)));
export const chooses = (s: Saved, i: number): boolean => i >= 3 || s.year > 0 || s.next > 3;
export const orderOf = (s: Saved, i: number): Id[] => {
  const n = RACES[i].legs.length, o = s.orders[i], here = (id: Id): boolean => s.team.some((w) => w.id === id); if (o && o.length === n && new Set(o).size === n && o.every(here)) return [...o];
  if (!s.year && i < 3) return [...GIVEN[i]]; return s.team.slice(0, n).map((w) => w.id);
};
export const legsFor = (s: Saved, g: Going): Leg[] => (g.ten ? g.ten.map(([a, b]) => legsOf(a, s.year)[b]) : legsOf(g.i, s.year));
/** Everything one leg needs: how long the others take, and where they are. */
export function setting(s: Saved, g: Going, j: number): { nominal: number; T0: number; start: number[]; at: number[][] } {
  const [a, b] = g.ten ? g.ten[j] : [g.i, j], f = field(a, s.year); return { nominal: legTime(a, b, s.year), T0: g.ten ? f.start[2][b] + 1 : g.rows.reduce((q, r) => q + r.t, 0), start: f.start.map((q) => q[b]), at: f.at.map((q) => q[b]) };
}
export function begin(s: Saved, i: number, order: Id[]): Going { return { i, again: i < s.next || (s.places[i] ?? 9) <= 3, order, rows: [] }; }
export function beginTen(s: Saved, seed: number): Going {
  const roll = dice(seed), ten: [number, number][] = [], ids = s.team.map((w) => w.id); while (ten.length < 10) { const a = Math.floor(roll() * 10), b = Math.floor(roll() * RACES[a].legs.length); if (!ten.some(([x, y]) => x === a && y === b)) ten.push([a, b]); } return { i: -1, again: true, order: [...ids, ...ids], rows: [], ten };
}
export interface Outcome { i: number; year: number; time: number; place: number; again: boolean; rows: Row[]; record: boolean; slots: number; table: { team: number; time: number }[] }
/** Books a finished race. */
export function finish(s: Saved, g: Going): Outcome {
  const time = g.rows.reduce((a, r) => a + r.t, 0), f = field(g.i, s.year), place = 1 + f.total.filter((t) => t < time).length, third = thirdOf(g.i, s.year), record = !s.best[g.i] || time < s.best[g.i], got = g.again ? 4 : slots(place, time, third);
  if (record) s.best[g.i] = time; if (place === 1 && (s.places[g.i] ?? 9) > 1) s.chairs++; s.places[g.i] = Math.min(s.places[g.i] ?? 9, place); s.races++; s.slots += got; s.go = null;
  g.rows.forEach((r, j) => { s.ran[r.id] = (s.ran[r.id] ?? 0) + 1; if (r.rank <= 2) s.topped[r.id] = (s.topped[r.id] ?? 0) + 1; const k = g.i * 5 + j; if (r.knot && !s.knots.includes(k)) s.knots.push(k); }); s.orders[g.i] = [...g.order]; if (g.i === s.next && place <= 3) s.next++;
  return { i: g.i, year: s.year, time, place, again: g.again, rows: g.rows, record, slots: got, table: [...f.total.map((t, k) => ({ team: k, time: t })), { team: -1, time }].sort((a, b) => a.time - b.time) };
}
/** The next small scene that has been earned and not yet seen. */
export function story(s: Saved): [Id, number] | null {
  for (const id of ['hatsu', 'umi', 'gaku', 'suzu', 'mei'] as Id[]) { if (!s.team.some((w) => w.id === id)) continue; const have = [(s.ran[id] ?? 0) >= 3, (s.trained[id] ?? 0) >= 6, (s.topped[id] ?? 0) >= 1]; for (let k = 0; k < 3; k++) if (have[k] && !s.seen.includes(id + k)) return [id, k]; } return null;
}
export const newcomers = (s: Saved): Id[] => IDS.filter((id) => !s.gone.includes(id) && !s.team.some((w) => w.id === id));
export const clock = (t: number): string => { const q = Math.round(t); return `${Math.floor(q / 60)}:${String(q % 60).padStart(2, '0')}`; };
/** 1st, 2nd … in the player's language. */
export const nth = (n: number, lang: number): string => (lang === 1 ? `${n}位` : lang === 2 ? `第 ${n} 名` : n + (n === 1 ? 'st' : n === 2 ? 'nd' : n === 3 ? 'rd' : 'th'));
