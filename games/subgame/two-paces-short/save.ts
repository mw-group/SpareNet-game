// What stays: houses done, wages, tools, the box, and the house one is in.
import type { Ctx } from '../../../engine/api/core';
import { BARE, type Boards, type Heard, type Kit, type Plan } from './rules';
import { load, store } from './ui';

export interface Day { /** What was written, by room. */ nums: Record<number, number>; /** Knocks: 1 hollow, 0 solid. */ knocks: Record<number, 0 | 1>; slept: number; heard: Heard['side'][]; lost: boolean }
export interface Stay {
  kind: 'house' | 'week' | 'own'; n: number; plan: Plan; at: number[]; sp: number[]; boards: Boards; left: number; candles: number; light: number; room: number; day: number; noisy: boolean; log: Day[]; marks: number[]; tries: number; /** Nights of earlier tries. */ before: number; morning: boolean; kit: Kit; /** Rooms where someone was closed in already. */ quiet: number;
}
export interface Save { begun: boolean; done: number; money: number; kit: Kit; home: boolean[]; best: (number | null)[]; stay: Stay | null; weeks: Record<string, number>; own: { rows: number[][]; take: 1 | 2; move: number; at: number[] }; ended: boolean; nights: number; dots: boolean; marks: boolean; told: string[] }
export const FRESH: Save = { begun: false, done: 0, money: 0, kit: BARE, home: Array(6).fill(false) as boolean[], best: Array(12).fill(null) as null[], stay: null, weeks: {}, own: { rows: [[5, 6, 4], [6, 5, 4]], take: 2, move: 1, at: [] }, ended: false, nights: 0, dots: false, marks: true, told: [] };
export const open = (ctx: Ctx): Save => load(ctx, FRESH);
export const keep = (ctx: Ctx, k: Save): void => store(ctx, k);
