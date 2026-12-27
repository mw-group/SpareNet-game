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
  // Only she who tends the lamps can better the flask: one thing, one step. Ten of each lie in the ten areas, one of each in every area.
  flask: { most: 10, more: { drinks: 1, item: 'flask-more' }, better: { heal: 5, item: 'flask-better' } },
  // Games begun before that: what the one with the bowls put into the broth counts as a step. Marks: content/people.ts.
  gifts: { 'bowls-fish': 'more', 'bowls-jam': 'more', 'bowls-leek': 'better', 'bowls-tomato': 'better' },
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
  improve: { max: 5, damage: 0.1, stuff: [1, 2, 2, 3, 3], weight: [10, 15, 25, 35, 50], undo: 5, swap: 10, item: 'rivet',
    // From the third step on a weapon may be changed once, for good until it is taken apart.
    cutAt: 3, cuts: { lead: { weight: 1.5, poise: 1.45, pace: 0.9 }, hollow: { weight: 0.5, poise: 0.75, pace: 1.1 } } },

  // `blows`: [damage, balance taken, stamina] as shares of the first three numbers.
  weapons: {
    sword: {
      sort: 'short', weight: 6, damage: 20, poise: 12, stamina: 18, arm: 0.5, hand: 0.5, kill: 3.75, backstab: 3.1,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.4, 1.67, 1.22], heavy: [1.9, 2.5, 1.55], 'run-hit': [1.3, 1.5, 1.22], 'roll-hit': [1, 1, 1], 'fall-hit': [3, 5, 1.1] },
    },
    hook: {
      sort: 'axe', weight: 7, damage: 27, poise: 17, stamina: 20, arm: 0.7, hand: 0.3, kill: 3.3, backstab: 2.7,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.35, 1.6, 1.25], heavy: [1.55, 2.3, 1.5], 'run-hit': [1.2, 1.4, 1.2], 'roll-hit': [0.92, 0.9, 0.95], 'fall-hit': [2.7, 3.8, 1.1] },
    },
    // Lighter than the hook and for both arm and hand; it drags nobody near.
    'kindling-axe': {
      sort: 'axe', weight: 5, damage: 25, poise: 14, stamina: 17, arm: 0.5, hand: 0.5, kill: 3.5, backstab: 2.9,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.35, 1.6, 1.25], heavy: [1.55, 2.3, 1.5], 'run-hit': [1.2, 1.4, 1.2], 'roll-hit': [0.92, 0.9, 0.95], 'fall-hit': [2.7, 3.8, 1.1] },
    },
    pole: {
      sort: 'spear', weight: 8, damage: 16, poise: 10, stamina: 17, arm: 0.5, hand: 0.5, kill: 4.1, backstab: 3.4,
      blows: { light1: [1, 1, 1], light2: [1.06, 1.1, 1], poke: [0.8, 0.8, 1.2], heavy: [1.53, 2.6, 1.88], 'run-hit': [1.65, 2, 1.53], 'roll-hit': [0.94, 1, 1], 'fall-hit': [3.76, 6, 1.18] },
    },
    maul: {
      sort: 'hammer', weight: 16, damage: 40, poise: 28, stamina: 32, arm: 0.9, hand: 0.1, kill: 2.4, backstab: 1.8,
      blows: { light1: [1, 1, 1], light2: [1.05, 1.06, 1], heavy: [1.45, 1.76, 1.25], 'run-hit': [1.15, 1.3, 1.12], 'roll-hit': [0.9, 0.82, 0.94], 'fall-hit': [2.25, 2.65, 0.94] },
      // Every ten of carried weight make it press harder on the other's balance.
      fed: { per: 10, more: 0.1, most: 0.5 },
    },
    shears: {
      sort: 'short', weight: 3, damage: 18, poise: 9, stamina: 15, arm: 0.1, hand: 0.9, kill: 4.6, backstab: 4.4,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.4, 1.67, 1.22], heavy: [1.9, 2.5, 1.55], 'run-hit': [1.3, 1.5, 1.22], 'roll-hit': [1, 1, 1], 'fall-hit': [3, 5, 1.1] },
      // Only while he is light, the cut out of a roll goes right through.
      through: { tier: 'light', blow: 'roll-hit', damage: 1.8 },
    },
    // Keeps its own time: each of the three is harder than the one before, but only for one who waits for it.
    pendulum: {
      sort: 'hammer', weight: 14, damage: 35, poise: 22, stamina: 24, arm: 0.7, hand: 0.3, kill: 2.9, backstab: 2.2, early: 0.65,
      blows: { light1: [1, 1, 1], light2: [1.2, 1.2, 1], light3: [1.5, 1.5, 1.1], heavy: [1.7, 2, 1.35], 'run-hit': [1.2, 1.3, 1.1], 'roll-hit': [0.9, 0.9, 0.95], 'fall-hit': [2.6, 3.2, 1] },
    },
    // Its strong blow hurts little: it catches the other one's arm and turns it aside.
    'coat-stand': {
      sort: 'spear', weight: 9, damage: 21, poise: 13, stamina: 17, arm: 0.4, hand: 0.6, kill: 4.6, backstab: 3.6,
      blows: { light1: [1, 1, 1], light2: [1.05, 1, 1], light3: [1.3, 1.5, 1.2], heavy: [1.1, 2.8, 1.6], 'run-hit': [1.4, 1.6, 1.3], 'roll-hit': [0.95, 1, 0.95], 'fall-hit': [3.3, 5, 1.1] },
    },
    // Only goes straight: nothing beside it, much before it.
    rule: {
      sort: 'great', weight: 14, damage: 44, poise: 26, stamina: 30, arm: 0.8, hand: 0.2, kill: 2.5, backstab: 1.9, both: true,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.12, 1.15, 1.08], heavy: [1.6, 2.1, 1.35], 'run-hit': [1.15, 1.3, 1.12], 'roll-hit': [0.9, 0.85, 0.94], 'fall-hit': [2.4, 3.2, 1] },
    },
    // The blade of the cutting bench: it sweeps like the others, and its strong blow comes down broad but near.
    'lead-cutter': {
      sort: 'great', weight: 15, damage: 43, poise: 28, stamina: 30, arm: 0.8, hand: 0.2, kill: 2.5, backstab: 1.9, both: true,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.12, 1.15, 1.08], heavy: [1.6, 2.1, 1.35], 'run-hit': [1.15, 1.3, 1.12], 'roll-hit': [0.9, 0.85, 0.94], 'fall-hit': [2.4, 3.2, 1] },
    },
    // The lighter of the first two great swords, and a little shorter.
    'minute-hand': {
      sort: 'great', weight: 12, damage: 42, poise: 24, stamina: 28, arm: 0.8, hand: 0.2, kill: 2.6, backstab: 2, both: true,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.12, 1.15, 1.08], heavy: [1.6, 2.1, 1.35], 'run-hit': [1.15, 1.3, 1.12], 'roll-hit': [0.9, 0.85, 0.94], 'fall-hit': [2.4, 3.2, 1] },
    },
    // On its line it goes round a shield, the further the lighter its bearer.
    plumb: {
      sort: 'hammer', weight: 4, damage: 16, poise: 9, stamina: 15, arm: 0.2, hand: 0.8, kill: 5.6, backstab: 5,
      blows: { light1: [1, 1, 1], light2: [1.05, 1, 1], light3: [1.35, 1.6, 1.2], heavy: [1.7, 2.4, 1.8], 'run-hit': [1.25, 1.4, 1.2], 'roll-hit': [1, 1, 0.9], 'fall-hit': [3, 3.4, 1.4] },
      far: { light: 1.35, even: 1, heavy: 0.8, pressed: 0.7 },
    },
    // Second batch, docs/NUMBERS.md 12: nothing of it has been fought with yet. Their moves are still to come in content/blows.ts.
    // The strong blow pours out what is in it; one ladleful.
    ladle: {
      sort: 'spear', weight: 10, damage: 27, poise: 14, stamina: 19, arm: 0.5, hand: 0.5, kill: 3.4, backstab: 2.7,
      blows: { light1: [1, 1, 1], light2: [1.05, 1, 1], light3: [1.35, 1.6, 1.2], heavy: [0.5, 1, 1.4], 'run-hit': [1.3, 1.5, 1.2], 'roll-hit': [0.95, 1, 0.95], 'fall-hit': [3, 4.6, 1.1] },
      pool: { wide: 2, stays: 8, slow: 0.35 },
    },
    // Thrown, each for one of the weight he carries. Five stick in a foe, a sixth springs off and does nothing.
    'casting-spike': {
      sort: 'short', weight: 0, damage: 19, poise: 11, stamina: 13, arm: 0.2, hand: 0.8, kill: 4.5, backstab: 4,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], heavy: [0.55, 0.55, 1.2], 'run-hit': [1.2, 1.3, 1.2], 'roll-hit': [1, 1, 0.9], 'fall-hit': [2.8, 3, 1.4] },
      thrown: { price: 1, most: 5, slow: 0.04, boss: 0.02 },
    },
    // Every blow that lands takes one of what the foe would have left, never more than that.
    'hand-scale': {
      sort: 'hammer', weight: 3, damage: 17, poise: 9, stamina: 13, arm: 0.3, hand: 0.7, kill: 4.9, backstab: 4.4,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.3, 1.5, 1.1], heavy: [1.6, 2.4, 1.7], 'run-hit': [1.2, 1.4, 1.2], 'roll-hit': [1, 1, 0.9], 'fall-hit': [3, 3.6, 1.4] },
      takes: 1,
    },
    // Cold as written; hot for a while after a rest.
    'smoothing-iron': {
      sort: 'hammer', weight: 9, damage: 22, poise: 12, stamina: 18, arm: 0.7, hand: 0.3, kill: 3.6, backstab: 2.9,
      blows: { light1: [1, 1, 1], light2: [1.05, 1, 1], heavy: [1.6, 2, 1.5], 'run-hit': [1.25, 1.4, 1.2], 'roll-hit': [1, 1, 0.95], 'fall-hit': [2.8, 3.8, 1.1] },
      hot: { stays: 150, damage: 1.3, poise: 1.5 },
    },
    // The strong blow leaves it standing in the ground.
    'prop-post': {
      sort: 'spear', weight: 18, damage: 42, poise: 30, stamina: 33, arm: 0.9, hand: 0.1, kill: 2.3, backstab: 1.7,
      blows: { light1: [1, 1, 1], light2: [1.05, 1.05, 1], heavy: [1.2, 1.5, 1.25], 'run-hit': [1.15, 1.3, 1.1], 'roll-hit': [0.9, 0.8, 0.95], 'fall-hit': [2.2, 2.5, 0.95] },
      stands: { stays: 20, blows: 3 },
    },
    // Third batch, docs/NUMBERS.md 14: fought with by the program, not by people.
    // Hardly hurts and sends far. Whoever is pushed against something that stands is dazed; one who sits on the ground cannot be moved.
    'push-board': {
      sort: 'hammer', weight: 14, damage: 25, poise: 22, stamina: 25, arm: 0.8, hand: 0.2, kill: 6, backstab: 4,
      blows: { light1: [1, 1, 1], light2: [1.05, 1.05, 1], heavy: [1.3, 2.2, 1.45], 'run-hit': [1.2, 1.5, 1.2], 'roll-hit': [0.9, 0.8, 0.95], 'fall-hit': [3, 3.4, 1] },
      sends: { far: 4.5, wall: 1.6 },
    },
    // The strong blow throws a loop: for a while the foe gets no farther than the rope is long. A boss only goes slower.
    'rope-spool': {
      sort: 'hammer', weight: 4, damage: 18, poise: 10, stamina: 14, arm: 0.3, hand: 0.7, kill: 4.8, backstab: 4.3,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.3, 1.5, 1.15], heavy: [0.3, 0.5, 1.4], 'run-hit': [1.2, 1.4, 1.2], 'roll-hit': [1, 1, 0.9], 'fall-hit': [2.9, 3.4, 1.4] },
      binds: { long: 4, stays: 6, boss: 0.15 },
    },
    // Blow after blow into the same foe goes deeper, up to the fifth; another one, or three seconds, and it begins again.
    'rust-knife': {
      sort: 'short', weight: 4, damage: 14, poise: 8, stamina: 12, arm: 0.4, hand: 0.6, kill: 6, backstab: 5,
      blows: { light1: [1, 1, 1], light2: [1, 1, 1], light3: [1.15, 1.3, 1.1], heavy: [1.5, 2.2, 1.7], 'run-hit': [1.2, 1.4, 1.2], 'roll-hit': [1, 1, 0.9], 'fall-hit': [3, 3.6, 1.5] },
      deeper: { each: 0.1, most: 4, within: 3 },
    },
  },
  /** Nothing in the left hand: the right one is helped. */
  bothHands: { poise: 1.25 },
  // What they do stands in content/blows.ts, shields.
  shields: { lid: { weight: 3 }, door: { weight: 12 }, umbrella: { weight: 1 }, casement: { weight: 4 }, dial: { weight: 2 }, 'half-mold': { weight: 5 }, 'paving-shield': { weight: 14 }, quilt: { weight: 6 } },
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
    'lined-head': { slot: 'head', weight: 1, less: 0.02 }, 'lined-body': { slot: 'body', weight: 3, less: 0.06, trait: 'sewn-in' },
    'lined-arms': { slot: 'arms', weight: 1, less: 0.01 }, 'lined-legs': { slot: 'legs', weight: 1, less: 0.02 },
    'caster-head': { slot: 'head', weight: 2, less: 0.03 }, 'caster-body': { slot: 'body', weight: 3, less: 0.08, trait: 'oiled' },
    'caster-arms': { slot: 'arms', weight: 1, less: 0.02 }, 'caster-legs': { slot: 'legs', weight: 2, less: 0.03 },
    // The body piece takes more off the blow the heavier he goes: 10, 16, 24, 30 in a hundred for the whole set.
    'bearer-head': { slot: 'head', weight: 2, less: 0.02 }, 'bearer-body': { slot: 'body', weight: 6, less: 0.04, laden: { light: 0, even: 0.06, heavy: 0.14, pressed: 0.2 } },
    'bearer-arms': { slot: 'arms', weight: 1, less: 0.02 }, 'bearer-legs': { slot: 'legs', weight: 2, less: 0.02 },
    // Everyday clothes of the white city: next to no weight, and the best there is for one who goes light.
    'plain-head': { slot: 'head', weight: 0, less: 0.02 }, 'plain-body': { slot: 'body', weight: 1, less: 0.06, trait: 'at-rest' },
    'plain-arms': { slot: 'arms', weight: 0, less: 0.02 }, 'plain-legs': { slot: 'legs', weight: 0, less: 0.02 },
    'plate-arms': { slot: 'arms', weight: 3, less: 0.05 }, 'plate-legs': { slot: 'legs', weight: 5, less: 0.06 },
  },
  traits: { 'quick-breath': 0.35, 'empty-pan': 0.05, 'lead-tongue': 10, rooted: 1, 'soft-step': 0.5, 'soft-fall': 0.4, padded: 0.35, thimble: 1.5, doorbell: 9, 'quick-hands': 0.5, 'sewn-in': 20, oiled: 1, 'at-rest': 1.6, 'loose-end': 0.5, 'ear-tube': 12 },
  charms: { 'empty-pan': { weight: 0 }, 'luggage-tag': { weight: 0 }, 'lead-tongue': { weight: 0 }, 'beam-star': { weight: 0 }, doorbell: { weight: 0 }, thimble: { weight: 0 }, 'clothes-peg': { weight: 0 }, 'carry-strap': { weight: 0 }, 'loose-end': { weight: 0 }, 'ear-tube': { weight: 0 } },
  shop: { lid: { price: 15, count: 1 }, 'coat-body': { price: 18, count: 1 }, 'coat-head': { price: 6, count: 1 }, 'coat-arms': { price: 6, count: 1 }, 'coat-legs': { price: 6, count: 1 }, rivet: { price: 40, count: 1 }, crumb: { price: 1, count: 99 } },
  // The three windows of the street (street.ts). Each thing is sold once; what is left stands in the street for nothing when they have gone.
  shops: {
    'shop-a': { step: 15, goods: [{ item: 'crumb', price: 12, count: 8 }, { item: 'lined-head', price: 14 }, { item: 'pillow', price: 14, count: 2 }, { item: 'lined-legs', price: 16 }] },
    'shop-b': { step: 15, goods: [{ item: 'lined-arms', price: 14 }, { item: 'rivet', price: 40 }, { item: 'crumb', price: 12, count: 8 }] },
    'shop-c': { step: 15, goods: [{ item: 'clothes-peg', price: 18 }, { item: 'crumb', price: 12, count: 8 }, { item: 'pillow', price: 18, count: 3 }] },
  },
  /** Weight in one piece of lead that falls out of a boss. */
  lump: 5,
  /** What a common foe has in its hands: the chance each time, and the time at which it surely lets go. */
  loot: { chance: 0.12, sure: 10 },
  start: { stats: { bone: 0, breath: 0, shoulder: 0, arm: 0, hand: 0 }, bag: { 'rags-body': 1 }, worn: { body: 'rags-body' } },
};
export default tables;
