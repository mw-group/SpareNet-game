// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/day-side-night-side.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'page', 'take', 'put', 'drop', 'step', 'part', 'miss', 'melt', 'rot', 'turn', 'made', 'nap', 'carried', 'letter', 'change', 'knock', 'cup', 'read', 'chalk', 'buy', 'dusk', 'dawn', 'chime', 'bell', 'crab', 'bee', 'moth', 'statue', 'keeper', 'grow', 'still', 'solved', 'flower', 'pour', 'meet', 'walk'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
/** Day and night are the two halves of one tune: alone each is whole, near the line they sound together. */
export type Tune = 'day' | 'night' | 'line' | 'home';
export const MUSIC: Record<string, string> = { day: 'sfx/m-day.mp3', night: 'sfx/m-night.mp3', line: 'sfx/m-line.mp3', home: 'sfx/m-home.mp3' };
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, page: 0.3, step: 0.45, walk: 0.14, drop: 0.35, take: 0.4, chime: 0.3, change: 0.3, knock: 0.45 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 60) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.5) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: Tune | null = 'home', fade = 1): void => ctx.audio.music(on ? name : null, { volume: 0.26, fade });
