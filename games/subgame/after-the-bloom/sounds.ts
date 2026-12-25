// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'water': 'sfx/water.wav',
  'wind': 'sfx/wind.wav',
  'rain': 'sfx/rain.wav',
  'engine': 'sfx/engine.wav',
  'honey': 'sfx/honey.wav',
  'coin': 'sfx/coin.wav',
  'day': 'sfx/day.mp3',
  'open': 'sfx/open.mp3',
  'shut': 'sfx/shut.mp3',
  'phone': 'sfx/phone.mp3',
  'bell': 'sfx/bell.mp3',
  'sad': 'sfx/sad.mp3',
  'page1': 'sfx/page1.wav',
  'page2': 'sfx/page2.wav',
  'won': 'sfx/won.mp3',
  'snow': 'sfx/snow.mp3',
  'buy': 'sfx/buy.wav',
  'put': 'sfx/put.wav',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'title': 'sfx/title.mp3',
  'road': 'sfx/road.mp3',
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
/** A sound that goes on until the returned function is called: the engine, the rain, the sea. */
export function hum(ctx: Ctx, name: string, volume: number): () => void { const l = ctx.audio.loop(name, { volume }); return () => l.stop(); }
