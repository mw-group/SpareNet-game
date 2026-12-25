// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/knives-on-credit.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'throw', 'stick', 'flip', 'dodge', 'bead', 'bill', 'home', 'late', 'pick', 'ouch', 'wind', 'spit', 'splash', 'seg', 'rub', 'ring', 'forgive', 'tear', 'tea', 'gate', 'coin', 'stamp', 'page', 'done', 'fail', 'end'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { road: 'sfx/road.mp3', last: 'sfx/last.mp3', stall: 'sfx/stall.mp3' };
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, throw: 0.35, stick: 0.4, flip: 0.4, dodge: 0.35, bead: 0.22, home: 0.3, wind: 0.3, spit: 0.35, coin: 0.4 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 45) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.6) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: 'road' | 'last' | 'stall' = 'stall'): void => ctx.audio.music(on ? name : null, { volume: 0.28, fade: 1 });
