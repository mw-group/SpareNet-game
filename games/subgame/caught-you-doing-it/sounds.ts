// The sounds, all computed by sound-make.py. The click is the driest and clearest of them; `w<animal>-<trick>` is that animal's
// part of one long whistled tune, longer with every trick.
import type { Ctx } from '../../../engine/api/core';
const NAMES = ['click', 'throw', 'crunch', 'yes', 'so', 'huh', 'act', 'o0', 'o1', 'o2', 'o3', 'steps', 'tick', 'sand', 'clap', 'cheer', 'glow', 'bell', 'buy', 'wheel', 'tap', 'move', 'nope', 'amb-yard', 'amb-fair', 'amb-gong', 'amb-snip', 'amb-water', ...[0, 1, 2, 3, 4, 5, 6, 7].flatMap((i) => [0, 1, 2].map((k) => `w${i}-${k}`))];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
export function hum(ctx: Ctx, names: string[]): { stop(): void } { const l = names.map((n) => ctx.audio.loop(n, { volume: n === 'amb-yard' || n === 'amb-fair' ? 0.3 : 0.22 })); return { stop: () => { for (const q of l) q.stop(0.4); l.length = 0; } }; }
