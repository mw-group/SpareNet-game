// One Notch Round, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/one-notch-round.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'page', 'coin', 'buy', 'turn', 'bow', 'hammer', 'can', 'fan', 'whistle', 'magnet', 'gone1', 'gone2', 'gone3', 'steal', 'hop', 'near'], MP3 = ['open', 'win', 'lost', 'grand'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { night: 'sfx/night.mp3', day: 'sfx/day.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let now = '';
export function music(ctx: Ctx, name: 'night' | 'day', volume = 0.4): void { if (now === name + volume) return; now = name + volume; ctx.audio.music(name, { volume: volume, fade: 0.8 }); }
