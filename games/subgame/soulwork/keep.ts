// The journey as it is kept: what a browser that keeps nothing would lose is held here, and a save with a hole or a wrong thing in it is mended.
import type { Ctx } from '../../../engine/api/core';
import { freshGear } from './gear/gear';
import type { Deeds } from './types';
import { fresh } from './world';

/** What the browser did not take (no room, or it keeps nothing at all), until the page is closed. */
const held = new Map<string, string>(), wrapped = new WeakSet<object>();
/** Called where a scene begins, before anything is read. From then on everything that was written is read back, wherever it lies. */
export function holds(ctx: Ctx): void {
  const s = ctx.save as { get<T>(key: string, fallback: T): T; set(key: string, value: unknown): void }; if (wrapped.has(s)) return; wrapped.add(s); const get = s.get.bind(s), set = s.set.bind(s);
  s.get = <T>(key: string, fallback: T): T => (held.has(key) ? (JSON.parse(held.get(key)!) as T) : get(key, fallback));
  s.set = (key, value) => { set(key, value); const text = JSON.stringify(value); if (JSON.stringify(get<unknown>(key, null)) === text) held.delete(key); else held.set(key, text); };
}
/** The journey is gone once this page is closed. */
export const unkept = (): boolean => held.has('deeds');

type Bag = Record<string, unknown>;
const plain = (v: unknown): v is Bag => !!v && typeof v === 'object' && !Array.isArray(v), num = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v), word = (v: unknown): v is string => typeof v === 'string';
const spot = (v: unknown, n: number): boolean => Array.isArray(v) && v.length === n && v.every(num), words = (v: unknown): string[] => (Array.isArray(v) ? v.filter(word) : []);
/** Only what is of this kind. */
const only = <T>(v: unknown, is: (q: unknown) => q is T): Record<string, T> => Object.fromEntries(Object.entries(plain(v) ? v : {}).filter((q): q is [string, T] => is(q[1])));
const some = (v: unknown): v is number => num(v) && v >= 0;
/** Things that lay somewhere else before, under another name: whoever took one there does not find it a second time. */
const MOVED: Record<string, string> = { 'chain-quilt': 'low-quilt' };
/** What was kept, whole again: whatever is missing or cannot be is as in a new journey, all the rest stays. Null: there is no journey in it. Needs the numbers of the gear. */
export function mended(old: unknown): Deeds | null {
  if (!plain(old) || !Object.keys(old).length) return null; const d = { ...fresh(''), ...old } as Deeds & Bag, first = freshGear(), as = <T>(v: unknown, is: (q: unknown) => q is T, or: T): T => (is(v) ? v : or);
  d.rest = as(d.rest, word, ''); d.area = as(d.area, word, ''); d.restArea = as(d.restArea, word, ''); d.lit = words(d.lit); d.done = words(d.done); for (const [was, now] of Object.entries(MOVED)) if (d.done.includes(was) && !d.done.includes(now)) d.done.push(now);
  if (!spot(d.at, 4)) d.at = null; const drop: unknown = d.drop; if (!plain(drop) || !some(drop.weight) || !spot(drop.at, 3)) d.drop = null;
  d.hp = as(d.hp, some, 0); d.drinks = as(d.drinks, num, -1); d.weight = as(d.weight, some, 0); d.deaths = as(d.deaths, some, 0); d.time = as(d.time, some, 0); if (!some(d.gulps)) delete d.gulps;
  d.stats = { ...first.stats, ...only(d.stats, some) }; d.bag = plain(old.bag) ? only(d.bag, some) : first.bag; d.up = only(d.up, some); d.people = only(d.people, word); d.worn = plain(old.worn) ? only(d.worn, word) : first.worn;
  if (d.cuts !== undefined) d.cuts = only(d.cuts, (q): q is 'lead' | 'hollow' => q === 'lead' || q === 'hollow'); if (d.down !== undefined) d.down = words(d.down);
  const f: unknown = d.flask; if (f !== null && !(plain(f) && some(f.more) && some(f.better))) delete d.flask; return d;
}
