// Market Kickabout, who moves the match on. At one device: Local, step by step with the clock. Over the net: Link.
//
// Over the net the host's match counts. Every guest runs the same match a little ahead of it, so that his own figure
// answers at once, and tells the host what he presses, tick by tick; what he presses reaches the host just before the
// host comes to that tick. Up to twenty times a second the host shares how everything stands. A guest puts that in
// place of his own guess, runs on from there to his present with what he pressed since, and glides over the difference.
// Goals and the clock are shown as the host has them, never as guessed.

import type { Ctx } from '../../../engine/api/core';
import { net, type Peer, type Room } from '../../../engine/api/net';
import type { Stall } from './look';
import { Match, OVER, REST, TICK, type News, type Pad, type Team } from './rules';

export type Mode = 'solo' | 'cup' | 'duo' | 'pair' | 'net';
export interface Setup {
  mode: Mode; stalls: [Stall, Stall]; people: Team[]; skill: [number, number]; seed: number;
  /** The evening of the cup, 0 to 2, and the stalls that are still to come. */
  night?: number; foes?: Stall[];
}
/** What is certain: over the net it comes from the host. */
export interface Sure { score: [number, number]; phase: number; clock: number; golden: number; winner: number; starts: number }
export interface Driver {
  readonly match: Match;
  readonly sure: Sure;
  /** Which people are moved at this device. */
  readonly mine: number[];
  update(dt: number, pads: Pad[]): News[];
  /** Place of figure 0 to 7, or of the ball (8). */
  at(i: number): [number, number, number];
  /** Seconds until the match begins; 0 or less once it runs. */
  readonly until: number;
}
const sureOf = (m: Match): Sure => ({ score: [m.score[0], m.score[1]], phase: m.phase, clock: m.clock, golden: m.golden, winner: m.winner, starts: m.starts });
/** A little further than the last tick, by the part of a tick that has gone since. */
function place(m: Match, i: number, part: number): [number, number, number] {
  if (i === 8) { const b = m.ball; return [b.x + b.vx * part * TICK, b.y + (m.owner < 0 ? b.vy * part * TICK : 0), b.z + b.vz * part * TICK]; }
  const a = m.men[i]; return m.phase === 1 ? [a.x, 0, a.z] : [a.x + a.vx * part * TICK, 0, a.z + a.vz * part * TICK];
}

export class Local implements Driver {
  readonly match: Match; readonly mine: number[]; readonly until = 0;
  private left = 0;
  constructor(setup: Setup) { this.match = new Match(setup); this.mine = setup.people.map((_, p) => p); }
  get sure(): Sure { return sureOf(this.match); }
  update(dt: number, pads: Pad[]): News[] {
    this.left += dt;
    for (let n = 0; this.left >= TICK && n < 8; n++) { this.match.step(pads); this.left -= TICK; }
    if (this.left > TICK) this.left = 0;
    return this.match.news.splice(0);
  }
  at(i: number): [number, number, number] { return place(this.match, i, this.left / TICK); }
}

// A pad in one number: the stick in fifteenths, and three buttons.
const code = (p: Pad): number => ((Math.round(p.x * 7) + 7) * 15 + Math.round(p.z * 7) + 7) * 8 + (p.run ? 1 : 0) + (p.pass ? 2 : 0) + (p.shoot ? 4 : 0);
const open = (c: number): Pad => { const s = c >> 3; return { x: Math.floor(s / 15) / 7 - 1, z: (s % 15) / 7 - 1, run: !!(c & 1), pass: !!(c & 2), shoot: !!(c & 4) }; };
const IDLE = code(REST), EVERY = 1 / 19, BACK = 9;
/** Events that a guest must not guess. */
const BIG = new Set(['goal', 'end', 'whistle', 'golden']);

interface Told { /** Newest tick known of him. */ top: number; codes: Map<number, number>; last: number; late: number; at: number }

export class Link implements Driver {
  readonly room: Room; readonly match: Match; readonly mine: number[]; readonly me: number; readonly setup: Setup;
  sure: Sure;
  /** Seconds without a word from the host. */
  silent = 0;
  private start: number;
  private told: Told[]; private own = new Map<number, number>();
  private host: boolean; private skew = 0; private due = 0; private lead = 8;
  private state: { q: number[]; at: number } | null = null; private fresh = false;
  private off = Array.from({ length: 9 }, () => [0, 0, 0]); private heard = 0; private part = 0; private asking = 0;
  private readonly players: readonly Peer[];

  constructor(ctx: Ctx) {
    const room = this.room = net(ctx).room!, round = room.round!;
    this.start = round.at; this.players = round.players;
    this.setup = round.data as Setup;
    this.match = new Match(this.setup); this.sure = sureOf(this.match);
    this.me = Math.max(0, round.players.findIndex((p) => p.seat === room.me.seat)); this.mine = [this.me];
    this.told = round.players.map(() => ({ top: 0, codes: new Map(), last: IDLE, late: 0, at: Math.max(room.now(), round.at) }));
    this.host = room.me.host;
    // The host has opened the page again in the middle of the match: the others know how it stands.
    if (this.host && room.now() - round.at > 2500) { this.asking = 2.5; room.send('how', 0); }
    room.on('how', (_d, from) => { if (from.seat !== room.me.seat && this.state) room.send('so', this.state, from); });
    room.on('so', (d) => { const s = d as { q: number[]; at: number }; if (this.asking > 0 && (!this.state || s.q[0] > this.state.q[0])) this.state = s; });
    room.onShare((s, from, at) => {
      if (Array.isArray(s)) { this.pads(s as number[], from); return; }
      const { q, g } = s as { q: number[]; g: number[] };
      if (this.host || !from.host || (this.state && q[0] <= this.state.q[0])) return;
      this.state = { q: q, at: at }; this.fresh = true; this.silent = 0;
      // The host says how many ticks before their time my presses arrive: three are wanted.
      const spare = g[this.me];
      if (spare > -900) this.lead = Math.max(1, Math.min(45, this.lead + Math.max(-1, Math.min(2, (3 - spare) * 0.25))));
    });
    room.onHost(() => { if (room.me.host && !this.host) this.take(); });
  }
  get until(): number { return this.asking > 0 ? 0 : (this.start - this.room.now()) / 1000; }
  name(p: number): string { return this.players[p]?.name ?? ''; }

  /** What a guest pressed lately: [tick, code now, code one tick before, ...]. */
  private pads(s: number[], from: Peer): void {
    const p = this.players.findIndex((q) => q.seat === from.seat), t = this.told[p];
    if (!t || p === this.me) return;
    t.at = this.room.now();
    for (let i = 1; i < s.length; i++) {
      const tick = s[0] - i + 1;
      if (tick <= this.match.tick && !t.codes.has(tick)) { if (this.host && tick > t.top) t.late |= s[i] & 6 & ~t.last; } // a press that came too late still counts
      t.codes.set(tick, s[i]);
    }
    t.top = Math.max(t.top, s[0]);
  }
  /** What person p does in this tick, as far as it is known here. */
  private pad(p: number, tick: number): Pad {
    const m = this.match;
    if (p === this.me) return open(this.own.get(tick) ?? IDLE);
    if (this.host) {
      const t = this.told[p], c = t.codes.get(tick);
      if (c !== undefined) { t.last = c; t.codes.delete(tick); }
      const now = t.last | t.late; t.late = 0;
      return open(now);
    }
    // Another guest: he goes on as he is going.
    const a = m.men[m.at[p]]; if (!a) return REST;
    const v = Math.hypot(a.vx, a.vz), k = v > 0.6 ? 1 / v : 0;
    return { x: a.vx * k, z: a.vz * k, run: v > 4.7, pass: !!(m.held[p] & 1), shoot: !!(m.held[p] & 2) };
  }
  private step(): void { const t = this.match.tick + 1; this.match.step(this.players.map((_, p) => this.pad(p, t))); }

  /** This machine leads the match from now on. */
  private take(): void {
    this.host = true; this.asking = 0;
    if (this.state) this.jump(this.state.q);
    this.skew = Math.floor((this.room.now() - this.start) * 0.06) - this.match.tick;
    for (const t of this.told) { t.codes.clear(); t.at = this.room.now(); t.top = 0; }
  }
  /** Puts the match to another state; what is seen glides there. */
  private jump(q: number[], to = 0): void {
    const m = this.match, before = this.off.map((o, i) => { const p = place(m, i, 0); return [p[0] + o[0], p[1] + o[1], p[2] + o[2]]; });
    m.unpack(q);
    while (m.tick < to) this.step();
    this.off = before.map((b, i) => { const p = place(m, i, 0), d = [b[0] - p[0], b[1] - p[1], b[2] - p[2]]; return Math.hypot(d[0], d[2]) > (i === 8 ? 3.5 : 2.2) ? [0, 0, 0] : d; });
  }

  update(dt: number, pads: Pad[]): News[] {
    const { room, match: m } = this, now = room.now(), mine = code(pads[this.me] ?? REST);
    if (this.asking > 0) { this.asking -= dt; if (this.asking <= 0 || this.state) this.take(); return []; }
    let to: number;
    if (this.host) { const t = (now - this.start) * 0.06 - this.skew; to = Math.floor(t); this.part = t - to; if (to - m.tick > 90) { this.skew += to - m.tick - 90; to = m.tick + 90; } }
    else {
      this.silent += dt;
      const s = this.state;
      if (!s || this.silent > 1.4) to = m.tick; else { const t = s.q[0] + (now - s.at) * 0.06 + this.lead; to = Math.max(m.tick, Math.floor(t)); this.part = Math.max(0, Math.min(1, t - to)); if (to > s.q[0] + 110) to = m.tick; }
    }
    for (let t = m.tick + 1; t <= to; t++) this.own.set(t, mine);
    if (!this.host && this.fresh && this.state) { this.fresh = false; this.jump(this.state.q, m.tick); }
    while (m.tick < to) this.step();
    for (const k of this.own.keys()) if (k < m.tick - 150) this.own.delete(k); else break;
    // Tell the others.
    this.due -= dt;
    if (this.due <= 0 && now > this.start) {
      this.due = Math.max(-EVERY, this.due) + EVERY;
      if (this.host) { this.state = { q: m.pack(), at: now }; room.share({ q: this.state.q, g: this.told.map((t) => (t.top ? t.top - m.tick : -999)) }); }
      else if (this.state) { const s = [m.tick]; for (let i = 0; i < BACK; i++) s.push(this.own.get(m.tick - i) ?? IDLE); room.share(s); }
    }
    if (this.host) this.told.forEach((t, p) => { if (p !== this.me) m.away[p] = now - t.at > 1800 ? 1 : 0; });
    const k = Math.exp(-9 * dt); for (const o of this.off) { o[0] *= k; o[1] *= k; o[2] *= k; }
    if (this.host || !this.state) this.sure = sureOf(m);
    else { const q = this.state.q; this.sure = { phase: q[1], clock: q[3], golden: q[4], score: [q[5], q[6]], starts: q[7], winner: q[8] }; }
    // Every event once, also when its ticks were played again.
    const news = m.news.splice(0).filter((n) => n.tick > this.heard && (this.host || !BIG.has(n.k)));
    this.heard = Math.max(this.heard, m.tick);
    return news;
  }
  at(i: number): [number, number, number] { const p = place(this.match, i, this.match.phase === OVER ? 0 : this.part), o = this.off[i]; return [p[0] + o[0], p[1] + o[1], p[2] + o[2]]; }
  /** The host closes the round, so that a new one can begin. */
  close(): void { if (this.room.me.host && this.room.phase === 'playing') this.room.finish(this.sure.score); }
  isAway(p: number): boolean { return !!this.match.away[p]; }
}
