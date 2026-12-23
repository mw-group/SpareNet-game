// A match with friends over the network. Each machine moves its own player and alone judges that player's touches; the
// host does the same for the computer's. match.ts says what has to be told (Match.send, Match.ahead) and takes what is
// heard; here positions are sent and carried on from the last message to the present, so that the others run smoothly.

import type { Ctx } from '../../../engine/api/core';
import { net, type Peer, type Room, type Round } from '../../../engine/api/net';
import type { Level } from './bot';
import type { PlaceId } from './look';
import type { Ahead, Match, Shot } from './match';

/** What the host sends to begin: for each of the four players a seat, or -1 for the computer, and who it is. */
export interface Start { place: PlaceId; level: Level; goal: number; seats: number[]; who: number[] }
type Row = [i: number, x: number, z: number, vx: number, vz: number];
const EVERY = 1 / 18, cut = (v: number): number => Math.round(v * 100) / 100;

export class Link {
  readonly room: Room; readonly round: Round; readonly start: Start; readonly mine: number;
  onNews: (what: 'gone' | 'down' | 'back' | 'lost', who?: Peer) => void = () => undefined;
  private last: ({ at: number; q: Row } | null)[] = [null, null, null, null]; private away = new Set<number>(); private due = 0;
  constructor(ctx: Ctx, private match: () => Match) {
    this.room = net(ctx).room!; this.round = this.room.round!; this.start = this.round.data as Start; this.mine = Math.max(0, this.start.seats.indexOf(this.room.me.seat));
  }
  /** Seconds that the line of a friend has been down: after a few, the host lets the computer play for them until they are back. */
  private silent: number[] = [];
  /** Does this machine play man i? Its own; the host also the computer's and those whose friend has left. */
  own(i: number): boolean { const seat = this.start.seats[i]; return i === this.mine || (this.room.me.host && (seat < 0 || this.away.has(seat) || (this.silent[i] ?? 0) > 6)); }
  private sort(): void { const m = this.match(); [0, 1, 2, 3].forEach((i) => { if (this.own(i)) m.far.delete(i); else m.far.add(i); }); }
  join(m: Match): void {
    const { room } = this;
    m.lag = Math.min(0.5, 0.05 + (room.ping || 60) / 1000);
    m.send = (s) => room.send('shot', s); m.ahead = (a) => room.send('ahead', a);
    room.on('shot', (d, from) => { if (!from.me) this.match().heard(d as Shot); else if (this.replay) this.match().heard(d as Shot); });
    room.on('ahead', (d, from) => { if (!from.me) this.match().heardAhead(d as Ahead); });
    room.onShare((d, _from, at) => { for (const q of d as Row[]) if (!this.last[q[0]] || this.last[q[0]]!.at < at) this.last[q[0]] = { at, q }; });
    room.onGone((p) => { this.away.add(p.seat); this.sort(); this.onNews('gone', p); });
    room.onHost(() => this.sort()); room.onLine((s) => this.onNews(s));
    this.sort();
    // What comes within this very moment after joining again is the round so far, own messages too.
    void Promise.resolve().then(() => { this.replay = false; });
  }
  private replay = true;
  place(dt: number): void {
    const m = this.match(), t = this.room.now();
    m.far.forEach((i) => {
      const l = this.last[i], q = m.men[i]; if (!l) return;
      const on = Math.max(0, Math.min(0.35, (t - l.at) / 1000)), x = l.q[1] + l.q[3] * on, z = l.q[2] + l.q[4] * on, k = 1 - Math.exp(-dt * 9);
      q.vx = l.q[3]; q.vz = l.q[4];
      if (Math.hypot(x - q.x, z - q.z) > 4) { q.x = x; q.z = z; return; }
      q.x += q.vx * dt; q.z += q.vz * dt; q.x += (x - q.x) * k; q.z += (z - q.z) * k;
    });
  }
  after(dt: number): void {
    this.start.seats.forEach((seat, i) => { const was = (this.silent[i] ?? 0) > 6, q = seat < 0 ? null : this.room.peers.find((p) => p.seat === seat); this.silent[i] = q && !q.here ? (this.silent[i] ?? 0) + dt : 0; if (was !== this.silent[i] > 6) this.sort(); });
    this.due -= dt; if (this.due > 0) return;
    this.due = Math.max(-EVERY, this.due) + EVERY;
    const m = this.match(); this.room.share(m.men.flatMap((q, i): Row[] => (this.own(i) ? [[i, cut(q.x), cut(q.z), cut(q.vx), cut(q.vz)]] : [])));
  }
  finish(): void { if (this.room.me.host && this.room.phase === 'playing') this.room.finish({ score: this.match().score }); }
}
