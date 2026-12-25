// The rules of an evening: whose turn it is, what was guessed when, who gets how many points. Only events change it, and the
// same events in the same order give the same match on every machine; a player who reloads the page simply hears them all again.
// No picture, no sound, no clock of its own: whoever leads the room (tend) says when a time is over.

import { learn, type Deal, type Mix } from './deck';
import type { Drawing } from './doodles';
import type { Stroke } from '../../../engine/api/sketch';
import type { Tongue } from './words';

/** `name` is what the player typed; without one the cat's own name is used. */
export interface Seat { seat: number; cat: number; name?: string }
/** The rules of a game and all the words in it: whoever opens it sends this to the others. */
export interface Setup extends Deal {
  tongue: Tongue; mix: Mix; seats: Seat[]; laps: number; seconds: number; seed: number;
  /** 'line': everybody guesses on the own machine. 'table': one device, the guesses are called out, the first right one ends the turn. 'solo': the computer draws. */
  way: 'line' | 'table' | 'solo';
  /** For 'solo': what is drawn, turn by turn. */
  pictures?: Drawing[];
}
export type Event =
  | { k: 'ready' } // table only: the device has changed hands
  | { k: 'pick'; word: number; at: number }
  | { k: 'stroke'; s: Stroke } | { k: 'undo' } | { k: 'clear' }
  | { k: 'try'; seat: number; text: string }
  | { k: 'hit'; seat: number; at: number }
  | { k: 'back'; turn: number; at: number } // table only: the wrong cat was tapped, the drawing goes on
  | { k: 'stop'; turn: number; at: number }
  | { k: 'go'; turn: number; at: number }
  | { k: 'gone'; seat: number; at: number }
  | { k: 'heart'; seat: number; turn: number };

export type Phase = 'pass' | 'pick' | 'draw' | 'show' | 'end';
export interface Sheet { seat: number; word: number; strokes: Stroke[]; hearts: number[]; hits: number; /** Points the guessers got for it. */ won: number }
export interface Line { seat: number; text: string; what: 'try' | 'hit' | 'word' | 'gone' }

export const PICK = 15, SHOW = 7, HEARTS = 2;
/** What a right guess brings: more the sooner it comes, and a little more for the first. */
export const worth = (part: number, first: boolean): number => Math.round((50 + 50 * Math.max(0, Math.min(1, 1 - part))) / 5) * 5 + (first ? 20 : 0);

export class Match {
  phase: Phase; turn = 0; /** When the phase began, seconds on the clock that all share. */ since: number;
  word = -1; readonly points = new Map<number, number>(); readonly gone = new Set<number>();
  /** Points of this turn. */
  gains = new Map<number, number>(); hits: number[] = [];
  sheets: Sheet[] = []; lines: Line[] = [];
  /** Drawings thrown into the bin in this turn: one step back brings them out again. */
  wiped: Stroke[][] = []; private spent = 0;
  readonly offers: number[][]; readonly turns: number;
  readonly set: Setup;
  constructor(set: Setup, at: number) {
    this.set = set; learn(set.deck);
    this.turns = set.way === 'solo' ? set.pictures!.length : set.seats.length * set.laps;
    this.offers = set.offers; this.since = at;
    this.phase = set.way === 'table' ? 'pass' : 'pick';
    set.seats.forEach((s) => this.points.set(s.seat, 0));
  }
  get drawer(): number { return this.set.way === 'solo' ? -1 : this.set.seats[this.turn % this.set.seats.length].seat; }
  get lap(): number { return Math.floor(this.turn / this.set.seats.length) + 1; }
  get choice(): number[] { return this.offers[this.turn]; }
  get guessers(): number[] { return this.set.seats.map((s) => s.seat).filter((s) => s !== this.drawer && !this.gone.has(s)); }
  get sheet(): Sheet | null { return this.phase === 'draw' || this.phase === 'show' ? this.sheets[this.sheets.length - 1] : null; }
  /** Seconds of the present phase. */
  get span(): number { return this.phase === 'pick' ? PICK : this.phase === 'draw' ? this.set.seconds : this.phase === 'show' ? SHOW : 0; }
  get order(): number[] { return this.set.seats.map((s) => s.seat).sort((a, b) => this.points.get(b)! - this.points.get(a)!); }
  hearts(turn: number): number { return this.sheets[turn]?.hearts.length ?? 0; }

  /** What the leader has to say by now, if anything. */
  tend(now: number): Event | null {
    const over = now - this.since;
    if (this.phase === 'pick' && over > PICK + (this.gone.has(this.drawer) ? 0 : 1)) return { k: 'pick', word: this.choice[0], at: now };
    if (this.phase === 'draw' && over > this.set.seconds) return { k: 'stop', turn: this.turn, at: now };
    if (this.phase === 'show' && over > SHOW && this.set.way !== 'table') return { k: 'go', turn: this.turn, at: now };
    return null;
  }

  /** Takes an event; false if it came too late or makes no sense now. */
  take(e: Event): boolean {
    switch (e.k) {
      case 'ready': if (this.phase !== 'pass') return false; this.phase = 'pick'; return true;
      case 'pick':
        if (this.phase !== 'pick') return false;
        this.word = e.word; this.phase = 'draw'; this.since = e.at; this.hits = []; this.gains = new Map(); this.lines = []; this.wiped = [];
        this.sheets.push({ seat: this.drawer, word: e.word, strokes: [], hearts: [], hits: 0, won: 0 }); return true;
      case 'stroke': if (this.phase !== 'draw') return false; this.sheet!.strokes.push(e.s); return true;
      case 'undo': if (this.phase !== 'draw') return false; if (this.sheet!.strokes.length) this.sheet!.strokes.pop(); else this.sheet!.strokes = this.wiped.pop() ?? []; return true;
      case 'clear': if (this.phase !== 'draw' || !this.sheet!.strokes.length) return false; this.wiped.push(this.sheet!.strokes); this.sheet!.strokes = []; return true;
      case 'try': if (this.phase !== 'draw' || this.hits.includes(e.seat)) return false; this.lines.push({ seat: e.seat, text: e.text, what: 'try' }); return true;
      case 'hit': {
        if (this.phase !== 'draw' || this.hits.includes(e.seat) || e.seat === this.drawer) return false;
        this.gains.set(e.seat, worth((e.at - this.since) / this.set.seconds, !this.hits.length)); this.hits.push(e.seat); this.sheet!.hits = this.hits.length;
        this.lines.push({ seat: e.seat, text: '', what: 'hit' });
        if (this.set.way !== 'line' || this.guessers.every((s) => this.hits.includes(s))) this.close(e.at);
        return true;
      }
      case 'back':
        if (this.set.way !== 'table' || this.phase !== 'show' || e.turn !== this.turn || !this.hits.length) return false;
        this.gains.forEach((v, s) => this.points.set(s, this.points.get(s)! - v));
        this.gains = new Map(); this.hits = []; this.lines = []; this.sheet!.hits = this.sheet!.won = 0; this.phase = 'draw'; this.since = e.at - this.spent; return true;
      case 'stop': if (this.phase !== 'draw' || e.turn !== this.turn) return false; this.close(e.at); return true;
      case 'go': if (this.phase !== 'show' || e.turn !== this.turn) return false; this.next(e.at); return true;
      case 'gone': {
        if (this.gone.has(e.seat)) return false;
        this.gone.add(e.seat); this.lines.push({ seat: e.seat, text: '', what: 'gone' });
        if (this.phase === 'end') return true;
        if (this.set.seats.length - this.gone.size < 2) { if (this.phase === 'draw') this.close(e.at); this.phase = 'end'; this.since = e.at; } else if (this.drawer === e.seat && this.phase === 'pick') { this.next(e.at); } else if (this.phase === 'draw' && (this.drawer === e.seat || this.guessers.every((s) => this.hits.includes(s)))) this.close(e.at);
        return true;
      }
      case 'heart': {
        const s = this.sheets[e.turn]; if (this.phase !== 'end' || !s || s.seat === e.seat) return false;
        if (s.hearts.includes(e.seat)) { s.hearts = s.hearts.filter((q) => q !== e.seat); return true; }
        if (this.sheets.reduce((n, q) => n + q.hearts.filter((h) => h === e.seat).length, 0) >= HEARTS) return false;
        s.hearts.push(e.seat); return true;
      }
    }
  }
  /** The time is over or all have it: points. Whoever drew gets the average of what the others got; of two players only half of it, or they would always be even. */
  private close(at: number): void {
    const n = this.set.way === 'table' ? 1 : this.guessers.length, sum = [...this.gains.values()].reduce((a, b) => a + b, 0), part = this.set.seats.length === 2 ? 0.5 : 1;
    this.sheet!.won = sum; this.spent = at - this.since;
    if (this.set.way !== 'solo' && n && sum) this.gains.set(this.drawer, Math.round((sum * part) / n / 5) * 5);
    this.gains.forEach((v, s) => this.points.set(s, (this.points.get(s) ?? 0) + v));
    this.phase = 'show'; this.since = at;
  }
  private next(at: number): void {
    do { this.turn++; } while (this.turn < this.turns && this.set.way === 'line' && this.gone.has(this.drawer));
    this.since = at; this.word = -1; this.lines = [];
    if (this.turn >= this.turns) { this.turn = this.turns - 1; this.phase = 'end'; } else this.phase = this.set.way === 'table' ? 'pass' : 'pick';
  }
}
