// The rules of one evening for one player, without pictures or sound: which lantern a stroke meets, how exact it was,
// what it is worth. Times are seconds of the song. check-rules.mjs plays whole songs through this file.

export type Hand = 'L' | 'R';
export type Grade = 'perfect' | 'good' | 'miss';
export interface Note { t: number; hand: Hand | 'B'; grade?: Grade; }
export interface Roll { t: number; end: number; hits: number }
export interface Chart { notes: Note[]; rolls: Roll[] }

/** What a stroke or the passing of time brought. */
export type News =
  | { kind: 'hit'; note: Note; index: number; grade: 'perfect' | 'good'; off: number; hand: Hand }
  | { kind: 'miss'; note: Note; index: number; off: number | null }
  | { kind: 'both'; note: Note; index: number }
  | { kind: 'roll'; roll: Roll }
  | { kind: 'stray'; hand: Hand };

/** Seconds before or after the beat: perfect, good, and how far a stroke still takes a lantern (and spoils it). */
export const WINDOWS = [
  { perfect: 0.095, good: 0.19, reach: 0.23 },
  { perfect: 0.055, good: 0.115, reach: 0.15 },
  { perfect: 0.042, good: 0.09, reach: 0.115 },
];
const WORTH: Record<Grade, number> = { perfect: 1, good: 0.6, miss: 0 };
/** The second hand of a double stroke may come this much later. */
const TOGETHER = 0.1;
/** Share of light from which the first, second and third great lantern burns. */
export const GREAT = [0.6, 0.8, 0.95];

export class Round {
  combo = 0;
  best = 0;
  readonly count: Record<Grade, number> = { perfect: 0, good: 0, miss: 0 };
  /** Doubles really struck with both hands, and strokes inside rolls. */
  doubles = 0;
  rolled = 0;
  private next = 0;
  /** The furthest second reached. After a pause the song goes back a little, and a roll is not paid twice. */
  private front = -9;
  private half: { note: Note; index: number; hand: Hand; t: number } | null = null;

  constructor(readonly chart: Chart, readonly level: number) {}

  private get reach() { return WINDOWS[this.level].reach; }
  private settle(note: Note, grade: Grade): void {
    note.grade = grade;
    this.count[grade]++;
    this.combo = grade === 'miss' ? 0 : this.combo + 1;
    this.best = Math.max(this.best, this.combo);
  }

  /** Lanterns that have gone by. Call it every frame after the strokes of the frame, which may be a little older. */
  advance(t: number): News[] {
    const news: News[] = [], { notes } = this.chart;
    this.front = Math.max(this.front, t);
    while (this.next < notes.length && (notes[this.next].grade || notes[this.next].t + this.reach < t)) {
      const note = notes[this.next];
      if (!note.grade) { this.settle(note, 'miss'); news.push({ kind: 'miss', note, index: this.next, off: null }); }
      this.next++;
    }
    return news;
  }

  strike(hand: Hand, t: number): News {
    const { notes, rolls } = this.chart, w = WINDOWS[this.level], h = this.half;
    if (h && h.hand !== hand && t - h.t <= TOGETHER) {
      this.half = null;
      this.doubles++;
      return { kind: 'both', note: h.note, index: h.index };
    }
    // The nearest lantern of this hand, so that one left out does not drag the following ones along.
    let at = -1, near = w.reach;
    for (let i = this.next; i < notes.length && notes[i].t <= t + w.reach; i++) {
      const n = notes[i], far = Math.abs(n.t - t);
      if (!n.grade && (n.hand === hand || n.hand === 'B') && far <= near) { near = far; at = i; }
    }
    if (at >= 0) {
      const note = notes[at], off = t - note.t, grade: Grade = near <= w.perfect ? 'perfect' : near <= w.good ? 'good' : 'miss';
      this.settle(note, grade);
      if (grade === 'miss') return { kind: 'miss', note, index: at, off };
      if (note.hand === 'B') this.half = { note, index: at, hand, t };
      return { kind: 'hit', note, index: at, grade, off, hand };
    }
    const roll = rolls.find((r) => t >= r.t - 0.08 && t <= r.end + 0.08);
    if (roll) { if (t > this.front - 0.25) { roll.hits++; this.rolled++; } return { kind: 'roll', roll }; }
    // The wrong hand ends the row, so that beating with both hands all the time is no way to the top. Drumming into a rest is free.
    if (notes.slice(Math.max(0, this.next - 1), this.next + 8).some((n) => n.hand !== 'B' && n.hand !== hand && Math.abs(n.t - t) <= w.good)) this.combo = 0;
    return { kind: 'stray', hand };
  }

  get done(): number { return this.count.perfect + this.count.good + this.count.miss; }
  /** How brightly the lane is lit, 0 to 1 of the whole song. */
  get light(): number { return (this.count.perfect * WORTH.perfect + this.count.good * WORTH.good) / Math.max(1, this.chart.notes.length); }
  get greats(): number { return GREAT.filter((g) => this.light >= g).length; }
  /** A million for a faultless song, a little more for doubles and rolls. */
  get score(): number {
    return Math.round((900000 * this.light + 100000 * this.best / Math.max(1, this.chart.notes.length) + 1000 * this.doubles + 300 * this.rolled) / 10) * 10;
  }
}
