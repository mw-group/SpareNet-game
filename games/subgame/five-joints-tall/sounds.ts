// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
  'splash1': 'sfx/splash1.mp3',
  'splash2': 'sfx/splash2.mp3',
  'wade1': 'sfx/wade1.wav',
  'wade2': 'sfx/wade2.wav',
  'wade3': 'sfx/wade3.wav',
  'wade4': 'sfx/wade4.wav',
  'hit1': 'sfx/hit1.wav',
  'hit2': 'sfx/hit2.wav',
  'hit3': 'sfx/hit3.wav',
  'heavy1': 'sfx/heavy1.wav',
  'heavy2': 'sfx/heavy2.wav',
  'swing1': 'sfx/swing1.wav',
  'swing2': 'sfx/swing2.wav',
  'swing3': 'sfx/swing3.wav',
  'step1': 'sfx/step1.wav',
  'step2': 'sfx/step2.wav',
  'sat1': 'sfx/sat1.wav',
  'sat2': 'sfx/sat2.wav',
  'sat3': 'sfx/sat3.wav',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
  'flag': 'sfx/flag.mp3',
  'buy': 'sfx/buy.wav',
  'lamp': 'sfx/lamp.mp3',
  // Our own, from make-sounds.mjs
  'snap1': 'sfx/snap1.wav',
  'snap2': 'sfx/snap2.wav',
  'tok1': 'sfx/tok1.wav',
  'tok2': 'sfx/tok2.wav',
  'tok3': 'sfx/tok3.wav',
  'croak1': 'sfx/croak1.wav',
  'croak2': 'sfx/croak2.wav',
  'join': 'sfx/join.wav',
  'part': 'sfx/part.wav',
  'chop': 'sfx/chop.wav',
  'cry': 'sfx/cry.wav',
  'whine': 'sfx/whine.wav',
  'grunt': 'sfx/grunt.wav',
  'shell': 'sfx/shell.wav',
  'drum': 'sfx/drum.wav',
};
export const MUSIC: Record<string, string> = {
  'river': 'sfx/river.mp3',
};
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { snap: 2, tok: 3, croak: 2, splash: 2, wade: 4, hit: 3, heavy: 2, swing: 3, step: 2, sat: 3 };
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
