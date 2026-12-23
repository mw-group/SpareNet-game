// Dew & Dye, the ladybug: a jointed figure seen from above. It walks on six legs, opens its red
// shells, spreads its clear wings and flies along a curve with its head in front.

import type { Actor } from '../../../engine/api/core';
import { clamp, easeOut, mix, Stage } from './kit';

/** Where a leg meets the body, and how far it leans forward (+) or back (-). Left side; the right mirrors it. */
const LEGS: [y: number, lean: number][] = [[7, 32], [-4, 0], [-15, -32]];
/** Wing beats a second. Slow enough to be seen as a beat and not as a flicker. */
const BEAT = 5;

export class Bug {
  x: number;
  y: number;
  /** Degrees from straight up, turning left is positive. */
  angle = 0;
  scale: number;
  alpha = 1;
  /** 0 shells closed, 1 wings spread. */
  open = 0;
  /** Distance walked: moves the legs. */
  way = 0;
  private s: Stage;
  private clock: number;
  private legs: Actor[] = [];
  private wings: Actor[] = [];
  private body: Actor;
  private shells: Actor[] = [];
  /** Where it strolls: left end, right end, target, and how long it still rests. */
  private walk: { from: number; to: number; goal: number; rest: number } | null = null;

  constructor(s: Stage, x: number, y: number, layer: number, scale = 1) {
    this.s = s;
    this.x = x;
    this.y = y;
    this.scale = scale;
    this.clock = s.ctx.random.range(0, 1);
    for (let i = 0; i < 6; i++) this.legs.push(s.pic('bugLeg', x, y, layer));
    this.body = s.pic('bugBody', x, y, layer);
    for (let i = 0; i < 2; i++) this.wings.push(s.pic('bugWing', x, y, layer));
    for (let i = 0; i < 2; i++) this.shells.push(s.pic('bugShell', x, y, layer));
    this.place();
    s.each((dt) => { if (this.alive) this.tick(dt); });
  }

  get alive(): boolean { return this.body.alive; }
  /** For a trail of particles. */
  get actor(): Actor { return this.body; }

  /** Puts one part at a place given in the body's own directions. */
  private set(a: Actor, x: number, y: number, turn: number, sx: number, sy = 1): void {
    const t = (this.angle * Math.PI) / 180, c = Math.cos(t), n = Math.sin(t), k = this.scale;
    a.x = this.x + (x * c - y * n) * k;
    a.y = this.y + (x * n + y * c) * k;
    a.angle = this.angle + turn;
    a.scaleX = sx * k;
    a.scaleY = sy * k;
    a.alpha = this.alpha;
  }

  place(): void {
    const o = this.open, beat = Math.sin(this.clock * BEAT * Math.PI * 2);
    this.set(this.body, 0, 0, 0, 1);
    for (let i = 0; i < 6; i++) {
      const side = i < 3 ? 1 : -1, [y, lean] = LEGS[i % 3];
      // Three legs step while the other three stand, as real ladybugs do.
      const step = Math.sin(this.way * 0.24 + ((i % 3) + (i < 3 ? 0 : 1)) * Math.PI) * 20 * (1 - o);
      // In the air the legs are drawn in.
      const long = mix(1, 0.62, o), turn = -(lean + step), t = (turn * Math.PI) / 180, half = 10 * long;
      this.set(this.legs[i], -side * (13 + half * Math.cos(t)), y - half * Math.sin(t), side * turn, side * long);
    }
    for (let i = 0; i < 2; i++) {
      const side = i ? -1 : 1;
      // A shell turns outwards about its upper end.
      const turn = -58 * o, t = (turn * Math.PI) / 180, dx = -6, dy = -20;
      const hx = -4 - 3 * o, hy = 6;
      this.set(this.shells[i], side * (hx + dx * Math.cos(t) - dy * Math.sin(t)), hy + dx * Math.sin(t) + dy * Math.cos(t), side * turn, side);
      // A wing swings forward and back, and gets a little shorter as it beats towards the eye.
      const long = o * (1.12 + 0.08 * beat), lift = (15 + 13 * beat) * o, w = (lift * Math.PI) / 180;
      this.set(this.wings[i], side * (-6 - 25 * long * Math.cos(w)), 2 + 25 * long * Math.sin(w), side * -lift, side * Math.max(0.01, long), Math.max(0.01, o));
      this.wings[i].visible = o > 0.05;
    }
  }

  private tick(dt: number): void {
    this.clock += dt;
    const w = this.walk;
    if (w) {
      if (w.rest > 0) {
        w.rest -= dt;
        if (w.rest <= 0) w.goal = this.s.ctx.random.range(w.from, w.to);
      } else {
        const d = w.goal - this.x, want = d < 0 ? 90 : -90;
        const off = want - this.angle;
        // It turns on the spot first, then walks.
        if (Math.abs(off) > 2) { this.angle += clamp(off, -200 * dt, 200 * dt); this.way += 16 * dt; }
        else {
          const go = clamp(d, -26 * dt, 26 * dt);
          this.x += go;
          this.way += Math.abs(go);
          if (Math.abs(d) < 1) w.rest = this.s.ctx.random.range(1, 4);
        }
      }
    }
    this.place();
  }

  /** Walks up and down between two places, with rests. */
  stroll(from: number, to: number): void { this.walk = { from: from, to: to, goal: this.x, rest: 0.6 }; }

  /** Opens its wings, flies there in a curve and folds them again. */
  async fly(toX: number, toY: number, span: number, bend: number, end = this.scale): Promise<void> {
    this.walk = null;
    const x0 = this.x, y0 = this.y, from = this.scale, a0 = this.angle, o0 = this.open;
    const long = Math.hypot(toX - x0, toY - y0) || 1, nx = -(toY - y0) / long, ny = (toX - x0) / long;
    const spot = (k: number): [number, number] => {
      const b = bend * Math.sin(k * Math.PI);
      return [mix(x0, toX, k) + nx * b, mix(y0, toY, k) + ny * b];
    };
    await this.s.run(0.24, (k) => { if (this.alive) this.open = Math.max(o0, easeOut(k)); });
    await this.s.run(span, (t) => {
      if (!this.alive) return;
      const k = t * t * (3 - 2 * t), [x, y] = spot(k), [ax, ay] = spot(Math.min(1, k + 0.02)), [bx, by] = spot(Math.max(0, k - 0.02));
      let want = (-Math.atan2(ax - bx, ay - by) * 180) / Math.PI;
      while (want - a0 > 180) want -= 360;
      while (want - a0 < -180) want += 360;
      this.x = x;
      this.y = y;
      this.angle = mix(a0, want, clamp(t * 5, 0, 1));
      // Nearer to the eye in the middle of the flight.
      this.scale = mix(from, end, k) + 0.3 * Math.sin(t * Math.PI);
    });
    if (!this.alive) return;
    this.angle = ((this.angle + 540) % 360) - 180;
    await this.s.run(0.22, (k) => { if (this.alive) this.open = 1 - k; });
  }

  kill(): void { for (const a of [...this.legs, this.body, ...this.wings, ...this.shells]) if (a.alive) a.kill(); }
}
