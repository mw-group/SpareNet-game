// Pull One Nail, what is kept: how well every picture hangs, and the rope on the spool.
import type { Ctx } from '../../../engine/api/core';
import { LEVELS, SPARE, type Level } from './levels';
import type { Task } from './rules';

export interface Progress {
  /** Best saving for each ordinary picture, 0 to 3; for a big job the lengths it took from the spool. */
  hung: Record<string, number>;
  /** Fewest lengths used. */
  used: Record<string, number>;
  rope: number;
  ended: boolean;
}
export const load = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { hung: {}, used: {}, rope: 0, ended: false });
export const store = (ctx: Ctx, p: Progress): void => ctx.save.set('progress', p);
export const isHung = (p: Progress, l: Level): boolean => p.hung[l.id] !== undefined;
export const count = (p: Progress): number => LEVELS.filter((l) => isHung(p, l)).length;
export const spool = (p: Progress): number => LEVELS.reduce((n, l) => n + (isHung(p, l) ? (l.own ? -1 : 1) * p.hung[l.id] : 0), 0);
/** Up to three pictures may be passed over. */
export const open = (p: Progress, i: number): boolean => isHung(p, LEVELS[i]) || LEVELS.slice(0, i).filter((l) => !isHung(p, l)).length < 3;
export const next = (p: Progress): number => { const i = LEVELS.findIndex((l) => !isHung(p, l)); return i < 0 ? LEVELS.length - 1 : i; };
/** A new kind of rope for every four pictures. */
export const ropes = (p: Progress): number => Math.min(5, 1 + Math.floor(count(p) / 4));
export const allowance = (p: Progress, l: Level): number => l.own ? spool(p) + (p.hung[l.id] ?? 0) : l.short + SPARE;
/** What the play scene is given: a picture of the wall, or a friend's wish. */
export interface Job { level?: number; friend?: { task: Task; length: number } }
