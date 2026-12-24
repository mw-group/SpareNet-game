// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/compass-legs.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'step-mat', 'step-plank', 'step-stone', 'step-mud', 'splash', 'hey', 'ripple', 'stretch', 'wall', 'bug', 'ink', 'key', 'lamp', 'rope', 'coins', 'stamp', 'wring', 'win', 'end'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { market: 'sfx/market.mp3', crickets: 'sfx/crickets.mp3' };
const LOUD: Record<string, number> = { tap: 0.45, move: 0.22, ripple: 0.4, stretch: 0.3, wall: 0.5, rope: 0.5, 'step-mat': 0.7, 'step-plank': 0.75, 'step-stone': 0.75 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 45) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.65) * volume, rate }); };
/** `late` 0 to 1: the market gets thinner as the evening goes on, at the very end only crickets are left. */
export const tune = (ctx: Ctx, on: boolean, late = 0): void => ctx.audio.music(on ? (late >= 1 ? 'crickets' : 'market') : null, { volume: late >= 1 ? 0.4 : 0.3 - late * 0.16, fade: 1.5 });
