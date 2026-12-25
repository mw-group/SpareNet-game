// The Doorman Won't Say, as numbers: six things to wear, forty rules of the door, fifty evenings, who comes up the steps and which cards lie on the table.
// Proved by check-doors.mjs.

/** Hat, top, trousers, pattern, shoes, hand. */
export type Look = [number, number, number, number, number, number];
/** Hats: 0 none, 1 round, 2 pointed, 3 flower. Colours from dark to light: 0 black, 1 blue, 2 green, 3 red, 4 yellow, 5 white.
 *  Patterns: 0 plain, 1 stripes, 2 dots, 3 checks. Shoes: 0 leather, 1 boots, 2 sandals. Hand: 0 empty, 1 umbrella, 2 fan, 3 bouquet, 4 gloves. */
export const MANY = [4, 6, 6, 4, 3, 5];
export const TOTAL = 8640;
export const ALL: Look[] = Array.from({ length: TOTAL }, (_v, i) => { const o: number[] = []; for (const m of MANY) { o.push(i % m); i = Math.floor(i / m); } return o as Look; });

type Rule = (o: Look) => boolean;
const warm = (c: number): boolean => c === 3 || c === 4, cold = (c: number): boolean => c === 1 || c === 2, grey = (c: number): boolean => c === 0 || c === 5;
const care = (o: Look): number => (o[0] ? 1 : 0) + (o[5] ? 1 : 0) + (o[3] ? 1 : 0);
/** Number 0 is no rule at all. */
export const RULES: Rule[] = [
  () => true,
  (o) => o[0] > 0, (o) => o[5] !== 1, (o) => o[4] === 1, (o) => o[1] === 5, (o) => o[1] !== 0 && o[2] !== 0, (o) => o[5] > 0, (o) => o[3] === 0, (o) => o[4] !== 2,
  (o) => o[1] === o[2], (o) => cold(o[2]), (o) => o[1] === 3 || o[2] === 3, (o) => warm(o[1]), (o) => o[0] === 3 || o[5] === 3, (o) => o[3] === 1 || o[3] === 3, (o) => o[1] !== 5 && o[2] !== 5, (o) => o[0] > 0 || o[5] > 0,
  (o) => !(o[0] > 0 && o[4] === 2), (o) => o[3] === 0 || o[0] > 0, (o) => o[4] !== 1 || o[5] === 0, (o) => (o[1] !== 5 && o[2] !== 5) || o[5] === 4, (o) => (o[0] > 0) !== (o[5] > 0), (o) => o[0] !== 3 || o[5] === 2, (o) => o[3] !== 0 || o[4] === 0, (o) => (o[5] === 1) === (o[4] === 1),
  (o) => (warm(o[1]) && cold(o[2])) || (cold(o[1]) && warm(o[2])), (o) => o[1] !== o[2] || o[3] > 0, (o) => grey(o[1]) || grey(o[2]), (o) => grey(o[1]) !== grey(o[2]), (o) => o[1] > o[2], (o) => (o[3] === 0) === (o[5] === 0), (o) => !cold(o[1]) || o[4] === 1, (o) => !(warm(o[1]) && o[3] === 2),
  (o) => care(o) <= 1, (o) => care(o) === 2, (o) => care(o) === 3, (o) => !((warm(o[1]) && cold(o[2])) || (cold(o[1]) && warm(o[2]))), (o) => o[1] === o[2] || o[0] > 0, (o) => (o[1] === 3 || o[2] === 3) !== (o[5] === 3), (o) => o[0] !== 2 && (o[0] !== 1 || o[5] === 1), (o) => o[2] > o[1],
];
export const lets = (rules: number[], o: Look): boolean => rules.every((r) => RULES[r](o));
export const share = (rules: number[]): number => ALL.filter((o) => lets(rules, o)).length / TOTAL;

/** What each friend will not change: place and choice, twice. */
export const FRIENDS: [number, number][][] = [
  [[0, 3], [1, 3]], [[0, 1], [4, 1]], [[1, 4], [5, 0]], [[5, 1], [2, 1]], [[1, 2], [2, 2]], [[1, 5], [2, 5]], [[1, 0], [5, 4]],
  [[3, 2], [4, 2]], [[5, 2], [2, 5]], [[3, 3], [2, 0]], [[0, 0], [1, 1]], [[5, 3], [4, 1]], [[0, 2], [2, 3]], [[3, 1], [1, 5]],
];
export const stays = (friend: number, place: number): boolean => FRIENDS[friend].some((f) => f[0] === place);
export const could = (friend: number): Look[] => ALL.filter((o) => FRIENDS[friend].every(([p, c]) => o[p] === c));

export interface Night { rules: number[]; friends: number[] }
export const NIGHTS: Night[] = [
  { rules: [1], friends: [2, 3, 4] }, // 1 要戴帽子,
  { rules: [2], friends: [0, 1, 5] }, // 2 不许拿伞,
  { rules: [3], friends: [6, 8, 9] }, // 3 只许穿靴子,
  { rules: [4], friends: [7, 11, 12] }, // 4 上衣要白的,
  { rules: [5], friends: [10, 13, 1] }, // 5 不许穿黑,
  { rules: [6], friends: [0, 4, 5] }, // 6 手里要拿东西,
  { rules: [7], friends: [2, 3, 6] }, // 7 不许有花纹,
  { rules: [8], friends: [8, 9, 10] }, // 8 不许穿凉鞋,
  { rules: [9], friends: [7, 11, 12] }, // 9 上下同色,
  { rules: [10], friends: [0, 1, 13] }, // 10 裤子要冷色,
  { rules: [11], friends: [7, 11, 2] }, // 11 身上要有红,
  { rules: [12], friends: [3, 8, 9] }, // 12 上衣要暖色,
  { rules: [13], friends: [4, 5, 13] }, // 13 要有花（戴花或花束）,
  { rules: [14], friends: [6, 10, 12] }, // 14 要条纹或格子,
  { rules: [15], friends: [1, 7, 11] }, // 15 全身不见白,
  { rules: [16], friends: [2, 10, 4] }, // 16 帽子和手里不能都空,
  { rules: [17], friends: [0, 12, 3] }, // 17 戴帽就不许穿凉鞋,
  { rules: [18], friends: [9, 13, 5] }, // 18 有花纹就要戴帽,
  { rules: [19], friends: [6, 8, 1] }, // 19 穿靴子就不许拿东西,
  { rules: [20], friends: [5, 13, 11] }, // 20 穿白就要戴手套,
  { rules: [21], friends: [4, 7, 9] }, // 21 帽子和手里正好有一样,
  { rules: [22], friends: [0, 2, 3] }, // 22 戴花的要拿扇,
  { rules: [23], friends: [6, 8, 10] }, // 23 素色只许配皮鞋,
  { rules: [24], friends: [12, 3, 0] }, // 24 拿伞的才穿靴子，穿靴子的都拿伞,
  { rules: [25], friends: [2, 10, 12] }, // 25 上下一暖一冷,
  { rules: [26], friends: [4, 5, 1] }, // 26 上下同色就要有花纹,
  { rules: [27], friends: [0, 2, 3] }, // 27 黑白至少占一件,
  { rules: [28], friends: [6, 8, 9] }, // 28 黑白只许占一件,
  { rules: [29], friends: [13, 1, 7] }, // 29 上衣比裤子浅,
  { rules: [30], friends: [0, 4, 5] }, // 30 素色要空手，花纹要拿东西,
  { rules: [31], friends: [4, 8, 9] }, // 31 冷色上衣要配靴子,
  { rules: [32], friends: [7, 0, 2] }, // 32 暖色上衣不许有点子,
  { rules: [33], friends: [5, 4, 6] }, // 33 讲究最多一样,
  { rules: [34], friends: [5, 13, 4] }, // 34 讲究正好两样,
  { rules: [35], friends: [5, 3, 6] }, // 35 三样讲究都要有,
  { rules: [36], friends: [1, 7, 11] }, // 36 不许冷暖相撞,
  { rules: [37], friends: [9, 11, 13] }, // 37 上下不同色就要戴帽,
  { rules: [38], friends: [12, 1, 7] }, // 38 红色和花束正好有一种,
  { rules: [39], friends: [2, 6, 8] }, // 39 尖帽不进，圆帽要拿伞,
  { rules: [40], friends: [11, 12, 10] }, // 40 裤子比上衣浅,
  { rules: [1, 8], friends: [3, 9, 13] }, // 41 第 1 条加第 8 条,
  { rules: [5, 6], friends: [10, 12, 11] }, // 42 第 5 条加第 6 条,
  { rules: [9, 13], friends: [4, 5, 0] }, // 43 第 9 条加第 13 条,
  { rules: [10, 16], friends: [2, 10, 7] }, // 44 第 10 条加第 16 条,
  { rules: [17, 5], friends: [12, 3, 8] }, // 45 第 17 条加第 5 条,
  { rules: [21, 12], friends: [9, 11, 1] }, // 46 第 21 条加第 12 条,
  { rules: [24, 11], friends: [6, 13, 7] }, // 47 第 24 条加第 11 条,
  { rules: [29, 14], friends: [2, 3, 0] }, // 48 第 29 条加第 14 条,
  { rules: [31, 18], friends: [4, 9, 8] }, // 49 第 31 条加第 18 条,
  { rules: [34, 27], friends: [5, 6, 13] }, // 50 第 34 条加第 27 条
];
/** First night of each street, and one past the last. */
export const STREETS = [0, 8, 16, 24, 32, 40, 50];
export const streetOf = (n: number): number => STREETS.findIndex((_s, i) => n < STREETS[i + 1]);
/** A street opens when five doors of the one before have opened. */
export const free = (done: boolean[], n: number): boolean => { const s = streetOf(n); if (!s) return n === 0 || !!done[n - 1] || !!done[n] || done.slice(0, 8).filter(Boolean).length >= n; return Array.from({ length: s }, (_v, i) => done.slice(STREETS[i], STREETS[i + 1]).filter(Boolean).length >= 5).every(Boolean); };

/** A small generator of chance, so that an evening can be kept and gone on with. */
export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const pick = <A>(l: A[], roll: () => number): A => l[Math.floor(roll() * l.length)];
export const apart = (a: Look, b: Look): number[] => a.map((_v, i) => i).filter((i) => a[i] !== b[i]);

/** Everything the doorman might mean: single rules, and for two at once the pairs of the castle and pairs with one half right. */
const known = new Map<string, number[][]>();
export function ideas(rules: number[]): number[][] { const k = rules.join(); let v = known.get(k); if (!v) { v = think(rules); known.set(k, v); } return v; }
function think(rules: number[]): number[][] {
  const one = RULES.map((_r, i) => [i]).slice(1); if (rules.length < 2) return one;
  const two = NIGHTS.filter((n) => n.rules.length > 1).map((n) => n.rules), near: number[][] = [];
  for (const r of rules) for (let q = 1; q < RULES.length; q++) if (!rules.includes(q)) { const w = share([r, q]); if (w > 0.04 && w < 0.9) near.push([r, q]); }
  return [...one, ...two.filter((t) => t.join() !== rules.join()), ...near, rules];
}
export interface Guest { look: Look; ok: boolean; who: number }
/** The next one up the steps: in and out by turns, and of four chance looks the one that tells most apart. `want` is what the telescope asked for. */
export function next(rules: number[], seen: Guest[], roll: () => number, want?: [number, number]): Look {
  const ok = seen.length ? !seen[seen.length - 1].ok : true;
  if (!want && seen.length === 1) { const near = near1(seen[0].look).filter((o) => !lets(rules, o)); if (near.length) return pick(near, roll); }
  const left = ideas(rules).filter((h) => seen.every((g) => lets(h, g.look) === g.ok)), pool = ALL.filter((o) => (want ? o[want[0]] === want[1] : lets(rules, o) === ok) && !seen.some((g) => !apart(g.look, o).length));
  if (!pool.length) return pick(ALL, roll);
  let best = pick(pool, roll), top = -1;
  for (let i = 0; i < 4; i++) { const o = pick(pool, roll), a = left.filter((h) => lets(h, o)).length, v = Math.min(a, left.length - a); if (v > top) { top = v; best = o; } }
  return best;
}
const near1 = (o: Look): Look[] => { const out: Look[] = []; o.forEach((v, p) => { for (let c = 0; c < MANY[p]; c++) if (c !== v) { const q = o.slice() as Look; q[p] = c; out.push(q); } }); return out; };
/** The first three: somebody gets in, somebody who differs in one thing does not, and one more; together they leave at least three cards possible. */
export function opening(rules: number[], roll: () => number, first = false): Guest[] {
  let best: Guest[] = [], most = -1;
  for (let i = 0; i < 240 && most < 3; i++) { const g = three(rules, roll, first && i === 0), n = cards(rules, g, dice(i)).length; if (n > most) { most = n; best = g; } if (first && i === 0) break; }
  return best;
}
function three(rules: number[], roll: () => number, first: boolean): Guest[] {
  if (first) { const a: Look = [1, 1, 5, 0, 0, 0], b: Look = [0, 1, 5, 0, 0, 0], c: Look = [2, 4, 2, 1, 0, 0]; return [a, b, c].map((o, i) => ({ look: o, ok: lets(rules, o), who: i })); }
  const inside = ALL.filter((o) => lets(rules, o)); let a = pick(inside, roll);
  for (let i = 0; i < 400 && !near1(a).some((o) => !lets(rules, o)); i++) a = pick(inside, roll);
  const seen: Guest[] = [{ look: a, ok: true, who: Math.floor(roll() * 8) }];
  while (seen.length < 3) { const o = seen.length === 1 ? next(rules, seen, roll) : pick(ALL.filter((q) => apart(q, seen[0].look).length > 2), roll); seen.push({ look: o, ok: lets(rules, o), who: (seen[seen.length - 1].who + 1 + Math.floor(roll() * 6)) % 8 }); }
  return seen;
}
/** Three cards: the true one and two that agree with the first three guests, but judge a fifth of all looks otherwise. */
export function cards(rules: number[], seen: Guest[], roll: () => number): number[][] {
  const mine = ALL.map((o) => lets(rules, o)), far = (h: number[]): number => { let d = 0; for (let i = 0; i < TOTAL; i += 3) if (lets(h, ALL[i]) !== mine[i]) d++; return (d * 3) / TOTAL; };
  const fits = ideas(rules).filter((h) => h.join() !== rules.join() && (rules.length < 2 || h.length === 2) && seen.slice(0, 3).every((g) => lets(h, g.look) === g.ok) && far(h) >= 0.2), out: number[][] = [];
  while (out.length < 2 && fits.length) { const h = fits.splice(Math.floor(roll() * fits.length), 1)[0]; if (!out.some((q) => ALL.every((o, i) => i % 7 || lets(q, o) === lets(h, o)))) out.push(h); }
  out.splice(Math.floor(roll() * (out.length + 1)), 0, rules); return out;
}
/** What a friend wears at first: her own two things, the rest by chance, and if possible not good enough. */
export function morning(friend: number, rules: number[], roll: () => number): Look { const c = could(friend); for (let i = 0; i < 60; i++) { const o = pick(c, roll); if (!lets(rules, o)) return o.slice() as Look; } return pick(c, roll).slice() as Look; }
/** The smallest change that lets this friend in: the places to change. */
export function help(friend: number, look: Look, rules: number[]): number[] { let best: number[] = [0, 1, 2, 3, 4, 5]; for (const o of could(friend)) if (lets(rules, o)) { const d = apart(o, look); if (d.length < best.length) best = d; } return best; }

// ───────── Buttons, shop, codes ─────────

export type Ware = 'folder' | 'runner' | 'glass' | 'lamps' | 'boxes' | 'lion' | 'fountain' | 'cat' | 'sign' | 'fire' | 'uniform';
export const SHOP: { id: Ware; price: number; after: number }[] = [
  { id: 'folder', price: 12, after: 3 }, { id: 'runner', price: 18, after: 8 }, { id: 'glass', price: 20, after: 14 }, { id: 'lamps', price: 16, after: 5 }, { id: 'boxes', price: 16, after: 10 }, { id: 'cat', price: 18, after: 16 },
  { id: 'lion', price: 18, after: 21 }, { id: 'sign', price: 18, after: 26 }, { id: 'fountain', price: 20, after: 31 }, { id: 'fire', price: 20, after: 36 }, { id: 'uniform', price: 20, after: 40 },
];
export const FEW = 7;
const LETTERS = 'BCDFGHJKLMNPQRSTVWXZ';
/** Four letters for one or two rules; the last one catches a slip of the pen. */
export function toCode(rules: number[]): string { const v = rules[0] * 41 + (rules[1] ?? 0), d = [Math.floor(v / 400), Math.floor(v / 20) % 20, v % 20]; d.push((d[0] * 3 + d[1] * 7 + d[2] * 11 + 5) % 20); return d.map((i) => LETTERS[i]).join(''); }
export function fromCode(code: string): number[] | null { const d = [...code].map((c) => LETTERS.indexOf(c)); if (d.length !== 4 || d.some((v) => v < 0) || (d[0] * 3 + d[1] * 7 + d[2] * 11 + 5) % 20 !== d[3]) return null; const v = d[0] * 400 + d[1] * 20 + d[2], a = Math.floor(v / 41), b = v % 41; return a < 1 || a > 40 ? null : b ? [a, b] : [a]; }
export { LETTERS };
/** An evening for any rules: three friends who can get in, or null. */
export function evening(rules: number[], roll: () => number): Night | null {
  const w = share(rules); if (w < 0.05 || w > 0.9) return null;
  const list = FRIENDS.map((_f, i) => i).filter((f) => could(f).some((o) => lets(rules, o))), out: number[] = [];
  while (out.length < 3 && list.length) out.push(list.splice(Math.floor(roll() * list.length), 1)[0]);
  return out.length === 3 ? { rules: rules, friends: out } : null;
}
