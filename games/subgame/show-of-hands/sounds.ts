// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'sea': 'sfx/sea.wav',
  'hammer': 'sfx/hammer.wav',
  'hand1': 'sfx/hand1.wav',
  'hand2': 'sfx/hand2.wav',
  'card': 'sfx/card.wav',
  'lift': 'sfx/lift.wav',
  'deal': 'sfx/deal.wav',
  'chair': 'sfx/chair.mp3',
  'pass': 'sfx/pass.mp3',
  'fail': 'sfx/fail.wav',
  'wave': 'sfx/wave.wav',
  'huff': 'sfx/huff.mp3',
  'oars': 'sfx/oars.wav',
  'eat': 'sfx/eat.wav',
  'leak': 'sfx/leak.wav',
  'sweet': 'sfx/sweet.mp3',
  'find': 'sfx/find.mp3',
  'coin': 'sfx/coin.wav',
  'buy': 'sfx/buy.wav',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
  'page': 'sfx/page.wav',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'title': 'sfx/title.mp3',
  'table': 'sfx/table.mp3',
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
/** A sound that goes on until the returned function is called: the sea behind the windows. */
export function hum(ctx: Ctx, name: string, volume: number): () => void { const l = ctx.audio.loop(name, { volume }); return () => l.stop(); }
