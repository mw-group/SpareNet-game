// The Unfallen Snow: the fights on the way, in the order of the story, for check-fights.mjs.
// Written by check-story.mjs --write from the chapters; do not change by hand.
import type { HeroId } from './rules';
export const ROAD: { chapter: number; foes: string[]; party: HeroId[]; flags: string[]; cordless?: boolean; gear?: Record<string, Record<string, string>> }[] = [
  {chapter: 1, foes: ['looseend'], party: ['iori'], flags: []},
  {chapter: 1, foes: ['looseend', 'looseend'], party: ['iori'], flags: []},
  {chapter: 1, foes: ['strawman'], party: ['iori'], flags: []},
  {chapter: 1, foes: ['lantern', 'looseend'], party: ['iori'], flags: []},
  {chapter: 1, foes: ['signpost'], party: ['iori'], flags: []},
  {chapter: 1, foes: ['lantern', 'lantern'], party: ['iori'], flags: []},
  {chapter: 1, foes: ['looseend', 'signpost'], party: ['iori', 'doran'], flags: []},
  {chapter: 1, foes: ['ferrybell'], party: ['iori', 'doran'], flags: []},
  {chapter: 2, foes: ['snippet', 'snippet'], party: ['iori', 'doran', 'piri'], flags: []},
  {chapter: 2, foes: ['stamptoad', 'snippet'], party: ['iori', 'doran', 'piri'], flags: []},
  {chapter: 2, foes: ['coatstand', 'snippet', 'snippet'], party: ['iori', 'doran', 'piri'], flags: []},
  {chapter: 2, foes: ['shears'], party: ['iori', 'doran', 'piri'], flags: []},
  {chapter: 3, foes: ['milestone', 'kite'], party: ['iori', 'doran', 'piri'], flags: []},
  {chapter: 3, foes: ['kite', 'kite', 'milestone'], party: ['iori', 'doran', 'piri'], flags: []},
  {chapter: 3, foes: ['lateletters', 'lateletters', 'milestone'], party: ['iori', 'doran', 'piri'], flags: []},
  {chapter: 3, foes: ['snowman'], party: ['iori', 'doran', 'piri', 'pell'], flags: []},
];
