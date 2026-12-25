// What is kept between visits, and the days: the same few functions count a day that is watched and a day nobody saw.
import type { Ctx } from '../../../engine/api/core';
import { CROP, DAYS, field, PRICE, pass, rake, spring, weather, YEAR, type Crop, type Day, type Field, type Told } from './rules';

/** What a season or a year brought. */
export interface Stat { kg: number; first: number; money: number; bitter: number; grey: number; lost: number; thin: number[]; full: number[]; /** Days with rain. */ rains: number }
const stat = (): Stat => ({ kg: 0, first: 0, money: 0, bitter: 0, grey: 0, lost: 0, thin: [0, 0, 0, 0, 0, 0], full: [0, 0, 0, 0, 0, 0], rains: 0 });
export interface Sale { kg: number[]; paid: number; line: string }
export type Page = 'cart' | 'season' | 'year' | 'end';
export interface Kept {
  f: Field; day: number; /** The sun has done its work today. */ noon: boolean; cover: boolean; /** Salt waiting for the merchant, by grade. */ basket: number[]; money: number;
  short: number; long: boolean; store: boolean; tofu: boolean; lamp: boolean; granny: boolean; kg: number;
  season: Stat; year: Stat; last: Stat; years: { kg: number; first: number; money: number }[]; white: number; sale: Sale; sales: number; /** Why the salt in the basket is not white: grey, bitter. */ why: number[]; todo: Page[]; shown: string[]; ended: boolean; when: number; dumps: number;
}
/** One begins with a little salt of the last keeper, grey as it is. */
const fresh = (): Kept => { const f = field(); f.salt = 0.62; f.grey = 0.36; f.bitter = 0.3; f.pans[6].w = 5; return { f: f, day: 0, noon: false, cover: false, basket: [0, 0, 0], money: 0, short: 0, long: false, store: false, tofu: false, lamp: false, granny: false, kg: 0, season: stat(), year: stat(), last: stat(), years: [], white: 0, sale: { kg: [0, 0, 0], paid: 0, line: 'mixed' }, sales: 0, why: [0, 0], todo: [], shown: [], ended: false, when: 0, dumps: 0 }; };
export const started = (ctx: Ctx): boolean => !!ctx.save.get<Partial<Kept> | null>('all', null);
export const kept = (ctx: Ctx): Kept => ({ ...fresh(), ...(ctx.save.get<Partial<Kept> | null>('all', null) ?? {}) });
export const keep = (ctx: Ctx, k: Kept): void => { k.when = Date.now(); ctx.save.set('all', k); };
export const wipe = (ctx: Ctx): void => ctx.save.set('all', fresh());

export const yearOf = (k: Kept): number => Math.floor(k.day / YEAR);
export const seasonOf = (k: Kept): number => Math.floor((k.day % YEAR) / DAYS);
/** Every fifth year is wet. */
export const wet = (year: number): boolean => year % 5 === 4;
/** The number of the first year: its six years have no season without salt when the pans are kept well. */
const FIRST = 1874;
const years = new Map<number, Day[]>();
export function dayOf(k: Kept): Day { const y = yearOf(k); let l = years.get(y); if (!l) { l = weather(y + FIRST, wet(y)); years.set(y, l); } return l[k.day % YEAR]; }

/** The sun, the rain and the gates of today. */
export function noon(k: Kept): Told {
  const told = pass(k.f, dayOf(k), seasonOf(k), k.cover); k.noon = true;
  for (const s of [k.season, k.year]) { s.lost += told.lost; if (dayOf(k).rain) s.rains++; for (let i = 0; i < 6; i++) { if (told.thin[i]) s.thin[i]++; if (told.full[i]) s.full[i]++; } } return told;
}
export function gather(k: Kept): Crop | null {
  const bitter = k.f.bitter > 1.6, grey = k.f.grey > 0.15, c = rake(k.f); if (!c) return null; if (c.grade) k.why[grey ? 0 : 1] += c.kg; k.basket[c.grade] += c.kg; k.kg += c.kg;
  for (const s of [k.season, k.year]) { s.kg += c.kg; if (!c.grade) s.first += c.kg; else if (bitter && !grey) s.bitter += c.kg; else s.grey += c.kg; } return c;
}
function sell(k: Kept): void {
  const [a, b, c] = k.basket, all = a + b + c, paid = Math.round(a * PRICE[0] + b * PRICE[1] + c * PRICE[2]);
  k.sale = { kg: [a, b, c], paid: paid, line: all < 0.02 ? 'none' : a > all * 0.9 ? 'good' : a < all * 0.5 && k.why[0] >= k.why[1] ? 'grey' : a < all * 0.5 ? 'bitter' : all < 0.4 ? 'little' : 'mixed' };
  k.basket = [0, 0, 0]; k.why = [0, 0]; k.money += paid; k.season.money += paid; k.year.money += paid; k.sales++;
}
/** Night: the date goes on. `quiet`: nobody is there, the basket waits. */
export function night(k: Kept, quiet = false): void {
  const y = yearOf(k); k.day++; k.noon = false; k.cover = false; if (k.day % 7 === 0 && !quiet) { if (k.day % YEAR === 0) gather(k); sell(k); k.todo.push('cart'); }
  if (k.day % DAYS === 0) { k.last = k.season; k.season = stat(); if (!quiet) k.todo.push('season'); }
  if (k.day % YEAR === 0) { const s = k.year; k.years.push({ kg: s.kg, first: s.kg ? s.first / s.kg : 0, money: s.money }); if (s.kg && s.first / s.kg >= 0.9) k.white++; k.year = stat(); spring(k.f); k.todo.push('year'); if (y === 5 && !k.ended) k.todo.push('end'); }
}
/** Hours away become days, at most a season and never over the end of a year. Granny minds the roof and the rake; nobody lets the bitter water go. */
export function away(k: Kept, now: number): { days: number; kg: number } | null {
  if (!k.when || k.day < 7 || k.todo.length) return null; const days = Math.min(DAYS, Math.floor((now - k.when) / 3600000), YEAR - 1 - (k.day % YEAR)); if (days < 1) return null;
  let kg = 0; const crop = (): void => { if (k.f.salt >= CROP) kg += gather(k)!.kg; };
  for (let i = 0; i < days; i++) { if (!k.noon) { k.cover = k.cover || dayOf(k).says; noon(k); } crop(); night(k, true); } return { days: days, kg: kg };
}
export const roofs = (k: Kept): number => (k.long ? 7 : 1 + k.short);
