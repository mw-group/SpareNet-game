// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
  'stand1': 'sfx/stand1.wav',
  'stand2': 'sfx/stand2.wav',
  'fall1': 'sfx/fall1.wav',
  'fall2': 'sfx/fall2.wav',
  'fall3': 'sfx/fall3.wav',
  'jump1': 'sfx/jump1.wav',
  'jump2': 'sfx/jump2.wav',
  'land1': 'sfx/land1.wav',
  'land2': 'sfx/land2.wav',
  'crash': 'sfx/crash.wav',
  'door': 'sfx/door.wav',
  'tub': 'sfx/tub.wav',
  'gate': 'sfx/gate.mp3',
  'water': 'sfx/water.mp3',
  'meow': 'sfx/meow.mp3',
  'stop': 'sfx/stop.mp3',
  'bell': 'sfx/bell.mp3',
  'stamp1': 'sfx/stamp1.wav',
  'stamp2': 'sfx/stamp2.wav',
  'coin': 'sfx/coin.wav',
  'bag': 'sfx/bag.mp3',
};
export const MUSIC: Record<string, string> = {
  'festival': 'sfx/festival.mp3',
};
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { stand: 2, fall: 3, jump: 2, land: 2, stamp: 2 };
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
