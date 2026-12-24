// The eight nights, and the same eight colder with a fire. Clearings are laid out by chance and kept only when solve.ts finds a way.
import type { Kind } from './rules';

const K: Record<string, Kind> = { r: 'hare', t: 'tanuki', d: 'deer', o: 'owl', h: 'hog', s: 'sheep', b: 'bear' };
export interface Clearing { who: Kind[]; w: number; h: number; more: number; cold: number }
/** "rrt 5x5 +2 c2": two hares and a tanuki on five by five, two darts more than needed, two degrees cold. */
const night = (...rows: string[]): Clearing[] => rows.map((r) => { const m = /^(\w+) (\d)x(\d) \+(\d) c(\d)$/.exec(r)!; return { who: [...m[1]].map((c) => K[c]), w: +m[2], h: +m[3], more: +m[4], cold: +m[5] }; });
export const NIGHTS: Clearing[][] = [
  night('rr 5x4 +4 c0', 'rrr 5x4 +3 c0', 'rrrr 5x4 +3 c1', 'rrrt 5x5 +3 c2'), night('rrrt 5x5 +2 c2', 'rrtt 5x5 +2 c2', 'rrrr 5x5 +2 c3', 'rrrtt 7x6 +2 c2'), night('rrd 5x5 +2 c2', 'rrrd 5x5 +2 c2', 'rrtd 5x5 +2 c3', 'rrrdt 7x6 +2 c3'),
  night('rrst 5x5 +2 c2', 'rrrst 7x6 +2 c2', 'srrd 5x5 +2 c3', 'rrstt 7x6 +2 c3', 'ssrrrt 7x6 +3 c3'), night('rrh 5x5 +2 c2', 'rhht 7x6 +2 c3', 'rrhsd 7x6 +2 c3', 'rhhrt 7x6 +3 c3', 'rrths 7x6 +3 c4'),
  night('rrot 7x6 +2 c2', 'oorr 7x6 +2 c3', 'rrohs 7x6 +2 c3', 'rrodt 7x6 +3 c3', 'rrdso 7x6 +3 c4'), night('brrr 7x6 +2 c3', 'brrt 7x6 +2 c3', 'brth 7x6 +2 c4', 'brths 7x6 +3 c3', 'brrso 7x6 +3 c4'),
  night('rrtso 7x6 +2 c1', 'brrhs 7x6 +3 c3', 'rrdds 7x6 +3 c3', 'rrrsth 7x6 +3 c3', 'brrtso 7x6 +3 c4'),
];
export const COLDER = 2;
export const clearing = (night: number, i: number): Clearing => { const c = NIGHTS[night % 8][i]; return night < 8 ? c : { ...c, cold: c.cold + COLDER }; };
/** Moon sweets for a clearing, the first time only. Together 74. */
export const PILLOW = 5;
