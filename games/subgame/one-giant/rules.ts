// The law of the valley, without any picture: seven places in a row, 0 is my yard and 6 the other one. Both villages put
// out bowls unseen; the higher number leads the giant today and all its bowls go to the other side.
// A move can be written down as { bids: [mine, theirs], to: place }, nothing else ever changes a State.

/** 0 nothing, 1 wood, 2 clay, 3 stone. */
export type Mat = 0 | 1 | 2 | 3;
export type Need = [number, number, number];
export interface Land { mats: [number, Mat][]; mine: Need; his: Need; days: number; /** The first snow lies for this many last days. */ snow: number }
/** How things stand in the morning. `tie`: who leads when both numbers are the same (0 me, 1 they). */
export interface State { left: number; at: number; load: Mat; mine: Need; his: Need; rice: [number, number]; tie: 0 | 1 }
export const YARD = 6;
/** Places a day with empty hands, wood or clay, and with a stone. Once snow lies he walks one more: he wants to get home. */
export const PACE = [3, 2];
export const sum = (n: Need): number => n[0] + n[1] + n[2];
export const matAt = (l: Land, c: number): Mat => l.mats.find((m) => m[0] === c)?.[1] ?? 0;
export function reach(l: Land, s: State): number[] { const { at } = s, far = PACE[s.load === 3 ? 1 : 0] + (s.left <= l.snow ? 1 : 0), r: number[] = []; for (let c = Math.max(0, at - far); c <= Math.min(YARD, at + far); c++) r.push(c); return r; }
export function begin(l: Land, mine: number, his: number): State { return { left: l.days, at: 3, load: 0, mine: [...l.mine], his: [...l.his], rice: [mine, his], tie: 0 }; }
/** Is something of this kind still missing on that side? */
export const lacks = (n: Need, m: Mat): boolean => m > 0 && n[m - 1] > 0;
/** What the giant does at the end of his way. He takes up only what the side that leads him still lacks (2: nobody leads, he
 * takes what anybody lacks). `spare`: the thing he brought was not needed any more. */
export function walk(l: Land, s: State, to: number, led: 0 | 1 | 2): { state: State; took: Mat; gave: Mat; spare: boolean } {
  const n: State = { ...s, at: to, mine: [...s.mine], his: [...s.his], rice: [...s.rice], left: s.left - 1 }; let took: Mat = 0, gave: Mat = 0, spare = false;
  if (n.load && (to === 0 || to === YARD)) { gave = n.load; const need = to ? n.his : n.mine; if (need[gave - 1]) need[gave - 1]--; else spare = true; n.load = 0; } else if (!n.load) { const m = matAt(l, to); if ((led !== 1 && lacks(n.mine, m)) || (led !== 0 && lacks(n.his, m))) { took = m; n.load = took; } }
  return { state: n, took, gave, spare };
}
/** 1 I have won, 0 they have, 0.5 the same number is missing and nobody has more rice; null: it goes on. */
export function over(s: State): number | null { const a = sum(s.mine), b = sum(s.his); if (!a) return 1; if (!b) return 0; if (s.left > 0) return null; return a < b ? 1 : a > b ? 0 : s.rice[0] > s.rice[1] ? 1 : s.rice[0] < s.rice[1] ? 0 : 0.5; }

/** For every position and every day that is left: how likely I am to be first if both play as well as can be. */
export class Worth {
  private l: Land; private days: Float32Array[] = []; private rm: number[]; private rh: number[]; private nm: number; private nh: number;
  constructor(l: Land) {
    this.l = l; this.rm = l.mine.map((n) => n + 1); this.rh = l.his.map((n) => n + 1); this.nm = this.rm[0] * this.rm[1] * this.rm[2]; this.nh = this.rh[0] * this.rh[1] * this.rh[2];
    const size = 28 * this.nm * this.nh;
    for (let d = 0; d <= l.days; d++) { const v = new Float32Array(size); this.days.push(v); for (let i = 0; i < size; i++) { const s = this.state(i, d), o = this.end(s); v[i] = o ?? this.mid(s); } }
  }
  private mid(s: State): number { const [a, b] = this.both(s); return (a + b) / 2; }
  private end(s: State): number | null { const a = sum(s.mine), b = sum(s.his); return !a ? 1 : !b ? 0 : s.left ? null : a < b ? 1 : a > b ? 0 : 0.5; }
  private index(s: State): number { const { rm, rh } = this, m = s.mine[0] + rm[0] * (s.mine[1] + rm[1] * s.mine[2]), h = s.his[0] + rh[0] * (s.his[1] + rh[1] * s.his[2]); return s.at + 7 * (s.load + 4 * (m + this.nm * h)); }
  private state(i: number, left: number): State { const { rm, rh } = this, at = i % 7, load = (Math.floor(i / 7) % 4) as Mat, r = Math.floor(i / 28), m = r % this.nm, h = Math.floor(r / this.nm); return { left, at, load, mine: [m % rm[0], Math.floor(m / rm[0]) % rm[1], Math.floor(m / rm[0] / rm[1])], his: [h % rh[0], Math.floor(h / rh[0]) % rh[1], Math.floor(h / rh[0] / rh[1])], rice: [0, 0], tie: 0 }; }
  of(s: State): number { return this.end(s) ?? this.days[s.left][this.index(s)]; }
  after(s: State, to: number, led: 0 | 1): number { return this.of(walk(this.l, s, to, led).state); }
  /** The best I can reach if I lead, and the worst if they do. */
  both(s: State): [number, number] { let a = 0, b = 1; for (const c of reach(this.l, s)) { a = Math.max(a, this.after(s, c, 0)); b = Math.min(b, this.after(s, c, 1)); } return [a, b]; }
  /** How many bowls today is worth. */
  price(s: State): number { const [a, b] = this.both(s); return ((a - b) / 2) * (s.rice[0] + s.rice[1]); }
  /** Where to go; among equal places the one that brings something nearer. `like` is a place somebody is fond of. */
  best(s: State, me: boolean, like = -1): number {
    let to = s.at, top = -1e9; for (const c of reach(this.l, s)) { const v = this.after(s, c, me ? 0 : 1) * (me ? 1 : -1) + (c === like ? 0.03 : 0) + (me ? -c : c) * (s.load ? 0.0004 : 0) - Math.abs(c - s.at) * 0.00005; if (v > top) { top = v; to = c; } } return to;
  }
}

/** Nobody has cooked: with empty hands he strolls one place towards the nearest thing anybody lacks and takes it; loaded he sleeps. */
export function stroll(l: Land, s: State): number { if (s.load) return s.at; let to = s.at, far = 99; for (const [c, m] of l.mats) if (lacks(s.mine, m) || lacks(s.his, m)) { const d = Math.abs(c - s.at); if (d < far || (d === far && Math.abs(c - 3) < Math.abs(to - 3))) { far = d; to = c; } } return s.at + Math.sign(to - s.at); }

/** What the elder over there is like. The numbers follow the twelve parts of the valley. */
export interface Elder { habit: number; off: number }
export interface Past { mine: number; his: number; price: number; led: -1 | 0 | 1 }
/** The number of bowls the other side writes down before I uncover mine. It sees both pots and the past, never today's bowls. */
export function theirs(l: Land, w: Worth, s: State, e: Elder, past: Past[], rnd: () => number): number {
  const price = w.price(s), day = l.days - s.left + 1, r = rnd() * 2 - 1, a = Math.abs(r), last = past[past.length - 1], habit = e.habit === 12 ? 1 + ((Math.floor((day - 1) / 4) * 5 + 1) % 11) : e.habit; let k = r, more = 0;
  if (habit === 1 && day === 1) return Math.min(1, s.rice[1]);
  if (habit === 2) k = day % 2 ? a : -a;
  if (habit === 3 && (s.load === 2 || matAt(l, w.best(s, false)) === 2)) more = 2;
  if (habit === 4 && s.load === 3) k = a;
  if (habit === 5) { const now = w.of(s), [up, down] = w.both(s); k = up - now > now - down + 0.02 ? -a : r; }
  if (habit === 6 && last?.led === 0) more = 1;
  if (habit === 7) k = s.rice[1] < 12 ? -a : a * 0.5;
  if (habit === 8 && s.at === 4) k = a;
  if (habit === 9) k = day % 5 === 0 ? 1 : -a * 0.6;
  if (habit === 10) k = s.his[2] ? a : -a;
  let bid = price * (1 + e.off * k); if (habit === 11 && last) bid = Math.max(price * (1 - e.off), Math.min(price * (1 + e.off), (bid + last.mine + 1) / 2));
  if (price > 0.4) bid += more; bid = Math.floor(bid + rnd());
  return Math.max(0, Math.min(bid, s.rice[1], Math.max(1, s.rice[0] + (s.tie === 1 ? 0 : 1))));
}
/** Both numbers are open: who leads, and where the bowls go. Nobody leads when both tables are empty. */
export function open(s: State, mine: number, his: number): { led: -1 | 0 | 1; rice: [number, number] } { if (!mine && !his) return { led: -1, rice: [...s.rice] }; const led = mine > his ? 0 : his > mine ? 1 : s.tie, b = led ? his : mine; return { led, rice: led ? [s.rice[0] + b, s.rice[1] - b] : [s.rice[0] - b, s.rice[1] + b] }; }
/** One whole day. */
export function day(l: Land, s: State, mine: number, his: number, to: (led: 0 | 1, s: State) => number): { state: State; led: -1 | 0 | 1 } { const o = open(s, mine, his), n: State = { ...s, rice: o.rice }; if (o.led < 0) return { state: walk(l, n, stroll(l, n), 2).state, led: -1 }; const r = walk(l, n, to(o.led as 0 | 1, n), o.led as 0 | 1).state; r.tie = o.led ? 0 : 1; return { state: r, led: o.led }; }
export function dice(seed: number): () => number { let s = seed >>> 0 || 1; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
