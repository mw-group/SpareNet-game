// The eye behind the hero. It never stands in a wall and never looks through one, it moves softly, and nothing ever shakes it.
// Locked on a foe it keeps both in the picture: the hero below the middle, the foe above it, and it steps back for a large one.

import type { Body, Ground, Spot } from './types';
import { DEG } from './types';

/** From now towards `to`, the same at any frame rate. */
export const soft = (now: number, to: number, rate: number, dt: number): number => now + (to - now) * (1 - Math.exp(-rate * dt));
/** The same with a gentle start: `v` is how fast it goes already, in units a second, never faster than `top`. */
const ease = (now: number, v: number, to: number, rate: number, top: number, dt: number): [number, number] => { const k = Math.exp(-rate * dt), d = now - to, w = (v + rate * d) * dt, next = to + (d + w) * k, u = Math.max(-top, Math.min(top, (v - rate * w) * k)); return [Math.abs(next - now) > top * dt ? now + Math.sign(next - now) * top * dt : next, u]; };
/** The way round from one angle to another, -180 to 180. */
export const turn = (from: number, to: number): number => ((((to - from) % 360) + 540) % 360) - 180;

const FAR = 4.3, HEAD = 1.55, SKIN = 0.28, FOV = 58;
const LOWEST = -42, HIGHEST = 66, ROUND = 3.6;
/** Metres it wants to keep from his head, the steepest look down for that, and seconds it looks ahead. */
const WANT = 2.5, TOP = 84, FLAT = 3, AHEAD = 0.36, FAST = 15;
/** Seconds he has to stand before the eye comes to rest, and as many until it has. */
const CALM = 0.35, LONGEST = 1.6;
/** What it lets go by before it stirs because of a wall, in metres of room: he is seen well enough all the same. */
const SPARE = 0.5;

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

  /** At once behind the hero; `aside`: so many degrees round, where something stands at his back (the lamp he comes to himself at). */
  behind(h: Body, aside = 0): void { this.yaw = this.wasYaw = h.face + aside; this.pitch = 12; this.x = h.x; this.y = h.y + HEAD; this.z = h.z; this.room = this.far = FAR; this.locked = 0; this.mx = this.my = this.mz = 0; this.vx = this.vz = this.rest = this.widen = this.goal = this.sideways = this.seek = this.climb = this.climbV = this.roomV = this.lean = this.aside = this.hold = this.turning = this.bend = this.steep = this.wayO = this.wayP = this.tight = this.slow = this.near = this.drawn = this.pressed = 0; this.kept = 1; this.hx = NaN; }

  /** He has been moved from one place to another that looks just the same, `turn` degrees round. All it remembers goes along in the same frame, so that nothing is seen of it. */
  pass(from: Spot, to: Spot, turn: number): void {
    const c = Math.cos(turn / DEG), s = Math.sin(turn / DEG), go = (x: number, z: number): [number, number] => [x * c + z * s, z * c - x * s];
    const move = (q: Spot): Spot => { const [x, z] = go(q.x - from.x, q.z - from.z); return { x: to.x + x, y: q.y + to.y - from.y, z: to.z + z }; };
    const own = move({ x: this.x, y: this.y, z: this.z }); this.x = own.x; this.y = own.y; this.z = own.z; this.top = move(this.top);
    this.look = { eye: move(this.look.eye), at: move(this.look.at), fov: this.look.fov };
    this.yaw += turn; this.wasYaw += turn; if (this.open !== null) this.open += turn;
    [this.mx, this.mz] = go(this.mx, this.mz); const [x, z] = go(this.dir[0], this.dir[2]); this.dir = [x, this.dir[1], z];
  }

  /** Seconds that he still counts as on a lift: the point the eye hangs on comes after him. */
  private ride = 0;
  /** On a lift: the direction in which the most room stays all the way up and down, so that it need not come close at every gallery. It goes there by itself unless a hand turns it. */
  private open: number | null = null;
  private openest(h: Body, ground: Ground): number {
    let best = -9, way = this.yaw; const y = h.y + HEAD, p = this.pitch / DEG;
    for (let o = 0; o < 360; o += 15) {
      const a = (this.yaw + o) / DEG, off = Math.min(o, 360 - o); let least = FAR, sum = 0, n = 0;
      for (let d = -24; d <= 24; d += 1.5) { const m = ground.ray({ x: h.x, y: y + d, z: h.z }, { x: h.x - Math.sin(a) * Math.cos(p) * FAR, y: y + d + Math.sin(p) * FAR, z: h.z - Math.cos(a) * Math.cos(p) * FAR }, SKIN, true) * FAR; if (m < 0.95) continue; least = Math.min(least, m); sum += m; n++; }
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
      const a = (this.yaw + o) / DEG, q = p / DEG, c = Math.cos(q) * ROUND, k = ground.ray(head, { x: head.x - Math.sin(a) * c, y: head.y + Math.sin(q) * ROUND, z: head.z - Math.cos(a) * c }, SKIN - 0.08 * Math.min(1, Math.abs(o) / 30 + Math.abs(p - this.pitch) / 45), true), eye = { x: head.x - Math.sin(a) * c * k, y: head.y + Math.sin(q) * ROUND * k, z: head.z - Math.cos(a) * c * k };
      // From a doorway behind him the post would hide him: both his shoulders must be seen from there.
      const seen = k * ROUND < 1 || [-0.28, 0.28].every((w) => ground.ray(eye, { x: h.x + Math.cos(a) * w, y: h.y + 1.1, z: h.z - Math.sin(a) * w }, 0, true) >= 1);
      return seen ? k * ROUND : 1;
    };
    const plain = foe ? room(0, this.pitch) : ROUND; this.stay -= dt; this.tight = !foe ? 0 : plain < 2.1 || (this.pressed > 0.5 && !this.tight && this.stay < 0) ? 0.6 : plain > 2.8 ? this.tight - dt : this.tight;
    // A vast one bends over him: from straight above there would be nothing to see but its back, and so that way comes last.
    const vast = !!foe && foe.r > 0.9;
    if (this.tight > 0) {
      const was = this.wayO || this.wayP, stay = this.stay > 0 && was && (!vast || !!this.wayO) && room(this.wayO, this.wayP) > 1.2; let best = -9, o = 0, p = 0;
      for (const u of [0, 25, -25, 45, -45, 65, -65, 80, -80, 100, -100]) for (const v of [4, 18, 34, 50, 87]) {
        // Much room is good, a long way round and a steep look are not, and the way once taken is kept. In a corner only the way straight up is free, under a low roof only a low one.
        const same = was && u === this.wayO && v === this.wayP, side = was && (!vast || !!u) && Math.sign(u) === Math.sign(this.wayO); if (stay && !side) continue;
        const k = Math.min(room(u, v), 3.2) - Math.abs(u) / 70 - (v > 60 ? (vast ? 2.3 : 1.5) : v < 9 ? 0.3 : v / 90) + (same ? 0.35 : 0) + (side ? 0.4 : 0); if (k > best) { best = k; o = u; p = v; }
      }
      if (!was || Math.sign(o) !== Math.sign(this.wayO)) this.stay = 1.2; if (best > -9) { this.wayO = o; this.wayP = p; }
    } else this.wayO = this.wayP = 0;
    const rate = this.tight > 0 ? 4.5 + 4 * this.pressed : 3; this.bend = soft(this.bend, this.wayO, rate, dt); this.steep = soft(this.steep, this.wayP ? this.wayP - this.pitch : 0, rate, dt);
  }
  /** Nobody locked on: how far the eye has gone up, and to the side, because there is no room behind him. `yaw` and `pitch` stay as his hand left them. */
  private climb = 0; private goal = 0; private aside = 0; private lean = 0; private sideways = 0; private flat = false; private seek = 0; private climbV = 0; private roomV = 0; private shrug = 0; private hold = 0; private turning = 0; private wasYaw = 0; private pressed = 0; private kept = 1;
  /** How far before his head the point may lie that a steep eye hangs over. */
  private space(ground: Ground): number { const a = this.yaw / DEG; return Math.max(0, ground.ray({ x: this.x, y: this.y, z: this.z }, { x: this.x + Math.sin(a), y: this.y, z: this.z + Math.cos(a) }, 0.3, true) - 0.05) * 0.45; }
  /** With a wall behind him it goes up and looks down on him, as far as that takes; only where a roof forbids it a little to the side. It looks a few steps ahead and to both sides, so that it has begun before the wall is there. */
  private give(dt: number, h: Body, ground: Ground, base: number, turned: number): void {
    const lead = Math.max(-75, Math.min(75, this.turning * 0.42)), way = this.yaw / DEG, [fx, fz] = [Math.sin(way), Math.cos(way)], free = this.space(ground);
    // Measured from where the eye will hang: beside his head, and the steeper the more before it.
    const ray = (soon: number, o: number, p: number): number => {
      const a = (this.yaw + o) / DEG, q = p / DEG, c = Math.cos(q) * WANT, up = Math.max(0, Math.min(1, (p - base) / 45)), on = up * free, x = this.x + fx * on + Math.cos(a) * this.side + this.lx * soon, z = this.z + fz * on - Math.sin(a) * this.side + this.lz * soon;
      const m = ground.ray({ x, y: this.y, z }, { x: x - Math.sin(a) * c, y: this.y + Math.sin(q) * WANT, z: z - Math.cos(a) * c }, SKIN - 0.12 * up, true), eye = { x: x - Math.sin(a) * c * m, y: this.y + Math.sin(q) * WANT * m, z: z - Math.cos(a) * c * m };
      // Over the edge of a low wall there is room, but no more than his head to be seen.
      return m * WANT > 1.2 && ground.ray(eye, { x: this.x + this.lx * soon, y: h.y + 1, z: this.z + this.lz * soon }, 0, true) < 1 ? 1.2 : m * WANT;
    };
    const room = (o: number, p: number): number => Math.min(ray(0, o, p), ray(AHEAD, o, p), ray(AHEAD * 2, o, p) + 0.4, ray(0, o + 14, p) + 0.5, ray(0, o - 14, p) + 0.5, ...(Math.abs(lead) > 4 ? [ray(0, o + lead, p) + 0.3, ray(0, o + lead / 2, p) + 0.1] : [])), want = Math.max(1.75, WANT - 0.05 + Math.min(0, base) * 0.025);
    /** The least slant with room enough, or the one with the most. */
    const least = (o: number): [number, number] => { let was = 0, most = -1, at = base; for (let p = base; ; p = Math.min(TOP, p + 6)) { const m = room(o, p); if (m >= want) return [p === base ? p : p - 6 * (m - want) / Math.max(0.01, m - was), m]; if (m > most + 0.1) { most = m; at = p; } was = m; if (p >= TOP) return [at, most]; } };
    let [to, most] = least(0), o = 0;
    // Under a low roof up is no way either, and level there is more room than aslant. The way round is looked for now and then and kept meanwhile.
    if (most >= 1.5) { this.sideways = 0; this.flat = false; } else {
      if ((this.seek -= dt) <= 0) { this.seek = 0.15; let best = most + 0.25; this.sideways = 0; this.flat = false; for (const u of [0, 15, -15, 30, -30, 45, -45, 65, -65, 85, -85, 110, -110]) { for (const flat of [false, true]) { if (flat && base < 5) continue; const m = (flat ? room(u, FLAT) : least(u)[1]) - Math.abs(u) / 130 + (Math.sign(u) === Math.sign(Math.round(this.aside / 9)) ? 0.3 : 0); if (m > best) { best = m; this.sideways = u; this.flat = flat; } } } }
      o = this.sideways; if (this.flat) to = FLAT; else if (o) to = least(o)[0];
    }
    const low = this.flat && most < 1.5, need = low ? to - base : Math.max(0, to - base), up = !low && !o && need > this.goal && need < this.goal + 25 && room(0, base + this.goal) > want - SPARE ? this.goal : !low && need < this.goal && need > this.goal - 10 ? this.goal : need; this.hold = up > this.climb - 1 || o ? 0.35 : this.hold - dt; const go = (now: number, aim: number, rate: number, top: number): number => now + Math.max(-top * dt, Math.min(top * dt, (aim - now) * (1 - Math.exp(-rate * dt))));
    const rises = up > this.climb, goal = rises || low || (this.hold <= 0 && !this.stood) ? up : this.stood ? this.climb : Math.max(this.climb, Math.min(this.goal, HIGHEST)); this.goal = goal; [this.climb, this.climbV] = ease(this.climb, this.climbV, goal, rises || low ? 9 : 3, rises || low ? 140 : 50, dt);
    this.aside = go(this.aside, o, o ? 5 : 3, 100); this.left = Math.max(this.left, Math.abs(goal - this.climb) / 20, Math.abs(o - this.aside) / 20);
  }
  /** How fast he really gets on, from where he was a moment ago. `vx` and `vz` of the body are what he wants: against a wall they stay as they are, and he does not. */
  private vx = 0; private vz = 0; private hx = NaN; private hy = 0; private hz = 0; private rest = 0; private widen = 0; private stood = 0;
  /** How much of what it has begun is still to do. */
  private left = 0;
  private lx = 0; private lz = 0;
  private goes(dt: number, h: Body, ground: Ground): number {
    const dx = h.x - this.hx, dy = h.y - this.hy, dz = h.z - this.hz, d = Math.hypot(dx, dy, dz); this.hx = h.x; this.hy = h.y; this.hz = h.z; if (dt <= 0) return 0;
    // Set down somewhere else, or carried: that is no walking.
    const none = !(d < 1.2) || h.way === 'lift', v = none ? 0 : d / dt;
    if (v < 0.05) this.vx = this.vz = 0; else { this.vx = soft(this.vx, dx / dt, 14, dt); this.vz = soft(this.vz, dz / dt, 14, dt); }
    // It looks ahead only as far as he can get: what lies in or behind the wall before him is no reason to stir.
    const len = Math.hypot(this.vx, this.vz) * AHEAD * 2, gets = (up: number): number => ground.ray({ x: h.x, y: h.y + up, z: h.z }, { x: h.x + this.vx * AHEAD * 2, y: h.y + up, z: h.z + this.vz * AHEAD * 2 }, SKIN + 0.07, true);
    const share = len < 0.05 ? 1 : Math.max(0, Math.min(gets(HEAD), gets(1)) * len - 0.05) / len;
    // Backing towards the eye it is the other way about: the wall behind him is what it has to rise from in good time.
    const back = len < 0.05 ? 0 : Math.max(0, Math.min(1, -2 * (this.vx * Math.sin(this.yaw / DEG) + this.vz * Math.cos(this.yaw / DEG)) * AHEAD * 2 / len - 0.6)), much = share + (1 - share) * back;
    this.lx = this.vx * much; this.lz = this.vz * much;
    return none && h.way !== 'lift' ? 9 : v;
  }
  /** `air`: how high something large floats before him that he has not locked on: the eye steps back and looks up a little by itself. `high`: how far up a jump has carried the foe; the eye looks up with it. */
  update(dt: number, h: Body, ground: Ground, foe: Body | null, look: { x: number; y: number }, touch: boolean, high = 0, air = 0): void {
    if (look.x || look.y) this.idle = 0; else this.idle += dt;
    // He stands and no hand turns it: it finishes what it has begun, softly, and then it does not stir until he does.
    const went = this.goes(dt, h, ground), quiet = !foe && !look.x && !look.y && went < 0.05 && h.way !== 'lift' && h.way !== 'climb' && h.way !== 'fall' && this.ride <= 0 && this.locked < 0.02 && !this.near && this.drawn < 0.01 && Math.abs(Math.min(1, air) - this.rise) < 0.02;
    this.stood = quiet ? this.stood + dt : 0; this.rest = quiet && (this.left < 0.12 || this.stood > LONGEST) ? this.rest + dt : 0; this.left = 0;
    if (this.rest > CALM) {
      const e = this.look.eye, left = 1 - (this.rest - CALM) / CALM; if (left > 0) dt *= left;
      else if (ground.ray({ x: h.x, y: h.y + 1.3, z: h.z }, e, 0, true) >= 0.97) return; else this.rest = this.stood = 0;
    }
    this.turning = soft(this.turning, dt > 0 ? Math.max(-400, Math.min(400, turn(this.wasYaw, this.yaw) / dt + look.x / dt)) : 0, 16, dt); this.wasYaw = this.yaw + look.x;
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
      this.yaw += look.x;
      // On a ladder it comes round behind him: there the wall he climbs is never between them.
      if (h.way === 'climb' && this.idle > 0.8) this.yaw += turn(this.yaw, h.face) * (1 - Math.exp(-2.2 * dt)); this.pitch = Math.max(LOWEST, Math.min(HIGHEST, this.pitch - look.y));
      // By touch the thumb that turns it is needed elsewhere: there it comes slowly round behind one who walks away; never when he walks towards it, nor when he only slides along a wall. With mouse or pad it is his alone.
      const pace = Math.hypot(this.vx, this.vz);
      if (touch && this.idle > 0.8 && pace > 1.2 && pace > Math.hypot(h.vx, h.vz) * 0.85 && h.way === 'ground') {
        const d = turn(this.yaw, Math.atan2(this.vx, this.vz) * DEG), a = Math.abs(d);
        if (a < 140) this.yaw += d * Math.min(1, dt * 1.1 * Math.min(1, a / 30));
        if (this.idle > 4) this.pitch = soft(this.pitch, 12, 0.35, dt);
      }
    }
    this.mx = soft(this.mx, mx, 4, dt); this.my = soft(this.my, my, 4, dt); this.mz = soft(this.mz, mz, 4, dt); this.far = soft(this.far, far, 2.5, dt);
    // In front of a drop or under a low roof the eye would sink into the floor or the ceiling; the ray takes care of both.
    const a = this.yaw / DEG, low = this.pitch / DEG, back = this.far * Math.cos(low);
    // A low wall between the eye and his legs: look over it from higher up. Judged by where the eye would stand without that, so it does not swing.
    const legs = this.pitch > -4 && this.room > this.far * 0.9 && ground.ray({ x: this.x, y: h.y + 0.45, z: this.z }, { x: this.x - Math.sin(a) * back, y: this.y + Math.sin(low) * this.far, z: this.z - Math.cos(a) * back }, 0, true) < 0.98;
    this.over = soft(this.over, legs ? 17 : 0, legs ? 3 : 1.5, dt);
    this.round(dt, h, ground, foe); const turned = Math.min(1, Math.abs(this.bend) / 30 + Math.abs(this.steep) / 45), base = Math.min(HIGHEST + 21 * turned, this.pitch + this.over * (1 - turned) - this.rise * 13 + this.steep);
    if (foe || this.ride > 0) { this.climbV = 0; this.climb = soft(this.climb, 0, 3, dt); this.aside = soft(this.aside, 0, 3, dt); } else this.give(dt, h, ground, base, turned);
    const b = a + (this.bend + this.aside) / DEG, raised = Math.max(0, Math.min(1, this.climb / 45)), skin = SKIN - Math.max(0.08 * turned, 0.12 * raised); this.lean = soft(this.lean, raised * this.space(ground), 10, dt);
    const p = Math.min(Math.max(base, TOP), base + this.climb) / DEG, cx = Math.cos(b) * this.side, cz = -Math.sin(b) * this.side;
    const head = { x: this.x + Math.sin(a) * this.lean, y: this.y, z: this.z + Math.cos(a) * this.lean };
    // A step to the right, so that the hero does not cover what lies ahead; not into a wall beside him.
    const k = ground.ray(head, { x: head.x + Math.cos(b) * 1.8, y: head.y, z: head.z - Math.sin(b) * 1.8 }, skin, true), step = (0.35 + 0.95 * this.locked) * (1 - turned) * Math.min(1, Math.max(0, k * 1.8 - 0.4));
    // In a corner the step itself can put a wall behind the eye that is not behind him: then it is made shorter, or not at all.
    const free = (side: number): number => { const x = head.x + Math.cos(b) * side, z = head.z - Math.sin(b) * side; return ground.ray({ x, y: head.y, z }, { x: x - Math.sin(b) * Math.cos(p) * this.far, y: head.y + Math.sin(p) * this.far, z: z - Math.cos(b) * Math.cos(p) * this.far }, skin, true) * this.far; };
    let fit = step, most = free(step); if (most < 2.1) for (const q of [step / 2, 0]) { const m = free(q); if (m > most + 0.5) { fit = q; most = m; } }
    this.side = soft(this.side, fit, fit < step ? 9 : 5, dt);
    const from = { x: head.x + cx, y: head.y, z: head.z + cz };
    const to = { x: from.x - Math.sin(b) * Math.cos(p) * this.far, y: from.y + Math.sin(p) * this.far, z: from.z - Math.cos(b) * Math.cos(p) * this.far };
    const clear = ground.ray(from, to, skin, true) * this.far;
    // On a lift the galleries go by above and below: it draws in before the next one comes and stays there until that is past, softly both ways.
    this.ride = h.way === 'lift' ? 0.6 : this.ride - dt; if (this.ride > 0) {
      // The boards at which it stops he goes right through, and their railing is all round him: they do not count, and so it is measured level.
      const at = (d: number): number => { const m = ground.ray({ ...from, y: from.y + d }, { ...to, y: from.y + d }, skin, true) * this.far; return m < 0.95 ? this.far : m; }, now = at(0);
      let next = now; for (let d = 1; d <= 8; d++) next = Math.min(next, at(d), at(-d)); this.room = soft(this.room, next, 3, dt); if (this.room > now) this.room = now;
    } else {
      // It feels to both sides and ahead, and draws in before the wall is there; out again slowly. What comes all the same brings it in fast, but never in one leap.
      const feel = (o: number, x = 0, z = 0): number => { const q = b + o / DEG; return ground.ray({ x: from.x + x, y: from.y, z: from.z + z }, { x: from.x + x - Math.sin(q) * Math.cos(p) * this.far, y: to.y, z: from.z + z - Math.cos(q) * Math.cos(p) * this.far }, skin, true) * this.far; };
      // Where it has gone round to the side it lies close along a wall, and what is beside it says nothing.
      const wide = 8 * Math.max(turned, Math.min(1, Math.abs(this.aside) / 30)), near = Math.min(clear, feel(9) + 0.5 + wide, feel(-9) + 0.5 + wide, feel(20) + 1.3 + wide, feel(-20) + 1.3 + wide, feel(0, this.lx * AHEAD, this.lz * AHEAD) + 0.2, feel(0, this.lx * AHEAD * 2, this.lz * AHEAD * 2) + 0.9);
      let wants = Math.max(near, Math.min(clear, 2.4 * this.locked));
      // Out again only when there is much more room, and has been for a while.
      if (!foe) { this.widen = (!this.stood || this.room < 2) && wants > this.room + (this.widen > 0.3 ? 0.02 : 0.35) ? this.widen + (this.room < 2 ? 1 : dt) : 0; if (wants > this.room && this.widen < 0.3) wants = this.room; this.left = Math.max(this.left, Math.abs(wants - this.room)); }
      [this.room, this.roomV] = ease(this.room, this.roomV, wants, wants < this.room ? 11 : 3.5, 12, dt); if (this.room > clear) this.room = Math.max(clear, this.room - FAST * dt); this.room = Math.max(0, this.room);
    }
    this.drawn = soft(this.drawn, this.near * Math.max(0, Math.min(1, this.room - 2.4)), this.near ? 4 : 2, dt);
    const q = this.room * (1 - this.drawn) / this.far, eye = { x: from.x + (to.x - from.x) * q, y: from.y + (to.y - from.y) * q, z: from.z + (to.z - from.z) * q };
    // Pressed against a wall it looks over the hero's shoulder from a little higher, as far as the ceiling allows.
    const shy = Math.max(0, 1.5 - this.room) * 0.45 * (1 - raised); this.shrug = soft(this.shrug, shy && shy * ground.ray(eye, { x: eye.x, y: eye.y + shy, z: eye.z }, 0.15, true), 8, dt); eye.y += this.shrug;
    // The point it hangs on may itself be close to a wall, and a wall one already touches stops no ray. So once more from his own head: what lies behind a wall from there is no place for an eye.
    const own = { x: h.x, y: this.y, z: h.z }, whole = this.ride > 0 || this.locked < 0.1 ? 1 : ground.ray(own, eye, 0.1, true), least = this.kept - 20 * dt / Math.max(0.5, this.room); this.kept = Math.max(least, Math.min(whole, soft(this.kept, 1, 6, dt))); eye.x = own.x + (eye.x - own.x) * this.kept; eye.y = own.y + (eye.y - own.y) * this.kept; eye.z = own.z + (eye.z - own.z) * this.kept;
    const l = this.locked;
    const at = { x: from.x + this.mx * l + Math.sin(b) * Math.cos(p) * 2, y: from.y + this.my * l - Math.sin(p) * 2, z: from.z + this.mz * l + Math.cos(b) * Math.cos(p) * 2 };
    // From the side it looks between the two, from his feet to the top of the foe, and as wide as that takes; and it turns no faster than one can follow.
    type V = [number, number, number]; const v = (x: number, y: number, z: number): V => { const n = Math.hypot(x, y, z) || 1; return [x / n, y / n, z / n]; }, n = v(at.x - eye.x, at.y - eye.y, at.z - eye.z); let fov = FOV;
    if (foe) this.top = { x: foe.x, y: foe.y + Math.min(3, high) + foe.tall, z: foe.z };
    // Close to him because of a wall it does the same, or he would be below the picture.
    this.pressed = soft(this.pressed, foe ? Math.max(0, Math.min(1, (2 - Math.hypot(eye.x - h.x, eye.y - h.y - HEAD, eye.z - h.z)) / 0.8)) : 0, foe ? 10 : 3, dt); const both = Math.max(turned, this.pressed);
    if (both > 0.001) {
      const i = v(h.x - eye.x, h.y + 0.3 + this.pressed - eye.y, h.z - eye.z), j = v(this.top.x - eye.x, this.top.y - eye.y, this.top.z - eye.z), apart = Math.acos(Math.max(-1, Math.min(1, i[0] * j[0] + i[1] * j[1] + i[2] * j[2]))) * DEG;
      // Too far apart for one picture: he stays in it, and of the foe the lower part. A large one has its name and life at the bottom of the picture: he stays above that.
      const w = Math.min(0.5, (foe && foe.r > 0.9 ? 26 : 35) / Math.max(1, apart)), sin = Math.max(0.01, Math.sin(apart / DEG)), p1 = apart > 2 ? Math.sin((1 - w) * apart / DEG) / sin : 1, p2 = apart > 2 ? Math.sin(w * apart / DEG) / sin : 1, k = v(i[0] * p1 + j[0] * p2, i[1] * p1 + j[1] * p2, i[2] * p1 + j[2] * p2);
      for (const c of [0, 1, 2]) n[c] += (k[c] - n[c]) * both;
      fov += (Math.max(66, Math.min(78, apart + 8)) - FOV) * both;
    }
    const off = Math.acos(Math.max(-1, Math.min(1, (n[0] * this.dir[0] + n[1] * this.dir[1] + n[2] * this.dir[2]) / Math.hypot(...n) / Math.hypot(...this.dir)))) * DEG, share = this.slow = Math.max(both, this.slow - 1.5 * dt);
    const part = share > 0.001 ? Math.min(1 - Math.exp(-(9 + 200 * (1 - share) ** 4) * dt), ((foe && foe.r > 0.9 ? 120 : 180) + 3000 * (1 - share) ** 8) * dt / Math.max(off, 0.01)) : 1; for (const c of [0, 1, 2]) this.dir[c] += (n[c] - this.dir[c]) * part; this.wide = soft(this.wide, fov, 6, dt);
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
