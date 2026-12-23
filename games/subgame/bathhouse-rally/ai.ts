// The people of the inn at the table: when they strike, where to and how. Three strengths, and a manner of their own.
import type { Rally } from './rally';

/** Pace, topspin, side spin, how gladly they play to the edges, how gladly they play short. */
const MANNER = [
  { pace: 0.5, top: 0.3, side: 0.1, wide: 0.7, short: 0.08 }, // the boy: quick and straight on
  { pace: 0.34, top: -0.6, side: 0.5, wide: 1, short: 0.28 }, // the grandmother: chops, drops, corners
  { pace: 0.62, top: 0.15, side: 0, wide: 0.45, short: 0.02 }, // the boiler man: hard, not so exact
  { pace: 0.42, top: 0.85, side: 0.55, wide: 0.8, short: 0.08 }, // the young woman: much spin
];
/** Off in time (seconds), balls that are simply missed, the same against a fast one, force, how often they look where the other stands. */
const LEVEL = [
  { time: 0.13, miss: 0.045, fast: 0.24, pace: 0.5, look: 0.08 },
  { time: 0.08, miss: 0.028, fast: 0.15, pace: 1, look: 0.6 },
  { time: 0.035, miss: 0.012, fast: 0.05, pace: 1.6, look: 0.95 },
];

export class Hand {
  private plan: { n: number; at: number; miss: boolean } | null = null;
  constructor(private rally: Rally, readonly side: number, private who: number, private level: number, private next: () => number) {}
  update(): void {
    const { rally: r, side } = this, lv = LEVEL[this.level], me = MANNER[this.who], g = (): number => (this.next() + this.next() + this.next() - 1.5) * 1.6;
    if (r.turn !== side) return;
    if (r.phase === 'ready') {
      if (this.plan?.n !== r.n) this.plan = { n: r.n, at: 0.9 + this.next() * 0.5, miss: false };
      if (r.t > this.plan.at) r.strike(side, { aim: g() * 0.6, deep: 0.35 + this.next() * 0.55, pace: me.pace * lv.pace * this.next(), top: me.top * this.next(), side: me.side * g() });
      return;
    }
    const p = r.path!;
    if (this.plan?.n !== r.n) {
      const speed = Math.min(1, 0.5 / p.land!.t);
      this.plan = { n: r.n, at: p.best - 0.1 + g() * lv.time * (0.7 + speed), miss: this.next() < lv.miss + lv.fast * speed * speed * speed };
    }
    if (this.plan.miss || r.t < Math.min(this.plan.at, p.last - 0.12)) return;
    const foe = r.men[1 - side], k = side ? -1 : 1, away = foe.x * k > 0.05 ? -1 : foe.x * k < -0.05 ? 1 : this.next() < 0.5 ? -1 : 1;
    const aim = this.next() < lv.look ? away * (0.4 + me.wide * 0.5 * this.next()) : g() * me.wide * (this.level ? 1 : 0.55), short = this.next() < me.short * (0.4 + this.level * 0.4);
    r.strike(side, { aim: Math.max(-0.95, Math.min(0.95, aim)), deep: short ? 0.12 : 0.6 + this.next() * 0.28, pace: short ? 0.05 : me.pace * lv.pace * (0.7 + this.next() * 0.7), top: short ? -0.5 : me.top * (0.6 + this.next() * 0.4), side: me.side * g() });
  }
}
