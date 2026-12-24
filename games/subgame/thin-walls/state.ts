// What is kept between two visits, and what a month does to a house.
import type { Ctx } from '../../../engine/api/core';
import { account, feasted, MONTHS, MONTHS2, MOVE, NOFIT, numbered, peopleIn, PRICE, PUZZLES, solve, START, dice, isRoom, col, rooms, type Account, type Fit, type House, type Month, type Plan, type Tenant } from './rules';

export type Mode = { kind: 'a' | 'b' } | { kind: 'p'; id: string };
export interface Home { month: number; plan: Plan; start: Plan; fit: Fit; spare: { rug: number; shelf: number }; coins: number; passed: boolean; tries: number; moons: number[]; treats: number[]; done: boolean; begin: string; prev: string }
export interface Saved { a: Home; b: Home | null; best: Record<string, number>; plans: Record<string, Plan>; told: string[]; number: number }
const fresh = (coins: number): Home => ({ month: 1, plan: {}, start: {}, fit: { rugs: [], shelves: [] }, spare: { rug: 0, shelf: 0 }, coins, passed: false, tries: 0, moons: [], treats: [], done: false, begin: '', prev: '' });
export function load(ctx: Ctx): Saved { const s = ctx.save.get<Partial<Saved>>('house', {}); return { a: s.a ?? fresh(START), b: s.b ?? null, best: s.best ?? {}, plans: s.plans ?? {}, told: s.told ?? [], number: s.number ?? 1 }; }
export function store(ctx: Ctx, s: Saved): void { ctx.save.set('house', s); }

/** Everything the page needs to know about the house it shows. */
export interface Case { mode: Mode; month: Month; people: Tenant[]; home: Home | null; plan: Plan; fit: Fit; last: number }
export function open(s: Saved, mode: Mode): Case {
  if (mode.kind === 'p') { const z = mode.id[0] === 'n' && /\d/.test(mode.id) ? numbered(+mode.id.slice(1)) : PUZZLES.find((p) => p.id === mode.id)!, plan = s.plans[mode.id] ?? {}; return { mode, month: { people: z.who, house: z.house, limit: 0, build: 0, feast: 'none' }, people: peopleIn(1), home: null, plan, fit: { rugs: [], shelves: [] }, last: 0 }; }
  if (mode.kind === 'b' && !s.b) s.b = fresh(60);
  const home = mode.kind === 'a' ? s.a : s.b!, list = mode.kind === 'a' ? MONTHS : MONTHS2, plain = list[home.month - 1], month = { ...plain, limit: plain.limit + used(home) };
  if (!home.begin) home.begin = snap(home);
  return { mode, month, people: (mode.kind === 'a' ? peopleIn(home.month) : peopleIn(13)).map((p) => feasted(p, month.feast)), home, plan: home.plan, fit: home.fit, last: list.length };
}
/** After three months people get used to things: from then on one bean more each time. */
export const used = (h: Home): number => Math.max(0, h.tries - 3);
const snap = (h: Home): string => JSON.stringify({ ...h, begin: '', prev: '' });
export const books = (c: Case, plan = c.plan, fit = c.fit): Account => account(c.month.house, c.people, plan, fit, c.month.feast);
export const waiting = (c: Case): number[] => { const in_ = Object.values(c.plan); return c.month.people.filter((p) => !in_.includes(p)); };
export function putIn(plan: Plan, who: number, room: number): Plan {
  const p: Plan = { ...plan }, from = Object.keys(p).map(Number).find((r) => p[r] === who), other = p[room];
  if (from !== undefined) delete p[from]; p[room] = who; if (other !== undefined && other !== who && from !== undefined) p[from] = other; return p;
}
export const moved = (h: Home): number => Object.keys(h.start).filter((r) => { const w = h.start[+r]; return h.plan[+r] !== w; }).length;

export interface Outcome { acc: Account; ok: boolean; moves: number; fee: number; moon: boolean; treats: number[]; worst: number }
export function month(c: Case): Outcome {
  const h = c.home!, acc = books(c), ok = acc.grudge <= c.month.limit, moves = moved(h), fee = Math.min(h.coins, moves * MOVE), treats = c.month.people.filter((p) => acc.each[p].likes.length > 1 && !h.treats.includes(p)), moon = acc.grudge === 0 && !h.moons.includes(h.month);
  h.coins += acc.rent - fee; h.tries++; if (ok) h.passed = true; if (moon) h.moons.push(h.month); h.treats.push(...treats); h.start = { ...h.plan };
  const worst = [...c.month.people].sort((a, b) => acc.each[b].grudge - acc.each[a].grudge)[0]; return { acc, ok, moves, fee, moon, treats, worst };
}
/** When a house grows wider, everybody keeps his room. */
const remap = (r: number, a: House, b: House): number => Math.floor(r / a.cols) * b.cols + (r % a.cols);
export function nextMonth(c: Case): void {
  const h = c.home!, list = c.mode.kind === 'a' ? MONTHS : MONTHS2; h.coins -= c.month.build; h.prev = h.begin; h.month++; const from = c.month.house, to = list[h.month - 1].house, m = (p: Plan): Plan => Object.fromEntries(Object.entries(p).map(([r, w]) => [remap(+r, from, to), w]));
  h.plan = m(h.plan); h.fit = { rugs: h.fit.rugs.map((r) => remap(r, from, to)), shelves: h.fit.shelves.map((r) => remap(r, from, to)) }; h.start = { ...h.plan }; h.passed = false; h.tries = 0; h.begin = snap(h);
}
export function undo(s: Saved, mode: Mode): void { const h = mode.kind === 'a' ? s.a : s.b; if (!h?.prev) return; const p = JSON.parse(h.prev) as Home; p.begin = h.prev; p.moons = [...new Set([...p.moons, ...h.moons])]; p.treats = [...new Set([...p.treats, ...h.treats])]; p.done = h.done; if (mode.kind === 'a') s.a = p; else s.b = p; }

/** The walls a shelf can stand at: named by the room on their left. */
export const walls = (h: House): number[] => rooms(h).filter((r) => col(h, r) < h.cols - 1 && isRoom(h, r + 1));
export interface Tip { kind: 'swap' | 'to' | 'rug' | 'shelf' | 'none'; a?: number; b?: number; room?: number }
/** What the porter would do: the one change that helps most. */
export function tip(c: Case): Tip {
  const now = books(c).grudge, rs = rooms(c.month.house); let best = now, t: Tip = { kind: 'none' };
  for (const r of rs) { const w = c.plan[r]; if (w === undefined) continue; for (const q of rs) { if (q === r || (c.plan[q] !== undefined && q < r)) continue; const g = books(c, putIn(c.plan, w, q)).grudge; if (g < best) { best = g; t = c.plan[q] === undefined ? { kind: 'to', a: w, room: q } : { kind: 'swap', a: w, b: c.plan[q] }; } } }
  if (t.kind !== 'none' || !c.home) return t;
  const rich = (n: number): boolean => n > 0 || c.home!.coins >= PRICE;
  if (rich(c.home.spare.rug)) for (const r of rs) if (!c.fit.rugs.includes(r) && c.plan[r] !== undefined) { const g = books(c, c.plan, { ...c.fit, rugs: [...c.fit.rugs, r] }).grudge; if (g < best) { best = g; t = { kind: 'rug', a: c.plan[r], room: r }; } }
  if (rich(c.home.spare.shelf) && hasShelf(c)) for (const r of walls(c.month.house)) if (!c.fit.shelves.includes(r)) { const g = books(c, c.plan, { ...c.fit, shelves: [...c.fit.shelves, r] }).grudge; if (g < best) { best = g; t = { kind: 'shelf', a: c.plan[r] ?? c.plan[r + 1], room: r }; } }
  return t;
}
export const hasRug = (c: Case): boolean => c.mode.kind === 'b' || (c.mode.kind === 'a' && c.home!.month >= 2);
export const hasShelf = (c: Case): boolean => c.mode.kind === 'b' || (c.mode.kind === 'a' && c.home!.month >= 4);
export const example = (h: House, who: number[], people: Tenant[]): Plan => solve(h, people, who, 6000, dice(4), NOFIT).plan;
