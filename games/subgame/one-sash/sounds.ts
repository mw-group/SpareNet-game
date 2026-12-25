// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'step1': 'sfx/step1.wav',
  'step2': 'sfx/step2.wav',
  'step3': 'sfx/step3.wav',
  'wind': 'sfx/wind.wav',
  'rain': 'sfx/rain.wav',
  'hush': 'sfx/hush.mp3',
  'dry': 'sfx/dry.wav',
  'lane': 'sfx/lane.wav',
  'dash': 'sfx/dash.wav',
  'start': 'sfx/start.mp3',
  'hand': 'sfx/hand.wav',
  'knot': 'sfx/knot.mp3',
  'cheer': 'sfx/cheer.wav',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
  'work': 'sfx/work.wav',
  'swap': 'sfx/swap.wav',
  'page': 'sfx/page.wav',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'title': 'sfx/title.mp3',
  'last': 'sfx/last.mp3',
};
// ── Playing
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = {}; for (const n of Object.keys(SOUNDS)) { const m = /^([a-z]+)(\d)$/.exec(n); if (m) TAKES[m[1]] = Math.max(TAKES[m[1]] ?? 0, Number(m[2])); }
const last: Record<string, number> = {};
export function hear(ctx: Ctx, name: string, o?: { volume?: number; rate?: number }): void {
  const n = TAKES[name];
  if (n) name += (last[name] = ((last[name] ?? 0) % n) + 1);
  if (SOUNDS[name]) ctx.audio.play(name, o);
}
let playing = '';
export function music(ctx: Ctx, name: string, volume = 0.5): void {
  if (playing === name || !MUSIC[name]) return;
  playing = name; ctx.audio.music(name, { volume, fade: 1 });
}
/** Music off: the road has its own sounds. */
export function calm(ctx: Ctx): void { playing = ''; ctx.audio.music(null, { fade: 1 }); }
