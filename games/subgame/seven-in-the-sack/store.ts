// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { SHELF, startBag, topHp, type Mine } from './bag';

/** A walk that is under way; it is kept after every fight, so that one can leave at any time. `offer` waits while a move is still to be chosen. */
export interface Run { road: number; list: number[]; at: number; hp: number; bag: Mine[]; offer: Mine[] | null; coins: number }
export interface Kept { coins: number; bowls: number; swaps: number; /** Which of the bought exchanges are switched on. */ worn: number[]; shelf: number; /** Roads walked to the end. */ roads: number; walks: number; stamps: Mine[]; wall: Mine[][]; wild: number[]; cloth: number; run: Run | null; seen: string[]; ended: boolean; sound: boolean }
export const fresh = (): Kept => ({ coins: 0, bowls: 0, swaps: 0, worn: [], shelf: 0, roads: 0, walks: 0, stamps: [], wall: [], wild: [], cloth: 0, run: null, seen: [], ended: false, sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('sack', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('sack', k);
export const top = (k: Kept): number => topHp(k.bowls);
export const seven = (k: Kept): Mine[] => startBag(k.worn);
export const onShelf = (k: Kept): number[] => SHELF.map((_, i) => i).slice(0, k.shelf);
/** Stamps needed for each cloth of the sack. */
export const CLOTH_AT = [0, 2, 5, 8, 11, 14];
