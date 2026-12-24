// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'steps': 'sfx/steps.wav', // our own, make-sounds.mjs
  'bell': 'sfx/bell.mp3',
  'sit1': 'sfx/sit1.wav',
  'sit2': 'sfx/sit2.wav',
  'sit3': 'sfx/sit3.wav',
  'coin': 'sfx/coin.wav',
  'open': 'sfx/open.mp3',
  'seat': 'sfx/seat.mp3',
  'shut': 'sfx/shut.mp3',
  'ask': 'sfx/ask.mp3',
  'over': 'sfx/over.wav',
  'snow': 'sfx/snow.mp3',
  'wind': 'sfx/wind.wav',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
  'bow': 'sfx/bow.mp3',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'road': 'sfx/road.mp3',
};
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { sit: 3 };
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
