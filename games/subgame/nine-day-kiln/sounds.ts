// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
  'put1': 'sfx/put1.wav',
  'put2': 'sfx/put2.wav',
  'lift': 'sfx/lift.wav',
  'log1': 'sfx/log1.wav',
  'log2': 'sfx/log2.wav',
  'shut': 'sfx/shut.wav',
  'rest': 'sfx/rest.wav',
  'seal': 'sfx/seal.mp3',
  'ready': 'sfx/ready.mp3',
  'brick1': 'sfx/brick1.wav',
  'brick2': 'sfx/brick2.wav',
  'brick3': 'sfx/brick3.wav',
  'show1': 'sfx/show1.wav',
  'show2': 'sfx/show2.wav',
  'dull': 'sfx/dull.wav',
  'crack': 'sfx/crack.wav',
  'fresh': 'sfx/fresh.mp3',
  'coin': 'sfx/coin.wav',
  'buy': 'sfx/buy.wav',
  'page': 'sfx/page.wav',
};
export const MUSIC: Record<string, string> = {
  'yard': 'sfx/yard.mp3',
};
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { put: 2, log: 2, brick: 3, show: 2 };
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
