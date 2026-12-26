// A noose somebody has thrown over the hero, and the rope that hangs on it. Slack it only lies there; taut it holds him, and only then a
// blow finds something to cut. The rules of who catches and who cuts are in index.ts; here is only what the rope does.

import type { Body, HeroBody, Spot } from '../types';
import type { Move, Rope } from './types';

/** How much of the way it draws him, by burden: right up, two thirds, half, a single step. */
const SHARE = [1, 2 / 3, 1 / 2], STEP_ = 0.7;
/** So near to its end it is taut; so near before whoever draws it lets go; steeper than this it slips off him. */
const TAUT = 0.06, HANDS = 1.1, STEEP = 1.6;

export function tie(h: HeroBody, by: Body, q: NonNullable<Move['ropes']>, rings: readonly Spot[]): Rope {
  let ring: Spot | null = null, near = q.long;
  if (!q.hauls) for (const o of rings) { const d = Math.hypot(o.x - h.x, o.z - h.z); if (d <= near && Math.abs(o.y - h.y) < STEEP) { near = d; ring = o; } }
  const end = ring ?? by, d = Math.hypot(end.x - h.x, end.z - h.z);
  return { x: end.x, y: end.y, z: end.z, long: q.hauls ? d : Math.max(q.long, ring ? 0 : d), left: q.stays, t: 0, by, held: ring ? null : by, taut: false, since: 9, hauls: q.hauls ?? null, drawn: null, ready: false };
}
/** Where on it he strikes: an arm's length from him. */
export function spot(h: HeroBody, r: Rope): Spot {
  const d = Math.hypot(r.x - h.x, r.z - h.z), k = d > 0 ? Math.min(1, 0.9 / d) : 0; return { x: h.x + (r.x - h.x) * k, y: h.y + 1, z: h.z + (r.z - h.z) * k };
}
/** One step. Changes how fast he goes; says when it is drawn tight and when it is off him. */
export function hold(h: HeroBody, r: Rope, dt: number): 'taut' | 'loose' | null {
  if (r.held) { r.x = r.held.x; r.y = r.held.y; r.z = r.held.z; }
  r.t += dt; r.left -= dt;
  const dx = h.x - r.x, dz = h.z - r.z, d = Math.hypot(dx, dz) || 1e-6, x = dx / d, z = dz / d;
  if (r.left <= 0 || r.by.stance === 'dead' || h.stance === 'dead' || Math.abs(r.y - h.y) > STEEP || d > r.long + 1) return 'loose';
  if (r.hauls && r.drawn === null && r.t >= r.hauls.after) {
    const way = Math.max(0, d - r.by.r - HANDS); if (r.by.stance === 'open' || way <= 0) return 'loose';
    r.drawn = h.load < 3 ? way * SHARE[h.load] : Math.min(way, STEP_);
  }
  if (r.drawn !== null && r.hauls) {
    // Level and even, without a jerk: it begins and ends softly.
    if (r.drawn <= 0.02 || r.t > r.hauls.after + 2) return 'loose';
    const v = Math.min(r.hauls.speed, (r.t - r.hauls.after) * 40 + 1, r.drawn * 9 + 0.5), go = Math.min(v, r.drawn / dt); r.drawn -= go * dt; h.vx = -x * go; h.vz = -z * go; r.taut = true; r.since = 0; return null;
  }
  // Only what leads farther away than its end is taken off; along the circle he still walks.
  const out = h.vx * x + h.vz * z, most = (r.long - d) / dt; if (out > most) { const less = out - Math.max(most, -4); h.vx -= x * less; h.vz -= z * less; }
  const was = r.taut; r.taut = !!r.hauls || d >= r.long - TAUT; r.since = r.taut ? 0 : r.since + dt;
  return r.taut && !was ? 'taut' : null;
}
