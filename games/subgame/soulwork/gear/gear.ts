// What the hero carries and what it makes of him: burden, levels, the strength of every blow, prices. No pictures, no clock.
// All numbers come from content/gear.ts and content/blows.ts, handed in once with learn(). Owner: thread 05.
import type { Shops } from '../street';
import type { Deeds } from '../types';
import type { Build, Common, Load, Move, Shield } from '../fight/types';

export type Slot = 'right' | 'left' | 'head' | 'body' | 'arms' | 'legs' | 'ring1' | 'ring2';
export interface Tier { id: Load; upTo: number }
/** The five kinds of weapons, in the order of the ledger: how one stands and strikes with it. */
export const SORTS = ['short', 'great', 'axe', 'hammer', 'spear'] as const;
export type SortOfArms = (typeof SORTS)[number];
export interface Weapon {
  sort?: SortOfArms;
  weight: number; damage: number; poise: number; stamina: number;
  arm: number; hand: number;
  /** The blow into an opening and the one from behind, as shares of the damage. */
  kill: number; backstab: number;
  blows: Record<string, [damage: number, poise: number, stamina: number]>;
  /** Takes both hands. */
  both?: boolean;
  fed?: { per: number; more: number; most: number };
  through?: { tier: Load; blow: string; damage: number };
  early?: number;
  /** How far its blows reach by the grade of load, against 1. */
  far?: Record<Load, number>;
  /** What its strong blow pours out: how wide, for how many seconds, how much slower it makes a foe. */
  pool?: { wide: number; stays: number; slow: number };
  /** Its strong blow throws one, for `price` of the weight he carries. `most` stick in one foe, one more does nothing. */
  thrown?: { price: number; most: number; slow: number; boss: number };
  /** Weight a blow that lands takes from what the foe would have left. */
  takes?: number;
  /** For `stays` seconds after a rest its blows are so much stronger. */
  hot?: { stays: number; damage: number; poise: number };
  /** Its strong blow leaves it standing for so long, or until it has been struck so often. */
  stands?: { stays: number; blows: number };
  /** Its strong blow sends a foe so many metres; one stopped by something on the way is dazed for `wall` seconds. */
  sends?: { far: number; wall: number };
  /** Its strong blow ties a foe: no farther than `long` metres for `stays` seconds. A boss only goes slower by `boss`. */
  binds?: { long: number; stays: number; boss: number };
  /** Every blow into the same foe within so many seconds does `each` more than the first, `most` times. */
  deeper?: { each: number; most: number; within: number };
}
/** From the third step on a weapon can be filled with lead or hollowed out: that changes how it is used, not how strong it is. */
export type Cut = 'lead' | 'hollow';
/** `up` with the way each weapon was cut. Old saves have none. */
export type Cuts = Deeds & { cuts?: Record<string, Cut> };
/** The two ways the flask gets better: more sips, or more life from each. */
export type Better = 'more' | 'better';
export type Flask = Record<Better, number>;
/** `null`: she has not given it to him yet. Missing: a game begun before that, he has had it all along. */
export type Flasked = Deeds & { flask?: Flask | null };
/** What the gear does besides the numbers of the fight. */
export interface Worn extends Build {
  /** Share of the harm that is left of a fall, and of what is thrown or drops from above. */
  falls: number; pads: number;
  /** How much deeper the first blow goes right after turning one aside. */
  sting: number;
  /** Share of the time it takes him to lay weight down or take it up. */
  hands: number;
  /** The reader's robe: setting weight down carries him one step back. */
  yields?: boolean;
  /** A weapon that keeps its own time: struck too early, a blow does only this share. */
  early?: number;
  /** Cold lead does not cling to him; no blow sends him over an edge; pressed down he still rolls, though not far. */
  oiled?: boolean; pegged?: boolean; strapped?: boolean;
  /** While he stands still and carries nothing at all, breath comes back so much faster. */
  still?: number;
  /** Share of the time a rope, a hook or a pair of arms holds him. */
  wrings?: number;
  /** Standing still he hears, so many metres through walls, that something is there and on which side. */
  ears?: number;
  sends?: Weapon['sends']; binds?: Weapon['binds']; deeper?: Weapon['deeper'];
}
export interface Cloth { slot: Slot; weight: number; less: number; trait?: string; /** What stays outside besides, by the grade of load. */ laden?: Record<Load, number> }
export interface GearTables {
  hero: { hp: number; stamina: number; bear: number; drinks: number; heal: number; rest: number; regen: number };
  /** The flask: both ways to better it go up to `most`; what one step gives, and the thing that has to be handed over for it. */
  flask: { most: number; more: { drinks: number; item: string }; better: { heal: number; item: string } };
  /** Marks in `deeds.done` of games begun before the flask was hers to better: each counts as one step. */
  gifts: Record<string, Better>;
  tiers: Tier[];
  stats: Record<string, { of: 'hp' | 'stamina' | 'bear' | 'arm' | 'hand'; each: [number, number]; bend: number }>;
  level: { first: number; more: number };
  improve: { max: number; damage: number; stuff: number[]; weight: number[]; undo: number; /** Two weapons change their steps with one another for this much weight. */ swap: number; item: string; cutAt: number; cuts: Record<Cut, { weight: number; poise: number; pace: number }> };
  weapons: Record<string, Weapon>;
  bothHands: { poise: number };
  shields: Record<string, { weight: number }>;
  clothes: Record<string, Cloth>;
  traits: Record<string, number>;
  charms: Record<string, { weight: number }>;
  shop: Record<string, { price: number; count: number }>;
  /** The three windows of Morning Scale Street, see street.ts. */
  shops?: Shops;
  lump: number;
  loot: { chance: number; sure: number };
  start: { stats: Record<string, number>; bag: Record<string, number>; worn: Record<string, string> };
}

/** content/blows.ts */
export interface BlowTables { common: Common; arms: Record<string, Record<string, Move>>; shields: Record<string, Shield> }

const T = {} as GearTables;
const B = {} as BlowTables;
/** Hand in the numbers, once they are there. */
export function learn(gear: GearTables, blows: BlowTables): void { Object.assign(T, gear); Object.assign(B, blows); }
export const tables = (): GearTables => T;

export function freshGear(): Pick<Deeds, 'stats' | 'bag' | 'up' | 'worn'> {
  return { stats: { ...T.start.stats }, bag: { ...T.start.bag }, up: {}, worn: { ...T.start.worn } };
}

/** What `n` points of a stat add up to. */
export function gain(stat: string, n: number): number {
  const s = T.stats[stat];
  return Math.min(n, s.bend) * s.each[0] + Math.max(0, n - s.bend) * s.each[1];
}
const sum = (d: Deeds, of: string): number => Object.keys(T.stats).reduce((all, k) => all + (T.stats[k].of === of ? gain(k, d.stats[k] ?? 0) : 0), 0);

/** How far the flask has come, or null while he has none. Of an old game the marks in `done` say it. */
export function flask(d: Flasked): Flask | null {
  if (d.flask !== undefined) return d.flask;
  const n = (of: Better): number => (d.done ?? []).filter((mark) => T.gifts[mark] === of).length;
  return { more: n('more'), better: n('better') };
}
/** How often he can drink and what each sip gives, at these steps. */
export const flaskHolds = (f: Flask | null): { drinks: number; heal: number } => f ? { drinks: T.hero.drinks + f.more * T.flask.more.drinks, heal: T.hero.heal + f.better * T.flask.better.heal } : { drinks: 0, heal: 0 };
/** She hands it to him. Whoever has one keeps it as it is. */
export const givenFlask = (d: Flasked): Flasked => ({ ...d, flask: flask(d) ?? { more: 0, better: 0 } });
/** How many of the things for this step he carries that she would still take. */
export function mayBetter(d: Flasked, of: Better): number { const f = flask(d); return f ? Math.min(d.bag[T.flask[of].item] ?? 0, T.flask.most - f[of]) : 0; }
/** He gives her one: one step, for good. Null when he has none, or the flask can hold no more. Filling it is up to the fight. */
export function better(d: Flasked, of: Better): Flasked | null {
  const f = flask(d), item = T.flask[of].item;
  if (!f || mayBetter(d, of) <= 0) return null;
  const bag = { ...d.bag, [item]: d.bag[item] - 1 }; if (!bag[item]) delete bag[item];
  return { ...d, bag, flask: { ...f, [of]: f[of] + 1 } };
}

const cutOf = (d: Cuts | undefined, item: string): { weight: number; poise: number; pace: number } | null => { const c = d?.cuts?.[item]; return c ? T.improve.cuts[c] : null; };
/** With the deeds it is the weight of his own piece, lead-filled or hollow. */
export function weightOf(item: string, d?: Deeds): number {
  return Math.ceil(((T.weapons[item] ?? T.shields[item] ?? T.clothes[item] ?? T.charms[item])?.weight ?? 0) * (cutOf(d, item)?.weight ?? 1));
}
export const wears = (d: Deeds, item: string): boolean => Object.values(d.worn).includes(item);
/** The same blow with every moment of it sooner or later. */
function paced(m: Move, pace: number): Move {
  if (pace === 1) return m;
  const t = (v: number): number => v / pace, o = { ...m, hit: t(m.hit), miss: t(m.miss), free: t(m.free), lock: t(m.lock), turn: m.turn * pace };
  for (const k of ['next', 'roll', 'block', 'from', 'to', 'cover', 'soft'] as const) if (m[k] !== undefined) o[k] = t(m[k]);
  if (m.steps) o.steps = m.steps.map(([a, b, far]) => [t(a), t(b), far] as const);
  if (m.more) o.more = m.more.map((e) => ({ ...e, hit: t(e.hit), miss: t(e.miss) }));
  if (m.armour) o.armour = [t(m.armour[0]), t(m.armour[1]), m.armour[2]];
  if (m.catches) o.catches = { ...m.catches, from: t(m.catches.from), to: t(m.catches.to) };
  if (m.charge) o.charge = { ...m.charge, at: t(m.charge.at) };
  return o;
}
/** Only what is worn presses; what lies in the bag does not, or trying things out would be a punishment. */
export const wornWeight = (d: Deeds): number => Object.values(d.worn).reduce((all, id) => all + weightOf(id, d), 0);
export const bears = (d: Deeds): number => T.hero.bear + sum(d, 'bear');
export const burden = (d: Deeds): number => (wornWeight(d) + d.weight) / bears(d);
export const tierAt = (share: number): Tier => T.tiers.find((t) => share <= t.upTo) ?? T.tiers[T.tiers.length - 1];
export const tier = (d: Deeds): Tier => tierAt(burden(d));
/** How fast he goes on foot, against 1 (fight/index.ts, walking). */
export const pace = (d: Deeds): number => B.common.grades[tier(d).id].run || 0.6;

/**
 * The hero for the fight. The numbers in `moves` are final: level, improvement, burden and carried weight are all in them,
 * and the burden is also in `back`. The fight takes only roll, running and firmness from the grade.
 */
export function build(d: Deeds, hot = false): Worn {
  const h = T.hero, worn = d.worn, load = tier(d).id, grade = B.common.grades[load];
  const id = worn.right ?? '', w = T.weapons[id] as Weapon | undefined;
  const traits = new Set<string>();
  let less = 0;
  for (const it of Object.values(worn)) {
    const c = T.clothes[it];
    if (c) { less += c.less + (c.laden?.[load] ?? 0); if (c.trait) traits.add(c.trait); }
    if (T.charms[it]) traits.add(it);
  }
  const moves: Record<string, Move> = {};
  if (w) {
    const cut = cutOf(d, id);
    const power = w.damage * (1 + w.arm * sum(d, 'arm') + w.hand * sum(d, 'hand')) * (1 + T.improve.damage * (d.up[id] ?? 0)) * (hot ? w.hot?.damage ?? 1 : 1);
    const fed = w.fed ? 1 + Math.min(w.fed.most, Math.floor(d.weight / w.fed.per) * w.fed.more) : 1;
    const push = w.poise * (cut?.poise ?? 1) * grade.push * fed * (hot ? w.hot?.poise ?? 1 : 1) * (!w.both && !worn.left ? T.bothHands.poise : 1);
    // Openings are the business of the hand, whatever the weapon.
    const deft = power * (1 + 0.5 * sum(d, 'hand'));
    for (const [name, plain] of Object.entries(B.arms[id] ?? {})) {
      const s = w.blows[name];
      // An execution is a moment of two: it keeps its time.
      const thrown = w.far && name !== 'fall-hit' ? { ...plain, reach: plain.reach * w.far[load] } : plain, m = name === 'kill' || name === 'backstab' ? plain : paced(thrown, cut?.pace ?? 1);
      if (name === 'kill' || name === 'backstab') moves[name] = { ...m, damage: Math.round(deft * w[name]) };
      else if (s) {
        const through = w.through?.blow === name && w.through.tier === load ? w.through.damage : 1;
        moves[name] = { ...m, damage: Math.round(power * s[0] * through), push: Math.round(push * s[1]), cost: Math.round(w.stamina * s[2]) };
      }
    }
  }
  return {
    hp: h.hp + sum(d, 'hp'), stamina: h.stamina + sum(d, 'stamina'),
    back: h.regen * grade.back, breath: traits.has('quick-breath') ? T.traits['quick-breath'] : h.rest,
    load, absorb: Math.min(0.5, less), moves,
    // Without a shield the weapon itself is held up.
    shield: B.shields[w?.both ? 'blade' : worn.left ?? 'blade'] ?? null,
    ...flaskHolds(flask(d)),
    ...(traits.has('lead-tongue') ? { tongue: T.traits['lead-tongue'] } : {}),
    sip: traits.has('sure-drink'), slick: traits.has('no-hook'),
    ghost: load === 'light' && traits.has('empty-pan') && d.weight === 0 ? T.traits['empty-pan'] : 0,
    firm: traits.has('rooted') ? T.traits.rooted : 0,
    falls: traits.has('soft-fall') ? T.traits['soft-fall'] : 1, pads: traits.has('padded') ? T.traits.padded : 1,
    sting: traits.has('thimble') ? T.traits.thimble : 1, hands: traits.has('quick-hands') ? T.traits['quick-hands'] : 1, yields: traits.has('quick-hands'), ...(w?.early ? { early: w.early } : {}), ...(w?.thrown ? { thrown: w.thrown } : {}), ...(w?.pool ? { pool: w.pool } : {}), ...(w?.takes ? { skims: w.takes } : {}), ...(w?.stands ? { stands: { ...w.stands, bare: !worn.left } } : {}),
    ...(traits.has('oiled') ? { oiled: true } : {}), ...(traits.has('clothes-peg') ? { pegged: true } : {}), ...(traits.has('carry-strap') ? { strapped: true } : {}),
    ...(traits.has('at-rest') && d.weight === 0 ? { still: T.traits['at-rest'] } : {}), ...(traits.has('loose-end') ? { wrings: T.traits['loose-end'] } : {}), ...(traits.has('ear-tube') ? { ears: T.traits['ear-tube'] } : {}),
    ...(w?.sends ? { sends: w.sends } : {}), ...(w?.binds ? { binds: w.binds } : {}), ...(w?.deeper ? { deeper: w.deeper } : {}),
  };
}

// ───────── At the lamp and at the smith ─────────

/** How far the foes hear him, against 1: sorts say how far they hear, this is multiplied with it. */
export const loudness = (d: Deeds): number => (Object.values(d.worn).some((id) => T.clothes[id]?.trait === 'soft-step') ? T.traits['soft-step'] : 1);

/** What is sewn into his hem stays with him when he falls: so much of the weight he carries. */
export const keeps = (d: Deeds): number => Math.min(d.weight, Object.values(d.worn).some((id) => T.clothes[id]?.trait === 'sewn-in') ? T.traits['sewn-in'] : 0);

/** Points spent so far. */
export const level = (d: Deeds): number => Object.values(d.stats).reduce((a, b) => a + b, 0);
export const levelPrice = (d: Deeds, ahead = 0): number => T.level.first + T.level.more * (level(d) + ahead);
/** The weight becomes his own: one point more, or null when he carries too little. */
export function raise(d: Deeds, stat: string): Deeds | null {
  const price = levelPrice(d);
  if (!T.stats[stat] || d.weight < price) return null;
  return { ...d, weight: d.weight - price, stats: { ...d.stats, [stat]: (d.stats[stat] ?? 0) + 1 } };
}

export function improvePrice(d: Deeds, item: string): { stuff: number; weight: number } | null {
  const n = d.up[item] ?? 0;
  return T.weapons[item] && n < T.improve.max ? { stuff: T.improve.stuff[n], weight: T.improve.weight[n] } : null;
}
/** Whether this step is one at which the weapon may be cut one way or the other: once, from the third on. */
export const mayCut = (d: Cuts, item: string): boolean => !!T.weapons[item] && !d.cuts?.[item] && (d.up[item] ?? 0) + 1 >= T.improve.cutAt && improvePrice(d, item) !== null;
export function improve(d: Cuts, item: string, cut?: Cut): Cuts | null {
  if (cut && !mayCut(d, item)) return null;
  const p = improvePrice(d, item), have = d.bag[T.improve.item] ?? 0;
  if (!p || have < p.stuff || d.weight < p.weight) return null;
  return { ...d, ...(cut ? { cuts: { ...d.cuts, [item]: cut } } : {}), weight: d.weight - p.weight, up: { ...d.up, [item]: (d.up[item] ?? 0) + 1 }, bag: { ...d.bag, [T.improve.item]: have - p.stuff } };
}
/** Take it all apart again: every rivet comes back. */
export function undo(d: Cuts, item: string): Cuts | null {
  const n = d.up[item] ?? 0;
  if (n === 0 || d.weight < T.improve.undo) return null;
  const back = T.improve.stuff.slice(0, n).reduce((a, b) => a + b, 0), up = { ...d.up };
  delete up[item];
  const cuts = { ...d.cuts };
  delete cuts[item];
  return { ...d, ...(d.cuts ? { cuts } : {}), weight: d.weight - T.improve.undo, up, bag: { ...d.bag, [T.improve.item]: (d.bag[T.improve.item] ?? 0) + back } };
}

/** The steps of one weapon go over to another, and those of the other come back: rivets, steps and the cut all stay his. Null when neither has any, or he carries too little. */
export function swap(d: Cuts, one: string, other: string): Cuts | null {
  const a = d.up[one] ?? 0, b = d.up[other] ?? 0;
  if (one === other || !T.weapons[one] || !T.weapons[other] || a === b || d.weight < T.improve.swap) return null;
  const change = <V>(all: Record<string, V>): Record<string, V> => { const { [one]: x, [other]: y, ...rest } = all; return { ...rest, ...(y ? { [one]: y } : {}), ...(x ? { [other]: x } : {}) } as Record<string, V>; };
  return { ...d, ...(d.cuts ? { cuts: change(d.cuts) } : {}), up: change(d.up), weight: d.weight - T.improve.swap };
}

export function buy(d: Deeds, item: string): Deeds | null {
  const s = T.shop[item];
  if (!s || d.weight < s.price) return null;
  return { ...d, weight: d.weight - s.price, bag: { ...d.bag, [item]: (d.bag[item] ?? 0) + 1 } };
}

export function wear(d: Deeds, slot: Slot, item: string): Deeds {
  const worn = { ...d.worn };
  if (item === '') delete worn[slot];
  else {
    worn[slot] = item;
    // Two blades leave no hand for a shield, and one charm cannot hang twice.
    if (slot === 'right' && T.weapons[item]?.both) delete worn.left;
    if (slot === 'left' && T.weapons[worn.right ?? '']?.both) delete worn.right;
    if (slot === 'ring1' && worn.ring2 === item) delete worn.ring2;
    if (slot === 'ring2' && worn.ring1 === item) delete worn.ring1;
  }
  return { ...d, worn };
}
export function slotOf(item: string): Slot | null {
  return T.weapons[item] ? 'right' : T.shields[item] ? 'left' : T.clothes[item]?.slot ?? (T.charms[item] ? 'ring1' : null);
}

/**
 * Leave weight on the ground, on purpose or by dying. There is only one heap in the world: what lay elsewhere is lost,
 * and `lost` says how much, so that he can be asked before. The tag joins the old heap to the new one, once.
 */
export function leave(d: Deeds, count: number, at: [number, number, number]): { deeds: Deeds; lost: number } {
  const n = Math.min(count, d.weight), old = d.drop?.weight ?? 0;
  if (n <= 0) return { deeds: d, lost: 0 };
  const slot = (['ring1', 'ring2'] as const).find((s) => d.worn[s] === 'luggage-tag');
  if (old > 0 && slot) {
    const worn = { ...d.worn }, bag = { ...d.bag };
    delete worn[slot]; delete bag['luggage-tag'];
    return { deeds: { ...d, worn, bag, weight: d.weight - n, drop: { weight: n + old, at } }, lost: 0 };
  }
  return { deeds: { ...d, weight: d.weight - n, drop: { weight: n, at } }, lost: old };
}
