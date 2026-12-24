// Keep Them Ticking, the rules without any picture. Time is counted in beats of the night; check.mjs plays all nights with them.

export type Id = 'watch' | 'tea' | 'ball' | 'kitchen' | 'doctor' | 'twin' | 'ship' | 'rain' | 'mantel' | 'station' | 'night' | 'floor' | 'lazy' | 'grand' | 'tower';
export interface Kind { id: Id; every: number; pay: number; wind: number; tight?: boolean }
export const KINDS: Record<Id, Kind> = Object.fromEntries((([
  ['watch', 2, 1, 4], ['tea', 3, 2, 3], ['ball', 3, 3, 3], ['kitchen', 4, 2, 3], ['doctor', 4, 5, 2], ['twin', 0, 8, 3], ['ship', 5, 5, 3], ['rain', 5, 6, 3],
  ['mantel', 6, 4, 3], ['station', 6, 7, 2, true], ['night', 7, 9, 3], ['floor', 8, 5, 3], ['lazy', 9, 9, 4], ['grand', 12, 13, 3], ['tower', 16, 24, 2],
] as [Id, number, number, number, boolean?][]).map(([id, every, pay, wind, tight]) => [id, { id: id, every: every, pay: pay, wind: wind, tight: tight }]))) as Record<Id, Kind>;
export const IDS = Object.keys(KINDS) as Id[];

/** What comes in each night, in this order, and what the night has to bring in. */
export const NIGHTS: { come: Id[]; goal: number }[] = ([
  ['kitchen watch', 50], ['kitchen mantel watch', 75], ['floor kitchen watch', 75], ['tea mantel watch', 80], ['tea mantel kitchen floor', 85], ['kitchen tea mantel floor watch', 175],
  ['ship kitchen watch mantel', 110], ['ship floor tea mantel', 95], ['doctor tea ship floor', 115], ['ship doctor mantel tea floor', 210], ['doctor ship ball mantel floor', 225], ['ball ship doctor mantel floor', 230],
  ['ball rain mantel doctor floor', 240], ['rain ship doctor ball station', 285], ['station ball rain doctor floor', 275], ['doctor station grand ball rain', 285], ['grand rain station ball doctor', 285], ['rain station doctor ball grand ship', 365],
  ['night doctor station grand ball', 300], ['twin night station rain grand', 325], ['lazy twin station rain ball', 335], ['night twin station grand rain ball', 425], ['lazy night twin station rain grand', 385], ['twin rain night station grand ball', 440],
  ['tower twin station rain night', 360], ['twin tower grand night station rain', 440], ['tower twin lazy rain grand station', 440], ['twin tower night rain station grand', 465], ['tower twin rain night grand station', 460], ['twin tower rain night lazy grand station', 495],
] as [string, number][]).map(([s, goal]) => ({ come: s.split(' ') as Id[], goal: goal }));
export const TEMPO = [92, 98, 104, 110, 116];
export const lengthOf = (come: Id[]): number => (come.length < 5 ? 96 : 128);
export const gapOf = (come: Id[]): number => (come.length < 6 ? 20 : 16);
/** Two clocks meet again after this many beats. */
export const meet = (a: Id, b: Id): number => { const p = KINDS[a].every || 8, q = KINDS[b].every || 8; let n = p; while (n % q) n += p; return n; };

export type Good = 'tongue' | 'rope' | 'oil' | 'spring' | 'chalk' | 'bell' | 'wood' | 'spring2' | 'shelf' | 'lamp';
export const GOODS: { id: Good; cost: number }[] = [{ id: 'tongue', cost: 40 }, { id: 'rope', cost: 70 }, { id: 'oil', cost: 110 }, { id: 'spring', cost: 160 }, { id: 'chalk', cost: 220 }, { id: 'bell', cost: 290 }, { id: 'wood', cost: 370 }, { id: 'spring2', cost: 460 }, { id: 'shelf', cost: 560 }, { id: 'lamp', cost: 680 }];

export interface Hung { n: number; id: Id; rope: number; since: number; next: number; turns: number; wind: number; full: number; hits: number; log: { beat: number; ok: boolean }[]; end?: number }
export interface Note { k: 'arrive' | 'gone' | 'hang' | 'hit' | 'late' | 'near' | 'empty' | 'stop' | 'chorus' | 'back' | 'dawn' | 'shut' | 'stash'; id?: Id; n?: number; rope?: number; coins?: number; many?: number; beat?: number; clock?: Hung }
export interface Set { come: Id[]; tempo: number; goal: number; have: Good[]; long?: boolean; rnd?: () => number }

const START = 4, WAITS = 8;
export class Night {
  coins = 0; stops = 0; t = -4; over = false;
  hung: Hung[] = []; all: Hung[] = [];
  counter: { id: Id; since: number } | null = null; shelf: Id | null = null;
  locked = [0, 0, 0];
  ropes: number; beats: number; best = 0; tookBack = 0;
  private come: { id: Id; at: number }[]; private paid: Record<number, number> = {}; private together: Record<number, Id[]> = {}; private serial = 0; private notes: Note[] = []; private made = 0;
  constructor(readonly set: Set) {
    const g = gapOf(set.come);
    this.ropes = set.have.includes('rope') ? 3 : 2; this.beats = set.long ? 1e9 : lengthOf(set.come);
    this.come = set.long ? [] : set.come.map((id, i) => ({ id: id, at: START + g * i }));
    if (set.long) this.invite(START);
  }
  has(g: Good): boolean { return this.set.have.includes(g); }
  /** In the night without a dawn somebody comes every 24 beats, later every 16, then every 12. */
  private invite(at: number): void { const r = this.set.rnd ?? Math.random; this.made++; this.come.push({ id: IDS[Math.floor(r() * (this.made < 4 ? 9 : IDS.length))], at: at }); }
  /** Who comes next, and when. */
  get next(): { id: Id; at: number } | null { return this.come[0] ?? null; }
  get left(): number { return this.come.length; }
  /** The last 32 beats: nobody comes any more and ringing together brings half as much again. */
  get late(): boolean { return this.t >= this.beats - 32; }
  window(id: Id): number { return ((KINDS[id].tight ? 0.07 : 0.11) * this.set.tempo) / 60; }
  static after(id: Id, due: number, turns: number): number { return due + (id === 'twin' ? (turns % 2 ? 5 : 3) : KINDS[id].every); }

  /** Moves the time on and tells what happened. */
  pass(t: number): Note[] {
    this.t = t;
    if (!this.over) {
      while (this.come[0] && t >= this.come[0].at && !this.counter) { const c = this.come.shift()!; this.counter = { id: c.id, since: Math.max(c.at, Math.floor(t)) }; this.notes.push({ k: 'arrive', id: c.id }); if (this.set.long) this.invite(c.at + (this.made < 10 ? 24 : this.made < 15 ? 16 : 12)); }
      if (this.counter && t >= this.counter.since + WAITS) { this.notes.push({ k: 'gone', id: this.counter.id }); this.counter = null; }
      for (const h of [...this.hung]) if (h.next < this.beats && t > h.next + this.window(h.id)) { const due = h.next; this.turn(h); h.log.push({ beat: due, ok: false }); this.notes.push({ k: 'late', id: h.id, n: h.n, clock: h, beat: due }); this.loosen(h); if (this.over) break; }
      if (!this.over && t >= this.beats) { this.over = true; this.notes.push({ k: 'dawn' }); }
    }
    const out = this.notes; this.notes = []; return out;
  }
  private turn(h: Hung): void { h.turns++; h.next = Night.after(h.id, h.next, h.turns); }
  private loosen(h: Hung): void {
    h.wind--;
    if (h.wind > 0) return;
    h.end = this.t; this.hung = this.hung.filter((v) => v !== h); this.stops++; this.notes.push({ k: 'stop', id: h.id, n: h.n, clock: h, rope: h.rope });
    if (this.stops >= 3) { this.over = true; this.notes.push({ k: 'shut' }); }
  }
  /** Which clocks on a rope are due at this moment. */
  due(rope: number, t: number): Hung[] { return this.hung.filter((h) => h.rope === rope && Math.abs(t - h.next) <= this.window(h.id)); }
  /** A tug. One due clock on the rope is enough; one that is almost due is spoiled alone; nobody due at all loosens every clock on it. */
  pull(rope: number, t: number): boolean {
    if (this.over) return false;
    const on = this.hung.filter((h) => h.rope === rope), hit = this.due(rope, t);
    for (const h of hit) {
      const beat = h.next, group = (this.together[beat] ??= []); this.turn(h); h.hits++; h.log.push({ beat: beat, ok: true });
      let coins = KINDS[h.id].pay; group.push(h.id);
      const n = group.length;
      if (n > 1) {
        let f = n * n; if (beat >= this.beats - 32) f *= 1.5; if (n > 2 && this.has('wood')) f *= 1.5;
        if (group.includes('ball') && group.some((v) => v === 'mantel' || v === 'station')) f *= 2;
        const more = Math.round(f) - (this.paid[beat] ?? 0); this.paid[beat] = Math.round(f); this.best = Math.max(this.best, n); this.notes.push({ k: 'chorus', many: n, coins: more, beat: beat, clock: h }); this.coins += more;
      }
      this.coins += coins; this.notes.push({ k: 'hit', id: h.id, n: h.n, coins: coins, clock: h, beat: beat, rope: rope }); coins = 0;
    }
    if (hit.length || !on.length) return hit.length > 0;
    const near = on.filter((h) => Math.abs(t - h.next) < 0.42);
    for (const h of near.length ? near : on) { if (near.length) { h.log.push({ beat: h.next, ok: false }); this.turn(h); this.notes.push({ k: 'near', id: h.id, n: h.n, clock: h }); } this.loosen(h); if (this.over) break; }
    if (!near.length) this.notes.push({ k: 'empty', rope: rope });
    return false;
  }
  canHang(rope: number): boolean { return !this.over && !!this.counter && rope < this.ropes && this.t >= this.locked[rope]; }
  /** Hangs the clock from the counter; the nearest beat is its first. */
  hang(rope: number, t: number): boolean {
    if (!this.canHang(rope)) return false;
    const { id } = this.counter!, first = Math.round(t), full = KINDS[id].wind + (this.has('spring') ? 1 : 0) + (this.has('spring2') ? 1 : 0), h: Hung = { n: this.serial++, id: id, rope: rope, since: first, next: Night.after(id, first, 0), turns: 0, wind: full, full: full, hits: 0, log: [] };
    this.counter = null; this.hung.push(h); this.all.push(h); this.notes.push({ k: 'hang', id: id, n: h.n, rope: rope, clock: h });
    return true;
  }
  /** Gives the lowest clock of a rope back to its owner. */
  back(rope: number): boolean {
    const h = this.hung.filter((v) => v.rope === rope).pop();
    if (!h || this.over || !this.has('oil') || this.counter) return false;
    h.end = this.t; this.hung = this.hung.filter((v) => v !== h); this.coins = Math.max(0, this.coins - 5); this.locked[rope] = this.t + 8; this.tookBack++; this.notes.push({ k: 'back', id: h.id, n: h.n, rope: rope, clock: h, coins: -5 });
    return true;
  }
  /** Puts the waiting clock on the shelf, or takes the one there to the counter. */
  stash(): boolean {
    if (this.over || !this.has('shelf')) return false;
    if (this.counter && !this.shelf) { this.shelf = this.counter.id; this.counter = null; } else if (!this.counter && this.shelf) { this.counter = { id: this.shelf, since: this.t }; this.shelf = null; } else return false;
    this.notes.push({ k: 'stash' }); return true;
  }
}
/** What goes to the shop. */
export const share = (coins: number, night: number, won: boolean): number => Math.floor(coins / 8) + (won ? 10 + night : 0);
export const medal = (coins: number, goal: number): number => (coins >= goal * 1.5 ? 3 : coins >= goal * 1.25 ? 2 : coins >= goal ? 1 : 0);

/** A night of one's own as a word that can be told to a friend: a letter for each clock and one that checks them. */
const LETTERS = 'BCDFGHJKLMNPRST';
export const toCode = (come: Id[]): string => { const s = come.map((c) => LETTERS[IDS.indexOf(c)]).join(''); let n = 7; for (const c of s) n = (n * 31 + c.charCodeAt(0)) % 23; return s + 'ABCDEFGHJKLMNPQRSTUVWXY'[n]; };
export function fromCode(text: string): Id[] | null { const s = text.toUpperCase().replace(/[^A-Z]/g, ''), come = [...s.slice(0, -1)].map((c) => IDS[LETTERS.indexOf(c)]); return come.length > 0 && come.length <= 7 && come.every(Boolean) && toCode(come) === s ? come : null; }
