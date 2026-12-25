// The drivers of the computer, in three strengths. They look at the race like a player and only fill in a Hands record.

import { IDLE, type Hands, type Race } from './rules';
import { gap, groundAt, lineBend, markAt, numberAt, STEP, turning, wrap } from './track';

export type Level = 0 | 1 | 2;
/** Every computer rider in a race is this strong: there is nothing to choose. The lower ones stay for the checks. */
export const STRENGTH: Level = 2;
/** Share of the possible speed in bends and on the straight, metres they miss the good line by, readiness to slide, seconds they think before using a thing. */
const SKILL: { pace: number; cap: number; gas: number; stray: number; slide: number; think: number; wait: number }[] = [
  { pace: 0.85, cap: 0.885, gas: 1, stray: 1.7, slide: 0, think: 3.5, wait: 0.4 },
  { pace: 0.95, cap: 0.925, gas: 1, stray: 0.9, slide: 0.55, think: 2, wait: 0.2 },
  { pace: 1, cap: 0.94, gas: 1, stray: 0.35, slide: 1, think: 0.9, wait: 0.06 },
];
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Rival {
  private side = 0; private sliding = 0; private thought = 0; private phase: number; private mood: number;
  private race: Race; private me: number; private level: Level;
  /** `seed` makes drivers of one strength differ a little. */
  constructor(race: Race, me: number, level: Level, seed: number) { this.race = race; this.me = me; this.level = level; this.phase = seed * 2.4; this.mood = ((seed * 37) % 11) / 11 - 0.5; }

  hands(): Hands {
    const { race, me } = this, r = race.riders[me], t = race.track, k = SKILL[this.level], time = race.time;
    if (time < 0) return { ...IDLE, gas: time > -0.52 + k.wait ? 1 : 0 };
    const here = markAt(t, r.s), look = 5 + r.v * 0.45, there = markAt(t, r.s + look);
    // The way: the good line, a little missed; beside whoever or whatever is in front; towards a parcel if nothing is held.
    let want = numberAt(t.line, r.s + look) + Math.sin(r.s * 0.021 + this.phase) * k.stray, aside = 0;
    const room = there.half - 1;
    if (!r.thing) for (const at of t.plan.parcels) { const g = gap(t.length, r.s, at); if (g > 0 && g < 26) { const q = [-0.62, -0.21, 0.21, 0.62].map((c) => c * there.half).sort((a, b) => Math.abs(a - r.d) - Math.abs(b - r.d))[0]; want += (q - want) * clamp(1.4 - g / 26, 0, 1) * 0.8; } }
    const dodge = (o: { d: number }, wide: number): void => { const left = o.d - wide, right = o.d + wide; aside = (o.d - r.d > 0 && left > -room) || right > room ? left - want : right - want; if (Math.abs(aside) > 5) aside = Math.sign(aside) * 5; };
    race.riders.forEach((o, j) => { if (j === me) return; const g = gap(t.length, r.s, o.s); if (g > -1 && g < 4 + (r.v - o.v) * 1.1 && Math.abs(o.d - r.d) < 1.9) dodge(o, 2.1); });
    if (this.level) for (const o of race.drops) { const g = gap(t.length, r.s, o.s); if (o.v === 0 && g > 0 && g < 9 + this.level * 9 && Math.abs(o.d - want) < 2.6) dodge(o, 3); }
    // Around puddles, as far as they see them.
    if (this.level) for (const at of [8, 14, 20]) for (const x of [0, -2.6, 2.6, -5.2, 5.2]) { const q = clamp(want + x, -room, room), g = groundAt(t, r.s + at, q); if (g !== 'ink' && g !== 'glue') { if (x) aside = q - want; break; } }
    this.side += clamp(aside - this.side, -0.12, 0.12);
    want = clamp(want + this.side, -room, room);
    const i = Math.floor(wrap(r.s + r.v * 0.18, t.length) / STEP), slope = lineBend(t, i), w = turning(r.v) * r.kart.turn;
    const aim = Math.atan2(want - r.d, look) - r.yaw, rate = (here.bend * 0.4 + slope * 0.6) * r.v + aim * 3.2;
    let steer = clamp(rate / w, -1, 1);

    let pace = 99;
    for (let q = 0; q <= 5; q++) pace = Math.min(pace, numberAt(t.pace, r.s + q * r.v * 0.09));
    // Far ahead of the last person they take it easier, far behind they try harder.
    let cap = k.cap * (1 + this.mood * 0.02);
    if (race.people.length) { const ahead = race.way(me) - Math.min(...race.people.map((p) => race.way(p))); cap *= 1 - clamp(ahead / 130, -0.5, 1) * [0.13, 0.09, 0.05][this.level]; }
    const push = r.burst > 0 || r.key > 0 || r.hook > 0 ? 9 : 0, gas = k.gas;
    pace = Math.min(pace * k.pace, (r.kart.top + push) * cap);

    // Slides: through long bends, kept until the sparks have changed.
    const long = [0, 8, 16, 24].every((q) => Math.abs(markAt(t, r.s + q).bend) > 0.026);
    if (!r.slide && k.slide && !r.air && r.v > 18 && long && Math.abs(steer) > 0.4 && Math.sin(r.s * 0.7 + this.phase * 5) < k.slide * 2 - 1.05) this.sliding = 1;
    let slide = false;
    if (this.sliding) {
      slide = true;
      // In a slide the kart turns by itself; the wheel only says how much more or less.
      if (r.slide) steer = clamp((rate * r.slide - 1.28) / 0.72, -1, 1) * r.slide;
      if ((r.slide && slope * r.slide < 0.012 && r.charge > 0.5) || (r.slide && r.charge > 3) || r.spin || (!r.slide && r.v < 13)) { this.sliding = 0; slide = false; }
    }

    // Things.
    let use = false, back = false;
    if (r.thing && !r.roll) {
      this.thought += 1 / 60;
      if (this.thought > k.think * (0.7 + 0.6 * Math.abs(this.mood))) {
        const inFront = race.riders.some((o, j) => { const g = gap(t.length, r.s, o.s); return j !== me && g > 3 && g < 32 && Math.abs(o.d - r.d) < 2.4; }), behind = race.riders.some((o, j) => { const g = gap(t.length, o.s, r.s); return j !== me && g > 2 && g < 22; });
        const straight = Math.abs(slope) < 0.02 && !r.slide;
        use = { eraser: inFront && straight, plane: race.ahead(me) >= 0, note: behind, ink: behind, band: straight, clip: race.ahead(me, 60) >= 0, bubble: true, key: true }[r.thing] || this.thought > 9;
        back = r.thing === 'eraser' && !inFront && behind;
        if (use) this.thought = 0;
      }
    } else this.thought = 0;
    return { steer, gas: r.v < pace ? gas : r.v < pace + 2 ? 0.4 : 0, brake: clamp((r.v - pace - 2) * 0.3, 0, 1), slide, use, back };
  }
}
