// Tide Solitaire, the 40 levels: a layout of the beach and the seed that shuffles the cards. The platform keeps them;
// they are not in the game. A picture of a layout has one line for a row, the first line is the top of the
// beach; every sign is half a card wide, and # is the left half of a card. A card covers the cards
// of the line below it that it touches.
import type { Layout, Level, Place } from '../rules';

const read = (lines: string[]): Place[] => {
  const out: Place[] = [];
  lines.forEach((line, k) => { for (let i = 0; i < line.length; i++) if (line[i] === '#') out.push({ x: i / 2, row: lines.length - 1 - k }); });
  return out;
};
const make = (stock: number, water: number, pearls: number, ...lines: string[]): Layout => ({ places: read(lines), stock: stock, water: water, pearls: pearls });

export const layouts: Layout[] = [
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

/** Layout and seed of every level, chosen by make-deals.mjs, which writes this list anew. */
const deals: [layout: number, seed: number][] = [
  [0, 10425],
  [1, 20050],
  [2, 30045],
  [3, 40405],
  [4, 50026],
  [5, 62968],
  [6, 70896],
  [7, 81516],
  [8, 90571],
  [9, 100117],
  [10, 112070],
  [11, 120027],
  [12, 130085],
  [13, 140897],
  [14, 150107],
  [15, 162242],
  [16, 170077],
  [17, 181352],
  [18, 190253],
  [19, 200293],
  [0, 210836],
  [1, 220785],
  [2, 231990],
  [3, 240596],
  [4, 252797],
  [5, 260940],
  [6, 271364],
  [7, 281045],
  [8, 290873],
  [9, 300659],
  [10, 311871],
  [11, 321279],
  [12, 331320],
  [13, 341980],
  [14, 351381],
  [15, 360103],
  [16, 372056],
  [17, 380663],
  [18, 391384],
  [19, 402128],
];

const levels: Level[] = deals.map(([at, seed]) => ({ layout: layouts[at], seed: seed }));
export default levels;

/** The most a level can bring: every card in one row, and the whole stock left. No hand takes five cards a second. */
export const limits = levels.map(({ layout }) => {
  let score = 200 + 50 * layout.stock;
  for (let i = 1; i <= layout.places.length; i++) score += 10 * Math.min(i, 10);
  return { score: score, seconds: Math.floor(layout.places.length * 0.2), rank: 'sum' };
});
