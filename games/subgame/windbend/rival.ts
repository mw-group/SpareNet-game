// The riders of the computer, in three strengths. They look at the race like a player and only fill in a Hands record.

import { sharpest, type Hands, type Race } from './rules';
import { gap, GRIP, groundAt, lineBend, markAt, numberAt, STEP, wrap } from './track';

export type Level = 0 | 1 | 2;
/** Every computer rider in a race is this strong: there is nothing to choose. The lower ones stay for the checks. */
export const STRENGTH: Level = 2;
/** How much of the possible speed they dare in bends, how wide they miss the good line, how strongly they use slides. */
const SKILL: { pace: number; gas: number; stray: number; slide: number; wait: number }[] = [
  { pace: 0.8, gas: 0.86, stray: 1.5, slide: 0, wait: 0.35 },
  { pace: 0.9, gas: 0.95, stray: 0.8, slide: 0.45, wait: 0.18 },
  { pace: 0.985, gas: 1, stray: 0.3, slide: 1, wait: 0.06 },
];
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Rival {
  private side = 0; private sliding = 0; private phase: number; private mood: number;
  private race: Race; private me: number; private level: Level;
  /** `seed` makes riders of one strength differ a little. */
  constructor(race: Race, me: number, level: Level, seed: number) { this.race = race; this.me = me; this.level = level; this.phase = seed * 2.4; this.mood = ((seed * 37) % 11) / 11 - 0.5; }

  hands(): Hands {
    const { race, me } = this, r = race.riders[me], t = race.track, k = SKILL[this.level], time = race.time;
    if (time < 0) return { steer: 0, gas: time > -0.62 + k.wait + 0.1 ? 1 : 0, brake: 0, slide: false };
    const here = markAt(t, r.s), look = 7 + r.v * 0.42, there = markAt(t, r.s + look);
    // The way: the good line, a little missed, and beside whoever is in front.
    let want = numberAt(t.line, r.s + look) + Math.sin(r.s * 0.013 + this.phase) * k.stray;
    let aside = 0;
    for (let j = 0; j < race.riders.length; j++) {
      const o = race.riders[j]; if (j === me || o.down) continue;
      const ds = gap(t.length, r.s, o.s), dd = o.d - r.d;
      if (ds > -1.5 && ds < 5 + (r.v - o.v) * 1.1 + 3 && Math.abs(o.d + o.yaw * 6 - (r.d + r.yaw * 6)) < 1.7) { const room = here.half - 1.1, left = o.d - 1.75, right = o.d + 1.75; aside = (dd > 0 && left > -room) || right > room ? left - want : right - want; if (Math.abs(aside) > 5) aside = Math.sign(aside) * 5; }
    }
    this.side += clamp(aside - this.side, -0.09, 0.09);
    const room = there.half - 0.9;
    want = clamp(want + this.side, -room, room);
    const grip = GRIP[groundAt(t, r.s)], sharp = sharpest(r.bike, r.v, grip, r.slide !== 0);
    const i = Math.floor(wrap(r.s + r.v * 0.2, t.length) / STEP), aim = Math.atan2(want - r.d, look) - r.yaw;
    const bend = here.bend * 0.35 + lineBend(t, i) * 0.65 + (aim * 1.9) / Math.max(look * 0.55, 6);
    const steer = clamp(bend / sharp, -1, 1);

    // The speed the next metres allow.
    let pace = 99;
    for (let q = 0; q <= 5; q++) pace = Math.min(pace, numberAt(t.pace, r.s + q * r.v * 0.09));
    // Far ahead of the last person they take it easier, far behind they try harder: a race stays a race.
    if (race.people.length) { const ahead = race.way(me) - Math.min(...race.people.map((p) => race.way(p))); pace *= 1 - clamp(ahead / 160, -0.4, 1) * [0.09, 0.07, 0.03][this.level]; }
    pace *= k.pace * Math.sqrt(r.bike.hold) * (1 + this.mood * 0.025);
    const free = r.v < pace - 0.6;
    const slope = lineBend(t, i), tight = Math.abs(slope) > 0.0085 && Math.abs(slope) < 0.045;
    if (k.slide && tight && r.v > 22 && !r.air && Math.abs(steer) > 0.35) this.sliding = Math.max(this.sliding, 0.12 + 0.5 * k.slide); else this.sliding -= 1 / 60;
    if (r.v > pace + 5 || r.slide * slope < 0) this.sliding = 0;
    return { steer, gas: free ? k.gas : r.v < pace + 1.5 ? 0.45 : 0, brake: clamp((r.v - pace - 1.2) * 0.35, 0, 1), slide: r.air ? r.air > 0.12 && this.level > 0 && r.up + r.vy * 0.5 > 2.2 - this.level * 0.4 : this.sliding > 0 };
  }
}
