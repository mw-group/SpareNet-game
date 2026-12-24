// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/whose-face.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'buy', 'hit', 'ouch', 'mask', 'lost', 'cone', 'off', 'on-ox', 'on-crow', 'on-ape', 'on-otter', 'got', 'miss', 'stuck', 'come', 'act-ox', 'act-crow', 'act-ape', 'act-otter', 'swing', 'throw', 'open', 'gate', 'down', 'steal', 'crash', 'flood', 'crowd', 'home', 'fan'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { low: 'sfx/low.mp3', high: 'sfx/high.mp3' };
const LOUD: Record<string, number> = { tap: 0.45, move: 0.25, hit: 0.4, swing: 0.35, throw: 0.3, cone: 0.4, mask: 0.55 };
const last: Record<string, number> = {};
/** The same sound at most every 60 milliseconds: many blows at once are one blow to the ear. */
export const hear = (ctx: Ctx, name: string): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 60) return; last[name] = t; ctx.audio.play(name, { volume: LOUD[name] ?? 0.65, rate: ['hit', 'mask', 'throw'].includes(name) ? 0.92 + ctx.random.next() * 0.16 : 1 }); };
