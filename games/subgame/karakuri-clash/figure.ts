// A puppet on the screen: separate parts, moved by the pose of the moment. The rules know nothing of it.

import type { Actor, Ctx } from '../../../engine/api/core';
import type { FighterId } from './fighters';
import { FULL_HP, type Fig, type Fight } from './rules';
import { BUILD, PICTURES, type PartName, type Part } from './look';
import { posesOf, type Act, type Pose } from './poses';

type P2 = [number, number];
/** What is drawn in one step: every part as x, y, angle, all before mirroring. */
type Frame = { x: number; y: number; face: number; parts: Partial<Record<PartName, [number, number, number]>> };

const RAD = Math.PI / 180;
const ORDER: PartName[] = ['wingB', 'armB', 'foreB', 'tail', 'thighB', 'shinB', 'footB', 'thighF', 'shinF', 'footF', 'body', 'belt', 'head', 'pole', 'ball', 'armF', 'wingF', 'foreF'];

const mix = (a: number, b: number, k: number): number => a + (b - a) * k;
const mix2 = (a: P2, b: P2, k: number): P2 => [mix(a[0], b[0], k), mix(a[1], b[1], k)];
function blend(a: Pose, b: Pose, k: number): Pose {
  return { h: mix2(a.h, b.h, k), l: mix(a.l, b.l, k), n: mix(a.n, b.n, k), a: mix2(a.a, b.a, k), b: mix2(a.b, b.b, k), f: mix2(a.f, b.f, k), g: mix2(a.g, b.g, k), w: mix(a.w, b.w, k), o: mix(a.o, b.o, k), s: mix(a.s, b.s, k) };
}

/** Elbow or knee between a joint and its target; `bend` 1 or -1 says to which side. The target is pulled within reach. */
function joint(from: P2, to: P2, l1: number, l2: number, bend: number): [P2, P2] {
  let dx = to[0] - from[0], dy = to[1] - from[1], d = Math.hypot(dx, dy) || 0.001;
  const far = (l1 + l2) * 0.995, near = Math.abs(l1 - l2) + 6;
  const want = Math.max(near, Math.min(far, d));
  dx *= want / d; dy *= want / d; d = want;
  const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)) * bend;
  return [[from[0] + (dx * a) / d - (dy * h) / d, from[1] + (dy * a) / d + (dx * h) / d], [from[0] + dx, from[1] + dy]];
}

export class Figure {
  private parts = new Map<PartName, Actor>();
  private shadow: Actor;
  private pose: Pose;
  private set: ReturnType<typeof posesOf>;
  private now: Frame; private was: Frame;
  private tail = 0; private tailSpeed = 0; private lastX = 0;
  private stride = 0;
  /** Where the near hand and the tip of the pole are, for light and sparks. */
  hand: P2 = [0, 0]; tip: P2 = [0, 0]; private foot: P2 = [0, 0];
  /** The way the striking hand, foot or pole went in the last step, on the stage; none when nothing strikes. */
  sweep: [P2, P2] | null = null;
  private struck: P2 | null = null;
  /** A foot came down in this step. */
  trod = false;

  constructor(ctx: Ctx, readonly id: FighterId, private floor: number, layer: number, readonly size = 1, dark = false) {
    this.set = posesOf(id);
    this.pose = this.set.rest.stand;
    this.shadow = ctx.world.spawn({ x: 0, y: floor, shape: { kind: 'circle', radius: 40, color: '#1a0d1455' }, layer: layer - 1 });
    this.shadow.scaleY = 0.16;
    const parts = BUILD[id].parts;
    ORDER.forEach((name, i) => {
      const q = parts[name];
      if (!q) return;
      const image = dark ? `${q.image}_x` : /[a-z]B$/.test(name) && PICTURES[`${q.image}_b`] ? `${q.image}_b` : q.image;
      const size = { width: q.w * this.k, height: q.h * this.k }, at = { x: 0, y: 0, layer: layer + i * 0.01 };
      this.parts.set(name, ctx.world.spawn(PICTURES[image] ? { ...at, image, size } : { ...at, shape: { kind: 'rect', ...size, color: q.color, radius: Math.min(size.width, size.height) * (q.round ?? 0.45) } }));
    });
    this.now = this.was = this.build(0, 0, 1, this.pose);
  }

  private get k(): number { return BUILD[this.id].scale * this.size; }

  /** The pose the state of the fight asks for, and how quickly it is reached. */
  private aim(f: Fig, fight: Fight): [Pose, number] {
    const r = this.set.rest, t = f.t;
    switch (f.state) {
      case 'walk': case 'back': return [this.walk(r.stand), 0.4];
      case 'crouch': return [r.crouch, 0.3];
      case 'squat': return [r.squat, 0.5];
      case 'air': return [f.vy > 0 ? r.up : r.fallDown, 0.18];
      case 'dash': return [r.dash, 0.4];
      case 'hop': return [r.hop, 0.4];
      case 'guard': return [f.low ? r.lowGuard : r.guard, 0.5];
      case 'hurt': return [f.low ? blend(r.crouch, r.hurt, 0.5) : r.hurt, t < 8 ? 0.5 : 0.16];
      case 'fly': return [r.fly, 0.22];
      case 'down': return [r.down, 0.3];
      case 'rise': return [r.rise, 0.3];
      case 'held': return [r.held, 0.3];
      case 'hold': return [r.hold, 0.3];
      case 'win': return [Math.floor(t / 34) % 2 ? r.win : r.win2, 0.1];
      case 'lose': return [r.lose, 0.09];
      case 'attack': {
        if (f.id === 'throw') return [t < 14 ? r.throwEnd : r.stand, t < 14 ? 0.5 : 0.2];
        const m = f.move!, act: Act = this.set.acts[f.id];
        if (t < Math.max(2, m.s - 2)) return [act.wind, 0.42];
        if (t < m.s + m.a + Math.min(9, m.r * 0.4)) {
          const hit = Array.isArray(act.hit) ? act.hit[Math.floor((t - m.s + 99 * 12) / (act.every ?? 3)) % act.hit.length] : act.hit;
          return [hit, 0.6];
        }
        return [m.air ? r.fallDown : f.low ? r.crouch : r.stand, 0.2];
      }
      default: {
        if (fight.phase === 'ko' && f.hp > 0 && fight.t > 40 && f.y === 0) return [r.win, 0.1];
        // Breathing: slow and small.
        const beat = (fight.frame + this.id.length * 17) * 0.055, b = Math.sin(beat) * 2.4, sway = Math.sin(beat * 0.5) * 3.4, s = r.stand;
        const far: P2 = s.b[1] ? [s.b[0] + sway * 1.1, s.b[1] + Math.sin(beat - 1.1) * 3] : s.b;
        return [{ ...s, h: [s.h[0] + sway, s.h[1] - 2 + b * 0.7], l: s.l + sway * 0.7, n: s.n - sway * 0.6, a: [s.a[0] + sway * 1.2, s.a[1] + Math.sin(beat - 0.6) * 3], b: far }, 0.24];
      }
    }
  }

  /** A foot on the floor stays where it is while the body passes over it. */
  private walk(s: Pose): Pose {
    const turn = BUILD[this.id].stride, foot = (p: number): P2 => {
      p -= Math.floor(p);
      return p < 0.5 ? [turn / 4 - p * turn, 0] : [-turn / 4 + (p - 0.5) * turn, Math.sin((p - 0.5) * 2 * Math.PI) * 15];
    };
    const q = this.stride / turn, lift = Math.abs(Math.sin(q * 2 * Math.PI)) * 2;
    return { ...s, h: [s.h[0] + 2, s.h[1] - 2 + lift], f: foot(q), g: foot(q + 0.5) };
  }

  /** One step of the fight has passed. */
  step(f: Fig, fight: Fight): void {
    this.was = this.now;
    const paces = Math.floor((this.stride / BUILD[this.id].stride) * 2);
    if (f.state === 'walk' || f.state === 'back') this.stride += ((f.x - this.lastX) * f.face) / this.k; else this.stride = 0;
    this.trod = this.stride !== 0 && Math.floor((this.stride / BUILD[this.id].stride) * 2) !== paces;
    const [aim, k] = this.aim(f, fight);
    // Turns are taken the short way round.
    for (const key of ['w', 's'] as const) { const d = Math.round((this.pose[key] - aim[key]) / 360) * 360; if (d) this.pose = { ...this.pose, [key]: this.pose[key] - d }; }
    if (fight.stop === 0 || f.t < 3) this.pose = blend(this.pose, aim, k);
    const act = f.state === 'attack' && f.move && f.id !== 'throw' ? this.set.acts[f.id] : null;
    if (act && f.t >= f.move!.s && f.t < f.move!.s + f.move!.a && fight.stop === 0) {
      if (act.spin) this.pose.w += act.spin * 1.6;
      if (act.roll) this.pose.s -= act.roll * 1.6;
    }
    // Hair and ribbons follow a little late.
    const pull = -(f.x - this.lastX) * f.face * 5 - f.vy * 2;
    this.lastX = f.x;
    this.tailSpeed = (this.tailSpeed + (Math.max(-70, Math.min(70, pull)) - this.tail) * 0.05) * 0.84;
    this.tail += this.tailSpeed;
    this.now = this.build(f.x, f.y, f.face, this.pose);
    if (this.was.face !== this.now.face) this.was = this.now;
    const strikes = act && fight.stop === 0 && f.t >= f.move!.s - 2 && f.t < f.move!.s + f.move!.a + 2;
    const limb = /kick/i.test(f.id ?? '') || (f.id === 'lowHeavy' && !BUILD[this.id].parts.pole) ? this.foot : BUILD[this.id].parts.pole ? this.tip : this.hand;
    const at: P2 = [f.x + limb[0] * this.k * f.face, this.floor + f.y + limb[1] * this.k];
    this.sweep = strikes && this.struck ? [this.struck, at] : null;
    this.struck = strikes ? at : null;
  }

  private build(x: number, y: number, face: number, q: Pose): Frame {
    const B = BUILD[this.id], out: Frame['parts'] = {}, parts = B.parts;
    const lean = q.l * RAD, sh: P2 = [q.h[0] + Math.sin(lean) * B.torso, q.h[1] + Math.cos(lean) * B.torso];
    const put = (name: PartName, from: P2, dir: number): void => {
      const part = parts[name];
      if (!part) return;
      // `dir` is where the part points from its joint, in degrees; hanging down is -90.
      const turn = (dir + 90 - part.rest) * RAD, cx = (0.5 - part.at[0]) * part.w, cy = (part.at[1] - 0.5) * part.h;
      out[name] = [from[0] + cx * Math.cos(turn) - cy * Math.sin(turn), from[1] + cx * Math.sin(turn) + cy * Math.cos(turn), turn / RAD];
    };
    const line = (name: PartName, a: P2, b: P2): void => put(name, a, Math.atan2(b[1] - a[1], b[0] - a[0]) / RAD);
    const wide = B.shoulder;
    const nearS: P2 = [sh[0] - wide, sh[1] - 4], farS: P2 = [sh[0] + wide, sh[1] - 4];
    let hand = q.a, far = q.b;
    if (parts.pole) {
      const c = Math.cos(q.w * RAD), s = Math.sin(q.w * RAD);
      hand = joint(nearS, q.a, B.arm[0], B.arm[1], -1)[1];
      // The far hand holds the pole too, except when the near one lifts it in triumph.
      far = q.b[1] ? q.b : [hand[0] + c * 40, hand[1] + s * 40];
      // It slides through the hands rather than into the floor.
      const half = parts.pole.h / 2, under = 3 - y / this.k - (hand[1] + s * q.o - Math.abs(s) * half);
      const o = q.s || under <= 0 || Math.abs(s) < 0.05 ? q.o : Math.max(-half + 14, Math.min(half - 14, q.o + under / s));
      put('pole', [hand[0] + c * o, hand[1] + s * o], q.w - 180);
      this.tip = [hand[0] + c * (o + half), hand[1] + s * (o + half)];
    }
    for (const [n, from, to] of [['F', nearS, hand], ['B', farS, far]] as const) {
      const [elbow, end] = joint(from, to, B.arm[0], B.arm[1], -1);
      line(`arm${n}`, from, elbow); line(`fore${n}`, elbow, end);
      if (n === 'F') { this.hand = end; put('ball', end, -90); }
      // Paper sleeves hang from the elbow and trail behind the arm.
      put(`wing${n}`, elbow, Math.atan2(end[1] - elbow[1], end[0] - elbow[0]) / RAD - 52 - this.tail * 0.5);
    }
    for (const [n, dx, to] of [['F', -B.hips, q.f], ['B', B.hips, q.g]] as const) {
      const from: P2 = [q.h[0] + dx, q.h[1]], [knee, ankle] = joint(from, [to[0], to[1] + B.ankle], B.leg[0], B.leg[1], 1);
      if (n === 'F') this.foot = ankle;
      line(`thigh${n}`, from, knee); line(`shin${n}`, knee, ankle);
      const shin = Math.atan2(ankle[1] - knee[1], ankle[0] - knee[0]) / RAD + 90;
      put(`foot${n}`, ankle, -90 + (to[1] > 14 || to[1] < -10 ? shin * Math.min(1, Math.abs(to[1]) / 30) : 0));
    }
    put('body', q.h, 90 - q.l + 180);
    put('belt', q.h, -90 - q.l * 0.6);
    const neck: P2 = [sh[0] + Math.sin(lean) * B.neck, sh[1] + Math.cos(lean) * B.neck];
    const tilt = q.l * 0.35 + q.n;
    put('head', neck, 90 - tilt + 180);
    if (parts.tail) { const [u, v] = B.knot!, c = Math.cos(-tilt * RAD), s = Math.sin(-tilt * RAD); put('tail', [neck[0] + u * c - v * s, neck[1] + u * s + v * c], -90 - tilt + this.tail); }
    if (q.s) {
      const c = Math.cos(q.s * RAD), s = Math.sin(q.s * RAD);
      for (const v of Object.values(out)) { const dx = v[0] - q.h[0], dy = v[1] - q.h[1]; v[0] = q.h[0] + dx * c - dy * s; v[1] = q.h[1] + dx * s + dy * c; v[2] += q.s; }
    }
    return { x, y, face, parts: out };
  }

  /** Draw between the last two steps, so that it runs smoothly on every screen. */
  draw(part: number): void {
    const a = this.was, b = this.now, x = mix(a.x, b.x, part), y = mix(a.y, b.y, part) + this.floor, k = this.k;
    for (const [name, actor] of this.parts) {
      const p = a.parts[name]!, q = b.parts[name]!;
      let d = q[2] - p[2];
      d -= Math.round(d / 360) * 360;
      actor.x = x + mix(p[0], q[0], part) * k * b.face;
      actor.y = y + mix(p[1], q[1], part) * k;
      actor.angle = (p[2] + d * part) * b.face;
      actor.scaleX = b.face;
    }
    this.shadow.x = x; this.shadow.y = this.floor - 2;
    const s = Math.max(0.45, 1 - (y - this.floor) / 420) * k * BUILD[this.id].shade;
    this.shadow.scaleX = s; this.shadow.scaleY = s * 0.16;
  }

  show(on: boolean): void { for (const a of this.parts.values()) a.visible = on; this.shadow.visible = on; }
  /** Only the ball in the hand of the firework maker comes and goes. */
  holding(on: boolean): void { const a = this.parts.get('ball'); if (a) a.visible = on; }
}

/** The share of health left, for the bars. */
export const health = (f: Fig): [now: number, shown: number] => [f.hp / FULL_HP, f.shown / FULL_HP];
export type { Part };
