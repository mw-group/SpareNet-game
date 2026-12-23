// The running sounds of a box: what is poured, the rain, and the piece of music that belongs to the hour.
import type { Ctx, Loop } from '../../../engine/api/core';
import { MUSIC, SOUNDS } from './sounds';

/** How loud each one runs. A tool that is not here makes no running sound. */
const POUR: Record<string, number> = { earth: 0.5, sand: 0.45, stone: 0.5, water: 0.5 };

export class Pouring {
  private loops: Record<string, { it: Loop; now: number }> = {}; private what: string | null = null; private rain = false; private tune = '';
  constructor(private ctx: Ctx) {}
  pour(what: string | null): void { this.what = what && POUR[what] ? what : null; }
  sky(what: 'rain' | 'snow' | null): void { this.rain = what === 'rain'; }
  hour(h: number): void { const next = h === 3 ? 'night' : 'day'; if (next !== this.tune && MUSIC[next]) { this.tune = next; this.ctx.audio.music(next, { volume: 0.4, fade: 2 }); } }
  /** Loops start and stop softly: a finger that lifts for a moment must not cut the sound. */
  update(dt: number): void {
    for (const name of [...Object.keys(POUR), 'rain']) {
      const to = name === 'rain' ? (this.rain ? 0.35 : 0) : this.what === name ? POUR[name] : 0; let l = this.loops[name];
      if (!l) { if (!to || !SOUNDS[name]) continue; l = this.loops[name] = { it: this.ctx.audio.loop(name, { volume: 0 }), now: 0 }; }
      l.now += (to - l.now) * Math.min(1, dt * (name === 'rain' ? 1.5 : 7)); l.it.volume = l.now;
      if (!to && l.now < 0.01) { l.it.stop(); delete this.loops[name]; }
    }
  }
}
