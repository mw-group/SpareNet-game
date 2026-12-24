// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/one-nail-village.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'pick', 'hang1', 'hang2', 'hang3', 'back', 'charm', 'step', 'hello', 'creak', 'time0', 'time1', 'time2', 'time3', 'net', 'cups', 'calm', 'bell', 'good', 'coins', 'nail', 'lit'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { sway: 'sfx/sway.mp3' };
const LOUD: Record<string, number> = { tap: 0.45, move: 0.22, pick: 0.5, step: 0.35, creak: 0.3, calm: 0.4 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 70) return; last[name] = t; ctx.audio.play(name, { volume: LOUD[name] ?? 0.65, rate: name === 'creak' ? 0.85 + ctx.random.next() * 0.3 : 1 }); };
export const tune = (ctx: Ctx, on: boolean): void => ctx.audio.music(on ? 'sway' : null, { volume: 0.3, fade: 1 });
