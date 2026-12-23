// Klondike: finds out whether a position can still be won, with all cards known, and by which moves.
// It searches in depth, most promising move first, never the same position twice, and can be run in small slices
// so that the game does not stop meanwhile.

import { DRAW, HOME, WASTE, rankOf, redOf, suitOf, type Move, type State } from './rules';

/** Like State, but stock and waste are one row in the order of drawing; `w` cards of it are turned. Lists are shared, never changed. */
interface Node { up: number[][]; down: number[][]; home: number[]; row: number[]; w: number }
/** `draws` moves of the stock, then the move itself. */
interface Step { m: Move; draws: number; v: number }
interface Frame { node: Node; steps: Step[]; at: number }

const A = new Int32Array(64), B = new Int32Array(64);
{ let a = 0x1234567; for (let i = 0; i < 64; i++) { a = Math.imul(a ^ (a >>> 15), 0x2c1b3c6d) + 0x9e3779b9; A[i] = a | 1; a = Math.imul(a ^ (a >>> 12), 0x297a2d39) + 0x7f4a7c15; B[i] = a | 1; } }

export type Verdict = 'yes' | 'no' | 'unknown';

export class Solver {
  /** undefined while still searching. */
  verdict: Verdict | undefined;
  private stack: Frame[] = [];
  private seen = new Set<number>();
  private count = 0;
  private round = 0;
  private start: Node;
  private step: number;
  private limit: number;
  private rounds: number;

  /** Each round looks at `limit` positions at most, in another order than the one before. */
  constructor(s: State, step: number, limit = 20000, rounds = 4) {
    this.step = step; this.limit = limit; this.rounds = rounds;
    this.start = { up: s.cols.map((c) => c.up), down: s.cols.map((c) => c.down), home: s.home, row: [...s.waste, ...[...s.stock].reverse()], w: s.waste.length };
    this.push(this.start);
  }

  /** Looks at `n` more positions. */
  run(n: number): Verdict | undefined {
    while (n-- > 0 && !this.verdict) {
      const f = this.stack[this.stack.length - 1];
      if (!f) { this.verdict = 'no'; break; }
      if (f.at >= f.steps.length) { this.stack.pop(); continue; }
      const next = this.make(f.node, f.steps[f.at++]);
      if (next.home[0] + next.home[1] + next.home[2] + next.home[3] === 52) { this.verdict = 'yes'; break; }
      const k = this.key(next);
      if (this.seen.has(k)) continue;
      this.seen.add(k);
      if (++this.count > this.limit) {
        if (++this.round >= this.rounds) { this.verdict = 'unknown'; break; }
        this.count = 0; this.seen.clear(); this.stack = [];
        this.push(this.start);
        continue;
      }
      this.push(next);
    }
    return this.verdict;
  }

  /** After 'yes': the moves that win, the turns of the stock included. */
  path(): Move[] {
    const list: Move[] = [];
    for (const f of this.stack) { const s = f.steps[f.at - 1]; for (let i = 0; i < s.draws; i++) list.push(DRAW); list.push(s.m); }
    return list;
  }

  private push(node: Node): void { this.stack.push({ node, steps: this.steps(node), at: 0 }); }

  private key(n: Node): number {
    let a = 0, b = 0;
    for (let i = 0; i < 7; i++) {
      const up = n.up[i];
      if (!up.length) continue;
      let x = 17, y = 31;
      for (const c of up) { x = Math.imul(x ^ A[c], 0x5bd1e995) ^ (x >>> 13); y = Math.imul(y ^ B[c], 0x1b873593) ^ (y >>> 15); }
      a = (a + x) | 0; b = (b + y) | 0;
    }
    for (const c of n.row) { a = (a + Math.imul(A[c], 0x3243f6a9)) | 0; b = (b + Math.imul(B[c], 0x2545f491)) | 0; }
    // With one card at a time every card of the row can be reached from anywhere; with three it depends on where one stands.
    const w = this.step === 1 || n.w === n.row.length || n.w % this.step === 0 ? 0 : n.w;
    a = (a ^ Math.imul(w + 1, 0x6a09e667)) >>> 0; b = (b ^ Math.imul(w + 7, 0x3c6ef372)) >>> 0;
    return a * 2097152 + (b >>> 11);
  }

  private make(n: Node, { m: [from, to, count], draws }: Step): Node {
    const up = n.up.slice(), home = n.home.slice();
    let { down, row, w } = n, cards: number[];
    if (from === WASTE) {
      w = this.turned(n, draws);
      cards = [row[w - 1]];
      row = row.slice(); row.splice(w - 1, 1); w--;
    } else if (from >= HOME) { home[from - HOME]--; cards = [(from - HOME) * 13 + home[from - HOME]]; }
    else {
      const u = up[from];
      cards = u.slice(u.length - count);
      up[from] = u.slice(0, u.length - count);
      if (!up[from].length && down[from].length) { down = down.slice(); up[from] = down[from].slice(-1); down[from] = down[from].slice(0, -1); }
    }
    if (to >= HOME) home[to - HOME]++; else up[to] = up[to].concat(cards);
    return { up, down, home, row, w };
  }

  private turned(n: Node, draws: number): number {
    let w = n.w;
    for (let i = 0; i < draws; i++) w = w === n.row.length ? 0 : Math.min(n.row.length, w + this.step);
    return w;
  }

  private steps(n: Node): Step[] {
    const list: Step[] = [], { up, down, home } = n, extra = this.round;
    const heads = up.map((u) => (u.length ? u[u.length - 1] : -1));
    const empty = up.findIndex((u) => !u.length);
    /** Both cards that could still want to lie on this one are home already. */
    const safe = (c: number): boolean => { const r = rankOf(c), o = redOf(c) ? 0 : 1; return r < 2 || (home[o] >= r && home[o + 2] >= r); };
    for (let i = 0; i < 7; i++) {
      const c = heads[i];
      if (c < 0 || home[suitOf(c)] !== rankOf(c)) continue;
      const s: Step = { m: [i, HOME + suitOf(c), 1], draws: 0, v: up[i].length === 1 && down[i].length ? 92 : 70 };
      if (safe(c)) return [s];
      list.push(s);
    }
    // Where a card can lie among the columns; two equal cards of the same colour are two different places.
    const places = (c: number, from: number): number[] => {
      const r = rankOf(c), red = redOf(c), out: number[] = [];
      if (r === 12) { if (empty >= 0) out.push(empty); return out; }
      for (let i = 0; i < 7; i++) if (i !== from && heads[i] >= 0 && rankOf(heads[i]) === r + 1 && redOf(heads[i]) !== red) out.push(i);
      return out;
    };
    for (let i = 0; i < 7; i++) {
      const u = up[i];
      for (let k = 0; k < u.length; k++) {
        const c = u[k];
        if (k === 0) {
          if (rankOf(c) === 12 && !down[i].length) continue;
          for (const to of places(c, i)) list.push({ m: [i, to, u.length], draws: 0, v: down[i].length ? 86 - down[i].length * (extra === 1 ? -2 : 1) : 40 });
        } else {
          // A part of a row moves only to free a card that can go home.
          const bare = u[k - 1];
          if (home[suitOf(bare)] === rankOf(bare)) for (const to of places(c, i)) list.push({ m: [i, to, u.length - k], draws: 0, v: 55 });
        }
      }
    }
    // Every card of the stock that can come to the top.
    if (n.row.length) {
      const tried = new Set<number>();
      let w = n.w;
      for (let draws = 0; draws < 60; draws++) {
        if (tried.has(w)) { if (w === 0 || draws > n.row.length + 2) break; }
        else {
          tried.add(w);
          if (w > 0) {
            const c = n.row[w - 1];
            if (home[suitOf(c)] === rankOf(c)) {
              const s: Step = { m: [WASTE, HOME + suitOf(c), 1], draws, v: 75 - draws * 0.2 };
              if (this.step === 1 && safe(c)) return [s];
              list.push(s);
            }
            for (const to of places(c, -1)) list.push({ m: [WASTE, to, 1], draws, v: (rankOf(c) === 12 ? 58 : extra === 2 ? 30 + rankOf(c) : 48 - rankOf(c)) - draws * 0.2 });
          }
        }
        w = w === n.row.length ? 0 : Math.min(n.row.length, w + this.step);
      }
    }
    // Back from home onto the columns: rarely needed, but sometimes the only way.
    for (let s = 0; s < 4; s++) if (home[s] > 2) for (const to of places(s * 13 + home[s] - 1, -1)) list.push({ m: [HOME + s, to, 1], draws: 0, v: 4 });
    if (extra > 2) for (const s of list) s.v += ((Math.imul(this.count + 77, A[(s.m[0] * 5 + s.m[1]) & 63]) >>> 16) % 24);
    return list.sort((a, b) => b.v - a.v);
  }
}
