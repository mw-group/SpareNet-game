// The game itself, no drawing: twelve cards face up, one shuffle a turn, the first three are shown and go to the back.
// Chance only comes in when guests think of their wishes (`dice`).

/** Lantern, wave, leaf, moon. */
export type Suit = 0 | 1 | 2 | 3;
export type Mark = '' | 'glow' | 'any' | 'end';
export interface Card { id: number; s: Suit; n: number; mark: Mark }
/** riffle: one from each pile in turn; cut: the front pile goes behind; pair: two from each; tuck: the first card goes to the back, then a riffle. */
export type Way = 'riffle' | 'cut' | 'pair' | 'tuck';
export const WAYS: Way[] = ['riffle', 'cut', 'pair', 'tuck'];
export interface Move { way: Way; /** How many cards lie in the front pile. */ k: number; /** Which pile falls first. */ first: 0 | 1 }

const card = (s: Suit, n: number, id: number): Card => ({ id: id, s: s, n: n, mark: '' });
/** The order in which every street begins. */
export const deck = (): Card[] => ([[0, 1], [1, 4], [2, 2], [3, 6], [0, 3], [1, 5], [2, 1], [3, 4], [0, 6], [1, 2], [2, 5], [3, 3]] as [Suit, number][]).map(([s, n], i) => card(s, n, i));

/** The whole row after a shuffle, before the guest's three go to the back. */
export function shuffled<T>(row: T[], m: Move): T[] {
  let r = row; if (m.way === 'tuck') r = [...row.slice(1), row[0]]; const a = r.slice(0, m.k), b = r.slice(m.k); if (m.way === 'cut') return [...b, ...a];
  const by = m.way === 'pair' ? 2 : 1, piles = m.first ? [b, a] : [a, b], at = [0, 0], out: T[] = []; let t = 0;
  while (out.length < r.length) { const p = piles[t]; for (let i = 0; i < by && at[t] < p.length; i++) out.push(p[at[t]++]); t = 1 - t; } return out;
}
export const after = <T>(all: T[]): T[] => [...all.slice(3), ...all.slice(0, 3)];

// ───────── what guests want ─────────

export type Wish = 'sum>=11' | 'sum>=12' | 'sum>=13' | 'sum>=14' | 'sum<=9' | 'sum<=8' | 'sum<=7' | 'sum=9' | 'sum=10' | 'sum=11' | 'sum=12' | 'peak' | 'dip' | 'up' | 'down' | 'run' | 'pair' | 'three' | 'flush' | `head${Suit}` | `tail${Suit}` | `two${Suit}`;
export interface Ask { big: Wish; small: Wish }
export interface Guest { big: Wish[]; small: Wish[] }
const two: Wish[] = ['two0', 'two1', 'two2', 'two3'];
export const GUESTS: Guest[] = [
  { big: ['sum>=11', 'peak', 'pair'], small: ['head0', 'tail1', 'sum<=9'] },
  { big: ['dip', 'three', 'tail2'], small: ['pair', 'head1', 'sum>=11'] },
  { big: ['pair', 'sum>=12', 'head0'], small: ['tail3', 'peak', 'dip'] },
  { big: ['sum=9', 'sum=10', 'sum=12'], small: ['pair', 'three', 'head2'] },
  { big: ['up', 'down'], small: ['sum>=11', 'three', 'tail0'] },
  { big: two, small: ['peak', 'dip', 'pair'] },
  { big: ['up', 'sum>=13', 'peak'], small: ['head3', 'three', 'two0'] },
  { big: ['sum=11', 'sum<=8', 'down'], small: ['head0', 'tail2', 'pair'] },
  { big: ['sum<=7', 'pair', 'two1'], small: ['dip', 'tail1', 'head3'] },
  { big: ['run', 'sum=12', 'three'], small: ['peak', 'tail0', 'sum>=12'] },
  { big: ['flush', 'up', 'two2'], small: ['sum>=11', 'peak', 'three'] },
  { big: ['run', 'flush', 'sum>=14'], small: ['up', 'down', 'sum=10'] },
];
const plain = (w: Wish, s: Suit[], n: number[]): boolean => {
  const [a, b, c] = n, sum = a + b + c; if (w.startsWith('sum')) { const v = +w.replace(/\D/g, ''); return w.includes('>=') ? sum >= v : w.includes('<=') ? sum <= v : sum === v; }
  if (w.startsWith('head')) return s[0] === +w[4]; if (w.startsWith('tail')) return s[2] === +w[4]; if (w.startsWith('two')) return s.filter((v) => v === +w[3]).length > 1;
  switch (w) { case 'peak': return b > a && b > c; case 'dip': return b < a && b < c; case 'up': return a < b && b < c; case 'down': return a > b && b > c; case 'pair': return a === b || b === c || a === c; case 'three': return new Set(s).size === 3; case 'flush': return new Set(s).size === 1; case 'run': { const q = [...n].sort((x, y) => x - y); return q[0] + 1 === q[1] && q[1] + 1 === q[2]; } default: return false; }
};
/** Whether three cards are what was asked; a card marked `any` may be every suit, and one more. */
export function fits(w: Wish, c: Card[]): boolean {
  const i = c.findIndex((v) => v.mark === 'any'); if (i < 0) return plain(w, c.map((v) => v.s), c.map((v) => v.n));
  for (const s of [0, 1, 2, 3] as Suit[]) for (const more of [0, 1]) if (fits(w, c.map((v, j) => j === i ? { ...v, s: s, n: v.n + more, mark: '' } : v))) return true; return false;
}
export interface Score { big: boolean; small: boolean; extra: number; sum: number }
export function score(a: Ask, three: Card[]): Score { const big = fits(a.big, three), small = fits(a.small, three); let extra = 0; if (big) three.forEach((c, i) => { if (c.mark === 'glow' && i < 2) extra++; if (c.mark === 'end' && i === 2) extra += 2; }); return { big: big, small: small, extra: extra, sum: (big ? 2 : 0) + (small ? 1 : 0) + extra }; }
export type Dice = () => number;
/** The next wish of a guest, never twice the same big one running. */
export function asks(guest: number, dice: Dice, last?: Ask): Ask { const g = GUESTS[guest], big = g.big.filter((w) => w !== last?.big), small = g.small.filter((w) => w !== last?.small); return { big: big[Math.floor(dice() * big.length)], small: small[Math.floor(dice() * small.length)] }; }

/** All that can be done with these ways. */
export function moves(n: number, ways: Way[]): Move[] { const out: Move[] = []; for (const w of ways) for (let k = 1; k < n; k++) { out.push({ way: w, k: k, first: 0 }); if (w !== 'cut') out.push({ way: w, k: k, first: 1 }); } return out; }

// ───────── the streets ─────────

export const LAMPS = 3, TURNS = 4;
export interface Street { guests: number[]; need: number[] }
const st = (guests: number[], need: number[]): Street => ({ guests: guests, need: need });
export const STREETS: Street[] = [
  st([0, 1, 2, 0, 1], [5, 5, 7, 6, 7]), st([0, 2, 5, 1, 3], [6, 7, 7, 7, 8]), st([4, 1, 5, 3, 2, 4], [8, 9, 9, 9, 10, 10]), st([3, 6, 2, 7, 5, 4], [9, 9, 10, 9, 10, 10]), st([8, 5, 6, 1, 7, 8], [9, 10, 10, 10, 10, 10]),
  st([4, 6, 9, 2, 10, 6], [10, 10, 9, 11, 10, 11]), st([10, 8, 3, 9, 7, 5, 10], [10, 10, 11, 10, 11, 11, 11]), st([1, 6, 11, 4, 8, 10, 9], [11, 12, 11, 11, 11, 12, 11]), st([7, 2, 10, 5, 11, 9, 6, 8], [11, 12, 12, 12, 12, 11, 12, 12]), st([9, 10, 6, 7, 8, 4, 10, 11], [11, 12, 12, 12, 12, 12, 12, 12]),
];
/** Which way is taught after which street, and for how many coins. */
export const TEACH: Partial<Record<Way, { after: number; price: number }>> = { cut: { after: 0, price: 4 }, pair: { after: 3, price: 8 }, tuck: { after: 6, price: 10 } };
/** What one brings along after a street was lost once, twice, three times. */
export const HELP: [id: number, mark: Mark][] = [[1, 'glow'], [5, 'any'], [9, 'end']];
export const helped = (losses: number): Card[] => { const d = deck(); HELP.slice(0, losses).forEach(([id, m]) => { d[id].mark = m; }); return d; };

// ───────── the riddles ─────────

export interface Riddle { row: [Suit, number][]; turns: number; want: [Suit, number][] }
const r = (row: string, turns: number, want: string): Riddle => { const f = (t: string): [Suit, number][] => t.split(' ').map((v) => ['灯水叶月'.indexOf(v[0]) as Suit, +v[1]]); return { row: f(row), turns: turns, want: f(want) }; };
export const RIDDLES: Riddle[] = [
  r('叶5 灯6 月3 月6 叶2 月4', 2, '月3 叶5 灯6'), r('月6 灯1 叶5 月4 水2 水4', 2, '灯1 叶5 月6'), r('叶5 水2 月6 月4 叶2 水4 灯1', 2, '水2 月4 叶5'), r('水2 灯1 月4 灯6 水4 月3 叶5 叶2', 2, '灯1 水2 灯6'), r('水5 灯1 叶5 水2 水4 月3 叶1 月4 叶2', 2, '灯1 水2 水5'), r('灯1 水2 水5 叶1 叶2 灯3 月4 水4 月3 月6', 2, '灯1 叶2 水5'),
  r('灯6 叶2 月3 灯3 月4 水4 水5 水2 灯1 叶1 叶5', 2, '叶2 月3 灯6'), r('灯3 叶1 月6 水5 水2 叶2 叶5 月4 灯6 水4 灯1 月3', 2, '叶1 水2 灯3'), r('月4 灯1 水4 叶2 月3 叶5 月6 灯3 灯6 水5 叶1 水2', 2, '灯1 叶2 月4'), r('叶2 月6 灯6 灯3 月3 水4 水5', 3, '叶2 灯3 水4 月6'), r('叶2 水5 叶5 月4 灯1 水2 水4 叶1', 3, '水2 月4 叶5 水5'), r('灯1 水5 水4 月4 水2 灯3 月6 叶2', 3, '灯3 水5 月6 水4'),
];
/** Every way to the wanted front of a riddle. */
export function solve(q: Riddle): Move[][] {
  const out: Move[][] = [], all = moves(q.row.length, ['riffle']), end = q.want.map((v) => v.join()).join('|');
  const go = (row: [Suit, number][], path: Move[]): void => { if (path.length === q.turns) { if (row.slice(0, q.want.length).map((v) => v.join()).join('|') === end) out.push(path); return; } for (const m of all) go(shuffled(row, m), [...path, m]); };
  go(q.row, []); return out;
}
