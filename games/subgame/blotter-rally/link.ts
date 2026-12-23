// A race with friends over the network: whose rider is whose, sending the own one, and carrying the
// others on from their last message so that they glide. The rules know nothing of it: riders of other machines are told to the race (Race.tell).

import type { Ctx } from '../../../engine/api/core';
import { net, type Peer, type Room, type Round } from '../../../engine/api/net';
import type { RiderId } from './cast';
import { PARCEL_BACK, THINGS, TICK, type Drop, type News, type Race, type Told } from './rules';
import { wrap } from './track';
import type { TrackId } from './tracks';

/** What the host sends to begin: seat -1 is a rider of the computer. */
export interface Start { track: TrackId; level: 0 | 1 | 2; riders: { seat: number; rider: RiderId; aid: boolean }[] }

/** Seconds between two messages about the own riders. */
const EVERY = 1 / 18;
type Row = number[];
const pack = (i: number, race: Race): Row => { const r = race.riders[i], f = (v: number, n: number): number => Math.round(v * n) / n; return [i, f(r.s, 100), f(r.d, 100), f(r.v, 100), f(r.yaw, 1000), f(r.way, 1000), f(r.up, 100), r.slide, f(r.out, 1000), r.level, f(r.burst, 100), f(r.spin, 100), f(r.note, 100), f(r.key, 100), f(r.hook, 100), r.aim, r.bubble ? 1 : 0, r.thing ? THINGS.indexOf(r.thing) : -1, r.lap, f(r.time, 1000)]; };
const open = (q: Row): Told => ({ s: q[1], d: q[2], v: q[3], yaw: q[4], way: q[5], up: q[6], slide: q[7], out: q[8], level: q[9], burst: q[10], spin: q[11], note: q[12], key: q[13], hook: q[14], aim: q[15], bubble: q[16] === 1, thing: THINGS[q[17]] ?? null, lap: q[18], time: q[19] });
/** News that the others cannot see from the places of the karts: they are sent for certain. */
type Word = { k: 'use'; d: Drop | null; t: number; r: number; g: number; a: number } | { k: 'box'; r: number; w: number; b: number } | { k: 'hit'; e: News };

export class Link {
  readonly room: Room; readonly round: Round; readonly start: Start; readonly mine: number;
  private past: { at: number; w: Told }[][]; private shown: ({ way: number; d: number; yaw: number; way2: number; up: number; out: number } | null)[] = []; private due = 0; private away = new Set<number>(); private times: Record<number, number> = {};
  /** The final times once the host has closed the race. */
  result: number[] | null = null;
  /** This page was loaded again in the middle of the race: the others are asked where everybody is, and until then nothing is told. */
  late: boolean; private asked = 0;
  onNews: (what: 'gone' | 'down' | 'back' | 'lost', who?: Peer) => void = () => undefined;
  private sent = new Set<number>(); private firstDone = 0;

  constructor(ctx: Ctx, private race: () => Race) {
    this.room = net(ctx).room!; this.round = this.room.round!; this.start = this.round.data as Start;
    this.mine = this.start.riders.findIndex((r) => r.seat === this.room.me.seat);
    this.past = this.start.riders.map(() => []);
    const { room } = this;
    this.late = this.time > 2;
    room.on('where', (_d, from) => { const race = this.race(); if (!from.me && race && !this.late) room.send('here', race.riders.map((_, i) => pack(i, race)), from); });
    room.on('here', (d, from) => { const race = this.race(); if (!this.late || from.me || !race) return; this.late = false; for (const q of d as Row[]) if (this.own(q[0])) race.tell(q[0], open(q)); });
    room.onShare((s, _from, at) => { for (const q of s as Row[]) { const list = this.past[q[0]]; if (!list || this.own(q[0]) || (list.length && list[list.length - 1].at >= at)) continue; list.push({ at, w: open(q) }); if (list.length > 3) list.shift(); } });
    room.on('w', (m, from) => { if (!from.me) this.hear(m as Word); });
    room.on('done', (d) => { const { i, time } = d as { i: number; time: number }; this.times[i] ??= time; });
    room.onFinish((d) => { this.result = (d as { times: number[] }).times; });
    room.onGone((p) => { this.away.add(p.seat); this.onNews('gone', p); });
    room.onLine((s) => this.onNews(s));
  }
  /** News of karts that this machine moves, for the others. */
  tell(e: News): void {
    if (e.what === 'use') this.room.send('w', { k: 'use', d: e.drop, t: e.drop ? this.race().time : 0, r: e.rider, g: THINGS.indexOf(e.thing), a: e.aim } satisfies Word);
    else if (e.what === 'parcel') this.room.send('w', { k: 'box', r: e.rider, w: e.row, b: e.box } satisfies Word);
    else if (e.what === 'hit') this.room.send('w', { k: 'hit', e } satisfies Word);
  }
  private hear(m: Word): void {
    const race = this.race(); if (!race) return;
    if (m.k === 'box') { race.away[m.w][m.b] = race.time + PARCEL_BACK; return; }
    if (m.k === 'hit') { if (m.e.what === 'hit' && m.e.drop >= 0) race.gone(m.e.drop); this.onWord(m.e); return; }
    if (m.d) { const late = Math.max(0, Math.min(1.5, race.time - m.t)); race.lay({ ...m.d, s: wrap(m.d.s + m.d.v * late, race.track.length), age: m.d.age + late }); }
    this.onWord({ what: 'use', rider: m.r, thing: THINGS[m.g], drop: m.d, aim: m.a });
  }
  /** Things that happened to karts of other machines, to be seen and heard here. */
  onWord: (e: News) => void = () => undefined;

  /** Does this machine move rider i? Its own; the host also moves the computer's and those whose player has left. */
  own(i: number): boolean { const { seat } = this.start.riders[i]; return i === this.mine || (this.room.me.host && (seat < 0 || this.away.has(seat))); }
  /** Has the player of this seat left the race? */
  left(seat: number): boolean { return this.away.has(seat); }
  /** Race time on the clock that all share. */
  get time(): number { return (this.room.now() - this.round.at) / 1000; }

  /**
   * Before each step: where the others are by now. Their last message is a little old, so it is carried on to this
   * moment (a bike at speed is easy to foretell), and what that was wrong by is made good softly. So two who ride side
   * by side see themselves side by side on both machines.
   */
  place(): void {
    const race = this.race(), when = this.round.at + race.time * 1000, L = race.track.length;
    this.past.forEach((list, i) => {
      if (this.own(i)) { race.told.delete(i); this.shown[i] = null; return; }
      race.told.add(i);
      const last = list[list.length - 1], before = list[list.length - 2];
      if (!last) return;
      const w = last.w, on = Math.max(0, Math.min(0.6, (when - last.at) / 1000)), gone = before ? Math.max(0.02, (last.at - before.at) / 1000) : 1;
      const way = (w.lap - 1) * L + w.s + w.v * on, d = w.d + w.v * Math.sin(w.way) * Math.min(on, 0.25) * 0.6;
      const climb = before && w.up > 0.02 ? (w.up - before.w.up) / gone : 0, up = w.up > 0.02 ? Math.max(0, w.up + climb * on - 13 * on * on) : 0;
      const p = (this.shown[i] ??= { way, d, yaw: w.yaw, way2: w.way, up, out: w.out });
      const soft = (now: number, to: number, rate: number): number => now + (to - now) * (1 - Math.exp(-rate * TICK));
      p.way += w.v * Math.cos(w.way) * TICK;
      p.way = Math.abs(way - p.way) > 25 ? way : soft(p.way, way, 4);
      p.d = Math.abs(d - p.d) > 8 ? d : soft(p.d, d, 6);
      p.yaw = soft(p.yaw, w.yaw, 10); p.way2 = soft(p.way2, w.way, 10); p.out = soft(p.out, w.out, 10); p.up = soft(p.up, up, 18);
      race.tell(i, { ...w, s: wrap(p.way, L), lap: Math.floor(p.way / L) + 1, d: p.d, yaw: p.yaw, way: p.way2, up: p.up < 0.01 ? 0 : p.up, out: p.out });
      if (this.times[i]) race.riders[i].time = this.times[i];
    });
  }

  /** After the steps of a frame. */
  after(dt: number): void {
    const race = this.race(), { room } = this;
    if (this.late) { const n = Math.floor((this.asked += dt) / 0.7); if (n > 6) this.late = false; else if (n > Math.floor((this.asked - dt) / 0.7) || this.asked === dt) room.send('where'); return; }
    this.due -= dt;
    const own = race.riders.map((_, i) => i).filter((i) => this.own(i));
    if (this.due <= 0) { this.due = Math.max(-EVERY, this.due) + EVERY; room.share(own.map((i) => pack(i, race))); }
    for (const i of own) if (race.riders[i].time && !this.sent.has(i)) { this.sent.add(i); room.send('done', { i, time: race.riders[i].time }); }
    if (!room.me.host || this.result || room.phase !== 'playing') return;
    // The host closes the race when all people are in, or half a minute after the first of them.
    const people = this.start.riders.map((r, i) => (r.seat >= 0 && !this.away.has(r.seat) ? i : -1)).filter((i) => i >= 0), n = people.filter((i) => this.times[i]).length;
    if (n) this.firstDone += dt;
    if (n < people.length && this.firstDone < 30) return;
    if (n && this.firstDone < 2.2) return;
    if (!people.length) return;
    const all = race.track.length * race.track.plan.laps;
    const times = race.riders.map((r, i) => this.times[i] ?? (r.time || race.time + Math.max(0.5, (all - race.way(i)) / 23)));
    this.result = times; room.finish({ times });
  }
}
