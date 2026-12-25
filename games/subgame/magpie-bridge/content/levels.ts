// Magpie Bridge, the 15 stages. The platform keeps them; they are not in the game.
import type { Level } from '../rules';

/** The shapes in the order of rules.ts. */
const PAIR = 0, KITE = 1, LINE = 2, NEST = 3, WINGS = 4, SLOPE = 5, BOAT = 6, CROSS = 7;
const SMALL = [PAIR, KITE, NEST, WINGS];
const MOST = [PAIR, KITE, LINE, NEST, WINGS, SLOPE];
const ALL = [PAIR, KITE, LINE, NEST, WINGS, SLOPE, BOAT, CROSS];

const levels: Level[] = [
  { bridges: 2, colors: 2, shapes: [PAIR, LINE, NEST], pace: 0.9, mixed: 0, par: [12, 18], tip: 'tip1' },
  { bridges: 3, colors: 2, shapes: [PAIR, KITE, WINGS], pace: 0.85, mixed: 0, par: [16, 22], tip: 'tip2' },
  { bridges: 3, colors: 3, shapes: SMALL, pace: 0.8, mixed: 0, par: [24, 32], tip: 'tip3' },
  { bridges: 2, colors: 2, shapes: MOST, pace: 0.8, mixed: 0, par: [16, 24], clouds: ['##....##'], tip: 'tip4' },
  { bridges: 4, colors: 3, shapes: MOST, pace: 0.75, mixed: 0, par: [28, 38], tip: 'tip5' },
  { bridges: 4, colors: 3, shapes: ALL, pace: 0.7, mixed: 0.2, par: [28, 38], tip: 'tip6' },
  { bridges: 3, colors: 3, shapes: MOST, pace: 0.7, mixed: 0.2, par: [28, 38], clouds: ['#..##..#', '#..##..#'] },
  { bridges: 5, colors: 3, shapes: ALL, pace: 0.65, mixed: 0.3, par: [32, 44] },
  { bridges: 3, colors: 3, shapes: ALL, pace: 0.62, mixed: 0.3, par: [32, 44], clouds: ['#......#', '##....##', '###..###'] },
  { bridges: 6, colors: 3, shapes: ALL, pace: 0.58, mixed: 0.4, par: [38, 52] },
  { bridges: 2, colors: 4, shapes: MOST, pace: 0.65, mixed: 0, par: [22, 32], tip: 'tip7' },
  { bridges: 3, colors: 3, shapes: ALL, pace: 0.55, mixed: 0.4, par: [32, 46], clouds: ['#......#', '##.##.##', '##.##.##'] },
  { bridges: 3, colors: 4, shapes: MOST, pace: 0.6, mixed: 0, par: [28, 40] },
  { bridges: 8, colors: 3, shapes: ALL, pace: 0.5, mixed: 0.4, par: [44, 60], clouds: ['########'] },
  { bridges: 4, colors: 4, shapes: MOST, pace: 0.55, mixed: 0, par: [34, 48] },
];
export default levels;

/** check-levels.mjs shows how far below this good games stay. Stages do not count for the ranking, only the endless river does. */
export const limits = levels.map((l) => ({ score: 3000 * l.bridges + 3000, seconds: l.bridges * 1.5 }));
