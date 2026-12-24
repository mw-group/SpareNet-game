// Just Warm Enough, the 24 tables. 'way' is one way to do it, places counted from 0, two digits a pour: from and to.
import { setTable, type Table } from './rules';

export interface Round { text: string; wants: number[]; spare: boolean; way: string; guests: string[] }
const T = (text: string, wants: string, way: string, guests: string, spare = false): Round => ({ text: text, wants: wants.split(' ').map(Number), spare: spare, guests: guests.split(' '), way: way.replace(/\d/g, (d) => String(+d - 1)).replace(/ /g, '') });

export const TABLES: Round[] = [
  T('96 40', '68', '12', 'penguin'),
  T('40 16 40', '34', '12 23', 'lizard'),
  T('- 96/16 40', '62', '34 24', 'hedgehog'),
  T('96 16/80 96', '72', '12 34 24', 'penguin'),
  T('8 40 72', '48', '12 23', 'cat', true),
  T('- 40 40/40 8 -', '32', '32 25 45', 'lizard'),
  T('- 64 64/16 64 16', '46', '23 45 56 36', 'snail'),
  T('40 32 8/24 48 -', '33', '12 25 45', 'bear', true),
  T('88 56 40/0 56 -', '44 52', '14 32 25', 'duck drake'),
  T('80 8 56/56 88 0', '44 50', '12 36 45 56', 'lizard cat'),
  T('- 48 64/40 80 8s', '49', '23 45 56 63', 'bear'),
  T('40 80 88s/64 88 16', '60', '12 32 45 65 25', 'hedgehog'),
  T('40t 64 88/96 88 16t/- - -', '59 52', '36 45 52 21', 'duck drake'),
  T('16s 96 72/72 88 32', '57 52', '25 36 54 41', 'hedgehog snail'),
  T('32 80 -/72 88 0/8 - 24', '55', '25 54 14', 'penguin', true),
  T('24 48 -/80 - 96/80 16i 88', '58 54', '21 69 74 14 89', 'hedgehog cat'),
  T('8 32t -/8 64 40/88 48i 64t', '38 50', '12 69 74 45 52 89', 'duck drake'),
  T('8 88 64/96 16t -/8t 8 80', '43 44', '41 12 25 89', 'lizard snail', true),
  T('64s 16 56/0 8 16/- 72 56', '40 36 53', '23 41 56 69 89', 'bear lizard penguin'),
  T('56 - 72/72 96 56/8 32s 56', '39 50', '54 14 47 89 69', 'snail cat', true),
  T('- 32 40/48 8 24/48 72 16', '36 31 60', '23 78 96 65 45', 'bear lizard hedgehog'),
  T('24i 96 16/88 16 -/- 40 88', '52', '14 32 98 85 25 45', 'whale'),
  T('- 40 80s/40i 88 32/40 56 24', '51 52', '54 47 78 96 63 32', 'penguin whale'),
  T('16i 96 24/80 0s 64t/- 72 16t', '44 36', '21 14 36 45 58 89', 'whale bear'),
];
export const tableOf = (i: number): Table => setTable(TABLES[i].text, TABLES[i].wants, TABLES[i].spare);
/** Tips for a table, in five parts; each wrong serving costs one, two always stay. */
export const tip = (i: number, parts: number): number => Math.round((20 + 4 * i) * parts / 5);
export const WARES: [string, number][] = [['ladle', 115], ['slate', 170], ['tray', 230], ['ruler', 285], ['shadow', 340]];
