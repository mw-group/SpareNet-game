// The sixteen yards and the twelve endings. m: the player's guests, going up; g: the neighbour's, going down.
import { copy, read, type Side, type State } from './rules';

/** `sees`: how many moves the neighbour looks ahead; `slips`: how often he asks just anybody. Fixed, whoever plays. */
export interface House { rows: string; deck: number[]; sees: number; slips: number }
export const HOUSES: House[] = [
  { rows: 'ggg/.../.../mmm', deck: [1, 2], sees: 1, slips: 0.95 },
  { rows: 'ggg/.../.../.../mmm', deck: [1, 2, 3], sees: 1, slips: 0.9 },
  { rows: 'ggg/.../.#./.../mmm', deck: [1, 2, 3], sees: 1, slips: 0.8 },
  { rows: 'g.gg/..../.~~./..../mm.m', deck: [1, 2, 3], sees: 1, slips: 0.7 },
  { rows: 'gg/../../~./../../mm', deck: [1, 2, 3], sees: 1, slips: 0.6 },
  { rows: 'gg.g/..g./..../..../.m../m.mm', deck: [1, 2, 3], sees: 1, slips: 0.35 },
  { rows: 'gg.gg/...../...../...../mm.mm', deck: [1, 2, 3, 4], sees: 1, slips: 0.35 },
  { rows: 'gggg/..../.#../..#./..../mmmm', deck: [1, 2, 3], sees: 2, slips: 0.3 },
  { rows: '.g.g./...../..~../m.m.m/...../.....', deck: [1, 2, 3], sees: 2, slips: 0.3 },
  { rows: 'gggg/..../~..~/..../~..~/..../mmmm', deck: [2, 3, 4], sees: 2, slips: 0.2 },
  { rows: 'g.g.g/.#.../..~../...#./...../m.m.m', deck: [1, 2, 3], sees: 2, slips: 0.3 },
  { rows: 'ggg./..../.~../..~./..../.mmm', deck: [1, 1, 2], sees: 2, slips: 0.2 },
  { rows: 'gg.gg/...../#..#./...../.#..#/...../mm.mm', deck: [1, 2, 3, 4], sees: 3, slips: 0.2 },
  { rows: 'gggg/~.~./.~.~/~.~./.~.~/mmmm', deck: [1, 2, 3], sees: 2, slips: 0.2 },
  { rows: 'g.g.g/...../..#../..#../..#../...../m.m.m', deck: [1, 2, 3, 4], sees: 2, slips: 0.2 },
  { rows: 'gg.gg/...../.~#~./...../.~#~./...../mm.mm', deck: [1, 2, 3, 4], sees: 2, slips: 0.1 },
];
export const open = (n: number, first: Side = 0): State => read(HOUSES[n].rows, HOUSES[n].deck, first);

/** Where the player's own mat may lie: free places of the middle row, the one nearer his door when there are two. */
export function matPlaces(s: State): number[] {
  const { w, h, floor } = s.yard, y = Math.floor(h / 2), out: number[] = [];
  for (let x = 0; x < w; x++) { const p = y * w + x; if (floor[p] === '.' && !s.at[0].includes(p) && !s.at[1].includes(p)) out.push(p); }
  return out;
}
export function withMat(s: State, p: number): State { const t = copy(s); t.yard = { ...s.yard, floor: s.yard.floor.slice(0, p) + '~' + s.yard.floor.slice(p + 1) }; return t; }

/** Only one first move wins each of these. */
const ENDS: [rows: string, mine: number[], theirs: number[]][] = [
  ['mm.#/..g#/..../~...', [1, 3], [2, 3]], ['mmg./..../#.../~...', [1, 2], [1, 2]], ['..mm/.g#~/..../...~/...#', [1, 2, 3], [1]],
  ['.#../g..~/.#../..gm', [1, 2], [1, 2]], ['.gm/.../g../.m.', [2, 3], [3]], ['..#/g#./.../.../.mg', [1, 2, 3], [1, 2]],
  ['#../gg./..m/..m', [1, 2], [2, 3]], ['mg~/.../..m/.g~', [3], [1, 2, 3]], ['.../.gg/m../..m', [1, 2, 3], [2, 3]],
  ['gg./.../.../m.m', [1], [3]], ['gg./..#/m../m..', [1, 2, 3], [1, 2, 3]], ['gg./..~/.#m/.m.', [2], [1, 2, 3]],
];
export const ENDINGS = ENDS.length;
export function ending(n: number): State { const s = read(ENDS[n][0], [1, 2, 3]); s.hand = [[...ENDS[n][1]], [...ENDS[n][2]]]; return s; }
