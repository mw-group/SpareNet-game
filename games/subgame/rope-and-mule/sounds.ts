// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/rope-and-mule.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'step', 'hoof', 'taut', 'slack', 'trip', 'turn', 'swing', 'sling', 'hang', 'sweep', 'jerk', 'kick', 'post', 'yield', 'fall', 'ouch', 'down', 'up', 'pull', 'miss', 'loop', 'dig', 'stay', 'come', 'balk', 'wind', 'slam', 'hop', 'rumble', 'snow', 'gust', 'lamp', 'tug', 'open', 'bridge', 'leap', 'slip', 'end', 'untied', 'coin', 'bell', 'page', 'done', 'fail', 'final'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { path: 'sfx/path.mp3', big: 'sfx/big.mp3', hut: 'sfx/hut.mp3' };
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, step: 0.1, hoof: 0.1, taut: 0.3, slack: 0.15, sweep: 0.4, turn: 0.45, wind: 0.22, miss: 0.25, stay: 0.4, come: 0.4, dig: 0.25, gust: 0.4, rumble: 0.45, coin: 0.35 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 45) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.6) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: 'path' | 'big' | 'hut' = 'hut'): void => ctx.audio.music(on ? name : null, { volume: 0.28, fade: 1 });
