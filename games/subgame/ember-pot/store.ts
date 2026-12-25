// What is kept between visits, and how a journey goes on from moment to moment.
import type { Ctx } from '../../../engine/api/core';
import { BAG, burn, fits, FUEL, FULL, HOUSES, ice, MOSS, pack, START, STRETCHES, TWIG, warm, weight, WET, windows, type Gear, type Mile } from './rules';

/** A journey that has begun. `pos` counts miles; `dry` tells how many miles a wet twig has lain over the open pot. */
export interface Walk {
  st: number; way: number; pos: number; fire: number; heat: number; lid: number; bag: { f: number; dry: number }[];
  /** Miles whose find was taken; miles whose sight was seen. */
  taken: number[]; seen: number[]; /** The lamp man walks along for the first miles. */ with: boolean;
  /** 'road', then 'village' with the houses lit this evening in their order. */
  at: 'road' | 'village'; order: number[]; /** For the hint of the lamp man: miles walked with the lid open, the hottest and what was left. */ open: number; wetrain: number;
}
export interface Kept {
  /** How many stretches are done, 0 to 12. */
  far: number; lit: boolean[][]; spent: number; lining: number; cloth: number; glazes: number[]; cords: number[]; glaze: number; cord: number;
  moss: boolean; fails: number[]; numbers: boolean; walk: Walk | null; home: boolean; shown: string[];
}
const fresh = (): Kept => ({ far: 0, lit: STRETCHES.map(() => Array<boolean>(HOUSES).fill(false)), spent: 0, lining: 0, cloth: 0, glazes: [0], cords: [0], glaze: 0, cord: 0, moss: false, fails: STRETCHES.map(() => 0), numbers: false, walk: null, home: false, shown: [] });
export const started = (ctx: Ctx): boolean => !!ctx.save.get<Partial<Kept> | null>('all', null);
export const kept = (ctx: Ctx): Kept => ({ ...fresh(), ...(ctx.save.get<Partial<Kept> | null>('all', null) ?? {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('all', k);

export const LINING = 4, CLOTH = 3, PRICE = 4, PRETTY = 3;
export const gear = (k: Kept): Gear => ({ lining: k.lining, cloth: k.cloth });
export const litIn = (k: Kept, st: number): number => k.lit[st].filter(Boolean).length;
export const litAll = (k: Kept): number => k.lit.reduce((a, l) => a + l.filter(Boolean).length, 0);
export const gifts = (k: Kept): number => litAll(k) - k.spent;

export function begin(k: Kept, st: number, way: number): Walk {
  const third = k.fails[st] >= 2, bag = pack(k.moss).map((f) => ({ f: f, dry: 0 })); if (third && fits(bag.map((b) => b.f), TWIG)) bag.push({ f: TWIG, dry: 0 });
  k.walk = { st: st, way: way, pos: 0, fire: START, heat: 100, lid: 0, bag: bag, taken: [], seen: [], with: third, at: 'road', order: [], open: 0, wetrain: 0 }; return k.walk;
}
export const roadOf = (w: Walk): Mile[] => STRETCHES[w.st].roads[w.way];
/** The mile as it is now: with company the first three have no wind. */
export const mileAt = (w: Walk, i: number): Mile => { const m = roadOf(w)[Math.min(i, roadOf(w).length - 1)]; return w.with && i < 3 ? { ...m, wind: false } : m; };

/** Walks a piece of a mile (it never crosses a cairn). Returns what ended the journey or happened. */
export function step(k: Kept, w: Walk, d: number): 'out' | 'froze' | 'dry' | null {
  const i = Math.floor(w.pos + 1e-9), m = mileAt(w, i), g = gear(k); w.fire = Math.max(0, w.fire - burn(m, w.lid, g) * d); w.heat = Math.max(0, Math.min(100, w.heat + warm(m, w.lid, g) * d)); w.pos += d;
  if (w.lid > 0) w.open += d; if (w.lid > 0 && m.rain) w.wetrain += d; let got: 'dry' | null = null;
  if (w.lid > 0) for (const b of w.bag) if (b.f === WET) { b.dry += d; if (b.dry >= 2.97) { b.f = TWIG; b.dry = 0; got = 'dry'; } }
  return w.fire <= 0 ? 'out' : w.heat <= 0 ? 'froze' : got;
}
/** Standing still costs nothing, except on the ice of the lake. */
export function still(w: Walk, dt: number): 'froze' | null { if (!ice(w.st, w.way, Math.floor(w.pos) + 1)) return null; w.heat = Math.max(0, w.heat - dt * 1.4); return w.heat <= 0 ? 'froze' : null; }
export const onIce = (w: Walk): boolean => ice(w.st, w.way, Math.floor(w.pos) + 1);

export const count = (w: Walk, f: number): number => w.bag.filter((b) => b.f === f).length;
export function feed(w: Walk, f: number): 'none' | 'full' | 'ok' { const i = w.bag.findIndex((b) => b.f === f); if (i < 0) return 'none'; if (w.fire + FUEL[f].fire > FULL) return 'full'; w.fire += FUEL[f].fire; w.bag.splice(i, 1); return 'ok'; }
export function take(w: Walk, mile: number): boolean { const f = roadOf(w)[mile].find; if (f < 0 || !fits(w.bag.map((b) => b.f), f)) return false; w.bag.push({ f: f, dry: 0 }); w.taken.push(mile); return true; }
export const load = (w: Walk): number => weight(w.bag.map((b) => b.f));
export { BAG };

/** Arriving with too little for a village not reached before does not count. */
export const enough = (k: Kept, w: Walk): boolean => w.st < k.far || windows(w.fire) >= STRETCHES[w.st].need;
/** The evening is over: the stretch counts, the pot is filled in the morning. */
export function morning(k: Kept, w: Walk): void { k.far = Math.max(k.far, w.st + 1); k.fails[w.st] = 0; k.moss = w.way === 0 && STRETCHES[w.st].roads.length > 1; k.walk = null; void MOSS; }

/** What the lamp man says after a second try: the most useful thing about the way that failed. */
export function advice(w: Walk): { key: 'warm' | 'wind' | 'rain' | 'fuel' | 'other'; mile: number } {
  const r = roadOf(w), wind = r.findIndex((m) => m.wind), rain = r.findIndex((m) => m.rain); if (w.wetrain > 0.6) return { key: 'rain', mile: rain + 1 }; if (w.bag.length > 1) return { key: 'fuel', mile: 0 }; if (w.heat <= 0 && wind >= 0) return { key: 'wind', mile: wind + 1 }; if (w.open > r.length * 0.55) return { key: 'warm', mile: 0 }; return wind >= 0 ? { key: 'wind', mile: wind + 1 } : { key: 'other', mile: 0 };
}
