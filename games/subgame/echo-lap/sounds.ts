// Echo Lap, the sounds. All are borrowed from other games of this shelf for now: see borrowed.md.
// What each one should be stands in art-tool/sound/briefs/echo-lap.json; a new file under the same name replaces it.
import type { Ctx } from '../../../engine/api/core';

const WAV = ['motor', 'band0', 'band1', 'band2', 'band3', 'band4', 'swing', 'bump1', 'bump2', 'plate', 'splash', 'count', 'go', 'tap', 'page', 'nope', 'bell', 'shut'];
const MP3 = ['gate', 'win', 'lost', 'buy', 'lap', 'fine'];
export const SOUNDS: Record<string, string> = {};
for (const n of WAV) SOUNDS[n] = `sfx/${n}.wav`;
for (const n of MP3) SOUNDS[n] = `sfx/${n}.mp3`;
export const MUSIC: Record<string, string> = { atlas: 'sfx/atlas.mp3' };
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
let playing = '';
/** The song of the menus; none while a race is on, which has the band. */
export function music(ctx: Ctx, name = 'atlas'): void { if (playing === name) return; playing = name; ctx.audio.music(name || null, { volume: 0.38, fade: 0.8 }); }
/** The band of the race: one player more for every echo. `at` is how many echoes are out. */
export function band(ctx: Ctx): (at: number, wind: boolean, dt: number, quiet: boolean) => void {
  const loud = [0.4, 0.34, 0.34, 0.32, 0.32], all = loud.map((v, i) => ctx.audio.loop('band' + i, { volume: i < 1 ? v : 0 })), now = loud.map((v, i) => (i < 1 ? v : 0));
  return (at, wind, dt, quiet) => all.forEach((l, i) => { const to = quiet ? 0 : i <= at + 1 ? loud[i] * (wind && i === 0 ? 1.25 : 1) : 0; now[i] += (to - now[i]) * Math.min(1, dt * 2.5); l.volume = now[i]; });
}
