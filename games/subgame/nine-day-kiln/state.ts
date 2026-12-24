// What is kept between visits, and the few steps that change it: seal, open, sell, buy.
import type { Ctx } from '../../../engine/api/core';
import { cost, fire, kilnOf, longOf, orderFor, sell, THEMES, TONE, type Baked, type Fire, type Glaze, type Kiln, type Load, type Order, type Pot, type Sale } from './rules';

export interface Note { n: number; days: Fire[]; load: Load; place: number }
export interface Slot { days: Fire[]; load: Load }
export interface Saved {
  own: string[]; coins: number; n: number; days: (Fire | null)[]; load: Load;
  burn: { start: number; end: number; days: Fire[]; load: Load; kiln: Kiln } | null;
  /** The opened kiln, and how many of its rows are free of bricks. */
  out: { baked: Baked[]; days: Fire[]; kiln: Kiln; cleared: number } | null;
  last: Record<string, number>; seen: string[]; dex: string[]; notes: Record<string, Note>; heat: Record<number, number>;
  orders: Order[]; oid: number; swapped: boolean; slots: (Slot | null)[]; shown: Record<string, Baked[]>;
  gifts: string[]; seal: number; trial: { start: number; end: number; tone: string; glaze: Glaze; place: number; hint: Baked['hint']; air: Baked['air'] } | null; told: string[];
}
/** The first kiln is only two rows deep: six days burn by themselves, three are left, three pots stand in it already. */
const NEW: Saved = {
  own: [], coins: 45, n: 0, days: ['rest', 'rest', 'hard', 'hard', 'hard', 'hard', null, null, null], load: { 0: { shape: 'cup', glaze: 'bare' }, 1: { shape: 'bowl', glaze: 'bare' }, 3: { shape: 'bowl', glaze: 'bare' } },
  burn: null, out: null, last: {}, seen: [], dex: [], notes: {}, heat: {}, orders: [], oid: 0, swapped: false, slots: [null, null, null, null, null], shown: {}, gifts: [], seal: 6, trial: null, told: [],
};
export function load(ctx: Ctx): Saved {
  const s: Saved = { ...JSON.parse(JSON.stringify(NEW)) as Saved, ...ctx.save.get<Partial<Saved>>('kiln', {}) };
  fill(s); const now = Date.now();
  // A clock that was set back must not lock the kiln: the fire simply begins again now.
  for (const b of [s.burn, s.trial]) if (b && now < b.start - 1000) { const long = b.end - b.start; b.start = now; b.end = now + long; }
  return s;
}
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('kiln', s);
export function fill(s: Saved): void { while (s.orders.length < (s.n < 5 ? 2 : 3)) s.orders.push(orderFor(++s.oid, s.own, s.n)); }
export const giftDue = (s: Saved): boolean => s.gifts.length < 6 && s.n >= 20 + s.gifts.length * 6;
export const kilnNow = (s: Saved): Kiln => (s.n ? kilnOf(s.own) : { cols: 2, rows: 2, brick: false });
/** One thing after the other: pine alone, then hard wood and rest, then less air. */
export const firesNow = (s: Saved): Fire[] => (s.n < 1 ? ['pine'] : s.n < 2 ? ['pine', 'hard', 'rest'] : ['pine', 'hard', 'shut', 'rest']);
export const hasGift = (l: Load): boolean => Object.values(l).some((p) => p.shape === 'gift');
export const priceNow = (s: Saved): number => cost(s.days.filter((d): d is Fire => !!d), s.load);
export function sealUp(s: Saved): void {
  const days = s.days as Fire[], now = Date.now(); s.coins = Math.max(0, s.coins - priceNow(s));
  s.burn = { start: now, end: now + longOf(s.n, s.own) * 1000, days: [...days], load: JSON.parse(JSON.stringify(s.load)) as Load, kiln: kilnNow(s) };
}
export function takeOut(s: Saved): void {
  const b = s.burn!; s.out = { baked: fire(b.kiln, b.days, b.load), days: b.days, kiln: b.kiln, cleared: 0 }; s.burn = null; s.n++;
  for (const x of s.out.baked) s.heat[x.place] = x.air.heat;
}
/** Sells the opened kiln, writes the book, hangs a firing into the show if it answers a theme. */
export function settle(s: Saved): { sale: Sale; themes: string[]; gift: string | null } {
  const o = s.out!, r = sell(o.baked, s.orders, s.own, s.last, s.seen), load: Load = {};
  for (const b of o.baked) { load[b.place] = { shape: b.shape, glaze: b.glaze } as Pot; const key = b.shape + '_' + b.tone; if (TONE[b.tone] && b.shape !== 'gift' && !s.dex.includes(key)) s.dex.push(key); }
  for (const t of r.fresh) { s.seen.push(t); s.notes[t] = { n: s.n, days: o.days, load, place: o.baked.find((b) => b.tone === t)!.place }; }
  const themes = s.own.includes('rebuild') ? THEMES.filter((t) => !s.shown[t.id] && t.ok(o.baked, o.days, o.kiln)).map((t) => t.id) : [];
  for (const t of themes) s.shown[t] = o.baked;
  const gift = r.kept[0]?.tone ?? null; if (gift) { s.gifts.push(gift); for (const p in s.load) if (s.load[p].shape === 'gift') delete s.load[p]; }
  s.coins += r.total; s.last = r.counts; s.orders = r.orders; s.swapped = false; s.out = null; fill(s);
  return { sale: r, themes, gift };
}
