// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'lift': 'sfx/lift.wav',
  'put1': 'sfx/put1.wav',
  'put2': 'sfx/put2.wav',
  'put3': 'sfx/put3.wav',
  'turn': 'sfx/turn.wav',
  'dusk': 'sfx/dusk.mp3',
  'lock': 'sfx/lock.wav',
  'roll1': 'sfx/roll1.wav',
  'roll2': 'sfx/roll2.wav',
  'wind': 'sfx/wind.wav',
  'thud1': 'sfx/thud1.wav',
  'thud2': 'sfx/thud2.wav',
  'thud3': 'sfx/thud3.wav',
  'sit': 'sfx/sit.mp3',
  'hop1': 'sfx/hop1.wav',
  'hop2': 'sfx/hop2.wav',
  'sack': 'sfx/sack.wav',
  'safe': 'sfx/safe.mp3',
  'sigh': 'sfx/sigh.wav',
  'page': 'sfx/page.wav',
  'dawn': 'sfx/dawn.mp3',
  'gift': 'sfx/gift.wav',
  'stamp': 'sfx/stamp.wav',
  'undo': 'sfx/undo.wav',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'day': 'sfx/day.mp3',
  'night': 'sfx/night.mp3',
};
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { put: 3, roll: 2, thud: 3, hop: 2 };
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
