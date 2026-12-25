// The rules without any picture. An animal has a habit m on a road from 0 to 100; every 1.4 seconds it does something near it.
// A click says yes to what just happened and pulls the habit there. Nothing else can be said.

export const BEAT = 1.4, PEAK = 0.7, EARLY = 0.2, LATE = 0.3, REST = 6, BEGIN = 8, BORED = 3, EMPTY = 1.5;
export interface Animal { id: string; sd: number; quick: number; patience: number; bag: number; other: number; ask: number }
/** `sd`: how far its acts scatter; `other`: how often it does something that has nothing to do with it; `ask`: how much better than usual is worth a yes. */
export const ANIMALS: Animal[] = [
  { id: 'dog', sd: 14, quick: 0.5, patience: 9, bag: 14, other: 0.25, ask: 0.3 }, { id: 'goat', sd: 16, quick: 0.45, patience: 8, bag: 14, other: 0.3, ask: 0.3 }, { id: 'hen', sd: 18, quick: 0.45, patience: 8, bag: 16, other: 0.35, ask: 0.3 }, { id: 'cat', sd: 13, quick: 0.6, patience: 5, bag: 12, other: 0.4, ask: 0 },
  { id: 'parrot', sd: 15, quick: 0.5, patience: 9, bag: 14, other: 0.35, ask: 0.3 }, { id: 'otter', sd: 9, quick: 0.5, patience: 14, bag: 10, other: 0.3, ask: 1.2 }, { id: 'horse', sd: 11, quick: 0.8, patience: 10, bag: 12, other: 0.2, ask: 0.05 }, { id: 'octopus', sd: 17, quick: 0.55, patience: 5, bag: 10, other: 0.35, ask: 0 }];
export const GOALS = [40, 70, 100], CLAPS = [4, 7, 10], FAIR = 10, SHOW = 10;
export interface Market { animal: number; goal: number; sand: number; wild: number }
export const MARKETS: Market[] = [{ animal: 0, goal: 40, sand: 40, wild: 1 }, { animal: 1, goal: 40, sand: 40, wild: 1 }, { animal: 2, goal: 55, sand: 70, wild: 1 }, { animal: 0, goal: 70, sand: 55, wild: 1.2 }, { animal: 4, goal: 70, sand: 75, wild: 1 }, { animal: 3, goal: 55, sand: 130, wild: 1.15 }, { animal: 6, goal: 70, sand: 150, wild: 1.2 }, { animal: 5, goal: 85, sand: 115, wild: 1.2 }, { animal: 7, goal: 85, sand: 130, wild: 1 }, { animal: 3, goal: 100, sand: 195, wild: 1.2 }];
/** Applause needed before the next animal may come in, in the order they come; then for the stage and for the last show. */
export const COMES: { animal: number; need: number }[] = [{ animal: 0, need: 0 }, { animal: 1, need: 23 }, { animal: 2, need: 48 }, { animal: 3, need: 74 }, { animal: 4, need: 94 }, { animal: 6, need: 140 }, { animal: 5, need: 170 }, { animal: 7, need: 200 }];
export const FAIRS = [0, 0, 0, 74, 0, 121, 0, 0, 0, 231], LAST = 250;
export const SHOP = [{ id: 'book', cost: 25 }, { id: 'ruler', cost: 30 }, { id: 'barrel', cost: 25 }, { id: 'hoop', cost: 25 }, { id: 'ladder', cost: 30 }, { id: 'swing', cost: 35 }, { id: 'trough', cost: 35 }] as const;

export function dice(seed: number): () => number { let s = (Math.imul(seed, 2654435761) ^ 0x5bd1e995) >>> 0; const next = (): number => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; for (let i = 0; i < 4; i++) next(); return next; }
const bell = (r: () => number): number => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
/** One act: how far it went, or something else entirely (`other` 0 sneeze, 1 scratch, 2 yawn, 3 shake), or the wrong hand. */
export interface Act { x: number; other: number; hand: boolean; big: boolean }
export type Said = 'better' | 'usual' | 'worse' | 'scared' | 'small' | 'lazy' | 'puzzled' | 'hand' | 'other' | 'late' | 'early';
export type News = 'act' | 'bored' | 'empty' | 'back' | 'learned' | 'out';

export class Lesson {
  m: number; t = 0; time = 0; rest = 0; why: 'bored' | 'empty' | '' = ''; act: Act; clicked = false; quiet = 0; treats: number; odd: number; far = 0; done = false; clicks = 0; last: { act: Act; at: number } | null = null; sd: number;
  constructor(readonly a: Animal, readonly goal: number, readonly rnd: () => number, start = BEGIN, wild = 1, readonly sand = 0) { this.m = start; this.sd = a.sd * wild; this.treats = a.bag; this.odd = a.other; this.act = this.next(); }
  private next(): Act { const r = this.rnd, big = this.a.id === 'otter' && r() < 0.25, x = this.m + bell(r) * this.sd * (big ? 3.5 : 1); return { x: Math.max(0, Math.min(125, x)), other: r() < this.odd ? Math.floor(r() * 4) : -1, hand: this.a.id === 'octopus' && r() < 0.25, big: big }; }
  /** The clicker. Tells what the animal understood. */
  click(): Said | null {
    if (this.rest > 0 || this.done) return null; const d = this.t - PEAK, q = this.act; if (d < -EARLY || this.clicked) return 'early';
    this.clicked = true; this.clicks++; this.quiet = 0; this.treats--; this.last = { act: q, at: d }; const odd = (): void => { this.odd = Math.min(0.6, this.odd + 0.04); };
    if (d > LATE) { odd(); return 'late'; } if (q.other >= 0) { odd(); return 'other'; } if (q.hand) { this.m = Math.max(0, this.m - 4); return 'hand'; }
    const up = q.x - this.m, k = this.a.id; let pull = this.a.quick, said: Said = up > 0.3 * this.sd ? 'better' : up > -0.3 * this.sd ? 'usual' : 'worse'; this.odd = Math.max(this.a.other * 0.5, this.odd - 0.02);
    if (k === 'cat' && up > 0.8 * this.sd) { pull *= 0.3; said = 'scared'; } if (k === 'parrot' && up > 0 && up < 0.6 * this.sd) { pull *= 0.2; said = 'small'; } if (k === 'horse' && up > 0.45 * this.sd) { pull *= 0.2; said = 'puzzled'; }
    if (k === 'otter' && Math.abs(up) < 1.2 * this.sd) { this.m = Math.max(0, this.m - 2); return 'lazy'; }
    this.m = Math.max(0, this.m + up * pull); this.far = Math.max(this.far, q.x); if (this.m >= this.goal) this.done = true; return said;
  }
  /** How near it is to walking off, 0 to 1. */
  get bored(): number { return this.quiet / this.a.patience; }
  step(dt: number): News | null {
    if (this.done) return null; this.time += dt; if (this.sand && this.time >= this.sand) { this.done = true; return 'out'; }
    if (this.rest > 0) { this.rest -= dt; if (this.rest > 0) return null; this.rest = 0; this.t = 0; this.quiet = 0; this.treats = this.why === 'empty' ? this.a.bag : this.treats; this.why = ''; this.act = this.next(); this.clicked = false; return 'back'; }
    this.t += dt; if (this.t < BEAT) return null; this.t -= BEAT; if (!this.clicked) this.quiet++;
    if (this.treats <= 0) { this.rest = REST; this.why = 'empty'; this.m = Math.max(0, this.m - EMPTY); return 'empty'; } if (this.quiet >= this.a.patience) { this.rest = REST; this.why = 'bored'; this.m = Math.max(0, this.m - BORED); return 'bored'; }
    this.act = this.next(); this.clicked = false; return 'act';
  }
}

// ───────── people of habit ─────────
export interface Hand { ask: (a: Animal) => number; ease: boolean; miss: number; other: number; wrong: number; common?: boolean }
export const WISE: Hand = { ask: (a) => a.ask, ease: true, miss: 0.02, other: 0.02, wrong: 0.1 }, SAME: Hand = { ask: () => 0.3, ease: true, miss: 0.02, other: 0.02, wrong: 0.1 }, PLAIN: Hand = { ask: () => 0.3, ease: true, miss: 0.1, other: 0.06, wrong: 0.2 }, NEW: Hand = { ask: () => -0.1, ease: true, miss: 0.2, other: 0.1, wrong: 0.4, common: true }, ANY: Hand = { ask: () => -9, ease: false, miss: 0.02, other: 0, wrong: 0.1 }, HARD: Hand = { ask: () => 1.5, ease: false, miss: 0.02, other: 0, wrong: 0.1 };
/** Plays a lesson with whole acts; seconds needed, or 0 when time or patience ends. */
export function play(l: Lesson, h: Hand, rnd: () => number, limit = 4000): number {
  while (l.time < limit && !l.done) {
    if (l.rest <= 0) { const q = l.act, a = l.a, z = (q.x - l.m) / l.sd, left = a.patience - l.quiet; let ask = h.ask(a); if (h.ease && a.id !== 'otter') ask -= left <= 1 ? 0.9 : left <= 2 ? 0.45 : 0; let want = q.other < 0 ? z >= ask : rnd() < h.other; if (q.hand && want && rnd() > h.wrong) want = false; if (want) { l.t = rnd() < h.miss ? PEAK + LATE + 0.1 : PEAK; l.click(); } l.t = BEAT; }
    const n = l.step(l.rest > 0 ? 0.2 : 0.0001); if (l.rest <= 0) l.time += BEAT; if (n === 'out' || (l.sand && l.time >= l.sand && !(l.done && l.m >= l.goal))) return 0;
  }
  return l.done && l.m >= l.goal ? l.time : 0;
}
