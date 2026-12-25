// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/falling-tower.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'step', 'jump', 'land', 'climb', 'floor', 'open', 'warn', 'slide', 'hit', 'gap', 'back', 'pull', 'beat', 'got', 'call', 'sit', 'creak', 'groan', 'top', 'thud', 'cross', 'word', 'coin', 'buy', 'house', 'fail', 'final'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { canyon: 'sfx/canyon.mp3', low: 'sfx/low.mp3', steep: 'sfx/steep.mp3', wind: 'sfx/wind.mp3' };
export type Tune = 'canyon' | 'low' | 'steep' | 'wind';
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, step: 0.18, land: 0.25, climb: 0.22, creak: 0.28, groan: 0.35, open: 0.35, pull: 0.3, beat: 0.45, word: 0.35, coin: 0.4, jump: 0.35 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 45) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.6) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: Tune = 'canyon'): void => ctx.audio.music(on ? name : null, { volume: 0.28, fade: 1 });
