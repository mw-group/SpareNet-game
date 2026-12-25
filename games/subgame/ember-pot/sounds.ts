// Sounds. All are borrowed from other games for now (borrowed.md); the brief for its own ones is art-tool/sound/briefs/ember-pot.json.
import type { Ctx } from '../../../engine/api/core';

const FILES = ['tap.wav', 'nope.wav', 'crackle.wav', 'feed.mp3', 'lid.wav', 'pick.wav', 'rain.wav', 'wind.wav', 'mud.wav', 'stone.wav', 'plank.wav', 'snow.wav', 'pluck.wav', 'page.wav', 'dark.mp3', 'morning.mp3', 'gift.mp3'];
export const SOUNDS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n.split('.')[0], 'sfx/' + n]));

export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** One more string for every window. */
const STRINGS = [0.5, 0.667, 0.75, 1, 1.125, 1.335];
export const strum = (ctx: Ctx, n: number): void => { for (let i = 0; i <= n && i < 6; i++) ctx.time.after(i * 0.13, () => hear(ctx, 'pluck', { volume: 0.5, rate: STRINGS[i] })); };
