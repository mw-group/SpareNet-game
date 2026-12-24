// The effects are computed by sound-make.py, the music is borrowed for now (borrowed.md); what each one is for stands in
// ../art-tool/sound/briefs/brake-only.json.
import type { Ctx } from '../../../engine/api/core';
import { memory } from './store';
export const SOUNDS: Record<string, string> = Object.fromEntries(['tap', 'lever', 'slide', 'stop', 'off', 'water', 'open', 'close', 'in', 'out', 'coin', 'walk', 'spill', 'still', 'come', 'done', 'lost', 'buy'].map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { house: 'sfx/house.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
export function music(ctx: Ctx): void { ctx.audio.music(memory(ctx).music ? 'house' : null, { volume: 0.2, fade: 0.8 }); }
