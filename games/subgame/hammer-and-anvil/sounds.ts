// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'butt': 'sfx/butt.wav',
  'slide': 'sfx/slide.wav',
  'firm': 'sfx/firm.wav',
  'kettle': 'sfx/kettle.wav',
  'pot': 'sfx/pot.mp3',
  'cupboard': 'sfx/cupboard.mp3',
  'bell': 'sfx/bell.mp3',
  'rack': 'sfx/rack.mp3',
  'stove': 'sfx/stove.wav',
  'break1': 'sfx/break1.wav',
  'break2': 'sfx/break2.wav',
  'row': 'sfx/row.mp3',
  'miss': 'sfx/miss.wav',
  'hurt1': 'sfx/hurt1.wav',
  'hurt2': 'sfx/hurt2.wav',
  'block': 'sfx/block.wav',
  'down': 'sfx/down.mp3',
  'up': 'sfx/up.mp3',
  'raise': 'sfx/raise.wav',
  'land1': 'sfx/land1.wav',
  'land2': 'sfx/land2.wav',
  'call': 'sfx/call.wav',
  'clear': 'sfx/clear.mp3',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
  'coin': 'sfx/coin.wav',
  'buy': 'sfx/buy.wav',
  'page': 'sfx/page.wav',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'title': 'sfx/title.mp3',
  'street': 'sfx/street.mp3',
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
