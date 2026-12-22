// Tide Solitaire, the 20 layouts. A picture has one line for a row, the first line is the top of the
// beach; every sign is half a card wide, and # is the left half of a card. A card covers the cards
// of the line below it that it touches.

import type { Layout, Place } from './rules';

const read = (lines: string[]): Place[] => {
  const out: Place[] = [];
  lines.forEach((line, k) => { for (let i = 0; i < line.length; i++) if (line[i] === '#') out.push({ x: i / 2, row: lines.length - 1 - k }); });
  return out;
};
const make = (stock: number, water: number, pearls: number, ...lines: string[]): Layout => ({ places: read(lines), stock: stock, water: water, pearls: pearls });

export const LAYOUTS: Layout[] = [
  // Two little castles.
  make(20, 0, 1,
    '  #.  #.  ',
    ' #.#.#.#. ',
    '#.#.#.#.#.'),
  // Steps down to the sea.
  make(20, 1, 1,
    '#.          ',
    '#.#.        ',
    '  #.#.  #.  ',
    '    #.#.  #.',
    '      #.#.#.'),
  // A shell.
  make(20, 1, 1,
    '    #.    ',
    '  #.#.#.  ',
    '#.#.#.#.#.',
    ' #.#.#.#. ',
    '   #.#.   '),
  // Three towers of different height.
  make(20, 2, 1,
    '#.          ',
    '#.   #.     ',
    '#.  #.#.  #.',
    '#.   #.  #.#.',
    '#.  #.#.  #.',
    '         #.#.'),
  // A boat with a mast.
  make(20, 1, 0,
    '     #.     ',
    '    #.#.    ',
    '     #.     ',
    '#.   #.   #.',
    ' #.#.#.#.#. ',
    '  #.#.#.#.  '),
  // Two islands.
  make(20, 2, 1,
    ' #.     #. ',
    '#.#.   #.#.',
    ' #.     #. ',
    '#.#.#.#.#.#.',
    ' #.     #. ',
    '#.#.   #.#.'),
  // A wave.
  make(20, 1, 0,
    ' #.      #.  ',
    '#.#.    #.#. ',
    ' #.#.  #.#.  ',
    '  #.#.#.#.   ',
    '   #.#.#.    '),
  // A sandcastle.
  make(20, 2, 1,
    '#.  #.  #.',
    '#.#.#.#.#.',
    ' #.#.#.#. ',
    '#.#.#.#.#.',
    '#.      #.'),
  // A fish.
  make(20, 2, 0,
    '   #.#.    #.',
    ' #.#.#.#. #.',
    '#.#.#.#.#.#.',
    ' #.#.#.#. #.',
    '   #.#.    #.'),
  // A ring with a stone in it.
  make(20, 2, 1,
    '   #.#.#.  ',
    ' #.     #. ',
    '#.   #.  #.',
    '#.  #.#. #.',
    ' #.     #. ',
    '   #.#.#.  '),
  // An anchor.
  make(20, 2, 0,
    '     #.     ',
    '    #.#.    ',
    '     #.     ',
    ' #. #.#. #. ',
    '#.   #.   #.',
    ' #. #.#. #. ',
    '  #.#.#.#.  '),
  // Four posts of a pier.
  make(20, 3, 1,
    '#.#.#.#.#.#.',
    ' #.     #.  ',
    '#.  #.#.  #.',
    ' #.     #.  ',
    '#.  #.#.  #.',
    ' #.     #.  '),
  // A star.
  make(20, 2, 0,
    '     #.     ',
    '    #.#.    ',
    '#.#.#.#.#.#.',
    '  #.#.#.#.  ',
    '  #.   #.#. ',
    ' #.#.   #.  '),
  // Two hourglasses.
  make(20, 2, 1,
    '#.#.   #.#.',
    ' #.     #. ',
    '#.#.   #.#.',
    ' #.#.#.#.  ',
    '#.#.   #.#.',
    ' #.     #. '),
  // A lighthouse on a rock.
  make(20, 3, 1,
    '    #.#.    ',
    '     #.     ',
    '    #.#.    ',
    '     #.     ',
    '#.  #.#.  #.',
    ' #.#.#.#.#. ',
    '#.#.   #.#. '),
  // A whale.
  make(20, 2, 0,
    '#.#.        ',
    ' #.   #.#.  ',
    '#.  #.#.#.#.',
    ' #.#.#.#.#. ',
    '  #.#.#.#.  '),
  // Stairs up and down.
  make(20, 3, 1,
    '     #.     ',
    '   #.#.#.   ',
    ' #.#.  #.#. ',
    '#.#.    #.#.',
    ' #.#.  #.#. ',
    '   #.  #.   '),
  // Nets on poles.
  make(20, 3, 0,
    '#.  #.  #.  ',
    '#. #.#. #.#.',
    '#.#.  #.#.  ',
    ' #. #. #.#. ',
    '#. #.#. #.  ',
    '#.  #.  #.  '),
  // A crab.
  make(20, 3, 1,
    '#.        #.',
    '#.#.    #.#.',
    ' #.#.#.#.#. ',
    '  #.#.#.#.  ',
    ' #.#.#.#.#. ',
    '#.        #.'),
  // The whole beach.
  make(20, 3, 0,
    ' #.#.#.#.#. ',
    '#.  #.#.  #.',
    ' #. #.#. #. ',
    '#.#.  #. #.#.',
    ' #.  #.#. #.',
    '#.#. #.  #. '),
];
