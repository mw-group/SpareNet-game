// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/sign-town.json.
import type { Ctx } from '../../../engine/api/core';

const names = ['tap', 'move', 'no', 'pick', 'plant', 'turnsign', 'pull', 'nod', 'step1', 'step2', 'step3', 'take', 'give', 'lamp', 'morning', 'evening', 'good', 'coins', 'shrug', 'honk', 'bell', 'excuse', 'halt', 'end'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export const MUSIC: Record<string, string> = { parade: 'sfx/parade.mp3', crickets: 'sfx/crickets.mp3' };
const LOUD: Record<string, number> = { tap: 0.45, move: 0.2, nod: 0.4, step1: 0.16, step2: 0.16, step3: 0.16, take: 0.4, give: 0.5, excuse: 0.25 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 60) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.65) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name = 'parade'): void => ctx.audio.music(on ? name : null, { volume: name === 'parade' ? 0.26 : 0.4, fade: 1 });
