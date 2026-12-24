// The fifteen yards: what lies where, who comes. The laid-out yards of the six-shot book are in puzzles.ts.
import type { Kind, Sign } from './rules';

export type Lying = [Kind, number, (0 | 1)?];
export interface YardPlan {
  machines: Partial<Record<Kind, number>>;
  /** The kind this yard introduces; its first one comes alone. */
  fresh?: Kind;
  /** Side of the first wave. */
  side: Sign;
  /** Scrap: kind, place, 1 when it hangs on a crane. */
  scrap: Lying[];
  /** Magnet towers: place and second. */
  towers?: [number, number][];
  belt?: boolean; dark?: boolean;
  /** Second star: points of one crash. Third star: most shots. */
  hardest: number; shots: number;
}
/** A laid-out yard: at most six shots. `best` is the fewest the search program needed. */
export interface Puzzle { things: Lying[]; best: number }

const line = (kind: Kind, ...at: number[]): Lying[] => at.map((x) => [kind, x]);
const hung = (...at: number[]): Lying[] => at.map((x) => ['car', x, 1]);

export const YARDS: YardPlan[] = [
  { machines: { dog: 16 }, side: -1, hardest: 9, shots: 70, scrap: [...line('engine', -220, 330), ...line('barrel', 180), ...hung(-390)] },
  { machines: { dog: 12, drum: 6 }, fresh: 'drum', side: 1, hardest: 13, shots: 78, scrap: [...line('barrel', -160, -215, -270, -325, -380, 170, 225, 280), ...line('engine', 430, 510)] },
  { machines: { dog: 9, drum: 9 }, side: -1, hardest: 14, shots: 92, scrap: [...line('car', -280), ...line('engine', 180, 300, 450)] },
  { machines: { dog: 8, drum: 8, dozer: 2 }, fresh: 'dozer', side: 1, hardest: 19, shots: 104, scrap: [...line('engine', -190, -470, 200, 480), ...line('pipe', 330), ...hung(-330, 270, 420)] },
  { machines: { dog: 9, press: 1 }, fresh: 'press', side: -1, hardest: 24, shots: 66, scrap: [...line('engine', -160, -260, -380, -500, 120, 190, 250), ...hung(170)] },
  { machines: { dog: 11, drum: 10, rubber: 6 }, fresh: 'rubber', side: 1, hardest: 20, shots: 112, scrap: [...line('pipe', -200, -430), ...line('engine', 160, 290, 480), ...line('barrel', 220, 360, 420), ...hung(330)] },
  { machines: { dog: 10, drum: 8, rubber: 6, plusbot: 4 }, fresh: 'plusbot', side: 1, hardest: 19, shots: 106, scrap: [...line('engine', -150, -250, -360, -480), ...line('barrel', 160, 240, 330, 440), ...hung(-300)] },
  { machines: { dog: 6, drum: 6, dozer: 2, plusbot: 6, rat: 6 }, fresh: 'rat', side: -1, hardest: 22, shots: 114, scrap: [...line('engine', -170, -300, -460, 170, 310, 470), ...line('pipe', -230), ...hung(390)] },
  { machines: { drum: 8, rubber: 6, dozer: 2, plusbot: 5 }, side: 1, towers: [[330, 25]], hardest: 26, shots: 106, scrap: [...line('engine', -130, -220, -310, -400, -500, 200), ...line('cube', 480)] },
  { machines: { dog: 10, rat: 5, crane: 1 }, fresh: 'crane', side: -1, hardest: 33, shots: 86, scrap: [...line('car', -200, 200), ...line('engine', -130, -470, 130, 470)] },
  { machines: { drum: 8, rubber: 8, dozer: 3, plusbot: 6, rat: 8 }, side: 1, belt: true, hardest: 23, shots: 110, scrap: [...line('barrel', -400, 40), ...line('engine', -200), ...line('car', 260)] },
  { machines: { drum: 8, plusbot: 8, dozer: 4 }, side: -1, towers: [[-330, 25], [330, 26]], hardest: 26, shots: 120, scrap: [...line('engine', -150, -230, -400, -500, 150, 230, 400, 500), ...line('pipe', 300, 450), ...hung(90)] },
  { machines: { drum: 10, dog: 2, rubber: 8, plusbot: 6, rat: 5, truck: 2 }, fresh: 'truck', side: 1, hardest: 27, shots: 138, scrap: [...line('engine', -230), ...line('barrel', 180, 420), ...line('cube', 300), ...hung(380)] },
  { machines: { dozer: 5, drum: 6, plusbot: 8, truck: 1 }, side: -1, dark: true, towers: [[300, 27], [-300, 60]], hardest: 38, shots: 132, scrap: [...line('engine', -140, -240, -400, -500, 250, 380), ...line('car', -320), ...line('pipe', 180, 460), ...hung(-200)] },
  { machines: { rat: 8, dog: 8, coil: 1 }, fresh: 'coil', side: -1, hardest: 36, shots: 126, scrap: [...line('car', -330, -180), ...line('cube', -80), ...line('engine', 80, 130, 290, 420, 560), ...line('pipe', 160), ...hung(-410, 290)] },
];
