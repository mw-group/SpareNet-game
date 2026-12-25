// Pot in the Dark, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/dark-pot.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'page', 'coin', 'drop', 'bubble', 'knock', 'lid', 'light', 'dark', 'ooh', 'aww', 'laugh1', 'laugh2', 'pick', 'sigh', 'quack', 'right'], MP3 = ['open', 'win', 'lost', 'buy', 'grand'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { room: 'sfx/room.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let loud = -1;
/** The talk of the room goes far away when the light is out. */
export function music(ctx: Ctx, volume = 0.32): void { if (loud === volume) return; loud = volume; ctx.audio.music('room', { volume: volume, fade: 0.6 }); }
