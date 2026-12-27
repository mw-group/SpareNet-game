// What his hands do with the things of the world. Whoever stands still in peace and wants something goes a step up to it first and turns to it, so
// that his hands reach it; the wish itself waits for that, never longer than GOES. With the stick, in a fight, or beside an edge it is granted at once,
// as ever. The rules know nothing of all this: here only the wish is steered, as a player would do it, and what is seen waits for the hand.
import type { Ground, Link, Rest, Spot, Wish } from './types';
import { DEG, STEP } from './types';
import type { Near, World } from './world';

/** So long he goes up to a thing at most, and so near anything that is awake lets him do it at once. */
const GOES = 0.5, FOE = 12;
/** How far before him his hands are: at a door, at what lies on the ground, at the glass of a lamp, at a rope. */
const DOOR = 0.68, LIES = 0.6, GLASS = 0.62, ROPE = 0.45;
/** The glass of a lamp beside its post, and how high. */
const SIDE = 0.585, HIGH = 1.59;
/** Degrees a second at which he turns to it, and when the hand is there, in each movement (figure.ts). */
const TURNS = 620, TOUCH: Record<string, number> = { take: 0.37, kindle: 0.5, lay: 0.42, pick: 0.28 };

type Goal = { x: number; z: number; /** The thing itself: he looks there. */ to: { x: number; z: number } };
const turn = (a: number): number => (((a % 360) + 540) % 360) - 180;

/** Where the glass of a painted lamp hangs. */
export const glass = (r: Rest): Spot => { const a = (r.yaw ?? 0) / DEG; return { x: r.at[0] + Math.cos(a) * SIDE, y: r.at[1] + HIGH, z: r.at[2] - Math.sin(a) * SIDE }; };

/** Whether a lift is called with a rope: not what moves by itself, nor a chair, nor what goes once. */
export const roped = (l: Link): boolean => l.kind === 'lift' && !l.self && !l.floats && !l.one && Math.hypot(l.high[0] - l.low[0], l.high[2] - l.low[2]) < 0.5;
const cords = new WeakMap<Link, { x: number; z: number }>();
/** Where that rope hangs: inside the shaft, on the side where one gets on above. */
export function cord(g: Ground, l: Link): { x: number; z: number } {
  let c = cords.get(l); if (c) return c; const [x, y, z] = l.high; let best = 0, much = -1;
  for (let i = 0; i < 8; i++) { const a = (l.yaw + i * 45) / DEG; let n = 0; for (const d of [1.3, 1.6, 2.2]) { const px = x + Math.sin(a) * d, pz = z + Math.cos(a) * d, f = g.floorAt(px, pz, y + 0.3); if (f !== null && Math.abs(f - y) < 0.4 && !g.blocked(px, pz, y, 0.35)) n++; } if (n > much) { much = n; best = a; } }
  cords.set(l, c = { x: x + Math.sin(best) * 0.85, z: z + Math.cos(best) * 0.85 }); return c;
}

export class Grasp {
  private going: { near: Near; goal: Goal; t: number; was: number } | null = null;
  private looks: { x: number; z: number; t: number } | null = null;
  /** What is still seen as it was, until his hand is there: the id of a thing, a lamp, or 'heap'. */
  readonly waits = new Map<string, number>();
  /** What he wanted last, for the news that come of it. */
  private last: Near | null = null;

  /** After it: what he did not wish himself is forgotten. */
  after(wish: Wish): void { if (this.steers) { wish.x = wish.z = 0; this.steers = false; } }
  private steers = false;
  /** Just before a step of the rules. */
  before(w: World, wish: Wish): void {
    const h = w.hero, free = h.way === 'ground' && h.stance === 'idle', still = Math.hypot(wish.x, wish.z) < 0.08;
    for (const [id, t] of this.waits) if (t <= STEP || !free || !still) this.waits.delete(id); else this.waits.set(id, t - STEP);
    const busy = wish.light || wish.heavy || wish.roll || wish.drink || wish.guard || !!wish.toss;
    if (this.going) {
      const q = this.going; q.t += STEP; const d = Math.hypot(q.goal.x - h.x, q.goal.z - h.z), stuck = q.t > 0.15 && q.was - d < 0.004; q.was = d;
      // Whatever comes between, he still gets what he asked for, there and then; only a blow, a roll or a drink takes the place of it.
      if (!free || !still || busy || d < 0.12 || stuck || q.t >= GOES || this.fight(w) || !this.steer(w, wish, q.goal, d)) { this.going = null; if (busy) return; w.prefers = q.near.id; if (free) wish.use = true; this.reached(w, q.near, q.goal.to, still); return; }
      wish.use = w.wantUse = false; return;
    }
    if (wish.use || w.wantUse) {
      const n = w.near; this.last = n; w.prefers = ''; if (!n) return; const goal = this.goal(w, n);
      if (!goal || !free || !still || busy || this.fight(w)) return;
      const d = Math.hypot(goal.x - h.x, goal.z - h.z);
      if (d < 0.25 || !this.steer(w, wish, goal, d)) { this.reached(w, n, goal.to, true); return; }
      this.going = { near: n, goal, t: 0, was: d + 1 }; w.prefers = n.id; wish.use = w.wantUse = false; return;
    }
    const l = this.looks; if (!l) return; if ((l.t -= STEP) <= 0 || !free || !still || busy || h.target) { this.looks = null; return; }
    const by = turn(Math.atan2(l.x - h.x, l.z - h.z) * DEG - h.face), s = TURNS * STEP; h.face += Math.abs(by) <= s ? by : Math.sign(by) * s;
  }
  private reached(w: World, n: Near, to: { x: number; z: number }, calm: boolean): void { this.last = n; if (calm && !w.hero.target) this.looks = { ...to, t: 0.35 }; }
  private fight(w: World): boolean { const h = w.hero; return !!h.target || !!w.room || w.foes.some((f) => f.stance !== 'dead' && Math.hypot(f.x - h.x, f.z - h.z) < FOE && w.parts.awake(f)); }
  /** Lets him walk towards it. False where the ground ends before it. */
  private steer(w: World, wish: Wish, goal: Goal, d: number): boolean {
    const h = w.hero, dx = (goal.x - h.x) / d, dz = (goal.z - h.z) / d;
    for (const s of [0.3, 0.6]) { if (s > d + 0.3) break; const y = w.ground.floorAt(h.x + dx * s, h.z + dz * s, h.y + 0.3); if (y === null || Math.abs(y - h.y) > 0.4) return false; }
    // He runs as long as it is far, and walks up to it.
    const k = Math.max(0.45, Math.min(1, d * 1.3)); wish.x = dx * k; wish.z = dz * k; wish.run = false; this.steers = true; return true;
  }
  private goal(w: World, n: Near): Goal | null {
    const h = w.hero, by = (x: number, z: number, near: number): Goal => { const dx = h.x - x, dz = h.z - z, d = Math.hypot(dx, dz) || 1, k = Math.min(1, near / d); return { x: x + dx * k, z: z + dz * k, to: { x, z } }; };
    if (n.what === 'item' || n.what === 'chest' || n.what === 'weight') return by(n.at[0], n.at[2], LIES);
    if (n.what === 'light') { const r = w.areas.flatMap((a) => a.rests).find((q) => q.id === n.id), g = r && glass(r); return g ? by(g.x, g.z, GLASS) : null; }
    if (n.what === 'lift') { const l = w.away(n) ? w.areas.flatMap((a) => a.links).find((q) => q.id === n.id) : undefined, c = l && roped(l) ? cord(w.ground, l) : null; return c && by(c.x, c.z, ROPE); }
    if (n.what !== 'door') return null;
    const q = w.areas.flatMap((a) => a.doors).find((d) => d.id === n.id); if (!q) return null;
    const s = Math.sin(q.yaw / DEG), c = Math.cos(q.yaw / DEG), dx = h.x - q.at[0], dz = h.z - q.at[2], out = dx * s + dz * c, along = Math.max(-1, Math.min(1, (dx * c - dz * s) / Math.max(0.01, q.wide / 2 - 0.45))) * Math.max(0, q.wide / 2 - 0.45), side = Math.sign(out) || 1, x = q.at[0] + c * along, z = q.at[2] - s * along;
    return { x: x + s * side * Math.min(Math.abs(out), DOOR), z: z + c * side * Math.min(Math.abs(out), DOOR), to: { x, z } };
  }

  /** He looks to where somebody is who gives him something. */
  faces(to: Spot): void { this.looks = { x: to.x, z: to.z, t: 0.5 }; }
  /** What he took is seen until his hand is on it. How high it lay above his feet; null when somebody gave it to him. */
  took(w: World): number | null { const n = this.last; this.last = null; if (!n || (n.what !== 'item' && n.what !== 'chest')) return null; const up = n.what === 'chest' ? 0.45 : n.at[1] - w.hero.y; if (n.what === 'item') this.waits.set(n.id, up > 0.35 ? TOUCH.pick : TOUCH.take); return up; }
  lights(id: string): void { this.waits.set(id, TOUCH.kindle); }
  lays(): void { this.waits.set('heap', TOUCH.lay); }
  /** Whether it is still to be seen as it was. */
  has(id: string): boolean { return this.waits.has(id); }
}
