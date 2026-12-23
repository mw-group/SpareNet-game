// A round over the network. Nobody's hands wait for the line, and nothing exists twice:
//
// - Each page walks its own cook and tells the others where they stand.
// - One page leads: it runs the galley and shares the whole of it, fifteen times a second. A share may be lost, the next one
//   says everything again.
// - A press of the button goes out as a message that cannot be lost. On the own page it takes effect at once; when the
//   leader's galley arrives, whatever it does not contain yet is done again on top of it. If two grab the same onion, the
//   first press to arrive has it, and the other hand is empty again a moment later.
// - If the leader falls silent (closed, reloaded, phone in the pocket), the next page goes on from the last galley it saw,
//   with a higher `term`. Who leads and hears of a higher term stops leading.
import type { Room, Round } from '../../../engine/api/net';
import type { Galley, World } from './rules';

/** x, z, looking towards x, z, cell in front, 1 = standing with a hand free, 1 = walking. */
export type Body = [number, number, number, number, number, number, number];
interface Told { b: Body; w?: World; t?: number; h?: Record<number, Body> }

const EVERY = 0.066, SILENT = 2600;
const near = (v: number): number => Math.round(v * 100) / 100;
export const pack = (x: number, z: number, dx: number, dz: number, at: number, busy: boolean, moving: boolean): Body => [near(x), near(z), near(dx), near(dz), at, busy ? 1 : 0, moving ? 1 : 0];

export class Link {
  readonly round: Round;
  /** The seats of the round, 0 to 3, by player; the own one is `me`. */
  readonly people: string[];
  readonly me: number;
  lead: boolean;
  cut: 'no' | 'down' | 'lost' = 'no';
  /** The galley as the leader last told it. */
  truth: World | null = null;
  onBody: (seat: number, b: Body, age: number) => void = () => undefined;
  onWorld: () => void = () => undefined;
  onGone: (seat: number) => void = () => undefined;
  private term: number;
  private heard: number;
  private last = 0;
  private due = 0;
  private count: number;
  private presses: { seat: number; n: number; cell: number }[] = [];

  constructor(readonly room: Room) {
    const round = (this.round = room.round!), now = room.now();
    this.people = [...round.players].sort((a, b) => a.seat - b.seat).map((p) => p.id);
    this.me = this.people.indexOf(room.me.id);
    // Who comes back in the middle of a round listens first.
    const late = now > round.at + 1500;
    this.lead = this.me === 0 && !late;
    this.term = this.lead ? 1 : 0;
    this.heard = Math.max(now, round.at);
    this.count = Math.floor(Math.max(0, now - round.at) / 10); // higher than anything pressed before a reload
    room.on('press', (d, from) => {
      const seat = this.people.indexOf(from.id), { n, cell } = d as { n: number; cell: number };
      if (!from.me && seat >= 0) this.presses.push({ seat, n, cell });
    });
    room.onShare((d, from, at) => {
      const seat = this.people.indexOf(from.id), s = d as Told, age = Math.max(0, Math.min(0.4, (room.now() - at) / 1000));
      if (seat < 0) return;
      this.onBody(seat, s.b, age);
      if (!s.w || s.t! < this.term || (s.t === this.term && this.lead && seat > this.me)) return;
      this.lead = false; this.term = s.t!; this.truth = s.w; this.heard = room.now();
      for (const [k, b] of Object.entries(s.h ?? {})) this.onBody(+k, b, age);
      this.presses = this.presses.filter((p) => p.n > s.w!.ack[p.seat]);
      this.onWorld();
    });
    room.onGone((p) => { const i = this.people.indexOf(p.id); if (i >= 0) this.onGone(i); });
    room.onLine((s) => { this.cut = s === 'back' ? 'no' : s; if (s === 'back') this.heard = room.now(); });
  }
  /** Seconds until the round begins. */
  get wait(): number { return Math.max(0, (this.round.at - this.room.now()) / 1000); }
  /** The own press: numbered, sent, and kept until the leader knows it. */
  press(cell: number): number { const n = ++this.count; this.room.send('press', { n, cell }); if (!this.lead) this.presses.push({ seat: this.me, n, cell }); return n; }
  /** What the own hands did that the leader does not know yet. */
  open(): { n: number; cell: number }[] { return this.presses.filter((p) => p.seat === this.me); }
  /** For the leader: everything pressed that is not in `w` yet, in the order it arrived. */
  settle(g: Galley, w: World): void {
    for (const p of this.presses.splice(0)) if (p.n > w.ack[p.seat]) { g.act(w, p.seat, p.cell); w.ack[p.seat] = p.n; }
  }
  /** Once a frame. True when this page has to take the lead now. */
  update(dt: number, body: () => Body, w: World, helpers: () => Record<number, Body>): boolean {
    const now = this.room.now(), slept = now - this.last > 1200;
    this.last = now;
    // A page that was asleep has heard nothing by its own fault.
    if (slept) this.heard = Math.max(this.heard, now);
    if ((this.due -= dt) <= 0) { this.due = EVERY; this.room.share((this.lead ? { b: body(), w, t: this.term, h: helpers() } : { b: body() }) satisfies Told); }
    if (this.lead || this.wait > 0 || this.cut !== 'no' || now - this.heard < SILENT + this.me * 700) return false;
    this.lead = true; this.term += 1;
    return true;
  }
}
