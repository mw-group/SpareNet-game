// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import { LASTS, P, PLOTS, SEEDS, settle, START, THINGS, type State } from './rules';

export interface Kept {
  s: State; got: number[]; /** Places that were seen. */ been: number[]; /** Ways walked, as way * 4 + size; walked again they go quickly. */ walked: number[]; /** Ways that did not work, the same. */ tried: number[];
  shown: string[]; /** The way one is on, and the ones after it. */ trip: number[]; /** Longest wait since something was found, for the hint. */ still: number;
  /** 0 the first walk, 1 without the leaf umbrella, 2 without the cat. */ mode: number; cats: number; ends: boolean[]; ended: boolean; /** What the porch says after the cat. */ cat: boolean; letter: boolean;
}
const fresh = (): Kept => ({ s: { ...START }, got: [], been: [P.porch], walked: [], tried: [], shown: [], trip: [], still: 0, mode: 0, cats: 0, ends: [false, false, false], ended: false, cat: false, letter: false });
export const started = (ctx: Ctx): boolean => !!ctx.save.get<Partial<Kept> | null>('all', null);
export const kept = (ctx: Ctx): Kept => ({ ...fresh(), ...(ctx.save.get<Partial<Kept> | null>('all', null) ?? {}) });
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('all', k);
const bits = (n: number): number => n.toString(2).replace(/0/g, '').length;
/** One seed for each thing found; three make a flower. When one walks without the cat, all flowers stand already. */
export const seeds = (k: Kept): number => (k.mode === 2 ? 0 : k.got.length - SEEDS * bits(k.s.plots));
export function plant(k: Kept): boolean { const i = PLOTS.indexOf(k.s.at); if (i < 0 || k.s.plots & (1 << i) || seeds(k) < SEEDS) return false; k.s = settle({ ...k.s, plots: k.s.plots | (1 << i) }); return true; }
export const thingAt = (at: number): number[] => THINGS.map((_t, i) => i).filter((i) => THINGS[i].at === at);
/** A second walk by one's own rule: things and changes begin again, what one knows of the garden stays. */
export function anew(k: Kept, mode: number): void { k.s = { ...START, plots: mode === 2 ? 255 : 0 }; k.got = []; k.trip = []; k.mode = mode; k.cats = 0; k.cat = false; k.ended = false; k.still = 0; }
export const rest = (k: Kept): number => LASTS[k.s.size] - k.s.cold;
