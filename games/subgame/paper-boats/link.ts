// A race over the network. Every machine moves its own boat; one of them, usually the host's, also moves the boats of
// the computer and those whose player has left or whose line is silent. Places are shared many times a second, once a
// second they are also sent so that a reloaded page can go on, and the time of an arrival is a message: the first one
// for a boat counts on every machine, so the order is the same everywhere.
import type { Peer, Room, Round } from '../../../engine/api/net';
import { HULL, markAt, type Boat, type News, type Race } from './rules';
import type { Row as StreamRow } from './streams';

/** What the host decides at the start. Boat i belongs to the player in seat i, the rest to the computer. */
export interface Start { level: number; row: StreamRow }
/** What a boat runs into, shown on the other machines too. */
const HITS = ['bump', 'bank', 'splash', 'pad', 'glide'] as const;
/** boat, s, x, v, vx, wet, dreams, number of the last hit, kind of it */
type Row = number[];
interface Told { at: number; s: number; x: number; v: number; vx: number; wet: number }

const EVERY = 0.055; // seconds between two shares
const SILENT = 4000; // milliseconds without a word until somebody else moves the boat
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Link {
  readonly round: Round;
  readonly me: number;
  /** Boats that this machine moves. */
  readonly own = [false, false, false, false];
  readonly dreams = [false, false, false, false];
  /** Boats whose arrival everybody knows. */
  readonly home = [false, false, false, false];
  onNews: (what: 'gone' | 'down' | 'back' | 'lost', boat: number) => void = () => undefined;
  private people: (string | null)[];
  private told: (Told | null)[] = [null, null, null, null];
  private heard = new Map<string, number>();
  private hits = [[0, 0], [0, 0], [0, 0], [0, 0]];
  private seen: number[] = [-1, -1, -1, -1];
  private fresh: News[] = [];
  private sent = new Set<number>();
  private due = 0;
  private mark = 1;
  private readonly born: number;
  private readonly opened: number;
  private closed = false;
  private readonly key = Math.floor(Math.random() * 1e9);

  constructor(readonly room: Room, private race: Race) {
    const round = (this.round = room.round!);
    this.people = race.boats.map((_, i) => round.players.find((p) => p.seat === i)?.id ?? null);
    this.me = this.people.indexOf(room.me.id);
    this.opened = room.now();
    this.born = Math.max(room.now(), round.at);
    // A page that was reloaded goes on where the clock is.
    race.time = Math.max(0, this.clock);
    room.onShare((d, from, at) => { this.heard.set(from.id, at); this.take(d as Row[], from.id, at); });
    room.on('mark', (d) => {
      const { key, at, rows } = d as { key: number; at: number; rows: Row[] };
      if (key === this.key) return;
      // The own boat too, just after a reload.
      this.take(rows, null, at);
    });
    room.on('done', (d) => {
      const { i, time } = d as { i: number; time: number };
      if (this.home[i]) return;
      const b = race.boats[i];
      if (!b.time) this.fresh.push({ what: 'finish', boat: i });
      b.time = time; this.home[i] = true;
    });
    room.onGone((p) => { const i = this.people.indexOf(p.id); if (i >= 0) this.onNews('gone', i); });
    room.onLine((s) => this.onNews(s, this.me));
  }

  /** Seconds since the start on the clock that all share, below 0 before it. */
  get clock(): number { return (this.room.now() - this.round.at) / 1000; }
  get over(): boolean { return this.home.every((h) => h); }
  /** Does a person sit in boat i, or has one sat there? */
  person(i: number): boolean { return this.people[i] !== null; }

  private awake(p: Peer): boolean { return p.me || (p.here && this.room.now() - Math.max(this.heard.get(p.id) ?? 0, this.born) < SILENT); }
  /** Who moves boat i: its player, else the host, else the first one who is there. */
  private mover(i: number): string {
    const { peers, host } = this.room, p = peers.find((q) => q.id === this.people[i]);
    if (p && this.awake(p)) return p.id;
    if (this.awake(host)) return host.id;
    return (peers.find((q) => this.awake(q)) ?? this.room.me).id;
  }

  private take(rows: Row[], from: string | null, at: number): void {
    // The messages of before a reload come in the first moment.
    const early = this.room.now() - this.opened < 2000;
    for (const q of rows) {
      const i = q[0], old = this.told[i];
      if ((old && old.at >= at) || (from && this.mover(i) !== from) || (!from && this.own[i] && !early)) continue;
      this.told[i] = { at, s: q[1], x: q[2], v: q[3], vx: q[4], wet: q[5] };
      this.dreams[i] = !!q[6];
      if (from && this.seen[i] >= 0 && q[7] !== this.seen[i]) this.fresh.push({ what: HITS[q[8]], boat: i });
      this.seen[i] = q[7]; this.hits[i] = [q[7], q[8]];
      if (!old || (early && !from)) this.put(i, 1);
    }
  }
  /** Where a boat is by now that was somewhere a moment ago. `soft` 1 puts it there, less leads it there gently. */
  private put(i: number, soft: number, dt = 0): void {
    const w = this.told[i], b = this.race.boats[i], t = this.race.stream;
    if (!w) return;
    const age = Math.max(0, (this.room.now() - w.at) / 1000), rate = w.v / (1 - markAt(t, w.s).bend * w.x), end = this.home[i] ? t.marks.length - 4 : Math.max(w.s, t.finish - 0.3);
    const s = Math.min(end, w.s + rate * age), edge = markAt(t, s).half - HULL, x = clamp(w.x + w.vx * Math.min(age, 0.25), -edge, edge);
    const on = Math.min(end, b.s + rate * dt), gap = s - on;
    b.s = soft === 1 || Math.abs(gap) > 7 ? s : Math.max(b.s, on + gap * soft);
    b.x += (x - b.x) * (soft === 1 ? 1 : Math.min(1, soft * 2));
    b.v = w.v; b.vx = w.vx; b.wet = w.wet;
  }

  /** Before the steps of a frame. Returns the seconds that the rules have to go on. */
  before(dt: number): number {
    const { race, room } = this, { boats, stream } = race, to = this.clock, lone = !room.me.here;
    if (to <= 0) { for (let i = 0; i < 4; i++) this.own[i] = this.mover(i) === room.me.id; return 0; }
    let time = race.time ? dt + (to - race.time - dt) * 0.1 : to;
    const missed = to - race.time;
    for (let i = 0; i < 4; i++) {
      // Without a line only the own boat goes on: the others are in better hands.
      this.own[i] = i === this.me || (!lone && this.mover(i) === room.me.id);
      if (!this.own[i]) { this.put(i, 1 - Math.exp(-4 * dt), dt); continue; }
      const b = boats[i];
      // The page slept: the boat drifted on meanwhile.
      if (missed > 0.6 && !b.time) b.s = Math.min(Math.max(b.s, stream.finish - 0.2), b.s + b.v * missed);
    }
    if (Math.abs(missed) > 0.6) { race.time = to - dt; time = dt; }
    return clamp(time, 0, 0.1);
  }

  /** What the others told since the last frame. */
  news(): News[] { return this.fresh.splice(0); }
  /** What happened to a boat here. */
  hit(n: News): void { const k = HITS.indexOf(n.what as (typeof HITS)[number]); if (k >= 0 && this.own[n.boat]) this.hits[n.boat] = [this.hits[n.boat][0] + 1, k]; }

  /** After the steps of a frame. */
  after(dt: number, dreams: boolean[]): void {
    const { race, room, own } = this;
    if (this.clock <= 0) return;
    this.due -= dt; this.mark -= dt;
    const row = (b: Boat, i: number): Row => { const f = (v: number, n = 100): number => Math.round(v * n) / n; return [i, f(b.s), f(b.x), f(b.v), f(b.vx), f(b.wet), dreams[i] ? 1 : 0, ...this.hits[i]]; };
    const rows = race.boats.map(row).filter((_, i) => own[i]);
    if (this.due <= 0) { this.due = EVERY; room.share(rows); }
    if (this.mark <= 0 && !this.over) { this.mark = 1; room.send('mark', { key: this.key, at: room.now(), rows }); }
    race.boats.forEach((b, i) => { if (own[i] && b.time && !this.home[i] && !this.sent.has(i)) { this.sent.add(i); room.send('done', { i, time: Math.round(b.time * 1000) / 1000 }); } });
    // Everybody has arrived: back to the room.
    if (this.over && room.me.host && room.phase === 'playing' && !this.closed) { this.closed = true; room.finish({ times: race.boats.map((b) => b.time) }); }
  }
}
