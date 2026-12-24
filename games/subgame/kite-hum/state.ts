// What is kept between two visits: which lines fit, the lines as they were flown, paper, kites and tails, songs of one's own.

import type { Ctx } from '../../../engine/api/core';
import { KITES, SONGS, TAILS, type KiteId, type Own, type TailId } from './rules';

/** The best flight of a song: a line of 24 heights for each phrase and whether it fits. */
export interface Drawn { fits: boolean[]; lines: string[] }
export interface Saved { v: 1; stars: number[]; drawn: (Drawn | null)[]; paper: number; kites: KiteId[]; tails: TailId[]; kite: KiteId; tail: TailId | null; steps: boolean; own: Own[]; told: string[]; ended: boolean; said: number }
let state: Saved | null = null;
export function load(ctx: Ctx): Saved { return (state ??= { v: 1, stars: SONGS.map(() => 0), drawn: SONGS.map(() => null), paper: 0, kites: ['paper'], tails: [], kite: 'paper', tail: null, steps: false, own: [], told: [], ended: false, said: 0, ...ctx.save.get<Partial<Saved>>('sky', {}) }); }
export function save(ctx: Ctx): void { if (state) ctx.save.set('sky', state); }
export const total = (s: Saved): number => s.stars.reduce((a, b) => a + b, 0);
export const open = (s: Saved, i: number): boolean => total(s) >= SONGS[i].need || s.stars[i] > 0;
/** The song to fly next: the first open one without a star. */
export const current = (s: Saved): number => { const i = SONGS.findIndex((_, n) => open(s, n) && !s.stars[n]); if (i >= 0) return i; const j = s.stars.findIndex((v, n) => v < 3 && open(s, n)); return Math.max(0, j); };
export const cost = (id: KiteId | TailId): number => (KITES.find((k) => k.id === id) ?? TAILS.find((t) => t.id === id))!.cost;
export function make(ctx: Ctx, s: Saved, id: KiteId | TailId): boolean {
  if (s.paper < cost(id)) return false;
  s.paper -= cost(id); if (KITES.some((k) => k.id === id)) { s.kites.push(id as KiteId); s.kite = id as KiteId; } else { s.tails.push(id as TailId); s.tail = id as TailId; }
  save(ctx); return true;
}
export const pack = (h: number[]): string => Array.from({ length: 24 }, (_, i) => String.fromCharCode(48 + Math.round(Math.max(0.5, Math.min(8.5, h[Math.floor((i / 23) * (h.length - 1))] ?? 1)) * 8))).join('');
export const unpack = (s: string): number[] => [...s].map((c) => (c.charCodeAt(0) - 48) / 8);
/** True once for every word of advice. */
export function once(ctx: Ctx, s: Saved, key: string): boolean { if (s.told.includes(key)) return false; s.told.push(key); save(ctx); return true; }
