// The sounds of the shop; sound-make.py computes them. What each one is for stands in art-tool/sound/briefs/keep-them-ticking.json.
import type { Ctx } from '../../../engine/api/core';
import { IDS } from './rules';

const NAMES = ['tap', 'move', 'nope', 'step1', 'step2', 'bass', 'choir', 'dull', 'late', 'stop', 'door', 'hang', 'coin', 'dawn', 'snore', 'drip', 'tick', 'buy', 'back', 'tower', ...IDS.map((id) => 'c-' + id)];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
