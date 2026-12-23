// Bluebreak, the bullets: plain arrays with fixed places, so that thousands of them cost little and nothing is thrown away.
// Nothing here knows the screen. Angles are in radians, 0 to the right, up is positive.

/** Pictures on the sheet, four colours each: rose, amber, violet, red. The number is the row times four plus the colour. */
export const BEAD = 0, RING = 4, SEED = 8, DROP = 12, OWN = 16;
/** Half the width that hurts, for a bullet of size 1. Much less than what is seen. */
const HURTS = [7, 9, 5, 6, 12];
/** Size on screen of a whole cell of the sheet for a bullet of size 1. */
export const SHOWN = [36, 44, 40, 40, 44];

export interface Extra {
  /** Pixels per second gained every second, until `to`. */
  push?: number; to?: number;
  /** Turning in radians per second, for `turns` seconds (for ever without it). */
  turn?: number; turns?: number;
  size?: number;
}

export class Bullets {
  readonly max: number;
  readonly x: Float32Array; readonly y: Float32Array; readonly vx: Float32Array; readonly vy: Float32Array;
  readonly angle: Float32Array; readonly speed: Float32Array; readonly push: Float32Array; readonly to: Float32Array; readonly turn: Float32Array; readonly turns: Float32Array;
  readonly age: Float32Array; readonly size: Float32Array; readonly look: Uint8Array; readonly on: Uint8Array;
  /** Set once somebody was grazed by it. */
  readonly near: Uint8Array;
  /** Counts the bullets a place has held, so that the picture knows when it shows a new one. */
  readonly made: Uint16Array;
  /** Every place in use lies below this. */
  top = 0;
  count = 0;
  private free: number[] = [];

  constructor(max: number) {
    this.max = max;
    const f = (): Float32Array => new Float32Array(max);
    this.x = f(); this.y = f(); this.vx = f(); this.vy = f(); this.angle = f(); this.speed = f(); this.push = f(); this.to = f(); this.turn = f(); this.turns = f(); this.age = f(); this.size = f();
    this.look = new Uint8Array(max); this.on = new Uint8Array(max); this.near = new Uint8Array(max); this.made = new Uint16Array(max);
  }

  /** A new bullet; when every place is taken it is left out. */
  add(look: number, x: number, y: number, angle: number, speed: number, more?: Extra): number {
    const i = this.free.length ? this.free.pop()! : this.top < this.max ? this.top++ : -1;
    if (i < 0) return i;
    this.x[i] = x; this.y[i] = y; this.angle[i] = angle; this.speed[i] = speed;
    this.vx[i] = Math.cos(angle) * speed; this.vy[i] = Math.sin(angle) * speed;
    this.push[i] = more?.push ?? 0; this.to[i] = more?.to ?? speed; this.turn[i] = more?.turn ?? 0; this.turns[i] = more?.turns ?? 1e9;
    this.size[i] = more?.size ?? 1; this.age[i] = 0; this.look[i] = look; this.on[i] = 1; this.near[i] = 0; this.made[i]++;
    this.count++;
    return i;
  }

  drop(i: number): void { if (this.on[i]) { this.on[i] = 0; this.count--; this.free.push(i); } }
  clear(): void { for (let i = 0; i < this.top; i++) this.on[i] = 0; this.top = this.count = 0; this.free.length = 0; }

  /** Everything flies on for `dt` seconds; what leaves the field (half its width and height) is gone. */
  step(dt: number, w: number, h: number): void {
    const { x, y, vx, vy, on, push, turn, age } = this;
    for (let i = 0; i < this.top; i++) {
      if (!on[i]) continue;
      age[i] += dt;
      if (push[i] || turn[i]) this.bend(i, dt);
      const px = (x[i] += vx[i] * dt), py = (y[i] += vy[i] * dt);
      if (px < -w || px > w || py < -h || py > h) this.drop(i);
    }
    if (!this.count) { this.top = 0; this.free.length = 0; }
  }
  private bend(i: number, dt: number): void {
    if (this.push[i]) {
      const v = this.speed[i] + this.push[i] * dt;
      if (this.push[i] > 0 ? v >= this.to[i] : v <= this.to[i]) { this.speed[i] = this.to[i]; this.push[i] = 0; } else this.speed[i] = v;
    }
    if (this.turn[i]) { this.angle[i] += this.turn[i] * dt; this.turns[i] -= dt; if (this.turns[i] <= 0) this.turn[i] = 0; }
    this.vx[i] = Math.cos(this.angle[i]) * this.speed[i]; this.vy[i] = Math.sin(this.angle[i]) * this.speed[i];
  }

  /** How far it hurts from its middle. */
  reach(i: number): number { return HURTS[this.look[i] >> 2] * this.size[i]; }

  /** The first bullet that touches a point of radius r, or -1. `graze` hears of every one that comes within `wide` for the first time. */
  touch(px: number, py: number, r: number, wide: number, graze: (i: number) => void): number {
    const { x, y, on } = this;
    let hit = -1;
    for (let i = 0; i < this.top; i++) {
      if (!on[i]) continue;
      const dx = x[i] - px, dy = y[i] - py;
      if (dx > wide || dx < -wide || dy > wide || dy < -wide) continue;
      const d = dx * dx + dy * dy, own = this.reach(i), a = own + r;
      if (d < a * a) { if (hit < 0) hit = i; } else if (!this.near[i] && d < (own + wide) * (own + wide)) { this.near[i] = 1; graze(i); }
    }
    return hit;
  }
}
