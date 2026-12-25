// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'wind': 'sfx/wind.wav',
  'rain': 'sfx/rain.wav',
  'cut': 'sfx/cut.wav',
  'swing1': 'sfx/swing1.wav',
  'swing2': 'sfx/swing2.wav',
  'swing3': 'sfx/swing3.wav',
  'hit1': 'sfx/hit1.wav',
  'hit2': 'sfx/hit2.wav',
  'hurt1': 'sfx/hurt1.wav',
  'hurt2': 'sfx/hurt2.wav',
  'dodge1': 'sfx/dodge1.wav',
  'dodge2': 'sfx/dodge2.wav',
  'bark1': 'sfx/bark1.wav',
  'bark2': 'sfx/bark2.wav',
  'grunt': 'sfx/grunt.mp3',
  'caw': 'sfx/caw.wav',
  'hiss': 'sfx/hiss.wav',
  'stone': 'sfx/stone.wav',
  'fall': 'sfx/fall.wav',
  'calm': 'sfx/calm.wav',
  'coin': 'sfx/coin.wav',
  'buy': 'sfx/buy.wav',
  'whet': 'sfx/whet.mp3',
  'page': 'sfx/page.wav',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
  'fire': 'sfx/fire.mp3',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'title': 'sfx/title.mp3',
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
  if (playing === name) return; if (!MUSIC[name]) { playing = name; ctx.audio.music(null); return; }
  playing = name; ctx.audio.music(name, { volume, fade: 1 });
}
/** A sound that goes on until the returned function is called: wind over the reeds, rain on the roof. */
export function hum(ctx: Ctx, name: string, volume: number): () => void { const l = ctx.audio.loop(name, { volume }); return () => l.stop(); }
