// The Unfallen Snow, the foes: promises nobody remembers, still at work (content/foes.ts, kept by the platform). Each does its moves in this order, over and over.

import type { Line } from './words';

export type Move =
  /** A blow. 'weak' goes for the hero with least life, 'strong' for the one with most, 'turn' for one after the other. */
  | { k: 'hit'; n: number; at: 'weak' | 'strong' | 'turn' | 'all' }
  /** A word of its own: comes true after `rounds`, unless it takes `want` damage before. */
  | { k: 'word'; rounds: number; want: number; say: Line; then: { all?: number; heal?: number; knots?: number } }
  | { k: 'guard'; n: number }
  | { k: 'mend'; n: number }
  /** Takes knots off the cord. */
  | { k: 'snag'; n: number }
  | { k: 'rest' };

export interface FoeDef {
  name: Line;
  /** What it once promised, shown when it comes to rest. */
  promise: Line;
  hp: number;
  /** Picture and its height on screen. */
  pic: string; tall: number;
  /** Floats above the ground by this much. */
  lift?: number;
  moves: Move[];
  xp: number; coins: number;
  boss?: boolean;
  /** The flag of the memory that can be told to it, and what is said then. */
  memory?: string;
  told?: Line;
}

/** Filled by store.ts before anybody walks. */
export const FOES: Record<string, FoeDef> = {};
