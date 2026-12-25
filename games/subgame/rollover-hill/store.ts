// What is remembered between visits.
import type { Ctx } from '../../../engine/api/core';
import type { State } from './hill';

export interface Kept { /** The village on the hill, and the one by the sea. */ hill: State | null; shore: State | null; speed: number; sound: boolean; tips: string[]; /** How often he has sat up. */ finals: number }
export const fresh = (): Kept => ({ hill: null, shore: null, speed: 0, sound: true, tips: [], finals: 0 });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('village', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('village', k);
