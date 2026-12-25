// The sounds of the house; sound-make.py computes them. Every thing is a loop of its own pitch, and all of them really sound together.
import type { Ctx } from '../../../engine/api/core';
import { THINGS } from './rules';

const NAMES = ['shoe', 'wipe', 'snore', 'turn', 'thunder', 'dark', 'light', 'snowfall', 'morning', 'empty', 'awake', 'begin', 'start', 'stop', 'coin', 'buy', 'tap', 'move', 'nope', ...THINGS.map((t) => 't-' + t.id)];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** Everything that sounds now, the seven loudest at most, gliding to its loudness; loud is many at once, never one alone. */
export function choir(ctx: Ctx): { set(loud: number[], muffled: boolean, fast: number): void; stop(): void } {
  const on: Record<number, { l: { volume: number; rate: number; stop(f?: number): void }; v: number }> = {};
  return { set: (loud, muffled, fast) => { const top = loud.map((v, i) => [v, i]).filter((q) => q[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 7).map((q) => q[1]); loud.forEach((v, i) => { const want = top.includes(i) ? Math.min(0.5, 0.1 + v * 0.0105) * (muffled ? 0.6 : 1) : 0; let q = on[i]; if (!q) { if (!want) return; q = on[i] = { l: ctx.audio.loop('t-' + THINGS[i].id, { volume: 0 }), v: 0 }; } q.v += (want - q.v) * 0.12; q.l.volume = q.v; if (i === fast) q.l.rate = 1.5; if (!want && q.v < 0.01) { q.l.stop(0.1); delete on[i]; } }); }, stop: () => { for (const k in on) { on[k].l.stop(0.2); delete on[k]; } } };
}
