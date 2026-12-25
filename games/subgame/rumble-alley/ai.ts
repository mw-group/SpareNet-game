// How a throw comes out of a wish ("reach this spot, curve this much") and how the club members choose theirs.
import type { Throw } from './pins';

/** The head pin stands this far down the lane. */
const HEAD = 18.29;
/** How far a ball with full side spin drifts on its way to the head pin, measured with the solver. */
const drift = (speed: number): number => 48 / (speed * speed);
/** A ball that starts at `x` and arrives at `goal`, however much it curves on the way. */
export function toward(x: number, goal: number, speed: number, spin: number): Throw {
  return { x, aim: (goal - x + spin * drift(speed)) / HEAD, speed, spin };
}

/** Everybody has a hand of their own: where they stand, how fast they are, how much they curve, which side of the head pin they like. */
const HANDS = [
  { x: 0.17, speed: 7.4, spin: 0.42, side: 0.062 },
  { x: -0.1, speed: 9.2, spin: 0, side: -0.05 },
  { x: 0.05, speed: 8.3, spin: 0.18, side: 0.055 },
  { x: -0.2, speed: 7, spin: -0.45, side: -0.062 },
];
/** Every computer bowler is this good: there is nothing to choose. The lower ones stay for the checks. */
export const STRENGTH = 2;
/** How far off they are, one step for each strength: metres at the pins, speed, curve. */
const SLIPS = [{ goal: 0.36, speed: 0.7, spin: 0.1 }, { goal: 0.19, speed: 0.4, spin: 0.05 }, { goal: 0.05, speed: 0.2, spin: 0.02 }];

/** `left`: where the pins stand that are still up. `next` gives chance numbers from 0 to 1. */
export function choose(animal: number, level: number, left: [number, number][], next: () => number): Throw {
  const hand = HANDS[animal], slip = SLIPS[level], wide = (): number => (next() + next() + next() - 1.5) / 0.75;
  let goal = hand.side, { x, speed, spin } = hand;
  if (left.length < 10) {
    // What is left is met with a straighter ball: the line that touches most pins, through the middle of them.
    let best = -1;
    for (let g = -0.52; g <= 0.52; g += 0.01) {
      const front = Math.min(...left.map((p) => p[1]));
      let n = 0;
      for (const [px, pz] of left) { const d = Math.abs(px - g); if (d < 0.155) n += 1.2 - d * 2 + (pz === front ? 0.4 : 0); }
      if (n > best) { best = n; goal = g; }
    }
    spin *= 0.3; speed += 0.4;
    x = Math.max(-0.38, Math.min(0.38, -goal * 0.45));
  }
  speed += wide() * slip.speed; spin += wide() * slip.spin; goal += wide() * slip.goal;
  return toward(x + wide() * slip.goal * 0.15, goal, speed, spin);
}
