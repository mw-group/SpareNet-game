// A night for two over the network. Nothing that both must agree about is decided twice:
//
// - Each page is the judge of its own hero: where they stand, what hurts them, when they fall and get up.
// - A yokai is led by the page of the hero it is after. The other page moves it by the same rules and lets itself be corrected.
// - Damage is only ever added up. Each page tells what its own hero has dealt, so the sum, and with it every death, every kill
//   and every level, comes out the same on both, whatever arrives first.
// - One page, the host's while it is awake, sends new yokai, opens the choice at a new level and says how the night ended.
//
// What must not be lost goes out as events, gathered for a moment; they reach both in the same order, and a reloaded page
// gets them all again. Places are shared and may be lost.
import type { Peer, Room, Round } from '../../../engine/api/net';

/** The first entry names the event, see Run.hear. */
export type Event = [string, ...number[]];
/** Hero: x, y, vx, vy, health, 1 while his field stands still; time of the night; yokai: number, x, y and what else belongs to the kind. */
export interface Told { h: number[]; t: number; f: number[][] }

const EVERY = 0.066, GATHER = 0.1; // seconds between two shares, between two packets of events
const SILENT = 4000; // milliseconds without a word until the other goes on alone
const tenth = (v: number): number => Math.round(v * 10) / 10;

export class Link {
  readonly round: Round;
  readonly me: number;
  /** This page has no line at the moment, or none any more. */
  cut: 'no' | 'down' | 'lost' = 'no';
  onEvent: (e: Event, seat: number, again: boolean) => void = () => undefined;
  onTold: (t: Told, seat: number, age: number) => void = () => undefined;
  onGone: (seat: number) => void = () => undefined;
  private people: (string | null)[];
  private heard: number;
  private out: Event[] = [];
  private dealt = new Map<number, [number, number, number]>();
  private due = 0;
  private pack = 0;
  /** Tells the own messages of this page from those of the same player before a reload. */
  private readonly key = Math.floor(Math.random() * 1e9);

  constructor(readonly room: Room) {
    const round = (this.round = room.round!);
    this.people = [0, 1].map((i) => round.players.find((p) => p.seat === i)?.id ?? null);
    this.me = this.people.indexOf(room.me.id);
    this.heard = Math.max(room.now(), round.at);
    const seat = (p: Peer): number => this.people.indexOf(p.id);
    room.on('n', (d, from) => {
      const { k, e } = d as { k: number; e: Event[] }, own = from.me && k === this.key;
      if (!from.me) this.heard = Math.max(this.heard, room.now());
      for (const q of e) if (!own || ECHO.has(q[0])) this.onEvent(q, seat(from), from.me && !own);
    });
    room.onShare((d, from, at) => { this.heard = Math.max(this.heard, at); this.onTold(d as Told, seat(from), Math.max(0, Math.min(0.5, (room.now() - at) / 1000))); });
    room.onGone((p) => { const i = seat(p); if (i >= 0) this.onGone(i); });
    room.onLine((s) => { this.cut = s === 'back' ? 'no' : s; if (s === 'back') this.heard = room.now(); });
  }

  /** Seconds until the night begins, 0 once it has. */
  get wait(): number { return Math.max(0, (this.round.at - this.room.now()) / 1000); }
  get other(): number { return 1 - this.me; }
  /** Is the player in the room, and has their page spoken lately? */
  awake(seat: number): boolean {
    if (seat === this.me) return true;
    const p = this.room.peers.find((q) => q.id === this.people[seat]);
    return !!p && this.room.now() - this.heard < SILENT;
  }
  /** Does this page lead the night? */
  get lead(): boolean { return this.room.me.host || !this.awake(this.other); }

  tell(...e: Event): void { this.out.push(e); }
  /** Damage dealt by the own hero, and the push that goes with it. */
  deal(id: number, damage: number, kx: number, ky: number): void {
    const d = this.dealt.get(id);
    if (d) { d[0] += damage; d[1] += kx; d[2] += ky; } else this.dealt.set(id, [damage, kx, ky]);
  }
  /** At the end of every frame, also while the field stands still. */
  after(dt: number, told: () => Told): void {
    this.due -= dt; this.pack -= dt;
    if (this.pack <= 0) {
      this.pack = GATHER;
      for (const [id, d] of this.dealt) this.out.push(['d', id, tenth(d[0]), Math.round(d[1]), Math.round(d[2])]);
      this.dealt.clear();
      if (this.out.length) this.room.send('n', { k: this.key, e: this.out.splice(0) });
    }
    if (this.due <= 0) { this.due = EVERY; this.room.share(told()); }
  }
}
/** Events that count for the one who sent them, too, only when they come back: then both have heard the same before them. */
const ECHO = new Set(['level', 'end', 'rest', 'go']);
