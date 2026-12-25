// The five floors of the counting house, from the lowest to the lantern: who waits in the fights, the way through, what the chest holds.
import type { FloorPlan } from '../dungeon';

const floors: FloorPlan[] = [
  {
    groups: [[['blot'], ['blot', 'blot']], [['blot', 'quill'], ['blot', 'blot', 'quill']], [['quill', 'quill', 'blot'], ['blot', 'blot', 'blot', 'blot']]],
    ways: ['up', 'up', 'up', 'right', 'up', 'up'], puzzles: ['lock', 'lamps'], chest: 'left', spring: 'right',
    arms: ['ruler', 'chalk', 'square'],
  },
  {
    groups: [[['smear'], ['blot', 'blot', 'smear']], [['smear', 'quill'], ['smear', 'smear']], [['blot', 'blot', 'quill', 'quill'], ['smear', 'smear', 'blot']]],
    ways: ['up', 'up', 'up', 'up', 'left', 'up'], puzzles: ['bridge', 'lock'], chest: 'right', spring: 'left',
    arms: ['chalk', 'fan', 'abacus'],
  },
  {
    groups: [[['blot', 'seal']], [['quill', 'quill', 'smear'], ['seal', 'blot', 'blot']], [['smear', 'smear', 'quill'], ['seal', 'quill', 'quill']]],
    ways: ['up', 'left', 'up', 'up', 'up', 'up'], puzzles: ['scales', 'bridge'], chest: 'left', spring: 'right',
    arms: ['ruler', 'square', 'compass'],
  },
  {
    groups: [[['twin'], ['twin', 'quill']], [['twin', 'smear'], ['seal', 'twin']], [['twin', 'twin'], ['smear', 'smear', 'quill', 'quill']]],
    ways: ['up', 'up', 'right', 'up', 'up', 'up'], puzzles: ['lamps', 'scales'], chest: 'right', spring: 'left',
    arms: ['square', 'fan', 'nib'],
  },
  {
    groups: [[['twin', 'quill', 'quill'], ['seal', 'smear']], [['smear', 'smear', 'smear'], ['twin', 'seal']], [['twin', 'twin', 'quill'], ['seal', 'smear', 'quill', 'quill']]],
    ways: ['up', 'up', 'up', 'left', 'up', 'up'], puzzles: ['bridge', 'scales'], chest: 'right', spring: 'left',
    arms: ['fan', 'square', 'compass'],
  },
];
export default floors;

/**
 * A climb begins on the first floor each time, and its points run on from floor to floor. `rank` holds for the whole climb and is
 * far above what check-fights.mjs ever reaches; points above it are only left out of the ranking. `seconds` is short because a
 * climb may be taken up again at the door to the next floor.
 */
export const limits = { seconds: 1, rank: 20000 };
export const batch = 1;
