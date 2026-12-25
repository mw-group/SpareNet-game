// What is remembered between visits: the planet as it is, who lives in which half, what was read, how the riddles went.
import type { Ctx } from '../../../engine/api/core';
import { NOTES, RIDDLES, type Side, type World } from './planet';

export interface Kept {
  /** Null until the first short day is over. */ w: World | null; side: Side; /** Alone with the statue, or two at one device by turns. */ mode: 'solo' | 'turns';
  /** Steps each of the two took in the last turn he played himself: the friend who was here before does no more than that. */ pace: [number, number];
  /** In turns: the device has been handed over but nobody has said "I am here". */ wait: boolean; letters: boolean[]; /** Seconds for each riddle, 0 while unsolved. */ riddles: number[]; ended: boolean; /** The line stands still for good, until somebody changes his mind. */ stop: boolean; poured: number; tips: string[]; sound: boolean; turns: number; talks: Record<string, number>;
}
export const fresh = (): Kept => ({ w: null, side: 0, mode: 'solo', pace: [20, 20], wait: false, letters: Array<boolean>(NOTES).fill(false), riddles: Array<number>(RIDDLES.length).fill(0), ended: false, stop: false, poured: -1, tips: [], sound: true, turns: 0, talks: {} });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('planet', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('planet', k);
