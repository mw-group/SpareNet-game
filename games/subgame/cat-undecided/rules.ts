// The Cat Has Not Decided, the rules: rooms as bits of a number, questions, the answer that is worst for whoever asks, short codes.

export const FEATURES = ['window', 'rug', 'fish', 'warm', 'curtain', 'creak', 'box'] as const;
/** What a card asks: a feature 0 to 6, a column 10 to 14 from the left, a floor 20 to 23 from the ground. `yes`: the rooms where the answer is yes. */
export interface Card { kind: number; yes: number }
export interface House {
  cols: number; rows: number; cards: Card[];
  /** So many questions may be asked. */
  ask: number;
  /** After these questions the cat may go through one door. */
  slips: number[];
  doors: [number, number][];
}
export const size = (m: number): number => { let n = 0; for (; m; m &= m - 1) n++; return n; };
export const all = (h: House): number => 2 ** (h.cols * h.rows) - 1;
export const rooms = (m: number): number[] => { const o: number[] = []; for (let i = 0; m >> i; i++) if (m >> i & 1) o.push(i); return o; };

/** Everything that can happen in one house, worked out as it is needed. */
export class Mind {
  readonly h: House;
  private near: number[];
  private known = new Map<number, number>();
  constructor(h: House) {
    this.h = h; this.near = Array.from({ length: h.cols * h.rows }, (_v, i) => 1 << i);
    for (const [a, b] of h.doors) { this.near[a] |= 1 << b; this.near[b] |= 1 << a; }
  }
  /** Where the cat can be after it had the chance to use a door. */
  spread(m: number): number { let o = 0; for (const i of rooms(m)) o |= this.near[i]; return o; }
  /** What is left after question number `asked` (from 1) was answered so that `m` remained. */
  after(m: number, asked: number): number { return size(m) > 1 && this.h.slips.includes(asked) ? this.spread(m) : m; }
  /** How many more questions the best play needs whatever the cat says; 99 when the cards that are left cannot do it. */
  need(m: number, used: number, asked: number): number {
    if (size(m) < 2) return 0;
    const key = (m * 1024 + used) * 16 + asked, got = this.known.get(key);
    if (got !== undefined) return got;
    let best = 99;
    this.h.cards.forEach((c, i) => {
      if (used >> i & 1 || best === 1) return;
      const y = m & c.yes, n = m & ~c.yes;
      // A card that parts nothing helps only by letting time pass, and that never helps.
      if (!y || !n) return;
      const u = used | 1 << i, a = this.need(this.after(y, asked + 1), u, asked + 1); if (a + 1 >= best) return;
      const b = this.need(this.after(n, asked + 1), u, asked + 1);
      best = Math.min(best, Math.max(a, b) + 1);
    });
    this.known.set(key, best);
    return best;
  }
  /** The two sides of a card: rooms, and the questions still needed after each. */
  sides(m: number, used: number, asked: number, card: number): { yes: number; no: number; a: number; b: number } {
    const c = this.h.cards[card], u = used | 1 << card, yes = m & c.yes, no = m & ~c.yes;
    return { yes: yes, no: no, a: yes ? this.need(this.after(yes, asked + 1), u, asked + 1) : -1, b: no ? this.need(this.after(no, asked + 1), u, asked + 1) : -1 };
  }
  /** What the cat says: the side that takes longer; as long, the side with more rooms; as many, yes. */
  answer(m: number, used: number, asked: number, card: number): boolean {
    const s = this.sides(m, used, asked, card);
    return s.a !== s.b ? s.a > s.b : size(s.yes) !== size(s.no) ? size(s.yes) > size(s.no) : true;
  }
  /** The cards with which everything can still be done in `left` questions, this one included. */
  good(m: number, used: number, asked: number, left: number): number[] {
    return this.h.cards.map((_c, i) => i).filter((i) => { if (used >> i & 1) return false; const s = this.sides(m, used, asked, i); return !!s.yes && !!s.no && Math.max(s.a, s.b) < left; });
  }
}
/** How many of the cards that are left would part these rooms once more. */
export const parts = (h: House, m: number, used: number): number => h.cards.filter((c, i) => !(used >> i & 1) && (m & c.yes) && (m & ~c.yes)).length;

export const column = (h: { cols: number; rows: number }, k: number): number => { let m = 0; for (let r = 0; r < h.rows; r++) m |= 1 << (r * h.cols + k); return m; };
/** Floors are counted from the ground, rooms from the top. */
export const floor = (h: { cols: number; rows: number }, k: number): number => { let m = 0; for (let c = 0; c < h.cols; c++) m |= 1 << ((h.rows - 1 - k) * h.cols + c); return m; };

// ── Short codes for a house of one's own: bits, five to a letter ──
const ABC = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';
export function toCode(h: House): string {
  const bits: number[] = [], put = (v: number, n: number): void => { for (let i = 0; i < n; i++) bits.push(v >> i & 1); }, n = h.cols * h.rows;
  put(h.cols - 2, 2); put(h.rows - 2, 2);
  for (let k = 0; k < 7; k++) put(h.cards.some((c) => c.kind === k) ? 1 : 0, 1);
  for (let k = 0; k < 5; k++) put(h.cards.some((c) => c.kind === 10 + k) ? 1 : 0, 1);
  for (let k = 0; k < 4; k++) put(h.cards.some((c) => c.kind === 20 + k) ? 1 : 0, 1);
  for (let k = 0; k < 7; k++) { const c = h.cards.find((q) => q.kind === k); if (c) put(c.yes, n); }
  while (bits.length % 5) bits.push(0);
  let out = '', sum = 7;
  for (let i = 0; i < bits.length; i += 5) { const v = bits[i] | bits[i + 1] << 1 | bits[i + 2] << 2 | bits[i + 3] << 3 | bits[i + 4] << 4; out += ABC[v]; sum = (sum * 11 + v) % 31; }
  return out + ABC[sum];
}
export function fromCode(text: string): House | null {
  const t = [...text.toUpperCase().replace(/[^0-9A-Z]/g, '').replace(/O/g, 'Q').replace(/[01I]/g, 'L')].map((c) => ABC.indexOf(c));
  if (t.length < 5 || t.includes(-1)) return null;
  let sum = 7; for (const v of t.slice(0, -1)) sum = (sum * 11 + v) % 31;
  if (sum !== t[t.length - 1]) return null;
  let at = 0; const get = (n: number): number => { let v = 0; for (let i = 0; i < n; i++, at++) v |= ((t[Math.floor(at / 5)] ?? 0) >> at % 5 & 1) << i; return v; };
  const cols = get(2) + 2, rows = get(2) + 2, f = get(7), c = get(5), r = get(4), n = cols * rows; if (n > 12) return null;
  const cards: Card[] = [], shape = { cols: cols, rows: rows };
  for (let k = 0; k < 7; k++) if (f >> k & 1) cards.push({ kind: k, yes: get(n) });
  for (let k = 0; k < cols; k++) if (c >> k & 1) cards.push({ kind: 10 + k, yes: column(shape, k) });
  for (let k = 0; k < rows; k++) if (r >> k & 1) cards.push({ kind: 20 + k, yes: floor(shape, k) });
  return Math.ceil(at / 5) === t.length - 1 ? finish({ cols: cols, rows: rows, cards: cards, ask: 0, slips: [], doors: [] }) : null;
}
/** Gives a house of one's own as many questions as it needs; null when its cards cannot find the cat. */
export function finish(h: House): House | null { if (h.cards.length < 2 || h.cards.length > 10) return null; const n = new Mind(h).need(all(h), 0, 0); return n > 90 ? null : { ...h, ask: n }; }
