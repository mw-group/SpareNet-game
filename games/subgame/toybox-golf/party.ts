// Toybox Golf with friends: who plays, whose stroke it is, the score cards. No drawing here.
//
// On one device everybody plays the same board in turns. Over the network everybody plays the same hole at the same time,
// each on their own board: a machine alone decides where its own ball comes to rest and tells the others the stroke and
// where it ended, so a slow line never changes a result. The others roll the stroke again only to show it.

import type { Ctx } from '../../../engine/api/core';
import { net, type Peer, type Room } from '../../../engine/api/net';
import { play, SPARE, startOf, type Hole, type Roll, type State } from './rules';

export interface Mate { seat: number; name: string; strokes: number; state: State; /** Strokes for every hole played so far. */ cards: number[]; gone: boolean }
export interface Stroke { state: State; turn: number; power: number }
/** What the host sends to begin: which holes, and the holes themselves. Only the host fetches them from the platform. */
export interface Start { holes: number[]; boards: Hole[] }

type Row = [x: number, y: number, coat: State['coat'], clock: number, open: number];
const cut = (v: number): number => Math.round(v * 1000) / 1000;
const row = (s: State): Row => [s.x, s.y, s.coat, s.clock, s.open];
const from = (r: Row): State => ({ x: r[0], y: r[1], coat: r[2], clock: r[3], open: r[4] });
/** The same short numbers here and at the others. */
export const tidy = (s: State): State => ({ ...s, x: cut(s.x), y: cut(s.y), clock: cut(s.clock) });

/** Milliseconds: once somebody is in, the others have so long; and nobody needs longer than this for a hole. */
export const LAST = 45_000, LONGEST = 165_000;
/** The host goes on by itself after this time at the score sheet. */
const READ = 12_000;

/** Holes for a round, from easy to hard, out of the first `open` ones. */
export function pickHoles(count: number, open: number, luck: () => number): number[] {
  const all = Array.from({ length: open }, (_, i) => i + 1), out: number[] = [];
  while (out.length < Math.min(count, open)) out.push(all.splice(Math.floor(luck() * all.length), 1)[0]);
  return out.sort((a, b) => a - b);
}

export class Party {
  readonly mates: Mate[];
  readonly room: Room | null;
  readonly holes: number[];
  readonly boards: Hole[];
  readonly seed: number;
  /** Which of the holes is played now. */
  k = 0;
  /** On one device: whose stroke it is. Over the network: always the own ball. */
  turn = 0;
  /** Room time at which this hole began, and at which the first one was in. */
  began = 0;
  private first = 0;
  private full = 0;
  onStroke: (m: Mate, s: Stroke) => void = () => undefined;
  onRest: (m: Mate) => void = () => undefined;
  /** Somebody else was the first one in: the clock runs. */
  onFirst: () => void = () => undefined;
  onLeft: (m: Mate) => void = () => undefined;
  onLine: (state: 'down' | 'back' | 'lost') => void = () => undefined;
  /** After a reload the round so far comes at once, own messages too. */
  private replay = true;
  private open: Stroke | null = null;

  constructor({ holes, boards }: Start, names: { seat: number; name: string }[], room: Room | null) {
    this.holes = holes; this.boards = boards; this.room = room; this.seed = room?.round?.seed ?? 0;
    this.mates = names.map((n) => ({ ...n, strokes: 0, state: startOf(boards[0]), cards: [], gone: false }));
    if (room) { this.turn = Math.max(0, this.mates.findIndex((m) => m.seat === room.me.seat)); this.began = room.round!.at; }
  }

  get man(): Mate { return this.mates[this.turn]; }
  get hole(): number { return this.holes[this.k]; }
  get board(): Hole { return this.boards[this.k]; }
  get limit(): number { return this.board.par + SPARE; }
  get last(): boolean { return this.k === this.holes.length - 1; }
  done(m: Mate): boolean { return m.cards[this.k] !== undefined; }
  total(m: Mate): number { return m.cards.reduce((a, b) => a + (b ?? 0), 0); }
  /** Everybody who is still here has a card for this hole. */
  get complete(): boolean { return this.mates.every((m) => m.gone || this.done(m)); }
  /** Best first; who left comes last. */
  get order(): Mate[] { return this.mates.slice().sort((a, b) => Number(a.gone) - Number(b.gone) || this.total(a) - this.total(b) || a.seat - b.seat); }

  /** Milliseconds left for this hole. */
  get left(): number { return this.room ? Math.min(this.first ? this.first + LAST : Infinity, this.began + LONGEST) - this.room.now() : Infinity; }
  /** Milliseconds until the host goes on from the score sheet. */
  get rest(): number { return this.room && this.full ? this.full + READ - this.room.now() : READ; }

  // ── what the own ball does ──

  stroke(s: State, turn: number, power: number): void {
    const m = this.man;
    m.strokes++;
    this.room?.send('hit', [this.k, m.strokes, row(s), turn, power]);
  }
  lie(s: State, end: Roll['end']): void {
    this.man.state = s;
    this.room?.send('lie', [this.k, row(s), end]);
  }
  card(strokes: number): void {
    const m = this.man;
    if (this.done(m)) return;
    this.write(m, strokes);
    this.room?.send('card', [this.k, strokes, m.seat, Math.round(this.room.now())]);
  }
  private write(m: Mate, strokes: number, at = this.room?.now() ?? 0): void {
    m.cards[this.k] = strokes;
    if (!this.first) this.first = at;
  }

  /** One device: the next one who is not in yet. The board is shared, so doors and trains stay as they are. */
  pass(): void {
    const was = this.man.state;
    for (let i = 1; i <= this.mates.length; i++) { const t = (this.turn + i) % this.mates.length; if (!this.done(this.mates[t])) { this.turn = t; break; } }
    this.man.state = { ...this.man.state, open: was.open, clock: was.clock };
  }

  /** On to the next hole: the host, or whoever holds the device. */
  next(): void {
    if (this.last) return;
    if (this.room) { if (this.room.me.host) this.room.send('go', [this.k + 1, Math.round(this.room.now()) + 400]); } else this.move(this.k + 1, 0);
  }
  private move(k: number, at: number): void {
    this.k = k; this.began = at; this.first = 0; this.full = 0; this.open = null; this.asked = false;
    for (const m of this.mates) { m.strokes = 0; m.state = startOf(this.board); }
    // On one device another one begins every time.
    if (!this.room) this.turn = k % this.mates.length;
  }

  // ── over the network ──

  /** Call in every scene that shows this round. */
  listen(ctx: Ctx): void {
    const room = this.room;
    if (!room) return;
    // The line only runs in scenes that ask for it.
    net(ctx);
    const of = (p: Peer): Mate | undefined => this.mates.find((m) => m.seat === p.seat);
    room.on('hit', (d, p) => {
      const [k, n, s, turn, power] = d as [number, number, Row, number, number], m = of(p);
      if (!m || k !== this.k || (p.me && !this.replay)) return;
      m.strokes = n; m.state = from(s);
      if (p.me) this.open = { state: m.state, turn, power }; else if (!this.replay) this.onStroke(m, { state: m.state, turn, power });
    });
    room.on('lie', (d, p) => {
      const [k, s] = d as [number, Row], m = of(p);
      if (!m || k !== this.k || (p.me && !this.replay)) return;
      m.state = from(s);
      if (p.me) this.open = null; else this.onRest(m);
    });
    room.on('card', (d, p) => {
      const [k, strokes, seat, at] = d as [number, number, number, number], m = this.mates.find((q) => q.seat === seat);
      // Only the host may write the card of somebody else, who has gone silent.
      if (!m || k !== this.k || this.done(m) || (seat !== p.seat && !p.host)) return;
      const early = !this.first;
      this.write(m, strokes, at);
      if (early && !this.replay) this.onFirst();
      if (p.me) this.open = null;
      this.onRest(m);
    });
    room.on('go', (d) => { const [k, at] = d as [number, number]; if (k === this.k + 1) this.move(k, at); });
    room.onGone((p) => { const m = of(p); if (m && !m.gone) { m.gone = true; this.onLeft(m); } });
    room.onLine((s) => this.onLine(s));
    if (this.replay) void Promise.resolve().then(() => {
      this.replay = false;
      for (const m of this.mates) if (!room.peers.some((p) => p.seat === m.seat)) m.gone = true;
      // The page was closed while the own ball rolled: the stroke counts, and it ends where it would have.
      const o = this.open, me = this.man;
      if (!o) return;
      this.open = null;
      const r = play(this.board, o.state, o.turn, o.power);
      if (r.end === 'cup') this.card(me.strokes); else if (me.strokes >= this.limit) this.card(this.limit + 1); else this.lie(tidy(r.state), r.end);
    });
  }
  private asked = false;
  /** Once a frame: what the host has to see to. */
  tick(): void {
    const room = this.room;
    if (!room) return;
    if (this.complete) {
      if (!this.full) this.full = room.now();
      if (!room.me.host) return;
      if (this.last) { if (room.phase === 'playing' && !this.asked && room.now() - this.full > 1500) { this.asked = true; room.finish({ cards: this.mates.map((m) => m.cards) }); } }
      else if (this.rest < 0 && !this.asked) { this.asked = true; this.next(); }
    } else if (room.me.host && this.left < -17_000) {
      // Somebody's machine says nothing any more: the round does not wait for ever.
      for (const m of this.mates) if (!m.gone && !this.done(m) && m.seat !== room.me.seat) { this.write(m, this.limit + 1); room.send('card', [this.k, this.limit + 1, m.seat, Math.round(room.now())]); }
    }
  }
}

let now: Party | null = null;
/** The round being played, if any. */
export const party = (): Party | null => now;
export const setParty = (p: Party | null): void => { now = p; };
/** The round of this room, new or gone on with after a reload. */
export function joinRound(ctx: Ctx): void {
  const room = net(ctx).room!, round = room.round!;
  if (now?.room === room && now.seed === round.seed) return;
  now = new Party(round.data as Start, round.players.map((p) => ({ seat: p.seat, name: p.name })), room);
}
