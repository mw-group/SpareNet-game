// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/one-clap-valley.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['clap', 'D', 'B', 'L', 'pick', 'drop', 'back', 'turn', 'coin', 'tap', 'move', 'no'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { wind: 'sfx/wind.mp3' };
const LOUD: Record<string, number> = { pick: 0.5, drop: 0.6, back: 0.5, turn: 0.55, coin: 0.6, tap: 0.4, move: 0.22, no: 0.5 };
export const hear = (ctx: Ctx, name: string): void => ctx.audio.play(name, { volume: LOUD[name] ?? 0.8 });
/** A very light wind behind everything; it can be switched off. */
export const wind = (ctx: Ctx, on: boolean): void => ctx.audio.music(on ? 'wind' : null, { volume: 0.22, fade: 1 });
