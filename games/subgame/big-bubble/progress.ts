// Big Bubble, Little Bubble, what is saved.
import type { Ctx } from '../../../engine/api/core';
import { PLACES, PRICE, reward } from './rules';

export interface Progress {
  /** 1 done, 2 nobody drifted off. */
  done: Record<string, number>;
  pearls: number; things: number;
  /** Tries in a row that were not enough. */
  lost: Record<string, number>;
  /** How many of a kind were lifted without one of them drifting off, and who has a photograph. */
  row: number[]; photo: number[];
  night: number; day: number; today: number; ended: boolean;
}
export const load = (ctx: Ctx): Progress => { const p = ctx.save.get<Partial<Progress>>('progress', {}); return { done: p.done ?? {}, pearls: p.pearls ?? 0, things: p.things ?? 0, lost: p.lost ?? {}, row: p.row ?? Array.from({ length: 9 }, () => 0), photo: p.photo ?? [], night: p.night ?? 0, day: p.day ?? 0, today: p.today ?? 0, ended: p.ended ?? false }; };
export const store = (ctx: Ctx, p: Progress): void => { ctx.save.set('progress', p); };
export const open = (p: Progress, n: number): boolean => n === 0 || !!p.done[n - 1];
export const next = (p: Progress): number => { for (let n = 0; n < PLACES.length; n++) if (!p.done[n]) return n; return -1; };
export const wares = (p: Progress): [number, number][] => PRICE.filter(([t]) => !(p.things & t));
export const canBuy = (p: Progress): boolean => wares(p).some(([, c]) => c <= p.pearls);
/** Pearls for a try: all of them, four tenths when too many drifted off. */
export const pay = (n: number, passed: boolean): number => passed ? reward(n) : Math.round(reward(n) * 0.4);
export const today = (): number => Math.floor(Date.now() / 86400000);
export const PHOTO = 10;
