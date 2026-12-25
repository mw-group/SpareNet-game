// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'jump1': 'sfx/jump1.wav',
  'jump2': 'sfx/jump2.wav',
  'land1': 'sfx/land1.wav',
  'land2': 'sfx/land2.wav',
  'slide': 'sfx/slide.wav',
  'bead': 'sfx/bead.wav',
  'milk': 'sfx/milk.wav',
  'trip': 'sfx/trip.wav',
  'sew': 'sfx/sew.wav',
  'spring': 'sfx/spring.mp3',
  'dog': 'sfx/dog.mp3',
  'chime': 'sfx/chime.mp3',
  'shut': 'sfx/shut.mp3',
  'rest': 'sfx/rest.mp3',
  'lift': 'sfx/lift.wav',
  'put': 'sfx/put.wav',
  'set': 'sfx/set.wav',
  'buy': 'sfx/buy.wav',
  'enough': 'sfx/enough.mp3',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'title': 'sfx/title.mp3',
  'day': 'sfx/day.mp3',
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
/** Milk rings higher the longer the stride: the same road rings the same tune every lap, and a longer one as it grows. */
const TUNE = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24];
export function note(ctx: Ctx, n: number): void { ctx.audio.play('milk', { rate: 0.8 * 2 ** (TUNE[Math.min(TUNE.length - 1, Math.max(0, Math.floor(n / 1.5)))] / 12), volume: 0.8 }); }
