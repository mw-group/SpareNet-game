// What is remembered between two visits: the running week, the ledger, the purse, the house, the notebook of another village.
import type { Ctx } from '../../../engine/api/core';
import { BASE, beans, chance, cloth, draw, evening, notch, OMENS, WEEKS, type Eve, type Omen } from './rules';

export interface Now { week: number; day: number; eve: Eve | null; cloth: number; beans: number; same: number; plain: number; rain: number; told: number }
const FRESH: Now = { week: 0, day: 0, eve: null, cloth: 0, beans: 0, same: 0, plain: 0, rain: 0, told: -1 };
export const nowOf = (ctx: Ctx): Now => ({ ...FRESH, ...ctx.save.get<Partial<Now>>('now', {}) });
/** The week that has just ended and has not been shown in the ledger yet. */
export interface Done { week: number; beans: number; same: number; plain: number; rain: number; cloth: number }

export const purse = (ctx: Ctx): number => ctx.save.get('beans', 0);
export const have = (ctx: Ctx): string[] => ctx.save.get<string[]>('have', []);
export const roofOn = (ctx: Ctx): number => ctx.save.get('roof', 0);
/** For each number said: how often, and how often it rained then. */
export const book = (ctx: Ctx): [number, number][] => ctx.save.get<[number, number][]>('book', Array.from({ length: 10 }, () => [0, 0] as [number, number]));
export const weekSeason = (week: number): number => WEEKS[week % 10].season;
export const strictFrom = 3;

/** Tonight. The very first evening is drawn until the swallows are there; the rain is as likely as they say, nobody touches it. */
export function tonight(ctx: Ctx): { now: Now; eve: Eve } {
  const now = nowOf(ctx), r = (): number => ctx.random.next();
  if (!now.eve) {
    if (now.week >= 10) now.eve = draw(BASE[weekSeason(now.week)], OMENS.map((_o, i) => i).sort(() => r() - 0.5).slice(0, 4), r, OMENS);
    else do now.eve = evening(now.week, now.day, r); while (now.week === 0 && now.day === 0 && !now.eve.seen[0]);
    ctx.save.set('now', now);
  }
  return { now: now, eve: now.eve };
}

export interface Hung { honest: number; got: number; rain: boolean; mm: number; clothNow: number; last: boolean }
function record(ctx: Ctx, said: number, rain: boolean, got: number): number {
  const b = book(ctx);
  b[said] = [b[said][0] + 1, b[said][1] + (rain ? 1 : 0)];
  ctx.save.set('book', b);
  ctx.save.set('beans', purse(ctx) + got);
  const mm = rain ? 2 + Math.round(ctx.random.next() ** 2 * 46) : 0;
  ctx.save.set('mm', ctx.save.get('mm', 0) + mm);
  return mm;
}
/** The board hangs: everything of this day is settled and saved at once; what follows only shows it. */
export function hangUp(ctx: Ctx, said: number, plain: boolean): Hung {
  const { now, eve } = tonight(ctx), honest = notch(chance(eve)), got = beans(said, honest, now.week >= strictFrom), mm = record(ctx, said, eve.rain, got);
  now.cloth = cloth(now.cloth, said, eve.rain); now.beans += got; now.rain += eve.rain ? 1 : 0;
  if (said === honest) now.same++;
  if (plain) now.plain++;
  now.day++; now.eve = null;
  const last = now.day >= 7, hung = { honest: honest, got: got, rain: eve.rain, mm: mm, clothNow: now.cloth, last: last };
  if (last) {
    ctx.save.set('done', { week: now.week, beans: now.beans, same: now.same, plain: now.plain, rain: now.rain, cloth: now.cloth } as Done);
    ctx.save.set('now', { ...FRESH, week: now.week + 1, told: now.told });
  } else ctx.save.set('now', now);
  return hung;
}

// ───────── Another village ─────────

/** Seen and watched: rainy evenings watched, seen on them, dry evenings watched, seen on them. */
export type Tally = [number, number, number, number];
export interface Away { seed: number; night: number; rain: number; tally: Record<number, Tally>; day: number; eve: Eve | null; beans: number; asked: boolean }
export const awayOf = (ctx: Ctx): Away => ctx.save.get<Away>('away', { seed: 1, night: 0, rain: 0, tally: {}, day: 0, eve: null, beans: 0, asked: false });
/** The numbers as the notebook has them, in halves of ten; null where nothing was watched. */
export function noted(a: Away, o: number): { rain: number | null; dry: number | null } {
  const t = a.tally[o] ?? [0, 0, 0, 0], half = (k: number, n: number): number | null => (n ? Math.round(k / n * 20) / 2 : null);
  return { rain: half(t[1], t[0]), dry: half(t[3], t[2]) };
}
export function hangAway(ctx: Ctx, said: number, table: Omen[]): Hung {
  const a = awayOf(ctx), eve = a.eve!, honest = notch(chance(eve, table)), got = beans(said, honest, false), mm = record(ctx, said, eve.rain, got);
  a.day++; a.beans += got; a.eve = null;
  ctx.save.set('away', a);
  return { honest: honest, got: got, rain: eve.rain, mm: mm, clothNow: 0, last: a.day >= 7 };
}
