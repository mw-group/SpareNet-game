// What is kept: who has been beaten, money, what has been learned, weak spots seen, the 48 shots, balls and chalk.

import type { Ctx } from '../../../engine/api/core';

export interface Saved { v: 1; at: number; money: number; learned: boolean[]; fears: boolean[]; wins: number[]; grid: boolean[]; first: number; tried: number[]; hit: number[]; ball: number; balls: boolean[]; chalk: number; chalks: boolean[]; side: number; told: string[]; box: boolean }
let state: Saved | null = null;
/** `at` neighbours beaten so far; `first` who calls first next time; `side` where the ball lies for the thumb, -1, 0, 1. */
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, at: 0, money: 0, learned: [true, true, false, false, false, false], fears: Array(16).fill(false) as boolean[], wins: Array(16).fill(0) as number[], grid: Array(48).fill(false) as boolean[], first: 1, tried: [0, 0, 0, 0, 0, 0], hit: [0, 0, 0, 0, 0, 0], ball: 0, balls: [true, false, false, false, false], chalk: 0, chalks: [true, false, false], side: 0, told: [], box: false, ...ctx.save.get<Partial<Saved>>('lane', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('lane', state); }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
export const BALL = [0, 80, 120, 160, 220], CHALK = [0, 60, 100];
