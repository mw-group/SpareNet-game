// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/tall-enough.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'climb', 'apart', 'step', 'patter', 'sill', 'creak', 'button', 'fall', 'risen', 'measured', 'reach', 'ticket', 'ahem', 'look', 'away', 'doubt', 'mutter', 'whoosh', 'blocked', 'coin', 'buy', 'page', 'pocket', 'seal', 'done', 'fail', 'nine', 'final'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { park: 'sfx/park.mp3', walk: 'sfx/walk.mp3', rush: 'sfx/rush.mp3', wheel: 'sfx/wheel.mp3' };
export type Tune = 'park' | 'walk' | 'rush' | 'wheel';
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, step: 0.16, patter: 0.12, creak: 0.3, away: 0.25, look: 0.4, ahem: 0.7, mutter: 0.4, whoosh: 0.3, coin: 0.4, blocked: 0.3 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 45) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.6) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: Tune = 'park'): void => ctx.audio.music(on ? name : null, { volume: 0.28, fade: 1 });
