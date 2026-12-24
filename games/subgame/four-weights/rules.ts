// The scales without a screen: twelve market days, what a handful of weights can weigh, points, rent, the smith's questions.
// Weights may stand on both pans. Rice side: rice + basket + what the crooked scales weigh by themselves + weights put there. The other side: weights.

export interface Guest { w: number; basket?: number; slow?: boolean; hidden?: boolean }
export interface Day { max: number; gone: number[]; guests: Guest[]; pass: number; cheap: number[]; lean?: number }
const g = (s: string): Guest[] => s.split(' ').map((q) => { const m = /^(\d+)(?:b(\d+))?(s?)(h?)$/.exec(q)!; return { w: +m[1], ...(m[2] ? { basket: +m[2] } : {}), ...(m[3] ? { slow: true } : {}), ...(m[4] ? { hidden: true } : {}) }; });
/** b: the basket weighs so much, s: may be weighed in two goes, h: not known before one is there. cheap: the cheapest set that serves everybody. */
export const DAYS: Day[] = [
  { max: 2, gone: [], guests: g('3 1 4 2'), pass: 30, cheap: [1, 3] },
  { max: 3, gone: [], guests: g('6 4 3 1 7'), pass: 40, cheap: [1, 2, 4] },
  { max: 2, gone: [], guests: g('3 2 5 1'), pass: 36, cheap: [2, 3] },
  { max: 3, gone: [], guests: g('4 9 11 13 6 5'), pass: 46, cheap: [1, 3, 9] },
  { max: 3, gone: [3], guests: g('2 10b3 14b1 12 1 8'), pass: 43, cheap: [5, 7, 8] },
  { max: 3, gone: [9, 10], guests: g('14 7b1 13 3 9 11 15b2'), pass: 50, cheap: [6, 8, 11] },
  { max: 3, gone: [1], guests: g('7 6b1s 18b1 20s 8 11b2 2b3'), pass: 50, cheap: [2, 6, 11] },
  { max: 4, gone: [1, 3], guests: g('11b3 4b3 8 16 17 20'), pass: 50, cheap: [2, 5, 6, 9] },
  { max: 4, gone: [3, 9], guests: g('21 1 30 3 11 4s 23 26sh'), pass: 65, cheap: [2, 5, 6, 17] },
  { max: 4, gone: [1, 2], guests: g('7 10h 21sh 22b3h 8b1h 25s 19h 20h 29'), pass: 70, cheap: [3, 4, 5, 17] },
  { max: 4, gone: [], guests: g('34b2h 21 7 18b3 8s 2b2 31 17b1 19'), pass: 70, cheap: [2, 3, 6, 27], lean: 2 },
  { max: 4, gone: [], guests: g('28 12h 6 39h 5 7h 24h 40 32h 13'), pass: 74, cheap: [1, 3, 9, 27] },
];

export const rent = (set: number[]): number => set.reduce((s, w) => s + 3 + Math.ceil(w / 3), 0);
export const PAY = 5, SPARE = 5;
export const points = (right: number, wrong: number[], spare: number): number => right * 10 - wrong.reduce((s, n) => s + Math.min(4, n * 2), 0) + spare * SPARE;
export const fullOf = (d: Day): number => d.guests.length * 10 + (d.max - d.cheap.length) * SPARE;

/** Where each weight stands: 1 on the weights' pan, -1 beside the rice, 0 in the bag. */
export type Put = number[];
export interface Way { put: Put; /** The second weighing of a patient guest; `bag` tells whether the first bag helps as a weight. */ then?: { put: Put; bag: boolean }; first?: number }
const signs = (set: number[], one = false): { sum: number; put: Put }[] => { let list = [{ sum: 0, put: [] as Put }]; for (const w of set) list = list.flatMap((q) => (one ? [1, 0] : [1, 0, -1]).map((s) => ({ sum: q.sum + s * w, put: [...q.put, s] }))); return list; };
/** All amounts from 1 up that a set can weigh with empty, honest scales. */
export function amounts(set: number[], one = false): Set<number> { let list = [0]; for (const w of set) { const q: number[] = []; for (const v of list) { q.push(v, v + w); if (!one) q.push(v - w); } list = q; } return new Set(list.filter((v) => v > 0)); }
/** How to serve this guest with these weights: the way with the fewest weights, or null. */
export function way(set: number[], v: Guest, lean = 0): Way | null {
  const all = signs(set), used = (p: Put): number => p.filter((s) => s).length, b = v.basket ?? 0; let best: Way | null = null, least = 99;
  for (const q of all) if (q.sum === v.w + b + lean && used(q.put) < least) { least = used(q.put); best = { put: q.put }; }
  if (best || !v.slow) return best; const by = new Map<number, Put>(); for (const q of all) { const old = by.get(q.sum); if (!old || used(q.put) < used(old)) by.set(q.sum, q.put); }
  for (let a = 1; a < v.w; a++) { const one = by.get(a + b + lean); if (!one) continue; for (const bag of [false, true]) { const two = by.get(v.w - a + lean - (bag ? a : 0)); if (two && used(one) + used(two) < least) { least = used(one) + used(two); best = { put: one, first: a, then: { put: two, bag } }; } } }
  return best;
}
export const serves = (set: number[], d: Day): number => d.guests.filter((v) => way(set, v, d.lean)).length;

// ───────── The question of the smith: no market, only the shelf ─────────

/** max: so many may be taken. gone: not on the shelf. need: all of these must be possible. one: weights on one pan only. */
export interface Ask { max: number; gone: number[]; need: number[]; one?: boolean }
const row = (a: number, b: number, step = 1): number[] => Array.from({ length: Math.floor((b - a) / step) + 1 }, (_, i) => a + i * step);
export const ASKS: Ask[] = [
  { max: 2, gone: [], need: [1, 2, 3], one: true }, { max: 2, gone: [], need: row(1, 4) }, { max: 2, gone: [], need: [3, 10, 17] }, { max: 2, gone: [], need: [4, 9, 13, 22] }, { max: 2, gone: [1, 29], need: [1, 29] },
  { max: 3, gone: [], need: row(1, 7), one: true }, { max: 3, gone: [5], need: row(5, 30, 5) }, { max: 3, gone: [1], need: row(1, 7) }, { max: 3, gone: [], need: row(1, 13) }, { max: 3, gone: [], need: row(2, 26, 2) },
  { max: 3, gone: [], need: [7, 11, 13, 17, 19, 23] }, { max: 3, gone: [1, 3], need: row(1, 9) }, { max: 4, gone: [], need: row(1, 15), one: true }, { max: 4, gone: [10, 20, 30], need: row(10, 60, 10) }, { max: 4, gone: [1], need: row(1, 20) },
  { max: 4, gone: [9], need: row(1, 25) }, { max: 4, gone: [], need: row(31, 40) }, { max: 4, gone: [1, 3], need: row(1, 24) }, { max: 4, gone: [27], need: row(1, 30) }, { max: 4, gone: [], need: row(1, 40) },
];
export const answers = (set: number[], a: Ask): number[] => { const can = amounts(set, a.one); return a.need.filter((v) => can.has(v)); };

// ───────── Every morning: a new list made from the date, with at least three good sets ─────────

export const dice = (seed: number): (() => number) => () => { seed = (seed + 0x6d2b79f5) >>> 0; let h = Math.imul(seed ^ (seed >>> 15), seed | 1); h ^= h + Math.imul(h ^ (h >>> 7), h | 61); return ((h ^ (h >>> 14)) >>> 0) / 4294967296; };
/** Calls back for every set of `max` or fewer weights of the shelf until the answer is true. */
export function each(max: number, gone: number[], f: (set: number[]) => boolean | void): void { const shelf = row(1, 30).filter((w) => !gone.includes(w)); const go = (from: number, set: number[]): boolean => { if (set.length && f(set)) return true; if (set.length === max) return false; for (let i = from; i < shelf.length; i++) if (go(i + 1, [...set, shelf[i]])) return true; return false; }; go(0, []); }
export function morning(seed: number): Day {
  const r = dice(seed); for (let n = 0; ; n++) {
    const max = r() < 0.4 ? 3 : 4, gone = [1, 3, 9, 27].filter(() => r() < 0.45), top = max === 3 ? 18 : 34, seen = new Set<number>(), guests: Guest[] = []; while (guests.length < (max === 3 ? 5 : 7)) { const w = 1 + Math.floor(r() * top); if (seen.has(w)) continue; seen.add(w); guests.push({ w, ...(r() < 0.25 ? { basket: 1 + Math.floor(r() * 3) } : {}) }); }
    const lean = r() < 0.15 ? 2 : 0, need = guests.map((v) => v.w + (v.basket ?? 0) + lean); let ways = 0, cheap: number[] = [], cost = 1e9; each(max, gone, (set) => { if (set.length === max || need.every((v) => v <= 30)) { const can = amounts(set); if (need.every((v) => can.has(v))) { ways++; const c = rent(set); if (c < cost) { cost = c; cheap = set; } } } });
    if (ways >= 3) return { max, gone, guests, pass: Math.round(guests.length * 7.5), cheap, ...(lean ? { lean } : {}) };
  }
}
