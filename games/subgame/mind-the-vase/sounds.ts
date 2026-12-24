// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/mind-the-vase.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'grab', 'heave', 'whoosh', 'put', 'hit-cushion', 'hit-books', 'hit-pot', 'hit-board', 'hit-chair', 'hit-rug', 'hit-lamp', 'hit-tank', 'hit-chest', 'hit-vase', 'break-wood', 'break-glass', 'break-vase', 'break-soft', 'red', 'come', 'steal', 'lost', 'run', 'hmm', 'card', 'coins', 'stamp', 'clear', 'done', 'fail', 'end'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { work: 'sfx/work.mp3', street: 'sfx/street.mp3' };
const LOUD: Record<string, number> = { tap: 0.45, move: 0.2, grab: 0.4, heave: 0.45, whoosh: 0.3, put: 0.4, come: 0.3, run: 0.35, red: 0.4 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 50) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.65) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: 'work' | 'street' = 'street'): void => ctx.audio.music(on ? name : null, { volume: name === 'work' ? 0.24 : 0.3, fade: 1 });
