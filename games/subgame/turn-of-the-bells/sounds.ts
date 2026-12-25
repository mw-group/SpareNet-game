// The sounds of the towers; sound-make.py computes them.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['call', 'hold', 'stand', 'rope', 'miss', 'heal', 'won', 'buy', 'steps', 'tap', 'move', 'nope', ...[0, 1, 2, 3, 4, 5, 6, 7].map((i) => 'bell' + i), ...[0, 1, 2, 3, 4, 5].map((i) => 'air' + i)];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** What one hears through the open belfry: market, mill, birds, wind, town, sea. */
export function air(ctx: Ctx, tower: number): { stop(): void } { const l = ctx.audio.loop('air' + tower, { volume: 0.22 }); return { stop: () => l.stop(0.5) }; }
