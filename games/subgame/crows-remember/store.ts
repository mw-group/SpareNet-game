// What is kept, how a day is settled, and small helpers for scarecrows that all pages use.
import type { Actor, Ctx } from '../../../engine/api/core';
import { THINGBOX } from './art';
import type { Stage } from './kit';
import { BARE, BIRDS, chickOf, coins, CROW, dress, evening, FIRST, guests, look, MAGPIE, MANY, NEW, plots, SEASON, SHINE, THINGS, weather, WEEK, YEAR, type Field, type Six, type Wear, type World } from './rules';

export interface Photo { year: number; day: number; plot: number; wear: number[]; birds: number[] }
export interface Kept {
  w: World; own: number[]; coins: number; wear: Wear[]; gifts: number;
  /** Which present sits where on each scarecrow: number, x, y (down) in its own measure. */
  sewn: [number, number, number][][]; decor: number[];
  /** Pages seen of each bird, from very frightened to asleep. */
  book: boolean[][]; photos: Photo[];
  /** The crow was fed: a present comes in the morning. */
  fed: boolean; kids: number; lent: { i: number; until: number } | null; lentIn: number; gone: { i: number; until: number } | null;
  /** Days in a row a field was eaten bare. */
  bare: number[]; helped: boolean; baskets: number; told: string[]; stage: 'day' | 'market' | 'parade'; seen: number;
}
const fresh = (ctx: Ctx): Kept => ({ w: { seed: 1 + Math.floor(ctx.random.next() * 1e6), year: 1, day: 1, used: BIRDS.map(() => NEW.slice() as Six), tame: false }, own: FIRST.slice(), coins: 0, wear: [BARE.slice() as Wear, BARE.slice() as Wear, BARE.slice() as Wear], gifts: 0, sewn: [[], [], []], decor: [], book: BIRDS.map(() => [false, false, false, false, false]), photos: [], fed: false, kids: 0, lent: null, lentIn: -1, gone: null, bare: [0, 0, 0], helped: false, baskets: 0, told: [], stage: 'day', seen: 0 });
export const started = (ctx: Ctx): boolean => !!ctx.save.get<Partial<Kept> | null>('all', null);
export const kept = (ctx: Ctx): Kept => ({ ...fresh(ctx), ...(ctx.save.get<Partial<Kept> | null>('all', null) ?? {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('all', k);

export const today = (k: Kept): number => (k.w.year - 1) * YEAR + k.w.day;
export const season = (w: World): number => Math.floor((Math.min(w.day, YEAR) - 1) / SEASON);
export const sky = (w: World, ahead = 0): number => (w.day + ahead > YEAR ? weather(w.seed, w.year + 1, 1) : weather(w.seed, w.year, w.day + ahead));
export const fields = (k: Kept): number => plots(k.w.year, k.w.day);
/** All clothes in the drawer today, the lent one among them. */
export const drawer = (k: Kept): number[] => THINGS.map((_v, i) => i).filter((i) => k.own.includes(i) || (k.lent?.i === i && k.lent.until >= today(k)));
export const away = (k: Kept, i: number): boolean => k.gone?.i === i && k.gone.until >= today(k);
export const see = (k: Kept, p: number): Field => look(k.w, p, k.wear[p]);
export const pageOf = (fear: number): number => (fear >= 1.6 ? 0 : fear >= 0.9999 ? 1 : fear >= 0.7 ? 2 : fear >= 0.3 ? 3 : 4);
/** Takes off whatever is not there today: what the magpie has, what was only lent. */
export function tidy(k: Kept): void { const l = drawer(k), n = fields(k); k.wear = k.wear.map((w, p) => (p < n ? w.map((i) => (i >= 0 && (!l.includes(i) || away(k, i)) ? -1 : i)) : BARE.slice()) as Wear); }

/** Mother Leaf lends what helps most today; once in every season, for three days. */
const quarter = (k: Kept): number => (k.w.year - 1) * 4 + season(k.w);
export const canLend = (k: Kept): boolean => k.lentIn !== quarter(k) && k.own.length < MANY;
export function lend(k: Kept): number {
  const own = drawer(k).filter((i) => !away(k, i)); let best = -1, top = -1;
  for (let i = 0; i < MANY; i++) { if (own.includes(i)) continue; const l = dress(k.w, [...own, i], false), v = l.reduce((a, x, p) => a + look(k.w, p, x).baskets, 0) - THINGS[i].price * 0.01; if (v > top) { top = v; best = i; } }
  if (best >= 0) { k.lent = { i: best, until: today(k) + 2 }; k.lentIn = quarter(k); } return best;
}

export interface Day { fields: Field[]; wear: Wear[]; day: number; year: number; coins: number; baskets: number; /** Which pages of the notebook are new. */ pages: boolean[][]; stolen: number }
/** The whole day at once; what is seen on the screen afterwards only tells it. */
export function settle(k: Kept): Day {
  const n = fields(k), list = Array.from({ length: n }, (_v, p) => see(k, p)), wear = k.wear.map((w) => w.slice() as Wear), out: Day = { fields: list, wear: wear, day: k.w.day, year: k.w.year, coins: 0, baskets: 0, pages: [], stolen: -1 };
  list.forEach((f, p) => {
    out.baskets += f.baskets; out.pages.push(f.birds.map((b, q) => { const g = pageOf(f.fear[q]), first = !k.book[b][g]; k.book[b][g] = true; return first; }));
    k.bare[p] = f.baskets <= 2 ? k.bare[p] + 1 : 0; if (k.bare[p] >= 2) k.helped = true;
    const full = f.birds.filter((b, q) => BIRDS[b].eats > 0 && !f.gone[q]); if (f.baskets <= 4 && full.length) k.photos = [{ year: k.w.year, day: k.w.day, plot: p, wear: wear[p], birds: full }, ...k.photos].slice(0, 12);
    if (full.includes(MAGPIE) && out.stolen < 0) out.stolen = wear[p].find((i) => i >= 0 && THINGS[i].is[SHINE] >= 2 && k.own.includes(i)) ?? -1;
  });
  out.coins = coins(out.baskets); k.coins += out.coins; k.baskets += out.baskets; evening(k.w, k.wear.slice(0, n));
  k.w.day++; if (out.stolen >= 0) k.gone = { i: out.stolen, until: today(k) }; k.stage = k.w.day > YEAR ? 'parade' : (k.w.day - 1) % WEEK === 0 ? 'market' : 'day'; return out;
}
export function newYear(k: Kept): void { k.w.day = 1; k.w.year++; k.baskets = 0; k.stage = 'day'; }
/** Which child of the crow comes today; -1 none. */
export const child = (k: Kept, p: number): number => (k.w.year > 1 && guests(k.w.seed, k.w.year, k.w.day)[p].includes(CROW) ? chickOf(k.w.seed, k.w.year, k.w.day, p) : -1);

const ORDER = [1, 3, 2, 0];
/** A scarecrow with everything on. x, y is its middle. */
export function straw(s: Stage, who: number, wear: number[], sewn: [number, number, number][], x: number, y: number, size: number, layer: number): Actor[] {
  const out = [s.pic('man' + who, x, y, layer, size)]; ORDER.forEach((slot, n) => { const i = wear[slot]; if (i >= 0) { const [a, b] = THINGBOX[i]; out.push(s.pic('t' + i, x + a * size, y - b * size, layer + 0.1 + n * 0.1, size)); } });
  for (const [g, a, b] of sewn) out.push(s.pic('g' + g, x + a * size, y - b * size, layer + 0.55, size * 0.62)); return out;
}
/** Which thing of the outfit lies under a point given in the scarecrow's own measure, y down. */
export function under(wear: number[], x: number, y: number): number { for (const slot of [0, 2, 3, 1]) { const i = wear[slot]; if (i < 0) continue; const [a, b, w, h] = THINGBOX[i]; if (Math.abs(x - a) < w / 2 - 6 && Math.abs(y - b) < h / 2 - 6) return i; } return -1; }
