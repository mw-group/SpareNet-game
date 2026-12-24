// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/one-spark.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'leap', 'roll', 'drip', 'hiss', 'cold', 'out', 'lit', 'chair', 'oil', 'seal', 'end', 'on-paper', 'on-match', 'on-hay', 'on-chips', 'on-cloth', 'on-cone', 'on-damp', 'on-resin', 'on-candle', 'on-coal', 'rain'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { night: 'sfx/night.mp3' };
const LOUD: Record<string, number> = { tap: 0.45, move: 0.2, leap: 0.4, drip: 0.55, cold: 0.4 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 50) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.65) * volume, rate }); };
/** On the way the tune stands back behind the rain. */
export const tune = (ctx: Ctx, on: boolean, out: boolean): void => ctx.audio.music(on ? 'night' : null, { volume: out ? 0.13 : 0.26, fade: 1.2 });
/** The rain itself: quieter and duller under a roof. */
export function rainfall(ctx: Ctx, on: boolean): { near(v: number, dt: number): void; stop(): void } {
  if (!on) return { near: () => undefined, stop: () => undefined }; const e = ctx.audio.loop('rain', { volume: 0.2 }); let v = 0.6;
  return { near(w, dt) { v += (w - v) * Math.min(1, dt * 5); e.volume = 0.32 * v; e.rate = 0.82 + 0.18 * v; }, stop() { e.stop(0.2); } };
}
