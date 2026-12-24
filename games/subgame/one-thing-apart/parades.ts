// One Thing Apart, the 28 parades of the seven streets, mixed as they stand in the square.
// 'tunes' counts the orders that sound different, 'sure' names pairs that stand together in every one of them, 'way' is one order.
// check.mjs proves all of it.
import { man, type Parade } from './rules';

export interface Round { men: string; first: number; last: number; ring: boolean; tunes: number; sure: string; way: string }
export const PARADES: Round[] = [
  { men: '2222 2022 2112 2122', first: -1, last: -1, ring: false, tunes: 2, sure: '2-3 0-1', way: '2 3 0 1' },
  { men: '2022 2202 2122 2212 2222', first: -1, last: -1, ring: false, tunes: 4, sure: '2-0 3-1', way: '2 0 4 3 1' },
  { men: '2012 1102 1002 1122 2002 1022', first: -1, last: -1, ring: false, tunes: 2, sure: '5-3 3-1 2-4 4-0', way: '5 3 1 2 4 0' },
  { men: '2202 2012 2212 2002 2112 1002', first: -1, last: -1, ring: false, tunes: 3, sure: '5-3 1-4 2-0', way: '5 3 1 4 2 0' },
  { men: '0112 1122 2122 1112 0012 2112 0122', first: 6, last: -1, ring: false, tunes: 2, sure: '1-2 5-3 0-4', way: '6 1 2 5 3 0 4' },
  { men: '1002 1212 2202 1022 2212 1202 0202', first: -1, last: -1, ring: false, tunes: 2, sure: '6-2 2-4 4-1 5-0 0-3', way: '6 2 4 1 5 0 3' },
  { men: '1002 2102 2002 1022 2202 1212 1012 2022', first: 4, last: -1, ring: false, tunes: 1, sure: '4-1 1-2 2-7 7-3 3-0 0-6 6-5', way: '4 1 2 7 3 0 6 5' },
  { men: '1022 2222 0222 0012 1222 2012 1012 0022', first: -1, last: -1, ring: true, tunes: 1, sure: '1-2 1-4 2-7 7-3 3-5 5-6 6-0 0-4', way: '1 2 7 3 5 6 0 4' },
  { men: '0102 2112 2102 2212 1212 2012 2002 2222 2022', first: 0, last: -1, ring: false, tunes: 1, sure: '0-2 2-1 1-5 5-6 6-8 8-7 7-3 3-4', way: '0 2 1 5 6 8 7 3 4' },
  { men: '0212 0022 0002 2012 1212 0012 0112 2002', first: -1, last: -1, ring: false, tunes: 2, sure: '1-2 2-7 7-3 5-6 6-0 0-4', way: '1 2 7 3 5 6 0 4' },
  { men: '1122 2202 1202 2102 1012 2002 1102 0202 1112', first: 5, last: 4, ring: false, tunes: 1, sure: '5-3 3-1 1-7 7-2 2-6 6-0 0-8 8-4', way: '5 3 1 7 2 6 0 8 4' },
  { men: '0221 2121 2221 0121 1121 2120 1120 2220 0120 2122', first: -1, last: -1, ring: true, tunes: 1, sure: '6-4 6-8 4-1 1-9 9-5 5-7 7-2 2-0 0-3 3-8', way: '6 4 1 9 5 7 2 0 3 8' },
  { men: '2222 0122 2122 1102 1112 2002 2022 2102 0102 1122', first: 9, last: 5, ring: false, tunes: 1, sure: '9-4 4-3 3-7 7-8 8-1 1-2 2-0 0-6 6-5', way: '9 4 3 7 8 1 2 0 6 5' },
  { men: '1212 2021 2012 2201 1012 2112 2022 2212 2211 2122', first: -1, last: -1, ring: false, tunes: 1, sure: '3-8 8-7 7-0 0-4 4-2 2-5 5-9 9-6 6-1', way: '3 8 7 0 4 2 5 9 6 1' },
  { men: '0022 1002 1222 2022 1022 1202 2002 1122 1000 0002 2012', first: 0, last: -1, ring: false, tunes: 1, sure: '0-9 9-6 6-10 10-3 3-4 4-7 7-2 2-5 5-1 1-8', way: '0 9 6 10 3 4 7 2 5 1 8' },
  { men: '2112 2100 0112 2010 2110 2102 0212 2111 1202 2120 2011 1102', first: -1, last: -1, ring: false, tunes: 1, sure: '8-11 11-5 5-1 1-9 9-4 4-3 3-10 10-7 7-0 0-2 2-6', way: '8 11 5 1 9 4 3 10 7 0 2 6' },
  { men: '0210 2200 0220 1000 0000 2210 0221 1210 1010 0200 1200 2010', first: 8, last: 6, ring: false, tunes: 1, sure: '8-11 11-5 5-1 1-9 9-4 4-3 3-10 10-7 7-0 0-2 2-6', way: '8 11 5 1 9 4 3 10 7 0 2 6' },
  { men: '1210 2101 2220 1200 2110 2020 0200 2100 2210 1020 1220 2010 2200 2111', first: 1, last: 13, ring: false, tunes: 2, sure: '1-7 7-12 12-6 6-3 3-0 8-2 10-9 9-5 11-4 4-13', way: '1 7 12 6 3 0 8 2 10 9 5 11 4 13' },
  { men: '1200 2222 2201 1202 2211 1201 2212 2221 0201 2202 2200 1212', first: -1, last: -1, ring: true, tunes: 2, sure: '11-6 11-3 4-7 7-1 9-10 2-8 8-5 5-0', way: '11 6 4 7 1 9 10 2 8 5 0 3' },
  { men: '2101 1020 1021 2110 2100 2010 1111 0100 1211 2020 2000 1201 2011 1001 1011 0020 0101 0110', first: -1, last: -1, ring: true, tunes: 1, sure: '8-11 8-6 11-13 13-2 2-1 1-15 15-9 9-10 10-4 4-0 0-16 16-7 7-17 17-3 3-5 5-12 12-14 14-6', way: '8 11 13 2 1 15 9 10 4 0 16 7 17 3 5 12 14 6' },
  { men: '2102 2212 2112 2120 0101 2122 0102 1101 1122 2110 2111 1112 1102', first: 8, last: -1, ring: false, tunes: 1, sure: '8-11 11-12 12-7 7-4 4-6 6-0 0-5 5-3 3-9 9-10 10-2 2-1', way: '8 11 12 7 4 6 0 5 3 9 10 2 1' },
  { men: '1121 2211 2021 2102 2121 2001 2201 2122 1111 2101 2111 2120 2221 2112', first: -1, last: -1, ring: true, tunes: 2, sure: '12-2 2-5 9-3 3-13 13-7 7-11 11-4 4-0 0-8 8-10 10-1', way: '6 12 2 5 9 3 13 7 11 4 0 8 10 1' },
  { men: '2000 2112 0002 0212 0222 0121 2012 0221 2010 0022 0122 0021 1002 0012 2002', first: 3, last: 1, ring: false, tunes: 2, sure: '3-4 10-5 7-11 9-13 13-2 2-12 12-14 14-0 0-8 8-6 6-1', way: '3 4 10 5 7 11 9 13 2 12 14 0 8 6 1' },
  { men: '1002 2200 1012 0202 1020 1200 0112 0201 0102 0200 2102 0110 0211 1000 1102 1022', first: -1, last: -1, ring: false, tunes: 1, sure: '12-7 7-3 3-9 9-1 1-5 5-13 13-4 4-15 15-2 2-0 0-14 14-10 10-8 8-6 6-11', way: '12 7 3 9 1 5 13 4 15 2 0 14 10 8 6 11' },
  { men: '0122 2221 0221 2211 0201 0120 0011 0222 2212 0112 0012 0211 0212 0121 0111 0022', first: -1, last: -1, ring: true, tunes: 4, sure: '8-12 8-3 7-15 0-5 5-13 13-14 6-11 11-4 4-2 2-1 1-3', way: '8 12 7 15 10 9 0 5 13 14 6 11 4 2 1 3' },
  { men: '1002 0122 0112 1212 1202 1210 1121 1022 2211 1112 1102 0211 1211 0212 1111 1122 1012 1222', first: 8, last: 6, ring: false, tunes: 23, sure: '8-11 13-2 2-1 1-15 3-5 5-12 14-6', way: '8 11 13 2 1 15 9 10 4 0 16 7 17 3 5 12 14 6' },
  { men: '0212 0002 0202 0012 0201 0210 1002 0022 0021 1210 1220 0221 0222 1200 2200 01021 0200', first: 4, last: 10, ring: false, tunes: 2, sure: '2-15 15-6 6-1 1-3 7-8 8-11 0-5 5-16 16-14 14-13 13-9 9-10', way: '4 2 15 6 1 3 7 8 11 12 0 5 16 14 13 9 10' },
  { men: '2212 0002 1102 2222 1100 2102 2110 2012 2112 0000 1202 0021 20220 1101 0001 1120 2122 1110 0110 1002', first: 18, last: 15, ring: false, tunes: 2, sure: '6-8 8-5 5-16 16-3 3-0 0-7 7-12 12-11 11-14 14-9 9-1 1-19 19-10 10-2 2-13 13-4', way: '18 17 6 8 5 16 3 0 7 12 11 14 9 1 19 10 2 13 4 15' },
];
export const paradeOf = (i: number): Parade => { const r = PARADES[i]; return { men: r.men.split(' ').map(man), first: r.first, last: r.last, ring: r.ring }; };
/** What the people at the kerb throw into the hat: every question to the shopkeeper costs a quarter, half always stays. */
export const pay = (i: number, asked: number): number => Math.round((10 + 3 * PARADES[i].men.split(' ').length) * Math.max(0.5, 1 - 0.25 * asked));
/** What a street costs before it is cleared; the first two are open. */
export const TOLLS = [0, 0, 90, 130, 175, 220, 265];
