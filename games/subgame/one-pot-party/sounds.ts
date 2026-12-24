// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/one-pot-party.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'scoop0', 'scoop1', 'scoop2', 'scrape', 'drink0', 'drink1', 'drink2', 'slash', 'blaze', 'clank', 'bump', 'splash', 'water', 'stir', 'down', 'food', 'coins', 'mend', 'win', 'lose', 'table', 'end'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { road: 'sfx/road.mp3' };
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2 }, last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 50) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.65) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean): void => ctx.audio.music(on ? 'road' : null, { volume: 0.26, fade: 1 });
