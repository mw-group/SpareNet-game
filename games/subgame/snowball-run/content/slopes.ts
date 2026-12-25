// The twelve slopes, kept by the platform and not in the game's files. ../levels.ts says what the letters mean and
// builds a slope from its row; node check-levels.mjs plays them all and looks whether the limits below are right.
import type { Plan } from '../levels';

const BIG: [number, number] = [1.55, 2];
const MIDDLE: [number, number] = [1.05, 1.4];
const SMALL: [number, number] = [0.5, 0.85];

/** `best` is what a good run brings; it comes from `node check-levels.mjs --tune`. */
const slopes: Plan[] = [
  { row: '- b s c F2 s r F1 c b', speed: 13, body: BIG, best: 350 },
  { row: '- s F2 c w b Fg r s F1 w b', speed: 13.5, body: SMALL, best: 490 },
  { row: '- x F2 c x Fg b x I2 r c x Fg b s F2', speed: 14, body: BIG, best: 500 },
  { row: '- s I2 r x Fg b s c F2 x I2 b w', speed: 14.5, body: SMALL, best: 470 },
  { row: '- x Fg r x I2 c x b Fg r x F2 c b x', speed: 15, body: MIDDLE, best: 540 },
  { row: '- s c F2 x I2 w b Fg r x c I1 x Fg F9 x', speed: 15, body: BIG, best: 700 },
  { row: '- x Fg r x I2 c x Fg b x c I2 r x Fg b s', speed: 15.5, body: BIG, best: 790 },
  { row: '- s F2 c I2 x b Fg r x I1 c x Fg c s I2 w', speed: 15.5, body: SMALL, best: 630 },
  { row: '- s I2 c x b Fg r x F2 I2 r x Fg b x I2 c x', speed: 16, body: MIDDLE, best: 660 },
  { row: '- x Fg b x I2 r c x Fg r x F2 I2 x b Fg F9 x I2 x', speed: 16.5, body: SMALL, best: 1000 },
  { row: '- s F2 I2 r x b Fg x c I2 r x Fg F9 b x I2 c r x Fg s', speed: 17, body: BIG, best: 1010 },
  { row: '- x I2 c x b Fg r x I2 F2 x Fg b r x c I2 x F9 Fg r x I2 x', speed: 17.5, body: MIDDLE, best: 930 },
];
export default slopes;

/** The choice of slopes shows the stars of each: points for the second and the third one. */
export const index = slopes.map((p) => ({ marks: [Math.ceil(p.best * 0.6), Math.ceil(p.best * 0.88)] }));

/** The most points a piece can bring: everything in it is taken and broken. */
const worth = (piece: string): number => piece[0] === 'c' ? 60 : piece[0] === 'b' ? 90
  : piece[0] === 'F' || piece[0] === 'I' ? (piece[0] === 'F' ? 50 : 100) + (piece[1] === 'g' ? 150 : Number(piece[1]) * 10) : 0;
const LONG: Record<string, number> = { '-': 6, x: 25, s: 25, w: 25, F: 10, I: 10, c: 24, b: 30, r: 25 };
/** One slope at a time: the next one leaves the platform only when it is open. */
export const batch = 1;

/** Nobody gets down faster than the slope runs; half of that time leaves room for a clock that is off. */
export const limits = slopes.map((p) => {
  const row = p.row.split(' '), long = row.reduce((a, piece) => a + LONG[piece[0]] + p.speed * 0.75, 18);
  return { score: row.reduce((a, piece) => a + worth(piece), 150), seconds: Math.floor(long / p.speed / 2), rank: 'sum' };
});
