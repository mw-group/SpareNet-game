// The twenty-eight mornings. People: 0 Bell, 1 Joe, 2 Otto, 3 Granny May, 4 Pip. Places: B bridge, K bakery, P post office, T clock tower, W well, F ferry.
// Rounds, meetings (person, person or b for the boat, place), pairs who had better not meet, most minutes late, the wish nobody wrote down, [ways that work, fewest minutes, ways that also give the unwritten wish], rain.
import { type Day, dayOf } from './walk';

export const COUNT: [number, number, number][] = [];
const d = (rounds: string, wish: string, avoid: string, max: number, blank: string, count: [number, number, number], rain = false): Day => { COUNT.push(count); return dayOf(rounds, wish, avoid, max, blank, rain); };
export const DAYS: Day[] = [
  d('KPB KBP', '01B', '', 2, '', [3, 1, 0]),
  d('BTPT KTKP', '01P', '', 3, '', [4, 1, 0]),
  d('TPTB KBTP', '01B', '', 3, '', [4, 2, 0]),
  d('BPKP PKBK TPK', '01P 01B', '', 3, '01K', [12, 2, 4]),
  d('TKPB BPBK KPTP', '01B 02T', '', 3, '12P', [10, 3, 2]),
  d('BTBK KBPB KTBP', '12B 02K', '', 3, '01B', [8, 2, 2]),
  d('KTBT PBKT PTPT', '01B', '02', 3, '01K', [8, 2, 2]),
  d('BTKT KBPB KPKP', '01K', '02', 3, '01B', [8, 3, 5]),
  d('BTBP TBPK KTBT', '12B', '02', 3, '01T', [7, 2, 2]),
  d('TWKP KPKW WPTKT', '12W 02K', '01', 4, '12P', [12, 3, 3]),
  d('WBWBP KWKPB PBTW', '01P 01W', '12', 4, '02W', [11, 3, 10]),
  d('KBTP WPTB BPWP', '12W 02B', '01', 4, '', [10, 3, 0]),
  d('PKWT TWKP PWPT', '01P 01W', '12', 5, '01T', [12, 3, 1], true),
  d('PKWB TPTWP WTWKB', '12T 12W', '01', 5, '02B', [13, 3, 6]),
  d('TPW PTW KPTW', '01T 01P', '12', 5, '02P', [10, 5, 5], true),
  d('WPBWT PKWPW WPTB TKPTP', '01W 01P', '13', 4, '02T', [30, 4, 11]),
  d('PBPK TBPKP TKPBK TKBTK', '02B 13K', '03', 4, '01B', [22, 4, 7]),
  d('BKPWT PBWT WBTWP TBPK', '23T 02B', '13', 4, '03K', [26, 4, 8]),
  d('FPKW KBPT KTFPT PFTWT', '01P 0bF', '02', 4, '23F', [20, 7, 4]),
  d('TBWTW BPBWF KFKFKB BTWFPT', '01W 01B 13P', '12', 5, '03W', [43, 6, 17]),
  d('FWBKP BTBW BKFPTF WPFP', '02B 3bF 0bF', '23', 5, '13W', [36, 6, 12]),
  d('FKBPB PKPT KBFPWF PKTW', '12K 12P 0bF', '02', 5, '13K', [36, 7, 10]),
  d('PFPFKW WKWBP FWKPB KWBTF', '13W 12W 02K', '23 03', 5, '12B', [26, 6, 10]),
  d('BKFBW KFBKFP PFPKW TPTFB', '13F 13B 23P', '02 12', 5, '13P', [22, 5, 7]),
  d('BWPBFW WPTFWF KPTPT WKBPF', '03B 23K 13P', '02 12', 5, '01F', [20, 6, 5]),
  d('FTFKBW FBPTPK WBKPWP FWBWP TKPWK', '03B 04T 12P 12K', '34', 4, '04W', [40, 6, 12]),
  d('PBKTKT PFKPKW PWBTB FWFK FKWTW', '14F 14K 14W 03K', '13', 4, '12W', [35, 6, 7]),
  d('WPKBF PBWB FPWKB FPFKB BFPT', '13P 01P 02W 2bF', '34', 4, '03F', [22, 7, 7]),
];
/** Spring, summer, autumn, winter: number of the first morning of each, and one past the last. */
export const SEASON = [0, 9, 15, 22, 28];
export const seasonOf = (i: number): number => SEASON.findIndex((v, k) => i >= v && i < SEASON[k + 1]);
