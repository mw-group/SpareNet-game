// The Lost-Property Tower: what a zone of the tower is made of, and the zones that have been fetched so far. The zones
// themselves stand in content/zones.ts and come from the platform, one after the other.

import type { Line } from './words';

/** quick: strikes before the hero does. twice: every blow counts two times. sharp: only half of the shield helps. */
export type Trait = 'quick' | 'twice' | 'sharp';
export interface Beast {
  id: string; hp: number; atk: number; def: number; gold: number; light: number; trait?: Trait;
  /** The lord of a zone: larger on the board, and stronger or weaker with the chosen level. */
  lord?: true;
}
export interface Floor { plan: string[]; folk?: Record<string, string>; guards?: number[] }
/** `who` is a name in NAMES and a picture; `mark` is what stands at the foot of a letter. */
export interface Page { who: string; text: Line; mark?: 'bird' | 'coat' }
export interface Zone {
  /** The monsters by their sign in the plans, 1 to 9, and the lord. */
  beasts: Beast[]; lord: Beast; floors: Floor[];
  /** How much its things give and what the lantern asks. */
  gem: number; bottle: number; blade: number; mothHp: number; lampPrice: number; lampHp: number;
  /** By floor of the tower, counted from 0. */
  letters: Record<number, Page[]>;
  /** What the lord says before and after the fight. */
  words: { before: Line; after: Line };
  /** What the people say, by the names story.ts calls it. */
  talk: Record<string, Page[]>;
  /** What the Demon King says to somebody who knows his name. */
  named?: { before: Page[]; after: Line };
  /** The end, told in pages beside a picture. The second is for those who found all five buttons and the name. */
  endings?: Record<1 | 2, Line[]>;
}
export const ZONE_FLOORS = 6;
export const FLOORS = 30;
export const zoneOf = (floor: number): number => (floor / ZONE_FLOORS) | 0;

/** The zones that are here, the lowest first. rules.ts adds to them. */
export const ZONES: Zone[] = [];
