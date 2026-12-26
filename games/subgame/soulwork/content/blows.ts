// The blows of the weapons and the times of everything a body can do: when it hits, when it is over, when the next thing may
// begin, how far it goes. Damage, push, guard and cost are the first guess; gear/ puts in the final ones by name.
// The platform keeps this file; it is not part of the built game. What the words mean stands in fight/types.ts.

import type { Common, Move, Shield } from '../fight/types';

const common: Common = {
  acts: {
    hurt: { time: 0.5, roll: 0.34, block: 0.38 }, 'hurt-big': { time: 0.9, roll: 0.72, block: 0.76 }, down: { time: 1.1 }, rise: { time: 0.8, roll: 0.62, block: 0.7 },
    'guard-hit': { time: 0.35, roll: 0.16, next: 0.2, walk: 0.24 }, 'guard-broken': { time: 1.6 }, bounce: { time: 0.62, roll: 0.5, block: 0.5 }, clang: { time: 0.58, roll: 0.42, block: 0.44 },
    drink: { time: 1.1, roll: 0.95 }, kill: { time: 1.6 }, killed: { time: 1.6 }, backstab: { time: 1.5 }, stabbed: { time: 1.5 }, backstep: { time: 0.46, next: 0.3, roll: 0.36, block: 0.32 },
    roll: { time: 0.62 }, caught: { time: 1.2 }, toss: { time: 0.72, roll: 0.5, next: 0.56, block: 0.52 }, 'hard-landing': { time: 0.7, roll: 0.55 },
  },
  grades: {
    light: { metres: 4.2, time: 0.55, safe: 0.38, run: 1.1, back: 1.1, push: 0.85, firm: 0 }, even: { metres: 3.6, time: 0.62, safe: 0.32, run: 1, back: 1, push: 1, firm: 0 },
    heavy: { metres: 2.6, time: 0.78, safe: 0.22, run: 0.85, back: 0.85, push: 1.3, firm: 1 }, pressed: { metres: 1.2, time: 0.6, safe: 0, run: 0, back: 0.65, push: 1.5, firm: 2 },
  },
  speed: { walk: 1.6, jog: 4.4, run: 6.6, guard: 2.2, drink: 1.3 },
  cost: { roll: 22, backstep: 12, run: 13, parry: 6 }, backstep: { metres: 1.7, safe: 0.16 },
  buffer: 0.42, fresh: 0.4, calm: 3, whole: 0.35, bite: { kill: 0.6, backstab: 0.55 }, gulp: 0.62, open: 2.2, toss: { at: 0.3, far: 11, speed: 15, damage: 4, things: { pillow: { far: 2.2, speed: 3.6, damage: 0, lies: true } } },
};

const m = (id: string, hit: number, miss: number, free: number, damage: number, push: number, cost: number, rest: Partial<Move> & { reach: number }): Move =>
  ({ id, hit, miss, free, damage, push, cost, guard: damage, force: 1, parry: true, turn: 420, lock: hit - 0.08, stop: 0.05, shove: 0.35, ...rest });

/** The straight sword: turns with its bearer, left, right, then from above. The strong blow steps back first and thrusts out of it. */
const sword: Record<string, Move> = {
  light1: m('light1', 0.28, 0.38, 0.86, 20, 12, 18, { shape: 'sweep', path: [75, -65], reach: 2.2, step: 0.6, from: 0.12, to: 0.32, next: 0.5, roll: 0.54, block: 0.6, hard: 1, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.24, 0.34, 0.84, 20, 12, 18, { shape: 'sweep', path: [-75, 65], reach: 2.2, step: 0.6, from: 0.08, to: 0.28, next: 0.5, roll: 0.52, block: 0.58, hard: 1, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.4, 0.5, 1.08, 28, 20, 22, { shape: 'thrust', wide: 0.32, reach: 2.4, step: 0.9, from: 0.2, to: 0.44, next: 0.78, roll: 0.76, force: 2, stop: 0.08, shove: 0.7, hard: 1, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.6, 0.72, 1.3, 38, 30, 28, { shape: 'thrust', wide: 0.2, reach: 2.75, steps: [[0.04, 0.26, -1.1], [0.42, 0.66, 1.9]], next: 0.98, roll: 0.95, force: 2, through: true, counter: 1.35, stop: 0.09, shove: 0.6, lock: 0.5, then: { light: 'light2' } }),
  'run-hit': m('run-hit', 0.3, 0.42, 0.98, 26, 18, 22, { shape: 'sweep', path: [80, -60], reach: 2.3, step: 1.7, from: 0, to: 0.36, next: 0.66, roll: 0.68, force: 2, stop: 0.07, shove: 0.6, hard: 1, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.2, 0.3, 0.78, 20, 12, 18, { shape: 'thrust', wide: 0.24, reach: 2.4, step: 0.8, from: 0, to: 0.24, next: 0.46, roll: 0.5, hard: 1, then: { light: 'light2' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 0.9, 60, 60, 20, { shape: 'burst', reach: 1.5, force: 3, parry: false, roll: 0.7, stop: 0.12, shove: 0.8 }),
  kill: m('kill', 0.6, 0.6, 1.6, 75, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.14 }), backstab: m('backstab', 0.55, 0.55, 1.5, 62, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.14 }),
};

/** The weight on a pole: slow, wide, not to be stopped once it moves. Held back it comes down like a gate. */
const maul: Record<string, Move> = {
  light1: m('light1', 0.54, 0.72, 1.45, 40, 34, 32, { shape: 'sweep', path: [105, -95], reach: 2.7, step: 0.9, from: 0.34, to: 0.66, next: 1.06, roll: 1.08, block: 1.16, force: 2, turn: 200, lock: 0.42, armour: [0.26, 0.74, 1], stop: 0.13, shove: 1.1, hard: 3, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.5, 0.68, 1.5, 42, 36, 32, { shape: 'sweep', path: [-105, 95], reach: 2.7, step: 0.9, from: 0.3, to: 0.62, next: 1.1, roll: 1.1, block: 1.18, force: 2, turn: 200, lock: 0.38, armour: [0.2, 0.7, 1], stop: 0.13, shove: 1.1, hard: 3, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.82, 0.92, 1.85, 58, 60, 40, { shape: 'thrust', wide: 0.45, reach: 2.7, step: 0.8, from: 0.56, to: 0.84, roll: 1.42, force: 3, turn: 150, lock: 0.66, armour: [0.3, 0.94, 2], charge: { at: 0.5, most: 0.9, times: 1.5 }, stop: 0.18, shove: 1.6, through: true, parry: false,
    more: [{ shape: 'burst', at: [0, 2.2], reach: 1.7, hit: 0.86, miss: 0.94, share: 0.35 }] }),
  'run-hit': m('run-hit', 0.56, 0.72, 1.5, 46, 44, 36, { shape: 'thrust', wide: 0.45, reach: 2.6, step: 2.2, from: 0, to: 0.6, roll: 1.2, force: 3, turn: 90, armour: [0.2, 0.74, 1], stop: 0.16, shove: 1.3, through: true }),
  'roll-hit': m('roll-hit', 0.44, 0.58, 1.3, 36, 28, 30, { shape: 'sweep', path: [-90, 60], reach: 2.6, step: 0.6, from: 0.1, to: 0.5, next: 0.96, roll: 1, force: 2, turn: 200, stop: 0.12, shove: 1, hard: 3, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.12, 1.3, 90, 90, 30, { shape: 'burst', reach: 2.2, force: 3, parry: false, roll: 1.05, stop: 0.16, shove: 1.4 }),
  kill: m('kill', 0.6, 0.6, 1.6, 95, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.2 }), backstab: m('backstab', 0.55, 0.55, 1.5, 72, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.2 }),
};

/** The beam of a scale: keeps others one step away, thrusts from behind the shield, useless when they stand on one's feet. */
const pole: Record<string, Move> = {
  light1: m('light1', 0.32, 0.44, 0.88, 17, 10, 17, { shape: 'thrust', wide: 0.16, inner: 0.8, reach: 3.5, step: 0.35, from: 0.18, to: 0.36, next: 0.58, roll: 0.58, block: 0.56, point: { from: 2.4, times: 1.25 }, tip: 1.5, counter: 1.4, hard: 2, stop: 0.04, shove: 0.55, lock: 0.24, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.26, 0.38, 0.92, 18, 11, 17, { shape: 'thrust', wide: 0.16, inner: 0.8, reach: 3.7, step: 0.6, from: 0.12, to: 0.32, next: 0.6, roll: 0.6, block: 0.58, point: { from: 2.6, times: 1.25 }, tip: 1.5, counter: 1.4, hard: 2, stop: 0.04, shove: 0.55, lock: 0.18, then: { light: 'light1', heavy: 'heavy' } }),
  poke: m('poke', 0.36, 0.48, 0.94, 14, 9, 20, { shape: 'thrust', wide: 0.15, inner: 0.8, reach: 2.75, next: 0.66, roll: 0.62, cover: 0.94, point: { from: 1.9, times: 1.25 }, tip: 1.4, counter: 1.3, hard: 2, shove: 0.5, turn: 200, then: { light: 'poke', heavy: 'heavy' } }),
  heavy: m('heavy', 0.56, 0.86, 1.42, 26, 26, 32, { shape: 'sweep', path: [150, -190], inner: 0.7, reach: 3.2, step: -0.5, from: 0.1, to: 0.4, roll: 1.1, block: 1.16, tip: 1.3, force: 2, turn: 240, stop: 0.07, shove: 1.7, hard: 2, then: { light: 'light2' } }),
  'run-hit': m('run-hit', 0.3, 0.56, 1.1, 28, 20, 26, { shape: 'thrust', wide: 0.2, inner: 0.6, reach: 3.5, step: 3.2, from: 0, to: 0.56, roll: 0.84, point: { from: 2.4, times: 1.25 }, tip: 1.2, counter: 1.5, force: 2, turn: 60, stop: 0.09, shove: 1.2, hard: 2 }),
  'roll-hit': m('roll-hit', 0.24, 0.36, 0.86, 16, 10, 17, { shape: 'sweep', path: [-80, 70], band: [0, 0.9], reach: 2.9, next: 0.56, roll: 0.58, tip: 1.2, hard: 2, shove: 0.6, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 1, 64, 60, 20, { shape: 'burst', reach: 1.4, force: 3, parry: false, roll: 0.8, stop: 0.12, shove: 0.8 }),
  kill: m('kill', 0.6, 0.6, 1.6, 70, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.11 }), backstab: m('backstab', 0.55, 0.55, 1.5, 58, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.11 }),
};

/** The cargo hook: short and quick, for whoever dares to stand near. The strong one hooks in and tears the other one off his balance. */
const hook: Record<string, Move> = {
  light1: m('light1', 0.2, 0.29, 0.62, 14, 8, 12, { shape: 'sweep', path: [70, -50], reach: 1.65, step: 0.5, from: 0.06, to: 0.22, next: 0.36, roll: 0.38, block: 0.42, hard: 1, stop: 0.04, shove: 0.15, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.17, 0.26, 0.6, 14, 8, 12, { shape: 'sweep', path: [-70, 50], reach: 1.65, step: 0.45, from: 0.04, to: 0.2, next: 0.34, roll: 0.36, block: 0.4, hard: 1, stop: 0.04, shove: 0.15, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.26, 0.36, 0.84, 17, 11, 13, { shape: 'thrust', wide: 0.35, reach: 1.8, step: 0.7, from: 0.08, to: 0.3, next: 0.56, roll: 0.54, hard: 1, stop: 0.07, shove: 0.4, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.44, 0.56, 1.12, 20, 21, 22, { shape: 'thrust', wide: 0.35, reach: 2.2, step: 0.9, from: 0.2, to: 0.48, next: 0.74, roll: 0.8, force: 2, pull: 1.05, stop: 0.1, shove: 0, through: true, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.24, 0.36, 0.8, 17, 11, 14, { shape: 'sweep', path: [80, -50], reach: 1.8, step: 1.8, from: 0, to: 0.3, next: 0.5, roll: 0.54, hard: 1, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.14, 0.24, 0.58, 15, 8, 11, { shape: 'sweep', path: [-80, 60], reach: 1.7, step: 0.6, from: 0, to: 0.18, next: 0.32, roll: 0.38, hard: 1, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 0.85, 39, 24, 18, { shape: 'burst', reach: 1.3, force: 3, parry: false, roll: 0.64, stop: 0.12, shove: 0.6 }),
  kill: m('kill', 0.6, 0.6, 1.6, 91, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }), backstab: m('backstab', 0.55, 0.55, 1.5, 77, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }),
};

/** The rope shears, taken apart: a blade in each hand, two cuts to every blow, and no hand left for a shield. */
const shears: Record<string, Move> = {
  light1: m('light1', 0.22, 0.3, 0.8, 22, 7, 17, { shape: 'sweep', path: [80, -40], reach: 1.95, step: 0.7, from: 0.04, to: 0.4, next: 0.54, roll: 0.5, hard: 1, stop: 0.03, shove: 0.2, more: [{ shape: 'sweep', path: [-80, 40], reach: 1.95, hit: 0.36, miss: 0.44, share: 0.6 }], then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.2, 0.28, 0.82, 22, 7, 17, { shape: 'sweep', path: [-80, 60], reach: 1.95, step: 0.7, from: 0.04, to: 0.38, next: 0.54, roll: 0.5, hard: 1, stop: 0.03, shove: 0.2, more: [{ shape: 'sweep', path: [80, -60], reach: 1.95, hit: 0.34, miss: 0.42, share: 0.6 }], then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.3, 0.42, 1, 26, 8, 19, { shape: 'sweep', path: [200, -160], reach: 2.05, step: 0.6, from: 0.08, to: 0.36, next: 0.74, roll: 0.7, hard: 1, stop: 0.06, shove: 0.5, then: { light: 'light1', heavy: 'heavy' } }),
  // Both blades close like shears.
  heavy: m('heavy', 0.5, 0.6, 1.2, 35, 11, 27, { shape: 'thrust', wide: 0.42, reach: 2.2, step: 1.6, from: 0.24, to: 0.54, next: 0.88, roll: 0.86, force: 2, counter: 1.4, stop: 0.09, shove: 0.5, through: true, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.24, 0.4, 0.9, 26, 10, 20, { shape: 'sweep', path: [100, -100], reach: 2, step: 2.4, from: 0, to: 0.36, next: 0.6, roll: 0.6, hard: 1, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.12, 0.3, 0.7, 22, 7, 15, { shape: 'sweep', path: [120, -120], reach: 2, step: 1.3, from: 0, to: 0.28, next: 0.44, roll: 0.42, hard: 1, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 0.9, 55, 21, 25, { shape: 'burst', reach: 1.5, force: 3, parry: false, roll: 0.7, stop: 0.12, shove: 0.7 }),
  kill: m('kill', 0.6, 0.6, 1.6, 110, 0, 0, { reach: 2, stop: 0.12 }), backstab: m('backstab', 0.55, 0.55, 1.5, 121, 0, 0, { reach: 2, stop: 0.12 }),
};

for (const q of Object.values(shears)) q.cuts = true;

/** The pendulum of a clock: it goes at its own pace, to and fro. Whoever waits for it strikes harder with each of the three; whoever hurries it gets little. */
const beat: Move['beat'] = { wide: 0.13, rash: 0.65 };
const pendulum: Record<string, Move> = {
  light1: m('light1', 0.46, 0.62, 1.4, 30, 24, 25, { shape: 'sweep', path: [95, -90], reach: 2.35, step: 0.8, from: 0.24, to: 0.54, next: 0.98, roll: 1, block: 1.08, force: 2, turn: 240, lock: 0.34, stop: 0.1, shove: 0.9, hard: 2, beat, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.46, 0.62, 1.4, 36, 28, 25, { shape: 'sweep', path: [-95, 90], reach: 2.35, step: 0.8, from: 0.24, to: 0.54, next: 0.98, roll: 1, block: 1.08, force: 2, turn: 240, lock: 0.34, stop: 0.1, shove: 0.9, hard: 2, beat, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.46, 0.62, 1.4, 45, 36, 27, { shape: 'sweep', path: [100, -95], reach: 2.35, step: 0.8, from: 0.24, to: 0.54, next: 0.98, roll: 1, block: 1.08, force: 2, turn: 240, lock: 0.34, stop: 0.13, shove: 0.9, hard: 2, beat, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.7, 0.8, 1.6, 46, 42, 34, { shape: 'thrust', wide: 0.42, reach: 2.45, step: 0.9, from: 0.44, to: 0.72, roll: 1.2, force: 3, turn: 180, lock: 0.56, stop: 0.14, shove: 1.3, through: true, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.44, 0.58, 1.25, 36, 30, 28, { shape: 'sweep', path: [100, -80], reach: 2.35, step: 2, from: 0, to: 0.5, roll: 1, force: 2, turn: 120, stop: 0.11, shove: 1, hard: 2 }),
  'roll-hit': m('roll-hit', 0.34, 0.46, 1.08, 28, 22, 24, { shape: 'sweep', path: [-90, 70], reach: 2.3, step: 0.7, from: 0.06, to: 0.4, next: 0.86, roll: 0.84, force: 2, stop: 0.09, shove: 0.8, hard: 2, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 1.1, 76, 76, 26, { shape: 'burst', reach: 1.8, force: 3, parry: false, roll: 0.9, stop: 0.14, shove: 1.1 }),
  kill: m('kill', 0.6, 0.6, 1.6, 84, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.17 }), backstab: m('backstab', 0.55, 0.55, 1.5, 66, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.17 }),
};

/** A coat stand: long, clumsy near by. The strong blow first holds out its forked hooks and wrings away whatever is caught in them. */
const stand: Record<string, Move> = {
  light1: m('light1', 0.4, 0.54, 1.06, 22, 16, 21, { shape: 'sweep', path: [65, -55], inner: 0.6, reach: 3, step: 0.4, from: 0.2, to: 0.44, next: 0.74, roll: 0.74, block: 0.76, tip: 1.3, hard: 2, stop: 0.06, shove: 0.7, turn: 320, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.36, 0.48, 1.04, 23, 17, 21, { shape: 'thrust', wide: 0.26, inner: 0.7, reach: 3.3, step: 0.6, from: 0.16, to: 0.4, next: 0.74, roll: 0.72, block: 0.74, point: { from: 2.3, times: 1.25 }, tip: 1.4, hard: 2, stop: 0.06, shove: 0.9, turn: 320, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.44, 0.58, 1.14, 27, 22, 23, { shape: 'sweep', path: [-75, 65], inner: 0.6, reach: 3.1, step: 0.5, from: 0.24, to: 0.48, next: 0.84, roll: 0.84, block: 0.86, tip: 1.3, hard: 2, stop: 0.08, shove: 1, turn: 300, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.66, 0.8, 1.42, 32, 30, 30, { shape: 'thrust', wide: 0.34, inner: 0.5, reach: 3.1, step: 0.7, from: 0.46, to: 0.7, roll: 1.1, block: 1.14, force: 2, turn: 240, lock: 0.56, point: { from: 2.2, times: 1.25 }, tip: 1, catches: { from: 0.1, to: 0.45, turns: 36 }, stop: 0.1, shove: 1.2, through: true, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.34, 0.54, 1.12, 27, 20, 25, { shape: 'thrust', wide: 0.3, inner: 0.5, reach: 3.1, step: 2.6, from: 0, to: 0.5, roll: 0.86, force: 2, turn: 80, stop: 0.09, shove: 1.1, hard: 2 }),
  'roll-hit': m('roll-hit', 0.28, 0.4, 0.94, 20, 14, 20, { shape: 'sweep', path: [-80, 60], reach: 2.8, next: 0.66, roll: 0.64, tip: 1.2, hard: 2, stop: 0.05, shove: 0.6, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 1, 62, 60, 22, { shape: 'burst', reach: 1.5, force: 3, parry: false, roll: 0.8, stop: 0.12, shove: 0.9 }),
  kill: m('kill', 0.6, 0.6, 1.6, 74, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }), backstab: m('backstab', 0.55, 0.55, 1.5, 60, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }),
};

/** A rule as long as a door is high: thrust or brought down, never swung. Nothing beside it is ever struck. */
const rule: Record<string, Move> = {
  light1: m('light1', 0.5, 0.66, 1.36, 30, 18, 25, { shape: 'thrust', wide: 0.16, inner: 0.7, reach: 3.7, step: 0.8, from: 0.28, to: 0.54, next: 0.98, roll: 1, block: 1.06, force: 2, turn: 200, lock: 0.4, tip: 1.2, stop: 0.09, shove: 1, hard: 2, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.56, 0.68, 1.46, 34, 25, 27, { shape: 'thrust', wide: 0.2, inner: 0.4, reach: 3.5, step: 0.6, from: 0.32, to: 0.58, next: 1.08, roll: 1.08, block: 1.14, force: 2, turn: 190, lock: 0.44, stop: 0.12, shove: 0.9, hard: 3, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.86, 0.96, 1.8, 51, 43, 35, { shape: 'thrust', wide: 0.24, inner: 0.3, reach: 4.2, step: 1, from: 0.58, to: 0.88, roll: 1.4, block: 1.46, force: 3, turn: 140, lock: 0.7, charge: { at: 0.54, most: 0.8, times: 1.4 }, stop: 0.16, shove: 1.4, through: true, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.42, 0.62, 1.36, 40, 27, 30, { shape: 'thrust', wide: 0.2, inner: 0.5, reach: 3.7, step: 2.8, from: 0, to: 0.56, roll: 1.06, force: 2, turn: 70, stop: 0.11, shove: 1.3, hard: 2 }),
  'roll-hit': m('roll-hit', 0.36, 0.5, 1.16, 25, 14, 22, { shape: 'thrust', wide: 0.16, inner: 0.5, reach: 3.5, step: 0.6, from: 0.08, to: 0.4, next: 0.88, roll: 0.86, tip: 1.2, stop: 0.07, shove: 0.8, hard: 2, then: { light: 'light2' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 1.1, 78, 65, 25, { shape: 'burst', reach: 1.5, force: 3, parry: false, roll: 0.9, stop: 0.14, shove: 1 }),
  kill: m('kill', 0.6, 0.6, 1.6, 87, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }), backstab: m('backstab', 0.55, 0.55, 1.5, 66, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }),
};

/** A bob of lead on a line, thrown and drawn back. It goes round whatever is held up in front; right before one's feet it has no way to swing. */
const plumb: Record<string, Move> = {
  light1: m('light1', 0.36, 0.5, 0.96, 16, 9, 15, { shape: 'thrust', wide: 0.3, reach: 3.3, step: 0.3, from: 0.1, to: 0.34, next: 0.66, roll: 0.62, block: 0.66, tip: 1.3, round: true, stop: 0.05, shove: 0.4, hard: 2, turn: 420, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.34, 0.5, 0.96, 17, 9, 15, { shape: 'sweep', path: [-80, 60], inner: 0.6, reach: 3, step: 0.3, from: 0.1, to: 0.34, next: 0.66, roll: 0.62, block: 0.66, tip: 1.3, round: true, stop: 0.05, shove: 0.4, hard: 2, turn: 420, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.46, 0.6, 1.16, 22, 14, 18, { shape: 'thrust', wide: 0.34, reach: 3.6, step: 0.6, from: 0.2, to: 0.46, next: 0.84, roll: 0.8, block: 0.84, tip: 1.3, round: true, force: 2, stop: 0.07, shove: 0.6, hard: 2, turn: 360, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.72, 0.9, 1.5, 27, 22, 27, { shape: 'sweep', path: [170, -170], inner: 0.8, reach: 3.2, turn: 260, lock: 0.5, roll: 1.16, block: 1.2, tip: 1.3, round: true, force: 2, stop: 0.08, shove: 0.9, through: true, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.32, 0.46, 1, 20, 13, 18, { shape: 'thrust', wide: 0.34, reach: 3.5, step: 1.8, from: 0, to: 0.4, next: 0.74, roll: 0.68, tip: 1.2, round: true, stop: 0.06, shove: 0.6, hard: 2, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.24, 0.36, 0.8, 16, 9, 14, { shape: 'sweep', path: [70, -60], reach: 2.9, next: 0.54, roll: 0.5, tip: 1.1, round: true, stop: 0.05, shove: 0.4, hard: 2, then: { light: 'light2' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 0.9, 48, 31, 21, { shape: 'burst', reach: 1.5, force: 3, parry: false, roll: 0.7, stop: 0.12, shove: 0.8 }),
  kill: m('kill', 0.6, 0.6, 1.6, 90, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }), backstab: m('backstab', 0.55, 0.55, 1.5, 80, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }),
};

/** The long ladle of the casters: it swings wide and unhurried, the third blow comes down with the bowl. The strong one pours: a strip of cold lead stays before him, one ladleful. */
const ladle: Record<string, Move> = {
  light1: m('light1', 0.4, 0.54, 1.08, 23, 14, 19, { shape: 'sweep', path: [85, -70], inner: 0.5, reach: 2.8, step: 0.5, from: 0.2, to: 0.46, next: 0.7, roll: 0.7, block: 0.76, turn: 320, hard: 2, stop: 0.07, shove: 0.6, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.36, 0.5, 1.06, 24, 14, 19, { shape: 'sweep', path: [-85, 70], inner: 0.5, reach: 2.8, step: 0.5, from: 0.16, to: 0.42, next: 0.7, roll: 0.68, block: 0.74, turn: 320, hard: 2, stop: 0.07, shove: 0.6, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.54, 0.64, 1.34, 31, 22, 23, { shape: 'thrust', wide: 0.4, reach: 2.8, step: 0.7, from: 0.3, to: 0.56, next: 0.98, roll: 0.96, block: 1.02, force: 2, turn: 260, hard: 2, stop: 0.11, shove: 0.9, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.62, 0.78, 1.4, 12, 14, 27, { shape: 'thrust', wide: 0.9, reach: 2.6, turn: 260, lock: 0.5, roll: 1, block: 1.06, force: 1, parry: false, through: true, stop: 0.03, shove: 0.5, pours: { long: 2.6, wide: 2, secs: 8 }, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.42, 0.56, 1.2, 30, 21, 23, { shape: 'sweep', path: [90, -60], inner: 0.4, reach: 2.8, step: 2, from: 0, to: 0.5, next: 0.86, roll: 0.84, force: 2, turn: 120, hard: 2, stop: 0.09, shove: 1, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.32, 0.44, 0.98, 22, 14, 18, { shape: 'sweep', path: [-80, 60], band: [0, 1], reach: 2.6, step: 0.4, from: 0.06, to: 0.36, next: 0.66, roll: 0.66, turn: 260, hard: 2, stop: 0.06, shove: 0.6, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 1.1, 69, 64, 21, { shape: 'burst', reach: 1.7, force: 3, parry: false, roll: 0.86, stop: 0.14, shove: 1 }),
  kill: m('kill', 0.6, 0.6, 1.6, 78, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }), backstab: m('backstab', 0.55, 0.55, 1.5, 62, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }),
};

/** A spike of lead: two quick stabs from close by. The strong blow throws it, and it stays where it strikes, for one of the weight he carries. */
const spike: Record<string, Move> = {
  light1: m('light1', 0.18, 0.27, 0.6, 16, 8, 13, { shape: 'thrust', wide: 0.3, reach: 1.6, step: 0.5, from: 0.04, to: 0.2, next: 0.36, roll: 0.36, block: 0.4, hard: 1, stop: 0.04, shove: 0.15, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.16, 0.25, 0.62, 16, 8, 13, { shape: 'thrust', wide: 0.3, reach: 1.7, step: 0.5, from: 0.02, to: 0.18, next: 0.38, roll: 0.36, block: 0.4, hard: 1, stop: 0.04, shove: 0.2, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.42, 0.42, 0.96, 14, 6, 16, { reach: 0, turn: 540, lock: 0.38, next: 0.72, roll: 0.62, block: 0.68, parry: false, stop: 0.03, shove: 0.2, throws: { speed: 18, far: 12 }, then: { light: 'light1', heavy: 'heavy' } }),
  'run-hit': m('run-hit', 0.22, 0.34, 0.78, 19, 10, 16, { shape: 'thrust', wide: 0.3, reach: 1.7, step: 1.7, from: 0, to: 0.28, next: 0.5, roll: 0.5, hard: 1, stop: 0.05, shove: 0.3, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.14, 0.24, 0.56, 16, 8, 12, { shape: 'thrust', wide: 0.3, reach: 1.7, step: 0.6, from: 0, to: 0.16, next: 0.32, roll: 0.36, hard: 1, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 0.85, 45, 24, 18, { shape: 'burst', reach: 1.3, force: 3, parry: false, roll: 0.64, stop: 0.12, shove: 0.6 }),
  kill: m('kill', 0.6, 0.6, 1.6, 86, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }), backstab: m('backstab', 0.55, 0.55, 1.5, 77, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }),
};

/** A hand-scale on its chain: light, quick, the pan goes a little farther than one thinks. What it takes stands in the gear. */
const scale: Record<string, Move> = {
  light1: m('light1', 0.22, 0.32, 0.68, 15, 8, 13, { shape: 'sweep', path: [75, -60], reach: 2, step: 0.4, from: 0.06, to: 0.26, next: 0.4, roll: 0.4, block: 0.44, hard: 1, stop: 0.04, shove: 0.35, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.2, 0.3, 0.68, 15, 8, 13, { shape: 'sweep', path: [-75, 60], reach: 2, step: 0.4, from: 0.04, to: 0.24, next: 0.4, roll: 0.4, block: 0.44, hard: 1, stop: 0.04, shove: 0.35, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.3, 0.4, 0.9, 20, 12, 14, { shape: 'sweep', path: [160, -120], reach: 2.1, step: 0.4, from: 0.08, to: 0.32, next: 0.62, roll: 0.58, block: 0.62, hard: 1, stop: 0.06, shove: 0.7, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.52, 0.62, 1.2, 24, 19, 22, { shape: 'thrust', wide: 0.4, reach: 2.4, step: 0.5, from: 0.24, to: 0.54, next: 0.86, roll: 0.84, block: 0.9, force: 2, turn: 320, hard: 2, stop: 0.09, shove: 1, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.26, 0.38, 0.86, 18, 11, 16, { shape: 'sweep', path: [90, -60], reach: 2, step: 1.8, from: 0, to: 0.32, next: 0.56, roll: 0.54, turn: 160, hard: 1, stop: 0.05, shove: 0.5, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.18, 0.28, 0.64, 15, 8, 12, { shape: 'sweep', path: [-90, 70], band: [0, 1.2], reach: 1.9, step: 0.5, from: 0, to: 0.2, next: 0.38, roll: 0.4, hard: 1, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 0.88, 45, 29, 18, { shape: 'burst', reach: 1.4, force: 3, parry: false, roll: 0.66, stop: 0.12, shove: 0.7 }),
  kill: m('kill', 0.6, 0.6, 1.6, 84, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }), backstab: m('backstab', 0.55, 0.55, 1.5, 75, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.12 }),
};

/** The smoothing iron: a fist and no longer, shoved forward, then swung back across. The strong one is pressed down on him from above. */
const iron: Record<string, Move> = {
  light1: m('light1', 0.28, 0.38, 0.8, 22, 12, 18, { shape: 'thrust', wide: 0.42, reach: 1.5, step: 0.8, from: 0.08, to: 0.32, next: 0.5, roll: 0.48, block: 0.52, hard: 2, stop: 0.07, shove: 0.4, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.26, 0.37, 0.84, 23, 12, 18, { shape: 'sweep', path: [-80, 60], reach: 1.5, step: 0.6, from: 0.06, to: 0.3, next: 0.54, roll: 0.5, block: 0.54, hard: 2, stop: 0.07, shove: 0.5, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.56, 0.68, 1.28, 35, 24, 27, { shape: 'arc', arc: 50, reach: 1.6, step: 1, from: 0.26, to: 0.58, next: 0.9, roll: 0.9, block: 0.96, force: 3, turn: 300, hard: 3, through: true, stop: 0.13, shove: 0.9, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.32, 0.44, 0.98, 28, 17, 22, { shape: 'thrust', wide: 0.45, reach: 1.5, step: 2.1, from: 0, to: 0.4, next: 0.66, roll: 0.64, force: 2, turn: 140, hard: 2, stop: 0.09, shove: 0.9, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.2, 0.31, 0.72, 22, 12, 17, { shape: 'thrust', wide: 0.42, reach: 1.5, step: 0.7, from: 0, to: 0.24, next: 0.44, roll: 0.44, hard: 2, stop: 0.06, shove: 0.4, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 0.96, 62, 46, 20, { shape: 'burst', reach: 1.4, force: 3, parry: false, roll: 0.74, stop: 0.14, shove: 0.8 }),
  kill: m('kill', 0.6, 0.6, 1.6, 79, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }), backstab: m('backstab', 0.55, 0.55, 1.5, 64, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }),
};

/** The short post that held a house up: two slow swings that go through everything. The strong one rams it into the ground and lets go of it. */
const prop: Record<string, Move> = {
  light1: m('light1', 0.58, 0.74, 1.46, 42, 30, 33, { shape: 'sweep', path: [95, -80], inner: 0.3, reach: 2.7, step: 0.7, from: 0.28, to: 0.64, next: 1, roll: 0.98, block: 1.04, force: 2, turn: 240, hard: 3, stop: 0.12, shove: 1.3, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.54, 0.7, 1.5, 44, 32, 33, { shape: 'sweep', path: [-95, 80], inner: 0.3, reach: 2.7, step: 0.7, from: 0.24, to: 0.6, next: 1.04, roll: 1, block: 1.06, force: 3, turn: 240, hard: 3, stop: 0.13, shove: 1.6, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.72, 0.84, 1.36, 50, 45, 41, { shape: 'burst', at: [0, 1.2], reach: 1.5, turn: 220, lock: 0.6, roll: 1, block: 1.1, force: 3, parry: false, hard: 3, through: true, stop: 0.12, shove: 1.2, plants: { ahead: 1.2, r: 0.28 } }),
  'run-hit': m('run-hit', 0.56, 0.72, 1.5, 48, 39, 36, { shape: 'thrust', wide: 0.5, reach: 2.6, step: 2.3, from: 0, to: 0.64, next: 1.06, roll: 1.02, force: 3, turn: 90, hard: 3, stop: 0.13, shove: 1.8, then: { light: 'light1' } }),
  'roll-hit': m('roll-hit', 0.44, 0.58, 1.26, 38, 24, 31, { shape: 'sweep', path: [-85, 65], band: [0, 1.1], inner: 0.3, reach: 2.5, step: 0.5, from: 0.1, to: 0.48, next: 0.88, roll: 0.86, force: 2, turn: 200, hard: 3, stop: 0.1, shove: 1, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.12, 1.3, 92, 75, 31, { shape: 'burst', reach: 1.9, force: 3, parry: false, roll: 1.02, stop: 0.17, shove: 1.4 }),
  kill: m('kill', 0.6, 0.6, 1.6, 97, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.17 }), backstab: m('backstab', 0.55, 0.55, 1.5, 71, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.17 }),
};

/** A board on a pole, wide and slow. What it pushes goes, over an edge as well; it hardly cuts. */
const board: Record<string, Move> = {
  light1: m('light1', 0.56, 0.7, 1.36, 15, 22, 25, { shape: 'thrust', wide: 0.75, reach: 2.3, step: 0.8, from: 0.24, to: 0.62, next: 0.98, roll: 0.94, block: 0.98, force: 2, turn: 260, hard: 2, stop: 0.07, shove: 1.2, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.54, 0.7, 1.4, 16, 23, 25, { shape: 'sweep', path: [-80, 70], inner: 0.3, reach: 2.3, step: 0.6, from: 0.22, to: 0.6, next: 1, roll: 0.96, block: 1, force: 2, turn: 260, hard: 2, stop: 0.07, shove: 1, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.78, 0.96, 1.66, 20, 48, 36, { shape: 'thrust', wide: 0.9, reach: 2.4, step: 1.9, from: 0.4, to: 0.88, next: 1.26, roll: 1.2, force: 3, turn: 200, lock: 0.66, hard: 3, stop: 0.12, shove: 1.8, straight: true, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.5, 0.68, 1.42, 18, 33, 30, { shape: 'thrust', wide: 0.8, reach: 2.3, step: 2.6, from: 0, to: 0.6, next: 1, roll: 0.96, force: 3, turn: 90, hard: 2, stop: 0.1, shove: 1.8, straight: true, then: { light: 'light1' } }),
  'roll-hit': m('roll-hit', 0.4, 0.54, 1.18, 14, 18, 24, { shape: 'sweep', path: [-80, 60], band: [0, 1], inner: 0.3, reach: 2.2, step: 0.5, from: 0.08, to: 0.44, next: 0.84, roll: 0.8, force: 1, turn: 220, hard: 2, stop: 0.05, shove: 0.8, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.12, 1.2, 45, 75, 25, { shape: 'burst', reach: 1.8, force: 3, parry: false, roll: 0.94, stop: 0.15, shove: 1.4 }),
  kill: m('kill', 0.6, 0.6, 1.6, 90, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }), backstab: m('backstab', 0.55, 0.55, 1.5, 60, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }),
};

/** A spool with its rope: thrown out and drawn back. The strong blow throws a loop; what it catches stays near. */
const spool: Record<string, Move> = {
  light1: m('light1', 0.26, 0.38, 0.8, 18, 10, 14, { shape: 'thrust', wide: 0.3, reach: 2.8, step: 0.4, from: 0.06, to: 0.3, next: 0.54, roll: 0.5, stop: 0.04, shove: 0.3, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.28, 0.42, 0.84, 18, 10, 14, { shape: 'sweep', path: [-85, 75], inner: 0.6, reach: 2.7, step: 0.4, from: 0.06, to: 0.32, next: 0.56, roll: 0.52, stop: 0.04, shove: 0.3, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.4, 0.52, 1.02, 23, 15, 16, { shape: 'thrust', wide: 0.36, reach: 3.1, step: 0.6, from: 0.14, to: 0.46, next: 0.76, roll: 0.7, force: 2, stop: 0.07, shove: 0.6, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.56, 0.66, 1.5, 5, 5, 20, { shape: 'thrust', wide: 0.45, reach: 5, step: 0, turn: 300, next: 1.16, roll: 1.1, block: 1.14, force: 1, parry: false, stop: 0.03, shove: 0, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.28, 0.42, 0.92, 22, 14, 17, { shape: 'thrust', wide: 0.34, reach: 2.9, step: 1.9, from: 0, to: 0.38, next: 0.62, roll: 0.6, force: 2, turn: 120, stop: 0.05, shove: 0.5, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.18, 0.32, 0.72, 18, 10, 13, { shape: 'sweep', path: [80, -70], band: [0, 1.1], inner: 0.4, reach: 2.6, step: 0.5, from: 0, to: 0.24, next: 0.48, roll: 0.44, stop: 0.03, shove: 0.3, then: { light: 'light2' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 0.94, 52, 34, 20, { shape: 'burst', reach: 1.4, force: 3, parry: false, roll: 0.72, stop: 0.12, shove: 0.7 }),
  kill: m('kill', 0.6, 0.6, 1.6, 86, 0, 0, { reach: 2, stop: 0.12 }), backstab: m('backstab', 0.55, 0.55, 1.5, 77, 0, 0, { reach: 2, stop: 0.12 }),
};

/** A scraper for rust, very short: it goes on in the same place, deeper each time. */
const scraper: Record<string, Move> = {
  light1: m('light1', 0.17, 0.27, 0.56, 14, 8, 12, { shape: 'sweep', path: [70, -50], reach: 1.55, step: 0.7, from: 0.02, to: 0.2, next: 0.36, roll: 0.34, stop: 0.03, shove: 0.12, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.16, 0.26, 0.56, 14, 8, 12, { shape: 'sweep', path: [-70, 50], reach: 1.55, step: 0.7, from: 0.02, to: 0.19, next: 0.36, roll: 0.34, stop: 0.03, shove: 0.12, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.22, 0.34, 0.7, 16, 10, 13, { shape: 'thrust', wide: 0.26, reach: 1.75, step: 0.8, from: 0.04, to: 0.26, next: 0.46, roll: 0.44, stop: 0.04, shove: 0.15, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.42, 0.54, 1, 21, 18, 20, { shape: 'thrust', wide: 0.3, reach: 1.9, step: 1.3, from: 0.18, to: 0.46, next: 0.74, roll: 0.7, force: 2, counter: 1.4, stop: 0.08, shove: 0.2, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.22, 0.36, 0.78, 17, 11, 14, { shape: 'thrust', wide: 0.3, reach: 1.8, step: 2.3, from: 0, to: 0.32, next: 0.52, roll: 0.5, turn: 120, stop: 0.04, shove: 0.2, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.12, 0.26, 0.58, 14, 8, 11, { shape: 'sweep', path: [80, -60], reach: 1.55, step: 0.9, from: 0, to: 0.18, next: 0.38, roll: 0.36, stop: 0.03, shove: 0.12, then: { light: 'light2' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 0.84, 42, 29, 18, { shape: 'burst', reach: 1.3, force: 3, parry: false, roll: 0.64, stop: 0.12, shove: 0.6 }),
  kill: m('kill', 0.6, 0.6, 1.6, 84, 0, 0, { reach: 2, stop: 0.12 }), backstab: m('backstab', 0.55, 0.55, 1.5, 70, 0, 0, { reach: 2, stop: 0.12 }),
};

/** The great swords, held in both hands: slow, and nobody within three metres is passed by. The third is a long thrust. Times and steps are the animations' (docs/ARMS.md) and stay. */
const great: Record<string, Move> = {
  light1: m('light1', 0.56, 0.76, 1.5, 34, 24, 27, { shape: 'sweep', path: [110, -100], inner: 0.4, reach: 2.9, step: 0.9, from: 0.32, to: 0.66, next: 1.08, roll: 1.04, block: 1.12, force: 2, turn: 220, lock: 0.44, armour: [0.28, 0.78, 1], stop: 0.11, shove: 1, hard: 2, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.52, 0.72, 1.52, 35, 25, 27, { shape: 'sweep', path: [-110, 100], inner: 0.4, reach: 2.9, step: 0.9, from: 0.28, to: 0.62, next: 1.1, roll: 1.06, block: 1.14, force: 2, turn: 220, lock: 0.4, armour: [0.26, 0.74, 1], stop: 0.11, shove: 1, hard: 2, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.64, 0.76, 1.62, 42, 34, 30, { shape: 'thrust', wide: 0.26, inner: 0.3, reach: 3.4, step: 1.2, from: 0.36, to: 0.68, next: 1.18, roll: 1.16, block: 1.22, force: 3, turn: 180, lock: 0.52, armour: [0.32, 0.78, 1], stop: 0.14, shove: 1.1, hard: 2, then: { light: 'light1', heavy: 'heavy' } }),
  // Held upright, an eye along it, then all of him comes down with it.
  heavy: m('heavy', 0.92, 1.04, 1.95, 54, 46, 37, { shape: 'thrust', wide: 0.42, reach: 3, step: 0.8, from: 0.64, to: 0.94, roll: 1.5, block: 1.56, force: 3, turn: 150, lock: 0.74, armour: [0.46, 1.06, 2], charge: { at: 0.52, most: 0.8, times: 1.4 }, stop: 0.17, shove: 1.3, through: true, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.5, 0.7, 1.48, 40, 28, 31, { shape: 'sweep', path: [90, -80], inner: 0.3, reach: 2.9, step: 2.4, from: 0, to: 0.6, roll: 1.14, force: 2, turn: 80, armour: [0.25, 0.72, 1], stop: 0.12, shove: 1.3, hard: 2 }),
  'roll-hit': m('roll-hit', 0.4, 0.58, 1.26, 30, 19, 25, { shape: 'sweep', path: [-100, 80], band: [0, 1], inner: 0.3, reach: 2.7, step: 0.6, from: 0.1, to: 0.46, next: 0.94, roll: 0.92, force: 2, turn: 200, stop: 0.09, shove: 0.8, hard: 2, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.12, 1.25, 84, 72, 27, { shape: 'burst', reach: 2, force: 3, parry: false, roll: 1, stop: 0.15, shove: 1.1 }),
  kill: m('kill', 0.6, 0.6, 1.6, 90, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.16 }), backstab: m('backstab', 0.55, 0.55, 1.5, 68, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.16 }),
};
/** The hand of the tall clock: the same, a little shorter. */
const minute: Record<string, Move> = Object.fromEntries(Object.entries(great).map(([id, q]) => [id, /kill|stab|fall/.test(id) ? q : { ...q, reach: Math.round((q.reach - 0.2) * 100) / 100 }]));

/** The axes: down upon whoever stands before one, not beside. Shields and plates keep less of it away than of anything else. The hook at the back of the first one drags him near after the strong blow. Times and steps are the animations' (docs/ARMS.md) and stay. */
const axe: Record<string, Move> = {
  light1: m('light1', 0.38, 0.5, 1.02, 23, 16, 19, { shape: 'thrust', wide: 0.4, reach: 1.9, step: 0.7, from: 0.18, to: 0.42, next: 0.68, roll: 0.66, block: 0.7, force: 2, turn: 340, hard: 2, stop: 0.08, shove: 0.3, splits: 0.35, then: { light: 'light2', heavy: 'heavy' } }),
  light2: m('light2', 0.36, 0.48, 1.04, 23, 16, 19, { shape: 'thrust', wide: 0.4, reach: 1.9, step: 0.6, from: 0.16, to: 0.4, next: 0.7, roll: 0.66, block: 0.7, force: 2, turn: 340, hard: 2, stop: 0.08, shove: 0.35, splits: 0.35, then: { light: 'light3', heavy: 'heavy' } }),
  light3: m('light3', 0.52, 0.62, 1.28, 31, 26, 23, { shape: 'thrust', wide: 0.4, reach: 2, step: 0.8, from: 0.28, to: 0.54, next: 0.9, roll: 0.88, block: 0.94, force: 3, turn: 260, hard: 3, stop: 0.13, shove: 0.5, splits: 0.6, then: { light: 'light1', heavy: 'heavy' } }),
  heavy: m('heavy', 0.66, 0.76, 1.46, 27, 29, 26, { shape: 'thrust', wide: 0.42, reach: 2.1, step: 1, from: 0.38, to: 0.68, next: 1.08, roll: 1.06, block: 1.1, force: 3, turn: 260, hard: 3, pull: 1.05, drags: 0.82, stop: 0.12, shove: 0, splits: 0.5, through: true, then: { light: 'light1' } }),
  'run-hit': m('run-hit', 0.36, 0.48, 1.1, 29, 21, 22, { shape: 'thrust', wide: 0.4, reach: 2, step: 2.1, from: 0, to: 0.44, next: 0.78, roll: 0.78, force: 2, turn: 100, hard: 2, stop: 0.1, shove: 0.7, splits: 0.5, then: { light: 'light2' } }),
  'roll-hit': m('roll-hit', 0.26, 0.38, 0.9, 21, 13, 17, { shape: 'sweep', path: [70, -50], band: [0, 0.9], reach: 1.8, step: 0.6, from: 0, to: 0.3, next: 0.58, roll: 0.56, force: 2, hard: 2, stop: 0.07, shove: 0.3, splits: 0.35, then: { light: 'light1' } }),
  'fall-hit': m('fall-hit', 0.02, 0.1, 1, 62, 50, 21, { shape: 'burst', reach: 1.6, force: 3, parry: false, roll: 0.8, stop: 0.14, shove: 0.7 }),
  kill: m('kill', 0.6, 0.6, 1.6, 91, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }), backstab: m('backstab', 0.55, 0.55, 1.5, 74, 0, 0, { shape: 'thrust', wide: 0.3, reach: 2.2, stop: 0.15 }),
};

/** The rope shears, made into one short blade: the straight sword's blows, and still every one of them goes through a rope. */
const knife: Record<string, Move> = Object.fromEntries(Object.entries(sword).map(([id, q]) => [id, { ...q, cuts: true }]));

const lid: Shield = { keeps: 0.8, steady: 0.35, hard: 1, parry: [0.02, 0.19], turns: 50 };
const door: Shield = { keeps: 1, steady: 0.6, hard: 2, parry: null, turns: 0 };
/** Nothing in the left hand: the weapon itself is held up. It turns a blow aside, but it stops little. */
const blade: Shield = { keeps: 0.45, steady: 0, hard: 0, parry: [0.02, 0.16], turns: 45 };

/** Wide and thin: it keeps off what is light, in front and from above. A real blow goes half through it. */
const umbrella: Shield = { keeps: 0.55, steady: 0.1, hard: 0, parry: [0.02, 0.17], turns: 38, over: true, floats: true };
/** A casement: one sees through it. The glass stops one blow whole and goes into the face of whoever struck. */
const frame: Shield = { keeps: 0.3, steady: 0, hard: 0, parry: [0.02, 0.21], turns: 55 };
const casement: Shield = { keeps: 0.9, steady: 0.5, hard: 1, parry: [0.02, 0.17], turns: 45, glass: { damage: 20, push: 26, then: frame } };

/** The face of a gauge: a little longer to turn a blow aside with, and not much else. */
const dial: Shield = { keeps: 0.4, steady: 0.25, hard: 1, parry: [0.02, 0.24], turns: 60 };

/** One half of a mould: it takes the print of the last blow it stopped, and the same blow does next to nothing the second time. */
const mold: Shield = { keeps: 0.6, steady: 0.3, hard: 2, parry: [0.02, 0.15], turns: 42, print: { keeps: 0.95, steady: 0.67 } };

/** A slab of the pavement: too heavy to turn anything aside with. He lies down under it, and nothing gets at him, and he gets nowhere. */
const paving: Shield = { keeps: 1, steady: 0.65, hard: 3, parry: null, turns: 0, over: true, lies: true };

/** A quilt: what is blunt sinks into it, a point does not even notice it. Held up it swallows every sound of his, on iron too. */
const quilt: Shield = { keeps: 0.9, steady: 0.5, hard: 0, parry: null, turns: 0, soft: true, hush: true };

const blows = { common, arms: { sword, maul, pole, hook, shears, pendulum, 'coat-stand': stand, rule, plumb, ladle, 'casting-spike': spike, 'hand-scale': scale, 'smoothing-iron': iron, 'prop-post': prop, 'push-board': board, 'rope-spool': spool, 'rust-knife': scraper, 'minute-hand': minute, axe, great, knife }, shields: { lid, door, blade, umbrella, casement, dial, 'half-mold': mold, 'paving-shield': paving, quilt } };
export default blows;
