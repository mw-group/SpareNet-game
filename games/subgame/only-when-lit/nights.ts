// The twelve nights, the boats, the rocks, and what oil buys. Numbers are proved by check.mjs.
export type BoatKind = 'row' | 'dinghy' | 'ferry' | 'ship';
export type RockKind = 'stone' | 'twin' | 'shy';
/** `need`: seconds of light with the plain wick; `worth`: how many it counts for. */
export const BOATS: Record<BoatKind, { need: number; worth: number }> = { row: { need: 8, worth: 1 }, dinghy: { need: 5, worth: 1 }, ferry: { need: 11, worth: 2 }, ship: { need: 12, worth: 3 } };

export interface Night { boats: Partial<Record<BoatKind, number>>; rocks: Partial<Record<RockKind, number>>; seconds: number; quota: number; tide?: number; mirrors?: number; moon?: boolean; horn?: number }
export const NIGHTS: Night[] = [
  { boats: { row: 4 }, rocks: {}, seconds: 45, quota: 3 },
  { boats: { row: 5 }, rocks: { stone: 1 }, seconds: 46, quota: 4 },
  { boats: { row: 4, ferry: 1 }, rocks: { stone: 1 }, seconds: 48, quota: 5 },
  { boats: { row: 5, ferry: 1 }, rocks: { stone: 3 }, seconds: 54, quota: 6 },
  { boats: { row: 6, ferry: 1 }, rocks: { stone: 3 }, seconds: 54, quota: 7 },
  { boats: { row: 6, dinghy: 3 }, rocks: { stone: 2, twin: 2 }, seconds: 46, quota: 8 },
  { boats: { row: 6, dinghy: 3, ferry: 1 }, rocks: { stone: 3, twin: 2 }, seconds: 52, quota: 10, tide: 1 },
  { boats: { row: 6, dinghy: 3, ferry: 2 }, rocks: { stone: 3, twin: 2 }, seconds: 56, quota: 11, mirrors: 2 },
  { boats: { row: 8, dinghy: 3, ferry: 2 }, rocks: { stone: 3, twin: 2, shy: 1 }, seconds: 62, quota: 13 },
  { boats: { row: 7, dinghy: 6, ferry: 2 }, rocks: { stone: 3, twin: 2, shy: 1 }, seconds: 64, quota: 15, moon: true },
  { boats: { row: 8, dinghy: 3, ferry: 2, ship: 1 }, rocks: { stone: 4, twin: 2, shy: 1 }, seconds: 68, quota: 15 },
  { boats: { row: 9, dinghy: 6, ferry: 2, ship: 1 }, rocks: { stone: 4, twin: 2, shy: 1 }, seconds: 76, quota: 19, tide: 0.6, mirrors: 1, moon: true },
];
export const total = (n: Night): number => (Object.keys(n.boats) as BoatKind[]).reduce((s, k) => s + n.boats[k]! * BOATS[k].worth, 0);

export type Item = 'turn' | 'wick' | 'horn';
export const PRICES: Record<Item, number[]> = { turn: [20, 30, 42, 56, 72], wick: [24, 36, 50, 66, 84], horn: [30, 46, 64, 86] };
export type Owned = Record<Item, number>;
/** What the lamp can do: degrees a second, how much of a boat's time is left, calls of the horn. */
export const lamp = (o: Owned, night = 99): { speed: number; need: number; horns: number } => ({ speed: 60 + o.turn * 10, need: 1 - o.wick * 0.075, horns: (night >= 4 ? 1 : 0) + o.horn });
export const oilFor = (night: number, won: boolean): number => (won ? 22 + 9 * night : 9 + 4 * night);

/** Seas of the long night. */
export type SeaKind = 'plain' | 'narrow' | 'double' | 'snow' | 'moon';
export const SEAS: SeaKind[] = ['plain', 'narrow', 'double', 'snow', 'moon'];
