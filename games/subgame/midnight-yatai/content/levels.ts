// Midnight Yatai, the 20 nights. The platform keeps them; they are not in the game.
import type { Level } from '../main';

/** What an order can ask for, in the order of main.ts. */
const TOMATO = 0, EGG = 1, RICE = 2, LEEK = 3, SHRIMP = 4, NASU = 5, ICE = 6, CRATE = 7;

const levels: Level[] = [
  { moves: 16, kinds: 5, stars: [8, 4], tip: 'swap', orders: [{ guest: 0, dish: 0, need: [[TOMATO, 12]] }] },
  { moves: 18, kinds: 5, stars: [8, 4], tip: 'four', lesson: 'four', orders: [{ guest: 1, dish: 1, need: [[EGG, 12], [RICE, 12]] }] },
  { moves: 20, kinds: 5, stars: [8, 4], tip: 'corner', lesson: 'corner', orders: [{ guest: 2, dish: 2, need: [[LEEK, 12]] }, { guest: 0, dish: 3, need: [[SHRIMP, 12]] }] },
  { moves: 18, kinds: 5, stars: [8, 4], tip: 'five', lesson: 'five', orders: [{ guest: 3, dish: 4, need: [[SHRIMP, 16], [RICE, 14]] }] },
  { moves: 23, kinds: 5, stars: [8, 4], tip: 'combo', orders: [{ guest: 4, dish: 5, need: [[EGG, 14], [TOMATO, 14]] }, { guest: 1, dish: 6, need: [[LEEK, 12]] }] },
  { moves: 18, kinds: 5, stars: [8, 4], tip: 'ice', orders: [{ guest: 2, dish: 7, need: [[ICE, 0], [SHRIMP, 14]] }],
    map: ['.......', '.......', '.......', '.......', '..111..', '.11111.', '.......', '.......'] },
  { moves: 25, kinds: 5, stars: [8, 4], orders: [{ guest: 0, dish: 1, need: [[RICE, 14]] }, { guest: 3, dish: 4, need: [[SHRIMP, 14], [LEEK, 14]] }],
    map: ['#.....#', '.......', '.......', '.......', '.......', '.......', '.......', '#.....#'] },
  { moves: 21, kinds: 5, stars: [8, 4], orders: [{ guest: 1, dish: 0, need: [[TOMATO, 18], [ICE, 0]] }],
    map: ['.......', '.......', '1.....1', '11...11', '11...11', '1.....1', '.......', '.......'] },
  { moves: 33, kinds: 6, stars: [8, 4], orders: [{ guest: 4, dish: 8, need: [[NASU, 14]] }, { guest: 2, dish: 2, need: [[LEEK, 14]] }] },
  { moves: 17, kinds: 5, stars: [8, 4], tip: 'crate', orders: [{ guest: 0, dish: 9, need: [[CRATE, 0], [EGG, 14]] }],
    map: ['.......', '.......', '.......', '.......', '..aaa..', '..aaa..', '.......', '.......'] },
  { moves: 26, kinds: 5, stars: [8, 4], orders: [{ guest: 3, dish: 3, need: [[SHRIMP, 16]] }, { guest: 1, dish: 5, need: [[TOMATO, 14], [EGG, 14]] }],
    map: ['.......', '.......', '.......', 'a.....a', 'aa...aa', 'a.....a', '.......', '.......'] },
  { moves: 33, kinds: 6, stars: [8, 4], orders: [{ guest: 2, dish: 8, need: [[NASU, 14], [TOMATO, 14]] }, { guest: 4, dish: 6, need: [[RICE, 10]] }],
    map: ['##...##', '#.....#', '.......', '.......', '.......', '.......', '.......', '.......'] },
  { moves: 22, kinds: 5, stars: [8, 4], tip: 'thick', orders: [{ guest: 0, dish: 7, need: [[ICE, 0]] }, { guest: 3, dish: 4, need: [[SHRIMP, 12], [RICE, 12]] }],
    map: ['.......', '.......', '.......', '...2...', '..222..', '...2...', '.......', '.......'] },
  { moves: 24, kinds: 5, stars: [8, 4], orders: [{ guest: 1, dish: 9, need: [[CRATE, 0]] }, { guest: 2, dish: 2, need: [[LEEK, 16], [TOMATO, 14]] }],
    map: ['.......', '.......', '.......', '.a...a.', '.a.a.a.', '.a...a.', '.......', '.......'] },
  { moves: 29, kinds: 6, stars: [8, 4], orders: [{ guest: 4, dish: 5, need: [[EGG, 14], [TOMATO, 14]] }, { guest: 0, dish: 7, need: [[ICE, 0]] }],
    map: ['#.....#', '.......', '.......', '.......', '.......', '.......', '.11111.', '#.111.#'] },
  { moves: 32, kinds: 5, stars: [8, 4], orders: [{ guest: 3, dish: 3, need: [[SHRIMP, 16]] }, { guest: 2, dish: 1, need: [[RICE, 16]] }, { guest: 1, dish: 0, need: [[TOMATO, 16]] }] },
  { moves: 23, kinds: 5, stars: [8, 4], orders: [{ guest: 0, dish: 9, need: [[CRATE, 0], [ICE, 0]] }, { guest: 4, dish: 6, need: [[LEEK, 14]] }],
    map: ['.......', '.......', '.......', '1..a..1', '1.aaa.1', '1..a..1', '.......', '.......'] },
  { moves: 36, kinds: 6, stars: [8, 4], orders: [{ guest: 2, dish: 8, need: [[NASU, 16], [LEEK, 14]] }, { guest: 3, dish: 4, need: [[SHRIMP, 14]] }],
    map: ['#.....#', '.......', '.......', '.......', '...a...', '..aaa..', '.......', '#.....#'] },
  { moves: 29, kinds: 5, stars: [8, 4], orders: [{ guest: 1, dish: 7, need: [[ICE, 0], [EGG, 16]] }, { guest: 0, dish: 9, need: [[CRATE, 0], [RICE, 14]] }],
    map: ['.......', '.......', '.......', 'b.....b', '.......', '.22222.', '.......', 'a.....a'] },
  { moves: 43, kinds: 6, stars: [8, 4], tip: 'last', orders: [{ guest: 4, dish: 5, need: [[EGG, 12], [TOMATO, 12]] }, { guest: 3, dish: 3, need: [[SHRIMP, 14]] }, { guest: 2, dish: 9, need: [[CRATE, 0], [NASU, 12]] }],
    map: ['#.....#', '.......', '.......', '.......', '.a...a.', '..a.a..', '.......', '#.....#'] },
];
export default levels;

/** Chains make the score open at the top; check-levels.mjs shows how far below the limit good games stay. Every guest eats for nearly two seconds. */
export const limits = levels.map((l) => ({ score: 3000 * l.moves, seconds: 2 * l.orders.length + 2, rank: 'sum' }));
