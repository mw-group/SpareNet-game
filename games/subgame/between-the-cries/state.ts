// What is kept between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Gear } from './rules';

export interface Kept extends Gear { /** Days sold out so far, in order. */ day: number; coins: number; known: number[]; basket: number[]; gifts: number; tries: number; ended: boolean; week: [number, number]; own: [number, number][] }
const NEW: Kept = { day: 0, coins: 0, known: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], basket: [], gifts: 0, tries: 0, box: 0, tea: 0, mind: 0, cheek: 0, ended: false, week: [0, 0], own: [[5, 0], [0, 3], [2, 6]] };
export function load(ctx: Ctx): Kept { return JSON.parse(JSON.stringify({ ...NEW, ...ctx.save.get<Partial<Kept>>('stall', {}) })) as Kept; }
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('stall', k);
export const gearOf = (k: Kept): Gear => ({ box: k.box, tea: k.tea, mind: k.mind, cheek: k.cheek });
