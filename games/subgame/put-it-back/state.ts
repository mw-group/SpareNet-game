// What is kept between two visits: which houses have their things back, stamps, good sleep (the coin of the game), handiwork.

import type { Ctx } from '../../../engine/api/core';
import { HOUSES, NIGHTS, pay, SKILLS } from './rules';

export interface Saved { v: 1; best: Record<number, number>; stamps: Record<number, boolean[]>; coins: number; skills: string[]; told: string[]; tries: number; nights: (number | null)[]; photos: number[]; ended: boolean; said: number }
/** What a finished house brought. */
export interface Won { coins: number; fresh: boolean[]; first: boolean; record: boolean }
let state: Saved | null = null;
export function load(ctx: Ctx): Saved { return (state ??= { v: 1, best: {}, stamps: {}, coins: 0, skills: [], told: [], tries: 0, nights: NIGHTS.map(() => null), photos: [], ended: false, said: 0, ...ctx.save.get<Partial<Saved>>('bag', {}) }); }
export function save(ctx: Ctx): void { if (state) ctx.save.set('bag', state); }
export const done = (s: Saved, id: number): boolean => s.best[id] !== undefined;
export const count = (s: Saved): number => Object.keys(s.best).length;
export const stamps = (s: Saved): number => Object.values(s.stamps).reduce((a, v) => a + v.filter(Boolean).length, 0);
/** The next two houses are open as well, so nobody is stuck at one door; the master's own house comes last. */
export const open = (s: Saved, id: number): boolean => { if (done(s, id)) return true; if (id === 30) return done(s, 29) && count(s) >= 27; const far = HOUSES.filter((h) => done(s, h.id)).length; return id <= far + (far < 5 ? 1 : 3); };
export const current = (s: Saved): number => HOUSES.find((h) => !done(s, h.id) && open(s, h.id))?.id ?? HOUSES.find((h) => (s.stamps[h.id] ?? []).filter(Boolean).length < 3)?.id ?? 30;
export function finish(ctx: Ctx, s: Saved, id: number, got: boolean[], left: number): Won {
  const first = !done(s, id), had = s.stamps[id] ?? [false, false, false], fresh = got.map((v, i) => v && !had[i]), coins = (first ? pay(id) : 3) + fresh.filter(Boolean).length * 3, record = !first && left > s.best[id];
  s.stamps[id] = had.map((v, i) => v || got[i]); s.best[id] = Math.max(s.best[id] ?? 0, Math.round(left * 10) / 10); s.coins += coins; save(ctx); return { coins: coins, fresh: fresh, first: first, record: record };
}
export function learn(ctx: Ctx, s: Saved, id: string): boolean { const cost = SKILLS.find((k) => k[0] === id)![1]; if (s.coins < cost || s.skills.includes(id)) return false; s.coins -= cost; s.skills.push(id); save(ctx); return true; }
export function bestNight(ctx: Ctx, s: Saved, n: number, t: number): boolean { const was = s.nights[n], better = was === null || t < was; if (better) s.nights[n] = Math.round(t * 10) / 10; s.coins += was === null ? 25 : 8; save(ctx); return better; }
/** True once for every word of advice. */
export function once(ctx: Ctx, s: Saved, key: string): boolean { if (s.told.includes(key)) return false; s.told.push(key); save(ctx); return true; }
/** The advice about weight is given only while the first ten houses are new. */
export const seenHint = (s: Saved, _key: string): boolean => !done(s, 10);
