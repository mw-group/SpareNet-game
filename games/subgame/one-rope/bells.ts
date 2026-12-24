// The law of the tower, without pictures: five bells on one rope. Every bell is a pendulum with its own time, kept as
// the place `x` and the speed `v` in units of the height at which it rings, so that 1 is exactly loud enough.
export interface BellDef { name: 'grain' | 'cup' | 'sister' | 'jar' | 'grandpa'; period: number; fade: number }
/** Seconds for one swing to and fro, and how much of its height it loses in that time. */
export const BELLS: BellDef[] = [{ name: 'grain', period: 0.8, fade: 0.08 }, { name: 'cup', period: 1.15, fade: 0.07 }, { name: 'sister', period: 1.6, fade: 0.06 }, { name: 'jar', period: 2.3, fade: 0.04 }, { name: 'grandpa', period: 3.1, fade: 0.03 }];
export const PUSH = 0.2, TOP = 1.3, TOGETHER = 5, DOVE = 0.7;

export class Bell {
  x = 0;
  v = 0;
  /** When it last rang. */
  rang = -99;
  readonly w: number;
  readonly def: BellDef;
  constructor(def: BellDef, high = 0, phase = 0) { this.def = def; this.w = (2 * Math.PI) / def.period; this.x = high * Math.sin(phase); this.v = high * Math.cos(phase); }
  get high(): number { return Math.hypot(this.x, this.v); }
  /** 1 when a pull helps as much as it can, -1 when it takes away as much. */
  get way(): number { const h = this.high; return h < 0.02 ? 0 : this.v / h; }
  /** Seconds until it goes through its lowest point forward, where its tick is heard. */
  get tick(): number { let a = Math.atan2(this.x, this.v); if (a > 0) a -= 2 * Math.PI; return -a / this.w; }
  pull(): void { this.v += PUSH; const h = this.high; if (h > TOP) { this.x *= TOP / h; this.v *= TOP / h; } }
  /** Turns the pendulum on. Tells what was passed on the way: the lowest point forward, the highest point. */
  step(dt: number, held: boolean): { tick: boolean; peak: boolean } {
    const a = this.w * dt, c = Math.cos(a), s = Math.sin(a), k = Math.pow(1 - this.def.fade, dt / this.def.period) * (held ? Math.exp(-4.5 * dt) : 1), x = (this.x * c + this.v * s) * k, v = (this.v * c - this.x * s) * k, tick = this.x < 0 && x >= 0, peak = this.v > 0 && v <= 0;
    this.x = x; this.v = v; return { tick, peak };
  }
}
export type Sound = { what: 'tick' | 'ring' | 'dove'; bell: number };
export class Tower {
  time = 0;
  held = false;
  bells: Bell[];
  /** Where doves sleep. */
  doves = new Set<number>();
  /** Until when they are in the air and nothing counts. */
  flutter = -1;
  news: Sound[] = [];
  constructor(high = 0.1) { this.bells = BELLS.map((d, i) => new Bell(d, high, i * 1.9)); }
  pull(): void { for (const b of this.bells) b.pull(); }
  step(dt: number): void {
    // Small steps, so that nothing depends on how fast the picture is drawn.
    for (let left = dt; left > 1e-9; left -= 0.005) {
      const d = Math.min(0.005, left); this.time += d;
      this.bells.forEach((b, i) => {
        const { tick, peak } = b.step(d, this.held);
        if (tick && b.high > 0.06) this.news.push({ what: 'tick', bell: i });
        if (peak && b.high >= 1) { b.rang = this.time; this.news.push({ what: 'ring', bell: i }); }
        if (this.doves.has(i) && this.time > this.flutter && b.high >= DOVE) { this.flutter = this.time + 4; b.x *= 0.6; b.v *= 0.6; this.news.push({ what: 'dove', bell: i }); }
      });
    }
  }
  /** Have all of these rung within the same few seconds? */
  together(set: readonly number[], since = -99): boolean { return this.time > this.flutter && set.every((i) => this.bells[i].rang > since && this.time - this.bells[i].rang < TOGETHER); }
}
/** How good a pull would be for all of these at once, -1 to 1. Whoever swings lower counts for more. */
export function lean(t: Tower, set: readonly number[]): number { let s = 0, all = 0; set.forEach((i, k) => { const b = t.bells[i], g = Math.max(0.12, 1.12 + k * 0.05 - b.high) * (0.6 + 0.4 * k); s += g * b.way; all += g; }); return all ? s / all : 0; }
/** Pulls well for a set of bells: the masters' way, the knocking of the portrait, the bells of the first page. */
export class Ringer {
  private was = -9;
  private rest = 0;
  now(t: Tower, set: readonly number[], sure = 0.35): boolean { if (t.time < this.rest) return false; const s = lean(t, set), go = s < this.was && this.was > sure; this.was = go ? -9 : s; if (go) this.rest = t.time + 0.2; return go; }
}
