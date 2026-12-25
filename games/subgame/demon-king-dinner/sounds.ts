// The sounds are made by sound/make.py; what each one is for stands in art-tool/sound/briefs/demon-king-dinner.json.
import type { Ctx } from '../../../engine/api/core';
import { GUESTS } from './feast';

const names = ['tap', 'move', 'no', 'page', 'letter', 'hit', 'first', 'pan', 'word', 'pause', 'hurt', 'save', 'thing', 'friend', 'lost', 'night', 'dawn', 'pin', 'sit', 'put', 'serve', 'eat', 'brow', 'knock', 'notyet', 'won', 'badge', 'y-goose', 'y-tanuki', 'y-grinder', 'y-well', 'y-melon', 'y-clay', 'y-mill', 'y-dog', 'y-bear', 'y-snake', 'y-woodman', 'y-knight', 'y-troupe', 'y-cloud', 'y-peddler', 'y-river', 'y-porter', 'y-cook', 'y-tailor', 'y-hounds', 'y-harper', 'y-chair', 'y-shade', 'y-sister'];
export const SOUNDS: Record<string, string> = Object.fromEntries(names.map((n) => [n, `sfx/${n}.wav`]));
export type Tune = 'home' | 'road' | 'dinner' | 'end';
export const MUSIC: Record<string, string> = { home: 'sfx/home.mp3', road: 'sfx/road.mp3', dinner: 'sfx/dinner.mp3', end: 'sfx/end.mp3' };
const LOUD: Record<string, number> = { tap: 0.4, move: 0.2, page: 0.3, word: 0.34, pause: 0.35, put: 0.4 };
const last: Record<string, number> = {};
export const hear = (ctx: Ctx, name: string, volume = 1, rate = 1): void => { const t = Date.now(); if (t - (last[name] ?? 0) < 45) return; last[name] = t; ctx.audio.play(name, { volume: (LOUD[name] ?? 0.5) * volume, rate }); };
export const tune = (ctx: Ctx, on: boolean, name: Tune = 'home'): void => ctx.audio.music(on ? name : null, { volume: 0.26, fade: 1 });
/** Whoever stays in the yard makes his small noise now and then; many together are the music of the house. */
export class Yard { private wait = 1.2; private at = 0; constructor(private ctx: Ctx, private who: readonly number[], private loud = 0.32) {} update(dt: number): number { if (!this.who.length || (this.wait -= dt) > 0) return -1; this.wait = 0.45 + 3.4 / this.who.length + this.ctx.random.next() * 0.5; this.at = (this.at + 1 + Math.floor(this.ctx.random.next() * 2)) % this.who.length; const i = this.who[this.at]; hear(this.ctx, 'y-' + GUESTS[i].id, this.loud, 0.96 + this.ctx.random.next() * 0.08); return i; } }
