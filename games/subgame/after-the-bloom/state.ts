// What is kept between two runs. The year itself is plain data and is written down after every turn.
import type { Ctx } from '../../../engine/api/core';
import { FIELDS, GEARS, hash, LANDS, LOANS, newYear, placesOf, winter, type Field, type Gear, type Seed, type World, type Year } from './rules';

export type Mode = 'main' | 'own' | 'week';
export interface Saved {
  /** Which of the six years; 7 = the road goes on without a loan. */
  stage: number; year: number; money: number; boxes: number; s: number; gears: Gear[]; y: Year | null; side: { y: Year; mode: Mode; key: number } | null;
  /** When every field bloomed: by year, first and last turn. */
  bands: Record<string, Partial<Record<Field, [number, number]>>>; sights: string[]; jars: Field[]; met: Field[]; seen: string[]; land: { km: number; seeds: Seed[] } | null; order: number[]; best: Record<string, number>; ended: boolean; runs: number; /** The year is over, the loan not yet spoken of. */ winter: boolean; /** Loan settled, shop and paper still to come. */ paper: boolean; end: End | null;
}
const NEW: Saved = { stage: 1, year: 1, money: 60, boxes: 10, s: 0.5, gears: [], y: null, side: null, bands: {}, sights: [], jars: [], met: [], seen: [], land: null, order: FIELDS.map((_, k) => k), best: {}, ended: false, runs: 0, winter: false, paper: false, end: null };
const copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
export const load = (ctx: Ctx): Saved => ({ ...copy(NEW), ...copy(ctx.save.get<Partial<Saved>>('road', {})) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('road', s);
export const wipe = (s: Saved): Saved => ({ ...copy(NEW), sights: s.sights, best: s.best });

export const worldOf = (s: Saved): World => ({ year: s.year, stage: s.stage, ...(s.land ? { land: s.land } : {}) });
export const loanOf = (s: Saved): number => LOANS[s.stage - 1] ?? 0;
/** The year on the road; a new one is begun when there is none. */
export function yearOf(s: Saved): Year { if (!s.y) { s.y = newYear(worldOf(s), s.boxes, s.money, s.gears, s.s); s.winter = false; } return s.y; }

/** Weeks since a Monday long ago: everybody has the same road until Sunday. */
export const weekNo = (): number => Math.floor((Date.now() / 86400000 - 4) / 7);
export function weekOrder(n: number): number[] { const left = FIELDS.map((_, k) => k), at: number[] = [], first = hash(n, 1) < 0.5 ? 0 : 1; at.push(first); left.splice(first, 1); while (left.length) at.push(left.splice(Math.floor(hash(n, left.length, 3) * left.length), 1)[0]); const order: number[] = []; at.forEach((f, pos) => { order[f] = pos; }); return order; }
/** One year on another road, the same start for everybody. */
export function sideYear(s: Saved, mode: Mode): { y: Year; mode: Mode; key: number } { const week = weekNo(), order = mode === 'week' ? weekOrder(week) : s.order, w: World = { year: mode === 'week' ? 1000 + (week % 5000) : 900, stage: 6, order: [...order], free: true }; return { y: newYear(w, 24, 400, GEARS.map((g) => g.id), 0.6), mode, key: mode === 'week' ? week : 0 }; }
export const keyOf = (q: { mode: Mode; key: number }): string => (q.mode === 'week' ? 'w' + q.key : 'own');

export interface End { before: number; after: number; store: number; sold: number; fuel: number; loan: number }
/** The first snow: hives counted, the year closed. The loan is paid on the page that follows. */
export function closeYear(s: Saved): End {
  const y = s.y!, w = winter(y); s.money = Math.round(y.money); s.boxes = w.after; s.s = 0.5; for (const f of y.jars) if (!s.jars.includes(f)) s.jars.push(f); s.bands['y' + s.year] = y.seen; const keys = Object.keys(s.bands); if (keys.length > 6) delete s.bands[keys[0]]; s.runs++; s.winter = true; s.end = { ...w, sold: Math.round(y.earned), fuel: y.fuel, loan: loanOf(s) }; return s.end;
}
/** Pays if there is enough; tells whether it did. The next year is made ready either way. */
export function settle(s: Saved): boolean { const loan = loanOf(s), ok = loan > 0 && s.money >= loan; if (ok) { s.money -= loan; s.stage++; } s.year++; s.y = null; return ok; }
export const nearLand = (i: number): number => LANDS[i];
/** The field the truck stands at in the first days of the year. */
export const startOf = (w: World): Field => placesOf(w).reduce((a, b) => (b.km < a.km ? b : a)).id;
