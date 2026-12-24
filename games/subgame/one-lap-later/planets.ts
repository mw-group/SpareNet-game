// The twelve planets: what falls on them, and the colours they are cut from.
import type { Kind } from './rules';

export interface Planet { bugs: Partial<Record<Kind, number>>; boss?: Kind; fresh?: Kind; spin?: number; limit?: number }
export const PLANETS: Planet[] = [
  { bugs: { fuzz: 26 } },
  { bugs: { fuzz: 24, shield: 6 }, fresh: 'shield' },
  { bugs: { fuzz: 18, shield: 6, flea: 9 }, fresh: 'flea' },
  { bugs: { fuzz: 14, flea: 6, shield: 4 }, boss: 'gnaw' },
  { bugs: { fuzz: 20, shield: 8, drill: 9 }, fresh: 'drill' },
  { bugs: { fuzz: 12, shield: 9, flea: 11, lamp: 9 }, fresh: 'lamp' },
  { bugs: { fuzz: 12, shield: 8, drill: 7, lamp: 8, clump: 5 }, fresh: 'clump' },
  { bugs: { fuzz: 10, flea: 6, shield: 6, lamp: 4 }, boss: 'mirror' },
  { bugs: { fuzz: 14, shield: 7, lamp: 9, clump: 4, sucker: 6 }, fresh: 'sucker' },
  { bugs: { fuzz: 9, flea: 11, drill: 9, clump: 6, sucker: 8 }, spin: 150, limit: 4 },
  { bugs: { fuzz: 6, shield: 9, drill: 9, lamp: 8, clump: 4, sucker: 6 } },
  { bugs: { fuzz: 12, lamp: 8, shield: 8, sucker: 4 }, boss: 'moth' },
];
