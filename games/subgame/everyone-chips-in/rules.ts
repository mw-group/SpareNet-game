// The box of the village, season by season: who pays in, whose own bad luck comes, what comes to a whole place at once, who leaves. No pictures here.

/** River, slope, sea. */
export type Zone = 0 | 1 | 2;
/** How much a house can spare: tight, middling, easy. */
export type Purse = 0 | 1 | 2;
export interface House { who: number; zone: Zone; shares: number; purse: Purse; since: number }
/** The three things against floods, frost and wind, then well, dispensary, bridge, school. */
export const THINGS = [{ cost: 120 }, { cost: 120 }, { cost: 120 }, { cost: 200 }, { cost: 300 }, { cost: 450 }, { cost: 500 }];
export const WELL = 3, CARE = 4, BRIDGE = 5, SCHOOL = 6;
export const LEAST = 7, MOST = 13, FULL = 24, SEASONS = 28, START = 100, CARRY = 8, ROOM = 14;
export const OWN = 30, ALL = 80, DEEP = 40;

/** Each village has its own mixture of places and one rule. */
export const VILLAGES = [{ mix: [0.6, 0.2, 0.2], ice: false, twin: false }, { mix: [0.4, 0.3, 0.3], ice: true, twin: false }, { mix: [0.2, 0.4, 0.4], ice: false, twin: true }];
/** What the old man says, how often, and how often it then really comes. */
export const SAYS = [{ often: 0.5, comes: 0.02 }, { often: 0.3, comes: 0.1 }, { often: 0.2, comes: 0.3 }];

/** The most a house can put in for one share. Season 0 is spring; `crop` is this year's harvest, 0 to 2. */
export function limit(purse: Purse, season: number, crop: number): number { const base = [9, 10, 12][purse]; return season === 0 ? base - 2 : season === 2 ? base + 1 + crop : base; }

export interface Town {
  village: number; turn: number; box: number; fee: number; houses: House[]; things: boolean[]; crop: number;
  says: number[]; door: House[]; took: number; cover: boolean[]; met: number[]; dice: number;
  /** Seasons in which somebody was not paid in full, and why; houses that left over the price, over an empty box, over a full one. */
  broken: { turn: number; sky: boolean }[]; leftPrice: number; leftEmpty: number; leftFull: number; helped: number; lastShort: number; lastPrice: number;
}
export const seasonOf = (t: Town): number => t.turn % 4;
export const yearOf = (t: Town): number => Math.floor(t.turn / 4);
export const shares = (t: Town, zone = -1): number => t.houses.reduce((s, h) => s + (zone < 0 || h.zone === zone ? h.shares : 0), 0);
export const roll = (t: Town): number => { t.dice = (t.dice * 48271) % 2147483647; return t.dice / 2147483647; };
const among = (t: Town, odds: number[]): number => { let r = roll(t); for (let i = 0; i < odds.length; i++) if ((r -= odds[i]) < 0) return i; return odds.length - 1; };
export const PEOPLE = 40;

function visitor(t: Town, taken: number[]): House {
  const mix = VILLAGES[t.village].mix, free = Array.from({ length: PEOPLE }, (_v, i) => i).filter((i) => !taken.includes(i) && !t.met.includes(i)), pool = free.length ? free : Array.from({ length: PEOPLE }, (_v, i) => i).filter((i) => !taken.includes(i));
  let zone = among(t, mix) as Zone; for (let q = 0; q < 3 && t.houses.filter((h) => h.zone === zone).length >= ROOM; q++) zone = ((zone + 1) % 3) as Zone;
  return { who: pool[Math.floor(roll(t) * pool.length)], zone: zone, shares: [1, 1, 2, 3][Math.floor(roll(t) * 4)], purse: among(t, [0.3, 0.45, 0.25]) as Purse, since: t.turn };
}
export function begin(village: number, dice: number): Town {
  const t: Town = { village: village, turn: 0, box: START, fee: 10, houses: [], things: THINGS.map(() => false), crop: 1, says: [0, 0, 0], door: [], took: -1, cover: [false, false, false], met: [], dice: dice, broken: [], leftPrice: 0, leftEmpty: 0, leftFull: 0, helped: 0, lastShort: -9, lastPrice: -9 };
  const mix = VILLAGES[village].mix.map((v) => Math.round(v * 6)), zones: Zone[] = []; mix.forEach((n, z) => { for (let i = 0; i < n && zones.length < 6; i++) zones.push(z as Zone); }); while (zones.length < 6) zones.push(0);
  t.houses = zones.map((z, i) => ({ who: i, zone: z, shares: 1, purse: [0, 1, 1, 0, 1, 2][i] as Purse, since: 0 })); t.met = [0, 1, 2, 3, 4, 5];
  morning(t); return t;
}
/** A new season: what the old man sees, who stands at the door, how the fields look. */
export function morning(t: Town): void {
  const v = VILLAGES[t.village]; if (seasonOf(t) === 0) t.crop = among(t, [0.3, 0.4, 0.3]);
  t.says = [0, 1, 2].map(() => among(t, SAYS.map((x) => x.often))); if (v.twin) t.says[2] = t.says[1];
  if (t.turn < 5) t.says = [0, t.turn === 2 ? 1 : t.turn === 4 ? 2 : 0, 0].map((x, i, a) => (i === lead(t) ? a[1] : 0)); if (v.twin && t.turn < 5) t.says[2] = t.says[1];
  t.door = []; for (let i = 0; i < 3 && t.houses.length < FULL; i++) t.door.push(visitor(t, [...t.houses, ...t.door].map((h) => h.who)));
  t.cover = [false, false, false]; t.took = -1;
}
/** The place that the arranged first five seasons are about. */
export const lead = (t: Town): Zone => (t.village === 2 ? 1 : 0);
export const canCover = (t: Town): boolean => !(VILLAGES[t.village].ice && seasonOf(t) === 3);
export const coverRate = (t: Town): number => (t.things[BRIDGE] ? 3 : 5);
/** Which places stand under one sky: two of them in the third village. */
export const group = (t: Town, z: Zone): Zone[] => (VILLAGES[t.village].twin && z > 0 ? [1, 2] : [z]);
export const covered = (t: Town, z: Zone): number => Math.min(CARRY, group(t, z).reduce<number>((s, q) => s + shares(t, q), 0));
export const coverCost = (t: Town, z: Zone): number => covered(t, z) * coverRate(t);
export const damage = (t: Town, z: Zone): number => (t.things[z] ? ALL / 2 : ALL);
/** What a visit of the flood would cost the box here, with or without the neighbours. */
export function bill(t: Town, z: Zone, cover: boolean): number { const g = group(t, z), n = g.reduce<number>((s, q) => s + shares(t, q), 0), all = g.reduce<number>((s, q) => s + shares(t, q) * damage(t, q), 0); return Math.round(all - (cover ? (all / Math.max(1, n)) * Math.min(CARRY, n) * (2 / 3) : 0)); }
export const digging = (t: Town, fee = t.fee): House[] => t.houses.filter((h) => fee > limit(h.purse, seasonOf(t), t.crop));

export interface Report {
  joined: House | null; paid: number; paidCover: number; own: { house: House; cost: number; what: number }[]; sky: { zones: Zone[]; cost: number; neighbours: number }[];
  need: number; had: number; left: { house: House; why: 'price' | 'empty' | 'full' }[]; after: number;
}
export const MISHAPS = 24;
/** One season with what was decided: fee, who comes in, which places are covered. */
export function season(t: Town): Report {
  const s = seasonOf(t), r: Report = { joined: null, paid: 0, paidCover: 0, own: [], sky: [], need: 0, had: 0, left: [], after: 0 };
  if (t.took >= 0 && t.houses.length < FULL && t.door[t.took]) { const h = t.door[t.took]; t.houses.push(h); t.met.push(h.who); r.joined = h; t.box += 5 * h.shares; }
  r.paid = shares(t) * t.fee; t.box += r.paid;
  const leads = ([0, 1, 2] as Zone[]).filter((z) => group(t, z)[0] === z);
  if (canCover(t)) for (const z of leads) if (t.cover[z]) { const c = Math.min(t.box, coverCost(t, z)); t.box -= c; r.paidCover += c; }
  const risk = t.things[CARE] ? 0.06 : t.things[WELL] ? 0.08 : 0.1, first = [1, 1, 2, 1, 1][t.turn];
  const hit = first === undefined ? t.houses.filter(() => roll(t) < risk) : t.turn === 0 ? [t.houses[0]] : t.houses.slice().sort(() => roll(t) - 0.5).slice(0, first);
  r.own = hit.map((h) => ({ house: h, cost: OWN * h.shares, what: h.who === 0 && t.turn === 0 ? 0 : 1 + Math.floor(roll(t) * (MISHAPS - 1)) }));
  for (const z of leads) { const comes = first === undefined ? roll(t) < SAYS[t.says[z]].comes : t.turn === 4 && z === lead(t); if (!comes || !group(t, z).some((q) => shares(t, q))) continue; const full = bill(t, z, false), mine = bill(t, z, t.cover[z] && canCover(t)); r.sky.push({ zones: group(t, z), cost: mine, neighbours: full - mine }); }
  r.need = r.own.reduce((a, x) => a + x.cost, 0) + r.sky.reduce((a, x) => a + x.cost, 0); r.had = t.box; t.helped += r.own.length;
  const go = (h: House | undefined, why: 'price' | 'empty' | 'full'): void => { if (!h || t.houses.length < 2) return; t.houses = t.houses.filter((x) => x !== h); r.left.push({ house: h, why: why }); if (why === 'price') t.leftPrice++; else if (why === 'empty') t.leftEmpty++; else t.leftFull++; };
  const any = (): House => t.houses[Math.floor(roll(t) * t.houses.length)];
  // Who put in more than they can spare may give up. Not in the first season: there the fee is not the player's yet.
  if (t.turn > 0) for (const h of digging(t)) if (roll(t) < 0.04 * (t.fee - limit(h.purse, s, t.crop))) go(h, 'price');
  if (r.left.length) t.lastPrice = t.turn;
  if (r.need > t.box) { const lack = (r.need - t.box) / r.need, n = Math.max(1, Math.round(t.houses.length * 0.4 * lack)); t.box = 0; t.broken.push({ turn: t.turn, sky: r.sky.length > 0 }); t.lastShort = t.turn; for (let i = 0; i < n; i++) go(any(), 'empty'); }
  else { t.box -= r.need; if (t.box > DEEP * shares(t) && roll(t) < 0.5) go(any(), 'full'); }
  r.after = t.box; return r;
}
/** What can be built this winter: any of the three walls, or the next of the four houses. */
export const offers = (t: Town): number[] => { const next = [3, 4, 5, 6].find((i) => !t.things[i]); return [...[0, 1, 2].filter((i) => !t.things[i]), ...(next === undefined ? [] : [next])]; };
export function build(t: Town, i: number): boolean { if (t.things[i] || t.box < THINGS[i].cost) return false; t.box -= THINGS[i].cost; t.things[i] = true; return true; }
export function next(t: Town): boolean { t.turn++; if (t.turn >= SEASONS) return false; morning(t); return true; }
export const four = (t: Town): boolean => t.things.slice(3).every(Boolean);
