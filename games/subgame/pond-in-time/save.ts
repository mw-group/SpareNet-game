// What stays from one evening to the next.
import type { Ctx } from '../../../engine/api/core';
import { BORN, cellAt } from './rules';
import { load, store } from './ui';

export interface Song { seats: [voice: number, cell: number][]; warm: number; name: string }
export interface Save { begun: boolean; night: number; nights: number; flies: number; owned: number[]; periods: number[]; seats: [voice: number, cell: number][]; feed: number; reed: number; warm: number; raised: number; fails: number; gifts: number; seen: string[]; last: number; volume: number; songs: (Song | null)[]; solved: boolean[]; ended: boolean }
export const FRESH: Save = { begun: false, night: 0, nights: 0, flies: 30, owned: [0, 1], periods: [...BORN], seats: [[0, cellAt(-1, 0)], [1, cellAt(1, 0)]], feed: 0, reed: 0, warm: 1, raised: 0, fails: 0, gifts: 0, seen: [], last: 0, volume: 0, songs: Array.from({ length: 12 }, () => null), solved: Array.from({ length: 20 }, () => false), ended: false };
export const open = (ctx: Ctx): Save => load(ctx, FRESH);
export const store_ = (ctx: Ctx, k: Save): void => { k.seen = [...new Set(k.seen)]; store(ctx, k); };
