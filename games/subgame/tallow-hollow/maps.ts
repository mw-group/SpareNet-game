// The Last Night of Tallow Hollow, the three places: their names here, their plans on the platform (content/areas.ts).
// Everything is counted in cells of two metres, x to the east and z to the north.

import type { Ctx } from '../../../engine/api/core';
import { arm, GUNS, WALL, type Area, type Cell, type Numbers, type Plan } from './rules';

/** The places in their order. */
export const PLACES = ['town', 'works', 'tower'];

/** Things that stand in the way: how high they are. Everything above a man's head hides what is behind it. */
const HIGH: Record<string, number> = {
  crate: 1.1, barrel: 1.1, counter: 1.1, bench: 0.8, table: 0.9, shelf: 2.4, pillar: WALL, vat: 1.5, boiler: 2.8, well: 1.1, tomb: 1.0, stone: 1.3, pew: 0.95, altar: 1.1, cart: 1.4, press: 2.2, tree: WALL, cabin: 2.9, bed: 0.7, stove: 1.3,
};

/** Makes the cells out of the rows of a plan and of what stands on them. */
export function lay(plan: Plan): Area {
  const { floors, rows, ...rest } = plan;
  const cells = rows.flatMap((row) => [...row].map((c): Cell => (c === ' ' ? { floor: '', high: WALL } : { floor: floors[c], high: 0 })));
  for (const p of plan.props) if (p.what in HIGH) Object.assign(cells[p.z * plan.w + p.x], { high: HIGH[p.what], prop: p.what });
  return { ...rest, cells: cells };
}
/** The numbers of guns and the dead; they come once. */
export async function numbers(ctx: Ctx): Promise<void> { if (!GUNS.pistol) arm(await ctx.content.get<Numbers>('numbers')); }
