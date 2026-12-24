// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/one-armour.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'lift', 'sword', 'shield', 'boots', 'helm', 'undo', 'slash', 'miss', 'clank', 'ouch', 'jump', 'scare', 'sand', 'hide', 'mend', 'rest', 'win', 'lose', 'coins', 'stamp', 'repair', 'end'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { march: 'sfx/march.mp3', fire: 'sfx/fire.mp3' };
const LOUD: Record<string, number> = { tap: 0.45, move: 0.2, lift: 0.35 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 50) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.65) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: 'march' | 'fire'): void => ctx.audio.music(on ? name : null, { volume: name === 'march' ? 0.24 : 0.34, fade: 1 });
