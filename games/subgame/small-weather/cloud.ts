// Small Weather, the cloud itself: a body that floats and gives way, a face that answers, and its own small weather.
import type { Actor } from '../../../engine/api/core';
import * as FX from './effects';
import type { Mood } from './events';
import { clamp, type Stage } from './kit';
import { FACE } from './look';
import { stand, type Life } from './rules';
import { hear } from './sounds';

const EYES: Record<Mood, string> = { plain: 'e-open', glad: 'e-glad', joy: 'e-glad', sleep: 'e-sleep', cross: 'e-cross', sad: 'e-open', oh: 'e-open', unsure: 'e-open' };
const MOUTHS: Record<Mood, string> = { plain: 'm-smile', glad: 'm-smile', joy: 'm-open', sleep: 'm-smile', cross: 'm-wave', sad: 'm-sad', oh: 'm-oh', unsure: 'm-wave' };
const CHEEK: Record<Mood, number> = { plain: 0.55, glad: 0.95, joy: 1, sleep: 0.8, cross: 0.7, sad: 0.4, oh: 0.5, unsure: 0.5 };

export class Cloud {
  x = 0; y = 150;
  /** Where it wants to be. */
  tx = 0; ty = 150;
  size = 1; private shown = 1;
  alpha = 1;
  /** How quickly it follows; low in the room, high on a walk. */
  haste = 2.4;
  /** Turns with its flight. */
  lean = 0;
  mood: Mood = 'plain';
  /** A mood that passes: until when, and which one. */
  private passing: Mood | null = null; private left = 0;
  body: Actor;
  private eyes: [Actor, Actor]; private mouth: Actor; private cheeks: [Actor, Actor];
  private pic: string;
  private t = 0; private blink = 2; private vx = 0; private vy = 0;
  private squash = 0; private give = 0;
  private lookX = 0; private lookY = 0;
  private drip = 1; private stroked = 0; private px = 0; private py = 0; private held = false;
  /** Whether a finger may stroke and poke it. */
  open = true;
  /** Told how far the finger has gone over it. */
  onStroke: ((far: number) => void) | null = null;
  life: Life | null = null;
  alive = true;

  constructor(private s: Stage, pic: string, private layer: number) {
    this.pic = pic;
    this.body = s.pic(pic, 0, 0, layer);
    this.cheeks = [s.pic('cheek', 0, 0, layer + 1), s.pic('cheek', 0, 0, layer + 1)];
    this.eyes = [s.pic('e-open', 0, 0, layer + 2), s.pic('e-open', 0, 0, layer + 2)];
    this.mouth = s.pic('m-smile', 0, 0, layer + 2);
    s.each((dt) => this.tick(dt), () => this.alive);
  }
  /** Another body: the size on screen changes with it. */
  wear(pic: string): void {
    this.pic = pic;
    this.body.kill();
    this.body = this.s.pic(pic, this.x, this.y, this.layer);
  }
  set depth(v: number) { this.layer = v; this.body.layer = v; for (const c of this.cheeks) c.layer = v + 1; for (const e of this.eyes) e.layer = v + 2; this.mouth.layer = v + 2; }
  feel(m: Mood, seconds = 1.6): void { this.passing = m; this.left = seconds; }
  get face(): Mood { return this.passing ?? this.mood; }
  /** A push that makes it wobble once and settle. */
  push(force: number): void { this.give += force; }
  jump(x: number, y: number): void { this.x = this.tx = x; this.y = this.ty = y; this.vx = this.vy = 0; }
  get wide(): number { return this.body.width * this.shown * 0.5; }

  private setFace(): void {
    const m = this.face, shut = this.blink < 0.13 && EYES[m] === 'e-open';
    const eye = shut ? 'e-sleep' : EYES[m];
    if (this.eyes[0].state.pic !== eye) { this.eyes = this.eyes.map((e) => { const n = this.s.pic(eye, e.x, e.y, this.layer + 2); n.state.pic = eye; e.kill(); return n; }) as [Actor, Actor]; }
    if (this.mouth.state.pic !== MOUTHS[m]) { const n = this.s.pic(MOUTHS[m], this.mouth.x, this.mouth.y, this.layer + 2); n.state.pic = MOUTHS[m]; this.mouth.kill(); this.mouth = n; }
  }

  private tick(dt: number): void {
    this.t += dt;
    if ((this.left -= dt) < 0) this.passing = null;
    if ((this.blink -= dt) < 0) this.blink = 2.4 + ((this.t * 7.3) % 3);
    this.finger();
    const f = Math.min(1, dt * this.haste), ox = this.x, oy = this.y;
    this.x += (this.tx - this.x) * f; this.y += (this.ty - this.y) * f;
    this.vx += ((this.x - ox) / Math.max(dt, 0.001) - this.vx) * Math.min(1, dt * 8);
    this.vy += ((this.y - oy) / Math.max(dt, 0.001) - this.vy) * Math.min(1, dt * 8);
    // One soft spring for the whole body.
    this.give += (-this.squash * 90 - this.give * 9) * dt;
    this.squash = clamp(this.squash + this.give * dt, -0.3, 0.3);
    this.shown += (this.size - this.shown) * Math.min(1, dt * 3);
    const calm = this.face === 'sleep' ? 0.6 : 1, bob = Math.sin(this.t * 1.1 * calm) * 9, breath = Math.sin(this.t * 1.7 * calm) * 0.018;
    const sx = this.shown * (1 + this.squash + breath + Math.min(0.1, Math.abs(this.vx) / 5000)), sy = this.shown * (1 - this.squash - breath);
    const turn = clamp(-this.vx * 0.012, -9, 9) + this.lean, y = this.y + bob;
    const put = (a: Actor, dx: number, dy: number, kx: number, ky: number, alpha: number): void => {
      const r = (turn * Math.PI) / 180, X = dx * sx, Y = dy * sy;
      a.x = this.x + X * Math.cos(r) - Y * Math.sin(r); a.y = y + X * Math.sin(r) + Y * Math.cos(r);
      a.angle = turn; a.scaleX = kx; a.scaleY = ky; a.alpha = this.alpha * alpha;
    };
    put(this.body, 0, 0, sx, sy, 1);
    this.setFace();
    // It looks at the finger, or where it is going.
    const p = this.s.ctx.input.pointer, near = this.s.ctx.input.device !== 'pad' && this.open;
    const wx = near ? clamp((p.x - this.x) / 300, -1, 1) : clamp(this.vx / 200, -1, 1), wy = near ? clamp((p.y - y) / 300, -1, 1) : clamp(this.vy / 200, -1, 1);
    this.lookX += (wx * 9 - this.lookX) * Math.min(1, dt * 4); this.lookY += (wy * 6 - this.lookY) * Math.min(1, dt * 4);
    const [fx, fy, k] = FACE[this.pic] ?? [0, 0, 1], cx = fx + this.lookX, cy = fy + this.lookY, z = k * this.shown;
    put(this.eyes[0], cx - 44 * k, cy + 10 * k, z, z, 1);
    put(this.eyes[1], cx + 44 * k, cy + 10 * k, this.face === 'cross' ? -z : z, z, 1);
    put(this.mouth, cx, cy - 22 * k, z, z, 1);
    const red = CHEEK[this.face];
    put(this.cheeks[0], cx - 80 * k, cy - 18 * k, z * 0.85, z * 0.85, red); put(this.cheeks[1], cx + 80 * k, cy - 18 * k, z * 0.85, z * 0.85, red);
    this.weather(dt, y);
  }

  /** What falls and rises from it, by the way it leans. */
  private weather(dt: number, y: number): void {
    if (!this.life || this.alpha < 0.9 || (this.drip -= dt) > 0) return;
    const [a, b, c] = stand(this.life), all: [string, number][] = [['warm', a], ['cold', -a], ['wet', b], ['wild', c]], can = all.filter((v) => v[1] > 0.22);
    this.drip = 0.5 + 0.5 * this.s.ctx.random.next();
    if (!can.length) return;
    const pick = can[Math.floor(this.s.ctx.random.next() * can.length) % can.length];
    this.drip = clamp(0.9 - pick[1] * 0.6, 0.25, 0.9);
    this.s.fx.burst(FX.LEAN[pick[0]], this.x, y + (pick[0] === 'warm' ? 40 : pick[0] === 'wild' ? 0 : -70) * this.shown, { layer: this.layer - 1 });
  }

  private finger(): void {
    const p = this.s.ctx.input.pointer;
    const over = Math.hypot((p.x - this.x) / (this.wide + 20), (p.y - this.y) / (this.body.height * this.shown * 0.5 + 24)) < 1;
    if (!this.open || this.s.deep > 0) { this.held = false; return; }
    if (p.pressed && over) {
      this.held = true; this.px = p.x; this.py = p.y; this.stroked = 0;
      this.push(1.5); this.feel(this.mood === 'sleep' ? 'oh' : 'glad', 1);
      hear(this.s.ctx, 'poke', { volume: 0.6, rate: 0.94 + this.s.ctx.random.next() * 0.14 });
    }
    if (!p.down) { this.held = false; return; }
    if (!this.held) return;
    const far = Math.hypot(p.x - this.px, p.y - this.py);
    this.px = p.x; this.py = p.y;
    if (far && over) this.rub(far);
  }
  /** Stroked over this many pixels, with a finger or with the keys. */
  rub(far: number): void {
    this.stroked += far; this.onStroke?.(far);
    if (this.stroked < 170) return;
    this.stroked = 0;
    this.push(this.s.ctx.random.next() < 0.5 ? 0.7 : -0.7);
    this.feel('glad', 1.4);
    this.s.fx.burst(FX.PURR, this.x, this.y + 60 * this.shown);
    hear(this.s.ctx, 'purr', { volume: 0.5, rate: 0.95 + this.s.ctx.random.next() * 0.1 });
  }
  kill(): void { this.alive = false; for (const a of [this.body, this.mouth, ...this.eyes, ...this.cheeks]) if (a.alive) a.kill(); }
}
