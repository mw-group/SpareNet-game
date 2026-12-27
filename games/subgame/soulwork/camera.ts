// The eye behind the hero. It hangs on a line behind his head, he is in the middle, and it goes where he goes. Which way it looks is up to
// the hand alone, or to the foe he is locked on. A wall that really stands between him and the eye draws it nearer along that same line;
// nothing else moves it: it does not climb, go round, look ahead, or step aside. What is narrow stops nothing, the scene leaves it out (`clear`).

import type { Body, Ground, Spot } from './types';
import { DEG } from './types';

/** From now towards `to`, the same at any frame rate. */
export const soft = (now: number, to: number, rate: number, dt: number): number => now + (to - now) * (1 - Math.exp(-rate * dt));
/** The way round from one angle to another, -180 to 180. */
export const turn = (from: number, to: number): number => ((((to - from) % 360) + 540) % 360) - 180;

const FAR = 4.3, HEAD = 1.55, SKIN = 0.28, FOV = 58, LOWEST = -42, HIGHEST = 66;
/** Metres it stands farther off as long as something large is there to fight. */
const LARGE = 1.2;
/** Degrees the eye looks up higher as long as he is locked on this one: its hands go up so far that a wall at his back would cut them off. */
const LIFTED: Record<string, number> = { swallower: 11 };
/** In to a wall: metres a second. Out again: seconds it waits (on a lift the next gallery comes soon), and how it goes. */
const IN = 40, WAIT = 0.7, WAIT_LIFT = 1, OUT = 3, OUT_MOST = 5;
/** So near that he fills the picture or is not drawn at all, it waits only this long as soon as he walks straight away from the wall: at every corner of a tower's stairs. Not when he goes along it, or the eye would come and go at every post. */
const SOON = 0.15;
/** Nearer than this the point it hangs on goes up a little, by RAISE at the most. */
const CLOSE = 1.5, RAISE = 0.35;

export interface Look { eye: { x: number; y: number; z: number }; at: { x: number; y: number; z: number }; fov: number }

export class Eye {
  yaw = 0; pitch = 12;
  /** What the picture is drawn from. */
  look: Look = { eye: { x: 0, y: 0, z: 0 }, at: { x: 0, y: 0, z: 1 }, fov: FOV };
  /** Metres between the eye and the hero's head: very near, the hero is not drawn. */
  room = FAR;
  private x = 0; private y = 0; private z = 0; private far = FAR; private idle = 9; private wait = 0; private hx = NaN; private hz = 0;

  /** At once behind the hero; `aside`: so many degrees round, where something stands at his back (the lamp he comes to himself at). */
  behind(h: Body, aside = 0): void { this.yaw = h.face + aside; this.pitch = 12; this.x = h.x; this.y = h.y + HEAD; this.z = h.z; this.room = this.far = FAR; this.wait = 0; this.idle = 9; this.hx = NaN; }

  /** He has been moved from one place to another that looks just the same, `turn` degrees round. All it remembers goes along in the same frame, so that nothing is seen of it. */
  pass(from: Spot, to: Spot, turn: number): void {
    const c = Math.cos(turn / DEG), s = Math.sin(turn / DEG), move = (q: Spot): Spot => { const x = q.x - from.x, z = q.z - from.z; return { x: to.x + x * c + z * s, y: q.y + to.y - from.y, z: to.z + z * c - x * s }; };
    const own = move({ x: this.x, y: this.y, z: this.z }); this.x = own.x; this.y = own.y; this.z = own.z; this.yaw += turn; this.hx = NaN;
    this.look = { eye: move(this.look.eye), at: move(this.look.at), fov: this.look.fov };
  }

  /** `high`: how far up a jump has carried the foe; the eye looks up with it. `large`: something large is there to fight, locked on or not. */
  update(dt: number, h: Body, ground: Ground, foe: Body | null, look: { x: number; y: number }, touch: boolean, high = 0, large = 0): void {
    if (look.x || look.y) this.idle = 0; else this.idle += dt;
    // At once sideways and softly in height, so that steps and ledges stay calm; down a deep fall and on a lift it stays with him.
    const up = h.y + HEAD * (h.way === 'still' ? 0.8 : 1);
    this.x = soft(this.x, h.x, 14, dt); this.z = soft(this.z, h.z, 14, dt); this.y = soft(this.y, up, Math.max(Math.abs(up - this.y) > 2 ? 16 : 8, h.way === 'fall' ? h.vy * 1.6 : 0, h.way === 'lift' ? 40 : 0), dt);
    if (foe) this.towards(dt, h, foe, high);
    else { this.yaw += look.x; this.pitch = Math.max(LOWEST, Math.min(HIGHEST, this.pitch - look.y)); if (touch) this.follow(dt, h); }
    // How fast he goes the way it looks, and that he does so more than sideways: then what lies behind the eye is left behind for good.
    const w = this.yaw / DEG, mx = h.x - this.hx, mz = h.z - this.hz, ahead = mx * Math.sin(w) + mz * Math.cos(w), leaves = ahead > 1.5 * dt && ahead > Math.abs(mx * Math.cos(w) - mz * Math.sin(w)) * 1.5;
    this.hx = h.x; this.hz = h.z;
    this.far = soft(this.far, FAR + (large || (foe && foe.tall > 2.6) ? LARGE : 0), 1.6, dt);

    const a = this.yaw / DEG, p = this.pitch / DEG, dx = -Math.sin(a) * Math.cos(p), dy = Math.sin(p), dz = -Math.cos(a) * Math.cos(p);
    // Asked from where he really is: the point it hangs on comes a little after him and may lie in the corner he has just gone round.
    const clear = ground.ray({ x: h.x, y: this.y, z: h.z }, { x: this.x + dx * this.far, y: this.y + dy * this.far, z: this.z + dz * this.far }, SKIN, true) * this.far;
    if (clear < this.room) { this.room = Math.max(clear, this.room - IN * dt); this.wait = h.way === 'lift' ? WAIT_LIFT : WAIT; }
    else if ((this.wait -= dt) <= 0 || (leaves && this.room < CLOSE && this.wait < WAIT - SOON && clear > this.room + 0.3)) this.room = Math.min(clear, this.room + Math.min(OUT_MOST * dt, (clear - this.room) * (1 - Math.exp(-OUT * dt))));

    const eye = { x: this.x + dx * this.room, y: this.y + dy * this.room, z: this.z + dz * this.room }, raise = RAISE * Math.max(0, 1 - this.room / CLOSE);
    if (raise > 0) eye.y += raise * ground.ray(eye, { x: eye.x, y: eye.y + raise, z: eye.z }, 0.15, true);
    this.look = { eye, at: { x: eye.x - dx * 4, y: eye.y - dy * 4, z: eye.z - dz * 4 }, fov: FOV };
  }
  /** Locked on: only the direction, to the foe. */
  private towards(dt: number, h: Body, foe: Body, high: number): void {
    const dx = foe.x - h.x, dz = foe.z - h.z, d = Math.hypot(dx, dz);
    // Near the foe the direction to it runs round quickly: there the eye turns with less haste.
    this.yaw += turn(this.yaw, Math.atan2(dx, dz) * DEG) * (1 - Math.exp(-7.5 * Math.min(1, d / 2.2) * dt));
    // Down on both, so that he does not hide the one before him; higher up for whoever is tall, stands above him, or leaps.
    const rise = Math.atan2(foe.y - h.y, Math.max(3, d)) * DEG;
    this.pitch = soft(this.pitch, Math.max(-14, Math.min(42, 23 - rise * 0.75 - Math.max(0, foe.tall - 1.8) * 3.4 - Math.min(3, high) * 6 - (LIFTED[foe.sort] ?? 0))), high > 0.4 ? 7 : 3.5, dt);
  }
  /** By touch the thumb that turns it is needed elsewhere: there it comes slowly round behind one who walks away; never when he walks towards it, nor when he only slides along a wall. */
  private follow(dt: number, h: Body): void {
    if (dt <= 0 || this.idle < 0.8 || h.way !== 'ground' || !(Math.hypot(h.x - this.hx, h.z - this.hz) < 1.2)) return;
    const vx = (h.x - this.hx) / dt, vz = (h.z - this.hz) / dt, pace = Math.hypot(vx, vz); if (pace < 1.2 || pace < Math.hypot(h.vx, h.vz) * 0.85) return;
    const d = turn(this.yaw, Math.atan2(vx, vz) * DEG), a = Math.abs(d); if (a < 140) this.yaw += d * Math.min(1, dt * 1.1 * Math.min(1, a / 30));
    if (this.idle > 4) this.pitch = soft(this.pitch, 12, 0.35, dt);
  }
}

/** The nearest within reach of a blow or two, wherever he stands: for the one that comes from behind. */
export function closest(h: Body, foes: readonly Body[], ground: Ground, reach = 6): Body | null {
  let best: Body | null = null, least = reach;
  for (const f of foes) {
    const d = Math.hypot(f.x - h.x, f.z - h.z) - f.r; if (f.stance === 'dead' || d > least || Math.abs(f.y - h.y) > 3) continue;
    if (ground.ray({ x: h.x, y: h.y + 1.5, z: h.z }, { x: f.x, y: f.y + f.tall * 0.7, z: f.z }, 0, false, true) >= 1) { least = d; best = f; }
  }
  return best;
}
/** Whom to lock on: ahead, near, in sight. `side`: the next one to the left (-1) or right (1) of the one held now. */
export function aim(h: Body, foes: readonly Body[], ground: Ground, yaw: number, held: Body | null = null, side = 0): Body | null {
  let best: Body | null = null, least = 1e9;
  const at = held ? Math.atan2(held.x - h.x, held.z - h.z) * DEG : yaw;
  for (const f of foes) {
    if (f.stance === 'dead' || f === held) continue;
    const d = Math.hypot(f.x - h.x, f.z - h.z); if (d > 17 + f.r || Math.abs(f.y - h.y) > 7) continue;
    const a = turn(at, Math.atan2(f.x - h.x, f.z - h.z) * DEG);
    if (side ? Math.sign(a) !== side || Math.abs(a) > 100 : Math.abs(a) > 62) continue;
    if (ground.ray({ x: h.x, y: h.y + 1.5, z: h.z }, { x: f.x, y: f.y + f.tall * 0.7, z: f.z }, 0, false, true) < 1) continue;
    const v = d + Math.abs(a) * (side ? 0.25 : 0.13); if (v < least) { least = v; best = f; }
  }
  return best;
}
