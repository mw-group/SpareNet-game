// What stays: nights done, coins, what is on the boat, one's own night.
import type { Ctx } from '../../../engine/api/core';
import { BARE, type Kit, type Own } from './rules';
import { load, store } from './ui';

export interface Save { begun: boolean; done: number; coins: number; kit: Kit; paint: number; paints: number[]; best: (number | null)[]; ribbons: number[]; ended: boolean; nights: number; own: Own; ownBest: { x: number; y: number; r: number } | null; friend: { x: number; y: number; r: number } | null; /** Seconds this device is late. */ lag: number; rings: boolean; words: boolean }
export const FRESH: Save = { begun: false, done: 0, coins: 0, kit: BARE, paint: -1, paints: [], best: Array(24).fill(null) as null[], ribbons: [], ended: false, nights: 0, own: { bpm: 100, banks: [{ x: 320, y: 0, on: [1, 3, 4] }, { x: 840, y: 500, on: [2, 4, 5] }] }, ownBest: null, friend: null, lag: 0, rings: true, words: true };
export const open = (ctx: Ctx): Save => load(ctx, FRESH);
export const keep = (ctx: Ctx, k: Save): void => store(ctx, k);
