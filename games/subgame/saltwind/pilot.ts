// A pilot made of rules: flies every mission by itself, for the checks and for the aeroplane behind the title.

import { FREE, Helper, clamp, type Hands, type Plane, type V3, type Wind } from './flight';
import type { Trip } from './missions';
import { along, field, land, type Field } from './world';

const RAD = Math.PI / 180;
const turnTo = (from: number, to: number): number => ((to - from + 540) % 360) - 180;

/** The heading to land with: from the end that lies nearer to the aeroplane, rather into the wind, never over a mountain. */
export function wayIn(p: Plane, f: Field, w: Wind): number {
  const cost = (h: number): number => {
    const a = h * RAD;
    return Math.hypot(f.x - Math.sin(a) * 1700 - p.p[0], f.z - Math.cos(a) * 1700 - p.p[2]) - Math.cos((w.from - h) * RAD) * w.speed * 90 + (land(f.x - Math.sin(a) * 700, f.z - Math.cos(a) * 700) > f.y + 60 ? 9999 : 0);
  };
  return (cost(f.heading) <= cost(f.heading + 180) ? f.heading : f.heading + 180) % 360;
}

export class Pilot {
  private helper = new Helper();
  private way: { f: Field; heading: number; stage: 'join' | 'final' } | null = null;
  private last = -1;
  private back: number | null = null;
  drop = false;

  hands(t: Trip): Hands {
    const p = t.plane, s = t.step;
    this.drop = false;
    if (t.at !== this.last) { this.last = t.at; this.way = null; }
    if (s?.kind === 'land') return this.land(t, field(s.field));
    if (p.onGround) return this.takeOff(p);
    if (s?.kind === 'rings') { const a = s.at[t.ring], b = s.at[t.ring + 1]; return this.toward(p, a, b); }
    if (s?.kind === 'drop') {
      const y = land(s.x, s.z), h = p.p[1] - y, d = Math.hypot(s.x - p.p[0], s.z - p.p[2]);
      // The parcel runs on for a while before its parachute holds it.
      const run = p.speed * 0.95 + 6;
      this.drop = d < run + 12 && d > run - 25 && h < 130;
      return this.toward(p, [s.x, y + 60, s.z]);
    }
    return this.fly(p, p.heading, p.p[1] + 60, p.type.approach * 1.35);
  }

  /** Hold a heading, a height and a speed. */
  fly(p: Plane, heading: number, height: number, speed: number, flaps: 0 | 1 | 2 = 0, steep = 14): Hands {
    // The way over the ground counts, so the wind is flown out.
    const track = p.speed > 8 ? Math.atan2(p.v[0], p.v[2]) / RAD : p.heading;
    const bank = clamp(turnTo(track, heading) * 1.7, -44, 44);
    const path = clamp((height - p.p[1]) * 0.18, -9, steep);
    const throttle = clamp(0.5 + (speed - p.air) * 0.12 + path * 0.03, 0, 1);
    return this.helper.steer(p, bank, path, { ...FREE, throttle, flaps });
  }
  private toward(p: Plane, a: V3, b?: V3): Hands {
    const dx = a[0] - p.p[0], dz = a[2] - p.p[2], d = Math.hypot(dx, dz);
    let heading = Math.atan2(dx, dz) / RAD;
    if (b && d < 350) heading += clamp(turnTo(heading, Math.atan2(b[0] - a[0], b[2] - a[2]) / RAD), -90, 90) * -0.12;
    const h = this.fly(p, heading, a[1], p.type.approach * (p.type.id === 'pepper' ? 1.25 : 1.4));
    // Clear of the hills on the way.
    const ahead = Math.max(...[150, 350, 600].map((m) => land(p.p[0] + p.f[0] * m, p.p[2] + p.f[2] * m)));
    return p.p[1] < ahead + 45 ? this.fly(p, heading, ahead + 90, 60) : h;
  }
  private takeOff(p: Plane): Hands {
    // A mountain ahead: turn round on the spot first.
    const ahead = Math.max(...[500, 900, 1300].map((m) => land(p.p[0] + p.f[0] * m, p.p[2] + p.f[2] * m)));
    if (this.back === null && p.speed < 9 && ahead > p.p[1] + 70) this.back = (Math.round(p.heading / 10) * 10 + 180) % 360;
    if (this.back !== null) {
      const d = turnTo(p.heading, this.back);
      if (Math.abs(d) < 4) this.back = null;
      else return { ...FREE, throttle: 0.2, brake: p.speed > 1.5 ? 1 : 0, rudder: clamp(d * 0.06, -1, 1) };
    }
    const up = p.air > p.type.stall * 1.18;
    return this.helper.fly(p, clamp(-p.w[2], -1, 1), up ? 0.6 : 0, { ...FREE, throttle: 1, flaps: p.type.id === 'pepper' ? 0 : 1 });
  }

  private land(t: Trip, f: Field): Hands {
    const p = t.plane;
    if (!this.way) {
      const h = wayIn(p, f, t.weather.wind);
      this.way = { f, heading: h, stage: 'join' };
    }
    const w = this.way, a = w.heading * RAD, sign = w.heading === f.heading ? 1 : -1;
    const [s0, c0] = along(f, p.p[0], p.p[2]), s = s0 * sign, c = c0 * sign, left = -f.length / 2 + 25 - s;
    if (p.onGround) {
      if (p.end) return FREE;
      const go = clamp((turnTo(p.heading, w.heading) - clamp(c * 1.2, -14, 14)) * 0.09, -1, 1);
      return { ...FREE, brake: 1, rudder: go, flaps: 2 };
    }
    const quiet = !p.engine, slope = quiet ? 0.105 : 0.066;
    if (w.stage === 'join') {
      const out = quiet ? 900 : 1500, gx = f.x - Math.sin(a) * (f.length / 2 + out), gz = f.z - Math.cos(a) * (f.length / 2 + out), d = Math.hypot(gx - p.p[0], gz - p.p[2]);
      const head = Math.atan2(gx - p.p[0], gz - p.p[2]) / RAD;
      const high = quiet && p.p[1] > f.y + (out + 60) * slope + 45;
      if (high && d < 330) return this.glide(p, p.heading + 60, p.type.stall * 1.45, 1);
      if (d < 260 || (!high && left > 700 && Math.abs(c) < left * 0.22 && Math.abs(turnTo(p.heading, w.heading)) < 60)) w.stage = 'final';
      const over = Math.max(...[150, 400, 800].map((m) => land(p.p[0] + p.f[0] * m, p.p[2] + p.f[2] * m))) + 80;
      if (quiet) return this.glide(p, head, p.type.stall * 1.45);
      return this.fly(p, head, Math.max(f.y + out * slope + 15, over), d < 900 ? p.type.approach * 1.15 : p.type.top * 0.8, d < 500 ? 1 : 0);
    }
    const heading = w.heading - clamp(c * 0.16, -38, 38);
    const want = f.y + p.type.stand + Math.max(0, left) * slope;
    if (quiet && left > 60) {
      const high = p.p[1] - want;
      return this.glide(p, heading, p.type.stall * (high > 40 ? 1.75 : 1.4), high > 18 ? 2 : high > 6 ? 1 : 0);
    }
    const speed = p.type.approach, h = p.above;
    const path = clamp(-Math.atan(slope) / RAD + (want - p.p[1]) * 0.35, -10, 5);
    const track = Math.atan2(p.v[0], p.v[2]) / RAD, bank = clamp(turnTo(track, heading) * 1.6, h < 25 ? -10 : -30, h < 25 ? 10 : 30);
    const throttle = left < 20 || h < 2.5 ? 0 : clamp(0.36 + (speed - p.air) * 0.13 + (path + 3.8) * 0.05, 0, 1);
    return this.helper.steer(p, bank, left < 40 ? Math.min(path, -2.5) : path, { ...FREE, throttle, flaps: 2 });
  }
  /** Without an engine the nose keeps the speed. */
  private glide(p: Plane, heading: number, speed: number, flaps: 0 | 1 | 2 = 0): Hands {
    const track = Math.atan2(p.v[0], p.v[2]) / RAD;
    return this.helper.steer(p, clamp(turnTo(track, heading) * 1.5, -35, 35), clamp(-5.4 - (speed - p.air) * 0.8, -14, 3), { ...FREE, flaps });
  }
}
