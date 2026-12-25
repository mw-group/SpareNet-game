// Sixteen Squares of Me, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/sixteen-squares.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';
const WAV = ['tap', 'nope', 'page', 'jump', 'step', 'land', 'drop', 'pick', 'flag', 'fall', 'blown', 'walk0', 'walk1', 'walk2', 'walk3', 'put'], MP3 = ['open', 'win', 'grand'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { road: 'sfx/road.mp3', night: 'sfx/night.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** The fewer squares, the higher the note: steps of a row of five notes. */
export const pitch = (n: number): number => { const i = 16 - n, row = [0, 2, 4, 7, 9]; return Math.pow(2, (row[i % 5] + 12 * Math.floor(i / 5) - 12) / 12); };
let now = '';
export function music(ctx: Ctx, name: 'road' | 'night', volume = 0.35): void { if (now === name + volume) return; now = name + volume; ctx.audio.music(name, { volume: volume, fade: 0.8 }); }
