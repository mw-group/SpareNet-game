// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/seven-in-the-sack.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'lift', 'flip', 'hit', 'heavy', 'block', 'snore', 'ouch', 'big', 'heal', 'sting', 'miss', 'shuffle', 'swap', 'sit', 'coins', 'buy', 'stamp', 'win', 'lose', 'end'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { road: 'sfx/road.mp3', camp: 'sfx/camp.mp3' };
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2 }, last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 50) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.65) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name = 'road', volume = 0.26): void => ctx.audio.music(on ? name : null, { volume, fade: 1 });
