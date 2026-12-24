// What is kept between two visits: each inn's year with the first morning of every month, the coin box, what was bought, who came back.

import type { Ctx } from '../../../engine/api/core';
import { copy, deal, empty, GIFT, HOUSES, MONTHS, PURSE, THINGS, type Guest, type House, type Rooms, type Thing } from './rules';

/** The first morning of a month. `spent` is what had been paid for improvements by then. */
interface Start { rooms: Rooms; ledger: number; purse: number; spent: number }
/** `left`: which of today's parties still stand at the door. `call`: the party the ferry board asked for. */
export interface Year { month: number; day: number; turn: number; seed: number; ledger: number; rooms: Rooms; left: number[]; starts: Start[]; call: { day: number; n: number } | null; called: boolean; done: boolean; gone: number }
export type Slot = 'first' | 'second' | 'own';
export interface Saved { v: 1; slot: Slot; first: Year | null; second: Year | null; own: Year | null; kinds: number[]; goals: number[]; purse: number; spent: number; things: Thing[]; kept: number[]; gifts: number[]; told: string[]; best: number; full: boolean }
let state: Saved | null = null;
export const load = (ctx: Ctx): Saved => (state ??= { v: 1, slot: 'first', first: null, second: null, own: null, kinds: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], goals: [], purse: PURSE, spent: 0, things: [], kept: Array(8).fill(0) as number[], gifts: [], told: [], best: 0, full: false, ...ctx.save.get<Partial<Saved>>('inn', {}) });
export function save(ctx: Ctx): void { if (state) ctx.save.set('inn', state); }
export const houseOf = (g: Saved): House => HOUSES[g.slot === 'second' ? 1 : 0];
export const goalsOf = (g: Saved): number[] => (g.slot === 'own' ? g.goals : houseOf(g).goals);
export const kindOf = (g: Saved, month: number): number => (g.slot === 'own' ? g.kinds[month] : month);
export const has = (g: Saved, t: Thing): boolean => g.things.includes(t);
export const yearOf = (g: Saved): Year => g[g.slot]!;

/** Who comes on a day. */
export function guests(g: Saved, day: number): Guest[] {
  const y = yearOf(g), kind = kindOf(g, y.month), all = deal(MONTHS[kind], y.seed + y.month * 101 + y.turn * 7919, g.slot === 'own' ? -1 : kind)[day]?.slice() ?? [];
  if (y.call?.day === day) { const i = Math.max(0, all.findIndex((q) => q.who < 0)); all[i] = { n: y.call.n, view: '', days: 4, who: -1, look: i * 7 }; } return all;
}
/** The very first morning brings one and then two, so that the first wall has a reason. */
export function begin(ctx: Ctx, g: Saved): Year {
  const h = houseOf(g); let seed = 1 + Math.floor(Math.random() * 100000); if (g.slot === 'first' && !g.told.length) while (true) { const d = deal(MONTHS[0], seed, 0)[0]; if (d[0].n === 1 && d[1].n === 2 && d[0].who < 0) break; seed++; }
  g.purse = Math.max(PURSE, g.purse); const y: Year = { month: 0, day: 0, turn: 0, seed: seed, ledger: 0, rooms: empty(h), left: [], starts: [{ rooms: empty(h), ledger: 0, purse: g.purse, spent: g.spent }], call: null, called: false, done: false, gone: 0 }; g[g.slot] = y; y.left = guests(g, 0).map((_q, i) => i); save(ctx); return y;
}
export function startMonth(ctx: Ctx, g: Saved, month: number): void {
  const y = yearOf(g), s = y.starts[month]; y.month = month; y.starts.length = month + 1; y.day = 0; y.turn++; y.ledger = s.ledger; y.rooms = copy(s.rooms); g.purse = Math.max(PURSE, s.purse - (g.spent - s.spent)); y.call = null; y.called = false; y.gone = 0; y.left = guests(g, 0).map((_q, i) => i); save(ctx);
}
/** The ledger was full enough: the next month begins with the rooms as they are. */
export function turnPage(ctx: Ctx, g: Saved): void {
  const y = yearOf(g); if (y.month === 11) { y.done = true; if (g.slot !== 'own') g.best = Math.max(g.best, y.ledger); save(ctx); return; }
  y.month++; y.day = 0; y.turn = 0; y.call = null; y.called = false; y.gone = 0; y.starts[y.month] = { rooms: copy(y.rooms), ledger: y.ledger, purse: g.purse, spent: g.spent }; y.left = guests(g, 0).map((_q, i) => i); save(ctx);
}
export function buy(ctx: Ctx, g: Saved, t: Thing): boolean { const c = THINGS.find((q) => q.id === t)!.cost; if (has(g, t) || g.purse < c) return false; g.purse -= c; g.spent += c; g.things.push(t); save(ctx); return true; }
/** One more good stay of somebody who comes back; true when it earns the thing they leave behind. */
export function keep(ctx: Ctx, g: Saved, who: number, all = false): boolean { g.kept[who] = Math.min(GIFT, all ? GIFT : g.kept[who] + 1); const now = g.kept[who] >= GIFT && !g.gifts.includes(who); if (now) g.gifts.push(who); save(ctx); return now; }
export function once(ctx: Ctx, g: Saved, key: string): boolean { if (g.told.includes(key)) return false; g.told.push(key); save(ctx); return true; }
