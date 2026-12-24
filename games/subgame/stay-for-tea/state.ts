// What is kept between two winters.
import type { Ctx } from '../../../engine/api/core';
import { AIDS, GUESTS, ROADS, type Aid, type Who } from './rules';

export interface Saved {
  /** Most people kept on every road, fewest let over (-1 not yet held), losses in a row, the leaking place of the last loss. */
  kept: number[]; least: number[]; lost: number[]; leak: ([number, number, string] | null)[];
  aids: Aid[]; aid: Aid | null; met: string[]; guests: number[]; ended: boolean; both: number[]; at: number;
}
const NEW: Saved = { kept: [], least: [], lost: [], leak: [], aids: [], aid: null, met: [], guests: [], ended: false, both: [], at: 0 };
export const load = (ctx: Ctx): Saved => ({ ...(JSON.parse(JSON.stringify(NEW)) as Saved), ...(JSON.parse(JSON.stringify(ctx.save.get<Partial<Saved>>('winter', {}))) as Partial<Saved>) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('winter', s);
export const held = (s: Saved, i: number): boolean => s.least[i] !== undefined && s.least[i] !== null && s.least[i] >= 0;
export const heldCount = (s: Saved): number => ROADS.filter((_, i) => held(s, i)).length;
/** Two roads are always open. */
export const openRoad = (s: Saved, i: number): boolean => held(s, i) || ROADS.slice(0, i).filter((_, j) => !held(s, j)).length < 2;
export const rent = (s: Saved): number => s.kept.reduce((a, b) => a + (b || 0), 0) - s.aids.reduce((a, id) => a + AIDS.find((q) => q.id === id)!.rent, 0);
/** Who the soldier with a name is, by the order in which they come. */
export function guestWho(i: number): Who { const l: [number, Who][] = []; for (const [from, n, every, who = 'man'] of ROADS[i].troops) for (let k = 0; k < n; k++) l.push([from + k * every, who as Who]); l.sort((a, b) => a[0] - b[0]); return l[GUESTS[i]]?.[1] ?? 'man'; }
