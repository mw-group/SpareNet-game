// Lays out the causeway ahead of the runner, row by row.
//
// The generator walks a path of its own through the lanes and only puts things on that path which can
// be passed (jumped, ducked under or run over). Everything else goes into the other lanes. So every
// stretch can be run without being hit, whatever comes out of the dice.
import type { Random } from '../../../engine/api/core';
import { HOLE, LANE, TILE } from './models';

export type Kind = 'log' | 'net' | 'rock' | 'boat' | 'crab' | 'hole';
export type Gift = 'shell' | 'bubble' | 'kite';

export interface Obstacle {
  kind: Kind; model: string; x: number; z: number;
  /** Half width, half length and the height span that hurts. */
  hw: number; hl: number; y0: number; y1: number;
  /** Set for things whose top can be run on. */
  deck?: number;
  /** Sideways speed of a crab. */
  move?: number;
}
export interface Light { x: number; y: number; z: number }
export interface Row { obstacles: Obstacle[]; lights: Light[]; gift?: { kind: Gift; x: number; z: number }; end: number }

export const DECK = 1.1;

const SHAPE: Record<Exclude<Kind, 'hole'>, Pick<Obstacle, 'hw' | 'hl' | 'y0' | 'y1' | 'deck'>> = {
  log: { hw: 0.95, hl: 0.3, y0: 0, y1: 0.7 },
  net: { hw: 1, hl: 0.15, y0: 1.12, y1: 3.1 },
  rock: { hw: 0.85, hl: 0.6, y0: 0, y1: 2.3 },
  boat: { hw: 0.88, hl: 2.9, y0: 0, y1: DECK, deck: DECK },
  crab: { hw: 0.75, hl: 0.4, y0: 0, y1: 0.85 },
};

const GRAVITY = 27;
export const JUMP = 9.6;
export { GRAVITY };
/** Seconds in the air of a full jump on level ground. */
const AIR = (2 * JUMP) / GRAVITY;

export class Course {
  /** Where the next row may start. */
  private z: number;
  private path = 0;
  private sinceGift = 0;
  private sinceHole = 0;
  private rows = 0;

  constructor(private random: Random, start: number) { this.z = start; }

  get front(): number { return this.z; }
  /** Leave the road empty up to here, after a flight or around a lighthouse. */
  clear(until: number): void { this.z = Math.max(this.z, until); }

  /** `level` runs from 0 (first metres) to 1 (as hard as it gets), `speed` is in metres per second. */
  next(speed: number, level: number): Row {
    const r = this.random, obstacles: Obstacle[] = [], lights: Light[] = [];
    this.rows++;
    const from = this.path, at = this.z;
    if (r.chance(0.62)) this.path = Math.max(-1, Math.min(1, this.path + (r.chance(0.5) ? 1 : -1)));
    // The first rows teach one thing each: a jump, a duck, a change of lane.
    const lesson = this.rows <= 3 ? (['log', 'net', 'rock'] as const)[this.rows - 1] : null;
    const x = this.path * LANE;
    let z = at, end = at;

    const add = (kind: Exclude<Kind, 'hole'>, lane: number, model: string = kind, more: Partial<Obstacle> = {}): Obstacle => {
      const o: Obstacle = { kind, model, x: lane * LANE, z, ...SHAPE[kind], ...more };
      obstacles.push(o);
      end = Math.max(end, z + o.hl);
      return o;
    };
    const boat = (lane: number, dz = 0): void => { const o = add('boat', lane, r.chance(0.5) ? 'boat0' : 'boat1'); o.z += o.hl + dz; end = Math.max(end, o.z + o.hl); };

    this.sinceHole++;
    if (!lesson && this.sinceHole > 5 && level > 0.12 && r.chance(0.2)) {
      // A hole always lies in the middle of a road tile.
      this.sinceHole = 0;
      z = Math.ceil(at / TILE + 0.5) * TILE;
      obstacles.push({ kind: 'hole', model: '', x: 0, z, hw: LANE * 2, hl: HOLE - 0.35, y0: -9, y1: 0.12 });
      end = z + HOLE;
      this.arc(lights, x, z, speed);
    } else if (lesson === 'log' || (!lesson && r.chance(0.1 + level * 0.08))) {
      add('log', 0, 'logWide', { hw: LANE * 1.5 });
      this.arc(lights, x, z, speed);
    } else if (lesson === 'net' || (!lesson && r.chance(0.1 + level * 0.06))) {
      add('net', 0, 'netWide', { hw: LANE * 1.5 + 0.2 });
      this.line(lights, x, z - 3, z + 3);
    } else {
      const roll = r.next();
      // What stands on the path itself.
      if (lesson || roll < 0.34) this.line(lights, x, z - 1, z + 7);
      else if (roll < 0.56) { add('log', this.path); this.arc(lights, x, z, speed); }
      else if (roll < 0.74) { add('net', this.path); this.line(lights, x, z - 3, z + 3); }
      else {
        const n = r.chance(0.35 + level * 0.3) ? 2 : 1;
        for (let i = 0; i < n; i++) boat(this.path, i * 6);
        this.line(lights, x, z + 1, end - 0.6, DECK);
      }
      // And in the other lanes.
      for (const lane of [-1, 0, 1]) {
        if (lane === this.path || !(lesson || r.chance(0.5 + level * 0.42))) continue;
        const k = r.next();
        if (lesson || k < 0.42) add('rock', lane);
        else if (k < 0.62) boat(lane);
        else if (k < 0.8) add(r.chance(0.5) ? 'log' : 'net', lane);
        // Crabs walk between the lanes beside the path, never on it.
        else if (level > 0.25 && this.path !== 0 && lane !== 0) add('crab', lane, 'crab', { move: lane * -1 });
        else add('rock', lane);
      }
    }

    // Lead the eye from the lane before to the lane now.
    if (this.path !== from && this.rows > 3) this.line(lights, from * LANE, at - speed * 0.62, at - speed * 0.38);

    this.sinceGift++;
    let gift: Row['gift'];
    if (this.sinceGift > 9 && r.chance(0.3)) {
      this.sinceGift = 0;
      const kind = r.pick<Gift>(['shell', 'bubble', 'kite']);
      gift = { kind, x, z: end + speed * 0.3 };
    }
    // Time to see it, decide and move: shorter as it gets harder, never less than a full jump and a bit.
    this.z = end + speed * (AIR + 0.55 - level * 0.33) + (lesson ? 9 : 0);
    return { obstacles, lights, gift, end };
  }

  /** Lights in the shape of the jump that clears `z`. */
  private arc(list: Light[], x: number, z: number, speed: number): void {
    const n = 5;
    for (let i = 0; i < n; i++) {
      const t = ((i + 0.5) / n) * AIR;
      list.push({ x, y: 0.75 + JUMP * t - (GRAVITY / 2) * t * t, z: z + (t - AIR / 2) * speed });
    }
  }
  private line(list: Light[], x: number, z0: number, z1: number, y = 0): void {
    for (let z = z0; z <= z1; z += 1.7) list.push({ x, y: y + 0.7, z });
  }
}
