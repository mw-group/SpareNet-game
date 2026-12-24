// Omens, seasons and honest guesses. Nothing here knows about the screen.
// Tomorrow is settled first (rain with the chance of the season), then every omen appears by itself with its own frequency.
// So the honest answer is a product: beans of rain and beans of dry weather, each time only the share that fits stays.

/** How often an omen is seen on ten eves before rain, and on ten eves before a dry day. */
export interface Omen { rain: number; dry: number }
export const OMENS: Omen[] = [
  { rain: 6, dry: 2 }, // 0 swallows fly low
  { rain: 1.5, dry: 5 }, // 1 red evening sky
  { rain: 7.5, dry: 2.5 }, // 2 the well rope is damp
  { rain: 5, dry: 1 }, // 3 the mountain wears a cap
  { rain: 4, dry: 2 }, // 4 ants move house
  { rain: 7, dry: 3.5 }, // 5 frogs call
  { rain: 1, dry: 5.5 }, // 6 many stars
  { rain: 5, dry: 5 }, // 7 the cat washes: means nothing
  { rain: 8, dry: 4 }, // 8 salt cakes in the jar
  { rain: 6.5, dry: 3 }, // 9 wind from the sea
  { rain: 2, dry: 4.5 }, // 10 the spider mends its web
  { rain: 4.5, dry: 1.5 }, // 11 a ring round the moon
];
export const CAT = 7;

export type Season = 0 | 1 | 2 | 3 | 4;
/** Spring, summer, the rains, autumn, winter: rainy days in ten. */
export const BASE = [4, 3, 6, 3, 3];
export interface Week { season: Season; omens: number[]; strict: boolean }
/** Which omens are watched on each evening of a week, `n` at a time; new ones come first. */
export const WEEKS: { season: Season; n: number; pool: number[] }[] = [
  { season: 0, n: 1, pool: [0, 1] },
  { season: 0, n: 2, pool: [2, 0, 1] },
  { season: 0, n: 2, pool: [3, 2, 0, 1] },
  { season: 1, n: 2, pool: [4, 5, 0, 3, 2] },
  { season: 1, n: 3, pool: [6, 5, 0, 2, 3, 1] },
  { season: 2, n: 3, pool: [7, 5, 2, 0, 4] },
  { season: 2, n: 3, pool: [8, 9, 7, 2, 3, 0] },
  { season: 3, n: 4, pool: [10, 9, 8, 2, 6, 1, 3] },
  { season: 3, n: 4, pool: [11, 10, 0, 2, 8, 9, 6, 7] },
  { season: 4, n: 4, pool: [6, 11, 3, 9, 8, 1, 7, 10] },
];
export const DAYS = 7;

export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export interface Eve { base: number; omens: number[]; seen: boolean[]; rain: boolean }
/** One evening. `day` 0 to 6; on the first two days the new omens of the week are always among those watched. */
export function evening(week: number, day: number, r: () => number, table: Omen[] = OMENS): Eve {
  const w = WEEKS[Math.min(week, WEEKS.length - 1)], fresh = w.pool.filter((o) => !WEEKS.slice(0, week).some((v) => v.pool.includes(o))), rest = w.pool.slice().sort(() => r() - 0.5);
  const first = day < 2 ? (fresh.length > 1 && w.n === 1 ? [fresh[day % fresh.length]] : fresh) : [], omens = [...new Set([...first, ...rest])].slice(0, w.n);
  return draw(BASE[w.season], omens, r, table);
}
export function draw(base: number, omens: number[], r: () => number, table: Omen[]): Eve {
  const rain = r() * 10 < base;
  return { base: base, omens: omens, seen: omens.map((o) => r() * 10 < (rain ? table[o].rain : table[o].dry)), rain: rain };
}

/** Beans that stay when one omen has been taken into account. */
export function sift(rain: number, dry: number, o: Omen, seen: boolean): [number, number] { return [rain * (seen ? o.rain : 10 - o.rain) / 10, dry * (seen ? o.dry : 10 - o.dry) / 10]; }
export function chance(e: { base: number; omens: number[]; seen: boolean[] }, table: Omen[] = OMENS, take: (i: number) => boolean = () => true): number {
  let a = e.base * 10, b = 100 - a;
  e.omens.forEach((o, i) => { if (take(i)) [a, b] = sift(a, b, table[o], e.seen[i]); });
  return a / (a + b);
}
/** The place on the pole: there is no nought and no ten. */
export const notch = (p: number): number => Math.max(1, Math.min(9, Math.round(p * 10)));
/** Beans for a board: from the fourth week on only the very same notch gives all three. */
export function beans(said: number, honest: number, strict: boolean): number { const d = Math.abs(said - honest); return strict ? Math.max(0, 3 - d) : d <= 1 ? 3 : d === 2 ? 1 : 0; }

/** Why a guess was far off: 'base' the season was forgotten, 'cat' the cat was believed, 'missing' what was not seen was left out, 'side' leaned the wrong way, 'sure' said too much, 'shy' said too little. */
export function slip(e: Eve, said: number, table: Omen[] = OMENS): 'base' | 'cat' | 'missing' | 'side' | 'sure' | 'shy' {
  const near = (p: number): number => Math.abs(notch(p) - said), honest = near(chance(e, table));
  const tries: ['base' | 'cat' | 'missing', number][] = [['base', near(chance({ ...e, base: 5 }, table))], ['missing', e.seen.some((x) => !x) ? near(chance(e, table, (i) => e.seen[i])) : 99], ['cat', e.omens.includes(CAT) ? near(chance({ ...e, base: e.base + (e.seen[e.omens.indexOf(CAT)] ? 2 : -2) }, table)) : 99]];
  tries.sort((a, b) => a[1] - b[1]);
  if (tries[0][1] === 0 && honest > 1) return tries[0][0];
  if ((said - 5) * (notch(chance(e, table)) - 5) < 0 && honest > 2) return 'side';
  return Math.abs(said - 5) > Math.abs(notch(chance(e, table)) - 5) ? 'sure' : 'shy';
}

// ───────── Other villages ─────────

/** A village with six omens of its own numbers; one of them means nothing. */
export interface Village { base: number; omens: number[]; table: Omen[] }
export function village(seed: number): Village {
  const r = dice(seed * 7919 + 410), all = OMENS.map((_o, i) => i).sort(() => r() - 0.5), omens = all.slice(0, 5), table = OMENS.map((o) => ({ ...o }));
  const blank = Math.floor(r() * 5);
  omens.forEach((o, i) => {
    const half = (v: number): number => Math.round(v * 2) / 2;
    if (i === blank) { const v = half(3 + r() * 4); table[o] = { rain: v, dry: v }; return; }
    const lo = half(1 + r() * 2.5), hi = Math.min(9, half(lo * (2 + r() * 1.6) + 1));
    table[o] = r() < 0.65 ? { rain: hi, dry: lo } : { rain: lo, dry: hi };
  });
  return { base: 3 + Math.floor(r() * 4), omens: omens, table: table };
}
/** An evening in another village: three of its five omens. */
export function eveIn(v: Village, r: () => number): Eve { return draw(v.base, v.omens.slice().sort(() => r() - 0.5).slice(0, 3), r, v.table); }

// ───────── The village ─────────

/** From how many in ten people change their plans; 99 never does. 0 the cloth, 1 the bride, 2 the harvest, 3 the cowherd, 4 the ferry, 5 the student, 6 the roofer, 7 the carpenter. */
export const LINE = [3, 2, 6, 7, 8, 5, 4, 99];
/** Who comes to ask: the woman with the cloth always, and two others. */
export function askers(week: number, day: number, r: () => number): number[] {
  const all = [1, 2, 3, 4, 5, 6, 7].filter((p) => !(p === 2 && WEEKS[Math.min(week, 9)].season !== 3));
  const a = all[(week * 3 + day * 2) % all.length], rest = all.filter((x) => x !== a);
  return [0, a, rest[Math.floor(r() * rest.length)]];
}
/** Days the cloth has hung in dry weather; three make it dry. Taken in, the day does not count; wet, it begins again. */
export function cloth(before: number, said: number, rain: boolean): number { return before >= 3 ? before : said >= LINE[0] ? before : rain ? 0 : before + 1; }
