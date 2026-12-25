// The numbers and lists the platform keeps for the game (content/tables.ts). They are empty until `learn` has filled them, before a climb begins.
import type { Mode, ModeDef } from './arena';
import type { FoeDef, FoeId, Weapon, WeaponId } from './dungeon';

export interface Tables {
  weapons: Record<WeaponId, Weapon>; foes: Record<FoeId, FoeDef>; modes: Record<Mode, ModeDef>;
  /** Round pillars [x, y, radius] for fights. */
  plans: [number, number, number][][];
  /** The kinds of questions of all years, within each year from the easiest to the hardest: one star asks the front of a year, three stars its end. */
  ladder: string[];
  /** What is put in order from the least to the greatest: for years 5 and 6, and for each year from 8 on. */
  parts: string[]; deep: string[][];
}
export const WEAPONS = {} as Tables['weapons'], FOES = {} as Tables['foes'], MODES = {} as Tables['modes'];
export const PLANS: Tables['plans'] = [], LADDER: string[] = [], PARTS: string[] = [], DEEP: string[][] = [];

export function learn(t: Tables): void {
  Object.assign(WEAPONS, t.weapons); Object.assign(FOES, t.foes); Object.assign(MODES, t.modes);
  PLANS.splice(0, Infinity, ...t.plans); LADDER.splice(0, Infinity, ...t.ladder); PARTS.splice(0, Infinity, ...t.parts); DEEP.splice(0, Infinity, ...t.deep);
}
