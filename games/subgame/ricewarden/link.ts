// Two wardens over the network. Both machines compute the whole hill themselves from the same orders. Orders and the
// ticks of the clock travel in one row that arrives in the same order everywhere: an order counts at the last tick that
// was announced before it. So nothing but orders has to be sent, and a page that was reloaded hears the row again and
// computes its way back.
import type { Room } from '../../../engine/api/net';
import type { Game, MapDef, Order } from './rules';

/** What the host decides at the start, and the hill itself: only the host needs to have it open. */
export interface Start { level: number; map: MapDef }
const EVERY = 0.15; // seconds between two announcements
const AHEAD = 3; // steps announced each time: as many as pass meanwhile

export class Link {
  /** The rules may go on up to this step. */
  private limit = 0;
  private done = 0;
  private row: { at: number; order: Order; from: string }[] = [];
  private due = 0;
  private sums = new Map<number, number>();
  /** False once the two machines have computed different things. */
  same = true;
  onNews: (what: 'gone' | 'down' | 'back' | 'lost') => void = () => undefined;
  /** An order of the other one was carried out. */
  onOther: (o: Order) => void = () => undefined;

  constructor(readonly room: Room, private game: Game) {
    room.on('go', (d) => { this.limit = Math.max(this.limit, d as number); });
    room.on('ask', (d, from) => { this.row.push({ at: this.limit, order: d as Order, from: from.id }); });
    room.on('sum', (d) => { const { at, sum } = d as { at: number; sum: number }, mine = this.sums.get(at); if (mine === undefined) this.sums.set(at, sum); else if (mine !== sum) this.same = false; });
    room.onGone(() => this.onNews('gone'));
    room.onLine((s) => this.onNews(s));
  }
  ask(order: Order): void { this.room.send('ask', order); }

  /** Seconds the picture may go on; calls `step` for every step of the rules. */
  advance(dt: number, step: () => void): void {
    const { room, game } = this;
    this.due -= dt;
    if (room.me.host && this.due <= 0 && !game.result) { this.due = Math.max(0, this.due + EVERY); room.send('go', this.limit + AHEAD); }
    // Behind after a reload: hurry. Otherwise keep a little in hand, so that a late message is not seen.
    const behind = this.limit - this.done;
    this.credit += behind > 40 ? Math.min(400, behind) : (dt / 0.05) * (1 + (behind - 5) * 0.06);
    while (this.credit >= 1 && !game.result) {
      if (this.done >= this.limit) { this.credit = 0.99; break; }
      this.credit--;
      while (this.row.length && this.row[0].at <= this.done) { const { order, from } = this.row.shift()!; if (game.order(order) && from !== room.me.id) this.onOther(order); }
      step(); this.done++;
      if (this.done % 200 === 0) { const sum = game.sum(), other = this.sums.get(this.done); if (other === undefined) { this.sums.set(this.done, sum); if (behind < 40) room.send('sum', { at: this.done, sum }); } else if (other !== sum) this.same = false; }
    }
  }
  private credit = 0;
  /** How far the picture is between two steps. */
  get part(): number { return Math.min(1, this.credit); }
}
