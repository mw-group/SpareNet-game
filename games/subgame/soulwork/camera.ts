// The eye behind the hero. It never stands in a wall and never looks through one, it moves softly, and nothing ever shakes it.
// Locked on a foe it keeps both in the picture: the hero below the middle, the foe above it, and it steps back for a large one.

import type { Body, Ground } from './types';
import { DEG } from './types';

/** From now towards `to`, the same at any frame rate. */
export const soft = (now: number, to: number, rate: number, dt: number): number => now + (to - now) * (1 - Math.exp(-rate * dt));
/** The way round from one angle to another, -180 to 180. */
export const turn = (from: number, to: number): number => ((((to - from) % 360) + 540) % 360) - 180;

const FAR = 4.3, HEAD = 1.55, SKIN = 0.28, FOV = 58;
const LOWEST = -42, HIGHEST = 66, ROUND = 3.6;

export interface Look { eye: { x: number; y: number; z: number }; at: { x: number; y: number; z: number }; fov: number }

export class Eye {
  yaw = 0; pitch = 12;
  /** What the picture is drawn from. */
  look: Look = { eye: { x: 0, y: 0, z: 0 }, at: { x: 0, y: 0, z: 1 }, fov: FOV };
  /** Metres between the eye and the hero's head: very near, the hero is not drawn. */
  room = FAR;
  /** How much nearer it shall come, 0 to 1: for the finishing thrust. It goes there and back slowly, and never when a wall is close behind. */
  near = 0; private drawn = 0;
  private x = 0; private y = 0; private z = 0; private far = FAR; private idle = 9; private locked = 0; private mx = 0; private my = 0; private mz = 0; private side = 0.35; private over = 0;

  /** At once behind the hero. */
  behind(h: Body): void { this.yaw = h.face; this.pitch = 12; this.x = h.x; this.y = h.y + HEAD; this.z = h.z; this.room = this.far = FAR; this.locked = 0; this.mx = this.my = this.mz = 0; this.bend = this.steep = this.wayO = this.wayP = this.tight = this.slow = this.near = this.drawn = 0; }

  /** Seconds that he still counts as on a lift: the point the eye hangs on comes after him. */
  private ride = 0;
  /** On a lift: the direction in which the most room stays all the way up and down, so that it need not come close at every gallery. It goes there by itself unless a hand turns it. */
  private open: number | null = null;
  private openest(h: Body, ground: Ground): number {
    let best = -9, way = this.yaw; const y = h.y + HEAD, p = this.pitch / DEG;
    for (let o = 0; o < 360; o += 15) {
      const a = (this.yaw + o) / DEG, off = Math.min(o, 360 - o); let least = FAR, sum = 0, n = 0;
      for (let d = -24; d <= 24; d += 1.5) { const m = ground.ray({ x: h.x, y: y + d, z: h.z }, { x: h.x - Math.sin(a) * Math.cos(p) * FAR, y: y + d + Math.sin(p) * FAR, z: h.z - Math.cos(a) * Math.cos(p) * FAR }, SKIN) * FAR; if (m < 0.95) continue; least = Math.min(least, m); sum += m; n++; }
      const k = least + sum / Math.max(1, n) - off / 200; if (k > best) { best = k; way = this.yaw + o; }
    }
    return way;
  }
  private rise = 0; private top = { x: 0, y: 0, z: 0 }; private dir: [number, number, number] = [0, 0, 1]; private wide = FOV; private slow = 0;
  /** Going round a wall: how far the eye stands to the side of its own direction and above it, and where it is bound for. `yaw` stays as it is, so that "ahead" does not turn under his hand. */
  private bend = 0; private steep = 0; private wayO = 0; private wayP = 0; private tight = 0; private stay = 0;
  /** With his back to a wall the eye would sit in his neck, and what the foe lifts its hand for would be out of the picture. Then it goes round to the side with the most room. */
  private round(dt: number, h: Body, ground: Ground, foe: Body | null): void {
    const head = { x: h.x, y: h.y + HEAD, z: h.z }, room = (o: number, p: number): number => {
      const a = (this.yaw + o) / DEG, q = p / DEG, c = Math.cos(q) * ROUND, k = ground.ray(head, { x: head.x - Math.sin(a) * c, y: head.y + Math.sin(q) * ROUND, z: head.z - Math.cos(a) * c }, SKIN - 0.08 * Math.min(1, Math.abs(o) / 30 + Math.abs(p - this.pitch) / 45)), eye = { x: head.x - Math.sin(a) * c * k, y: head.y + Math.sin(q) * ROUND * k, z: head.z - Math.cos(a) * c * k };
      // From a doorway behind him the post would hide him: both his shoulders must be seen from there.
      const seen = k * ROUND < 1 || [-0.28, 0.28].every((w) => ground.ray(eye, { x: h.x + Math.cos(a) * w, y: h.y + 1.1, z: h.z - Math.sin(a) * w }) >= 1);
      return seen ? k * ROUND : 1;
    };
    const plain = foe ? room(0, this.pitch) : ROUND; this.stay -= dt; this.tight = !foe ? 0 : plain < 2.1 ? 0.6 : plain > 2.8 ? this.tight - dt : this.tight;
    if (this.tight > 0) {
      const was = this.wayO || this.wayP; let best = -9, o = 0, p = 0;
      for (const u of [0, 25, -25, 45, -45, 65, -65, 80, -80, 100, -100]) for (const v of [4, 18, 34, 50, 87]) {
        // Much room is good, a long way round and a steep look are not, and the way once taken is kept. In a corner only the way straight up is free, under a low roof only a low one.
        const same = was && u === this.wayO && v === this.wayP, side = was && Math.sign(u) === Math.sign(this.wayO); if (this.stay > 0 && was && !side) continue;
        const k = Math.min(room(u, v), 3.2) - Math.abs(u) / 70 - (v > 60 ? 1.5 : v < 9 ? 0.3 : v / 90) + (same ? 0.35 : 0) + (side ? 0.4 : 0); if (k > best) { best = k; o = u; p = v; }
      }
      if (!was || Math.sign(o) !== Math.sign(this.wayO)) this.stay = 1.2; if (best > -9) { this.wayO = o; this.wayP = p; }
    } else this.wayO = this.wayP = 0;
    this.bend = soft(this.bend, this.wayO, this.tight > 0 ? 4.5 : 3, dt); this.steep = soft(this.steep, this.wayP ? this.wayP - this.pitch : 0, this.tight > 0 ? 4.5 : 3, dt);
  }
  /** `air`: how high something large floats before him that he has not locked on: the eye steps back and looks up a little by itself. `high`: how far up a jump has carried the foe; the eye looks up with it. */
  update(dt: number, h: Body, ground: Ground, foe: Body | null, look: { x: number; y: number }, touch: boolean, high = 0, air = 0): void {
    if (look.x || look.y) this.idle = 0; else this.idle += dt;
    // The point it hangs on follows at once sideways and softly in height, so that steps and ledges stay calm.
    const up = h.y + HEAD * (h.way === 'still' ? 0.8 : 1);
    this.x = soft(this.x, h.x, 14, dt); this.z = soft(this.z, h.z, 14, dt); this.y = soft(this.y, up, Math.max(Math.abs(up - this.y) > 2 ? 16 : 8, h.way === 'fall' ? h.vy * 1.6 : 0, this.ride > 0 ? 40 : 0), dt); // Down a deep fall it stays with him.
    this.locked = soft(this.locked, foe ? 1 : 0, foe ? 5 : 3, dt);
    if (h.way !== 'lift') this.open = null; else { this.open ??= this.openest(h, ground); if (!foe && this.idle > 1) this.yaw += turn(this.yaw, this.open) * (1 - Math.exp(-2.2 * dt)); }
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
    this.round(dt, h, ground, foe); const turned = Math.min(1, Math.abs(this.bend) / 30 + Math.abs(this.steep) / 45), b = a + this.bend / DEG, skin = SKIN - 0.08 * turned;
    const p = Math.min(HIGHEST + 21 * turned, this.pitch + this.over * (1 - turned) - this.rise * 13 + this.steep) / DEG, cx = Math.cos(b) * this.side, cz = -Math.sin(b) * this.side;
    const head = { x: this.x, y: this.y, z: this.z };
    // A step to the right, so that the hero does not cover what lies ahead; not into a wall beside him.
    const k = ground.ray(head, { x: head.x + Math.cos(b) * 1.8, y: head.y, z: head.z - Math.sin(b) * 1.8 }, skin), step = (0.35 + 0.95 * this.locked) * (1 - turned) * Math.min(1, Math.max(0, k * 1.8 - 0.4));
    // In a corner the step itself can put a wall behind the eye that is not behind him: then it is made shorter, or not at all.
    const free = (side: number): number => { const x = head.x + Math.cos(b) * side, z = head.z - Math.sin(b) * side; return ground.ray({ x, y: head.y, z }, { x: x - Math.sin(b) * Math.cos(p) * this.far, y: head.y + Math.sin(p) * this.far, z: z - Math.cos(b) * Math.cos(p) * this.far }, skin) * this.far; };
    let fit = step, most = free(step); if (most < 2.1) for (const q of [step / 2, 0]) { const m = free(q); if (m > most + 0.5) { fit = q; most = m; } }
    this.side = soft(this.side, fit, fit < step ? 9 : 5, dt);
    const from = { x: head.x + cx, y: head.y, z: head.z + cz };
    const to = { x: from.x - Math.sin(b) * Math.cos(p) * this.far, y: from.y + Math.sin(p) * this.far, z: from.z - Math.cos(b) * Math.cos(p) * this.far };
    const clear = ground.ray(from, to, skin) * this.far;
    // On a lift the galleries go by above and below: it draws in before the next one comes and stays there until that is past, softly both ways.
    this.ride = h.way === 'lift' ? 0.6 : this.ride - dt; if (this.ride > 0) {
      // The boards at which it stops he goes right through, and their railing is all round him: they do not count, and so it is measured level.
      const at = (d: number): number => { const m = ground.ray({ ...from, y: from.y + d }, { ...to, y: from.y + d }, skin) * this.far; return m < 0.95 ? this.far : m; }, now = at(0);
      let next = now; for (let d = 1; d <= 8; d++) next = Math.min(next, at(d), at(-d)); this.room = soft(this.room, next, 3, dt); if (this.room > now) this.room = now;
    } else {
      // In at once, out slowly: a pillar that passes must not pump the picture.
      this.room = clear < this.room ? Math.max(clear, soft(this.room, clear, 30, dt)) : soft(this.room, clear, 3.2, dt); if (this.room > clear) this.room = clear;
    }
    this.drawn = soft(this.drawn, this.near * Math.max(0, Math.min(1, this.room - 2.4)), this.near ? 4 : 2, dt);
    const q = this.room * (1 - this.drawn) / this.far, eye = { x: from.x + (to.x - from.x) * q, y: from.y + (to.y - from.y) * q, z: from.z + (to.z - from.z) * q };
    // Pressed against a wall it looks over the hero's shoulder from a little higher, as far as the ceiling allows.
    const lift = Math.max(0, 1.5 - this.room) * 0.45; if (lift > 0) eye.y += lift * ground.ray(eye, { x: eye.x, y: eye.y + lift, z: eye.z }, 0.15);
    const l = this.locked;
    const at = { x: from.x + this.mx * l + Math.sin(b) * Math.cos(p) * 2, y: from.y + this.my * l - Math.sin(p) * 2, z: from.z + this.mz * l + Math.cos(b) * Math.cos(p) * 2 };
    // From the side it looks between the two, from his feet to the top of the foe, and as wide as that takes; and it turns no faster than one can follow.
    type V = [number, number, number]; const v = (x: number, y: number, z: number): V => { const n = Math.hypot(x, y, z) || 1; return [x / n, y / n, z / n]; }, n = v(at.x - eye.x, at.y - eye.y, at.z - eye.z); let fov = FOV;
    if (foe) this.top = { x: foe.x, y: foe.y + Math.min(3, high) + foe.tall, z: foe.z };
    if (turned > 0.001) {
      const i = v(h.x - eye.x, h.y + 0.3 - eye.y, h.z - eye.z), j = v(this.top.x - eye.x, this.top.y - eye.y, this.top.z - eye.z), k = v(i[0] + j[0], i[1] + j[1], i[2] + j[2]);
      for (const c of [0, 1, 2]) n[c] += (k[c] - n[c]) * turned;
      fov += (Math.max(66, Math.min(78, Math.acos(Math.max(-1, Math.min(1, i[0] * j[0] + i[1] * j[1] + i[2] * j[2]))) * DEG + 8)) - FOV) * turned;
    }
    const off = Math.acos(Math.max(-1, Math.min(1, (n[0] * this.dir[0] + n[1] * this.dir[1] + n[2] * this.dir[2]) / Math.hypot(...n) / Math.hypot(...this.dir)))) * DEG, share = this.slow = Math.max(turned, this.slow - 1.5 * dt);
    const part = share > 0.001 ? Math.min(1 - Math.exp(-(9 + 200 * (1 - share) ** 4) * dt), (180 + 3000 * (1 - share) ** 8) * dt / Math.max(off, 0.01)) : 1; for (const c of [0, 1, 2]) this.dir[c] += (n[c] - this.dir[c]) * part; this.wide = soft(this.wide, fov, 6, dt);
    at.x = eye.x + this.dir[0] * 4; at.y = eye.y + this.dir[1] * 4; at.z = eye.z + this.dir[2] * 4;
    this.look = { eye, at, fov: this.wide };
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
