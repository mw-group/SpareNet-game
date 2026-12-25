// The Unfallen Snow, everything that can be carried: things to use, things to wear, and memories.

import type { HeroId } from './rules';
import type { Line } from './words';

export interface Good {
  name: Line;
  note: Line;
  kind: 'use' | 'weapon' | 'coat' | 'charm' | 'key';
  /** Who can wear it; anyone when left out. */
  who?: HeroId;
  price?: number;
  gives?: { hp?: number; power?: number; guard?: number; knots?: number; mend?: number; shell?: number; word?: number };
  use?: { heal?: number; all?: number; raise?: number; knots?: number; shell?: number };
}

/** Filled by store.ts from content/goods.ts before anybody walks. */
export const GOODS: Record<string, Good> = {};
