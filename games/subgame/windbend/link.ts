// A race with friends over the network: whose rider is whose, sending the own one, and drawing the others a little in
// the past so that they glide. The rules know nothing of it: riders of other machines are told to the race (Race.tell).

import type { Ctx } from '../../../engine/api/core';
import { net, type Peer, type Room, type Round } from '../../../engine/api/net';
import type { RiderId } from './cast';
import type { Race, Told } from './rules';
import { gap, wrap } from './track';
import type { TrackId } from './tracks';

/** What the host sends to begin: seat -1 is a rider of the computer. */
export interface Start { track: TrackId; level: 0 | 1 | 2; riders: { seat: number; rider: RiderId; aid: boolean }[] }

/** The others are drawn this many milliseconds late; two or three messages fit in. */
const LATE = 130, EVERY = 1 / 18;
type Row = number[];
const pack = (i: number, race: Race): Row => { const r = race.riders[i], f = (v: number, n: number): number => Math.round(v * n) / n; return [i, f(r.s, 100), f(r.d, 100), f(r.v, 100), f(r.yaw, 1000), f(r.lean, 1000), f(r.up, 100), r.slide, f(r.out, 1000), f(r.burst, 100), f(r.stunt, 100), f(r.down, 100), r.lap, f(r.time, 1000)]; };
const open = (q: Row): Told => ({ s: q[1], d: q[2], v: q[3], yaw: q[4], lean: q[5], up: q[6], slide: q[7], out: q[8], burst: q[9], stunt: q[10], down: q[11], lap: q[12], time: q[13] });

export class Link {
  readonly room: Room; readonly round: Round; readonly start: Start; readonly mine: number;
  private past: { at: number; w: Told }[][]; private due = 0; private away = new Set<number>(); private times: Record<number, number> = {};
  /** The final times once the host has closed the race. */
  result: number[] | null = null;
  onNews: (what: 'gone' | 'down' | 'back' | 'lost', who?: Peer) => void = () => undefined;
  private sent = new Set<number>(); private firstDone = 0;

  constructor(ctx: Ctx, private race: () => Race) {
    this.room = net(ctx).room!; this.round = this.room.round!; this.start = this.round.data as Start;
    this.mine = this.start.riders.findIndex((r) => r.seat === this.room.me.seat);
    this.past = this.start.riders.map(() => []);
    const { room } = this;
    room.onShare((s, _from, at) => { for (const q of s as Row[]) { const list = this.past[q[0]]; if (!list || this.own(q[0]) || (list.length && list[list.length - 1].at >= at)) continue; list.push({ at, w: open(q) }); if (list.length > 12) list.shift(); } });
    room.on('done', (d) => { const { i, time } = d as { i: number; time: number }; this.times[i] ??= time; });
    room.onFinish((d) => { this.result = (d as { times: number[] }).times; });
    room.onGone((p) => { this.away.add(p.seat); this.onNews('gone', p); });
    room.onLine((s) => this.onNews(s));
  }
  /** Does this machine move rider i? Its own; the host also moves the computer's and those whose player has left. */
  own(i: number): boolean { const { seat } = this.start.riders[i]; return i === this.mine || (this.room.me.host && (seat < 0 || this.away.has(seat))); }
  /** Race time on the clock that all share. */
  get time(): number { return (this.room.now() - this.round.at) / 1000; }

  /** Before each step: put the riders of the others where they were a moment ago. */
  place(): void {
    const race = this.race(), when = this.round.at + race.time * 1000 - LATE, L = race.track.length;
    this.past.forEach((list, i) => {
      if (this.own(i)) { race.told.delete(i); return; }
      race.told.add(i);
      if (!list.length) return;
      let k = list.length - 1;
      while (k > 0 && list[k].at > when) k--;
      const a = list[k], b = list[k + 1];
      if (b && b.at > a.at && when >= a.at) {
        const t = (when - a.at) / (b.at - a.at), m = (p: number, q: number): number => p + (q - p) * t, far = gap(L, a.w.s, b.w.s);
        race.tell(i, { ...(t < 0.5 ? a.w : b.w), s: wrap(a.w.s + far * t, L), d: m(a.w.d, b.w.d), v: m(a.w.v, b.w.v), yaw: m(a.w.yaw, b.w.yaw), lean: m(a.w.lean, b.w.lean), up: m(a.w.up, b.w.up), out: m(a.w.out, b.w.out), lap: far * t + a.w.s >= L ? b.w.lap : a.w.lap });
      } else {
        // Nothing newer has come: it rides on for a moment as it did.
        const on = Math.max(0, Math.min(0.4, (when - a.at) / 1000));
        race.tell(i, { ...a.w, s: wrap(a.w.s + a.w.v * on, L), d: a.w.d + a.w.v * Math.sin(a.w.yaw) * on * 0.5 });
      }
      if (this.times[i]) race.riders[i].time = this.times[i];
    });
  }

  /** After the steps of a frame. */
  after(dt: number): void {
    const race = this.race(), { room } = this;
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
    const times = race.riders.map((r, i) => this.times[i] ?? (r.time || race.time + Math.max(0.5, (all - race.way(i)) / 44)));
    this.result = times; room.finish({ times });
  }
}
