// The rules without any picture: clothes with six natures, birds that fear them, birds that get used to them, a year of 112 days.

/** Shine, sound, flutter, size, eyes, smell. */
export type Six = [number, number, number, number, number, number];
export const SHINE = 0, SOUND = 1, FLUTTER = 2, SIZE = 3, EYES = 4, SMELL = 5;
/** Where it is worn: 0 head, 1 body, 2 hand, 3 waist. */
export interface Thing { slot: number; is: Six; price: number }
const t = (slot: number, price: number, ...is: number[]): Thing => ({ slot: slot, price: price, is: is as Six });
export const THINGS: Thing[] = [
  t(0, 0, 0, 0, 0, 1, 0, 0), t(0, 21, 2, 1, 0, 0, 0, 0), t(0, 27, 0, 0, 2, 2, 0, 0), t(0, 33, 0, 0, 0, 1, 2, 0), t(0, 39, 0, 2, 0, 1, 0, 0),
  t(1, 0, 0, 0, 1, 1, 0, 0), t(1, 36, 3, 0, 0, 0, 0, 0), t(1, 30, 0, 0, 2, 2, 0, 0), t(1, 24, 0, 0, 3, 0, 0, 0), t(1, 33, 0, 0, 0, 3, 0, 0), t(1, 18, 1, 0, 1, 0, 0, 1),
  t(2, 0, 0, 0, 0, 1, 0, 0), t(2, 0, 2, 2, 0, 0, 0, 0), t(2, 21, 0, 1, 2, 0, 0, 0), t(2, 30, 0, 0, 3, 1, 0, 0), t(2, 42, 0, 0, 0, 1, 3, 0), t(2, 27, 0, 3, 0, 0, 0, 0),
  t(3, 18, 0, 0, 0, 0, 0, 3), t(3, 27, 3, 0, 0, 0, 0, 0), t(3, 15, 0, 2, 0, 0, 0, 1), t(3, 30, 0, 0, 0, 0, 3, 0),
];
export const MANY = THINGS.length, FIRST = [0, 5, 11, 12], SPOONS = 12;
/** What one scarecrow wears, by place; -1 nothing. */
export type Wear = [number, number, number, number];
export const BARE: Wear = [-1, -1, -1, -1];

/** What a bird fears, how brave it is, what it eats (or, below nought, brings by eating the insects). */
export interface Bird { fear: Six; brave: number; eats: number; seasons: number[] }
const b = (fear: Six, brave: number, eats: number, ...seasons: number[]): Bird => ({ fear: fear, brave: brave, eats: eats, seasons: seasons });
export const SPARROW = 0, CROW = 1, DOVE = 2, STARLING = 3, MAGPIE = 4, GOOSE = 5, WAGTAIL = 6, SWALLOW = 7, OWL = 8;
export const BIRDS: Bird[] = [
  b([1, 2, 1, 2, 0, 0], 5, 3, 0, 1, 2, 3), b([3, 0, 1, 0, 2, 0], 6, 5, 0, 1, 2, 3), b([0, 3, 0, 2, 0, 1], 6, 4, 0, 2, 3), b([2, 1, 0, 0, 3, 0], 6, 6, 1, 2), b([0, 1, 2, 0, 2, 2], 6, 5, 2, 3), b([0, 2, 0, 3, 1, 2], 8, 8, 0, 3),
  b([1, 1, 0, 3, 0, 0], 8, -4, 0, 1), b([0, 2, 3, 0, 0, 0], 9, -5, 1), b([3, 2, 0, 0, 1, 0], 8, -5, 2, 3),
];
/** The two children of the crow, from the second year on: one minds flutter and smell, the other only size. */
export const CHICKS: Six[] = [[0, 0, 3, 0, 0, 3], [0, 0, 0, 3, 0, 0]];
export const CHICKBRAVE = 5;

export const WEEK = 7, SEASON = 28, YEAR = 112;
export const plots = (year: number, day: number): number => (year > 1 || day >= 57 ? 3 : day >= 22 ? 2 : 1);
/** The day of the first year on which a kind of bird is seen for the first time in each season. */
const COMES: number[][] = [[1, 29, 57, 85], [6, 29, 57, 85], [11, 0, 57, 85], [0, 43, 57, 0], [0, 0, 64, 85], [21, 0, 0, 92], [16, 29, 0, 0], [0, 36, 0, 0], [0, 0, 71, 85]];
export const known = (year: number, day: number): number[] => { const s = Math.floor((day - 1) / SEASON); return BIRDS.map((_q, i) => i).filter((i) => (year > 1 ? BIRDS[i].seasons.includes(s) : COMES[i][s] > 0 && COMES[i][s] <= day)); };

export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let q = a; q = Math.imul(q ^ (q >>> 15), q | 1); q ^= q + Math.imul(q ^ (q >>> 7), q | 61); return ((q ^ (q >>> 14)) >>> 0) / 4294967296; }; }
/** 0 nothing, 1 still air, 2 fog, 3 wind. Two days of every week have weather; the first week has none. */
export function weather(seed: number, year: number, day: number): number { if (year === 1 && day < 8) return 0; const w = Math.floor((day - 1) / WEEK), g = dice(seed * 7 + year * 1000 + w), a = Math.floor(g() * 7), c = (a + 2 + Math.floor(g() * 4)) % 7, d = (day - 1) % WEEK, k1 = 1 + Math.floor(g() * 3), k2 = 1 + Math.floor(g() * 3); return d === a ? k1 : d === c ? k2 : 0; }
/** Who comes to which plot today; neighbouring plots never get the same kind while there are enough kinds. */
export function guests(seed: number, year: number, day: number): number[][] {
  const kinds = known(year, day), n = plots(year, day), per = year === 1 && day < 6 ? 1 : 2, out: number[][] = [], g = dice(seed * 13 + year * 5000 + day), order = kinds.map((k) => ({ k: k, v: ((k * 5 + day * 3) % kinds.length) + g() * 1.6 })).sort((x, y) => x.v - y.v).map((x) => x.k);
  // Somebody new is always there on the first day.
  if (year === 1) for (const k of kinds) if (COMES[k][Math.floor((day - 1) / SEASON)] === day && day > 1 && ![29, 57, 85].includes(day)) { order.splice(order.indexOf(k), 1); order.unshift(k); }
  let at = 0; for (let p = 0; p < n; p++) { const l: number[] = []; for (let tries = 0; l.length < Math.min(per, kinds.length) && tries < 40; tries++) { const k = order[at++ % order.length]; if (l.includes(k) || (p && out[p - 1].includes(k) && kinds.length >= 4 && tries < 20)) continue; l.push(k); } out.push(l); } return out;
}
/** Which of the two children comes along with the crow. */
export const chickOf = (seed: number, year: number, day: number, plot: number): number => (dice(seed * 31 + year * 700 + day * 3 + plot)() < 0.5 ? 0 : 1);

const share = (fear: Six, brave: number): number => { let n = 0, ok = 0; for (const a of [-1, ...slot(0)]) for (const c of [-1, ...slot(1)]) for (const d of [-1, ...slot(2)]) for (const e of [-1, ...slot(3)]) { n++; if (scare(sum([a, c, d, e]), fear, NEW) >= brave) ok++; } return ok / n; };
const slot = (k: number): number[] => THINGS.map((_q, i) => i).filter((i) => THINGS[i].slot === k);
export const NEW: Six = [0, 0, 0, 0, 0, 0];
const tempers = new Map<string, Six[]>();
/** From the second year on two fears of every bird but the crow change places; somewhere between half and nine tenths of all outfits still work. */
export function temper(seed: number, year: number): Six[] {
  const key = seed + '/' + year; if (year < 2) return BIRDS.map((q) => q.fear); const old = tempers.get(key); if (old) return old; const g = dice(seed + year * 77);
  const l = BIRDS.map((q, i) => { if (i === CROW) return q.fear; const list: Six[] = []; for (let a = 0; a < 6; a++) for (let c = a + 1; c < 6; c++) if (q.fear[a] !== q.fear[c]) { const f = q.fear.slice() as Six; [f[a], f[c]] = [f[c], f[a]]; const v = share(f, q.brave); if (v >= 0.5 && v <= 0.9) list.push(f); } return list.length ? list[Math.floor(g() * list.length)] : q.fear; });
  tempers.set(key, l); return l;
}

export function sum(w: number[], sky = 0): Six {
  const s = [0, 0, 0, 0, 0, 0] as Six; for (const i of w) if (i >= 0) THINGS[i].is.forEach((v, k) => { s[k] += v; }); if (sky === 1) s[FLUTTER]--; if (sky === 2) s[SHINE]--; if (sky === 3 && s[SOUND]) s[SOUND]++; return s.map((v) => Math.max(0, Math.min(4, v))) as Six;
}
/** How much a bird is afraid. `used` tells for each nature how used to it the bird is, 0 to 0.85. */
export const scare = (s: Six, fear: Six, used: Six): number => s.reduce((a, v, k) => a + v * fear[k] * (1 - used[k]), 0);
/** After a visit: what was seen is a little older, what was not seen is newer again. A bird that did not come remembers everything as it was. */
export const grow = (used: Six, seen: Six | null): Six => (seen === null ? used : (used.map((u, k) => (seen[k] > 0 ? Math.min(0.85, u + 0.15) : Math.max(0, u - 0.25))) as Six));

export interface Field { birds: number[]; chick: number; /** Fear of each bird against its courage. */ fear: number[]; gone: boolean[]; right: boolean[]; baskets: number; all: boolean }
export interface World { seed: number; year: number; day: number; used: Six[]; tame: boolean }
/** What the day brings to one plot. The crow goes away with its child, whichever of the two is frightened. */
export function look(w: World, plot: number, wear: number[]): Field {
  const birds = guests(w.seed, w.year, w.day)[plot], s = sum(wear, weather(w.seed, w.year, w.day)), mood = temper(w.seed, w.year), chick = w.year > 1 && birds.includes(CROW) ? chickOf(w.seed, w.year, w.day, plot) : -1;
  const fear = birds.map((i) => { const v = scare(s, mood[i], w.used[i]) / BIRDS[i].brave; return i === CROW && chick >= 0 && !w.tame ? Math.max(v, scare(s, CHICKS[chick], NEW) / CHICKBRAVE) : v; }), gone = fear.map((v) => v >= 0.9999), eats = birds.map((i) => (i === CROW && w.tame && chick >= 0 ? 1 : BIRDS[i].eats)), right = birds.map((i, n) => (BIRDS[i].eats > 0 ? gone[n] || (i === CROW && w.tame) : !gone[n]));
  let n = 10; birds.forEach((_i, q) => { if (!gone[q]) n -= eats[q]; }); const all = right.every(Boolean); if (all) n += 3; return { birds: birds, chick: chick, fear: fear, gone: gone, right: right, baskets: Math.max(2, n) + 0, all: all };
}
export const coins = (baskets: number): number => Math.floor(baskets / 4);
/** The evening: every bird remembers what it saw. */
export function evening(w: World, wears: number[][]): void { const sky = weather(w.seed, w.year, w.day), here = guests(w.seed, w.year, w.day); w.used = BIRDS.map((_q, i) => { let seen: Six | null = null; here.forEach((l, p) => { if (l.includes(i)) { const s = sum(wears[p], sky); seen = seen ? (seen as Six).map((v, k) => Math.max(v, s[k])) as Six : s; } }); return grow(w.used[i], seen); }); }

/** For the check, for hints, and for the thing Mother Leaf lends: the best clothes for the plots, one after another, out of what is left. */
export function dress(w: World, own: number[], thrift = true): number[][] {
  const n = plots(w.year, w.day), left = new Set(own), out: number[][] = [], g = guests(w.seed, w.year, w.day), order = Array.from({ length: n }, (_v, i) => i).sort((a, c) => Math.max(...g[c].map((i) => BIRDS[i].eats)) - Math.max(...g[a].map((i) => BIRDS[i].eats)));
  for (const p of order) { let best: number[] = [-1, -1, -1, -1], top = -1e9; const of = (k: number): number[] => [-1, ...[...left].filter((i) => THINGS[i].slot === k)]; for (const a of of(0)) for (const c of of(1)) for (const d of of(2)) for (const e of of(3)) { const l = [a, c, d, e], f = look(w, p, l); let v = f.baskets * 10; if (thrift) v -= sum(l).reduce((x, y) => x + y, 0) * 0.5 + f.fear.reduce((x, y, q) => x + (BIRDS[f.birds[q]].eats > 0 ? Math.max(0, y - 1) : 0), 0) * 3; if (v > top) { top = v; best = l; } } out[p] = best; best.forEach((i) => left.delete(i)); }
  return out;
}
export const shareOf = share;
