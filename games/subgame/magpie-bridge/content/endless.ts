// Magpie Bridge, the numbers of the endless river. The platform keeps them; they are not in the game.
// A list of one entry, because the best score of the river goes to the ranking as the result of that entry.
import type { Endless } from '../rules';

/** The shapes in the order of rules.ts. */
const PAIR = 0, KITE = 1, LINE = 2, NEST = 3, WINGS = 4, SLOPE = 5, BOAT = 6, CROSS = 7;

const river: Endless[] = [{
  every: 4, colors: [3, 4, 16], pace: [0.75, 0.88, 0.12], mixed: [0.07, 0.35],
  shapes: [[PAIR, KITE, LINE, NEST, WINGS, SLOPE], [PAIR, KITE, LINE, NEST, WINGS, SLOPE, BOAT, CROSS]],
}];
export default river;
export const open = 'all';

/** Far above what the program of check-levels.mjs gets, which places every piece without hurry. */
export const limits = { score: 2_000_000, seconds: 3, rank: 2_000_000 };
