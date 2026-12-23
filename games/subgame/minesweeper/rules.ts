// The field by its rules alone: no picture, no clock.
import { around, clears, deduce, type Found } from './solve';

declare const performance: { now(): number };
export interface Size { w: number; h: number; mines: number }
export const SIZES: readonly Size[] = [{ w: 9, h: 9, mines: 10 }, { w: 16, h: 16, mines: 40 }, { w: 30, h: 16, mines: 99 }];
export const LIMIT = { w: [8, 40], h: [8, 24], share: [0.08, 0.3] } as const;
/** An own size, put right where it goes too far. */
export function sane(s: Size): Size {
  const clamp = (v: number, low: number, high: number): number => Math.max(low, Math.min(high, Math.round(v)));
  const w = clamp(s.w, LIMIT.w[0], LIMIT.w[1]), h = clamp(s.h, LIMIT.h[0], LIMIT.h[1]);
  return { w, h, mines: clamp(s.mines, Math.ceil(w * h * LIMIT.share[0]), Math.floor(w * h * LIMIT.share[1])) };
}

export const CLOSED = -1, FLAG = -2, QUERY = -3;
/** What a move did: cells that opened, with their distance from the finger. */
export interface Move { open: { i: number; far: number }[]; hit: number }
export interface Kept { w: number; h: number; mines: number; pure: boolean; logic: boolean; mine: string; shown: string; first: number; clicks: number; hints: number; again: boolean }

export class Field {
  readonly size: Size;
  /** Whether a board without guessing is wanted. */
  readonly pure: boolean;
  readonly near: number[][];
  mine: Uint8Array;
  /** 0 to 8 is an open number, else CLOSED, FLAG or QUERY. */
  shown: Int8Array;
  first = -1;
  dealt = false;
  /** False when no board without guessing was found in time. */
  logic = true;
  result: '' | 'won' | 'lost' = '';
  hit = -1;
  clicks = 0;
  hints = 0;
  /** The same board a second time does not count. */
  again = false;
  private spent = 0;
  private random: () => number;
  constructor(size: Size, pure: boolean, random: () => number = Math.random) {
    this.size = size; this.pure = pure; this.random = random;
    this.near = around(size.w, size.h);
    this.mine = new Uint8Array(size.w * size.h);
    this.shown = new Int8Array(size.w * size.h).fill(CLOSED);
  }

  /** Lays the mines, away from the first cell and all round it. Works for `ms` at most and is asked again until it is true. */
  deal(first: number, ms = 12, patience = 3000): boolean {
    const free: number[] = [], start = performance.now();
    for (let i = 0; i < this.mine.length; i++) if (i !== first && !this.near[first].includes(i)) free.push(i);
    this.first = first;
    for (;;) {
      for (let k = 0; k < this.size.mines; k++) { const j = k + Math.floor(this.random() * (free.length - k)), t = free[k]; free[k] = free[j]; free[j] = t; }
      this.mine.fill(0);
      for (let k = 0; k < this.size.mines; k++) this.mine[free[k]] = 1;
      this.logic = this.pure && clears(this.mine, this.near, this.size.mines, first);
      const now = performance.now() - start;
      if (!this.pure || this.logic || this.spent + now > patience) return (this.dealt = true);
      if (now > ms) { this.spent += now; return false; }
    }
  }
  count(i: number): number { let n = 0; for (const j of this.near[i]) n += this.mine[j]; return n; }
  get flags(): number { let n = 0; for (const s of this.shown) if (s === FLAG) n++; return n; }
  /** Safe cells still closed. */
  get rest(): number { let n = -this.size.mines; for (const s of this.shown) if (s < 0) n++; return n; }

  private reach(from: number[], origin: number): Move {
    const out: Move = { open: [], hit: -1 }, queue: { i: number; far: number }[] = [];
    const w = this.size.w, far = (i: number): number => Math.hypot((i % w) - (origin % w), Math.floor(i / w) - Math.floor(origin / w));
    for (const i of from) if (this.mine[i]) { if (out.hit < 0) out.hit = i; } else queue.push({ i, far: far(i) });
    for (let q = 0; q < queue.length; q++) {
      const { i } = queue[q];
      if (this.shown[i] >= 0 || this.shown[i] === FLAG) continue;
      this.shown[i] = this.count(i);
      out.open.push(queue[q]);
      if (!this.shown[i]) for (const j of this.near[i]) if (this.shown[j] === CLOSED || this.shown[j] === QUERY) queue.push({ i: j, far: far(j) });
    }
    if (out.hit >= 0) { this.hit = out.hit; this.result = 'lost'; } else if (this.rest === 0) this.result = 'won';
    return out;
  }
  /** Opens one cell; null where nothing can be opened. */
  open(i: number): Move | null {
    if (this.result || !this.dealt || this.shown[i] >= 0 || this.shown[i] === FLAG) return null;
    this.clicks++;
    return this.reach([i], i);
  }
  /** What a press on an open number would open: all round it, once it has its flags. */
  round(i: number): number[] { return this.shown[i] > 0 ? this.near[i].filter((j) => this.shown[j] === CLOSED || this.shown[j] === QUERY) : []; }
  /** Whether a number has exactly as many flags beside it as it says. */
  full(i: number): boolean { return this.shown[i] > 0 && this.near[i].filter((j) => this.shown[j] === FLAG).length === this.shown[i]; }
  chord(i: number): Move | null {
    if (this.result || !this.full(i)) return null;
    const cells = this.round(i);
    if (!cells.length) return null;
    this.clicks++;
    return this.reach(cells, i);
  }
  /** Flag, with `ask` then a question mark, then nothing again. */
  mark(i: number, ask: boolean): boolean {
    const s = this.shown[i];
    if (this.result || s >= 0) return false;
    this.shown[i] = s === CLOSED ? FLAG : s === FLAG && ask ? QUERY : CLOSED;
    return true;
  }
  /** The fewest presses that open everything without flags. */
  least(): number {
    const seen = new Uint8Array(this.mine.length);
    let n = 0;
    for (let i = 0; i < seen.length; i++) {
      if (seen[i] || this.mine[i] || this.count(i)) continue;
      n++;
      const queue = [i];
      seen[i] = 1;
      while (queue.length) { const c = queue.pop()!; if (this.count(c)) continue; for (const j of this.near[c]) if (!seen[j]) { seen[j] = 1; queue.push(j); } }
    }
    for (let i = 0; i < seen.length; i++) if (!seen[i] && !this.mine[i]) n++;
    return n;
  }
  /**
   * What the open numbers prove, never what the flags claim: a safe cell, or first the mine without a flag that one
   * must know of to see it. `sure` tells whether any safe cell is known.
   */
  advise(): { kind: 'safe' | 'mine' | 'wrong' | 'none'; cell: number; why: number[]; sure: boolean } {
    const seen = new Int8Array(this.shown.length), known = new Map<number, number[]>();
    let left = this.size.mines;
    for (let i = 0; i < seen.length; i++) seen[i] = this.shown[i] >= 0 ? this.shown[i] : -1;
    for (;;) {
      const f: Found = deduce(seen, this.near, left);
      const by = (i: number): number[] => f.why.filter((n) => this.near[n].includes(i));
      const wrong = f.safe.find((i) => this.shown[i] === FLAG);
      if (wrong !== undefined) return { kind: 'wrong', cell: wrong, why: by(wrong), sure: true };
      if (f.safe.length) {
        // Beside the fewest numbers it is easiest to follow.
        const cell = f.safe.sort((a, b) => by(a).length - by(b).length)[0];
        let step = { kind: 'safe' as 'safe' | 'mine', cell, why: by(cell), sure: true };
        const order = [...known.keys()];
        for (;;) {
          const before = step.kind === 'safe' ? order : order.slice(0, order.indexOf(step.cell));
          const need = before.find((i) => this.shown[i] !== FLAG && step.why.some((n) => this.near[n].includes(i)));
          if (need === undefined) return step;
          step = { kind: 'mine', cell: need, why: known.get(need)!, sure: true };
        }
      }
      if (!f.mines.length) break;
      for (const i of f.mines) { seen[i] = -2; left--; known.set(i, by(i)); }
    }
    for (const [cell, why] of known) if (this.shown[cell] !== FLAG) return { kind: 'mine', cell, why, sure: false };
    return { kind: 'none', cell: -1, why: [], sure: false };
  }
  /** The same mines once more, begun at the same place. */
  replay(): Field {
    const f = new Field(this.size, this.pure, this.random);
    f.mine = this.mine.slice(); f.first = this.first; f.logic = this.logic; f.dealt = true; f.again = true;
    return f;
  }
  keep(): Kept {
    return { ...this.size, pure: this.pure, logic: this.logic, mine: this.mine.join(''), shown: Array.from(this.shown, (s) => 'qfc012345678'[s + 3]).join(''), first: this.first, clicks: this.clicks, hints: this.hints, again: this.again };
  }
  static from(k: Kept | null): Field | null {
    if (!k || typeof k.mine !== 'string' || typeof k.shown !== 'string' || !(k.w > 0) || k.mine.length !== k.w * k.h || k.shown.length !== k.w * k.h) return null;
    const f = new Field({ w: k.w, h: k.h, mines: k.mines }, k.pure);
    for (let i = 0; i < k.mine.length; i++) { f.mine[i] = k.mine[i] === '1' ? 1 : 0; f.shown[i] = 'qfc012345678'.indexOf(k.shown[i]) - 3; }
    f.logic = k.logic; f.first = k.first; f.clicks = k.clicks; f.hints = k.hints; f.again = k.again; f.dealt = true;
    return f;
  }
}
