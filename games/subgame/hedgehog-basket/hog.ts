// Hedgehog's Basket, the hedgehog: a jointed figure seen from the side. It walks on four legs, hops up
// to catch mushrooms with its spines, points, smiles, and rolls up into a ball when something goes wrong.

import type { Actor } from '../../../engine/api/core';
import { clamp, easeBack, easeOut, mix, Stage } from './kit';

/** Hips and shoulders in the body's own directions, for a hedgehog that looks right. */
const HIPS: [x: number, y: number][] = [[-32, -46], [14, -46]];
const SHOULDER = { x: 34, y: -22 };
/** Steps a pixel: how far the legs swing for the way walked. */
const STRIDE = 0.11;

export class Hog {
  x: number;
  /** The ground it stands on. */
  y: number;
  scale: number;
  /** 1 looks right, -1 left; turning runs through all values between. */
  side = 1;
  /** Height of the feet over the ground. */
  up = 0;
  squash = 1;
  /** 0 on its feet, 1 rolled up. */
  curl = 0;
  roll = 0;
  /** Angle of the front arm: 0 hangs down, 90 points ahead. */
  reach = 12;
  happy = false;
  /** Share of a full stride, 0 when it stands. */
  private pace = 0;
  private way = 0;
  private s: Stage;
  private wink = 2;
  private far: Actor[] = [];
  private near: Actor[] = [];
  private arms: Actor[] = [];
  private body: Actor;
  private nap: Actor;
  private ball: Actor;
  private shade: Actor;
  /** What lies on its spines, in the body's own directions. */
  private load: { a: Actor; x: number; y: number; k: number }[] = [];
  private layer: number;

  constructor(s: Stage, x: number, y: number, layer: number, scale = 1) {
    this.s = s;
    this.x = x;
    this.y = y;
    this.layer = layer;
    this.scale = scale;
    this.shade = s.dot(x, y, 58, '#000000', layer - 1);
    this.shade.alpha = 0.25;
    this.arms.push(s.pic('hogArm', x, y, layer));
    for (let i = 0; i < 2; i++) this.far.push(s.pic('hogLeg', x, y, layer));
    // The belly fur covers the hips, so all legs lie behind the body.
    for (let i = 0; i < 2; i++) this.near.push(s.pic('hogLeg', x, y, layer));
    this.body = s.pic('hogBody', x, y, layer);
    this.nap = s.pic('hogNap', x, y, layer);
    this.arms.push(s.pic('hogArm', x, y, layer));
    this.ball = s.pic('hogBall', x, y, layer);
    this.place();
    s.each((dt) => {
      this.wink -= dt;
      if (this.wink < -0.16) this.wink = s.ctx.random.range(2.5, 6);
      this.place();
    });
  }

  /** The middle of the body above the ground. */
  private get mid(): number { return 64; }

  /** Puts a part at a place given in the body's own directions. */
  private set(a: Actor, x: number, y: number, turn: number, sx = 1, sy = 1): void {
    const k = this.scale;
    a.x = this.x + (x * this.side * k) / Math.sqrt(this.squash);
    a.y = this.y + (this.up + y * this.squash) * k;
    a.angle = this.side < 0 ? -turn : turn;
    a.scaleX = (sx * this.side * k) / Math.sqrt(this.squash);
    a.scaleY = sy * k * this.squash;
  }

  place(): void {
    const t = this.s.ctx.time.now, wave = this.way * STRIDE, p = this.pace;
    const rolled = this.curl > 0.5, soft = Math.sin(wave), breath = Math.sin(t * 1.5) * (1 - p);
    // The body rises a little on every step and leans into it.
    const high = this.mid + 2.4 * p * (1 - Math.cos(wave * 2)) + 1.2 * breath, lean = -1.6 * p - 1.2 * soft * p;
    const asleep = this.happy || this.wink < 0;
    this.body.visible = !rolled && !asleep;
    this.nap.visible = !rolled && asleep;
    this.ball.visible = rolled;
    const shrink = 1 - 0.25 * Math.min(1, this.curl * 2);
    for (const a of [this.body, this.nap]) this.set(a, 0, high, lean, shrink, shrink * (1 + 0.012 * breath));
    this.set(this.ball, 0, 60 - 2 * (1 - this.curl), this.roll, 0.75 + 0.25 * this.curl, 0.75 + 0.25 * this.curl);
    for (const [legs, late] of [[this.near, 0], [this.far, Math.PI]] as const) legs.forEach((leg, i) => {
      const a = wave + late + i * Math.PI, turn = 26 * Math.sin(a) * p, r = (turn * Math.PI) / 180;
      const [hx, hy] = HIPS[i], away = late ? 9 : 0, lift = 5 * Math.max(0, Math.cos(a)) * p;
      leg.visible = !rolled;
      // The hip stays with the body, the foot swings under it. In the air the legs hang a little.
      this.set(leg, hx + away + 15 * Math.sin(r), high + hy - 15 * Math.cos(r) + lift + away * 0.3 - 1.2 * breath, turn);
    });
    this.arms.forEach((arm, i) => {
      const turn = this.reach - 90 + (i ? 16 : -16) * soft * p, r = (turn * Math.PI) / 180;
      // On all fours the arm is not seen; it comes out from the fur when the hedgehog reaches for something.
      const out = clamp((this.reach - 12) / 25, 0, 1);
      arm.visible = !rolled && out > 0.05;
      this.set(arm, SHOULDER.x + (i ? 0 : 8) + 14 * Math.cos(r), high + SHOULDER.y + 14 * Math.sin(r), turn, 0.4 + 0.6 * out, 0.4 + 0.6 * out);
    });
    for (const m of this.load) {
      m.a.visible = !rolled;
      this.set(m.a, m.x, high + m.y, 0, m.k, m.k);
    }
    this.shade.x = this.x;
    this.shade.y = this.y;
    this.shade.scaleX = this.scale * (1 - Math.min(0.4, this.up / 200));
    this.shade.scaleY = this.shade.scaleX * 0.16;
  }

  /** Where the next mushroom will lie: around the back, in two rows. */
  spot(n: number): { x: number; y: number; k: number } {
    const row = Math.floor(n / 6) % 3, a = ((168 - (n % 6) * 19 - (row % 2) * 9) * Math.PI) / 180, r = 62 - row * 13;
    return { x: -8 + Math.cos(a) * r, y: 4 + Math.sin(a) * r * 0.86, k: 0.46 };
  }
  /** The same place on the screen, for a mushroom on its way there. */
  spotAt(n: number): { x: number; y: number } {
    const p = this.spot(n);
    return { x: this.x + p.x * this.side * this.scale, y: this.y + (this.up + this.mid + p.y) * this.scale };
  }
  /** A mushroom lies on its spines from now on. */
  carry(n: number): void {
    this.load.push({ a: this.s.pic('good', this.x, this.y, this.layer), ...this.spot(n) });
    this.place();
  }

  /** Turns round if needed and walks there. */
  async walk(x: number, speed = 90): Promise<void> {
    const side = x < this.x ? -1 : 1, from = this.x, was = this.side;
    if (side !== was) await this.s.run(0.22, (k) => { const v = mix(was, side, k); this.side = Math.abs(v) < 0.15 ? 0.15 * side : v; });
    this.side = side;
    const far = Math.abs(x - from), span = Math.max(0.3, far / speed);
    await this.s.run(span, (k) => {
      const was = this.x;
      // Slow at the first and the last step.
      const e = Math.min(0.3, 0.35 / span), v = 1 / (1 - e), d = k < e ? (v * k * k) / (2 * e) : k > 1 - e ? 1 - (v * (1 - k) * (1 - k)) / (2 * e) : v * (k - e / 2);
      this.x = mix(from, x, d);
      this.way += Math.abs(this.x - was) / this.scale;
      this.pace = Math.min(1, k / e, (1 - k) / e);
    });
    this.pace = 0;
  }

  /** Crouches, hops and lands softly. */
  async hop(high = 34): Promise<void> {
    await this.s.run(0.12, (k) => { this.squash = 1 - 0.1 * k; this.reach = 12 + 40 * k; });
    await this.s.run(0.42, (k) => { this.up = high * 4 * k * (1 - k); this.squash = mix(0.9, 1.06, Math.min(1, k * 4)); this.reach = 52 + 80 * Math.sin(k * Math.PI); });
    await this.s.run(0.2, (k) => { this.up = 0; this.squash = 1.06 - 0.06 * k - 0.12 * Math.sin(k * Math.PI); this.reach = mix(52, 12, k); });
    this.squash = 1;
  }

  /** Points at something for a while. */
  async point(): Promise<void> {
    await this.s.run(0.22, (k) => { this.reach = mix(12, 118, Math.max(0, easeBack(k))); });
    await this.s.run(1.1, () => undefined);
    await this.s.run(0.25, (k) => { this.reach = mix(118, 12, easeOut(k)); });
  }

  /** Rolls up, rolls away from the fright and comes back. */
  async fright(way = -46, stay = false): Promise<void> {
    const x = this.x;
    await this.s.run(0.16, (k) => { this.curl = k; this.up = 14 * Math.sin(k * Math.PI); });
    await this.s.run(0.45, (k) => { const e = easeOut(k); this.x = x + way * e; this.roll = (-way * e * 57.3) / 60; });
    if (stay) return;
    await this.s.run(0.35, () => undefined);
    await this.s.run(0.5, (k) => { const e = k * k * (3 - 2 * k); this.x = x + way * (1 - e); this.roll = (-way * (1 - e) * 57.3) / 60; });
    await this.s.run(0.2, (k) => { this.curl = clamp(1 - k, 0, 1); this.up = 10 * Math.sin(k * Math.PI); });
  }
}
