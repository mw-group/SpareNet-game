// The Tailor Above the Clouds, what a guest is made of and how a wish is read. The guests themselves are in content/.
import type { Place } from './figure';
import { dye, garment, main, PATTERNS, seen, worn, type Choice, type Look, type T } from './wardrobe';

/** What can be asked of one piece. */
type Fact = 'id' | 'stuff' | 'pattern' | 'trim' | 'dye' | 'second' | 'family' | 'dark' | 'bright' | 'motif' | 'long' | 'trousers' | 'pockets' | 'brim' | 'collar' | 'high';
type Facts = Partial<Record<Fact, readonly (string | number | boolean)[]>>;
/** The pieces that are looked at: the big ones, all, what covers the legs, or one place. */
type Pieces = 'main' | 'worn' | 'lower' | Place;
/**
 * One thing that must be so. A piece fits when each fact in `is` is one of those named and none in `not` is. At least one
 * piece must fit, or as many as `how` says; with `kinds` those that fit must show so many different values of a fact.
 */
export type Rule =
  | { of: Pieces; how?: 'all' | 'none' | 'one'; is?: Facts; not?: Facts }
  | { of: Pieces; is?: Facts; not?: Facts; kinds: Fact; least: number }
  /** So many of these dyes are to be seen, as ground or in a pattern. */
  | { dyes: readonly string[]; least: number }
  | { or: readonly Rule[] };

export interface Wish {
  /** The guest's words, on the slip of paper. */
  note: T;
  /** Said plainly when asked. */
  hint: T;
  /** Said the moment it comes true. */
  glad: T;
  /** All of these must be so. */
  test: readonly Rule[];
}
/** What the shop knows of a guest before they come. */
export interface Caller { id: string; name: T; at: string; place: T; gift: readonly string[] }
export interface Guest extends Caller {
  own: Look;
  talk: readonly T[];
  wishes: readonly [Wish, Wish, Wish];
  /** Said at the place, with one, two or three wishes met. */
  there: readonly [T, T, T];
  /** The card that comes back with the parcel. */
  card: T;
}

function fact(v: Choice, f: Fact): string | number | boolean {
  if (f === 'id' || f === 'stuff' || f === 'pattern' || f === 'trim') return v[f];
  if (f === 'dye') return v.a;
  if (f === 'second') return v.b;
  if (f === 'family') return dye(v.a).of;
  if (f === 'dark' || f === 'bright') return !!dye(v.a)[f];
  if (f === 'motif') return !!PATTERNS.find((p) => p.id === v.pattern)?.tile;
  return f === 'long' ? garment(v.id).long : !!garment(v.id)[f];
}
const fits = (v: Choice, is: Facts = {}, not: Facts = {}): boolean =>
  (Object.keys(is) as Fact[]).every((f) => is[f]!.includes(fact(v, f))) && !(Object.keys(not) as Fact[]).some((f) => not[f]!.includes(fact(v, f)));
function pieces(l: Look, of: Pieces): Choice[] {
  if (of === 'main') return main(l);
  if (of === 'worn') return worn(l);
  const one = of === 'lower' ? l.dress ?? l.bottom : l[of];
  return one ? [one] : [];
}
function holds(l: Look, r: Rule): boolean {
  if ('or' in r) return r.or.some((q) => holds(l, q));
  if ('dyes' in r) return new Set(main(l).flatMap((v) => (v.pattern === 'plain' ? [v.a] : [v.a, v.b])).filter((v) => r.dyes.includes(v))).size >= r.least;
  const all = pieces(l, r.of), good = all.filter((v) => fits(v, r.is, r.not));
  if ('kinds' in r) return new Set(good.map((v) => fact(v, r.kinds))).size >= r.least;
  return r.how === 'all' ? good.length === all.length : r.how === 'none' ? !good.length : r.how === 'one' ? good.length === 1 : good.length > 0;
}

/** How many wishes an outfit meets; an outfit must be complete first. */
export const complete = (l: Look): boolean => !!(l.dress || (l.top && l.bottom)) && !!l.shoes;
export function met(g: Guest, l: Look): boolean[] {
  const s = seen(l);
  return g.wishes.map((w) => complete(l) && w.test.every((r) => holds(s, r)));
}
