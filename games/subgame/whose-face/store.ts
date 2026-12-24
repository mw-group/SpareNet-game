// What is remembered between visits.
import type { Ctx } from '../../../engine/api/core';
import type { Skills } from './sim';

export interface Kept {
  cones: number; skills: Skills; /** Stretches walked, and the one last looked at. */ done: number; at: number;
  /** How many of the eight from each stretch sit at the table; where nobody was left behind. */ crowd: number[]; badge: boolean[]; elders: string[];
  mode: 'plain' | 'rev' | 'one'; rev: number; one: number[]; tips: string[]; sound: boolean;
}
export const fresh = (): Kept => ({ cones: 0, skills: { carve: 0, lacquer: 0, legs: 0 }, done: 0, at: 0, crowd: new Array(12).fill(0), badge: new Array(12).fill(false), elders: [], mode: 'plain', rev: 0, one: new Array(12).fill(0), tips: [], sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('hill', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('hill', k);
export const crowdOf = (k: Kept): number => k.crowd.reduce((a, b) => a + b, 0);
