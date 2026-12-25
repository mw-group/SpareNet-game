// The garden without any picture: 29 places, the ways between them for four sizes, what cools, what warms, what can be changed, where 24 lost things lie.
// One set of rules for all sizes; no place is an exception. check-garden.mjs walks through every state there is.

export const BIG = 0, PALM = 1, NODE = 2, GRAIN = 3;
export type Size = 0 | 1 | 2 | 3;
export const PLACES = ['porch', 'bed', 'stone', 'foot', 'gap', 'green', 'shelf', 'beam', 'pool', 'leaf', 'lotus', 'lantern', 'top', 'pear', 'hollow', 'cat', 'eaves', 'attic', 'clock', 'spring', 'crack', 'hearth', 'key', 'shed', 'hive', 'comb', 'ants', 'store', 'pipe'] as const;
export type Place = (typeof PLACES)[number];
export const P = Object.fromEntries(PLACES.map((n, i) => [n, i])) as Record<Place, number>;

/** What can be changed in the garden, once and for good. */
export const LATCH = 0, LEAF = 1, PLANK = 2, LADDER = 3, DOOR = 4, DRAIN = 5;
export interface Deed { at: number; size: Size; needs: number }
const deed = (at: Place, size: Size, needs = -1): Deed => ({ at: P[at], size: size, needs: needs });
export const DEEDS: Deed[] = [deed('green', PALM), deed('green', PALM), deed('bed', BIG), deed('attic', BIG), deed('key', GRAIN), deed('pool', BIG, DOOR)];

/** Why somebody of the wrong size cannot go: the same few laws everywhere. */
export type Why = 'narrow' | 'sink' | 'heavy' | 'reach' | 'dew' | 'slip' | 'far';
/** A way: seconds for each size (0: cannot), whether it is a jump, what must be done before, why not for each size that cannot. */
export interface Way { from: number; to: number; secs: [number, number, number, number]; jump: boolean; needs: number; /** The palm-sized one needs the leaf to jump. */ leaf: boolean; water: boolean; why: (Why | '')[] }
const WAYS0: Way[] = [];
const way = (a: Place, b: Place, secs: [number, number, number, number], why: string, o: { jump?: boolean; needs?: number; leaf?: boolean; water?: boolean; once?: boolean } = {}): void => { const w = why.split(' ').map((x) => (x === '-' ? '' : x)) as (Why | '')[], make = (from: Place, to: Place): Way => ({ from: P[from], to: P[to], secs: secs, jump: !!o.jump, needs: o.needs ?? -1, leaf: !!o.leaf, water: !!o.water, why: w }); WAYS0.push(make(a, b)); if (!o.jump) WAYS0.push(make(b, a)); };
way('porch', 'bed', [4, 15, 80, 0], '- - - dew'); way('porch', 'stone', [3, 8, 40, 45], '- - - -'); way('bed', 'stone', [3, 10, 50, 0], '- - - dew'); way('bed', 'pool', [4, 15, 70, 0], '- - - dew'); way('bed', 'foot', [4, 15, 80, 0], '- - - dew');
way('foot', 'gap', [0, 6, 30, 0], 'narrow - - dew'); way('gap', 'green', [0, 6, 30, 0], 'narrow - - dew'); way('bed', 'green', [4, 12, 60, 0], '- - - dew', { needs: LATCH }); way('green', 'shelf', [0, 20, 70, 0], 'heavy - - far'); way('shelf', 'green', [0, 4, 3, 4], 'reach - - -', { jump: true, leaf: true }); way('shelf', 'beam', [0, 0, 30, 40], 'heavy heavy - -'); way('beam', 'green', [0, 0, 3, 4], '- - - -', { jump: true });
way('pool', 'leaf', [0, 0, 40, 40], 'sink sink - -', { water: true }); way('leaf', 'lotus', [0, 0, 10, 12], 'sink sink - -'); way('leaf', 'lantern', [0, 0, 30, 35], 'sink sink - -', { water: true }); way('pool', 'lantern', [5, 20, 0, 0], '- - slip slip', { needs: PLANK }); way('lantern', 'top', [0, 15, 60, 0], 'narrow - - far'); way('top', 'leaf', [0, 0, 3, 4], 'sink sink - -', { jump: true });
way('foot', 'pear', [5, 15, 60, 0], '- - - dew'); way('pear', 'hollow', [0, 25, 100, 0], 'narrow - - far'); way('pear', 'cat', [0, 10, 30, 0], 'narrow - - dew'); way('hollow', 'cat', [0, 0, 20, 30], 'narrow reach - -'); way('hollow', 'eaves', [0, 15, 60, 0], 'heavy - - far'); way('eaves', 'pear', [0, 5, 0, 0], '- - far far', { jump: true, leaf: true }); way('eaves', 'porch', [0, 5, 4, 5], '- - - -', { jump: true, leaf: true }); way('eaves', 'attic', [0, 0, 15, 18], 'narrow narrow - -'); way('attic', 'porch', [8, 25, 0, 0], '- - far far', { needs: LADDER });
way('attic', 'clock', [0, 0, 20, 12], 'narrow narrow - -'); way('clock', 'spring', [0, 0, 0, 9], 'narrow narrow narrow -'); way('porch', 'crack', [0, 0, 15, 20], 'narrow narrow - -'); way('crack', 'hearth', [0, 0, 15, 20], 'narrow narrow - -'); way('hearth', 'key', [0, 0, 0, 20], 'narrow narrow narrow -');
way('bed', 'shed', [4, 12, 60, 0], '- - - dew', { needs: DOOR }); way('shed', 'hive', [0, 0, 30, 35], 'narrow narrow - -'); way('hive', 'comb', [0, 0, 0, 12], 'narrow narrow narrow -'); way('green', 'ants', [0, 0, 40, 30], 'narrow narrow - -'); way('ants', 'store', [0, 0, 0, 15], 'narrow narrow narrow -'); way('pool', 'pipe', [0, 0, 25, 30], 'narrow narrow - -', { needs: DRAIN }); way('pipe', 'gap', [0, 0, 30, 35], 'narrow narrow - -', { needs: DRAIN });
export const WAYS = WAYS0;

export const WARM = [P.green, P.attic, P.stone, P.cat, P.hearth];
export const DISH = [P.porch, P.green, P.attic, P.lantern, P.shed, P.hollow];
/** Where flowers can be planted: the first five help on the way, the last three are for the eye. */
export const PLOTS = [P.leaf, P.gap, P.ants, P.hive, P.pool, P.porch, P.pear, P.attic];
/** How long the small ones stay warm enough, in seconds. */
export const LASTS = [Infinity, Infinity, 120, 50];

export interface Thing { at: number; size: Size; /** Steps from the beginning when nothing else is done; checked. (The prompt counts learning a size as a step of its own, so its numbers are one or two higher.) */ steps: number }
const thing = (at: Place, size: Size, steps: number): Thing => ({ at: P[at], size: size, steps: steps });
/** button, seeds, pear, marble, cat bell, wick, scissors, letter, wind bell, shooter, cog, picture, thimble, ant's seed, feather, dew, grain, wax, pollen, name, straw hat, beeswax, honey, paper boat */
export const THINGS: Thing[] = [
  thing('porch', BIG, 0), thing('bed', PALM, 2), thing('pear', BIG, 3), thing('gap', PALM, 4), thing('cat', PALM, 5), thing('top', PALM, 6), thing('shelf', PALM, 6), thing('green', BIG, 6), thing('eaves', PALM, 6), thing('hollow', NODE, 6), thing('clock', NODE, 9), thing('attic', BIG, 9),
  thing('hearth', NODE, 10), thing('ants', NODE, 11), thing('beam', NODE, 12), thing('leaf', NODE, 15), thing('store', GRAIN, 16), thing('key', GRAIN, 21), thing('lotus', GRAIN, 22), thing('spring', GRAIN, 24), thing('shed', BIG, 28), thing('hive', NODE, 30), thing('comb', GRAIN, 31), thing('pipe', NODE, 34),
];
export const MANY = THINGS.length, SEEDS = 3;

/** Everything that decides what is possible. `deeds` and `plots` are bits; `cold` counts seconds since the last warm place. */
export interface State { at: number; size: Size; cold: number; deeds: number; plots: number; knows: number }
export const START: State = { at: P.porch, size: BIG, cold: 0, deeds: 0, plots: 0, knows: 0 };
const has = (bits: number, n: number): boolean => n < 0 || !!(bits & (1 << n));
export const planted = (s: State, at: number): boolean => { const i = PLOTS.indexOf(at); return i >= 0 && has(s.plots, i); };
export const warmAt = (s: State, at: number): boolean => WARM.includes(at) || DISH.includes(at) || planted(s, at);
export const dishAt = (s: State, at: number): boolean => DISH.includes(at) || planted(s, at);
/** Sizes that can be taken here. The third is learnt in the hollow, the fourth on the beam, where one drop hangs in a web. */
export const sizes = (s: State): Size[] => { if (!dishAt(s, s.at)) return []; const l: Size[] = [BIG, PALM]; if (s.knows & 1) l.push(NODE); if (s.knows & 2) l.push(GRAIN); return l; };
/** Coming to a place: warm again, and perhaps a new size is learnt. */
export function settle(s: State): State { let k = s.knows; if (s.at === P.hollow && s.size === PALM) k |= 1; if (s.at === P.beam && s.size === NODE) k |= 2; return { ...s, knows: k, cold: s.size < NODE || warmAt(s, s.at) ? 0 : s.cold }; }

export type Block = Why | 'leaf' | 'latch' | 'plank' | 'ladder' | 'door' | 'drain';
export const DEEDWORD: Block[] = ['latch', 'leaf', 'plank', 'ladder', 'door', 'drain'];
/** Why a way cannot be gone now, or null. */
export function blocked(s: State, w: Way): Block | null {
  if (!has(s.deeds, w.needs)) return DEEDWORD[w.needs]; if (!w.secs[s.size]) return (w.why[s.size] || 'far') as Block; if (w.leaf && s.size === PALM && !has(s.deeds, LEAF)) return 'leaf'; return null;
}
export const waysFrom = (at: number): Way[] => WAYS.filter((w) => w.from === at);
/** Goes; null when it is blocked, 'cold' when the small one would freeze on the way. */
export function walk(s: State, w: Way): State | 'cold' | null { if (blocked(s, w)) return null; const cold = s.size < NODE ? 0 : s.cold + w.secs[s.size]; if (cold > LASTS[s.size]) return 'cold'; return settle({ ...s, at: w.to, cold: cold }); }
export const change = (s: State, size: Size): State | null => (size !== s.size && sizes(s).includes(size) ? settle({ ...s, size: size, cold: 0 }) : null);
export const canDo = (s: State, d: number): boolean => DEEDS[d].at === s.at && !has(s.deeds, d) && has(s.deeds, DEEDS[d].needs);
export const act = (s: State, d: number): State | null => (canDo(s, d) && DEEDS[d].size === s.size ? { ...s, deeds: s.deeds | (1 << d) } : null);
export const fresh = (s: State): State => ({ ...s, at: P.porch, cold: 0 });

const key = (s: State): string => [s.at, s.size, s.cold, s.deeds, s.plots, s.knows].join();
/** The shortest list of states to where `good` holds, or null. Used by the map (only walking) and by the hints. */
export function route(from: State, good: (s: State) => boolean, only = false): { state: State; way: Way | null }[] | null {
  const seen = new Set([key(from)]); let edge: { s: State; path: { state: State; way: Way | null }[] }[] = [{ s: from, path: [] }];
  while (edge.length) { const next: typeof edge = []; for (const { s, path } of edge) { if (good(s)) return path; const put = (n: State | 'cold' | null, w: Way | null): void => { if (!n || n === 'cold') return; const k = key(n); if (seen.has(k)) return; seen.add(k); next.push({ s: n, path: [...path, { state: n, way: w }] }); }; for (const w of waysFrom(s.at)) put(walk(s, w), w); if (!only) { for (const z of sizes(s)) put(change(s, z), null); for (let d = 0; d < DEEDS.length; d++) put(act(s, d), null); } } edge = next; }
  return null;
}
