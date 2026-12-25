// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'rain': 'sfx/rain.wav',
  'put': 'sfx/put.wav',
  'lift': 'sfx/lift.wav',
  'tie': 'sfx/tie.wav',
  'buy': 'sfx/buy.wav',
  'bell': 'sfx/bell.wav',
  'door': 'sfx/door.wav',
  'step1': 'sfx/step1.wav',
  'step2': 'sfx/step2.wav',
  'step3': 'sfx/step3.wav',
  'talk1': 'sfx/talk1.wav',
  'laugh1': 'sfx/laugh1.wav',
  'laugh2': 'sfx/laugh2.wav',
  'laugh3': 'sfx/laugh3.wav',
  'pour': 'sfx/pour.wav',
  'bowl': 'sfx/bowl.wav',
  'cheer': 'sfx/cheer.wav',
  'page': 'sfx/page.wav',
  'build': 'sfx/build.wav',
  'won': 'sfx/won.mp3',
  'night': 'sfx/night.mp3',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'title': 'sfx/title.mp3',
  'day': 'sfx/day.mp3',
  'evening': 'sfx/evening.mp3',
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
/** A sound that goes on until the returned function is called: the rain on the roof. */
export function hum(ctx: Ctx, name: string, volume: number): () => void { const l = ctx.audio.loop(name, { volume }); return () => l.stop(); }
