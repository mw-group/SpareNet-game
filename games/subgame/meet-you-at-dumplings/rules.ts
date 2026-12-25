// The night market without any drawing: five stalls, what everybody says, where everybody goes, and who eats how much.

export type Rng = () => number;
export function rng(seed: number): Rng { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const pick = <A>(r: Rng, list: readonly A[]): A => list[Math.floor(r() * list.length)];

// ───────── Stalls ─────────

/** 0 dumplings, 1 noodles, 2 sweet soup: shared. 3 the pot: needs three. 4 the sweet potato: for one alone. */
export type Stall = 0 | 1 | 2 | 3 | 4;
export const STALLS: Stall[] = [0, 1, 2, 3, 4];
export const RANGE: [number, number, number][] = [[8, 14, 20], [5, 10, 15], [4, 8, 12], [4, 6, 8], [5, 8, 11]];
export const ROUNDS = 8, WORD = 2;

export type Tool = 'book' | 'bowl' | 'stool';
export type Kit = Record<Tool, number>;
export const TOOLS: Tool[] = ['book', 'bowl', 'stool'];
export const PRICE: Record<Tool, [number, number]> = { book: [60, 150], bowl: [70, 200], stool: [90, 170] };
/** From which night on a tool can be bought. */
export const FROM: Record<Tool, number> = { book: 2, bowl: 1, stool: 4 };
export const bare = (): Kit => ({ book: 0, bowl: 0, stool: 0 });

/** What somebody gets at a stall with `there` people, himself included. `again`: was here in the last round, too. `lead`: the helper with the stool is among them. */
export function share(s: Stall, food: number, there: number, again: boolean, kit: Kit | null = null, lead = !!kit?.stool): number {
  let n = 0;
  if (s < 3) n = Math.floor(food / there);
  else if (s === 3) { const open = there >= (lead ? 2 : 3); n = open ? food + (kit?.stool ? 2 : 0) : 1; }
  else n = there === 1 ? food : kit && kit.stool > 1 && there === 2 ? Math.floor(food / 2) : 0;
  if (again) n = Math.floor(n / 2);
  if (kit?.bowl && n >= (kit.bowl > 1 ? 6 : 8)) n++;
  return n;
}

// ───────── Habits ─────────

/** One evening. Seat 0 is always the player at this device. */
export interface Table { t: number; food: number[]; said: Stall[][]; went: Stall[][]; ate: number[][]; sum: number[]; flip: number[]; kept: number[] }
export interface Habit { say: (T: Table, i: number, r: Rng) => Stall; go: (T: Table, i: number, says: (Stall | null)[], r: Rng) => Stall }

const odd = (T: Table, i: number): boolean => (T.t + T.flip[i]) % 2 === 0;
const last = (T: Table, i: number): Stall | null => (T.t ? T.went[T.t - 1][i] : null);
/** How many others say this stall. */
const others = (says: (Stall | null)[], i: number, s: Stall): number => says.reduce<number>((n, q, k) => n + (k !== i && q === s ? 1 : 0), 0);
const most = <A>(list: readonly A[], f: (a: A) => number): A => { let best = list[0], top = -1e9; for (const a of list) { const v = f(a); if (v > top) { top = v; best = a; } } return best; };
const said = (says: (Stall | null)[], i: number): Stall => says[i] ?? 0;
const SHARED: Stall[] = [0, 1, 2];

export type Who = 'wang' | 'liu' | 'ding' | 'fu' | 'ling' | 'boss' | 'mei' | 'shu';
export const FOLK: Who[] = ['wang', 'liu', 'ding', 'fu', 'ling', 'boss', 'mei', 'shu'];
/** These four listen to what others say. */
export const EARS: Who[] = ['ding', 'ling', 'boss', 'shu'];

export const HABITS: Habit[] = [
  // The eight neighbours.
  { say: (T, i) => (odd(T, i) ? 0 : 3), go: (_T, i, q) => said(q, i) },
  { say: () => 0, go: (T, i) => (odd(T, i) ? 1 : 2) },
  { say: (_T, _i, r) => pick(r, [1, 2] as Stall[]), go: (T, i, q) => most([0, 1, 2, 4] as Stall[], (s) => { const n = others(q, i, s), v = s === 4 ? (n ? 0 : T.food[4]) : Math.floor(T.food[s] / (n + 1)); return last(T, i) === s ? Math.floor(v / 2) : v; }) },
  { say: (T, i) => (odd(T, i) ? 2 : 3), go: (_T, i, q) => (said(q, i) === 3 ? 3 : 4) },
  { say: () => 3, go: (_T, i, q) => (others(q, i, 3) ? 3 : 4) },
  { say: () => 4, go: (T, i, q) => (others(q, i, 4) || last(T, i) === 4 ? 0 : 4) },
  { say: (T) => { if (!T.t) return 1; const a = T.ate[T.t - 1]; return T.went[T.t - 1][most(a.map((_v, k) => k), (k) => a[k])]; }, go: (_T, i, q) => said(q, i) },
  { say: (T) => (T.food[0] >= 14 ? 0 : 4), go: (_T, i, q) => (others(q, i, said(q, i)) ? 3 : said(q, i)) },
  // Twelve more for the nights after the end.
  { say: (T, i) => (odd(T, i) ? 0 : 1), go: (T, i, q) => (T.t && T.said[T.t - 1][i] === T.went[T.t - 1][i] ? 2 : said(q, i)) },
  { say: (T) => last(T, 0) ?? 1, go: (_T, _i, q) => q[0] ?? 0 },
  { say: (_T, _i, r) => pick(r, STALLS), go: (_T, i, q) => most(STALLS, (s) => -others(q, i, s)) },
  { say: (T) => most(SHARED, (s) => -T.food[s]), go: (T) => most(SHARED, (s) => T.food[s]) },
  { say: () => 4, go: (_T, i, q) => most(SHARED, (s) => -others(q, i, s)) },
  { say: () => 1, go: (T) => (T.food[1] === 15 ? 1 : 0) },
  { say: () => 2, go: (T) => (T.t < 4 ? 2 : 0) },
  { say: () => 3, go: (_T, i, q) => (others(q, i, 3) >= 2 ? 3 : 1) },
  { say: () => 0, go: (_T, i, q) => (others(q, i, 0) + 1 > 2 ? 4 : 0) },
  { say: (T, i) => last(T, i) ?? 1, go: (T, i) => { const o = SHARED.slice().sort((a, b) => T.food[b] - T.food[a] || a - b); return o[1] === last(T, i) ? o[0] : o[1]; } },
  { say: (T) => (T.t ? most(STALLS, (s) => T.went[T.t - 1].filter((q) => q === s).length) : 0), go: (T) => (T.t ? most(STALLS, (s) => -T.went[T.t - 1].filter((q) => q === s).length) : 2) },
  { say: (_T, _i, r) => pick(r, SHARED), go: (T, i, q) => (Math.max(...T.sum) - T.sum[i] >= 10 ? 4 : said(q, i)) },
];

// ───────── Eleven nights ─────────

export interface Night { folk: Who[]; pass: number }
export const NIGHTS: Night[] = [
  { folk: ['wang', 'liu', 'ling'], pass: 74 }, { folk: ['wang', 'liu', 'ding'], pass: 71 }, { folk: ['wang', 'fu', 'ling', 'ding'], pass: 75 }, { folk: ['wang', 'fu', 'liu', 'mei'], pass: 78 },
  { folk: ['boss', 'liu', 'wang', 'ding'], pass: 75 }, { folk: ['wang', 'ling', 'boss', 'fu', 'ding'], pass: 83 }, { folk: ['shu', 'liu', 'mei', 'wang', 'fu'], pass: 94 }, { folk: ['ding', 'shu', 'ling', 'wang', 'boss'], pass: 89 },
  { folk: ['ding', 'ding', 'boss', 'wang', 'ling'], pass: 85 }, { folk: ['shu', 'mei', 'boss', 'liu', 'fu'], pass: 106 }, { folk: ['mei', 'shu', 'ding', 'liu', 'fu', 'boss'], pass: 93 },
];
/** After the second miss on the same night the neighbours leave a little more. */
export const need = (n: number, fails: number): number => NIGHTS[n].pass - Math.min(18, Math.max(0, fails - 1) * 3);
export const pay = (sum: number, n: number, fresh: boolean): number => Math.floor(sum / 2) + (fresh ? 15 + 5 * n : 0);

/** The market from the first round to the last. habits[0] is null for a person. */
export class Market {
  T: Table; r: Rng; habits: (number | null)[]; kits: (Kit | null)[]; n: number;
  constructor(habits: (number | null)[], seed: number, kit: Kit | null = null) {
    this.r = rng(seed); this.habits = habits; this.n = habits.length; this.kits = habits.map((_h, i) => (i ? null : kit));
    this.T = { t: 0, food: [], said: [], went: [], ate: [], sum: habits.map(() => 0), flip: habits.map(() => (this.r() < 0.5 ? 0 : 1)), kept: habits.map(() => 0) }; this.serve();
  }
  get over(): boolean { return this.T.t >= ROUNDS; }
  private serve(): void { this.T.food = this.T.t === ROUNDS - 1 ? [20, 15, 12, pick(this.r, RANGE[3]), pick(this.r, RANGE[4])] : RANGE.map((q) => pick(this.r, q)); }
  /** What everybody says. `mine`: the words of the people, by seat. */
  speak(mine: Record<number, Stall>): Stall[] { return this.habits.map((h, i) => (h === null ? mine[i] : HABITS[h].say(this.T, i, this.r))); }
  /** Where the neighbours go when these words were spoken. */
  walk(says: (Stall | null)[], mine: Record<number, Stall>): Stall[] { return this.habits.map((h, i) => (h === null ? mine[i] : HABITS[h].go(this.T, i, says, this.r))); }
  /** Neighbours who would have gone somewhere else if seat 0 had kept silent. */
  moved(says: Stall[], went: Stall[]): number[] { const quiet: (Stall | null)[] = says.slice(); quiet[0] = null; return this.habits.flatMap((h, i) => (h !== null && HABITS[h].go(this.T, i, quiet, this.r) !== went[i] ? [i] : [])); }
  /** Everybody eats. word: whether keeping one's word is paid. */
  eat(says: Stall[], went: Stall[], word = true): { ate: number[]; kept: boolean[] } {
    const T = this.T, there = STALLS.map((s) => went.filter((q) => q === s).length), lead = went.some((s, i) => s === 3 && !!this.kits[i]?.stool);
    const ate = went.map((s, i) => share(s, T.food[s], there[s], last(T, i) === s, this.kits[i], lead)), kept = went.map((s, i) => s === says[i]);
    ate.forEach((a, i) => { T.sum[i] += a + (word && kept[i] ? WORD : 0); if (kept[i]) T.kept[i]++; }); T.said.push(says); T.went.push(went); T.ate.push(ate.map((a, i) => a + (word && kept[i] ? WORD : 0))); T.t++; if (!this.over) this.serve(); return { ate, kept };
  }
}

/** What dumplings and noodles in turn, always the truth, bring on average: the measure for the nights after the end. */
export function plain(habits: number[], seed: number, times = 60): number {
  let sum = 0; for (let k = 0; k < times; k++) { const m = new Market([null, ...habits], seed * 97 + k); while (!m.over) { const s = (m.T.t % 2) as Stall, q = m.speak({ 0: s }); m.eat(q, m.walk(q, { 0: s })); } sum += m.T.sum[0]; } return sum / times;
}
/** A night after the end: other faces have other habits. */
export function strange(night: number, seed: number): { folk: Who[]; habits: number[]; pass: number } {
  const r = rng(seed), n = Math.min(6, 4 + Math.floor(night / 4)), mix = <A>(a: A[]): A[] => { const o = a.slice(); for (let i = o.length - 1; i > 0; i--) { const k = Math.floor(r() * (i + 1)); [o[i], o[k]] = [o[k], o[i]]; } return o; };
  const folk = mix(FOLK).slice(0, n), habits = mix(HABITS.map((_h, i) => i)).slice(0, n); return { folk, habits, pass: Math.round(plain(habits, seed) * Math.min(1.08, 0.92 + night * 0.016)) };
}
