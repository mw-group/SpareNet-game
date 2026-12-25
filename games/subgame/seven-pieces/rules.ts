// Seven Days, One Suitcase, as numbers: twenty-six pieces of clothing, twelve places, the four stamps of a day, washing, money.
// Proved by check-trips.mjs, which also lets three kinds of travellers walk all trips.

/** Kinds: 0 top, 1 underneath, 2 below, 3 over everything, 4 shoes, 5 round the neck. */
export interface Piece { kind: number; warm: number; fine: number; cells: number; wears: number; price: number; dry?: boolean }
const p = (kind: number, warm: number, fine: number, cells: number, wears: number, price: number, dry = false): Piece => ({ kind: kind, warm: warm, fine: fine, cells: cells, wears: wears, price: price, dry: dry });
const EVER = 99;
export const PIECES: Piece[] = [
  p(0, 1, 1, 1.5, 1, 0), // 0 linen shirt with short sleeves
  p(0, 2, 1, 1, 2, 0), // 1 striped shirt with long sleeves
  p(0, 2, 3, 1, 1, 12), // 2 white shirt
  p(0, 3, 1, 1.5, 2, 14), // 3 checked flannel shirt
  p(0, 4, 2, 2, 3, 16), // 4 turtleneck
  p(0, 5, 0, 3, 4, 20), // 5 fisherman's sweater
  p(0, 1, 3, 1.5, 1, 24), // 6 silk blouse
  p(1, 2, 0, 1, 2, 16), // 7 warm underwear
  p(2, 1, 1, 1, 2, 0), // 8 thin cotton trousers
  p(2, 2, 1, 2, 4, 0), // 9 jeans
  p(2, 0, 0, 1, 2, 8), // 10 shorts
  p(2, 2, 3, 2, 3, 14), // 11 dark trousers
  p(2, 1, 3, 2, 2, 18), // 12 long pleated skirt
  p(2, 3, 2, 2, 3, 18), // 13 corduroys
  p(3, 1, 2, 2, 5, 0, true), // 14 thin trench coat
  p(3, 1, 0, 2, EVER, 14, true), // 15 oilskin
  p(3, 2, 2, 2, 3, 10), // 16 wool cardigan
  p(3, 2, 3, 2, 4, 22), // 17 jacket
  p(3, 5, 1, 4, 6, 28), // 18 down jacket
  p(3, 4, 3, 5, 6, 34), // 19 long wool coat
  p(4, 0, 1, 1, EVER, 0), // 20 canvas shoes
  p(4, 0, 0, 1, EVER, 8, true), // 21 sandals
  p(4, 0, 3, 2, EVER, 14, true), // 22 black leather shoes
  p(4, 1, 0, 2, EVER, 16, true), // 23 walking boots
  p(5, 0, 0, 0.5, EVER, 10), // 24 silk scarf
  p(5, 1, 0, 1, EVER, 8), // 25 wool scarf
  p(3, 4, 2, 0, EVER, 0, true), // 26 the landlord's coat, lent for one day
];
export const OWNED = [0, 1, 8, 9, 14, 20], LENT = 26, MANY = 26, SILK = 24, SHORTS = 10, SANDALS = 21, LEATHER = 22;
/** The six pieces of the first trip, packed for you: the trench coat is worn on the way. */
export const FIRST = [0, 1, 8, 9, 14, 20];

/** What a day is for: 0 stroll, 1 walk, 2 work, 3 banquet, 4 sea, 5 hard work, 6 rest. */
export interface Day { t: number; rain: boolean; plan: number }
const S = 0, WALK = 1, WORK = 2, FEAST = 3, SEA = 4, TOIL = 5, REST = 6;
const d = (t: number, plan: number): Day => ({ t: t, rain: false, plan: plan }), r = (t: number, plan: number): Day => ({ t: t, rain: true, plan: plan });
/** Room in the case, four days that are certain, three with two chances, and what a sudden invitation is for. */
export interface Place { cells: number; sure: Day[]; maybe: [Day, Day][]; ask: number }
export const PLACES: Place[] = [
  { cells: 9, sure: [d(22, S), d(20, WALK), d(21, S), r(18, S)], maybe: [[d(20, WALK), r(18, WALK)], [d(22, S), d(24, S)], [d(21, REST), r(19, REST)]], ask: S },
  { cells: 9, sure: [d(27, S), d(28, SEA), d(26, WORK), d(27, FEAST)], maybe: [[d(28, SEA), r(24, SEA)], [d(25, S), d(30, S)], [d(26, FEAST), d(25, FEAST)]], ask: FEAST },
  { cells: 9, sure: [d(17, S), d(16, WORK), r(15, S), d(17, WORK)], maybe: [[d(16, S), r(13, S)], [d(14, WORK), d(18, WORK)], [d(15, REST), r(13, REST)]], ask: WORK },
  { cells: 10, sure: [r(14, S), d(13, WALK), r(12, S), d(14, FEAST)], maybe: [[r(13, WALK), d(11, WALK)], [d(12, WORK), r(13, WORK)], [d(14, S), r(10, S)]], ask: FEAST },
  { cells: 10, sure: [d(24, TOIL), d(25, FEAST), d(23, S), d(26, WALK)], maybe: [[d(24, TOIL), d(26, TOIL)], [d(22, FEAST), r(20, FEAST)], [d(25, WORK), d(24, WORK)]], ask: FEAST },
  { cells: 11, sure: [d(12, WALK), d(6, S), d(5, WALK), r(8, WORK)], maybe: [[d(4, WALK), d(2, WALK)], [d(6, FEAST), r(5, FEAST)], [d(9, S), d(8, S)]], ask: FEAST },
  { cells: 11, sure: [d(19, S), d(21, WORK), r(18, WALK), d(20, S)], maybe: [[d(21, FEAST), r(17, FEAST)], [d(20, FEAST), d(22, FEAST)], [d(18, WALK), r(15, WALK)]], ask: FEAST },
  { cells: 10, sure: [d(32, WALK), d(14, S), d(33, WALK), d(12, FEAST)], maybe: [[d(31, SEA), d(34, SEA)], [d(15, S), d(12, S)], [d(30, WALK), d(32, WALK)]], ask: S },
  { cells: 12, sure: [d(-2, WALK), d(-4, TOIL), d(0, S), d(-3, WALK)], maybe: [[d(-5, FEAST), d(-7, FEAST)], [d(-1, TOIL), r(2, TOIL)], [d(2, S), d(-3, S)]], ask: FEAST },
  { cells: 11, sure: [r(25, WORK), r(26, S), d(24, WORK), r(25, FEAST)], maybe: [[r(26, WORK), d(27, WORK)], [r(24, S), r(25, S)], [d(25, FEAST), r(23, FEAST)]], ask: FEAST },
  { cells: 11, sure: [d(18, WALK), r(9, S), d(24, SEA), d(13, WORK)], maybe: [[d(6, WALK), d(3, WALK)], [d(20, FEAST), d(23, FEAST)], [r(15, S), r(12, S)]], ask: FEAST },
  { cells: 12, sure: [d(3, S), d(0, TOIL), r(6, WALK), d(2, FEAST)], maybe: [[d(-2, S), d(-4, S)], [d(1, FEAST), r(5, FEAST)], [d(4, REST), d(0, REST)]], ask: FEAST },
];
/** The small bag of the second round. */
export const LESS = 3;
/** Stamps for bronze, silver, gold. */
export const MEDALS = [8, 16, 22];

// ───────── The four stamps ─────────

/** Top, underneath, below, over, shoes, neck; -1 is nothing. */
export type Wear = number[];
export const NAKED: Wear = [-1, -1, -1, -1, -1, -1];
export const need = (t: number): number => Math.max(0, Math.round((30 - t) / 3.6) + 1);
export const warmth = (w: Wear): number => { let under = 0; w.forEach((i, k) => { if (i >= 0 && k !== 3) under += PIECES[i].warm; }); return Math.min(6, under) + (w[3] >= 0 ? PIECES[w[3]].warm : 0); };
/** Mean of what can be seen; the silk scarf lifts everything by half a step. */
export const finesse = (w: Wear): number => { let n = 0, s = 0; for (const k of [0, 2, 3, 4]) if (w[k] >= 0) { n++; s += PIECES[w[k]].fine; } return (n ? s / n : 0) + (w[5] === SILK ? 0.5 : 0); };
export const RANGE: [number, number][] = [[1, 2], [0, 1], [2, 3], [3, 3], [0, 1], [0, 1], [0, 3]];
/** 0 right, 1 too cold, 2 too warm, 3 not for this cold (shorts, sandals, no thick coat). */
export function feels(w: Wear, t: number): number { const g = warmth(w) - need(t); if ((w[2] === SHORTS && t < 8) || (w[4] === SANDALS && t < 12) || (t <= 5 && (w[3] < 0 || PIECES[w[3]].warm < 4))) return 3; return g < -1 ? 1 : g > 1 ? 2 : 0; }
/** 0 right, 1 not fine enough, 2 too fine, 3 one piece spoils it, 4 wrong shoes for a path, 5 something is dirty. */
export function suits(w: Wear, plan: number, dirty = false): number {
  const [a, b] = RANGE[plan], f = finesse(w); if (dirty) return 5; if (plan === WALK && w[4] === LEATHER) return 4; if (f < a - 0.35) return 1; if (f > b + 0.6) return 2;
  if ([0, 2, 3, 4].some((k) => w[k] >= 0 && PIECES[w[k]].fine < a - 1)) return 3; return 0;
}
/** 0 right, 1 the coat lets water in, 2 the shoes do, 3 both. */
export const keepsDry = (w: Wear, rain: boolean): number => (!rain ? 0 : (w[3] >= 0 && PIECES[w[3]].dry ? 0 : 1) + (w[4] >= 0 && PIECES[w[4]].dry ? 0 : 2));
export const look = (w: Wear): string => [w[0], w[2], w[3]].join();
export const stamps = (w: Wear, day: Day, worn: string[], dirty = false): boolean[] => [feels(w, day.t) === 0, keepsDry(w, day.rain) === 0, suits(w, day.plan, dirty) === 0, !worn.includes(look(w))];

// ───────── A trip ─────────

/** How often each piece can still be worn, and the first day it is dry again. */
export interface Trip { place: number; small: boolean; days: Day[]; asked: number; case: number[]; coat: number; left: Record<number, number>; dry: Record<number, number>; day: number; worn: Wear[]; got: boolean[][]; lent: number }
export const room = (place: number, small: boolean): number => PLACES[place].cells - (small ? LESS : 0);
/** Cells used; one coat travels on the shoulders. */
export const used = (list: number[], coat: number): number => list.reduce((a, i) => a + (i === coat ? 0 : PIECES[i].cells), 0);
export const complete = (list: number[]): boolean => [0, 2, 4].every((k) => list.some((i) => PIECES[i].kind === k));
/** Rolls the last three days and the invitation. */
export function roll(place: Place, dice: () => number): { days: Day[]; asked: number } {
  const days = [...place.sure.map((q) => ({ ...q })), ...place.maybe.map((m) => ({ ...m[dice() < 0.5 ? 0 : 1] }))], asked = dice() < 0.5 ? 4 + Math.floor(dice() * 3) : -1;
  if (asked >= 0) days[asked].plan = place.ask; return { days: days, asked: asked };
}
export function begin(place: number, small: boolean, list: number[], coat: number, days: Day[], asked: number): Trip { return { place: place, small: small, days: days, asked: asked, case: list.slice(), coat: coat, left: Object.fromEntries(list.map((i) => [i, PIECES[i].wears])), dry: {}, day: 0, worn: [], got: [], lent: -1 }; }
export const wet = (t: Trip, i: number): boolean => (t.dry[i] ?? 0) > t.day;
export const dirty = (t: Trip, i: number): boolean => i !== LENT && (t.left[i] ?? 0) <= 0;
/** Goes through the day in these clothes and returns the stamps. */
export function live(t: Trip, w: Wear): boolean[] {
  const day = t.days[t.day], got = stamps(w, day, t.worn.map(look), w.some((i) => i >= 0 && dirty(t, i)));
  for (const i of w) if (i >= 0 && i !== LENT && PIECES[i].wears < EVER) t.left[i] = day.plan === TOIL && (PIECES[i].kind === 0 || PIECES[i].kind === 2) ? 0 : Math.max(0, t.left[i] - 1);
  t.worn.push(w.slice()); t.got.push(got); return got;
}
export const canWash = (t: Trip, i: number): boolean => PIECES[i].wears < EVER && t.left[i] < PIECES[i].wears;
/** After the evening something to wear above and below must be left for tomorrow, dirty or not. */
export const leaves = (t: Trip, list: number[]): boolean => [0, 2].every((k) => t.case.some((i) => PIECES[i].kind === k && !list.includes(i) && (t.dry[i] ?? 0) <= t.day + 1));
/** At most two on the line: worn again the day after tomorrow, a day later if it rains tomorrow. */
export function night(t: Trip, wash: number[]): void { const rain = !!t.days[t.day + 1]?.rain; for (const i of wash.slice(0, 2)) { t.left[i] = PIECES[i].wears; t.dry[i] = t.day + 2 + (rain ? 1 : 0); } t.day++; }
export const total = (got: boolean[][]): number => got.reduce((a, g) => a + g.filter(Boolean).length, 0);
export const medal = (n: number): number => MEDALS.filter((m) => n >= m).length;

/** All that can be put on this morning. */
export function outfits(t: Trip, take: () => boolean = () => true): Wear[] {
  const by = (k: number): number[] => t.case.filter((i) => PIECES[i].kind === k && !wet(t, i)), out: Wear[] = [];
  for (const a of by(0)) for (const c of by(2)) for (const s of by(4)) for (const o of [-1, ...by(3)]) for (const u of [-1, ...by(1)]) for (const x of [-1, ...by(5)]) if (take()) out.push([a, u, c, o, s, x]);
  return out;
}
/** How many different looks the case can make. */
export const looks = (list: number[]): number => list.filter((i) => PIECES[i].kind === 0).length * list.filter((i) => PIECES[i].kind === 2).length * (list.filter((i) => PIECES[i].kind === 3).length + 1);

// ───────── Travellers made of numbers ─────────

/** Dresses for a day: the most stamps, then what costs least of tomorrow. */
export function choose(t: Trip, take?: () => boolean): Wear {
  const day = t.days[t.day], seen = t.worn.map(look); let best: Wear | null = null, top = -1e9;
  for (const w of outfits(t, take)) {
    const bad = w.some((i) => i >= 0 && dirty(t, i)); let v = stamps(w, day, seen, bad).filter(Boolean).length * 10;
    for (const i of w) if (i >= 0 && PIECES[i].wears < EVER) v -= (t.left[i] <= 1 ? 0.6 : 0.25) + PIECES[i].fine * 0.12;
    if (v > top) { top = v; best = w; }
  }
  return best ?? outfits(t)[0];
}
export function washing(t: Trip): number[] {
  if (t.day > 4) return [];
  const list = t.case.filter((i) => canWash(t, i) && !wet(t, i) && t.left[i] <= (PIECES[i].kind === 3 ? 0 : 1)).sort((a, b) => t.left[a] - t.left[b] || PIECES[b].fine - PIECES[a].fine), out: number[] = [];
  for (const i of list) if (out.length < 2 && leaves(t, [...out, i])) out.push(i); return out;
}
export function walk(place: number, small: boolean, list: number[], coat: number, days: Day[], take?: () => boolean): number { const t = begin(place, small, list, coat, days, -1); while (t.day < 7) { live(t, choose(t, take)); night(t, washing(t)); } return total(t.got); }
/** The best way to fill the case for the days given, by changing one or two things after another. */
export function pack(place: number, small: boolean, own: number[], days: Day[], tries: number, dice: () => number): { list: number[]; coat: number; value: number } {
  const size = room(place, small), coatOf = (l: number[]): number => l.filter((i) => PIECES[i].kind === 3).sort((a, b) => PIECES[b].cells - PIECES[a].cells)[0] ?? -1, any = <A>(l: A[]): A => l[Math.floor(dice() * l.length)];
  const fill = (from: number[]): number[] => { const l = from.slice(); for (const k of [0, 2, 4]) if (!l.some((i) => PIECES[i].kind === k)) l.push(any(own.filter((i) => PIECES[i].kind === k && !l.includes(i)))); for (let i = 0; i < 40; i++) { const x = any(own); if (!l.includes(x) && used([...l, x], coatOf([...l, x])) <= size) l.push(x); } return l; };
  const judge = (l: number[]): number => walk(place, small, l, coatOf(l), days);
  let now = fill([]); for (let i = 0; i < 60 && used(now, coatOf(now)) > size; i++) now = fill([]);
  let value = judge(now);
  for (let i = 0; i < tries; i++) { let l = now.slice(); for (let q = 1 + Math.floor(dice() * 2); q > 0; q--) l.splice(Math.floor(dice() * l.length), 1); l = fill(l); if (used(l, coatOf(l)) > size || !complete(l)) continue; const v = judge(l); if (v >= value) { value = v; now = l; } }
  return { list: now, coat: coatOf(now), value: value };
}
export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** Anywhere (place 12): seven days drawn from the twelve places with other plans, kept only if an ordinary traveller gets more than sixteen stamps. */
export const ANYWHERE = 12;
export function letter(seed: number): Place {
  const all = Array.from({ length: MANY }, (_v, i) => i);
  for (let k = 0; ; k++) {
    const g = dice(seed + k * 101), base = Math.floor(g() * 12);
    const one = (): Day => { const q = PLACES[g() < 0.6 ? base : Math.floor(g() * 12)], list = [...q.sure, ...q.maybe.flat()], v = { ...list[Math.floor(g() * list.length)] }; if (g() < 0.4) v.plan = Math.floor(g() * 6); if (v.plan === SEA && v.t < 20) v.plan = WALK; return v; };
    const place: Place = { cells: 10 + Math.floor(g() * 3), sure: [one(), one(), one(), one()], maybe: [0, 1, 2].map(() => { const a = one(); return [a, { ...a, t: a.t + (g() < 0.5 ? -3 : 3), rain: g() < 0.5 }] as [Day, Day]; }), ask: g() < 0.6 ? FEAST : g() < 0.5 ? WORK : S };
    PLACES[ANYWHERE] = place; if (k > 30 || pack(ANYWHERE, false, all, [...place.sure, ...place.maybe.map((m) => m[0])], 10, g).value >= 18) return place;
  }
}
