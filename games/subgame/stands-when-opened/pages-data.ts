// The twelve pages of the story, three to a book, and the sheet of paper each book is cut from.
import type { Page, Piece } from './fold';
const S = (i: number, n: number) => ({ k: 'show', i, n }) as const, F = (i: number, j: number) => ({ k: 'front', i, j }) as const, H = (i: number, lo: number, hi: number) => ({ k: 'hide', i, lo, hi }) as const;
export const STORY: Page[] = [
  { pieces: [['house', 1, 1]], rules: [S(0, 6)], best: [[1, 6]], start: [[7, 4]] },
  { pieces: [['house', 0, 0], ['tree', 0, 1]], rules: [S(1, 3), F(1, 0), S(0, 4)], best: [[1, 6], [3, 3]], start: [[5, 3], [3, 5]] },
  { pieces: [['hill', 0, 2], ['meadow', 0, 2], ['ridge', 0, 2]], rules: [S(1, 2), S(2, 2), S(0, 2)], best: [[1, 4], [6, 2], [2, 2]], start: [[5, 3], [7, 3], [9, 3]] },
  { pieces: [['tower', 1, 1], ['bridge', 0, 2]], rules: [S(1, 2), S(0, 5)], best: [[1, 6], [3, 2]], start: [[6, 4], [3, 4]] },
  { pieces: [['wave', 0, 2], ['boat', 1, 1], ['farsea', 0, 2]], rules: [S(1, 3), F(0, 1), S(0, 2), F(1, 2), S(2, 1)], best: [[6, 2], [2, 3], [1, 4]], start: [[3, 4], [5, 3], [8, 2]] },
  { pieces: [['wolf', 1, 1], ['door', 0, 2]], rules: [S(1, 5), H(0, 30, 60)], best: [[1, 3], [2, 5]], start: [[6, 4], [3, 4]] },
  { pieces: [['wall', 0, 2], ['turret', 0, 0], ['turret', 2, 2], ['keep', 1, 1]], rules: [S(0, 2), F(0, 1), F(0, 2), S(1, 3), S(2, 3), S(3, 5)], best: [[5, 2], [1, 3], [1, 3], [1, 5]], start: [[3, 4], [6, 3], [6, 3], [8, 3]] },
  { pieces: [['moon', 1, 1], ['hill', 0, 2], ['snow', 0, 2]], rules: [S(1, 2), F(1, 0), S(2, 2), S(0, 2), { k: 'higher', i: 0, j: 1, n: 3 }], best: [[1, 5], [4, 2], [2, 3]], start: [[7, 3], [3, 4], [5, 4]] },
  { pieces: [['child', 1, 1], ['cabin', 0, 1], ['inn', 1, 2]], rules: [S(1, 3), S(2, 3), H(0, 40, 75)], best: [[1, 4], [2, 5], [4, 3]], start: [[6, 3], [3, 4], [5, 5]] },
  { pieces: [['stage', 0, 2], ['curtain', 0, 0], ['curtain', 2, 2], ['scene', 0, 2]], rules: [S(0, 1), F(0, 1), F(0, 2), S(1, 4), S(2, 4), F(1, 3), S(3, 2)], best: [[4, 1], [2, 4], [2, 4], [1, 6]], start: [[3, 3], [6, 4], [6, 4], [8, 3]] },
  { pieces: [['wave', 0, 2], ['whale', 1, 1], ['farsea', 0, 2], ['swell', 0, 2]], rules: [S(0, 1), F(0, 1), S(2, 2), S(3, 2), H(1, 20, 50)], best: [[5, 1], [1, 3], [2, 4], [3, 2]], start: [[4, 3], [8, 3], [3, 4], [6, 3]] },
  { pieces: [['wall', 0, 2], ['turret', 0, 0], ['turret', 2, 2], ['gate', 1, 1], ['wicket', 1, 1]], rules: [S(0, 2), F(0, 1), F(0, 2), S(1, 3), S(2, 3), S(3, 3), F(3, 4), H(4, 30, 65)], best: [[5, 2], [1, 3], [1, 3], [2, 4], [1, 3]], start: [[3, 4], [6, 3], [6, 3], [7, 4], [4, 4]] },
];
export const SHEET = [44, 50, 70, 90], OWN_SHEET = 24;
export const lay = (n: number, at: [number, number][]): Piece[] => STORY[n].pieces.map(([id, from, to], i) => ({ id, from, to, d: at[i][0], h: at[i][1] }));
