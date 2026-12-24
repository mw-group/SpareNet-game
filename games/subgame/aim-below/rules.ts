// Aim Below, the rules without any drawing. check.mjs proves every lake with them.
import type { Line } from './words';

/** How near a pole must pass a lamp, how far it flies, how high the hand is above the water, how wide a lake is: in steps. */
export const REACH = 0.35, WIDER = 0.45, LONG = 13, HAND = 1, WIDE = 24;
/** No pole goes deeper than the mud. */
export const MUD = 10.8;
/** The steepest throw to either side, in degrees from straight down. */
export const STEEP = 72;

export type Water = 'clear' | 'sugar' | 'moon' | 'hollow';
/** How much each water lies: the sine in the air is this many times the sine in the water. */
export const LIE: Record<Water, number> = { clear: 1.33, sugar: 1.5, moon: 1.8, hollow: 0.8 };

export interface Lake {
  name: Line; water: Water;
  lamps: number[][]; ice: number[][]; rocks: number[][];
  /** The fewest poles that can do it, and how many are given. */
  least: number; poles: number;
  /** One way with the fewest: where the boat stands, and the angle. */
  way: number[][];
}

/** How deep a thing at depth `d`, `dx` steps to the side of the hand, seems to lie. */
export function seen(dx: number, d: number, n: number): number {
  const far = Math.abs(dx);
  if (d <= 0) return d;
  if (far < 0.05) return d / n;
  let lo = 0, hi = 1.5533;
  for (let i = 0; i < 36; i++) {
    const m = (lo + hi) / 2, s = Math.sin(m) / n, x = HAND * Math.tan(m) + (s < 1 ? d * s / Math.sqrt(1 - s * s) : 1e9);
    if (x < far) lo = m; else hi = m;
  }
  return far / Math.tan((lo + hi) / 2) - HAND;
}

export interface Throw {
  /** Where it goes through the surface. */
  enter: number;
  /** It would land on ice: such a throw does not happen. */
  ice: boolean;
  /** Lamps it passes, with the way it has come by then. */
  hits: { lamp: number; way: number }[];
  /** The way it comes in all, and whether a stone ends it. */
  way: number; stone: boolean;
}
/** Where the pole's head is after `way` steps. */
export const spot = (boat: number, angle: number, way: number): [x: number, depth: number] => [boat + Math.sin(angle * Math.PI / 180) * way, Math.cos(angle * Math.PI / 180) * way - HAND];

export function cast(lake: Lake, boat: number, angle: number, reach = REACH): Throw {
  const a = angle * Math.PI / 180, s = Math.sin(a), c = Math.cos(a), enter = boat + HAND * Math.tan(a), ice = lake.ice.some(([p, q]) => enter > p && enter < q);
  let way = Math.min(LONG, (MUD + HAND) / c), stone = false;
  for (const [x0, x1, d0, d1] of lake.rocks) {
    // The stretch of the way that lies between the stone's sides, and between its top and bottom.
    let from = (d0 + HAND) / c, to = (d1 + HAND) / c;
    if (Math.abs(s) < 1e-6) { if (boat <= x0 || boat >= x1) continue; } else { const p = (x0 - boat) / s, q = (x1 - boat) / s; from = Math.max(from, Math.min(p, q)); to = Math.min(to, Math.max(p, q)); }
    if (from < to && from < way) { way = from; stone = true; }
  }
  const hits: Throw['hits'] = [];
  lake.lamps.forEach(([x, d], i) => { const t = (x - boat) * s + (d + HAND) * c, off = Math.abs((x - boat) * c - (d + HAND) * s); if (off <= reach && t <= way) hits.push({ lamp: i, way: t }); });
  return { enter: enter, ice: ice, hits: hits.sort((p, q) => p.way - q.way), way: way, stone: stone };
}
/** Extra poles for whoever tries the same lake again: from the third try one, then two, then three. */
export const extra = (failed: number): number => Math.max(0, Math.min(3, failed - 1));

// ───────── what is kept ─────────

export type ToolId = 'lead' | 'spare' | 'flame';
export const TOOLS: { id: ToolId; after: number; price: number }[] = [{ id: 'lead', after: 4, price: 10 }, { id: 'spare', after: 8, price: 14 }, { id: 'flame', after: 12, price: 18 }];
export const FLAGS = ['fish', 'pod', 'moon', 'glove', 'boat', 'pot'], FLAG_PRICE = 6;
export interface Kept {
  /** Per lake: the fewest poles it was done with, 0 not yet; tries that failed in a row; lamps ever lit, as bits. */
  best: number[]; failed: number[]; lit: number[];
  tools: ToolId[]; flags: string[]; tool: ToolId | ''; flag: string;
  /** Things said once. */
  told: string[]; ended: boolean;
}
export const fresh = (): Kept => ({ best: Array(18).fill(0), failed: Array(18).fill(0), lit: Array(18).fill(0), tools: [], flags: [], tool: '', flag: '', told: [], ended: false });
export const bits = (n: number): number => { let c = 0; for (; n; n &= n - 1) c++; return c; };
/** Every lamp gives one drop of oil, the first time it burns. */
export const oil = (k: Kept): number => k.lit.reduce((s, v) => s + bits(v), 0) - TOOLS.reduce((s, t) => s + (k.tools.includes(t.id) ? t.price : 0), 0) - k.flags.length * FLAG_PRICE;
export const passed = (k: Kept): number => { let n = 0; while (n < k.best.length && k.best[n]) n++; return n; };
export const poles = (lake: Lake, failed: number, tool: string): number => lake.poles + extra(failed) + (tool === 'spare' ? 1 : 0);
