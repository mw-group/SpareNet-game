// The beat, without pictures: her breath follows your hand, her fist says how much slower she will bear.

export type Special = 'wheel' | 'hic' | 'quiet' | 'swap';
export interface NightDef { who: number; place: number; from: number; to: number; dawn: number; base: number; noise: string[]; special?: Special; hands?: number }
const n = (who: number, place: number, from: number, to: number, dawn: number, base: number, noise: string[] = [], special?: Special, hands?: number): NightDef => ({ who, place, from, to, dawn, base: base / 100, noise, special, hands });
/** who: 0 mother, 1 father, 2 seat neighbour, 3 brother, 4 aunt, 5 everybody. place: 0 home, 1 train, 2 brother's room, 3 tent, 4 new house. */
export const NIGHTS: NightDef[] = [
  n(0, 0, 92, 57, 29, 14.3), n(0, 0, 94, 57, 26, 13.9), n(0, 0, 96, 57, 26, 13.4),
  n(1, 0, 96, 56, 28, 13.0, ['steps']), n(1, 0, 98, 58, 27, 12.6, ['dog']), n(1, 0, 100, 58, 28, 12.6, ['phone']),
  n(2, 1, 98, 58, 24, 12.2, [], 'wheel'), n(2, 1, 100, 56, 28, 11.8, ['bridge'], 'wheel'), n(2, 1, 101, 56, 28, 11.8, ['tunnel'], 'wheel'), n(2, 1, 102, 55, 28, 11.3, [], 'wheel'),
  n(3, 2, 100, 55, 38, 11.8, [], 'hic'), n(3, 2, 102, 54, 43, 11.3, ['piano'], 'hic'), n(3, 2, 104, 54, 44, 11.3, ['boom'], 'hic'),
  n(4, 3, 102, 54, 33, 10.9, ['rain', 'rain']), n(4, 3, 104, 53, 28, 10.9, [], 'quiet'), n(4, 3, 105, 52, 36, 10.9, ['frog', 'frog']), n(4, 3, 106, 52, 30, 10.5, [], 'quiet'),
  n(5, 4, 106, 52, 37, 10.9, ['steps'], 'swap', 2), n(5, 4, 107, 51, 38, 10.9, ['tape'], 'swap', 4), n(5, 4, 108, 50, 43, 10.9, ['dog', 'steps'], 'swap', 6),
];
export const LOW = 0.35, HIGH = 2.6, PATCH = 10, SAME = 0.25, NEED = 6, WHEEL = 0.06, HIC = 0.86, SWAP = 5, NEAR = 0.05;

export type Pat = 'first' | 'double' | 'good' | 'near' | 'slow' | 'fast' | 'left';
export type Out = { kind: 'noise'; name: string } | { kind: 'hic' } | { kind: 'swap' } | { kind: 'wheel' } | { kind: 'look' };
export type State = 'wait' | 'on' | 'asleep' | 'awake' | 'dawn';

export class Night {
  /** Seconds of one breath now, and at the goal. */
  h: number; readonly goal: number; readonly start: number;
  t = 0; fist = 1; fright = 0; last = 0; pats = 0; deep = 0; state: State = 'wait';
  /** What the latest pat was compared with. */
  long = 0; onWheel = false;
  private events: { at: number; out: Out }[] = []; private wheelAt = 0; private spare = false;
  constructor(readonly def: NightDef, random: () => number) {
    this.start = this.h = 60 / def.from; this.goal = 60 / def.to;
    const at = (f: number): number => (f + (random() - 0.5) * 0.08) * def.dawn, two = def.noise.length > 1;
    def.noise.forEach((name, i) => this.events.push({ at: at(def.special === 'hic' ? 0.58 : two ? [0.26, 0.55][i] : 0.4), out: { kind: 'noise', name } }));
    if (def.special === 'hic') for (const f of [0.2, 0.4, 0.68]) this.events.push({ at: at(f), out: { kind: 'hic' } });
    this.events.sort((a, b) => a.at - b.at);
  }
  /** How much longer than her own breath one pat may be, as a share. */
  get bear(): number { return this.def.base * this.fist; }
  /** Open fingers, 0 to 5: what the player sees of it. */
  get fingers(): number { return Math.max(0, Math.min(5, Math.round(((this.fist - LOW) / (HIGH - LOW)) * 5))); }
  /** 0 at the start, 1 at the goal. */
  get depth(): number { return Math.max(0, Math.min(1, Math.log(this.h / this.start) / Math.log(this.goal / this.start))); }
  get wheel(): number { return this.start * (this.goal / this.start) ** Math.min(1, this.t / (this.def.dawn * 0.8)); }
  /** Where in the breath she is: 0 out, one half in, 1 out again, more when the next pat is late. */
  phase(late = 0): number { return (this.t - this.last - late) / this.h; }
  step(dt: number): Out[] {
    const out: Out[] = []; if (this.state !== 'on') return out;
    this.t += dt;
    while (this.events.length && this.events[0].at <= this.t) {
      const e = this.events.shift()!.out; out.push(e);
      if (e.kind === 'noise') { this.scare(0.15); this.fist = Math.min(this.fist, 1); } else if (e.kind === 'hic') { this.spare = true; this.h = Math.max(this.start * 0.96, this.h * HIC); }
    }
    if (this.def.special === 'wheel' && this.t >= this.wheelAt) { out.push({ kind: 'wheel' }); this.wheelAt = this.t + this.wheel; }
    if (this.fright >= 1 || this.t - this.last > 10) this.state = 'awake'; else if (this.t >= this.def.dawn) this.state = 'dawn';
    return out;
  }
  /** `ago`: how many seconds ago the finger really came down. */
  pat(ago = 0): Pat {
    if (this.state === 'wait') { this.state = 'on'; this.last = -ago; this.pats = 1; return 'first'; }
    if (this.state !== 'on') return 'double';
    const now = this.t - ago, y = now - this.last; if (y < SAME) return 'double';
    this.last = now; this.pats++; this.long = y / this.h - 1; this.onWheel = this.def.special === 'wheel' && Math.abs(y / this.wheel - 1) < WHEEL;
    // The hand was away for a while: she notices, but her breath does not jump.
    if (y > this.h * 2.2) { this.scare(0.4); this.fist = LOW; this.deep = 0; return 'left'; }
    const bear = this.bear * (this.onWheel ? 1.35 : 1); let r: Pat = 'good';
    // The pat across a hiccup is not judged: nobody could have known. Just past the limit is only half a fright.
    if (this.spare) this.spare = false;
    else if (this.long > bear && this.long < bear + NEAR) { this.scare(0.06); this.fist = Math.max(LOW, this.fist * 0.7); r = 'near'; }
    else if (this.long > bear) { this.scare(0.18 + this.long - bear); this.fist = LOW; r = 'slow'; }
    else if (this.long < -0.12) { this.scare(0.12 - this.long); this.fist = Math.min(this.fist, 0.8); r = 'fast'; }
    else { this.fright = Math.max(0, this.fright - 0.02); this.fist = Math.min(HIGH, this.fist + (this.def.special === 'quiet' ? 0.26 : 0.18)); }
    this.h += 0.3 * (y - this.h);
    this.deep = (r === 'good' || r === 'near') && this.h >= this.goal * 0.97 ? this.deep + 1 : 0;
    if (this.fright >= 1) this.state = 'awake'; else if (this.deep >= NEED) this.state = 'asleep';
    return r;
  }
  private scare(v: number): void { this.fright = Math.min(1, this.fright + v * (this.def.special === 'quiet' ? 1.5 : 1)); }
  /** Patches of cloth for this night. */
  get patches(): number { return this.state === 'asleep' ? 12 + 2 * Math.min(4, Math.floor((1 - this.t / this.def.dawn) * 10)) : 5; }
}
