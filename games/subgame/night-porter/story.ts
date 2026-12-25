// Seven Keys Till Dawn, what comes from the platform: the house (content/house.ts) as one piece, and the hours of the
// night (content/hours.ts), each when the bell has ended the one before.
//
// The Hotel Alderhorn closes for good tomorrow. In its best winter, long ago, seven parties left in one sleigh by night
// and never came down into the valley. Matthias, the porter, went on lighting the lamps for them for thirty years,
// because nobody had checked out. Now he is gone too, and somebody has to do the last night.

import { build, type Prop, type Room, type Way } from './plan';
import { furnish, SPOTS, type Place, type Spot } from './spots';
import type { Line } from './words';

/** The rules for what may happen, the right answer first. The first number is the hour from which the rule stands in the book. */
export interface Rule { from: number; rule: Line; ask: Line; answers: [Line, Line, Line]; after: Line }
/** The guests of rooms 1 to 7: name, what the book says, the thing they lost, what one feels when it is found and when it is back. */
export interface Guest { name: Line; who: Line; thing: Line; found: Line; home: Line }
export interface House { maps: string[][]; rooms: Record<string, Room>; ways: Way[]; props: Prop[]; spots: Spot[]; lairs: Place[]; order: Line[]; guests: Guest[]; ends: Record<string, Line> }
export interface Hour {
  /** What Matthias, the old porter, left written for this hour. */
  letter: Line;
  /** How many things are merely wrong, and which kinds of other things happen. */
  wrongs: number; asks: string[];
  /** The first hour: what has to be put right, how it is, and the line that says so. */
  start?: [id: string, how: string, task: Line][];
  /** The rules that are new in the house book. */
  rules?: Record<string, Rule>;
  /** The last hour: what each guest says at the desk, and how the night ends. */
  desk?: Line[]; ends?: Record<string, Line>;
}

/** How the house should be. */
export const ORDER: Line[] = [];
export const GUESTS: Guest[] = [];
export const NIGHT: Hour[] = [];
export const RULES: Record<string, Rule> = {};
export const ENDS: Record<string, Line> = {};

/** Once the house stands it stays, also for the next night. */
export function openHouse(h: House): void {
  if (SPOTS.length) return;
  build(h.maps, h.rooms, h.ways, h.props); furnish(h.spots, h.lairs);
  ORDER.push(...h.order); GUESTS.push(...h.guests); Object.assign(ENDS, h.ends);
}
export function openHour(n: number, h: Hour): void { NIGHT[n] = h; Object.assign(RULES, h.rules); Object.assign(ENDS, h.ends); }
