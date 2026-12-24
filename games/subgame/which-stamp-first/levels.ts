// Which Stamp Went First, the 24 samples of the book, taken from prompts-100/stamps-0113.md. check.mjs proves them all.
import type { Sample } from './rules';

/** The hand (number of the shape and colour), one way to stamp it (number in the hand, column, row; from first to last), and whether there is no other way. */
const RAW: [string, string, boolean][] = [
  ['1r 4b', '032 112', true],
  ['1r 0r', '033 113', false],
  ['5b 2g 3r', '233 021 153', true],
  ['2r 1r 0b', '111 250 012', true],
  ['3r 2b 0r', '233 162 055', true],
  ['5g 4b 0r 6r', '205 131 012 302', true],
  ['2b 7b 0r 3r', '204 115 324 043', true],
  ['2r 7b 3r 1r 0b', '030 414 200 115', false],
  ['6b 3r 11b 9b 10r 8r', '436 355 540 001 131 243', false],
  ['5b 1b 8r 0r 2g', '302 015 410 243 100', true],
  ['0b 2r 4b 5r 6r', '415 004 140 222 302', false],
  ['1r 3r 0r 7b 5b', '234 344 132 430 005', true],
  ['5b 10g 2r 1b 8g 11r 3r', '654 014 441 511 313 126 253', true],
  ['4r 2r 8r 7b 1b 6r', '032 426 241 340 535', false],
  ['4r 6g 8g 9b 1b 10r', '525 320 102 012 413 244', false],
  ['4r 9r 5b 2g 10r 3b 6b 7g', '152 205 734 410 554 360 001 603', false],
  ['6r 8r 7r 1r', '132 200 013 300', false],
  ['3b 9g 1r 4r 0g 2b 11r', '200 031 120 323 520 404', false],
  ['3b 6r 1b 10r 7r 0b 5r', '322 512 441 010 133 231', false],
  ['1r 3r 0b 4g 10r 8b', '016 231 344 434 543', false],
  ['10r 1g 11b 7r 10b 9g 4g 9b 11r', '302 723 504 830 213 135 020 414 640', false],
  ['11b 8r 1r 4r 0b 7b 6r', '644 422 323 510 221 041 113', false],
  ['8g 11g 9r 3r 10b 0b 4b 6r', '203 551 032 335 406 142 715 640', false],
  ['3b 4b 0g 9r 5r 2r 1r 6g', '553 055 724 635 104 223 342', false],
];
export const SAMPLES: Sample[] = RAW.map(([h, w]) => { const way = w.split(' ').map((t) => ({ i: +t[0], x: +t[1], y: +t[2] })); return { hand: h.split(' ').map((t) => ({ shape: parseInt(t), color: 'rbg'.indexOf(t.slice(-1)) })), way: way, need: way.length }; });
export const ONLY: boolean[] = RAW.map((r) => r[2]);
/** What the next lifted corner costs: eight in the whole book. */
export const LIFTS = [5, 5, 6, 6, 6, 7, 7, 8];
