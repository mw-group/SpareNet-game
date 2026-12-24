// The Hearsay Atlas, the rules without any drawing. check.mjs proves every isle with them.
//
// An isle is a small grid of ground. Marks (mill, well ...) stand on it, one to a place, each only on ground that suits it; the pier is known.
// People say how two marks lie to each other. A certain number of them misremember: at least one of their sentences is false, everybody
// else's are all true. Exactly one arrangement fits. The player lays patches where the marks may be and walks there to see.

export type Ground = 'p' | 'h' | 'r' | 'w' | 's';
/** Loosely east, west, south, north; exactly north or east (same column, same row); so many steps away (1: next to it). */
export type Rel = 'e' | 'w' | 's' | 'n' | 'N' | 'E' | '1' | '2' | '3' | '4';
export const MARKS = { pier: 's', ferry: 'rs', mill: 'h', orchard: 'pw', well: 'p', kiln: 'wh', bridge: 'r', light: 'sh', bell: 'ph', inn: 'p', tea: 'pw', statue: 'hw' } satisfies Record<string, string>;
export type Mark = keyof typeof MARKS;
export const ALL = Object.keys(MARKS) as Mark[];
export type Who = 'boatman' | 'tea' | 'shepherd' | 'post' | 'mender' | 'school' | 'keeper' | 'watch' | 'master';
export type Claim = [Mark, Rel, Mark];
export interface Folk { who: Who; off?: boolean; says: Claim[] }
export interface Isle { land: string[]; spots: Partial<Record<Mark, number>>; folk: Folk[]; days: number }

export const wide = (o: Isle): number => o.land[0].length;
export const ground = (o: Isle, c: number): Ground => o.land[Math.floor(c / wide(o))][c % wide(o)] as Ground;
export const size = (o: Isle): number => o.land.length * wide(o);
export const wrong = (o: Isle): number => o.folk.filter((f) => f.off).length;
export const marks = (o: Isle): Mark[] => (Object.keys(o.spots) as Mark[]).filter((m) => m !== 'pier');
/** The pier lies in the sea, only once in a river (the isle with the river in its middle and the pages like it). */
export const fits = (o: Isle, m: Mark, c: number): boolean => MARKS[m].includes(ground(o, c)) && c !== o.spots.pier;

export function holds(rel: Rel, a: number, b: number, w: number): boolean {
  const dx = a % w - b % w, dy = Math.floor(b / w) - Math.floor(a / w), d = Math.abs(dx) + Math.abs(dy);
  switch (rel) { case 'e': return dx > 0; case 'w': return dx < 0; case 'n': return dy > 0; case 's': return dy < 0; case 'N': return dx === 0 && dy > 0; case 'E': return dy === 0 && dx > 0; default: return d === Number(rel); }
}
/** true, false, or null when one of the two is not on the map. */
export function judge(o: Isle, c: Claim, at: Partial<Record<Mark, number>>): boolean | null { const a = at[c[0]], b = at[c[2]]; return a === undefined || b === undefined ? null : holds(c[1], a, b, wide(o)); }

/** All arrangements in which exactly `n` people misremember, up to `most`. */
export function solve(o: Isle, n: number, most = 2, known: Partial<Record<Mark, number>> = {}): Partial<Record<Mark, number>>[] {
  const out: Partial<Record<Mark, number>>[] = [], w = wide(o), all = marks(o), N = o.folk.length, places = Object.fromEntries(all.map((m) => [m, known[m] !== undefined ? [known[m]!] : Array.from({ length: size(o) }, (_, c) => c).filter((c) => fits(o, m, c))])) as Record<Mark, number[]>;
  const crowd = (from: number, left: number, off: number[]): void => {
    if (out.length >= most) return;
    if (!left) { search(off); return; }
    for (let i = from; i <= N - left; i++) crowd(i + 1, left - 1, [...off, i]);
  };
  const search = (off: number[]): void => {
    const rules = o.folk.flatMap((f, i) => off.includes(i) ? [] : f.says), at: Partial<Record<Mark, number>> = { pier: o.spots.pier }, dom = { ...places, pier: [o.spots.pier!] } as Record<Mark, number[]>;
    // First narrow the places by every rule, again and again, until nothing changes.
    for (let again = true; again;) { again = false; for (const [a, r, b] of rules) { const x = dom[a].filter((p) => dom[b].some((q) => p !== q && holds(r, p, q, w))), y = dom[b].filter((q) => x.some((p) => p !== q && holds(r, p, q, w))); if (!x.length || !y.length) return; if (x.length < dom[a].length || y.length < dom[b].length) { dom[a] = x; dom[b] = y; again = true; } } }
    const order = [...all].sort((a, b) => dom[a].length - dom[b].length), used = new Set<number>([o.spots.pier!]);
    const place = (k: number): void => {
      if (out.length >= most) return;
      if (k === order.length) { if (off.every((i) => o.folk[i].says.some(([a, r, b]) => !holds(r, at[a]!, at[b]!, w)))) out.push({ ...at }); return; }
      const m = order[k]; for (const c of dom[m]) { if (used.has(c)) continue; at[m] = c; if (rules.every((v) => (v[0] !== m && v[2] !== m) || judge(o, v, at) !== false)) { used.add(c); place(k + 1); used.delete(c); } delete at[m]; if (out.length >= most) return; }
    };
    place(0);
  };
  crowd(0, n, []); return out;
}

// ───────── what is carried ─────────

export type Thing = 'shoes' | 'snack' | 'glass' | 'boat' | 'pocket' | 'dyes';
export const THINGS: Record<Thing, number> = { snack: 4, shoes: 5, glass: 6, pocket: 6, dyes: 5, boat: 8 };
export const PAY = 3, EXTRA = 1, PAGE_PAY = 2, FRILL = 3, FRILLS = 12;
/** Pages of the second book open after this many isles. */
export const BOOK2 = 6;

// ───────── walking ─────────

/** What the player knows of a place: 1 empty, 2 there is something, 3 seen clearly. */
export interface Trip { day: number; steps: number; at: number; out: boolean; laid: Partial<Record<Mark, number>>; seen: Record<number, 1 | 2 | 3>; found: Mark[]; doubt: number[]; guess: number[] | null; with: Thing[]; asked: number; sure: number; way: number[]; done: boolean }
export const DAY = 10;
export const steps = (t: Trip): number => t.with.includes('shoes') ? DAY + 2 : DAY;
export const begin = (o: Isle, items: Thing[]): Trip => { const t: Trip = { day: 1, steps: DAY, at: o.spots.pier!, out: false, laid: {}, seen: { [o.spots.pier!]: 3 }, found: [], doubt: [], guess: null, with: items, asked: -1, sure: -1, way: [], done: false }; t.steps = steps(t); return t; };
export const cost = (o: Isle, t: Trip, c: number): number => 'sr'.includes(ground(o, c)) && !t.with.includes('boat') ? 2 : 1;
export function beside(o: Isle, c: number): number[] { const w = wide(o), n = size(o), out: number[] = []; if (c % w) out.push(c - 1); if (c % w < w - 1) out.push(c + 1); if (c >= w) out.push(c - w); if (c + w < n) out.push(c + w); return out; }
/** The cheapest way from where one stands to every place: what it costs and where one comes from. */
export function ways(o: Isle, t: Trip, from = t.at): { cost: number[]; back: number[] } {
  const n = size(o), far = Array(n).fill(1e9) as number[], back = Array(n).fill(-1) as number[], todo = new Set([from]); far[from] = 0;
  while (todo.size) { let b = -1; for (const c of todo) if (b < 0 || far[c] < far[b]) b = c; todo.delete(b); for (const c of beside(o, b)) { const v = far[b] + cost(o, t, c); if (v < far[c]) { far[c] = v; back[c] = b; todo.add(c); } } }
  return { cost: far, back: back };
}
export const path = (o: Isle, t: Trip, to: number): number[] => { const { cost: far, back } = ways(o, t), out: number[] = []; if (far[to] > t.steps) return []; for (let c = to; c !== t.at && c >= 0; c = back[c]) out.unshift(c); return out; };

export const markAt = (o: Isle, c: number): Mark | null => (Object.keys(o.spots) as Mark[]).find((m) => o.spots[m] === c) ?? null;
export interface Sight { cell: number; right: Mark | null; back: Mark | null; here: Mark | null; vague: boolean }
/** Looks at a place: with a patch on it one sees clearly, without one only whether something is there. */
export function look(o: Isle, t: Trip, c: number): Sight | null {
  if (t.seen[c] === 3 || t.seen[c] === 1) return null;
  const here = markAt(o, c), laid = (Object.keys(t.laid) as Mark[]).find((m) => t.laid[m] === c && !t.found.includes(m)) ?? null;
  if (!laid) { if (t.seen[c] === 2) return null; t.seen[c] = here ? 2 : 1; return { cell: c, right: null, back: null, here: null, vague: !!here }; }
  t.seen[c] = here ? 3 : 1; const right = laid === here ? laid : null;
  if (!right) delete t.laid[laid];
  if (here) { t.laid[here] = c; if (!t.found.includes(here)) t.found.push(here); }
  if (t.found.length === marks(o).length) t.done = true;
  return { cell: c, right: right, back: right ? null : laid, here: here, vague: false };
}
/** One step to a neighbour, and everything that is seen there. */
export function step(o: Isle, t: Trip, c: number): Sight[] {
  t.steps -= cost(o, t, c); t.at = c; t.way.push(c); const out: Sight[] = [], see = (v: number): void => { const s = look(o, t, v); if (s) out.push(s); };
  see(c); if (t.with.includes('glass') && ground(o, c) === 'h') for (const v of beside(o, c)) see(v);
  return out;
}
export function setOut(o: Isle, t: Trip, from = o.spots.pier!): Sight[] { t.out = true; t.at = from; t.way = [from]; t.steps = steps(t); t.guess ??= [...t.doubt].sort((a, b) => a - b); return from === o.spots.pier ? [] : step0(o, t, from); }
const step0 = (o: Isle, t: Trip, c: number): Sight[] => { const s = look(o, t, c); return s ? [s] : []; };
export function home(o: Isle, t: Trip): void { t.out = false; t.day++; t.at = o.spots.pier!; t.way = []; t.steps = steps(t); }
export const guessed = (o: Isle, t: Trip): boolean => wrong(o) > 0 && !!t.guess && t.guess.length === wrong(o) && t.guess.every((i) => o.folk[i].off);
/** Whose words clash with what lies on the map now, and whose are proven false by what has been seen. */
export function clash(o: Isle, t: Trip): { cracked: number[]; proven: number[] } {
  const seen: Partial<Record<Mark, number>> = { pier: o.spots.pier }; for (const m of t.found) seen[m] = o.spots[m]; const at = { pier: o.spots.pier, ...t.laid };
  const has = (p: Partial<Record<Mark, number>>): number[] => o.folk.flatMap((f, i) => f.says.some((c) => judge(o, c, p) === false) ? [i] : []);
  return { cracked: has(at), proven: has(seen) };
}
/** The one sentence somebody asked twice is sure of: the first true one. */
export const surest = (o: Isle, i: number): number => o.folk[i].says.findIndex((c) => judge(o, c, o.spots) === true);

// ───────── nameless pages ─────────

/** 0 only how far, 1 the pier in the middle, 2 two with the same false word, 3 only directions, 4 everybody about one place only. */
/** 5: one of each way of talking, three people wrong: the isle in the middle. */
export type Kind = 0 | 1 | 2 | 3 | 4 | 5;
export function dice(seed: number): () => number { let s = seed >>> 0 || 1; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const FOLK: Who[] = ['boatman', 'tea', 'shepherd', 'post', 'mender', 'school', 'keeper', 'watch'];
/** One try to make a page; null when it has not exactly one answer. `n`: marks besides the pier, and people. */
export function draw(kind: Kind, n: number, off: number, seed: number): Isle | null {
  const r = dice(seed), pick = <T>(a: readonly T[]): T => a[Math.floor(r() * a.length)], mixed = <T>(a: readonly T[]): T[] => { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; }, W = 6;
  const land = Array.from({ length: W }, () => Array.from({ length: W }, () => pick(['p', 'h', 'w'] as const) as Ground)), side = Math.floor(r() * 4), cell = (u: number, v: number): [number, number] => side === 0 ? [v, u] : side === 1 ? [W - 1 - v, u] : side === 2 ? [u, v] : [u, W - 1 - v];
  // The sea along one side, and a river that wanders into it.
  for (let u = 0; u < W; u++) { const [y, x] = cell(u, 0); land[y][x] = 's'; }
  let u = 1 + Math.floor(r() * 4); for (let v = 1; v < W; v++) { const [y, x] = cell(u, v); land[y][x] = 'r'; if (r() < 0.45) { u = Math.max(0, Math.min(W - 1, u + (r() < 0.5 ? 1 : -1))); const [b, a] = cell(u, v); land[b][a] = 'r'; } }
  const o: Isle = { land: land.map((l) => l.join('')), spots: {}, folk: [], days: 0 }, cells = Array.from({ length: W * W }, (_, i) => i), inner = cells.filter((c) => ground(o, c) === 'r' && c % W > 0 && c % W < 5 && c >= W && c < 30);
  const pier = pick(kind === 1 ? inner : cells.filter((c) => ground(o, c) === 's')); if (pier === undefined) return null; o.spots.pier = pier;
  const kinds = mixed(ALL.filter((m) => m !== 'pier')).slice(0, n), used = new Set([pier]);
  for (const m of kinds) { const free = cells.filter((c) => fits(o, m, c) && !used.has(c)); if (!free.length) return null; const c = pick(free); used.add(c); o.spots[m] = c; }
  const t = begin(o, []), far = ways(o, t).cost; if (kinds.some((m) => far[o.spots[m]!] > DAY)) return null;
  const near: Rel[] = ['1', '2', '3', '4'], ways4: Rel[] = ['e', 'w', 's', 'n', 'N', 'E', 'N', 'E', 'N', 'E'], rels: Rel[] = kind === 0 ? near : kind === 3 ? ways4 : ['e', 'w', 's', 'n', '1', '2', '3', '4', '2', '3', '4', 'N', 'E'], liars = mixed(cells.slice(0, n)).slice(0, off), told = new Set<string>(), every = [...kinds, 'pier' as Mark];
  const claim = (truth: boolean, own?: Mark, only = rels): Claim | null => { for (let i = 0; i < 80; i++) { const a = own ?? pick(kinds), b = pick(every), rel = pick(only); if (a === b) continue; const key = a + rel + b; if (told.has(key) || holds(rel, o.spots[a]!, o.spots[b]!, W) !== truth || !own && told.has([a, b].sort().join())) continue; told.add(key); told.add([a, b].sort().join()); return [a, rel, b]; } return null; };
  const people = mixed(FOLK).slice(0, n), same = kind === 2 ? claim(false) : null;
  for (let i = 0; i < n; i++) { const lie = liars.indexOf(i), own = kind === 4 || kind === 5 && i % 3 === 1 ? kinds[i] : undefined, only = kind !== 5 ? rels : i % 3 === 0 ? near : i % 3 === 2 ? ways4 : rels, says: Claim[] = []; for (let k = 0; k < 3; k++) { const c = lie >= 0 && k === 0 ? (same && lie < 2 ? same : claim(false, own, only)) : claim(true, own, only); if (!c) return null; says.push(c); } o.folk.push({ who: people[i], ...(lie >= 0 ? { off: true } : {}), says: mixed(says) }); }
  if (solve(o, off, 2).length !== 1) return null;
  o.days = Math.min(5, tour(o, []) + 1); return o;
}
export const PAGES: { n: number; off: number }[] = [{ n: 5, off: 1 }, { n: 6, off: 1 }, { n: 7, off: 2 }, { n: 8, off: 3 }];
/** What a page of this kind asks: two with the same false word need two. */
export const offOf = (kind: Kind, page: number): number => kind === 3 ? [1, 1, 1, 2][page] : kind === 2 ? Math.max(2, PAGES[page].off) : PAGES[page].off;

/** How many days it takes to see every mark for somebody who knows where they are. */
export function tour(o: Isle, items: Thing[]): number {
  const t = begin(o, items), all = marks(o).map((m) => o.spots[m]!), n = all.length, starts = items.includes('boat') ? Array.from({ length: size(o) }, (_, c) => c).filter((c) => 'rs'.includes(ground(o, c))) : [o.spots.pier!], max = steps(t);
  const far = all.map((c) => ways(o, t, c).cost), from = all.map((_, i) => Math.min(...starts.map((s) => ways(o, t, s).cost[all[i]]))), back = (i: number, j: number): number => far[i][all[j]];
  // The cheapest order for every set, then the fewest days that cover all of them.
  const best = Array.from({ length: 1 << n }, () => Array(n).fill(1e9) as number[]); for (let i = 0; i < n; i++) best[1 << i][i] = from[i];
  for (let s = 1; s < 1 << n; s++) for (let i = 0; i < n; i++) if (best[s][i] <= max) for (let j = 0; j < n; j++) if (!(s & 1 << j)) best[s | 1 << j][j] = Math.min(best[s | 1 << j][j], best[s][i] + back(i, j));
  const ok = best.map((b, s) => s > 0 && Math.min(...b) <= max), days = Array(1 << n).fill(99) as number[]; days[0] = 0;
  for (let s = 1; s < 1 << n; s++) for (let q = s; q; q = (q - 1) & s) if (ok[q]) days[s] = Math.min(days[s], days[s & ~q] + 1);
  return days[(1 << n) - 1];
}

// ───────── what is kept ─────────

/** The pages after the last one never end: number 0, 1, 2 ... are the same for everybody. `tick` gives time back while searching. */
export async function endless(no: number, tick: () => Promise<void>): Promise<Isle> {
  const kind = no % 5 as Kind, page = [1, 2, 1, 1, 2][kind];
  for (let i = 0; ; i++) { const o = draw(kind, PAGES[page].n, offOf(kind, page), 7000000 + no * 100000 + i); if (o && o.days > 2) return o; if (i % 60 === 59) await tick(); }
}

export interface Result { days: number; guess: boolean; quick: boolean }
export interface Kept { done: (Result | null)[]; pages: (Result | null)[]; last: Result | null; ink: number; own: Thing[]; carry: Thing[]; frills: number; dye: number; trip: { isle: number; t: Trip } | null; more: number; moreIsle: Isle | null; names: Record<number, number>; told: string[] }
export const fresh = (): Kept => ({ done: [], pages: [], last: null, ink: 0, own: [], carry: [], frills: 0, dye: 0, trip: null, more: 0, moreIsle: null, names: {}, told: [] });
