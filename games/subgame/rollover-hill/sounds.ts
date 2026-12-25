// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/rollover-hill.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'send', 'place', 'pick', 'chop', 'knock', 'built', 'tied', 'people', 'task', 'mark', 'sneeze', 'stone', 'deer', 'dusk', 'dawn', 'eat', 'hungry', 'birds', 'roll', 'slide', 'coal', 'breath', 'page', 'up', 'hum', 'tickle', 'ear', 'final'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { day: 'sfx/day.mp3', night: 'sfx/night.mp3', sea: 'sfx/sea.mp3' };
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, send: 0.4, pick: 0.22, chop: 0.22, knock: 0.22, tied: 0.35, breath: 0.22, dusk: 0.35, dawn: 0.35, birds: 0.4, eat: 0.4, tickle: 0.4 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 70) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.6) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name = 'day'): void => ctx.audio.music(on ? name : null, { volume: 0.28, fade: 1.5 });
