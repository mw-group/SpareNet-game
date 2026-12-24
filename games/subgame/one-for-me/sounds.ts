// The sounds of the shop; sound-make.py computes them. What each one is for stands in art-tool/sound/briefs/one-for-me.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['tap', 'move', 'nope', 'crunch', 'land', 'chime', 'bag', 'tie', 'gold', 'oops', 'star', 'give', 'paper', 'chalk', 'tea', 'shake', 'phone', 'day', 'dusk'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** Steps of the five-note row, so that a long chain climbs without a wrong note. */
export const step = (n: number): number => 2 ** ([0, 2, 4, 7, 9][n % 5] / 12 + Math.floor(n / 5));
/** A guitar and somebody whistling; towards the evening it is another tune. */
export function tune(ctx: Ctx, chapter: number, loud = 0.3): { stop(): void } { const a = ctx.audio.loop(chapter < 5 ? 'day' : 'dusk', { volume: loud }); let on = true; return { stop: () => { if (on) { on = false; a.stop(0.4); } } }; }
