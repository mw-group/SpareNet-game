// What is thrown down from above. First the ground darkens, the shadow grows, then it lands: always in the same few places,
// so that one learns them, and foes can be led there. The land says where; here is when, and what it does to whoever stands there.

import type { Field, Spot } from '../types';
import { crush } from './index';

/** One such place. `r`: half the width of what lands. `first`: it comes down as soon as he comes near, to show what this place is. */
export interface Fall { at: readonly [number, number, number]; r: number; first?: boolean }

/** Seconds the shadow grows; metres from which it counts; seconds between two, and how much that varies. */
export const WARN = 3, NEAR = 32, EVERY = 11, SPREAD = 5;
/** Half the life of a fresh hero, and the balance of most foes. */
const HARM = { damage: 48, push: 70 };

export class Above {
  private t = new Map<Fall, number>();
  /** One step. Gives back what has landed in it. */
  step(f: Field, falls: readonly Fall[], dt: number): Spot[] {
    const down: Spot[] = [], h = f.hero;
    for (const q of falls) {
      let t = this.t.get(q);
      if (t === undefined || t > WARN) {
        // Nobody near: it waits. A shadow that has begun always comes to its end.
        if (Math.hypot(h.x - q.at[0], h.z - q.at[2]) > NEAR) continue;
        t ??= WARN + (q.first ? 0.3 : 1 + f.rnd() * EVERY);
      }
      t -= dt;
      if (t <= 0) { const at = { x: q.at[0], y: q.at[1], z: q.at[2] }; down.push(at); crush(f, at, { r: q.r, ...HARM }); t = WARN + EVERY + (f.rnd() - 0.5) * SPREAD; }
      this.t.set(q, t);
    }
    return down;
  }
  /** What is on its way down, for Field.falls: foes see it as well, and the picture grows the shadow from it over WARN seconds. */
  soon(now: number): NonNullable<Field['falls']> { return [...this.t].filter(([, t]) => t <= WARN).map(([q, t]) => ({ x: q.at[0], z: q.at[2], r: q.r, at: now + t })); }
  /** An area went, or he has rested. */
  forget(): void { this.t.clear(); }
}
