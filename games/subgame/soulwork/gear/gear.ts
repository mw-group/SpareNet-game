// What the hero carries and what it makes of him: burden, levels, the strength of every blow, prices. No pictures, no clock.
// All numbers come from content/gear.ts and content/blows.ts, handed in once with learn(). Owner: thread 05.
import type { Deeds } from '../types';
import type { Build, Common, Load, Move, Shield } from '../fight/types';

export type Slot = 'right' | 'left' | 'head' | 'body' | 'arms' | 'legs' | 'ring1' | 'ring2';
export interface Tier { id: Load; upTo: number }
export interface Weapon {
  weight: number; damage: number; poise: number; stamina: number;
  arm: number; hand: number;
  /** The blow into an opening and the one from behind, as shares of the damage. */
  kill: number; backstab: number;
  blows: Record<string, [damage: number, poise: number, stamina: number]>;
  /** Takes both hands. */
  both?: boolean;
  fed?: { per: number; more: number; most: number };
  through?: { tier: Load; blow: string; damage: number };
}
export interface Cloth { slot: Slot; weight: number; less: number; trait?: string }
export interface GearTables {
  hero: { hp: number; stamina: number; bear: number; drinks: number; heal: number; rest: number; regen: number };
  /** What stays with the hero once a mark is in `deeds.done`: more sips, more life from each. */
  gifts: Record<string, { drinks?: number; heal?: number }>;
  tiers: Tier[];
  stats: Record<string, { of: 'hp' | 'stamina' | 'bear' | 'arm' | 'hand'; each: [number, number]; bend: number }>;
  level: { first: number; more: number };
  improve: { max: number; damage: number; stuff: number[]; weight: number[]; undo: number; item: string };
  weapons: Record<string, Weapon>;
  bothHands: { poise: number };
  shields: Record<string, { weight: number }>;
  clothes: Record<string, Cloth>;
  traits: Record<string, number>;
  charms: Record<string, { weight: number }>;
  shop: Record<string, { price: number; count: number }>;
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
const gift = (d: Deeds, of: 'drinks' | 'heal'): number => (d.done ?? []).reduce((n, mark) => n + (T.gifts[mark]?.[of] ?? 0), 0);

export function weightOf(item: string): number {
  return (T.weapons[item] ?? T.shields[item] ?? T.clothes[item] ?? T.charms[item])?.weight ?? 0;
}
/** Only what is worn presses; what lies in the bag does not, or trying things out would be a punishment. */
export const wornWeight = (d: Deeds): number => Object.values(d.worn).reduce((all, id) => all + weightOf(id), 0);
export const bears = (d: Deeds): number => T.hero.bear + sum(d, 'bear');
export const burden = (d: Deeds): number => (wornWeight(d) + d.weight) / bears(d);
export const tierAt = (share: number): Tier => T.tiers.find((t) => share <= t.upTo) ?? T.tiers[T.tiers.length - 1];
export const tier = (d: Deeds): Tier => tierAt(burden(d));

/**
 * The hero for the fight. The numbers in `moves` are final: level, improvement, burden and carried weight are all in them,
 * and the burden is also in `back`. The fight takes only roll, running and firmness from the grade.
 */
export function build(d: Deeds): Build {
  const h = T.hero, worn = d.worn, load = tier(d).id, grade = B.common.grades[load];
  const id = worn.right ?? '', w = T.weapons[id] as Weapon | undefined;
  const traits = new Set<string>();
  let less = 0;
  for (const it of Object.values(worn)) {
    const c = T.clothes[it];
    if (c) { less += c.less; if (c.trait) traits.add(c.trait); }
    if (T.charms[it]) traits.add(it);
  }
  const moves: Record<string, Move> = {};
  if (w) {
    const power = w.damage * (1 + w.arm * sum(d, 'arm') + w.hand * sum(d, 'hand')) * (1 + T.improve.damage * (d.up[id] ?? 0));
    const fed = w.fed ? 1 + Math.min(w.fed.most, Math.floor(d.weight / w.fed.per) * w.fed.more) : 1;
    const push = w.poise * grade.push * fed * (!w.both && !worn.left ? T.bothHands.poise : 1);
    // Openings are the business of the hand, whatever the weapon.
    const deft = power * (1 + 0.5 * sum(d, 'hand'));
    for (const [name, m] of Object.entries(B.arms[id] ?? {})) {
      const s = w.blows[name];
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
    drinks: h.drinks + gift(d, 'drinks'), heal: h.heal + gift(d, 'heal'),
    sip: traits.has('sure-drink'), slick: traits.has('no-hook'),
    ghost: load === 'light' && traits.has('empty-pan') && d.weight === 0 ? T.traits['empty-pan'] : 0,
    firm: traits.has('rooted') ? T.traits.rooted : 0,
  };
}

// ───────── At the lamp and at the smith ─────────

/** How far the foes hear him, against 1: sorts say how far they hear, this is multiplied with it. */
export const loudness = (d: Deeds): number => (Object.values(d.worn).some((id) => T.clothes[id]?.trait === 'soft-step') ? T.traits['soft-step'] : 1);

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
export function improve(d: Deeds, item: string): Deeds | null {
  const p = improvePrice(d, item), have = d.bag[T.improve.item] ?? 0;
  if (!p || have < p.stuff || d.weight < p.weight) return null;
  return { ...d, weight: d.weight - p.weight, up: { ...d.up, [item]: (d.up[item] ?? 0) + 1 }, bag: { ...d.bag, [T.improve.item]: have - p.stuff } };
}
/** Take it all apart again: every rivet comes back. */
export function undo(d: Deeds, item: string): Deeds | null {
  const n = d.up[item] ?? 0;
  if (n === 0 || d.weight < T.improve.undo) return null;
  const back = T.improve.stuff.slice(0, n).reduce((a, b) => a + b, 0), up = { ...d.up };
  delete up[item];
  return { ...d, weight: d.weight - T.improve.undo, up, bag: { ...d.bag, [T.improve.item]: (d.bag[T.improve.item] ?? 0) + back } };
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
