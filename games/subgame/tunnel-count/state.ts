// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import { START_OIL, type Item } from './rules';

export interface Kept {
  best: number[]; /** Stretches ridden with eyes shut. */ shut: boolean[]; coins: number; oil: number; items: Item[]; worn: Item[]; decor: number[];
  /** Taps so far, all together, and rides. */ beats: number; rides: number; /** How uneven each ride was, in tenths of a percent of a beat. */ curve: number[];
  /** Times stopped in a row: stretch, tunnel, how often. */ stuck: [number, number, number];
  /** Milliseconds everything is heard or touched too late on this device. */ shift: number; last: number; week: [number, number]; ended: boolean; line: number; /** Things said once. */ told: string[];
}
const NEW: Kept = { best: Array(30).fill(0) as number[], shut: Array(30).fill(false) as boolean[], coins: 0, oil: START_OIL, items: [], worn: [], decor: [], beats: 0, rides: 0, curve: [], stuck: [-1, -1, 0], shift: 0, last: 0, week: [0, 0], ended: false, line: 0, told: [] };
export function load(ctx: Ctx): Kept { return JSON.parse(JSON.stringify({ ...NEW, ...ctx.save.get<Partial<Kept>>('train', {}) })) as Kept; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('train', k);
export const total = (k: Kept): number => k.best.reduce((a, b) => a + b, 0);
export const passed = (k: Kept): number => k.best.filter((b) => b > 0).length;
