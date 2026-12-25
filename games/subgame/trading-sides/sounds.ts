// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'pick': 'sfx/pick.wav',
  'set': 'sfx/set.wav',
  'take': 'sfx/take.wav',
  'coin': 'sfx/coin.wav',
  'pay': 'sfx/pay.mp3',
  'chair': 'sfx/chair.mp3',
  'walk': 'sfx/walk.wav',
  'knock': 'sfx/knock.wav',
  'talk': 'sfx/talk.wav',
  'step': 'sfx/step.wav',
  'dig': 'sfx/dig.wav',
  'gilt': 'sfx/gilt.mp3',
  'stamp': 'sfx/stamp.wav',
  'page': 'sfx/page.wav',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
  'buy': 'sfx/buy.wav',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
};
export const MUSIC: Record<string, string> = {
  'title': 'sfx/title.mp3',
  'table': 'sfx/table.mp3',
  'last': 'sfx/last.mp3',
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
  if (playing === name) return; if (!MUSIC[name]) { playing = name; ctx.audio.music(null); return; }
  playing = name; ctx.audio.music(name, { volume, fade: 1 });
}
