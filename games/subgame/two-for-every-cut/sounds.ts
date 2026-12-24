// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
  'snip': 'sfx/snip.wav',
  'rustle1': 'sfx/rustle1.wav',
  'rustle2': 'sfx/rustle2.wav',
  'rustle3': 'sfx/rustle3.wav',
  'rustle4': 'sfx/rustle4.wav',
  'kudzu1': 'sfx/kudzu1.wav',
  'kudzu2': 'sfx/kudzu2.wav',
  'bloom1': 'sfx/bloom1.wav',
  'bloom2': 'sfx/bloom2.wav',
  'bloom3': 'sfx/bloom3.wav',
  'bloom4': 'sfx/bloom4.wav',
  'window': 'sfx/window.mp3',
  'water1': 'sfx/water1.mp3',
  'water2': 'sfx/water2.mp3',
  'meow': 'sfx/meow.mp3',
  'page1': 'sfx/page1.wav',
  'page2': 'sfx/page2.wav',
  'win': 'sfx/win.mp3',
  'lose': 'sfx/lose.mp3',
  'petal': 'sfx/petal.mp3',
  'gift': 'sfx/gift.mp3',
  'place1': 'sfx/place1.wav',
  'place2': 'sfx/place2.wav',
  'place3': 'sfx/place3.wav',
  'tool': 'sfx/tool.wav',
};
export const MUSIC: Record<string, string> = {
  'street': 'sfx/street.mp3',
};
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { rustle: 4, kudzu: 2, bloom: 4, water: 2, page: 2, place: 3 };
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
