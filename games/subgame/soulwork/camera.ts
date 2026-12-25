// The eye behind the hero. It never stands in a wall and never looks through one, it moves softly, and nothing ever shakes it.
// Locked on a foe it keeps both in the picture: the hero below the middle, the foe above it, and it steps back for a large one.

import type { Body, Ground } from './types';
import { DEG } from './types';

/** From now towards `to`, the same at any frame rate. */
export const soft = (now: number, to: number, rate: number, dt: number): number => now + (to - now) * (1 - Math.exp(-rate * dt));
/** The way round from one angle to another, -180 to 180. */
export const turn = (from: number, to: number): number => ((((to - from) % 360) + 540) % 360) - 180;

const FAR = 4.3, HEAD = 1.55, SKIN = 0.28, FOV = 58;
const LOWEST = -42, HIGHEST = 66;

export interface Look { eye: { x: number; y: number; z: number }; at: { x: number; y: number; z: number }; fov: number }

export class Eye {
  yaw = 0; pitch = 12;
  /** What the picture is drawn from. */
  look: Look = { eye: { x: 0, y: 0, z: 0 }, at: { x: 0, y: 0, z: 1 }, fov: FOV };
  /** Metres between the eye and the hero's head: very near, the hero is not drawn. */
  room = FAR;
  private x = 0; private y = 0; private z = 0; private far = FAR; private idle = 9; private locked = 0; private mx = 0; private my = 0; private mz = 0; private side = 0.35; private over = 0;

  /** At once behind the hero. */
  behind(h: Body): void { this.yaw = h.face; this.pitch = 12; this.x = h.x; this.y = h.y + HEAD; this.z = h.z; this.room = this.far = FAR; this.locked = 0; this.mx = this.my = this.mz = 0; }

  private rise = 0;
  /** `air`: how high something large floats before him that he has not locked on: the eye steps back and looks up a little by itself. `high`: how far up a jump has carried the foe; the eye looks up with it. */
  update(dt: number, h: Body, ground: Ground, foe: Body | null, look: { x: number; y: number }, touch: boolean, high = 0, air = 0): void {
    if (look.x || look.y) this.idle = 0; else this.idle += dt;
    // The point it hangs on follows at once sideways and softly in height, so that steps and ledges stay calm.
    const up = h.y + HEAD * (h.way === 'still' ? 0.8 : 1);
    this.x = soft(this.x, h.x, 14, dt); this.z = soft(this.z, h.z, 14, dt); this.y = soft(this.y, up, Math.abs(up - this.y) > 2 ? 16 : 8, dt);
    this.locked = soft(this.locked, foe ? 1 : 0, foe ? 5 : 3, dt);
    this.rise = soft(this.rise, foe ? 0 : Math.min(1, air), 1.6, dt);
    let far = FAR + this.rise * 1.7, mx = 0, my = 0, mz = 0;
    if (foe) {
      const dx = foe.x - h.x, dz = foe.z - h.z, d = Math.hypot(dx, dz), big = Math.max(0, foe.tall - 1.8);
      // Near the foe the direction to it runs round quickly: there the eye turns with less haste.
      const want = Math.atan2(dx, dz) * DEG, haste = Math.min(1, d / 2.2);
      this.yaw += turn(this.yaw, want) * (1 - Math.exp(-7.5 * haste * dt));
      // Looks down on both, the more the nearer they are, so that the hero does not hide the foe; up again for what is as high as a house.
      const rise = Math.atan2(foe.y - h.y, Math.max(3, d)) * DEG;
      this.pitch = soft(this.pitch, Math.max(-14, Math.min(42, 23 + 7 * Math.max(0, 1 - Math.max(0, d - 2) / 5) - rise * 0.75 - big * 3.4 - Math.min(3, high) * 6)), high > 0.4 ? 7 : 3.5, dt);
      far = FAR + Math.min(1.1, big * 0.55) + Math.min(1.2, Math.max(0, d - 4) * 0.12) + Math.min(3, high) * 0.4;
      const reach = Math.min(0.34, 1.7 / Math.max(1, d)); mx = dx * reach; mz = dz * reach; my = (foe.y - h.y) * reach + big * 0.24;
    } else {
      this.yaw += look.x; this.pitch = Math.max(LOWEST, Math.min(HIGHEST, this.pitch - look.y));
      // Without a hand on it, it comes slowly round behind one who walks away; never when he walks towards it.
      const pace = Math.hypot(h.vx, h.vz);
      if (this.idle > (touch ? 0.8 : 2.6) && pace > 1.2 && h.way === 'ground') {
        const d = turn(this.yaw, Math.atan2(h.vx, h.vz) * DEG), a = Math.abs(d);
        if (a < 140) this.yaw += d * Math.min(1, dt * (touch ? 1.1 : 0.55) * Math.min(1, a / 30));
        if (this.idle > 4) this.pitch = soft(this.pitch, 12, 0.35, dt);
      }
    }
    this.mx = soft(this.mx, mx, 4, dt); this.my = soft(this.my, my, 4, dt); this.mz = soft(this.mz, mz, 4, dt); this.far = soft(this.far, far, 2.5, dt);
    // In front of a drop or under a low roof the eye would sink into the floor or the ceiling; the ray takes care of both.
    const a = this.yaw / DEG, low = this.pitch / DEG, back = this.far * Math.cos(low);
    // A low wall between the eye and his legs: look over it from higher up. Judged by where the eye would stand without that, so it does not swing.
    const legs = this.pitch > -4 && this.room > this.far * 0.9 && ground.ray({ x: this.x, y: h.y + 0.45, z: this.z }, { x: this.x - Math.sin(a) * back, y: this.y + Math.sin(low) * this.far, z: this.z - Math.cos(a) * back }, 0) < 0.98;
    this.over = soft(this.over, legs ? 17 : 0, legs ? 3 : 1.5, dt);
    const p = Math.min(HIGHEST, this.pitch + this.over - this.rise * 13) / DEG, cx = Math.cos(a) * this.side, cz = -Math.sin(a) * this.side;
    const head = { x: this.x, y: this.y, z: this.z };
    // A step to the right, so that the hero does not cover what lies ahead; not into a wall beside him.
    const k = ground.ray(head, { x: head.x + cx * 1.8, y: head.y, z: head.z + cz * 1.8 }, SKIN); this.side = soft(this.side, (0.35 + 0.95 * this.locked) * Math.min(1, Math.max(0, k * 1.8 - 0.4)), 5, dt);
    const from = { x: head.x + cx, y: head.y, z: head.z + cz };
    const to = { x: from.x - Math.sin(a) * Math.cos(p) * this.far, y: from.y + Math.sin(p) * this.far, z: from.z - Math.cos(a) * Math.cos(p) * this.far };
    const clear = ground.ray(from, to, SKIN) * this.far;
    // In at once, out slowly: a pillar that passes must not pump the picture.
    this.room = clear < this.room ? Math.max(clear, soft(this.room, clear, 30, dt)) : soft(this.room, clear, 3.2, dt); if (this.room > clear) this.room = clear;
    const q = this.room / this.far, eye = { x: from.x + (to.x - from.x) * q, y: from.y + (to.y - from.y) * q, z: from.z + (to.z - from.z) * q };
    // Pressed against a wall it looks over the hero's shoulder from a little higher, as far as the ceiling allows.
    const lift = Math.max(0, 1.5 - this.room) * 0.45; if (lift > 0) eye.y += lift * ground.ray(eye, { x: eye.x, y: eye.y + lift, z: eye.z }, 0.15);
    const l = this.locked;
    this.look = { eye, at: { x: from.x + this.mx * l + Math.sin(a) * Math.cos(p) * 2, y: from.y + this.my * l - Math.sin(p) * 2, z: from.z + this.mz * l + Math.cos(a) * Math.cos(p) * 2 }, fov: FOV };
  }
}

/** The nearest within reach of a blow or two, wherever he stands: for the one that comes from behind. */
export function closest(h: Body, foes: readonly Body[], ground: Ground, reach = 6): Body | null {
  let best: Body | null = null, least = reach;
  for (const f of foes) {
    const d = Math.hypot(f.x - h.x, f.z - h.z) - f.r; if (f.stance === 'dead' || d > least || Math.abs(f.y - h.y) > 3) continue;
    if (ground.ray({ x: h.x, y: h.y + 1.5, z: h.z }, { x: f.x, y: f.y + f.tall * 0.7, z: f.z }) >= 1) { least = d; best = f; }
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
    if (ground.ray({ x: h.x, y: h.y + 1.5, z: h.z }, { x: f.x, y: f.y + f.tall * 0.7, z: f.z }) < 1) continue;
    const v = d + Math.abs(a) * (side ? 0.25 : 0.13); if (v < least) { least = v; best = f; }
  }
  return best;
}
