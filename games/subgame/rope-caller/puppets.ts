// Eight cardboard people on a rope: legs, body, arms and head turn on their pins. And the place they stand in.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, wideOf } from './art';

export const FEET = -178, ROPE = -72;
export interface Pose { /** Leaning back, degrees. */ lean: number; /** Shoulders up, 0 to 1. */ lift: number; /** Sitting low, 0 to 1. */ low: number; face: number; /** Falls over, 0 to 1. */ fall: number; step: number }
interface Doll { legs: Actor[]; torso: Actor; arms: Actor[]; head: Actor; face: number; x: number; y: number; s: number; who: string; i: number }

const rad = Math.PI / 180;
export class Crew {
  dolls: Doll[] = []; readonly dir: number;
  /** `side` -1 stands left and pulls to the left. */
  constructor(private ctx: Ctx, side: -1 | 1, readonly who: string) {
    this.dir = side; for (let i = 7; i >= 0; i--) { const back = i % 2 === 1, s = (back ? 0.84 : 0.96) * (i === 7 ? 1.06 : 1), base = back ? 10 : 20, y = FEET + (back ? 26 : 0), g = (n: string, l: number): Actor => { const a = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, n), layer: base + l + (7 - i) * 0.1 }); a.scaleY = s; a.scaleX = s * -side * -1; return a; };
      this.dolls[i] = { legs: [g(`leg.${who}.${i}`, 0), g(`leg.${who}.${i}`, 1)], torso: g(`torso.${who}.${i}`, 2), head: g(`head.${who}.${i}.0`, 3), arms: [g(`arm.${who}.${i}`, -1), g(`arm.${who}.${i}`, 5)], face: 0, x: 106 + i * 59, y, s, who, i }; }
  }
  /** Where the head of one of them is. */
  headOf(i: number): [number, number] { const h = this.dolls[i].head; return [h.x, h.y]; }
  pose(i: number, shift: number, p: Pose): void {
    const d = this.dolls[i], { dir } = this, s = d.s, wide = wideOf(d.who, i), fall = p.fall, a = (p.lean + fall * 50) * rad, leg = 80 * s * (1 - p.low * 0.34) * (1 - fall * 0.55), fx = shift + dir * d.x, fy = d.y, hipx = fx + dir * Math.sin(a * 0.8) * leg, hipy = fy + 14 * s + Math.cos(a * 0.8) * leg, back = 98 * s * (1 + p.lift * 0.13), nx = hipx + dir * Math.sin(a) * back, ny = hipy + Math.cos(a) * back;
    d.legs.forEach((l, k) => { const footx = fx + (k ? 20 : -16) * s * (1 + p.low * 0.5) + (k ? p.step : -p.step) * 8, footy = fy + (k ? 0 : 5), dx = footx - hipx, dy = footy - hipy, len = Math.hypot(dx, dy) || 1, g = Math.atan2(dx, -dy); l.x = hipx + dx * 0.5; l.y = hipy + dy * 0.5; l.angle = (g / rad); l.scaleY = Math.max(0.4, len / (92 * 1)) ; l.scaleX = s * -dir * -1; });
    const m = -(dir * a) / rad; d.torso.x = (hipx + nx) / 2; d.torso.y = (hipy + ny) / 2; d.torso.angle = m; d.torso.scaleY = s * (1 + p.lift * 0.13); d.torso.scaleX = s * dir;
    d.head.x = nx + dir * Math.sin(a) * 44 * s - dir * (6 + p.lift * 3); d.head.y = ny + Math.cos(a) * 44 * s + p.lift * 7; d.head.angle = m * 0.55; d.head.scaleX = s * dir; d.head.scaleY = s; if (p.face !== d.face) { d.face = p.face; d.head.setImage(pic(this.ctx, `head.${d.who}.${i}.${p.face}`)); }
    d.arms.forEach((q, k) => { const sx = nx - dir * (k ? 4 : 16) * s * wide, sy = ny - (4 - p.lift * 6) * s, hx = nx - dir * (62 + k * 16) * s - dir * Math.sin(a) * 16, hy = (d.y > FEET ? ROPE + 14 : ROPE) + (k ? 2 : -2) - fall * 46, dx = hx - sx, dy = hy - sy, len = Math.hypot(dx, dy) || 1; q.x = sx + dx * 0.5; q.y = sy + dy * 0.5; q.angle = Math.atan2(dx, -dy) / rad; q.scaleX = s * dir; q.scaleY = Math.max(0.5, len / 90); });
  }
}
/** The rope with its red cloth; the colour of our half tells how much breath is left. */
export class Rope {
  private bits: { a: Actor; x: number }[] = []; private cloth: Actor;
  constructor(private ctx: Ctx) { for (let x = -780; x <= 780; x += 118) this.bits.push({ a: ctx.world.spawn({ x, y: ROPE, image: pic(ctx, 'rope.4'), layer: 18 }), x }); this.cloth = ctx.world.spawn({ x: 0, y: ROPE - 46, image: pic(ctx, 'cloth'), layer: 40 }); }
  update(shift: number, tight: number, ours: string, theirs: string, t: number): void { for (const b of this.bits) { b.a.x = b.x + shift; b.a.y = ROPE + Math.sin(b.x * 0.013 + t * 21) * 2.2 * tight - Math.cos(b.x * 0.004) * (1 - tight) * 12; const n = b.x < 0 ? ours : theirs; if (b.a.state.n !== n) { b.a.state.n = n; b.a.setImage(pic(this.ctx, n)); } } this.cloth.x = shift; this.cloth.angle = Math.sin(t * 3) * 4; }
}
/** A background that reaches the edges of every screen; `keep` is the height that stays where it was painted. */
export function cover(ctx: Ctx, name: string, keep = 0, layer = -50, wide = 1440): Actor {
  const { width, height } = ctx.screen.full, soil = name.startsWith('ground'), s = soil ? Math.max(1, (height / 2 - 137) / 235) : Math.max(1, width / wide, keep ? (height / 2 - keep) / (360 - keep) : height / 720), a = ctx.world.spawn({ x: 0, y: soil ? keep - 125 * s : keep - keep * s, image: pic(ctx, name), layer }); a.scaleY = s; if (!soil) a.scaleX = s; return a;
}
export class Ground {
  private a: Actor; constructor(ctx: Ctx, place: string) { cover(ctx, 'place.' + place, -137); this.a = cover(ctx, 'ground.' + place, -137, -20); }
  /** `x` is how far the rope has come to the left, in centimetres. */
  update(x: number, shift: number): void { this.a.x = shift + x * 4; }
}
