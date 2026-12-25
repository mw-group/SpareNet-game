// Where everything stands on the screen: three houses cut open, metres turned into points.
import { HOUSES, THINGS, type Night } from './rules';

/** `x0`: metre 0; `m`: points of a metre; `base`: the boards of each floor; `tall`: a room; `size`: of things and people. */
export interface Plan { x0: number; m: number; base: number[]; tall: number; attic: number; roof: number; size: number }
export const PLANS: Plan[] = [
  { x0: -468, m: 72, base: [-152, 44], tall: 182, attic: 238, roof: 356, size: 1 },
  { x0: -492, m: 53, base: [-128], tall: 242, attic: 126, roof: 350, size: 1 },
  { x0: -432, m: 101, base: [-168, -34, 100], tall: 122, attic: 234, roof: 356, size: 0.86 },
];
export const CELLAR = -352;
export const left = (h: number): number => PLANS[h].x0 - 44, right = (h: number): number => PLANS[h].x0 + PLANS[h].m * HOUSES[h].wide + 44;
export const px = (h: number, x: number): number => PLANS[h].x0 + PLANS[h].m * x;
/** What stands on the long shelf of the bungalow, and what steps a little aside so that nothing covers anything. */
export const SHELF: Record<string, number> = { gram: -6, box: 6, beans: 0, train: -14, typer: 34 };
const ASIDE: Record<string, number> = { corn: -22, kettle: -2, chair: -14, washer: 62, sewing: 50 };
export function spotOf(n: Night, i: number): [x: number, y: number] { const id = THINGS[i].id, a = n.at?.[i] ?? THINGS[i].at[n.house], p = PLANS[n.house]; if (n.house === 1 && !n.at) return [px(1, a[1]) + (SHELF[id] ?? ASIDE[id] ?? 0), p.base[0] + (id in SHELF ? 122 : 0)]; return [px(n.house, a[1]), p.base[a[0]]]; }
/** The twelve steps of the cellar: 0 is its floor, 12 the door. */
export const stepAt = (h: number, k: number): [number, number] => { const r = right(h) - 110, l = left(h) + 74, top = PLANS[h].base[0] - 74; return [r + ((l - r) * k) / 12, CELLAR + 8 + ((top - CELLAR - 34) * k) / 12]; };
