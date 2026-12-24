// The twelve days, what the neighbours bring, and what a grateful street does for you.
import type { Fixed, Kind, Kit, Name, Special } from './yard';

export interface Day { cats: { name: Name; x: number }[]; len: number; every: number; need: number; /** Seconds for the paw "all in shade at once", and how many things for the paw "few things". */ calm: number; few: number; bag: Partial<Record<Kind, number>>; first?: Kind[]; hands: number; special: Special }
const S = (x: number): { name: Name; x: number } => ({ name: 'sesame', x }), P = (x: number): { name: Name; x: number } => ({ name: 'persimmon', x }), T = (x: number): { name: Name; x: number } => ({ name: 'tofu', x });
const MIX: Partial<Record<Kind, number>> = { stool: 2, crate: 3, tub: 2, plank: 2, broom: 1, mat: 2 };
const SHEET: Fixed = { kind: 'sheet', x: -4.4, y: 1.3, w: 1.7, h: 1.5 }, PARASOL: Fixed = { kind: 'parasol', x: 4.3, y: 2.3, w: 2.4, h: 0.7 };
export const DAYS: Day[] = [
  { cats: [P(0)], len: 50, every: 6, need: 32, calm: 25, few: 6, bag: { stool: 3, crate: 3, tub: 1, mat: 2 }, first: ['stool', 'crate', 'plank'], hands: 1, special: {} },
  { cats: [T(0.6)], len: 56, every: 6, need: 42, calm: 35, few: 7, bag: MIX, first: ['crate', 'plank'], hands: 1, special: { fixed: [SHEET] } },
  { cats: [S(1)], len: 62, every: 6, need: 48, calm: 30, few: 7, bag: MIX, first: ['crate', 'crate', 'crate'], hands: 2, special: {} },
  { cats: [S(-1.6), T(1.6)], len: 55, every: 5, need: 76, calm: 25, few: 9, bag: MIX, first: ['crate', 'plank'], hands: 2, special: {} },
  { cats: [P(-2), T(2)], len: 60, every: 5, need: 82, calm: 20, few: 10, bag: { ...MIX, plank: 4 }, first: ['crate', 'plank'], hands: 2, special: {} },
  { cats: [S(-1.8), P(1.8)], len: 66, every: 5, need: 98, calm: 28, few: 11, bag: MIX, first: ['crate', 'plank'], hands: 2, special: { walkers: [22, 44] } },
  { cats: [S(-2.2), T(1.2)], len: 72, every: 5, need: 112, calm: 28, few: 11, bag: MIX, first: ['crate', 'plank'], hands: 3, special: { fixed: [PARASOL] } },
  { cats: [S(-3), P(0), T(3)], len: 60, every: 4, need: 130, calm: 15, few: 13, bag: MIX, first: ['crate', 'plank'], hands: 3, special: {} },
  { cats: [T(-3.2), S(0), P(3.2)], len: 66, every: 4, need: 146, calm: 18, few: 15, bag: MIX, first: ['crate', 'plank'], hands: 3, special: { gusts: [15, 30, 45] } },
  { cats: [P(-3), T(0), S(3)], len: 72, every: 4, need: 168, calm: 28, few: 16, bag: MIX, first: ['crate', 'plank'], hands: 3, special: { cloud: [[30, 36]] } },
  { cats: [S(-3.3), P(-0.5), T(3.3)], len: 78, every: 4, need: 188, calm: 28, few: 18, bag: MIX, first: ['crate', 'plank'], hands: 3, special: { turn: { cat: 1, at: 39, by: 1 } } },
  { cats: [S(-3.6), P(-0.4), T(3.4)], len: 84, every: 4, need: 212, calm: 40, few: 20, bag: MIX, first: ['crate', 'plank'], hands: 3, special: { fixed: [{ ...SHEET, x: -5.6 }], gusts: [20], walkers: [30], cloud: [[60, 66]], turn: { cat: 1, at: 42, by: 0.8 } } },
];
/** Fish that each kindness costs, level by level. */
export const PRICES = { borrow: [1, 2, 2, 3, 3], quick: [2, 3, 3, 4], rope: [1, 2, 3] };
export type Gift = keyof typeof PRICES;
export type Gifts = Record<Gift, number>;
export const kitOf = (day: number, g: Gifts): Kit & { every: number } => ({ borrow: (day < 3 ? 40 : 32) + 4 * g.borrow, rope: g.rope, every: 1 - 0.05 * g.quick });

/** The order in which things come: a bag that is emptied before it is filled again, so nothing stays away for long. */
export class Bringer {
  private bag: Kind[] = [];
  private first: Kind[];
  private day: Pick<Day, 'bag' | 'first'>;
  private rnd: () => number;
  constructor(day: Pick<Day, 'bag' | 'first'>, rnd: () => number = Math.random) { this.day = day; this.rnd = rnd; this.first = [...(day.first ?? [])]; if (this.first.length === 2 && rnd() < 0.35) this.first.unshift('stool'); }
  next(): Kind {
    const f = this.first.shift(); if (f) return f;
    if (!this.bag.length) for (const [k, n] of Object.entries(this.day.bag) as [Kind, number][]) for (let i = 0; i < n; i++) this.bag.push(k);
    return this.bag.splice(Math.floor(this.rnd() * this.bag.length), 1)[0];
  }
}
/** The nap without end: one sun after another, and things go back sooner each time. */
export const NAP = { len: 50, every: 4, borrow: (sun: number): number => Math.max(14, 40 - 2 * sun), cats: DAYS[7].cats, wakes: 9, bag: MIX, first: ['crate', 'plank'] as Kind[] };
