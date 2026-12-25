// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/unfired.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'swing', 'soft', 'firm', 'crisp', 'sweet', 'weak', 'block', 'ouch', 'chip', 'shape', 'roll', 'wind', 'spit', 'splash', 'ember', 'fall', 'crack', 'squeeze', 'press', 'pot', 'got', 'print', 'drink', 'fizz', 'mill', 'toss', 'catch', 'swap', 'gate', 'step-wet', 'step-dry', 'kiln', 'ring', 'coin', 'page', 'done', 'fail', 'end'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { yard: 'sfx/yard.mp3', big: 'sfx/big.mp3', hearth: 'sfx/hearth.mp3' };
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, swing: 0.25, soft: 0.5, firm: 0.5, roll: 0.35, wind: 0.25, spit: 0.3, 'step-wet': 0.12, 'step-dry': 0.1, swap: 0.3, catch: 0.35, drink: 0.3 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 45) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.6) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: 'yard' | 'big' | 'hearth' = 'hearth'): void => ctx.audio.music(on ? name : null, { volume: 0.28, fade: 1 });
