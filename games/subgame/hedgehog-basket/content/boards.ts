// Hedgehog's Basket, the 40 boards; rules.ts tells how to read them. Kept by the platform, not in the game's files.
// The list is written by make-boards.mjs.
import type { Start } from '../rules';

const boards: Start[] = [
  { start: 14, rows: ['..g..', 'g....', 'g....', '..b..', '....b'] },
  { start: 13, rows: ['...g.', '.g...', 'b....', '.b...', 'g....'] },
  { start: 3, rows: ['b....', '.b...', '....g', '.....', '..g.g'] },
  { start: 20, rows: ['.g....', '..gbb.', '....g.', '.....g', '......', '.....b'] },
  { start: 12, rows: ['.b....', '..g...', '....g.', '......', 'b..g..', 'b....g'] },
  { start: 22, rows: ['g.....', '....b.', '..b...', 'b.g...', '......', 'g...g.'] },
  { start: 2, rows: ['......', 'g.....', '...bb.', 'gg....', '......', '..g.b.'] },
  { start: 38, rows: ['..g...', '.....b', '....b.', '.g....', '...b.g', '.....g', 'b....g'] },
  { start: 34, rows: ['.....g', 'g.....', '..g..b', 'b...g.', '.g....', '......', '.bb...'] },
  { start: 17, rows: ['#.g...', '#.....', 'g..b..', '......', '...bg.', '.g....', 'g..b.b'] },
  { start: 3, rows: ['......#', '.......', '.bbb.b.', '....g#g', 'b....#g', '.#.g.g.', 'g......'] },
  { start: 11, rows: ['b.b....', '.......', '.g....g', '..g..b.', '.b....g', '..b....', '.g...g.'] },
  { start: 33, rows: ['..b.#..', '.ggg..g', '1..gb..', '#b.....', '...g...', '...b..1', '......b'] },
  { start: 3, rows: ['g.....#', 'b......', '.1bg..g', '.....g.', '..##.#.', 'b..bbg.', '...2.g.'] },
  { start: 29, rows: ['.b.....', '.2gbg..', 'bb1..g.', '......g', '...g..b', '....b..', '...2.g.'] },
  { start: 3, rows: ['.b.....', '1....2.', '..bg.g.', '.g....#', '.2.#...', '...g.b.', 'b.ggg..', '.bb....'] },
  { start: 33, rows: ['g2..g..', '....2..', '.b.#.bb', '.#.g...', 'b.#....', 'bg.....', 'bb..g.g', '#.g.2..'] },
  { start: 34, rows: ['.b1.g..', '.......', '.....g.', '1.b...1', 'g.b.g..', 'g...g..', '.......', 'bbgb.b.'] },
  { start: 20, rows: ['.b.gg..', '.b1....', '.b.bg..', '1......', '.....gg', '.gb.#.g', '.2...b.', '#b...2.'] },
  { start: 38, rows: ['b....b.', 'b....g#', '.g#...b', 'g#b....', '.g..2g.', '.g1..#g', '....22.', '..bbg..'] },
  { start: 27, rows: ['...gbg.', 'b.b..g2', '....b..', '.g1....', 'g...21.', '...g.g.', '.b.....', 'b.g..b.'] },
  { start: 52, rows: ['...g.g.', '..g.1..', '.#..2.g', 'bb..b1.', '....g.b', 'g.b.1..', '#....bg', 'gb.....'] },
  { start: 17, rows: ['..g.g.1', '..2...g', '......1', '...#...', '#2gb.b.', 'b.1b.#.', 'bb.gg..', 'gg...b#'] },
  { start: 30, rows: ['1gg....', '.....g.', '...b.g.', '......b', '......g', '.2..bg2', '1.bb...', 'gb..b1g'] },
  { start: 52, rows: ['1b2bb.#', '...2.g.', '.bg#.gg', '.g..b..', '.......', '..b..g.', 'b...2.b', 'gg...1.'] },
  { start: 59, rows: ['..bbbb.', '..2g.g.', 'bg.....', 'gg...gg', '...#b.2', 'g..#1b.', '.g#.b..', '2b.....', '.#1....'] },
  { start: 59, rows: ['...b..b', '....1gb', 'b2.g...', '.b.2g.b', 'g.....g', '.2gb.1.', '...b..g', 'b...1..', 'g....g.'] },
  { start: 28, rows: ['g.#.g..', 'gg..b.b', '..b1.1b', '.1b....', '.....g.', '..g..#.', '1...bg2', '.g...g.', '...b1bb'] },
  { start: 33, rows: ['#gg....', '.....g2', '..bb..g', 'bg.....', 'b...1..', 'b..g.2.', '..bgg.#', '.#b..bg', 'b1..#22'] },
  { start: 59, rows: ['...b2g.', '.g...b.', 'g...g.g', '.b1....', '..g1..g', 'b....b.', '..g..b.', '21...bb', '.g...1b'] },
  { start: 55, rows: ['.21..g.', '.b.b1.g', 'b......', '2.1bg..', '.....b.', 'g.#b#.g', 'b......', 'b1g..2.', 'ggg.b..'] },
  { start: 36, rows: ['.b.g2gb', '2.g..#.', '12#..gg', '.b#bg..', '..2...b', '..1....', '...gb.b', 'b#...gg', 'b1....b'] },
  { start: 23, rows: ['.......', 'b.b..bb', '.1.....', '....g.g', 'g21....', '..b1b..', '.2..g1.', 'g...gbb', 'gbgb.2g'] },
  { start: 15, rows: ['..g.gb.', '..2..bg', '...b...', '.....#.', '.b..g.#', 'b..gg2.', '1..1...', 'gb...bg', '2bgb11b'] },
  { start: 9, rows: ['b....g.', 'g..12..', 'b...b1.', '#bbg...', 'b1....g', '1..2.b#', '.g.g..b', '.gb2..b', '.g.1#g#'] },
  { start: 31, rows: ['..g.b..', 'gg.2ggg', '2b..g..', '.g.1.bb', '.......', '.....bb', '.b.bb.1', '.2....g', '.1b..12'] },
  { start: 4, rows: ['.b....g', '..b...g', 'bgb.g.g', 'b1.2..1', '.....1.', '2..b#g.', 'g....1b', 'g.b..g.', 'b21..b#'] },
  { start: 40, rows: ['gb.g.b2', 'g.....#', '.b.b.bg', '2.....g', 'gb2g..#', '1..b...', '.2....2', 'b.g.g1b', '2...b##'] },
  { start: 42, rows: ['.b...1g', '.bgg2b2', 'b.2...g', 'bb.....', 'b2..ggg', '2.b2..2', '..ggb..', '..b....', '.....b2'] },
  { start: 2, rows: ['1...b1b', 'g...g.b', '..2b...', 'gg...g.', '1#1.bbg', 'bg....b', 'g...b.1', '.1..b#g', '.b1.1..'] },
];
export default boards;

// The most points a board can give, as pointsOf in rules.ts counts: every good mushroom, all three hearts, the size.
const counts = boards.map((b) => ({ good: b.rows.join('').split('g').length - 1, cells: b.rows.length * b.rows[0].length }));
// The time is only what the taps need for somebody who knows the board. The platform adds up the best of every board.
export const limits = counts.map((c) => ({ score: c.good * 50 + 600 + c.cells * 5, seconds: Math.max(1, Math.floor(c.good * 0.3)), rank: 'sum' }));
