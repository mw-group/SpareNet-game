// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/leave-some-slimes.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'step', 'boing', 'pop', 'jar', 'dusk', 'gulp', 'howl', 'bump', 'born', 'come', 'over', 'dawn', 'full', 'coin', 'buy', 'page', 'seal', 'done', 'fail', 'word', 'final', 'c-flower', 'c-slime', 'c-bug', 'c-bee', 'c-rabbit', 'c-mole', 'c-wolf', 'c-fox', 'c-owl', 'c-bear', 'c-dragon'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { day: 'sfx/day.mp3', night: 'sfx/night.mp3', map: 'sfx/map.mp3', valley: 'sfx/valley.mp3' };
export type Tune = 'day' | 'night' | 'map' | 'valley';
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, step: 0.14, boing: 0.45, coin: 0.4, word: 0.35, page: 0.3, gulp: 0.4, born: 0.35, 'c-flower': 0.1, 'c-slime': 0.2, 'c-bug': 0.14, 'c-bee': 0.16, 'c-rabbit': 0.16, 'c-mole': 0.2, 'c-wolf': 0.24, 'c-fox': 0.22, 'c-owl': 0.24, 'c-bear': 0.3, 'c-dragon': 0.3 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 45) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.55) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: Tune = 'map'): void => ctx.audio.music(on ? name : null, { volume: 0.26, fade: 1 });
