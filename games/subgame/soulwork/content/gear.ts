// Everything the hero can carry, and what he can become, in numbers. The why stands in docs/NUMBERS.md; names and tales are in the texts (04).
// One unit for all weight: what a thing weighs and what a fallen foe leaves are the same kind of number.
import type { GearTables } from '../gear/gear';

const tables: GearTables = {
  hero: {
    hp: 100, stamina: 100, bear: 60,
    drinks: 4, heal: 45,
    /** Seconds without effort before stamina comes back, and how much comes back in a second. */
    rest: 0.5, regen: 42,
  },
  // The one with the bowls puts what she is given into the broth: fish and jam make it more, leek and tomato make it better. Marks: content/people.ts.
  gifts: { 'bowls-fish': { drinks: 1 }, 'bowls-leek': { heal: 5 }, 'bowls-tomato': { heal: 5 }, 'bowls-jam': { drinks: 1 } },
  // Share of what he can bear, up to which the grade holds. What a grade does to a roll, to breath and to blows: content/blows.ts, grades.
  tiers: [{ id: 'light', upTo: 0.3 }, { id: 'even', upTo: 0.7 }, { id: 'heavy', upTo: 1 }, { id: 'pressed', upTo: 99 }],
  // Per point: the first number up to `bend` points, the second beyond.
  stats: {
    bone: { of: 'hp', each: [8, 5], bend: 10 },
    breath: { of: 'stamina', each: [5, 3], bend: 10 },
    shoulder: { of: 'bear', each: [3, 2], bend: 20 },
    arm: { of: 'arm', each: [0.04, 0.025], bend: 15 },
    hand: { of: 'hand', each: [0.04, 0.025], bend: 15 },
  },
  level: { first: 20, more: 2 },
  improve: { max: 5, damage: 0.1, stuff: [1, 2, 2, 3, 3], weight: [10, 15, 25, 35, 50], undo: 5, item: 'rivet',
    // From the third step on a weapon may be changed once, for good until it is taken apart.
    cutAt: 3, cuts: { lead: { weight: 1.5, poise: 1.45, pace: 0.9 }, hollow: { weight: 0.5, poise: 0.75, pace: 1.1 } } },

  // `blows`: [damage, balance taken, stamina] as shares of the first three numbers.
  weapons: {
    sword: {
      weight: 6, damage: 20, poise: 12, stamina: 18, arm: 0.5, hand: 0.5, kill: 3.75, backstab: 3.1,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.4, 1.67, 1.22], heavy: [1.9, 2.5, 1.55], 'run-hit': [1.3, 1.5, 1.22], 'roll-hit': [1, 1, 1], 'fall-hit': [3, 5, 1.1] },
    },
    hook: {
      weight: 3, damage: 18, poise: 14, stamina: 12, arm: 0.3, hand: 0.7, kill: 6.5, backstab: 5.5,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.2, 1.3, 1.1], heavy: [1.4, 2.6, 1.8], 'run-hit': [1.2, 1.4, 1.2], 'roll-hit': [1.1, 1, 0.9], 'fall-hit': [2.8, 3, 1.5] },
    },
    pole: {
      weight: 8, damage: 17, poise: 10, stamina: 17, arm: 0.5, hand: 0.5, kill: 4.1, backstab: 3.4,
      blows: { light1: [1, 1, 1], light2: [1.06, 1.1, 1], poke: [0.8, 0.8, 1.2], heavy: [1.53, 2.6, 1.88], 'run-hit': [1.65, 2, 1.53], 'roll-hit': [0.94, 1, 1], 'fall-hit': [3.76, 6, 1.18] },
    },
    maul: {
      weight: 16, damage: 40, poise: 28, stamina: 32, arm: 0.9, hand: 0.1, kill: 2.4, backstab: 1.8,
      blows: { light1: [1, 1, 1], light2: [1.05, 1.06, 1], heavy: [1.45, 1.76, 1.25], 'run-hit': [1.15, 1.3, 1.12], 'roll-hit': [0.9, 0.82, 0.94], 'fall-hit': [2.25, 2.65, 0.94] },
      // Every ten of carried weight make it press harder on the other's balance.
      fed: { per: 10, more: 0.1, most: 0.5 },
    },
    shears: {
      weight: 4, damage: 19, poise: 7, stamina: 17, arm: 0, hand: 1, kill: 5, backstab: 5.5, both: true,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.2, 1.2, 1.1], heavy: [1.6, 1.6, 1.6], 'run-hit': [1.2, 1.4, 1.2], 'roll-hit': [1, 1, 0.9], 'fall-hit': [2.5, 3, 1.5] },
      // Only while he is light, the cut out of a roll goes right through.
      through: { tier: 'light', blow: 'roll-hit', damage: 1.8 },
    },
    // Keeps its own time: each of the three is harder than the one before, but only for one who waits for it.
    pendulum: {
      weight: 14, damage: 30, poise: 22, stamina: 26, arm: 0.7, hand: 0.3, kill: 2.9, backstab: 2.2, early: 0.65,
      blows: { light1: [1, 1, 1], light2: [1.2, 1.2, 1], light3: [1.5, 1.5, 1.1], heavy: [1.7, 2, 1.35], 'run-hit': [1.2, 1.3, 1.1], 'roll-hit': [0.9, 0.9, 0.95], 'fall-hit': [2.6, 3.2, 1] },
    },
    // Its strong blow hurts little: it catches the other one's arm and turns it aside.
    'coat-stand': {
      weight: 9, damage: 18, poise: 13, stamina: 18, arm: 0.4, hand: 0.6, kill: 4.6, backstab: 3.6,
      blows: { light1: [1, 1, 1], light2: [1.05, 1, 1], light3: [1.3, 1.5, 1.2], heavy: [1.1, 2.8, 1.6], 'run-hit': [1.4, 1.6, 1.3], 'roll-hit': [0.95, 1, 0.95], 'fall-hit': [3.3, 5, 1.1] },
    },
    // Only goes straight: nothing beside it, much before it.
    rule: {
      weight: 12, damage: 30, poise: 18, stamina: 25, arm: 0.7, hand: 0.3, kill: 2.9, backstab: 2.2,
      blows: { light1: [1, 1, 1], light2: [1.15, 1.4, 1.1], heavy: [1.7, 2.4, 1.4], 'run-hit': [1.35, 1.5, 1.2], 'roll-hit': [0.85, 0.8, 0.9], 'fall-hit': [2.6, 3.6, 1] },
    },
    // On its line it goes round a shield, the further the lighter its bearer.
    plumb: {
      weight: 4, damage: 16, poise: 9, stamina: 15, arm: 0.2, hand: 0.8, kill: 5.6, backstab: 5,
      blows: { light1: [1, 1, 1], light2: [1.05, 1, 1], light3: [1.35, 1.6, 1.2], heavy: [1.7, 2.4, 1.8], 'run-hit': [1.25, 1.4, 1.2], 'roll-hit': [1, 1, 0.9], 'fall-hit': [3, 3.4, 1.4] },
      far: { light: 1.35, even: 1, heavy: 0.8, pressed: 0.7 },
    },
  },
  /** Nothing in the left hand: the right one is helped. */
  bothHands: { poise: 1.25 },
  // What they do stands in content/blows.ts, shields.
  shields: { lid: { weight: 3 }, door: { weight: 12 }, umbrella: { weight: 1 }, casement: { weight: 4 }, dial: { weight: 2 } },
  // `less`: share of a blow that stays outside. The trait sits on the body piece.
  clothes: {
    'rags-body': { slot: 'body', weight: 1, less: 0, trait: 'quick-breath' },
    'old-shoes': { slot: 'legs', weight: 0, less: 0, trait: 'soft-step' },
    'coat-head': { slot: 'head', weight: 1, less: 0.02 }, 'coat-body': { slot: 'body', weight: 3, less: 0.06, trait: 'sure-drink' },
    'coat-arms': { slot: 'arms', weight: 1, less: 0.02 }, 'coat-legs': { slot: 'legs', weight: 1, less: 0.02 },
    'apron-head': { slot: 'head', weight: 2, less: 0.03 }, 'apron-body': { slot: 'body', weight: 5, less: 0.1, trait: 'no-hook' },
    'apron-arms': { slot: 'arms', weight: 2, less: 0.03 }, 'apron-legs': { slot: 'legs', weight: 2, less: 0.04 },
    'plate-head': { slot: 'head', weight: 4, less: 0.05 }, 'plate-body': { slot: 'body', weight: 12, less: 0.16, trait: 'rooted' },
    'gown-head': { slot: 'head', weight: 0, less: 0 }, 'gown-body': { slot: 'body', weight: 1, less: 0, trait: 'soft-fall' },
    'gown-arms': { slot: 'arms', weight: 0, less: 0 }, 'gown-legs': { slot: 'legs', weight: 0, less: 0 },
    'mover-head': { slot: 'head', weight: 2, less: 0.03 }, 'mover-body': { slot: 'body', weight: 5, less: 0.09, trait: 'padded' },
    'mover-arms': { slot: 'arms', weight: 1, less: 0.02 }, 'mover-legs': { slot: 'legs', weight: 1, less: 0.02 },
    'robe-head': { slot: 'head', weight: 1, less: 0.01 }, 'robe-body': { slot: 'body', weight: 2, less: 0.04, trait: 'quick-hands' },
    'robe-arms': { slot: 'arms', weight: 0, less: 0.01 }, 'robe-legs': { slot: 'legs', weight: 1, less: 0.02 },
    'plate-arms': { slot: 'arms', weight: 3, less: 0.05 }, 'plate-legs': { slot: 'legs', weight: 5, less: 0.06 },
  },
  traits: { 'quick-breath': 0.35, 'empty-pan': 0.05, 'lead-tongue': 10, rooted: 1, 'soft-step': 0.5, 'soft-fall': 0.4, padded: 0.35, thimble: 1.5, doorbell: 9, 'quick-hands': 0.5 },
  charms: { 'empty-pan': { weight: 0 }, 'luggage-tag': { weight: 0 }, 'lead-tongue': { weight: 0 }, 'beam-star': { weight: 0 }, doorbell: { weight: 0 }, thimble: { weight: 0 } },
  shop: { lid: { price: 15, count: 1 }, 'coat-body': { price: 18, count: 1 }, 'coat-head': { price: 6, count: 1 }, 'coat-arms': { price: 6, count: 1 }, 'coat-legs': { price: 6, count: 1 }, rivet: { price: 40, count: 1 }, crumb: { price: 1, count: 99 } },
  /** Weight in one piece of lead that falls out of a boss. */
  lump: 5,
  /** What a common foe has in its hands: the chance each time, and the time at which it surely lets go. */
  loot: { chance: 0.12, sure: 10 },
  start: { stats: { bone: 0, breath: 0, shoulder: 0, arm: 0, hand: 0 }, bag: { 'rags-body': 1 }, worn: { body: 'rags-body' } },
};
export default tables;
