// Bramblepost, the eye behind the courier. It never stands in the ground or behind a wall, and it moves softly.

import type { Stage3D } from "../../../engine/api/stage3d";
import { turnTo } from "./hero";
import { inside, topOf } from "./things";
import type { World } from "./world";
import { soft } from "./scene";

const DEG = 180 / Math.PI;
export class Eye {
  yaw = 25; pitch = 14; private far = 5.6; private x = 0; private y = 0; private z = 0; private idle = 9; private fov = 58; private room = 5.6; private lift = 0; seen = { x: 0, z: 0, yaw: 0, pitch: 0, fov: 58 }; private ax = 0; private az = 0; private near = 0;
  private tall = 0;
  /** Looks at two people who talk. */
  talk: { x: number; y: number; z: number; yaw: number } | null = null;
  private world: World; private stage: Stage3D;
  constructor(world: World, stage: Stage3D) { this.world = world; this.stage = stage; const h = world.hero; this.x = h.x; this.y = h.y + 1.35; this.z = h.z; this.yaw = h.yaw; if (!world.deeds.time) this.pitch = 7; }

  /** How far one sees from the head towards the eye. */
  private clear(ax: number, ay: number, az: number, bx: number, by: number, bz: number): number {
    const w = this.world, n = 14, long = Math.hypot(bx - ax, by - ay, bz - az); let k = Math.min(1, w.ground.ray(ax, ay, az, bx, by, bz, 0.3));
    for (let i = 1; i <= n && i / n < k; i++) {
      const t = i / n, x = ax + (bx - ax) * t, y = ay + (by - ay) * t, z = az + (bz - az) * t;
      for (const s of w.place.solids.near(x, z)) {
        if (s.gone) continue;
        // Nobody looks through leaves. A thin trunk may stand far off between the two, but not right before the eye.
        if (s.leaf && y > s.leaf[1] && y < s.leaf[2] && Math.hypot(x - s.x, z - s.z) < s.leaf[0] + 0.3) { k = Math.max(0.3, (i - 1.5) / n); break; }
        if ((s.round && s.a < 0.75 && (1 - t) * long > 2.4) || y < s.y0 || y > (s.ridge ?? s.y1) + 0.25) continue;
        const [u, v] = inside(s, x, z), m = 0.3;
        if (s.round ? Math.hypot(u, v) < s.a + m : Math.abs(u) < s.a + m && Math.abs(v) < s.b + m && y < topOf(s, v) + 0.25) { k = Math.max(0.12, (i - 1) / n); break; }
      }
    }
    return k;
  }
  /** From which side two who stand at x, z are seen best: rather with the courier on the left, but not from behind a wall or a desk. */
  side(x: number, y: number, z: number, dir: number): number {
    let best = 0, yaw = dir + 52;
    for (const turn of [52, -52, 78, -78, 28, -28, 115, -115]) { const a = (dir + turn) / DEG, k = this.clear(x, y + 1.1, z, x - Math.sin(a) * 4, y + 1.75, z - Math.cos(a) * 4); if (k > best + 0.12) { best = k; yaw = dir + turn; } if (k > 0.93) break; }
    return yaw;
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
    // In a fight the eye stands higher and looks a little towards the nearest bramble, so that nobody hides behind the courier.
    let foe: { x: number; z: number } | null = null, best = 9; for (const f of w.foes) { if (!f.awake || Math.abs(f.y - h.y) > 3) continue; const d = Math.hypot(f.x - h.x, f.z - h.z) + (f.state === "wind" ? -2 : 0); if (d < best) { best = d; foe = f; } }
    // Against something as high as a house it stands low and further off, and looks up.
    const giant = foe ? null : w.rules.focus?.(w) ?? null; foe ??= giant; this.tall = soft(this.tall, giant ? 1 : 0, 1.8, dt);
    const fight = foe ? 1 : 0; this.near = soft(this.near, fight, fight ? 2.4 : 1, dt);
    const kx = foe ? Math.max(-1.1, Math.min(1.1, (foe.x - h.x) * 0.24)) : 0, kz = foe ? Math.max(-1.1, Math.min(1.1, (foe.z - h.z) * 0.24)) : 0; this.ax = soft(this.ax, kx, 2.2, dt); this.az = soft(this.az, kz, 2.2, dt);
    if (foe && this.idle > (touch ? 0.6 : 1.6)) { const d = ((((Math.atan2(foe.x - h.x, foe.z - h.z) * DEG - this.yaw) % 360) + 540) % 360) - 180; if (Math.abs(d) > 48) this.yaw += Math.sign(d) * Math.min(Math.abs(d) - 48, 62 * dt * Math.min(1, (Math.abs(d) - 48) / 25)); }
    const far = h.state === "glide" ? 7.6 : h.state === "climb" ? 6.4 : h.speed > 6.5 ? 6.2 : 5.6;
    this.far = soft(this.far, far, 2.2, dt); this.fov = soft(this.fov, h.state === "glide" ? 64 : h.speed > 6.5 ? 62 : 58, 2.5, dt);
    // The point that is looked at follows sideways at once and in height softly, so that steps and small jumps stay calm.
    const up = h.y + 1.42; this.x = soft(this.x, h.x, 16, dt); this.z = soft(this.z, h.z, 16, dt); this.y = Math.abs(up - this.y) > 2.6 ? soft(this.y, up, 14, dt) : soft(this.y, up, 6.5, dt);
    let yaw = this.yaw, pitch = this.pitch + this.near * Math.max(0, 24 - 13 * this.tall - this.pitch), dist = this.far + this.near * 0.7 + this.tall * 2.4, tx = this.x + this.ax, ty = this.y - this.near * 0.25 + this.tall * 1.5, tz = this.z + this.az;
    if (this.talk) { tx = (tx + this.talk.x) / 2; tz = (tz + this.talk.z) / 2; ty = (ty + this.talk.y + 1.2) / 2; dist = 4; pitch = 9; ty -= 0.35; this.yaw = yaw = turnTo(this.yaw, this.talk.yaw, 220 * dt); }
    // With a slope behind, the eye goes up rather than close.
    const p0 = pitch / DEG, a = yaw / DEG, behind = (q: number): number => w.ground.ray(tx, ty, tz, tx - Math.sin(a) * Math.cos(q) * dist, ty + Math.sin(q) * dist, tz - Math.cos(a) * Math.cos(q) * dist, 0.45);
    let more = 0; while (more < 36 && behind(p0 + more / DEG) < 1) more += 4;
    this.lift = soft(this.lift, more, more > this.lift ? 6 : 1.6, dt); pitch += this.lift;
    const p = pitch / DEG, ex = tx - Math.sin(a) * Math.cos(p) * dist, ey = ty + Math.sin(p) * dist, ez = tz - Math.cos(a) * Math.cos(p) * dist;
    const k = this.clear(tx, ty, tz, ex, ey, ez) * dist;
    this.room = k < this.room ? soft(this.room, k, 26, dt) : soft(this.room, k, 3, dt);
    const q = this.room / dist, x = tx + (ex - tx) * q, z = tz + (ez - tz) * q, y = Math.max(ty + (ey - ty) * q, w.ground.at(x, z) + 0.35, w.place.sea + 0.35) + Math.max(0, 2.5 - this.room) * 0.8;
    this.seen = { x, z, yaw, pitch, fov: this.fov };
    this.stage.view.fov = this.fov; this.stage.view.look({ x, y, z }, { x: tx, y: ty, z: tz });
  }
  /** Sets the eye at once behind the courier. */
  behind(): void { const h = this.world.hero; this.yaw = h.yaw; this.pitch = 13; this.x = h.x; this.y = h.y + 1.42; this.z = h.z; this.room = this.far; }
}
