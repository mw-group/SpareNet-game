// One game between one to four bowlers, without any picture: whose turn it is, what stands, what a throw has done.
import { place, points, split, streak, type Place, type Rolls } from './rules';
import { SPOTS, Sim, type Throw } from './pins';

export interface Seat {
  animal: number;
  /** 'me' plays on this device, 'cpu' is a member of the club, 'far' plays on another device. */
  kind: 'me' | 'cpu' | 'far';
  level: number;
  name: string;
}
export interface Outcome {
  seat: number;
  /** Pins that fell with this throw. */
  down: number;
  strike: boolean;
  spare: boolean;
  gutter: boolean;
  split: boolean;
  /** Strikes in a row, this one included. */
  row: number;
  /** New pins are needed for the next throw. */
  fresh: boolean;
  /** Which pins still stand. */
  up: boolean[];
  over: boolean;
}

/** What stands after a throw, and where. Online the one who throws sends it along, and everybody keeps to it. */
export interface Told { up: boolean[]; at: [number, number][] }
export function result(sim: Sim): Told {
  const up = sim.pins.map((p) => sim.stands(p));
  return { up, at: sim.pins.map((p, i): [number, number] => (up[i] ? [p.x, p.z] : SPOTS[i])) };
}

export class Match {
  readonly rolls: Rolls[];
  /** Whose turn it is. */
  turn = 0;
  /** How many throws were made in all. */
  count = 0;
  up: boolean[] = Array(10).fill(true);
  at: [number, number][] = SPOTS;
  constructor(readonly seats: Seat[]) { this.rolls = seats.map(() => []); }

  where(seat = this.turn): Place { return place(this.rolls[seat]); }
  points(seat: number): number { return points(this.rolls[seat]); }
  get over(): boolean { return this.where().frame > 9; }
  /** Where the pins stand that are still up. */
  get left(): [number, number][] { return this.at.filter((_, i) => this.up[i]); }

  begin(t: Throw): Sim { const sim = new Sim(this.up, this.at); sim.roll(t); return sim; }

  /** Writes down what the finished throw has done and passes the turn on. */
  finish(sim: Sim, told: Told | null = null): Outcome {
    const seat = this.turn, before = this.up.filter(Boolean).length, was = this.where(), rolls = this.rolls[seat];
    ({ up: this.up, at: this.at } = told ?? result(sim));
    const down = before - this.up.filter(Boolean).length, all = before === down;
    rolls.push(down);
    this.count++;
    const next = place(rolls), same = next.frame === was.frame;
    const out: Outcome = {
      seat, down, strike: all && was.fresh, spare: all && !was.fresh, gutter: down === 0 && sim.ball.gutter, split: was.fresh && split(this.up.flatMap((u, i) => (u ? [i] : []))),
      row: all && was.fresh ? streak(rolls) : 0, fresh: !same || next.fresh, up: [...this.up], over: false,
    };
    if (out.fresh) { this.up = Array(10).fill(true); this.at = SPOTS; }
    if (!same) {
      // The first one who has played the fewest frames is next.
      const frames = this.rolls.map((r) => place(r).frame);
      this.turn = frames.indexOf(Math.min(...frames));
    }
    out.over = this.over;
    return out;
  }
  /** Seats from the best to the last. */
  order(): number[] { return this.seats.map((_, i) => i).sort((a, b) => this.points(b) - this.points(a) || a - b); }
}
