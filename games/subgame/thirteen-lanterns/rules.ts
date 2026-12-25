// Thirteen Lanterns, the rules without any picture: sixteen children, ten ways to look at them, ten nights, twenty-four old roll books.

export type Test = 'roll' | 'bridge' | 'pond' | 'sweet' | 'wind' | 'echo' | 'mud' | 'dog' | 'steps' | 'ask';
export const TESTS: Test[] = ['roll', 'bridge', 'pond', 'sweet', 'wind', 'echo', 'mud', 'dog', 'steps', 'ask'];
/** weight: how heavy on a plank. odd: the two ways in which this child looks like the one that should not be there. */
export interface Child { id: string; age: number; weight: number; odd: [Test, Test] }
export const CHILDREN: Child[] = [
  { id: 'shun', age: 7, weight: 0.8, odd: ['roll', 'steps'] }, { id: 'li', age: 8, weight: 0.8, odd: ['sweet', 'ask'] }, { id: 'shi', age: 9, weight: 1.35, odd: ['bridge', 'mud'] }, { id: 'mi', age: 6, weight: 0.45, odd: ['pond', 'bridge'] },
  { id: 'da', age: 10, weight: 1, odd: ['ask', 'roll'] }, { id: 'er', age: 10, weight: 1, odd: ['roll', 'ask'] }, { id: 'mo', age: 8, weight: 0.8, odd: ['roll', 'echo'] }, { id: 'man', age: 7, weight: 0.75, odd: ['wind', 'pond'] },
  { id: 'xing', age: 9, weight: 0.95, odd: ['echo', 'dog'] }, { id: 'ba', age: 8, weight: 1.1, odd: ['sweet', 'dog'] }, { id: 'yuan', age: 10, weight: 0.95, odd: ['steps', 'ask'] }, { id: 'xue', age: 6, weight: 0.6, odd: ['mud', 'pond'] },
  { id: 'shan', age: 10, weight: 1.05, odd: ['dog', 'mud'] }, { id: 'qi', age: 9, weight: 0.7, odd: ['bridge', 'wind'] }, { id: 'hui', age: 7, weight: 0.75, odd: ['echo', 'roll'] }, { id: 'yy', age: 8, weight: 0.85, odd: ['wind', 'steps'] }];
export const ALL = CHILDREN.length;
/** A real child looks like it eight times in ten where it has a habit. */
export const HABIT = 0.8;

/** first: the stops on the way up. left, right: the two ways after the fork; without right there is no fork. */
export interface Night { first: Test[]; left: Test[]; right?: Test[]; oil: number; shows: number; chance: number; rain?: boolean; twins?: boolean; echoes?: boolean; learns?: boolean; split?: boolean; extra?: number; sight?: number; ban?: Test[]; back?: boolean; still?: boolean }
export const NIGHTS: Night[] = [
  { first: ['bridge', 'pond'], left: ['wind', 'bridge', 'steps', 'pond'], oil: 6, shows: 0.94, chance: 0.01 },
  { first: ['bridge', 'bridge'], left: ['pond', 'bridge', 'wind', 'mud'], oil: 6, shows: 0.88, chance: 0.015 },
  { first: ['pond', 'bridge'], left: ['pond', 'pond', 'dog', 'mud'], right: ['wind', 'steps', 'bridge', 'echo'], oil: 6, shows: 0.82, chance: 0.02 },
  { first: ['sweet', 'bridge'], left: ['dog', 'sweet', 'pond', 'steps'], right: ['ask', 'wind', 'mud', 'sweet'], oil: 6, shows: 0.76, chance: 0.025 },
  { first: ['ask', 'bridge'], left: ['echo', 'pond', 'ask', 'sweet'], right: ['dog', 'steps', 'wind', 'mud'], oil: 6, shows: 0.68, chance: 0.03, twins: true },
  { first: ['steps', 'bridge'], left: ['echo', 'ask', 'dog', 'echo', 'sweet'], right: ['wind', 'steps', 'bridge', 'ask', 'dog'], oil: 7, shows: 0.62, chance: 0.035, rain: true },
  { first: ['echo', 'ask'], left: ['echo', 'mud', 'pond', 'echo', 'dog'], right: ['steps', 'ask', 'bridge', 'wind', 'sweet'], oil: 7, shows: 0.56, chance: 0.04, echoes: true },
  { first: ['bridge', 'dog'], left: ['pond', 'ask', 'steps', 'mud', 'sweet'], right: ['echo', 'wind', 'bridge', 'dog', 'ask'], oil: 7, shows: 0.5, chance: 0.045, learns: true },
  { first: ['steps', 'ask'], left: ['bridge', 'echo', 'sweet', 'mud', 'pond'], right: ['dog', 'wind', 'ask', 'steps', 'pond'], oil: 7, shows: 0.44, chance: 0.05, split: true }];
export const LAST = 9;

export type Tool = 'oil' | 'book' | 'candy' | 'bell' | 'torch';
export const TOOLS: Record<Tool, { cost: number[]; from: number }> = { oil: { cost: [40, 90, 160, 260], from: 1 }, book: { cost: [50, 120], from: 2 }, candy: { cost: [60, 130], from: 3 }, bell: { cost: [80, 170], from: 4 }, torch: { cost: [140, 280], from: 6 } };
export type Kit = Record<Tool, number>;
export const bare = (): Kit => ({ oil: 0, book: 0, candy: 0, bell: 0, torch: 0 });
/** How many children stand in the light at one stop. */
export const LIGHT = [7, 8, 9], BELL = [0, 0.22, 0.44];
export const pay = (night: number, right: boolean): number => (right ? 50 + 22 * night : 22 + 9 * night);

export const rng = (seed: number): (() => number) => { let s = (seed * 2654435761) >>> 0 || 1; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
export const shuffle = <V>(list: V[], r: () => number): V[] => { const a = list.slice(); for (let i = a.length - 1; i > 0; i--) { const k = Math.floor(r() * (i + 1)); [a[i], a[k]] = [a[k], a[i]]; } return a; };

/** One evening. line: who walks behind the teacher, first to last, as numbers of children. fake: the faces it wears; those children lie at home in bed. */
export interface Evening { night: Night; seed: number; line: number[]; fake: number[]; /** every stop of the evening with what each child does there: true looks strange */ stops: Stop[]; right: Stop[]; parts: [number[], number[]] | null }
export interface Stop { test: Test; odd: Record<number, boolean> }
/** Points for "it is this one" when a stop looked strange or did not. habit: the player knows that this child often looks so there. */
export const points = (night: Night, odd: boolean, habit: boolean, book: number): number => { const c = night.chance * (book ? 0.8 ** book : 1), real = habit ? HABIT : Math.max(0.01, c + 0.06), it = Math.max(0.06, night.shows); return odd ? Math.log2(it / real) : Math.log2((1 - it) / (1 - real)); };
export const habit = (child: number, test: Test): boolean => CHILDREN[child].odd.includes(test);
const act = (n: Night, test: Test, line: number[], fake: number[], r: () => number, blocked: Test | null, book: number): Stop => { const odd: Record<number, boolean> = {}; for (const c of line) { const p = fake.includes(c) ? (test === blocked ? 0.03 : n.shows) : habit(c, test) ? HABIT : n.chance * 0.8 ** book; odd[c] = r() < p; } return { test, odd }; };
/** All that can be known on one way, for somebody who knows every child and sees everybody. */
const lead = (e: Evening, stops: Stop[]): number => { if (!e.fake.length) return 9; const sum = e.line.map((c) => stops.reduce((a, s) => a + points(e.night, s.odd[c], habit(c, s.test), 2), 0)), best = (list: number[]): number => list.reduce((a, b) => Math.max(a, b), -99), low = e.line.reduce((a, c, i) => (e.fake.includes(c) ? Math.min(a, sum[i]) : a), 99); return low - best(e.line.map((c, i) => (e.fake.includes(c) ? -99 : sum[i]))); };
/** Deals an evening. It is dealt again until both ways give it away to somebody who knows the children well. */
export function evening(night: Night, seed: number, blocked: Test | null = null, book = 0): Evening {
  for (let k = 0; ; k++) {
    const r = rng(seed * 131 + k * 7 + 3), order = shuffle(CHILDREN.map((_c, i) => i), r), extra = night.extra ?? 1, line = shuffle(order.slice(0, 12 + extra), r), fake = order.slice(12, 12 + extra), b = night.learns ? blocked : null, use = night.ban ? (t: Test): boolean => !night.ban!.includes(t) : (): boolean => true;
    // Two roll calls are thrown at the start, so that the first one is already part of the check.
    const make = (list: Test[]): Stop[] => list.filter(use).map((t) => act(night, t, line, fake, r, b, book)), first = make(night.first), left = make(night.left), right = make(night.right ?? night.left), half = shuffle(line, r), parts: Evening['parts'] = night.split ? [half.slice(0, 7), half.slice(7)] : null;
    const e: Evening = { night, seed, line, fake, stops: [...first, ...left], right: [...first, ...right], parts }; if (k > 300 || (lead(e, e.stops) >= 2 && lead(e, e.right) >= 2)) return e;
  }
}
/** Roll calls can be made at any time; each one is thrown anew. */
export const callRoll = (e: Evening, r: () => number, blocked: Test | null, book: number): Stop => act(e.night, 'roll', e.line, e.fake, r, e.night.learns ? blocked : null, book);

// ───────── The last night: thirteen traces at eight places, one of them belongs to nobody ─────────

export const PLACES: Test[] = ['bridge', 'pond', 'sweet', 'wind', 'mud', 'echo', 'steps', 'roll'];
/** kind 0: an ordinary trace. 1, 2: the trace of a child with a habit here. 9: its own. */
export interface Trace { child: number; kind: number }
export function traces(place: number, seed: number): Trace[] { const r = rng(seed * 17 + place * 31 + 5), t = PLACES[place], with2 = CHILDREN.map((_c, i) => i).filter((i) => habit(i, t)).slice(0, 4), rest = shuffle(CHILDREN.map((_c, i) => i).filter((i) => !with2.includes(i)), r).slice(0, 12 - with2.length), list: Trace[] = [...with2.map((child, i) => ({ child, kind: 1 + (i % 2) })), ...rest.map((child) => ({ child, kind: 0 }))]; const out = shuffle(list, r); out.splice(Math.floor(r() * 13), 0, { child: -1, kind: 9 }); return out; }

// ───────── After the end: other teachers' nights ─────────

/** What was different in the nights of the teachers before. */
export const BOOKS: Night[] = ([
  [['bridge', 'pond'], ['wind', 'steps', 'mud'], {}], [['sweet', 'dog'], ['pond', 'echo', 'bridge'], { sight: 4 }], [['steps', 'wind'], ['ask', 'mud', 'dog'], { extra: 0 }], [['bridge', 'echo'], ['sweet', 'pond', 'steps'], { extra: 2, oil: 8 }],
  [['ask', 'ask'], ['ask', 'echo', 'sweet'], { ban: ['roll'] }], [['mud', 'mud'], ['dog', 'mud', 'wind'], { rain: false }], [['wind', 'wind'], ['wind', 'steps', 'bridge'], { sight: 5 }], [['pond', 'sweet'], ['dog', 'ask', 'pond'], { extra: 2, oil: 8 }],
  [['echo', 'steps'], ['bridge', 'ask', 'echo'], { rain: true }], [['dog', 'dog'], ['dog', 'sweet', 'steps'], {}], [['bridge', 'mud'], ['pond', 'wind', 'ask'], { extra: 0 }], [['steps', 'steps'], ['echo', 'bridge', 'dog'], { sight: 4, oil: 8 }],
  [['sweet', 'pond'], ['mud', 'ask', 'wind'], { ban: ['roll', 'ask'] }], [['ask', 'echo'], ['steps', 'dog', 'bridge'], { rain: true }], [['wind', 'bridge'], ['pond', 'sweet', 'echo'], { extra: 2, oil: 8 }], [['mud', 'dog'], ['ask', 'steps', 'pond'], { twins: true }],
  [['echo', 'echo'], ['wind', 'echo', 'sweet'], { echoes: true }], [['pond', 'steps'], ['bridge', 'mud', 'dog'], { oil: 4, sight: 9 }], [['sweet', 'ask'], ['wind', 'pond', 'mud'], { extra: 0, rain: false }], [['bridge', 'wind'], ['dog', 'echo', 'ask'], { sight: 5, oil: 8 }],
  [['steps', 'mud'], ['sweet', 'wind', 'bridge'], { extra: 2, oil: 8 }], [['dog', 'ask'], ['pond', 'steps', 'echo'], { ban: ['roll'] }], [['pond', 'wind'], ['bridge', 'sweet', 'steps'], { oil: 5 }], [['ask', 'bridge'], ['mud', 'echo', 'dog'], { extra: 0, oil: 7 }]] as [Test[], Test[], Partial<Night>][])
  .map(([first, left, more], i) => ({ first, left, oil: 6, shows: 0.86 - i * 0.008, chance: 0.02 + i * 0.001, ...more }));
/** A free evening out of all sixteen children, for people who have read every book. */
export const free = (streak: number, seed: number): Night => { const r = rng(seed * 7 + 1), pool = shuffle(TESTS.filter((t) => t !== 'roll'), r); return { first: pool.slice(0, 2), left: pool.slice(2, 5), right: pool.slice(5, 8), oil: 6, shows: Math.max(0.45, 0.85 - streak * 0.03), chance: Math.min(0.05, 0.02 + streak * 0.003), extra: r() < 0.16 ? 0 : r() < 0.18 ? 2 : 1 }; };
