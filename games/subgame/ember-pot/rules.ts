// The rules without any picture: a mile, a lid with three notches, fire and warmth, four kinds of fuel, twelve stretches with their roads.

/** One mile of a road: how cold, rain, wind, and what lies there (-1 nothing). */
export interface Mile { cold: number; rain: boolean; wind: boolean; find: number }
export const MOSS = 0, TWIG = 1, RESIN = 2, WET = 3;
export const FUEL: { fire: number; weight: number }[] = [{ fire: 8, weight: 1 }, { fire: 18, weight: 2 }, { fire: 30, weight: 2 }, { fire: 3, weight: 2 }];
export const BAG = 6, FULL = 98, START = 70, STOVE = 15, HOUSES = 6;
const FIND: Record<string, number> = { m: MOSS, t: TWIG, p: RESIN, h: WET };
/** '9w', '9wt', '11r': cold, then r for rain, w for wind, then m moss, t twig, p resin, h wet twig. */
export const road = (text: string): Mile[] => text.split(' ').map((q) => { const [, n, k] = /^(\d+)(.*)$/.exec(q)!; const f = [...k].find((c) => c in FIND); return { cold: +n, rain: k.includes('r'), wind: k.includes('w'), find: f ? FIND[f] : -1 }; });
/** The two roads (the first stretch has only one) and how many windows count as arrived. */
export interface Stretch { roads: Mile[][]; need: number }
const s = (need: number, ...r: string[]): Stretch => ({ need: need, roads: r.map(road) });
export const STRETCHES: Stretch[] = [
  s(1, '5 5 6m 6 7 7 6 6'), s(2, '8 9w 9wt 8 7', '6 7r 7r 8h 7 7r 6'), s(3, '9 9w 10wp 10w 8 8', '7 7t 8 8r 8 9 8m 7'), s(3, '9 11r 11r 9m 8', '8r 9r 9 10w 9t 8 8'),
  s(3, '10w 11w 11wt 10 9 9', '6 7 7rh 7r 7 8m 7 6 6'), s(2, '9r 9r 10rt 9r 9r 9 9 9', '9 10 10m 11w 11w 10 9t 9 9'), s(3, '10w 12w 13w 13wp 11w 10 9', '7 7 7h 8 8 7t 7 8 7 6'), s(2, '11 11t 12w 12 11 11t 12w 11 10', '8 8p 8r 8r 9r 9r 8 9 8 8'),
  s(3, '12 13 14wt 14w 13 12m 11', '9 9 9h 10 10 9t 9 9 9 8'), s(3, '12w 13w 13p 14w 13 12 12', '8r 9r 9rt 9r 9 9m 9 8 8'), s(3, '13w 14w 15w 14wt 13 13 12', '11 11t 12 12 12p 12 13w 11 11 11'), s(3, '14 14w 15wt 16w 16w 15 14p 13', '10 10t 10 11r 11r 10h 11 11w 10t 10 9'),
];
/** Of the stretch over the lake: the first four miles lie on ice, standing still is cold there. */
export const ice = (stretch: number, way: number, mile: number): boolean => stretch === 10 && way === 0 && mile < 5;

export interface Gear { lining: number; cloth: number }
export const LESS = [0.2, 0.6, 1.2], BURN = [3, 11, 17], WETBURN = [1, 5, 14], GIVE = [1, 11, 27];
/** How much fire a mile takes with the lid at a notch, 0 closed, 1 half, 2 open. */
export const burn = (m: Mile, lid: number, g: Gear): number => Math.max(0, BURN[lid] + (m.rain ? WETBURN[lid] : 0) + (m.wind ? WETBURN[lid] : 0) - LESS[lid] * g.lining);
/** How much warmth a mile gives or takes. */
export const warm = (m: Mile, lid: number, g: Gear): number => GIVE[lid] * (m.wind ? 0.7 : 1) - 2 * Math.max(0, m.cold - g.cloth);
export const weight = (bag: number[]): number => bag.reduce((a, f) => a + FUEL[f].weight, 0);
export const windows = (fire: number): number => Math.min(HOUSES, Math.floor((fire + 1e-6) / STOVE));
export const pack = (moss: boolean): number[] => (moss ? [TWIG, MOSS, MOSS] : [TWIG, MOSS]);
/** Which bag things fit in: a find is taken only if there is room. */
export const fits = (bag: number[], f: number): boolean => weight(bag) + FUEL[f].weight <= BAG;
/** What the gear is when things are bought about when the prompt expects it; for the check and for the hints. */
export const usual = (stretch: number): Gear => ({ lining: [2, 5, 7, 11].filter((n) => stretch >= n).length, cloth: [4, 8, 10].filter((n) => stretch >= n).length });
