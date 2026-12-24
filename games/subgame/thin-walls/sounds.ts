// The tenants play on one beat in one key (make-sounds.mjs); the rest is borrowed for now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  // Worked out by make-sounds.mjs: the tenants' own noises.
  'v-bird': 'sfx/v-bird.wav',
  'v-cello': 'sfx/v-cello.wav',
  'v-cricket': 'sfx/v-cricket.wav',
  'v-cry': 'sfx/v-cry.wav',
  'v-hammer': 'sfx/v-hammer.wav',
  'v-knead': 'sfx/v-knead.wav',
  'v-laugh': 'sfx/v-laugh.wav',
  'v-page': 'sfx/v-page.wav',
  'v-piano': 'sfx/v-piano.wav',
  'v-radio': 'sfx/v-radio.wav',
  'v-radio2': 'sfx/v-radio2.wav',
  'v-radio3': 'sfx/v-radio3.wav',
  'v-run': 'sfx/v-run.wav',
  'v-snore': 'sfx/v-snore.wav',
  'v-steps': 'sfx/v-steps.wav',
  'v-talk': 'sfx/v-talk.wav',
  'v-tap': 'sfx/v-tap.wav',
  'hm': 'sfx/hm.wav',
  // Borrowed.
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
  'lift': 'sfx/lift.wav',
  'put1': 'sfx/put1.wav',
  'put2': 'sfx/put2.wav',
  'door': 'sfx/door.mp3',
  'sun': 'sfx/sun.mp3',
  'rug': 'sfx/rug.mp3',
  'shelf': 'sfx/shelf.mp3',
  'note': 'sfx/note.wav',
  'coin': 'sfx/coin.wav',
  'moon': 'sfx/moon.mp3',
  'build': 'sfx/build.mp3',
  'pass': 'sfx/pass.mp3',
  'fail': 'sfx/fail.mp3',
  'knock': 'sfx/knock.mp3',
};
export const MUSIC: Record<string, string> = {
  'lobby': 'sfx/lobby.mp3',
};
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { put: 2 };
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
/** No music: the house itself is to be heard. */
export function quiet(ctx: Ctx, fade = 0.6): void { if (!playing) return; playing = ''; ctx.audio.music(null, { fade }); }
