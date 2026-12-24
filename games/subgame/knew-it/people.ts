// The fifteen across the table and the forty-two who only pass by.
import type { Guess, Person, Play, Table } from './rules';

const table = (w: number, h: number, slips = 1, holes: number[] = [], row = 4): Table => ({ w: w, h: h, holes: holes, row: row, slips: slips });
const who = (t: Table, play: Play, guess: Guess, real: number, patience = 1): Person => ({ table: t, play: play, guess: guess, real: real, patience: patience });
export const PEOPLE: Person[] = [
  who(table(4, 4, 1, [], 3), 'best', 'best', 0, 2),
  who(table(5, 5), 'best', 'middle', 0, 2),
  who(table(5, 5), 'best', 'near', 0.2),
  who(table(5, 5, 1, [0, 24]), 'best', 'cross', 0.35),
  who(table(6, 6), 'second', 'second', 0.4),
  who(table(5, 5, 1, [12]), 'inner', 'best', 0.3),
  who(table(6, 5), 'turns', 'best', 0.4),
  who(table(6, 6), 'best', 'best', 0.6),
  who(table(5, 5), 'best', 'best', 0.45),
  who(table(8, 4, 2), 'cycle', 'cycle', 0.35),
  who(table(6, 6, 2), 'shy', 'best', 0.35),
  who(table(6, 6, 1, [14, 21]), 'mirror', 'best', 0.5),
  who(table(6, 6, 3), 'turns', 'best', 0.35),
  who(table(6, 6, 2, [7, 28]), 'cycle', 'cycle', 0.4),
  who(table(6, 6), 'calm', 'calm', 1),
];
export const PLAYS: Play[] = ['best', 'inner', 'turns', 'shy', 'second', 'mirror', 'cycle'], GUESSES: Guess[] = ['best', 'middle', 'near', 'cross', 'second', 'cycle'];
/** Passer-by n: one way to set and one way to write. */
export const passer = (n: number): Person => who(table(6, 6), PLAYS[n % 7], GUESSES[Math.floor(n / 7)], 0.3);
export const PASSERS = 42;
