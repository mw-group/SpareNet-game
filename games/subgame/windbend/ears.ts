// What is heard of the ride itself: engine, wind, tyres, ground and rain run all the time and follow what happens.

import type { Ctx, Loop } from '../../../engine/api/core';
import type { Race, Rider } from './rules';
import { gap, groundAt } from './track';
import { hear, SOUNDS } from './sounds';

const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
/** Speed at which each gear ends, metres per second. */
const GEARS = [11, 20, 30, 41, 53, 90];

export class Ears {
  private loops: Record<string, Loop | null> = {}; private gear: number[] = []; private rev: number[] = []; private shift: number[] = [];
  constructor(private ctx: Ctx, private race: Race, private mine: number[], private rain: number) {}
  private loop(key: string, sound: string, volume: number, rate = 1): void {
    if (!SOUNDS[sound]) return;
    const l = (this.loops[key] ??= volume > 0.004 ? this.ctx.audio.loop(sound, { volume, rate }) : null);
    if (l) { l.volume = clamp(volume, 0, 1); l.rate = clamp(rate, 0.25, 4); }
  }
  private engine(i: number, r: Rider, dt: number, tell: boolean): number {
    const g = (this.gear[i] ??= 0);
    if (r.v > GEARS[g] && g < 5) { this.gear[i] = g + 1; this.shift[i] = 0.14; if (tell) hear(this.ctx, 'gear', { volume: 0.22, rate: 0.95 + g * 0.03 }); }
    else if (g > 0 && r.v < GEARS[g - 1] * 0.86) this.gear[i] = g - 1;
    const now = this.gear[i], low = now ? GEARS[now - 1] * 0.62 : 0, span = (Math.min(GEARS[now], 66) - low) || 1;
    this.shift[i] = Math.max(0, (this.shift[i] ?? 0) - dt);
    const still = this.race.time < 0 || r.v < 3, want = r.down ? 0.45 : (still ? 0.52 + r.hands.gas * 0.75 : 0.72 + ((r.v - low) / span) * 0.72) * (r.air ? 1.12 : 1) + (r.burst > 0 ? 0.1 : 0) - (this.shift[i] > 0 ? 0.16 : 0);
    this.rev[i] = (this.rev[i] ?? 0.5) + (want - (this.rev[i] ?? 0.5)) * (1 - Math.exp(-(r.air ? 5 : 11) * dt));
    return this.rev[i];
  }
  /** `quiet`: under a window, or before leaving. */
  update(dt: number, quiet = false): void {
    const { race, mine } = this, two = mine.length > 1, k = quiet ? 0.25 : 1;
    let wind = 0, tyre = 0, loose = 0;
    for (const i of mine) {
      const r = race.riders[i], ground = groundAt(race.track, r.s), rate = this.engine(i, r, dt, true);
      this.loop(`engine${i}`, 'engine', (0.16 + r.hands.gas * 0.12) * (two ? 0.75 : 1) * k * (r.down ? 0.5 : 1), rate * (r.bike.id === 'boar' ? 0.86 : r.bike.id === 'swift' ? 1.1 : 1));
      wind = Math.max(wind, r.v / 62); if (r.air || r.down) continue;
      const slip = Math.abs(r.out) * 2.6 + r.hands.brake * (r.v > 18 ? 0.35 : 0);
      if (r.off || ground === 'dirt' || ground === 'snow') loose = Math.max(loose, clamp(r.v / 45, 0, 1) * (0.7 + slip * 0.6)); else tyre = Math.max(tyre, clamp(slip, 0, 1) * (ground === 'wet' ? 0.6 : 1));
    }
    this.loop('wind', 'wind', clamp(wind * wind * 0.34, 0, 0.42) * k, 0.8 + wind * 0.45);
    this.loop('tyre', 'tyre', tyre * 0.26 * k, 0.92 + wind * 0.2);
    this.loop('gravel', 'gravel', loose * 0.3 * k, 0.8 + wind * 0.4);
    this.loop('rain', 'rain', this.rain * 0.22 * k);
    // The nearest of the others, louder the closer it is.
    let near = -1, best = 45;
    race.riders.forEach((r, i) => { if (mine.includes(i)) return; for (const m of mine) { const d = Math.abs(gap(race.track.length, race.riders[m].s, r.s)); if (d < best) { best = d; near = i; } } });
    if (near >= 0) { const r = race.riders[near], from = race.riders[mine[0]], rate = this.engine(near, r, dt, false); this.loop('other', 'engine', 0.17 * (1 - best / 45) ** 1.5 * k, rate * 0.93 * (1 + clamp((from.v - r.v) * (gap(race.track.length, from.s, r.s) > 0 ? 1 : -1) * 0.004, -0.08, 0.08))); } else this.loop('other', 'engine', 0);
  }
}
