// Swap or Not, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/swap-or-not.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';

const WAV = ['note', 'swap', 'land1', 'land2', 'land3', 'roll', 'creak', 'crash', 'tap', 'page', 'nope', 'sigh'];
const MP3 = ['win', 'open', 'gold'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { drum: 'sfx/drum.mp3', shop: 'sfx/shop.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** Every roll of a run stands one step higher; ten are one whole phrase. */
const STEP = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16];
export const tone = (ctx: Ctx, run: number, volume = 0.6, up = 0): void => { ctx.audio.play('note', { rate: 0.8 * 2 ** ((STEP[Math.max(0, run - 1) % 10] + up) / 12), volume: volume }); };
let playing = '';
export function music(ctx: Ctx, name = 'shop'): void { if (playing === name) return; playing = name; ctx.audio.music(name, { volume: 0.4, fade: 1.2 }); }
