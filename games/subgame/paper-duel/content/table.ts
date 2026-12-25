// Paper Duel, all cards and the numbers of a match of two. The platform keeps them (docs/内容迁移说明.md); they are not in the
// game's files. Their words are in words.ts, their work in rules.ts and duel.ts; check-duel.mjs has weighed the match.
import type { CardDef, Need, TableDef } from '../rules';

const animal = (id: string, cost: number, str: [number, number], v: [number, number], rare: 0 | 1 | 2): CardDef => ({ id: id, animal: true, cost: cost, str: str, v: v, need: 'place', rare: rare });
const trick = (id: string, cost: number, v: [number, number], need: Need, rare: 0 | 1 | 2 | 3, once = false): CardDef => ({ id: id, animal: false, cost: cost, v: v, need: need, rare: rare, once: once });

const cards: CardDef[] = [
  animal('crane', 1, [4, 6], [3, 4], 0),
  animal('frog', 1, [5, 7], [3, 4], 0),
  animal('dog', 1, [9, 12], [1, 2], 1),
  animal('fish', 0, [2, 3], [2, 3], 1),
  animal('butterfly', 1, [2, 4], [2, 3], 1),
  animal('fox', 1, [3, 5], [2, 3], 1),
  animal('rabbit', 1, [3, 5], [1, 2], 1),
  animal('snail', 1, [5, 7], [1, 2], 1),
  animal('wasp', 1, [1, 2], [6, 8], 1),
  animal('hedgehog', 1, [6, 8], [4, 6], 1),
  animal('swan', 2, [7, 9], [5, 7], 1),
  animal('turtle', 2, [12, 15], [5, 7], 1),
  animal('penguin', 2, [6, 8], [2, 3], 2),
  animal('owl', 2, [4, 6], [2, 4], 2),
  animal('peacock', 2, [5, 7], [2, 3], 2),
  animal('whale', 3, [14, 18], [8, 11], 2),
  animal('dragon', 3, [10, 13], [5, 7], 2),
  trick('plane', 1, [5, 8], 'none', 0),
  trick('hat', 1, [6, 9], 'none', 0),
  trick('crease', 0, [1, 2], 'animal', 0),
  trick('tape', 1, [5, 8], 'animal', 1),
  trick('glue', 1, [3, 5], 'none', 1),
  trick('confetti', 1, [2, 3], 'none', 1),
  trick('unfold', 0, [1, 2], 'animal', 1),
  trick('letter', 1, [2, 3], 'none', 1),
  trick('press', 1, [1, 2], 'animal', 1),
  trick('carbon', 2, [0, 1], 'animal', 2),
  trick('parade', 2, [1, 1], 'none', 2),
  trick('spare', 0, [2, 3], 'none', 1, true),
  trick('gold', 1, [6, 9], 'none', 1, true),
  trick('weight', 2, [1, 1], 'none', 2, true),
  trick('soggy', 1, [0, 0], 'none', 3, true),
];

const table: TableDef = {
  cards,
  duel: {
    heart: 40, picks: 5, firstFolds: 2, secondGuard: 2, secondSpare: false, wear: 7,
    start: ['crane', 'crane', 'frog', 'frog', 'dog', 'plane', 'hat', 'crease'],
  },
};
export default table;
