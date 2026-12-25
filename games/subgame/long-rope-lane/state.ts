// What is saved: lanes won, stickers, tricks and the pocket, clothes, the notebook, the wall. And the match that is just being handed from one scene to the next.

import type { Ctx } from '../../../engine/api/core';
import type { Match } from './rules';

export interface Saved { v: 1; wins: number[]; stickers: number; tricks: string[]; pocket: string[]; owned: string[]; worn: { top: string; shoe: string; cap: string }; fears: string[]; coins: Record<string, number>; best: number; told: string[]; last: boolean; games: number; ended: boolean }
const fresh = (): Saved => ({ v: 1, wins: Array(12).fill(0) as number[], stickers: 0, tricks: [], pocket: [], owned: [], worn: { top: '', shoe: '', cap: '' }, fears: [], coins: {}, best: 0, told: [], last: true, games: 0, ended: false });
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { ...fresh(), ...ctx.save.get<Partial<Saved>>('lane', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('lane', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }

/** What the rope scene is asked to play, and what comes out of it. */
export interface Ask { mode: 'lane' | 'two'; lane: number; cpu?: number }
export interface Outcome extends Ask { match: Match; bars: number }
export const hand: { out: Outcome | null } = { out: null };
