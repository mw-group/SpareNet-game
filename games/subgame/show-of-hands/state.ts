// What is kept between two voyages. A voyage is written down every morning.
import type { Ctx } from '../../../engine/api/core';
import { HATPRICE, newTrip, purse, ROUTES, type Hat, type Trip } from './rules';

export interface Saved { coins: number; /** Routes finished. */ done: number; /** Tries lost in a row, by route. */ loss: number[]; flags: number[]; own: Hat[]; hat: Hat | null; cloths: number; trip: Trip | null; last: [number, number]; at: number; /** Voyages shared, talks heard, by man. */ met: Record<number, number>; heard: Record<number, number>; seen: string[]; ended: boolean }
const NEW: Saved = { coins: 0, done: 0, loss: [], flags: [], own: [], hat: null, cloths: 0, trip: null, last: [0, 0], at: 0, met: {}, heard: {}, seen: [], ended: false };
const copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
export const load = (ctx: Ctx): Saved => ({ ...copy(NEW), ...copy(ctx.save.get<Partial<Saved>>('ship', {})) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('ship', s);
export const fresh = (): Saved => copy(NEW);
/** Open: the next one, and the one after it when the next was lost twice. */
export const openTo = (s: Saved): number => Math.min(ROUTES.length - 1, s.done + ((s.loss[s.done] ?? 0) >= 2 ? 1 : 0));
export function begin(s: Saved, n: number, seed: number, friend = false): void { s.at = n; s.last = [n, seed]; s.trip = newTrip(n, seed, s.hat, friend ? 0 : Math.min(3, s.loss[n] ?? 0)); }
export interface Prize { coins: number; first: boolean; whole: boolean; flag: boolean }
export function finish(s: Saved): Prize {
  const t = s.trip!, coins = purse(t), won = t.state === 'land', first = won && t.n >= s.done, whole = won && !t.gone.length && t.loss === 0, flag = whole && !s.flags.includes(t.n); s.coins += coins; for (const c of t.seats) if (c >= 0) s.met[c] = (s.met[c] ?? 0) + 1; for (const c of t.gone) s.met[c] = (s.met[c] ?? 0) + 1;
  if (won) { if (first) s.done = t.n + 1; s.loss[t.n] = 0; if (flag) s.flags.push(t.n); } else s.loss[t.n] = Math.min(3, (s.loss[t.n] ?? 0) + 1); s.trip = null; return { coins, first, whole, flag };
}
/** A talk at night every three voyages together. */
export const talks = (s: Saved, c: number): number => Math.min(3, Math.floor((s.met[c] ?? 0) / 3));
export const CLOTH = 6;
export function buy(s: Saved, what: Hat | 'cloth'): boolean { const p = what === 'cloth' ? CLOTH : HATPRICE[what]; if (s.coins < p || (what === 'cloth' ? s.cloths >= 4 : s.own.includes(what))) return false; s.coins -= p; if (what === 'cloth') s.cloths++; else { s.own.push(what); s.hat = what; } return true; }
