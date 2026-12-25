// What is remembered between visits, and what follows from it.
import type { Ctx } from '../../../engine/api/core';
import { GUESTS, MENUS, Meeting, spring, type Dish, type Plan, type Taste, type Year } from './feast';

/** A meeting left in the middle. */
export interface Half { i: number; life: number; words: number; turn: number; double: boolean; shields: number; first: number; told: number }
export interface Kept { y: Year; begun: boolean; /** Dinners given so far this year, what the king brought to them, the table as it was left. */ dinners: number; gifts: Taste[]; plan: Plan | null; half: Half | null; /** He has eaten; the evening after is still to be seen. */ won: boolean; /** The guestbook: whose thing, whose friendship, in any year. */ things: boolean[]; friends: boolean[]; years: number; calm: boolean; tips: string[]; sound: boolean }
export const fresh = (): Kept => ({ y: spring(0), begun: false, dinners: 0, gifts: [], plan: null, half: null, won: false, things: GUESTS.map(() => false), friends: GUESTS.map(() => false), years: 0, calm: false, tips: [], sound: true });
export const load = (ctx: Ctx): Kept => ({ ...fresh(), ...ctx.save.get<Partial<Kept>>('dinner', {}) });
export const store = (ctx: Ctx, k: Kept): void => ctx.save.set('dinner', k);
export const pages = (k: Kept): number => k.things.filter(Boolean).length + k.friends.filter(Boolean).length;
/** The dishes he has asked for so far: none, three, all seven. */
export const menuOf = (y: Year): Dish[] => MENUS[y.year % 3].slice(0, y.day <= 7 ? 0 : y.day <= 14 ? 3 : 7);
export const note = (m: Meeting, told: number): Half => ({ i: m.i, life: m.life, words: m.words, turn: m.turn, double: m.double, shields: m.shields, first: m.first, told });
export const again = (y: Year, h: Half): Meeting => { const m = new Meeting(y, h.i); m.life = h.life; m.words = h.words; m.turn = h.turn; m.double = h.double; m.shields = h.shields; m.first = h.first; return m; };
