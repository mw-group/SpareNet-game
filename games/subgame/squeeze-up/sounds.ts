// The sounds of the tree; sound-make.py computes them. Every bird has one note; twelve in a row are the morning tune.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['flock', 'lift', 'land', 'turn', 'purr', 'blow', 'sleep', 'gale', 'hoo', 'hopp', 'door', 'dawn', 'bud', 'buy', 'thaw', 'spring', 'tap', 'move', 'nope', 'amb-dusk', 'amb-wind', 'amb-room', ...Array.from({ length: 14 }, (_, i) => 'n' + i)];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
export function hum(ctx: Ctx, names: string[]): { stop(): void } { const on = names.map((n) => ctx.audio.loop(n, { volume: 0.32 })); return { stop: () => { for (const l of on) l.stop(0.4); } }; }
