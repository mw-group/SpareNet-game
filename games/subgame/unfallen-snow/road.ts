// The Unfallen Snow: the fights nobody can walk around, in the order of the story, for check-fights.mjs.
// Written out by check-story.mjs from the chapters; do not change by hand.
import type { HeroId } from './rules';
export const ROAD: { chapter: number; foes: string[]; party: HeroId[]; flags: string[]; cordless?: boolean; gear?: Record<string, Record<string, string>> }[] = [
  { chapter: 1, foes: ['looseend'], party: ['iori'], flags: [] },
  { chapter: 1, foes: ['looseend', 'looseend'], party: ['iori'], flags: [] },
  { chapter: 1, foes: ['strawman'], party: ['iori'], flags: [] },
  { chapter: 1, foes: ['lantern', 'looseend'], party: ['iori'], flags: [] },
  { chapter: 1, foes: ['looseend', 'signpost'], party: ['iori', 'doran'], flags: [] },
  { chapter: 1, foes: ['ferrybell'], party: ['iori', 'doran'], flags: [] },
];
