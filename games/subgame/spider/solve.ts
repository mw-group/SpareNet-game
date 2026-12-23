// Spider: looks for a way to win with all cards known. The game is too large to be searched through, so this keeps only the
// most promising positions of each length, first a few and then more. It can say "yes" and show the way; it can never say "no".
// Between two deals of the stock it collects the best positions, deals in each of them and goes on from there.

import { COLS, DEAL, rankOf, suitIn, type Move, type State } from './rules';

interface Node { cols: number[][]; down: number[][]; left: number; done: number; v: number; key: number; from: Node | null; m: Move | null }

const A = new Int32Array(64), B = new Int32Array(64);
{ let a = 0x2345671; for (let i = 0; i < 64; i++) { a = Math.imul(a ^ (a >>> 15), 0x2c1b3c6d) + 0x9e3779b9; A[i] = a | 1; a = Math.imul(a ^ (a >>> 12), 0x297a2d39) + 0x7f4a7c15; B[i] = a | 1; } }
const better = (a: Node, b: Node): number => b.v - a.v;

export class Solver {
  verdict: 'yes' | 'unknown' | undefined;
  private suits: number;
  private stock: number[];
  private root: Node;
  private widths: number[];
  /** How many positions of one length are kept, the ones being opened, the ones found, and the best of this stretch between two deals. */
  private width = 0;
  private beam: Node[] = [];
  private next: Node[] = [];
  private at = 0;
  private depth = 0;
  private pool: Node[] = [];
  private seen = new Set<number>();
  private goal: Node | null = null;
  /** The most promising position before the next deal, for a hint when no way to win is found. */
  private hope: Node | null = null;

  constructor(s: State, widths = [12, 60]) {
    this.suits = s.suits; this.stock = s.stock; this.widths = widths.slice();
    this.root = { cols: s.cols.map((c) => c.up), down: s.cols.map((c) => c.down), left: s.stock.length, done: s.done.length, v: 0, key: 0, from: null, m: null };
    this.grade(this.root);
    this.begin();
  }

  private begin(): void {
    const w = this.widths.shift();
    if (w === undefined) { this.verdict = 'unknown'; return; }
    this.width = w; this.stretch([this.root]);
  }
  private stretch(from: Node[]): void { this.beam = from; this.next = []; this.at = 0; this.depth = 0; this.pool = from.slice(); this.seen = new Set(from.map((n) => n.key)); }

  /** Opens `n` more positions. */
  run(n: number): 'yes' | 'unknown' | undefined {
    while (n-- > 0 && !this.verdict) {
      if (this.at < this.beam.length) { this.open(this.beam[this.at++]); continue; }
      const kept = this.next.sort(better).slice(0, this.width);
      this.pool.push(...kept);
      if (this.pool.length > this.width * 12) { this.pool.sort(better); this.pool.length = this.width * 4; }
      this.beam = kept; this.next = []; this.at = 0;
      if (kept.length && ++this.depth < 70) continue;
      // The stretch is over: deal in the best positions.
      const first = this.pool.sort(better)[0];
      if (first && first !== this.root && first.left === this.root.left && (!this.hope || first.v > this.hope.v)) this.hope = first;
      const ready: Node[] = [];
      for (const p of this.pool) { if (ready.length >= this.width) break; const full = p.left > 0 ? this.fill(p) : null; if (full) ready.push(this.dealt(full)); }
      if (ready.length) this.stretch(ready); else this.begin();
    }
    return this.verdict;
  }

  /** After 'yes' the moves that win; otherwise those to the most promising position. */
  path(): Move[] {
    const list: Move[] = [];
    for (let n = this.goal ?? this.hope; n && n.m; n = n.from) list.push(n.m);
    return list.reverse();
  }

  /** Cards are dealt only when no column is empty: the longest rows give a card each. */
  private fill(p: Node): Node | null {
    for (let to = 0; to < COLS; to++) {
      if (p.cols[to].length) continue;
      let from = -1;
      for (let i = 0; i < COLS; i++) if (p.cols[i].length > 1 && (from < 0 || p.cols[i].length > p.cols[from].length)) from = i;
      if (from < 0) return null;
      const cols = p.cols.slice(), c = cols[from];
      cols[to] = c.slice(-1); cols[from] = c.slice(0, -1);
      p = { ...p, cols, down: p.down.slice(), from: p, m: [from, to, 1] };
    }
    return p;
  }
  private dealt(p: Node): Node {
    const row = this.stock.slice(p.left - COLS, p.left).reverse();
    const n: Node = { ...p, cols: p.cols.map((c, i) => [...c, row[i]]), down: p.down.slice(), left: p.left - COLS, from: p, m: DEAL };
    for (let i = 0; i < COLS; i++) this.tidy(n, i);
    this.grade(n);
    if (n.done === 8) { this.goal = n; this.verdict = 'yes'; }
    return n;
  }
  /** Length of the row in one suit at the front. */
  private front(c: number[]): number {
    let n = c.length ? 1 : 0;
    while (n < c.length && c[c.length - n - 1] % 13 === (c[c.length - n] % 13) + 1 && suitIn(c[c.length - n - 1], this.suits) === suitIn(c[c.length - n], this.suits)) n++;
    return n;
  }
  private tidy(n: Node, i: number): void {
    const c = n.cols[i];
    if (c.length >= 13 && rankOf(c[c.length - 1]) === 0 && this.front(c) >= 13) { n.cols[i] = c.slice(0, -13); n.done++; }
    if (!n.cols[i].length && n.down[i].length) { n.cols[i] = n.down[i].slice(-1); n.down[i] = n.down[i].slice(0, -1); }
  }

  /** How good a position looks, and its name. */
  private grade(n: Node): void {
    let v = n.done * 400, a = n.left | 0, b = 7;
    for (let i = 0; i < COLS; i++) {
      const c = n.cols[i], d = n.down[i].length;
      if (!c.length) { v += 55; continue; }
      v -= d * 17 + (d ? 6 : 0);
      let x = 17 + d, y = 31 + d, run = 1;
      for (let k = 0; k < c.length; k++) {
        const f = suitIn(c[k], this.suits) * 13 + (c[k] % 13);
        x = Math.imul(x ^ A[f], 0x5bd1e995) ^ (x >>> 13); y = Math.imul(y ^ B[f], 0x1b873593) ^ (y >>> 15);
        if (!k) continue;
        if (c[k - 1] % 13 === (c[k] % 13) + 1) { if (suitIn(c[k - 1], this.suits) === suitIn(c[k], this.suits)) { run++; v += 9 + run; } else { run = 1; v += 1; } }
        else { run = 1; v -= 12 + (c[k - 1] % 13 < c[k] % 13 ? 3 : 0); }
      }
      // A row that begins with a king on bare cloth is in nobody's way.
      if (!d && c[0] % 13 === 12) v += 10;
      a = (a + x) | 0; b = (b + y) | 0;
    }
    n.v = v; n.key = (a >>> 0) * 2097152 + (b >>> 11);
  }

  private open(p: Node): void {
    for (let from = 0; from < COLS; from++) {
      const c = p.cols[from], n = this.front(c);
      if (!n) continue;
      let bare = false;
      for (let to = 0; to < COLS; to++) {
        if (to === from) continue;
        const t = p.cols[to];
        if (!t.length) {
          // One empty column is as good as another.
          if (!bare && (n < c.length || p.down[from].length)) this.add(p, from, to, n);
          bare = true;
          continue;
        }
        // Exactly one length of the row fits there; to cut it is worth it only when it joins its own suit.
        const k = (t[t.length - 1] % 13) - (c[c.length - 1] % 13);
        if (k < 1 || k > n || (k < n && suitIn(t[t.length - 1], this.suits) !== suitIn(c[c.length - 1], this.suits))) continue;
        this.add(p, from, to, k);
      }
    }
  }
  private add(p: Node, from: number, to: number, k: number): void {
    const cols = p.cols.slice(), down = p.down.slice(), c = cols[from];
    cols[to] = cols[to].concat(c.slice(c.length - k)); cols[from] = c.slice(0, c.length - k);
    const n: Node = { cols, down, left: p.left, done: p.done, v: 0, key: 0, from: p, m: [from, to, k] };
    this.tidy(n, to); this.tidy(n, from);
    if (n.done === 8) { this.goal = n; this.verdict = 'yes'; return; }
    this.grade(n);
    if (this.seen.has(n.key)) return;
    this.seen.add(n.key);
    this.next.push(n);
  }
}
