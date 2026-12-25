// A climber as pieces of veneer on rubber limbs. Hands are where the rules say; everything else hangs from them.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pic } from './art';

export const U = 170;
/** Where the wall is on the screen: metres to units, with the camera and the zoom. */
export class View { z = 1; cam = 0; mid = 0; to(x: number, y: number): [number, number] { return [x * U * this.z, (y - this.cam) * U * this.z + this.mid]; } from(x: number, y: number): [number, number] { return [x / (U * this.z), (y - this.mid) / (U * this.z) + this.cam]; } }
type P = [number, number];

export class Body {
  private a: Record<string, Actor> = {}; readonly hand: [P, P]; private to: [P, P]; private from: [P, P]; private t: [number, number] = [1, 1]; private long = 0.42; private sx: number; private sy: number; private vx = 0; private vy = 0; private feet: [P, P]; private age = 0; private hx = 0;
  mood = 0; private shown = -1; power = 1; look: P | null = null; float: 0 | 1 | -1 = -1; roof = false; glad = false;
  constructor(ctx: Ctx, readonly who: number, hands: [P, P], layer: number, seed = 0) {
    this.hand = [[...hands[0]], [...hands[1]]]; this.to = [[...hands[0]], [...hands[1]]]; this.from = [[...hands[0]], [...hands[1]]]; [this.sx, this.sy] = this.rest(); this.hx = this.sx; this.feet = [[this.sx - 0.24, this.sy - 1.05], [this.sx + 0.24, this.sy - 1.05]]; this.age = seed; const add = (k: string, name: string, l: number): void => { this.a[k] = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, name), layer: layer + l }); };
    for (const s of ['0', '1']) { add('thigh' + s, `leg.${who}`, 0); add('shin' + s, `leg.${who}`, 0.1); add('shoe' + s, `shoe.${who}`, 0.2); add('arm' + s, `arm.${who}`, 0.8); add('fore' + s, `fore.${who}`, 0.7); add('fist' + s, `fist.${who}`, 3); } add('torso', `torso.${who}`, 1); add('head', `head.${who}`, 2); add('blush', 'blush', 2.1); add('mouth', 'mouth.0', 2.2); add('eye0', 'pupil', 2.2); add('eye1', 'pupil', 2.2);
    this.setMouth = (n) => { if (n !== this.shown) { this.shown = n; this.a.mouth.setImage(pic(ctx, `mouth.${n}`)); } };
  }
  private setMouth: (n: number) => void;
  private rest(): P { const [a, b] = this.hand; return [(a[0] + b[0]) / 2, Math.min(a[1], b[1]) * 0.7 + Math.max(a[1], b[1]) * 0.3 - 0.44]; }
  /** Sends a hand on its way. */
  grab(i: 0 | 1, x: number, y: number, seconds = 0.42): void { this.from[i] = [...this.hand[i]]; this.to[i] = [x, y]; this.t[i] = 0; this.long = seconds; }
  get busy(): boolean { return this.t[0] < 1 || this.t[1] < 1; }
  get head(): P { return [this.sx, this.sy + 0.3]; }
  drag(i: 0 | 1, x: number, y: number): void { this.hand[i] = [x, y]; this.to[i] = [x, y]; this.t[i] = 1; }
  update(dt: number, v: View): void {
    this.age += dt; for (const i of [0, 1] as const) if (this.t[i] < 1) { this.t[i] = Math.min(1, this.t[i] + dt / this.long); const u = this.t[i], e = u * u * (3 - 2 * u), hop = Math.sin(Math.PI * u) * 0.08; this.hand[i] = [this.from[i][0] + (this.to[i][0] - this.from[i][0]) * e, this.from[i][1] + (this.to[i][1] - this.from[i][1]) * e + hop]; }
    const [tx, ty] = this.rest(), sway = Math.sin(this.age * 1.3) * 0.012, h = Math.min(dt, 0.034); this.vx += ((tx + sway - this.sx) * 70 - this.vx * 11) * h; this.vy += ((ty - this.sy) * 70 - this.vy * 11) * h; this.sx += this.vx * h; this.sy += this.vy * h; this.hx += (this.sx - this.vx * 0.05 - this.hx) * Math.min(1, dt * 9);
    const z = v.z, U1 = U * z, hipX = this.hx + (this.roof ? Math.sin(this.age * 2.2) * 0.07 : 0), hipY = this.sy - 0.5, put = (k: string, x: number, y: number, s = 1, an = 0): Actor => { const a = this.a[k], [px, py] = v.to(x, y); a.x = px; a.y = py; a.scaleX = a.scaleY = s * z; a.angle = an; return a; };
    const seg = (k: string, a: P, b: P, thick: number): void => { const [x, y] = v.to((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), dx = b[0] - a[0], dy = b[1] - a[1], q = this.a[k]; q.x = x; q.y = y; q.scaleX = (Math.hypot(dx, dy) * U1) / 100; q.scaleY = thick * z; q.angle = (Math.atan2(dy, dx) * 180) / Math.PI; };
    const bend = (a: P, b: P, l: number, side: number): P => { const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 0.01, m = d / 2, out = Math.sqrt(Math.max(0.0016, l * l - m * m)); return [(a[0] + b[0]) / 2 - (dy / d) * out * side, (a[1] + b[1]) / 2 + (dx / d) * out * side]; };
    for (const i of [0, 1] as const) {
      const s = i ? 1 : -1, sh: P = [this.sx + s * 0.17, this.sy + 0.06], el = bend(sh, this.hand[i], 0.36, s); seg('arm' + i, sh, el, 1); seg('fore' + i, el, this.hand[i], 1); const f = put('fist' + i, this.hand[i][0], this.hand[i][1] - 0.03, 1); f.scaleX *= i ? -1 : 1; f.angle = Math.max(-28, Math.min(28, (sh[0] - this.hand[i][0]) * -26));
      const hip: P = [hipX + s * 0.1, hipY + 0.06], goal: P = this.roof ? [hipX + s * 0.13 + Math.sin(this.age * 2.2 + i) * 0.08, hipY - 0.66] : [hipX + s * 0.27, hipY - 0.5 - (i ? 0.1 : 0)], far = Math.hypot(goal[0] - this.feet[i][0], goal[1] - this.feet[i][1]), sp = this.roof ? 6 : far > 0.2 ? 9 : 2; this.feet[i][0] += (goal[0] - this.feet[i][0]) * Math.min(1, dt * sp); this.feet[i][1] += (goal[1] - this.feet[i][1]) * Math.min(1, dt * sp); const kn = bend(hip, this.feet[i], 0.36, s); seg('thigh' + i, hip, kn, 0.95); seg('shin' + i, kn, this.feet[i], 0.85); const o = put('shoe' + i, this.feet[i][0] + s * 0.05, this.feet[i][1] - 0.03, 0.95); o.scaleX *= s;
    }
    const tilt = Math.max(-16, Math.min(16, (this.sx - hipX) * -60)), breathe = 1 + Math.sin(this.age * (this.power < 0.25 ? 7 : 2.4)) * (this.power < 0.25 ? 0.03 : 0.012); const t = put('torso', (this.sx + hipX) / 2, this.sy - 0.18, 0.95, tilt); t.scaleY *= breathe; const hd = this.head, ha = Math.max(-12, Math.min(12, this.vx * -7)); put('head', hd[0], hd[1], 1, ha);
    const bl = put('blush', hd[0], hd[1] - 0.05, 1, ha); bl.alpha = Math.max(0, Math.min(0.95, (0.55 - this.power) * 2)); const m = this.busy && this.long > 0.5 ? 3 : this.mood || this.glad ? 2 : this.power < 0.3 ? 1 : 0; this.setMouth(m); put('mouth', hd[0], hd[1] - 0.135, 1, ha);
    let ex = 0, ey = 0; if (this.look) { const dx = this.look[0] - hd[0], dy = this.look[1] - hd[1], d = Math.hypot(dx, dy) || 1; ex = (dx / d) * 0.024; ey = (dy / d) * 0.026; } for (const i of [0, 1]) put('eye' + i, hd[0] + (i ? 1 : -1) * 0.0765 + ex, hd[1] + 0.006 + ey, 1);
  }
  show(alpha: number): void { for (const k in this.a) if (k !== 'blush') this.a[k].alpha = alpha; }
  kill(): void { for (const k in this.a) this.a[k].kill(); }
}
