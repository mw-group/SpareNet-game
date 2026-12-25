// Upstairs Billiards, a whole match: frames one after another, the strokes that lead through them, the score. No
// drawing. A match is made of moves with running numbers; the same moves lead to the same match on every machine.

import type { Frame, Game, Report, Seat, Shot } from './rules';
import { answer, begin, judge, newFrame, other, pass, rack } from './rules';
import { Table } from './physics';
import { lay, type Puzzle } from './puzzles';

export type Mode = 'solo' | 'duo' | 'online' | 'free' | 'puzzle';
export interface Setup {
  mode: Mode; game: Game;
  /** Frames to win. */
  race: number;
  /** Strength of the computer, 0 to 2. */
  skill: number;
  seed: number;
  names: [string, string]; faces: [string, string];
  /** The seat of the player at this machine, when the other one sits elsewhere. */
  me: Seat;
  /** A trick shot, and its number. */
  puzzle?: number; trick?: Puzzle;
}

/** What a player can do. `n` counts the moves of the match, so that nothing is done twice. */
export type Move =
  | { k: 'shot'; n: number; shot: Shot }
  | { k: 'pick'; n: number; pick: 'take' | 'back' }
  | { k: 'pass'; n: number }
  | { k: 'give'; n: number; seat: Seat };

/** How it lies after a stroke, sent by the one who struck: on machines that should differ, this counts. */
export interface Rest { n: number; sum: number; f: Frame; balls: [id: number, x: number, y: number, on: number][] }
export interface Tally { strokes: number; pots: number; fouls: number; run: number; best: number }

export class Match {
  readonly setup: Setup;
  wins: [number, number] = [0, 0];
  frames = 0;
  n = 0;
  f: Frame;
  t: Table;
  before: Table;
  shot: Shot | null = null;
  tally: [Tally, Tally] = [{ strokes: 0, pots: 0, fouls: 0, run: 0, best: 0 }, { strokes: 0, pots: 0, fouls: 0, run: 0, best: 0 }];

  constructor(setup: Setup) {
    this.setup = setup;
    this.f = newFrame(setup.game, 0, setup.seed);
    this.t = rack(setup.game, setup.seed);
    this.before = this.t;
    this.open();
  }
  /** Rack for the frame that comes now. The first break is drawn by lot between two people, after that it changes. */
  private open(): void {
    const s = this.setup, seed = (s.seed + this.frames * 7919) % 2147483646, first = s.mode === 'online' ? s.seed % 2 : 0;
    this.f = newFrame(s.game, ((first + this.frames) % 2) as Seat, seed);
    this.t = rack(s.game, seed);
    if (s.trick) { this.t = lay(s.trick); this.f.hand = ''; }
    this.before = this.t;
  }
  get winner(): Seat | null { const w = this.wins; return w[0] >= this.setup.race ? 0 : w[1] >= this.setup.race ? 1 : null; }

  strike(shot: Shot): void {
    this.shot = shot;
    this.before = this.t.copy();
    begin(this.t, shot);
  }
  /** The balls have come to rest: what did it lead to? */
  judged(): Report {
    const me = this.f.turn, y = this.tally[me];
    this.t.settle();
    const r = judge(this.f, this.before, this.t, this.t.notes, this.shot!);
    y.strokes++;
    if (r.foul) { y.fouls++; y.run = 0; }
    else { y.pots += r.down.length; y.run += r.down.length; y.best = Math.max(y.best, y.run); }
    if (!r.stays) y.run = 0;
    return r;
  }
  rest(): Rest { return { n: this.n, sum: this.t.sum(), f: JSON.parse(JSON.stringify(this.f)) as Frame, balls: this.t.balls.map((b) => [b.id, Math.round(b.x * 1e6), Math.round(b.y * 1e6), b.on ? 1 : 0]) }; }
  /** Take over how it lies on the other machine. True when it was not the same here. */
  adopt(r: Rest): boolean {
    if (r.sum === this.t.sum() && r.f.turn === this.f.turn && r.f.phase === this.f.phase) return false;
    this.f = r.f;
    for (const [id, x, y, on] of r.balls) { const b = this.t.ball(id); b.x = x / 1e6; b.y = y / 1e6; b.on = !!on; }
    return true;
  }
  /** After judged() (and adopt()): count the frame if it is over, and the move. */
  close(): void { this.n++; if (this.f.phase === 'over' && this.f.winner !== null) this.wins[this.f.winner]++; }

  pick(p: 'take' | 'back'): void { const t = answer(this.f, p); if (t) { this.t = t; this.before = t; } this.n++; }
  pass(): void { this.tally[this.f.turn].fouls++; pass(this.f); this.close(); }
  give(seat: Seat): void { this.f.phase = 'over'; this.f.winner = other(seat); this.f.why = 'left'; this.wins[other(seat)] = this.setup.race; this.n++; }
  next(): void { this.frames++; this.open(); }
}
