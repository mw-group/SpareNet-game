// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
  'feed1': 'sfx/feed1.wav',
  'feed2': 'sfx/feed2.wav',
  'feed3': 'sfx/feed3.wav',
  'grow': 'sfx/grow.mp3',
  'knock1': 'sfx/knock1.wav',
  'knock2': 'sfx/knock2.wav',
  'knock3': 'sfx/knock3.wav',
  'thud1': 'sfx/thud1.wav',
  'thud2': 'sfx/thud2.wav',
  'thud3': 'sfx/thud3.wav',
  'swing1': 'sfx/swing1.wav',
  'swing2': 'sfx/swing2.wav',
  'swing3': 'sfx/swing3.wav',
  'roll1': 'sfx/roll1.wav',
  'roll2': 'sfx/roll2.wav',
  'hurt1': 'sfx/hurt1.wav',
  'hurt2': 'sfx/hurt2.wav',
  'land1': 'sfx/land1.wav',
  'land2': 'sfx/land2.wav',
  'dash': 'sfx/dash.wav',
  'bump': 'sfx/bump.wav',
  'tell1': 'sfx/tell1.wav',
  'tell2': 'sfx/tell2.wav',
  'horn1': 'sfx/horn1.wav',
  'horn2': 'sfx/horn2.wav',
  'horn3': 'sfx/horn3.wav',
  'laugh1': 'sfx/laugh1.wav',
  'laugh2': 'sfx/laugh2.wav',
  'laugh3': 'sfx/laugh3.wav',
  'won': 'sfx/won.mp3',
  'lose': 'sfx/lose.mp3',
  'gate': 'sfx/gate.mp3',
  'bell': 'sfx/bell.mp3',
  'drop1': 'sfx/drop1.wav',
  'drop2': 'sfx/drop2.wav',
  'drop3': 'sfx/drop3.wav',
  'buy': 'sfx/buy.wav',
  'lamp': 'sfx/lamp.mp3',
  'step1': 'sfx/step1.wav',
  'step2': 'sfx/step2.wav',
  'step3': 'sfx/step3.wav',
  'step4': 'sfx/step4.wav',
};
export const MUSIC: Record<string, string> = {
  'walk': 'sfx/walk.mp3',
};
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { feed: 3, knock: 3, thud: 3, swing: 3, roll: 2, hurt: 2, land: 2, tell: 2, horn: 3, laugh: 3, drop: 3, step: 4 };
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
