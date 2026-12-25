// Count to the Second Wave, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/seconds-to-the-quake.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'page', 'tick', 'ding', 'clunk', 'drum', 'pin', 'bell', 'dial', 'pick', 'safe', 'break', 'coin', 'buy', 'rain'], MP3 = ['thunder', 'win', 'lost', 'grand'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { day: 'sfx/day.mp3', night: 'sfx/night.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let now = '';
export function music(ctx: Ctx, name: 'day' | 'night', volume = 0.35): void { if (now === name + volume) return; now = name + volume; ctx.audio.music(name, { volume: volume, fade: 0.8 }); }
