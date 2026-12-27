// The end of the last fight: he takes the shadow off the scale. It sits before him with raised hands and weighs nothing; he goes up to it, lifts it, sets it
// down at his left, and as its feet touch the ground it runs out like ink. Times and places come from his clip `lifts` (07, docs/BEAM.md).

import type { Body } from './types';

/** Seconds until he stands right before it, and how far from its middle that is. */
const COMES = 0.9, BEFORE = 0.75;
/** Where it is while he plays the clip: to his left, up, before him, in metres. Its shoulders stay between his hands. */
const WAY: [t: number, x: number, y: number, z: number][] = [[0, 0, 0, 0.75], [1.8, 0, 0, 0.75], [2.1, 0, 0.04, 0.72], [2.4, 0.07, 0.6, 0.45], [2.7, 0, 0.78, 0.31], [3.7, 0, 0.79, 0.31], [4, 0.23, 0.55, 0.34], [4.3, 0.46, 0.2, 0.38], [4.6, 0.51, 0, 0.42]];
/** From then on its legs reach down, it runs out, and he stands with empty hands. */
const STANDS = 3.8, RUNS = 4.6, LONG = 0.5, ENDS = 5.2;
const DEG = 180 / Math.PI, turn = (from: number, to: number): number => ((((to - from) % 360) + 540) % 360) - 180, soft = (k: number): number => k * k * (3 - 2 * k);

/** Where the shadow is, whether it stands, and how much of it has run out, 0 to 1. */
export interface Carried { x: number; y: number; z: number; face: number; stands: boolean; out: number }

export class LiftDown {
  /** The whole of it, in seconds. */
  static readonly long = COMES + ENDS;
  /** Second of his clip; below 0 he still comes nearer. */
  t = -COMES; carried: Carried | null = null;
  /** Metres a second at which he still comes nearer, or steps back if he stood too close. */
  readonly pace: number;
  private from: { x: number; z: number; face: number }; private to: { x: number; z: number; face: number };
  constructor(readonly him: Body, readonly it: Body) {
    const dx = it.x - him.x, dz = it.z - him.z, d = Math.hypot(dx, dz) || 1, face = Math.atan2(dx, dz) * DEG;
    this.from = { x: him.x, z: him.z, face: it.face }; this.to = { x: it.x - dx / d * BEFORE, z: it.z - dz / d * BEFORE, face }; this.pace = (d - BEFORE) / COMES;
  }
  /** Moves both. True once it is over. */
  step(dt: number): boolean {
    this.t += dt; const { him, it, from, to } = this, k = soft(Math.min(1, 1 + Math.min(0, this.t) / COMES));
    him.x = from.x + (to.x - from.x) * k; him.z = from.z + (to.z - from.z) * k; him.face = to.face; it.face = from.face + turn(from.face, to.face + 180) * k;
    if (this.t > 0) {
      const t = Math.min(this.t, WAY[WAY.length - 1][0]), i = Math.max(1, WAY.findIndex((q) => q[0] >= t)), a = WAY[i - 1], b = WAY[i], u = soft((t - a[0]) / (b[0] - a[0])), [x, y, z] = [1, 2, 3].map((n) => a[n] + (b[n] - a[n]) * u), s = Math.sin(to.face / DEG), c = Math.cos(to.face / DEG);
      this.carried = { x: to.x + x * c + z * s, y: it.y + y, z: to.z - x * s + z * c, face: to.face + 180, stands: this.t > STANDS, out: Math.max(0, Math.min(1, (this.t - RUNS) / LONG)) };
    }
    return this.t >= ENDS;
  }
}
