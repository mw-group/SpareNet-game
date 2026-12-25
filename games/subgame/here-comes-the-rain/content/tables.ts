// What the tools, the things on the roof and the kinds of water can do.
import type { Tables } from '../rules';

const tools: Tables['tools'] = {
  // Catches one drop at a time, quickly.
  umbrella: [
    { cost: 50, range: 125, hit: 9, every: 0.5, power: 0 },
    { cost: 50, range: 135, hit: 16, every: 0.46, power: 0 },
    { cost: 100, range: 150, hit: 29, every: 0.42, power: 0 },
  ],
  // Slows everything around it and soaks a little of it up.
  sponge: [
    { cost: 70, range: 95, hit: 1.4, every: 0.25, power: 0.4 },
    { cost: 60, range: 105, hit: 2.6, every: 0.25, power: 0.5 },
    { cost: 110, range: 115, hit: 5, every: 0.25, power: 0.6 },
  ],
  // A burst of heat for all water around it. Ice cannot stand it.
  stove: [
    { cost: 120, range: 95, hit: 22, every: 1.5, power: 0 },
    { cost: 110, range: 102, hit: 40, every: 1.4, power: 0 },
    { cost: 200, range: 112, hit: 74, every: 1.3, power: 0 },
  ],
  // Blows the foremost water back up the gutter.
  fan: [
    { cost: 90, range: 165, hit: 8, every: 2.4, power: 75 },
    { cost: 80, range: 180, hit: 15, every: 2.1, power: 95 },
    { cost: 140, range: 200, hit: 28, every: 1.8, power: 120 },
  ],
};

const helpers: Tables['helpers'] = {
  // Leaps at the foremost water and knocks it back.
  cat: { every: 18, hit: 25 },
  // One big breath of hot smoke over everything near it. Ice cannot stand it.
  chimney: { every: 24, hit: 24 },
  // Opens: in its light the tools around work twice as fast for a while.
  skylight: { every: 26, hit: 0 },
  // Drinks up the foremost water.
  plant: { every: 18, hit: 75 },
};

const water: Tables['water'] = {
  mist: { water: 18, speed: 82, pay: 3, wet: 1, radius: 9 },
  drop: { water: 42, speed: 58, pay: 5, wet: 1, radius: 13 },
  big: { water: 130, speed: 42, pay: 9, wet: 3, radius: 19, splits: { into: 'mist', n: 3 } },
  // Ice: shrugs off light hits and slides past the sponge.
  hail: { water: 70, speed: 64, pay: 8, wet: 2, radius: 13, armour: 6 },
  // Mud: runs off umbrellas, but sticks to the sponge.
  mud: { water: 95, speed: 50, pay: 8, wet: 2, radius: 15 },
  storm: { water: 1500, speed: 27, pay: 80, wet: 10, radius: 28, splits: { into: 'drop', n: 5 } },
};

export default { tools, helpers, water };
