// Bramblepost, the eye behind the courier. It never stands in the ground or behind a wall, and it moves softly.

import type { Stage3D } from "../../../engine/api/stage3d";
import { inside, topOf } from "./things";
import type { World } from "./world";
import { soft } from "./scene";

const DEG = 180 / Math.PI;
export class Eye {
  yaw = 25; pitch = 14; private far = 5.6; private x = 0; private y = 0; private z = 0; private idle = 9; private fov = 58; private room = 5.6; private lift = 0; seen = { x: 0, z: 0, pitch: 0, fov: 58 };
  /** Looks at two people who talk. */
  talk: { x: number; y: number; z: number } | null = null;
  private world: World; private stage: Stage3D;
  constructor(world: World, stage: Stage3D) { this.world = world; this.stage = stage; const h = world.hero; this.x = h.x; this.y = h.y + 1.35; this.z = h.z; this.yaw = h.yaw; }

  /** How far one sees from the head towards the eye. */
  private clear(ax: number, ay: number, az: number, bx: number, by: number, bz: number): number {
    const w = this.world, n = 14; let k = Math.min(1, w.ground.ray(ax, ay, az, bx, by, bz, 0.3));
    for (let i = 1; i <= n && i / n < k; i++) {
      const t = i / n, x = ax + (bx - ax) * t, y = ay + (by - ay) * t, z = az + (bz - az) * t;
      for (const s of w.place.solids.near(x, z)) {
        // Thin trunks may stand between, walls may not.
        if (s.gone || (s.round && s.a < 0.75) || y < s.y0 || y > (s.ridge ?? s.y1) + 0.25) continue;
        const [u, v] = inside(s, x, z), m = 0.3;
        if (s.round ? Math.hypot(u, v) < s.a + m : Math.abs(u) < s.a + m && Math.abs(v) < s.b + m && y < topOf(s, v) + 0.25) { k = Math.max(0.12, (i - 1) / n); break; }
      }
    }
    return k;
  }
  update(dt: number, look: { x: number; y: number }, touch: boolean): void {
    const w = this.world, h = w.hero, moving = h.speed > 1.5;
    if (look.x || look.y) { this.idle = 0; this.yaw += look.x; this.pitch = Math.max(-38, Math.min(68, this.pitch - look.y)); } else this.idle += dt;
    // Without a hand on it the eye comes round behind the courier by itself, slowly.
    const wait = touch ? 0.9 : 2.2;
    if (this.idle > wait && moving && h.state !== "climb") {
      const d = ((((h.yaw - this.yaw) % 360) + 540) % 360) - 180, a = Math.abs(d);
      if (a < 150) this.yaw += d * Math.min(1, dt * (h.state === "glide" ? 0.9 : 0.55) * Math.min(1, a / 30));
      this.pitch = soft(this.pitch, h.state === "glide" ? 20 : 13, 0.5, dt);
    }
    const far = h.state === "glide" ? 7.6 : h.state === "climb" ? 6.4 : h.speed > 6.5 ? 6.2 : 5.6;
    this.far = soft(this.far, far, 2.2, dt); this.fov = soft(this.fov, h.state === "glide" ? 64 : h.speed > 6.5 ? 62 : 58, 2.5, dt);
    // The point that is looked at follows sideways at once and in height softly, so that steps and small jumps stay calm.
    const up = h.y + 1.42; this.x = soft(this.x, h.x, 16, dt); this.z = soft(this.z, h.z, 16, dt); this.y = Math.abs(up - this.y) > 2.6 ? soft(this.y, up, 14, dt) : soft(this.y, up, 6.5, dt);
    let yaw = this.yaw, pitch = this.pitch, dist = this.far, tx = this.x, ty = this.y, tz = this.z;
    if (this.talk) { tx = (tx + this.talk.x) / 2; tz = (tz + this.talk.z) / 2; ty = (ty + this.talk.y + 1.2) / 2; dist = 3.6; pitch = 8; yaw = this.yaw; }
    // With a slope behind, the eye goes up rather than close.
    const p0 = pitch / DEG, a = yaw / DEG, behind = (q: number): number => w.ground.ray(tx, ty, tz, tx - Math.sin(a) * Math.cos(q) * dist, ty + Math.sin(q) * dist, tz - Math.cos(a) * Math.cos(q) * dist, 0.45);
    let more = 0; while (more < 36 && behind(p0 + more / DEG) < 1) more += 4;
    this.lift = soft(this.lift, more, more > this.lift ? 6 : 1.6, dt); pitch += this.lift;
    const p = pitch / DEG, ex = tx - Math.sin(a) * Math.cos(p) * dist, ey = ty + Math.sin(p) * dist, ez = tz - Math.cos(a) * Math.cos(p) * dist;
    const k = this.clear(tx, ty, tz, ex, ey, ez) * dist;
    this.room = k < this.room ? soft(this.room, k, 26, dt) : soft(this.room, k, 3, dt);
    const q = this.room / dist, x = tx + (ex - tx) * q, z = tz + (ez - tz) * q, y = Math.max(ty + (ey - ty) * q, w.ground.at(x, z) + 0.35, 0.35);
    this.seen = { x, z, pitch, fov: this.fov };
    this.stage.view.fov = this.fov; this.stage.view.look({ x, y, z }, { x: tx, y: ty, z: tz });
  }
  /** Sets the eye at once behind the courier. */
  behind(): void { const h = this.world.hero; this.yaw = h.yaw; this.pitch = 13; this.x = h.x; this.y = h.y + 1.42; this.z = h.z; this.room = this.far; }
}
