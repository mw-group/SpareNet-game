// What is heard of the drive itself: motors, sliding rubber and felt run all the time and follow what happens.

import type { Ctx, Loop } from '../../../engine/api/core';
import type { Race, Rider } from './rules';
import { gap } from './track';
import { SOUNDS } from './sounds';

const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
const VOICE = { light: 1.14, even: 1, heavy: 0.84, nimble: 1.06 };

export class Ears {
  private loops: Record<string, Loop | null> = {}; private rev: number[] = [];
  constructor(private ctx: Ctx, private race: Race, private mine: number[]) {}
  private loop(key: string, sound: string, volume: number, rate = 1): void {
    if (!SOUNDS[sound]) return;
    const l = (this.loops[key] ??= volume > 0.004 ? this.ctx.audio.loop(sound, { volume, rate }) : null);
    if (l) { l.volume = clamp(volume, 0, 1); l.rate = clamp(rate, 0.25, 4); }
  }
  private motor(i: number, r: Rider, dt: number): number {
    const want = this.race.time < 0 ? 0.55 + (r.ready > 0 ? 0.45 : 0) : 0.6 + (r.v / 28) * 0.62 + (r.burst > 0 ? 0.16 : 0) + (r.key > 0 ? 0.24 : 0) + (r.air ? 0.1 : 0);
    this.rev[i] = (this.rev[i] ?? 0.55) + (want - (this.rev[i] ?? 0.55)) * (1 - Math.exp(-9 * dt));
    return this.rev[i] * VOICE[r.kart.id];
  }
  /** `quiet`: under a window, or before leaving. */
  update(dt: number, quiet = false): void {
    const { race, mine } = this, k = quiet ? 0.25 : 1;
    let skid = 0, rough = 0;
    for (const i of mine) {
      const r = race.riders[i];
      this.loop(`motor${i}`, 'motor', (mine.length > 1 ? 0.13 : 0.18) * k, this.motor(i, r, dt));
      if (r.air) continue;
      if (r.off) rough = Math.max(rough, clamp(r.v / 20, 0, 1)); else skid = Math.max(skid, r.slide ? 0.75 : r.spin ? 0.6 : clamp((Math.abs(r.yaw - r.way) - 0.12) * 2, 0, 0.6), r.ground === 'ink' ? 0.3 : 0);
    }
    this.loop('skid', 'skid', skid * 0.26 * k, 0.95 + skid * 0.12);
    this.loop('rough', 'rough', rough * 0.3 * k, 0.8 + rough * 0.35);
    // The nearest of the others, louder the closer it is.
    let near = -1, best = 26;
    race.riders.forEach((r, i) => { if (mine.includes(i)) return; for (const m of mine) { const d = Math.abs(gap(race.track.length, race.riders[m].s, r.s)); if (d < best) { best = d; near = i; } } });
    this.loop('other', 'motor', near >= 0 ? 0.12 * (1 - best / 26) ** 1.5 * k : 0, near >= 0 ? this.motor(near, race.riders[near], dt) : 1);
  }
}
