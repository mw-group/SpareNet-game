// The cutting table without a screen: where a piece may lie, whether the lines of the cloth meet at a seam, points and money.
import { type Join, type Order, ORDERS } from './orders';
export { type Join, type Order, ORDERS };
export type Spot = [number, number] | null;

const round = (a: number, n: number): number => { const r = ((a % n) + n) % n; return Math.min(r, n - r); };
/** How many threads the lines miss each other by at a seam, crosswise and lengthwise. 0: nobody finds the seam. */
export function miss(o: Order, s: Order['seams'][number], at: Spot[]): number {
  const [a, b, how, d, e] = s, A = at[a], B = at[b]; if (!A || !B) return 99; const [, w, h] = o.pieces[a];
  if (how === 'side') return round(A[0] + w - B[0], o.p) + round(A[1] + d - B[1], o.q);
  if (how === 'down') return round(A[0] + d - B[0], o.p) + round(A[1] + h - B[1], o.q);
  if (how === 'sleeve') return round(A[1] + d - B[1], o.q);
  return round(A[0] + d - B[0], o.p) + round(A[1] + e - B[1], o.q);
}
export const worth = (off: number): number => (off === 0 ? 10 : off === 1 ? 4 : 0);
export function free(o: Order, i: number, x: number, y: number, at: Spot[]): boolean {
  const [, w, h] = o.pieces[i]; if (x < 0 || y < 0 || x + w > o.wide) return false;
  return at.every((q, j) => !q || j === i || x + w <= q[0] || q[0] + o.pieces[j][1] <= x || y + h <= q[1] || q[1] + o.pieces[j][2] <= y);
}
export const used = (o: Order, at: Spot[]): number => at.reduce((m, q, i) => (q ? Math.max(m, q[1] + o.pieces[i][2]) : m), 0);
export const matched = (o: Order, at: Spot[]): number => o.seams.filter((s) => miss(o, s, at) === 0).length;
export const score = (o: Order, at: Spot[]): number => o.seams.reduce((n, s) => n + worth(miss(o, s, at)), 0) + 2 * (o.ruler - used(o, at));
/** Wages: the length the cloth house allows and 5 for every seam nobody finds. The cloth costs 1 a square. */
export const wages = (o: Order, at: Spot[]): number => o.ruler + 5 * matched(o, at);
export const aligned = (o: Order, i: number, x: number, y: number, at: Spot[]): boolean => { const t = at.slice(); t[i] = [x, y]; return o.seams.every((s) => (s[0] !== i && s[1] !== i) || !t[s[0]] || !t[s[1]] || miss(o, s, t) === 0); };
/** All places where a piece meets every partner that already lies there and nothing is in the way. */
export function places(o: Order, i: number, at: Spot[], deep: number): [number, number][] { const out: [number, number][] = [], [, w, h] = o.pieces[i]; for (let y = 0; y + h <= deep; y++) for (let x = 0; x + w <= o.wide; x++) if (aligned(o, i, x, y, at) && free(o, i, x, y, at)) out.push([x, y]); return out; }
/** Which piece the old master would lay first: the one with the most friends, then the biggest. */
export const first = (o: Order): number => o.pieces.map((p, i) => ({ i, v: o.seams.filter((s) => s[0] === i || s[1] === i).length * 1000 + p[1] * p[2] })).sort((a, b) => b.v - a.v)[0].i;

/** Tries once to lay everything so that all seams meet. Returns the length used, or 0 if it got stuck. */
export function lay(o: Order, random: () => number, limit: number): { used: number; at: Spot[] } | null {
  const at: Spot[] = o.pieces.map(() => null), order = o.pieces.map((p, i) => ({ i, v: p[1] * p[2] * (0.35 + random() * 1.3) })).sort((a, b) => b.v - a.v).map((q) => q.i); let deep = 0;
  for (const i of order) { const [, w, h] = o.pieces[i]; let best: [number, number] | null = null, cost = 1e9; for (let y = 0; y + h < limit; y++) { if (Math.max(deep, y + h) * 40 >= cost) break; for (let x = 0; x + w <= o.wide; x++) { if (!free(o, i, x, y, at) || !aligned(o, i, x, y, at)) continue; const c = Math.max(deep, y + h) * 40 + y + random() * 12; if (c < cost) { cost = c; best = [x, y]; } } } if (!best) return null; at[i] = best; deep = Math.max(deep, best[1] + h); }
  return { used: deep, at };
}
/** An order with cloth the customer brings along. `best` is what the cloth house found by trying. */
export const brought = (n: number, p: number, q: number, best: number): Order => { const o = ORDERS[n], ruler = best + 8; return { ...o, p, q, ruler, pass: o.seams.length * 10, neat: best + 1, full: o.seams.length * 10 + 14, known: best }; };
export const CLOTH_PRICE = 60;
