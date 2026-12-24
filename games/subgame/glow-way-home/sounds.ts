// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
  'step1': 'sfx/step1.wav',
  'step2': 'sfx/step2.wav',
  'step3': 'sfx/step3.wav',
  'step4': 'sfx/step4.wav',
  'pour1': 'sfx/pour1.wav',
  'pour2': 'sfx/pour2.wav',
  'empty': 'sfx/empty.wav',
  'pick1': 'sfx/pick1.wav',
  'pick2': 'sfx/pick2.wav',
  'hit1': 'sfx/hit1.wav',
  'hit2': 'sfx/hit2.wav',
  'spill': 'sfx/spill.wav',
  'dark': 'sfx/dark.mp3',
  'safe1': 'sfx/safe1.wav',
  'safe2': 'sfx/safe2.wav',
  'safe3': 'sfx/safe3.wav',
  'safe4': 'sfx/safe4.wav',
  'whistle': 'sfx/whistle.mp3',
  'bridge': 'sfx/bridge.mp3',
  'fall': 'sfx/fall.mp3',
  'home': 'sfx/home.mp3',
  'lamp': 'sfx/lamp.mp3',
  'coin': 'sfx/coin.wav',
  'move': 'sfx/move.wav',
  'carried': 'sfx/carried.mp3',
};
export const MUSIC: Record<string, string> = {
  'cave': 'sfx/cave.mp3',
};
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { step: 4, pour: 2, pick: 2, hit: 2, safe: 4 };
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
/** The song goes away: the way back has only footsteps. */
export function quiet(ctx: Ctx, fade = 1): void { if (playing) { playing = ''; ctx.audio.music(null, { fade }); } }
