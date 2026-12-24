// Gravewake, what the test subject carries and what he has become: levels paid with grave soil, a weapon, something
// to wear, two rings; and everything that is remembered between two sittings (the save).
// What each thing is called and what it tells about the past is in lore.ts.

import { BARE, type Build, type Move } from './rules';

export type Stat = 'vigor' | 'breath' | 'might' | 'skill';
export const STATS: Stat[] = ['vigor', 'breath', 'might', 'skill'];

export interface Weapon { damage: number; pace: number; reach: number; riposte: number; might: number; skill: number; weight: number }
export interface Armour { taken: number; weight: number }

export const WEAPONS: Record<string, Weapon> = {
  spade: { damage: 20, pace: 1, reach: 2.3, riposte: 75, might: 0.7, skill: 0.3, weight: 3 },
  ledger: { damage: 17, pace: 0.82, reach: 2.1, riposte: 90, might: 0.2, skill: 0.9, weight: 2 },
  glaive: { damage: 24, pace: 1.15, reach: 3.2, riposte: 70, might: 0.6, skill: 0.5, weight: 5 },
  sabre: { damage: 23, pace: 0.95, reach: 2.5, riposte: 110, might: 0.4, skill: 0.8, weight: 3 },
  pick: { damage: 34, pace: 1.35, reach: 2.4, riposte: 95, might: 1.1, skill: 0, weight: 7 },
  mace: { damage: 30, pace: 1.22, reach: 2.6, riposte: 85, might: 0.9, skill: 0.2, weight: 6 },
  wire: { damage: 16, pace: 0.7, reach: 2.4, riposte: 80, might: 0.1, skill: 1.1, weight: 1.5 },
};
export const ARMOURS: Record<string, Armour> = {
  shroud: { taken: 1, weight: 1 }, coat: { taken: 0.9, weight: 3 }, bark: { taken: 0.84, weight: 5 }, livery: { taken: 0.88, weight: 2.5 },
  fur: { taken: 0.8, weight: 6 }, robe: { taken: 0.86, weight: 2 }, casing: { taken: 0.74, weight: 8 },
};
export const RINGS = ['ring-breath', 'ring-stone', 'ring-moth', 'ring-scale', 'ring-root', 'ring-mask', 'ring-bell', 'ring-seat', 'ring-echo'];
export const TAGS = ['tag-debt', 'tag-graft', 'tag-name', 'tag-sleep', 'tag-ascend', 'tag-upload'];
/** What is found on whom, once it is laid to rest for good. */
export const DROPS: Record<string, string[]> = {
  scale: ['ledger'], rider: ['glaive'], heir39: ['sabre'], dreamgiant: ['pick'], hands: ['mace'], tracker: ['wire'],
  infant: ['core-debt', 'ring-scale'], rootmother: ['core-graft', 'ring-root'], first: ['core-name', 'ring-mask'],
  under: ['core-sleep', 'ring-bell'], seat: ['core-ascend', 'ring-seat'], echo: ['core-upload', 'ring-echo'],
  tollman: ['shard-1'], wellfish: ['shard-2'], crowking: ['shard-3'],
};
export const CORES = ['core-debt', 'core-graft', 'core-name', 'core-sleep', 'core-ascend', 'core-upload'];
export const MAX_UP = 5;

/** Everything that is kept. */
export interface State {
  grave: number;
  /** Graves he has sat at: one can be carried from any of them to another. */
  sat: number[];
  laid: string[]; doors: string[]; links: string[];
  soil: number; deaths: number;
  stats: Record<Stat, number>;
  have: string[];
  weapon: string; armour: string; rings: [string, string];
  /** How often each weapon was worked on by the mason. */
  up: Record<string, number>;
  /** Cores that were given to the earth. */
  burnt: string[];
  /** How far the talk with each person has gone. */
  talk: Record<string, number>;
  drop: { x: number; y: number; z: number; soil: number } | null;
  immortal: boolean;
  ending: string;
}
export const fresh = (): State => ({
  grave: 0, sat: [0], laid: [], doors: [], links: [], soil: 0, deaths: 0, stats: { vigor: 0, breath: 0, might: 0, skill: 0 },
  have: ['spade', 'shroud'], weapon: 'spade', armour: 'shroud', rings: ['', ''], up: {}, burnt: [], talk: {}, drop: null, immortal: false, ending: '',
});

export const level = (s: State): number => 1 + STATS.reduce((n, k) => n + s.stats[k], 0);
export const levelCost = (s: State): number => 100 + (level(s) - 1) * 60;
export const upCost = (s: State, weapon: string): number => 150 * ((s.up[weapon] ?? 0) + 1);
export const kindOf = (id: string): 'weapon' | 'armour' | 'ring' | 'core' | 'tag' | 'shard' =>
  (id in WEAPONS ? 'weapon' : id in ARMOURS ? 'armour' : id.startsWith('ring-') ? 'ring' : id.startsWith('core-') ? 'core' : id.startsWith('tag-') ? 'tag' : 'shard');
/** Load against what he can carry: above 0.7 he rolls badly, under 0.3 well. */
export const load = (s: State): number => (WEAPONS[s.weapon].weight + ARMOURS[s.armour].weight) / (10 + s.stats.breath * 0.6);

export function build(s: State): Build {
  const w = WEAPONS[s.weapon], a = ARMOURS[s.armour], ring = (id: string): boolean => s.rings.includes(id);
  const power = (1 + 0.06 * (w.might * s.stats.might + w.skill * s.stats.skill)) * (1 + 0.12 * (s.up[s.weapon] ?? 0));
  const cut = (name: string, windup: number, recover: number, k: number, arc: number, lunge: number): Move =>
    ({ name, windup: windup * w.pace, recover: recover * w.pace, reach: w.reach + (name === 'cut3' ? 0.3 : 0), arc, damage: Math.round(w.damage * k * power), weight: 0, lunge });
  const heavy = load(s);
  return {
    ...BARE,
    hp: 100 + s.stats.vigor * 12 + (ring('ring-stone') ? 25 : 0),
    stamina: 100 + s.stats.breath * 8 + (ring('ring-breath') ? 25 : 0),
    taken: a.taken,
    rollSafe: (heavy > 0.7 ? 0.28 : heavy < 0.3 ? 0.42 : 0.36) + (ring('ring-echo') ? 0.05 : 0),
    deflect: 0.2 + (ring('ring-mask') ? 0.04 : 0),
    flasks: 3 + s.have.filter((i) => i.startsWith('shard-')).length + (ring('ring-root') ? 1 : 0),
    heal: 45 + (ring('ring-bell') ? 20 : 0) + s.stats.vigor * 2,
    riposte: Math.round((w.riposte + (ring('ring-seat') ? 30 : 0)) * (1 + 0.07 * s.stats.skill) * (1 + 0.12 * (s.up[s.weapon] ?? 0))),
    offBalance: Math.min(0.65, 0.35 + 0.012 * s.stats.skill + (ring('ring-scale') ? 0.15 : 0)),
    soilGain: ring('ring-moth') ? 1.2 : 1,
    moves: { cut1: cut('cut1', 0.16, 0.24, 1, 60, 0.5), cut2: cut('cut2', 0.14, 0.26, 1.1, 60, 0.5), cut3: cut('cut3', 0.24, 0.42, 1.6, 75, 0.8), rite: BARE.moves.rite },
  };
}
