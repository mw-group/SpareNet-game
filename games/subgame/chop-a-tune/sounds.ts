// Sounds are computed by sound/make.py. What each one is for stands in art-tool/sound/briefs/chop-a-tune.json.
import type { Ctx, Loop } from '../../../engine/api/core';
import type { Veg } from './art';

export const SOUNDS: Record<string, string> = Object.fromEntries(['v-low', 'v-mid', 'v-high', 'v-cat', 's-r', 's-c', 's-l', 'pop-r', 'pop-c', 'pop-l', 'pop-t', 'chop', 'chop2', 'peel', 'foot', 'spoon', 'tap', 'pour', 'oil', 'good', 'best', 'soso', 'coin', 'buy'].map((n) => [n, `sfx/${n}.wav`]));

const MAJOR = [0, 2, 4, 5, 7, 9, 11];
export const rate = (degree: number, base: number): number => base * 2 ** ((MAJOR[((degree % 7) + 7) % 7] + 12 * Math.floor(degree / 7)) / 12);

const HIGH = ['twins', 'brother', 'rope', 'mate', 'pupil', 'dancer', 'umbrella', 'cashier'], LOW = ['ding', 'watch', 'uncle', 'boat', 'cobbler', 'driver', 'donkey', 'coach', 'carpenter', 'tower', 'lotus', 'tofu', 'partner'];
export const voiceOf = (who: string): [string, number] => (who === 'cat' ? ['v-cat', 1.5] : HIGH.includes(who) ? ['v-high', 1.5] : LOW.includes(who) ? ['v-low', 0.75] : ['v-mid', 1]);

/** One singer: at most one tone at a time. */
export class Singer {
  private now: Loop | null = null;
  constructor(private ctx: Ctx, private name: string, private base: number, private volume: number) {}
  on(degree: number): void { this.off(); this.now = this.ctx.audio.loop(this.name, { volume: this.volume, rate: rate(degree, this.base) }); }
  off(fade = 0.045): void { this.now?.stop(fade); this.now = null; }
}
export const panSinger = (ctx: Ctx, kind: Veg, row: number): Singer => new Singer(ctx, 's-' + (kind === 't' ? 'r' : kind), row ? 0.9 : 1.2, row ? 0.5 : 0.55);
