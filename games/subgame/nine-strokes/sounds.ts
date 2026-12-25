// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/nine-strokes.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'page', 'word', 'cut', 'water', 'leaf', 'bridge', 'snow', 'lamp', 'umbrella', 'shout', 'sheath', 'step', 'hit', 'clang', 'guard', 'hurt', 'warn', 'fall', 'ring', 'hoof', 'arrow', 'stamp', 'call0', 'call1', 'call2', 'call3', 'call4', 'call5', 'call6', 'call7', 'call8', 'breath', 'give', 'won', 'lost', 'iron', 'train', 'tea', 'boat', 'pull', 'good', 'miss', 'bird', 'drip', 'done', 'picture'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export type Tune = 'tea' | 'road' | 'duel' | 'end';
export const MUSIC: Record<string, string> = { tea: 'sfx/m-tea.mp3', road: 'sfx/m-road.mp3', duel: 'sfx/m-duel.mp3', end: 'sfx/m-end.mp3' };
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, page: 0.3, word: 0.3, step: 0.3, cut: 0.42, warn: 0.24, breath: 0.22, hit: 0.4 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 60) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.5) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: Tune | null = 'tea'): void => ctx.audio.music(on ? name : null, { volume: 0.26, fade: 1 });
