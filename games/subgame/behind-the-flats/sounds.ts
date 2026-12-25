// Sounds borrowed from other games of ours until this one has its own: see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

export const SOUNDS: Record<string, string> = {
  'light': 'sfx/light.wav',
  'heavy': 'sfx/heavy.wav',
  'stand': 'sfx/stand.wav',
  'clap1': 'sfx/clap1.wav',
  'clap2': 'sfx/clap2.wav',
  'house': 'sfx/house.wav',
  'cheer': 'sfx/cheer.wav',
  'laugh1': 'sfx/laugh1.wav',
  'laugh2': 'sfx/laugh2.wav',
  'curtain': 'sfx/curtain.wav',
  'swap': 'sfx/swap.wav',
  'card': 'sfx/card.wav',
  'oops': 'sfx/oops.wav',
  'act': 'sfx/act.mp3',
  'won': 'sfx/won.mp3',
  'lost': 'sfx/lost.mp3',
  'full': 'sfx/full.mp3',
  'buy': 'sfx/buy.wav',
  'tap': 'sfx/tap.wav',
  'nope': 'sfx/nope.wav',
};
export const MUSIC: Record<string, string> = {
  'title': 'sfx/title.mp3',
  'show': 'sfx/show.mp3',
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
/** The house claps: a few hands, more hands, everybody. */
export function claps(ctx: Ctx, level: number): void {
  const n = Math.round(1 + level * 1.6); for (let i = 0; i < Math.min(3, n); i++) hear(ctx, 'clap', { volume: 0.35 + level * 0.08, rate: 0.9 + i * 0.13 });
  if (level >= 1) ctx.audio.play('house', { volume: 0.16 + level * 0.15 }); if (level >= 3.5) ctx.audio.play('cheer', { volume: 0.4 });
}
