// The rules of one dance for one player, without pictures or sound: press the arrows of a row in order, then strike once
// on the beat. Times are seconds of the song. check-rules.mjs dances whole songs through this file.

/** Left, down, up, right. */
export type Dir = 0 | 1 | 2 | 3;
export type Grade = 'perfect' | 'good' | 'fair' | 'miss';
/** One row of arrows and the moment of its strike. */
export interface Row { keys: Dir[]; t: number; bar: number; grade?: Grade; off?: number }

/** Seconds beside the beat for each level. A strike beyond `fair` is a miss. */
export const WINDOWS = [
  { perfect: 0.075, good: 0.14, fair: 0.22 },
  { perfect: 0.055, good: 0.11, fair: 0.18 },
  { perfect: 0.042, good: 0.09, fair: 0.15 },
];
export const WORTH: Record<Grade, number> = { perfect: 1, good: 0.7, fair: 0.4, miss: 0 };
/** Share of the dance from which the first, second and third star shines. */
export const STARS = [0.45, 0.7, 0.9];

export type News =
  | { kind: 'step'; at: number; row: Row }
  /** A wrong arrow. `back`: the row begins again. */
  | { kind: 'slip'; at: number; back: boolean; row: Row }
  | { kind: 'grade'; grade: Grade; row: Row; index: number; why: 'late' | 'early' | 'unfinished' | 'none' }
  /** A strike long before the beat with arrows still to press: it costs nothing. */
  | { kind: 'idle' };

export class Dance {
  /** Arrows of the present row already pressed. */
  at = 0;
  index = 0;
  /** Bars danced without a miss, perfects one after another, and the longest of these. */
  chain = 0;
  perfects = 0;
  best = 0;
  readonly count: Record<Grade, number> = { perfect: 0, good: 0, fair: 0, miss: 0 };

  constructor(readonly rows: Row[], readonly level: number) {}
  get row(): Row | null { return this.rows[this.index] ?? null; }
  private get window() { return WINDOWS[this.level]; }

  private settle(grade: Grade, why: 'late' | 'early' | 'unfinished' | 'none', off?: number): News {
    const row = this.rows[this.index], index = this.index;
    row.grade = grade; row.off = off;
    this.count[grade]++;
    this.chain = grade === 'miss' ? 0 : this.chain + 1;
    this.perfects = grade === 'perfect' ? this.perfects + 1 : 0;
    this.best = Math.max(this.best, this.perfects);
    this.index++;
    this.at = 0;
    return { kind: 'grade', grade, row, index, why };
  }

  press(dir: Dir): News | null {
    const row = this.row;
    if (!row || this.at >= row.keys.length) return null;
    if (row.keys[this.at] === dir) { this.at++; return { kind: 'step', at: this.at, row }; }
    // Beginners keep what they have; from the second level on a wrong arrow sends the row back to its start.
    const back = this.level > 0;
    if (back) this.at = 0;
    return { kind: 'slip', at: this.at, back, row };
  }

  strike(t: number): News {
    const row = this.row, w = this.window;
    if (!row) return { kind: 'idle' };
    const off = t - row.t, far = Math.abs(off);
    if (this.at < row.keys.length) return far > w.fair ? { kind: 'idle' } : this.settle('miss', 'unfinished', off);
    if (far > w.fair) return this.settle('miss', off < 0 ? 'early' : 'late', off);
    return this.settle(far <= w.perfect ? 'perfect' : far <= w.good ? 'good' : 'fair', off < 0 ? 'early' : 'late', off);
  }

  /** Rows that have gone by. Call it every frame after the presses of the frame, which may be a little older. */
  advance(t: number): News[] {
    const news: News[] = [];
    while (this.row && this.row.t + this.window.fair < t) news.push(this.settle('miss', this.at < this.row.keys.length ? 'unfinished' : 'none'));
    return news;
  }

  get done(): number { return this.index; }
  /** 0 to 1 of the whole dance. */
  get shine(): number { return (Object.keys(WORTH) as Grade[]).reduce((s, g) => s + this.count[g] * WORTH[g], 0) / Math.max(1, this.rows.length); }
  get stars(): number { return STARS.filter((s) => this.shine >= s).length; }
  get score(): number { return Math.round((880000 * this.shine + 120000 * this.best / Math.max(1, this.rows.length)) / 10) * 10; }
}

/** The same numbers from the same seed on every machine. */
export function dice(seed: number): () => number {
  let s = seed >>> 0;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let x = Math.imul(s ^ (s >>> 15), 1 | s); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };
}
