// The town as a clockwork: who is where at every half hour, who takes an umbrella, who puts it down. No drawing, no chance.
// check.mjs walks through everything that can be done in every chapter.

/** Sun, cloud, rain. */
export type Sky = 's' | 'c' | 'r';
/** Forgetful: takes it in any weather. Shade: sun and rain. Old: any weather, to lean on. Hurried: only in rain. */
export type Temper = 'forget' | 'shade' | 'old' | 'rush';
export interface Walker { who: string; temper: Temper; /** Walked to the end and back again. */ road: string; /** The first two stops. */ from: string; to: string; drops: string }
export interface Stop { col: number; row: number; roof: boolean }
export interface Chapter { stops: Record<string, Stop>; sky: Sky[]; walkers: Walker[]; start: string; goal: string; /** Who would like to be remembered: two rainy half hours in this hand. */ favour: number }

const sky = (s: string): Sky[] => [...s.matchAll(/([scr])(\d+)/g)].flatMap((m) => Array.from({ length: +m[2] }, () => m[1] as Sky));
const stops = (s: string, roofs: string): Record<string, Stop> => Object.fromEntries(s.split(' ').map((v) => [v[0], { col: +v[1], row: +v[2], roof: roofs.includes(v[0]) }]));
const w = (who: string, temper: Temper, road: string, go: string, drops: string): Walker => ({ who: who, temper: temper, road: road, from: go[0], to: go[1], drops: drops });
const ch = (map: string, roofs: string, day: string, walkers: Walker[], favour = -1): Chapter => { const s = stops(map, roofs), all = Object.keys(s); return { stops: s, sky: sky(day), walkers: walkers, start: all[0], goal: all[all.length - 1], favour: favour }; };

/** The small street before chapter eight: being carried past the right door. */
export const LESSON: Chapter = ch('A12 B21 C22 D32', 'CD', 's3c5s2', [w('bowls', 'forget', 'CDA', 'AD', 'C'), w('dozer', 'old', 'BCD', 'CD', 'BCD')]);
export const CHAPTERS: Chapter[] = [
  ch('A14 B42 C21 D23 E11', 'AC', 's3c5r3c2s1', [w('paper', 'forget', 'CBD', 'DB', 'B'), w('apprentice', 'rush', 'AEC', 'CE', 'AEC')]),
  ch('A14 B33 C23 D42 E34', 'B', 'r2c4r2c4s2', [w('dyer', 'forget', 'BDEC', 'CE', 'BE'), w('granny', 'old', 'DCAB', 'DC', 'B'), w('shade', 'shade', 'CABE', 'BE', 'CE')], 1),
  ch('A12 B34 C43 D33 E14 F24', 'CE', 's4c3r5c3r1', [w('boots', 'forget', 'BCFD', 'BC', 'BCFD'), w('father', 'forget', 'DBF', 'FB', 'BF'), w('teacher', 'forget', 'DCFEA', 'EA', 'DCA')], 0),
  ch('A24 B21 C41 D42 E23 F12', 'CDF', 's5c2r5c2s2', [w('fish', 'forget', 'BCDEA', 'AE', 'BCDA'), w('apprentice', 'rush', 'EBFAD', 'FA', 'FD'), w('shade', 'shade', 'FBCD', 'BC', 'FBCD'), w('greens', 'old', 'AEB', 'EB', 'EB')], 2),
  ch('A14 B44 C33 D41 E43 F22 G31', 'CDF', 'r5c2r4c4s3', [w('pills', 'forget', 'GFACE', 'FA', 'GAC'), w('patient', 'old', 'ABEC', 'AB', 'ABC'), w('nurse', 'forget', 'CBED', 'DE', 'E'), w('porter', 'old', 'EDG', 'ED', 'EDG')], 0),
  ch('A13 B41 C22 D23 E12 F34 G21', 'ADE', 's5c4r2c3s2c2', [w('boatman', 'forget', 'BGEDA', 'AD', 'EDA'), w('angler', 'shade', 'GBCE', 'BC', 'GBE'), w('lastone', 'rush', 'ADCE', 'CE', 'ADCE'), w('ropes', 'old', 'FCGBD', 'GB', 'C')], 2),
  ch('A44 B31 C21 D32 E22 F43 G34 H11', 'CDE', 'r5c3r2c3r3c3s1', [w('books', 'forget', 'AGDC', 'GD', 'GC'), w('reader', 'old', 'HECB', 'CB', 'HCB'), w('cobbler', 'old', 'AGDB', 'BD', 'GDB'), w('boots2', 'old', 'AFD', 'DF', 'FD'), w('stall', 'shade', 'BCH', 'HC', 'H')], 0),
  ch('A32 B34 C14 D42 E43 F12 G41 H31', 'EH', 'r2c2s2c2s2c3r5c2', [w('case', 'forget', 'CFADG', 'AD', 'CD'), w('granny', 'old', 'AHG', 'GH', 'G'), w('singer', 'shade', 'BED', 'DE', 'E'), w('shade', 'shade', 'BEAHG', 'EA', 'BEAG'), w('meals', 'forget', 'AHG', 'HG', 'H')], 4),
  ch('A42 B12 C24 D14 E32 F34 G21 H44 I22', 'BEFGH', 'r5c4s5c3r4c1', [w('photo', 'forget', 'GBI', 'BI', 'BI'), w('couple', 'old', 'FDBGE', 'BG', 'DBG'), w('groom', 'rush', 'FHCD', 'DC', 'HD'), w('powder', 'shade', 'EAHC', 'AH', 'AHC'), w('flowers', 'rush', 'EGI', 'IG', 'EGI')], 0),
  ch('A44 B12 C43 D34 E24 F33 G22 H42 I32', 'DE', 'r4c5s4c5r2c2', [w('cat', 'forget', 'FCHIG', 'CH', 'CIG'), w('uncle', 'old', 'FIGBE', 'EB', 'GE'), w('ices', 'shade', 'HIF', 'FI', 'I'), w('runner', 'rush', 'FIH', 'HI', 'IH'), w('hurry', 'rush', 'GIH', 'GI', 'GH'), w('mover', 'forget', 'BEDA', 'ED', 'B')], 0),
  ch('A31 B13 C32 D34 E42 F33 G43 H11 I23 J12', 'CEFJ', 'r2c4r2c3r5c2r2c4', [w('fruit', 'forget', 'FGCEA', 'AE', 'FGC'), w('straw', 'shade', 'FDGC', 'FD', 'FC'), w('barrow', 'old', 'ICA', 'CA', 'ICA'), w('sketch', 'forget', 'JHAE', 'EA', 'H'), w('fair', 'rush', 'EGCF', 'CF', 'G'), w('boots3', 'forget', 'IBJHA', 'IB', 'IBJHA')], 1),
  ch('A24 B11 C21 D33 E42 F12 G22 H31 I43 J23', 'CDG', 'r2c5s3c3r4c3s2c2', [w('camera', 'forget', 'IDAG', 'ID', 'DAG'), w('shells', 'forget', 'GFCH', 'GF', 'CH'), w('post', 'forget', 'CHGJ', 'HG', 'H'), w('beacon', 'old', 'HCBF', 'FB', 'B'), w('ferry', 'rush', 'CHGFB', 'FB', 'CGB'), w('strings', 'shade', 'EIJ', 'EI', 'EIJ'), w('parasol', 'shade', 'EHCB', 'HC', 'EHB')], 6),
];

/** The other way round, from the goal to the start: five chapters need one thing changed so that it can be done. */
export const BACK: Chapter[] = CHAPTERS.map((c, i) => {
  const more = (who: string, stop: string): Walker[] => c.walkers.map((p) => p.who === who ? { ...p, drops: p.drops + stop } : p), turn = { ...c, start: c.goal, goal: c.start, favour: -1 };
  if (i === 1) turn.walkers = more('granny', 'A'); if (i === 2) turn.sky = c.sky.map((v, t) => t === 9 ? 'c' : v); if (i === 3) turn.walkers = more('greens', 'A'); if (i === 6) turn.walkers = more('books', 'A').map((p) => p.who === 'stall' ? { ...p, drops: p.drops + 'C' } : p); if (i === 9) turn.walkers = more('mover', 'A'); return turn;
});

const place = new Map<Walker, string[]>();
/** Where somebody is at a half hour: to the end of the road and back again, all day. */
export function at(p: Walker, t: number): string {
  let all = place.get(p); if (!all) { all = []; let i = p.road.indexOf(p.from), d = p.road.indexOf(p.to) > i ? 1 : -1; for (let k = 0; k < 40; k++) { all.push(p.road[i]); if (i + d < 0 || i + d >= p.road.length) d = -d; i += d; } place.set(p, all); }
  return all[t];
}
export const willing = (p: Walker, s: Sky): boolean => s === 'r' || p.temper === 'forget' || p.temper === 'old' || p.temper === 'shade' && s === 's';
export type Tool = 'bell' | 'cord' | 'wax';
export const TOOLS: Tool[] = ['bell', 'cord', 'wax'];

/** Where the umbrella is: at a stop, or in somebody's hand. */
export interface State { t: number; stop: string; hand: number }
export type Act = { kind: 'hide' } | { kind: 'take'; who: number } | { kind: 'stay' } | { kind: 'slip' };
export interface Choice { act: Act; tool: Tool | '' }
export const open = (c: Chapter, stop: string): boolean => !c.stops[stop].roof;
/** Everything that can be done now; what only works with a tool carries its name. */
export function choices(c: Chapter, s: State): Choice[] {
  const now = c.sky[s.t]; if (s.t >= c.sky.length) return [];
  if (s.hand >= 0) { const p = c.walkers[s.hand], here = at(p, s.t), free = p.drops.includes(here) && !(now === 'r' && open(c, here)); return [{ act: { kind: 'stay' }, tool: '' }, { act: { kind: 'slip' }, tool: free ? '' : 'cord' }]; }
  const here = c.walkers.map((p, i) => ({ p: p, i: i })).filter(({ p }) => at(p, s.t) === s.stop), grabbed = now === 'r' && open(c, s.stop) && here.length > 0;
  return [{ act: { kind: 'hide' }, tool: grabbed ? 'wax' : '' }, ...here.map(({ p, i }): Choice => ({ act: { kind: 'take', who: i }, tool: willing(p, now) ? '' : 'bell' }))];
}
/** One half hour goes by. Slipping out of a hand takes it too. */
export function step(c: Chapter, s: State, a: Act): State {
  if (a.kind === 'take') return { t: s.t + 1, stop: '', hand: a.who }; if (a.kind === 'stay') return { ...s, t: s.t + 1 }; if (a.kind === 'slip') return { t: s.t + 1, stop: at(c.walkers[s.hand], s.t), hand: -1 }; return { ...s, t: s.t + 1 };
}
export const clock = (t: number): string => `${10 + Math.floor(t / 2)}:${t % 2 ? '30' : '00'}`;
