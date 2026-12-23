// One fight on two machines, without pictures and without knowing how the bytes travel.
//
// Both machines play the same rules from the same buttons. Own buttons count a few steps later than they are pressed
// (`delay`), so that most of the way to the other machine is already behind them when they are needed. What has not
// arrived yet is guessed: the other one goes on holding what was held last. When the truth arrives and is different,
// the fight goes back to that step and is played again up to the present within one frame. So nobody waits for the
// other one, both have the same delay on their own hands, and a step whose buttons are known is the same on both.
//
// check-line.mjs plays whole fights over a bad line and compares both sides.

import { Fight, type Fig, type Happening, type Moment, type Shot } from './rules';
import { FIGHTERS, type FighterDef, type Move, type MoveId } from './fighters';

/** The fight runs at most this many steps ahead of what is known of the other one; then it stands still. */
export const AHEAD = 15;
/** Every so many steps both compare a number made of the whole state. */
const CHECK = 60;

/** Buttons as runs: held so many steps, which. */
type Runs = [steps: number, keys: number][];

/** What one machine tells the other 20 times a second. A lost one does no harm: the next one holds all that was not yet confirmed. */
export interface Packet {
  /** Which page speaks; a page that was loaded again has a new number. */
  g: number;
  /** The first step told of, and the buttons from there on. */
  f: number; r: Runs;
  /** Up to which step the other one's buttons are known here. */
  a: number;
  /** The present step here. */
  t: number;
  /** A checked step and its number. */
  c: [number, number];
}

/** The whole fight for a page that was loaded again. */
export interface Whole { m: string; r: [Runs, Runs]; k: [number, number]; d: number }

const packed = (list: number[], from: number, to: number): Runs => {
  const out: Runs = [];
  for (let i = from; i <= to; i++) { const v = list[i] ?? 0, last = out[out.length - 1]; if (last && last[1] === v) last[0]++; else out.push([1, v]); }
  return out;
};

/** A number made of everything that counts in a moment. */
export function digest(m: Moment): number {
  let h = 2166136261;
  const add = (n: number): void => { h = Math.imul(h ^ (Math.round(n * 1000) | 0), 16777619); };
  add(m.frame); add(m.clock); add(m.stop); add(m.t); add(m.round); add(m.winner ?? 9);
  for (const f of m.figs) { for (const n of [f.x, f.y, f.vx, f.vy, f.face, f.t, f.hits, f.hp, f.meter, f.stun, f.combo, f.wins, f.slide, f.keys, f.want, f.wantAge, f.tapAge, f.safe]) add(n); for (let i = 0; i < f.state.length; i++) add(f.state.charCodeAt(i)); }
  for (const s of m.shots) for (const n of [s.id, s.x, s.y, s.age, s.hits]) add(n);
  return h >>> 0;
}

// A moment as text. Puppets and moves go by name, because the rules compare them by identity.
const nameOf = (m: Move, d: FighterDef): unknown => Object.keys(d.moves).find((k) => d.moves[k as MoveId] === m) ?? m;
function toText(m: Moment): string {
  const move = (v: Move | null, d: FighterDef): unknown => v && nameOf(v, d);
  return JSON.stringify({ ...m, figs: m.figs.map((f) => ({ ...f, def: f.def.id, move: move(f.move, f.def), throwing: move(f.throwing, f.def) })), shots: m.shots.map((s) => ({ ...s, move: move(s.move, m.figs[s.owner].def) })) });
}
function fromText(text: string): Moment {
  const m = JSON.parse(text) as Moment, move = (v: unknown, d: FighterDef): Move | null => (typeof v === 'string' ? d.moves[v as MoveId] : (v as Move | null));
  const figs = m.figs.map((f) => { const def = FIGHTERS[f.def as unknown as string]; return { ...f, def, move: move(f.move, def), throwing: move(f.throwing, def) }; }) as [Fig, Fig];
  return { ...m, figs, shots: m.shots.map((s) => ({ ...s, move: move(s.move, figs[s.owner].def) })) as Shot[] };
}

/** These are only told when they are certain: nobody shall see a victory taken back. */
const GRAVE: Happening['kind'][] = ['ko', 'time', 'over'];

export class Duel {
  /** The present, partly guessed. */
  readonly fight: Fight;
  /** Steps between a press and its effect. */
  delay = 3;
  /** Up to this step everything is certain. */
  sure = 0;
  /** The fight is over on both machines alike, and who won. */
  winner: 0 | 1 | 2 | null = null;
  /** The two machines have become different. Never seen so far, but looked for. */
  split = false;
  /** How far both puppets jumped in the last step because a guess was wrong. */
  moved: [number, number] = [0, 0];
  /** Set by the test: called once for each certain step, in order. */
  onSure: ((m: Moment, events: Happening[]) => void) | null = null;
  /** For the test and the display: how often and how far it went back. */
  readonly seen = { back: 0, steps: 0, most: 0, waits: 0 };

  private readonly foe: 0 | 1;
  /** Buttons by step, and up to which step they are known. */
  private keys: [number[], number[]] = [[], []];
  private known: [number, number] = [0, 0];
  /** What the other one was guessed to hold. */
  private guess: number[] = [];
  private moments = new Map<number, Moment>();
  private happened = new Map<number, Happening[]>();
  /** What has been shown, so that a second pass does not show it again. */
  private shown: { step: number; e: Happening; pass: number }[] = [];
  private pass = 0;
  private wrong = Infinity;
  private acked = 0;
  private check: [number, number] = [0, 0];
  private checks = new Map<number, number>();
  private theirs = new Map<number, number>();
  /** The page the other one speaks from; null takes any. */
  private page: number | null = null;

  readonly side: 0 | 1;
  readonly me: number;

  constructor(a: string, b: string, side: 0 | 1, me: number) {
    this.side = side; this.me = me;
    this.fight = new Fight(a, b);
    this.foe = side ? 0 : 1;
    this.moments.set(0, this.fight.save());
  }

  get frame(): number { return this.fight.frame; }
  /** Would the next step go too far ahead of what is known? */
  get waiting(): boolean { return this.frame - this.known[this.foe] >= AHEAD; }

  /** Between rounds the hands are quiet: the moment to change the delay. */
  get calm(): boolean { return this.fight.phase === 'intro' && this.fight.t < 40; }

  /** One step of the present with the buttons held here. False when it has to wait. What is new to see is in fight.events. */
  step(held: number): boolean {
    this.moved = [0, 0];
    if (this.waiting) { this.seen.waits++; this.replay(); this.fight.events = this.settle([]); return false; }
    // Own buttons are fixed for a step in the near future. With a longer delay than before the gap is filled with them.
    const mine = this.keys[this.side];
    for (let i = this.known[this.side] + 1; i <= this.frame + 1 + this.delay; i++) { mine[i] = held; this.known[this.side] = i; }
    const news = this.replay();
    this.one(news);
    this.fight.events = this.settle(news);
    return true;
  }

  private one(news: Happening[]): void {
    const n = this.frame + 1, foe = this.keys[this.foe], theirs = n <= this.known[this.foe] ? foe[n] : foe[this.known[this.foe]] ?? 0, mine = this.keys[this.side][n] ?? 0;
    this.guess[n] = theirs;
    this.fight.step(this.side ? theirs : mine, this.side ? mine : theirs);
    this.moments.set(n, this.fight.save());
    this.happened.set(n, this.fight.events);
    for (const e of this.fight.events) if (!GRAVE.includes(e.kind) && !this.old(n, e)) news.push(e);
  }

  /** Has this been shown already, at this step or, by a wrong guess, a little beside it? */
  private old(step: number, e: Happening): boolean {
    const q = this.shown.find((s) => s.pass !== this.pass && s.e.kind === e.kind && s.e.side === e.side && s.e.move === e.move && s.e.combo === e.combo && Math.abs(s.step - step) <= 10);
    if (q) { q.pass = this.pass; q.step = step; return true; }
    this.shown.push({ step, e, pass: this.pass });
    // Something that was long ago is not worth a late flash.
    return false;
  }

  /** Go back to the first wrong guess and play again to the present. */
  private replay(): Happening[] {
    const news: Happening[] = [], to = this.frame;
    this.pass++;
    if (this.wrong > to) { this.wrong = Infinity; return news; }
    const [a, b] = this.fight.figs, was = [a.x, b.x], from = this.wrong;
    this.wrong = Infinity;
    this.seen.back++; this.seen.steps += to - from + 1; this.seen.most = Math.max(this.seen.most, to - from + 1);
    this.fight.load(this.moments.get(from - 1)!);
    while (this.frame < to) this.one(news);
    this.pass++;
    const now = this.fight.figs;
    this.moved = [was[0] - now[0].x, was[1] - now[1].x];
    return news;
  }

  /** Steps that have become certain: compare them, tell the grave news, forget what is behind. */
  private settle(news: Happening[]): Happening[] {
    const to = Math.min(this.frame, this.known[this.foe]);
    while (this.sure < to) {
      this.sure++;
      const m = this.moments.get(this.sure)!, events = this.happened.get(this.sure) ?? [];
      for (const e of events) if (GRAVE.includes(e.kind)) news.push(e);
      if (m.phase === 'over' && this.winner === null) this.winner = m.winner;
      if (this.sure % CHECK === 0) { const n = digest(m); this.check = [this.sure, n]; this.checks.set(this.sure, n); this.checks.delete(this.sure - CHECK * 20); this.compare(this.sure); }
      this.onSure?.(m, events);
      this.moments.delete(this.sure - 1); this.happened.delete(this.sure - 1);
    }
    if (this.shown.length > 60) this.shown = this.shown.filter((s) => s.step > this.sure - 20);
    return news;
  }

  private compare(step: number): void {
    const a = this.checks.get(step), b = this.theirs.get(step);
    if (a === undefined || b === undefined) return;
    if (a !== b) this.split = true;
    this.theirs.delete(step);
  }

  // ───────── To and from the other machine ─────────

  tell(): Packet {
    const from = this.acked + 1, to = this.known[this.side];
    return { g: this.me, f: from, r: packed(this.keys[this.side], from, to), a: this.known[this.foe], t: this.frame, c: this.check };
  }

  /** News from the other machine; old and doubled ones do no harm. Returns false when it was not for this fight. */
  hear(p: Packet): boolean {
    if (this.page !== null && p.g !== this.page) return false;
    this.take(p.f, p.r);
    this.acked = Math.max(this.acked, p.a);
    if (p.c[0] > 0 && p.c[0] > this.sure - CHECK * 10) { this.theirs.set(p.c[0], p.c[1]); this.compare(p.c[0]); }
    return true;
  }

  private take(from: number, runs: Runs): void {
    const foe = this.keys[this.foe];
    let n = from;
    // A hole can not be: what was lost is told again. Should there be one, wait for the next news.
    if (from > this.known[this.foe] + 1) return;
    for (const [steps, keys] of runs) for (let i = 0; i < steps; i++, n++) {
      if (n <= this.known[this.foe]) continue;
      foe[n] = keys; this.known[this.foe] = n;
      if (n <= this.frame && this.guess[n] !== keys) this.wrong = Math.min(this.wrong, n);
    }
  }

  /** The end, told by a message that can not get lost: the last seconds of buttons, then nothing more. */
  last(): { f: number; r: Runs; w: number | null } { const to = this.known[this.side], f = Math.max(1, to - 400); return { f, r: packed(this.keys[this.side], f, to), w: this.winner }; }
  hearLast(p: { f: number; r: Runs }): void { this.take(p.f, p.r); this.take(this.known[this.foe] + 1, [[600, 0]]); }

  /** For a page that was loaded again: the last certain moment and the buttons since. From now on only page `page` counts. */
  whole(page: number): Whole {
    this.page = page;
    // Buttons that are there but not yet settled into the fight belong to it.
    const at = this.sure, m = this.moments.get(at)!;
    return { m: toText(m), r: [packed(this.keys[0], at + 1, this.known[0]), packed(this.keys[1], at + 1, this.known[1])], k: [this.known[0], this.known[1]], d: this.delay };
  }

  static from(w: Whole, side: 0 | 1, me: number): Duel {
    const m = fromText(w.m), d = new Duel(m.figs[0].def.id, m.figs[1].def.id, side, me);
    d.fight.load(m); d.sure = m.frame; d.moments.clear(); d.moments.set(m.frame, m);
    for (const s of [0, 1] as const) { let n = m.frame; for (const [steps, keys] of w.r[s]) for (let i = 0; i < steps; i++) d.keys[s][++n] = keys; d.known[s] = w.k[s]; }
    d.acked = w.k[side]; d.delay = w.d;
    if (m.phase === 'over') d.winner = m.winner;
    return d;
  }
}
