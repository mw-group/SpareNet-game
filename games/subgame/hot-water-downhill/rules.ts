// The rules without any picture: buckets of hot water, ten uses, thirty days of slips. Heat never comes back, it only spreads.
// check-days.mjs counts every way of every day and compares it with the table of the prompt.

export const FRESH = 95;
/** A use: how many buckets, from-to degrees on arrival, how much cooler afterwards, coins, the day its house opens. */
export interface Use { id: string; need: number; lo: number; hi: number; after: number; pay: number; from: number }
export const USES: Use[] = [
  { id: 'yam', need: 2, lo: 84, hi: 999, after: 12, pay: 9, from: 1 }, { id: 'egg', need: 2, lo: 74, hi: 90, after: 10, pay: 8, from: 1 }, { id: 'dye', need: 3, lo: 64, hi: 78, after: 12, pay: 14, from: 1 }, { id: 'dry', need: 2, lo: 58, hi: 72, after: 8, pay: 9, from: 2 }, { id: 'room', need: 3, lo: 48, hi: 62, after: 10, pay: 12, from: 7 },
  { id: 'wash', need: 2, lo: 44, hi: 56, after: 10, pay: 7, from: 9 }, { id: 'chick', need: 2, lo: 36, hi: 39, after: 2, pay: 10, from: 16 }, { id: 'bath', need: 4, lo: 40, hi: 44, after: 4, pay: 18, from: 17 }, { id: 'green', need: 3, lo: 26, hi: 34, after: 6, pay: 9, from: 19 }, { id: 'foot', need: 2, lo: 38, hi: 45, after: 4, pay: 6, from: 21 },
];
export const YAM = 0, EGG = 1, DYE = 2, DRY = 3, ROOM = 4, WASH = 5, CHICK = 6, BATH = 7, GREEN = 8, FOOT = 9;

/** Every day: buckets, degrees lost on each trip, slips (numbers of the uses). */
export interface Day { buckets: number; loss: number; slips: number[] }
const day = (text: string): Day => { const [b, l, s] = text.split(' '); return { buckets: Number(b), loss: Number(l), slips: [...s].map(Number) }; };
export const DAYS: Day[] = ['4 1 012', '4 1 013', '4 1 002', '4 1 0133', '4 1 0023', '4 2 0023', '4 2 0024', '4 2 0022', '4 2 01135', '4 2 01125', '5 3 01335', '5 4 001345', '5 3 011255', '5 4 001223', '5 3 00135', '5 4 012346', '5 4 001247', '5 4 011246', '5 4 012448', '5 4 012257', '6 5 0234598', '6 5 0134579', '6 5 0123476', '6 5 0123598', '6 5 0134598', '6 3 01234557', '6 3 01123576', '6 3 01223498', '6 3 01234796', '6 3 00125968'].map(day);
/** What the town buys together, and on which evening. */
export const BUYS: { day: number; id: string; cost: number }[] = [{ day: 3, id: 'ruler', cost: 60 }, { day: 6, id: 'board', cost: 90 }, { day: 10, id: 'bucket5', cost: 150 }, { day: 20, id: 'bucket6', cost: 300 }, { day: 25, id: 'straw', cost: 300 }, { day: 30, id: 'bridge', cost: 350 }];
export const BENCH = 25, BENCHES = 8;

/** Degrees in the tub when these are poured together at the end of the way. */
export const together = (t: number[], loss: number): number => Math.floor(t.reduce((a, b) => a + b, 0) / t.length) - loss;
/** 0 right, -1 too cold, 1 too hot. */
export const fits = (u: Use, t: number): number => (t < u.lo ? -1 : t > u.hi ? 1 : 0);

export interface Move { slip: number; pick: number[] }
/** All different choices of `n` out of the buckets; buckets of the same warmth are the same. */
export function picks(t: number[], n: number): number[][] {
  const out: number[][] = [], seen = new Set<string>(); const go = (from: number, l: number[]): void => { if (l.length === n) { const k = l.map((i) => t[i]).sort((a, b) => a - b).join(); if (!seen.has(k)) { seen.add(k); out.push(l.slice()); } return; } for (let i = from; i < t.length; i++) { l.push(i); go(i + 1, l); l.pop(); } }; go(0, []); return out;
}
export function pour(t: number[], m: Move, loss: number): number[] | null { const u = USES[m.slip], a = together(m.pick.map((i) => t[i]), loss); if (m.pick.length !== u.need || fits(u, a)) return null; const n = t.slice(); for (const i of m.pick) n[i] = a - u.after; return n; }
const keyOf = (t: number[], left: number[]): string => t.slice().sort((a, b) => a - b).join() + '|' + left.slice().sort((a, b) => a - b).join('');
const without = (left: number[], s: number): number[] => { const n = left.slice(); n.splice(n.indexOf(s), 1); return n; };
/** Everything that can be done now. */
export function moves(t: number[], left: number[], loss: number): Move[] { const l: Move[] = []; for (const s of new Set(left)) for (const p of picks(t, USES[s].need)) { const m = { slip: s, pick: p }; if (pour(t, m, loss)) l.push(m); } return l; }

/** Looks to the end of the day: the most doors that can still be served, and one way there. Remembers what it saw. */
export function seer(loss: number): (t: number[], left: number[]) => { most: number; move: Move | null } {
  const known = new Map<string, { most: number; move: Move | null; at: number[] }>();
  const look = (t: number[], left: number[]): { most: number; move: Move | null } => {
    const k = keyOf(t, left), v = known.get(k); if (v) return { most: v.most, move: v.move && { slip: v.move.slip, pick: same(t, v.move.pick.map((i) => v.at[i])) } };
    let most = 0, move: Move | null = null; for (const m of moves(t, left, loss)) { const n = 1 + look(pour(t, m, loss)!, without(left, m.slip)).most; if (n > most) { most = n; move = m; if (n === left.length) break; } }
    known.set(k, { most: most, move: move, at: t.slice() }); return { most: most, move: move };
  }; return look;
}
/** The buckets with these degrees. */
function same(t: number[], want: number[]): number[] { const used: number[] = []; for (const w of want) { const i = t.findIndex((v, q) => v === w && !used.includes(q)); used.push(i); } return used; }
export { without };
