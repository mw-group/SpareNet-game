// What the planet looks like while it turns: the eaten peel, the player, bugs, beans with their tails, great ones.
import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { PICTURES, ready } from './art';
import { clamp, pic } from './kit';
import * as R from './rules';

export const MID = { x: 0, y: 118 }, LOW = 24, HIGH = 112;
const RAD = Math.PI / 180;

/** The place of things on and round the planet. The world turns so that the player stays near the top. */
export class Globe {
  cam = 0; r = 205; want = 205;
  private body: Actor; private is = ''; private whole; private meat; private out;
  constructor(private ctx: Ctx, private no: number, private name = 'planet', private cy = MID.y) {
    ready(ctx, [`fruit${no}`, `flesh${no}`]); const p = paint(ctx); this.whole = p.read(`fruit${no}`, 690, 690); this.meat = p.read(`flesh${no}`, 690, 690); this.out = { width: 690, height: 690, data: new Uint8ClampedArray(690 * 690 * 4) };
    this.peel([true]); this.body = pic(ctx, name, MID.x, cy, 5, { width: 460, height: 460 });
  }
  /** Lays the peel that is left over the flesh. The bites have wavy edges. */
  peel(list: boolean[]): void {
    const is = list.join(); if (is === this.is) return; this.is = is;
    const n = list.length, a = this.whole.data, b = this.meat.data, o = this.out.data, all = list.every(Boolean);
    if (all) o.set(a); else for (let y = 0; y < 690; y++) for (let x = 0; x < 690; x++) {
      const u = x - 344.5, v = y - 344.5, r = Math.hypot(u, v), i = (y * 690 + x) * 4, t = (((Math.atan2(u, -v) / RAD + 360) % 360) + Math.sin(r * 0.16) * 2.2) / (360 / n), piece = ((Math.floor(t) % n) + n) % n;
      const s = list[piece] && r > 120 ? a : r <= 120 && list.some(Boolean) ? a : b; o[i] = s[i]; o[i + 1] = s[i + 1]; o[i + 2] = s[i + 2]; o[i + 3] = s[i + 3];
      // The cut of the peel throws a little shade on the flesh.
      if (s === b && r > 120) { const f = t - Math.floor(t), next = Math.min(f, 1 - f) * (360 / n), near = (f < 0.5 ? list[(piece + n - 1) % n] : list[(piece + 1) % n]) ? next : 9; if (near < 1.6 || r < 125) { o[i] *= 0.72; o[i + 1] *= 0.7; o[i + 2] *= 0.74; } }
    }
    paint(this.ctx).write(this.name, this.out, { width: 460, height: 460 });
  }
  follow(a: number, dt: number): void { this.cam = R.norm(this.cam + R.gap(this.cam, a) * Math.min(1, dt * 3.2)); this.r += (this.want - this.r) * Math.min(1, dt * 2); const k = this.r / 205; this.body.angle = this.cam; this.body.scaleX = this.body.scaleY = (k * 205) / 223; }
  x(a: number, h: number): number { return MID.x + Math.sin((a - this.cam) * RAD) * (this.r + h); }
  y(a: number, h: number): number { return this.cy + Math.cos((a - this.cam) * RAD) * (this.r + h); }
  /** Sets an actor on the planet: `h` is the height of its middle over the ground. */
  set(b: Actor, a: number, h: number, lean = 0): void { b.x = this.x(a, h); b.y = this.y(a, h); b.angle = -R.gap(0, a - this.cam) + lean; }
}

const TALL: Record<R.Kind, [string, number]> = { fuzz: ['fuzz', 1.12], shield: ['shield', 1.12], flea: ['flea', 1.08], drill: ['drill', 1.12], lamp: ['lamp', 1.05], clump: ['clump', 1.05], sucker: ['sucker', 1.1], gnaw: ['gnaw', 0.92], mirror: ['mirror', 0.98], moth: ['moth', 0.92] };
export const sizeOf = (k: R.Kind): [number, number] => { const [n, s] = TALL[k], p = PICTURES[n + '0']; return [p.w * s, p.h * s]; };

export class BugView {
  readonly body: Actor; private shadow: Actor; private marks: Actor | null; private shells: Actor[] = []; private rind: Actor | null = null; private age = 0; private h = 0; private image = ''; private face = 1; private puffs: Actor[] = [];
  constructor(private ctx: Ctx, readonly b: R.Bug) {
    const [w, h] = sizeOf(b.kind); ready(ctx, [`${b.kind}0`, `${b.kind}1`]);
    this.shadow = pic(ctx, 'shadow', 0, 0, 7, { width: w * 1.05, height: 18 }); this.body = pic(ctx, `${b.kind}0`, 0, 900, R.isBoss(b.kind) ? 11 : 13 + (b.id % 20) * 0.01, { width: w, height: h });
    this.marks = b.falling > 0.5 ? pic(ctx, 'mark', 0, 0, 8, { width: w + 30, height: 34 }) : null; this.h = b.kind === 'lamp' || b.kind === 'moth' ? HIGH : h / 2;
    if (b.kind === 'gnaw') { ready(ctx, ['shell_open', 'shell_shut']); for (let i = 0; i < 3; i++) this.shells.push(pic(ctx, 'shell_shut', 0, 900, i === 1 ? 10.9 : 11.5)); }
  }
  kill(): void { for (const a of [this.body, this.shadow, this.marks, this.rind, ...this.shells, ...this.puffs]) a?.kill(); }
  /** Height of its middle over the ground, for effects. */
  get middle(): number { return this.h; }
  draw(g: Globe, w: R.World, dt: number): void {
    const b = this.b, k = b.kind, [wide, tall] = sizeOf(k); this.age += dt;
    const up = b.falling > 0 ? (b.falling / R.FALL) ** 1.4 * 420 : 0, still = b.falling > 0;
    let h = tall / 2 - 3, frame = Math.floor(this.age * 5) % 2;
    if (k === 'lamp') h = HIGH + Math.sin(this.age * 2.4 + b.id) * 5;
    if (k === 'flea') { frame = R.inFlea(b) ? 1 : 0; h += frame ? Math.sin((((b.clock % 1.6) - 0.8) / 0.8) * Math.PI) * 62 : 0; }
    if (k === 'drill') frame = R.hidden(w, b) ? 1 : 0;
    if (k === 'mirror') frame = b.bare > 0 ? 1 : 0;
    if (k === 'moth') { frame = b.fold > 0 ? 1 : 0; const to = b.lane ? HIGH + 8 : tall / 2 - 8, from = b.lane ? tall / 2 - 8 : HIGH + 8, t = b.fold > 0 ? 1 - b.fold / 0.8 : 0; h = to + (from - to) * t; }
    this.h = h; const image = k + frame; if (image !== this.image) { this.image = image; this.body.setImage(image); }
    if (b.look !== this.face) this.face += Math.sign(b.look - this.face) * Math.min(dt * 9, Math.abs(b.look - this.face));
    const q = b.hurt > 0 ? Math.sin((b.hurt / 0.25) * Math.PI) * 0.22 : 0, land = still ? 0 : Math.max(0, 0.3 - this.landed(dt)) * 0.8, fat = k === 'sucker' ? 1 + b.fat * 0.09 : 1;
    g.set(this.body, b.a, (h - tall / 2) + (tall / 2) * fat * (1 - land) + up, k === 'moth' && b.lane === 1 ? Math.sin(this.age * 3) * 5 : still ? Math.sin(this.age * 6) * 10 : 0);
    this.body.scaleX = (k === 'mirror' || k === 'moth' ? 1 : this.face || 0.1) * fat * (1 + q + land); this.body.scaleY = fat * (1 - q - land) * (k === 'moth' && !frame ? 0.94 + Math.sin(this.age * 7) * 0.06 : 1);
    g.set(this.shadow, b.a, 2); this.shadow.alpha = clamp(1 - (up + h) / 480, 0.2, 1);
    if (this.marks) { if (still) { g.set(this.marks, b.a, 10); this.marks.scaleX = 1 + Math.max(0, b.falling) * 0.5; this.marks.alpha = clamp(this.age * 4, 0, 1); } else { this.marks.kill(); this.marks = null; } }
    this.shells.forEach((s, i) => { const open = !still && R.openSide(b) === i - 1; s.setImage(open ? 'shell_open' : 'shell_shut'); const o = i - 1, sc = open ? 1.05 + Math.sin(this.age * 6) * 0.05 : 0.95; g.set(s, b.a + o * (3400 / g.r), i === 1 ? tall + 14 + up : 62 + up, o * 24); s.scaleX = s.scaleY = sc; });
    // Its bite is nearly through: a piece of peel shows over it.
    const near = b.ate / R.SPEC[k].gnaw; if (near > 0.55 && !this.rind) this.rind = pic(this.ctx, 'rind', 0, 0, 27, { width: 40, height: 42 }); if (near <= 0.55 && this.rind) { this.rind.kill(); this.rind = null; }
    if (this.rind) { g.set(this.rind, b.a, h + tall / 2 + 26 + (k === 'gnaw' ? 60 : 0)); this.rind.alpha = clamp((near - 0.55) * 4, 0, 1); this.rind.scaleX = this.rind.scaleY = 0.8 + near * 0.35; }
    // From half its strength on the moth sheds powder: beans in it show only their tails.
    if (k === 'moth' && b.hp < b.max / 2) { ready(this.ctx, ['powder']); while (this.puffs.length < 6) { const p = pic(this.ctx, 'powder', 0, 0, 21); p.alpha = 0; this.puffs.push(p); } this.puffs.forEach((p, i) => { g.set(p, b.a + 40 + i * 26, 60 + (i % 2) * 34, this.age * 12 + i * 50); p.alpha = Math.min(0.92, p.alpha + dt * 0.6); }); }
  }
  private down = 0; private landed(dt: number): number { return (this.down += dt); }
}

export class BeanView {
  private body: Actor; private tail: Actor[]; private ring: Actor; private h: number; private heat = 0;
  constructor(ctx: Ctx, readonly b: R.Bean) { this.h = b.lane ? HIGH : LOW; this.tail = Array.from({ length: 5 }, (_, i) => pic(ctx, 'tail1', 0, 900, 22 - i * 0.01, { width: 20 - i * 2.8, height: 20 - i * 2.8 })); this.body = pic(ctx, 'bean1', 0, 900, 20, { width: 58, height: 58 }); this.ring = pic(ctx, 'ring', 0, 900, 23, { width: 60, height: 60 }); this.ring.visible = false; }
  kill(): void { for (const a of [this.body, this.ring, ...this.tail]) a.kill(); }
  get height(): number { return this.h; }
  draw(g: Globe, w: R.World, dt: number): void {
    const b = this.b, heat = R.heatOf(b), to = b.lane ? HIGH : LOW; this.h += (to - this.h) * Math.min(1, dt * 9);
    if (heat !== this.heat) { this.heat = heat; this.body.setImage(`bean${heat}`); for (const t of this.tail) t.setImage(`tail${heat}`); this.body.scaleX = this.body.scaleY = 1.7; void this.body.tween({ scaleY: 1 }, 0.25, 'back'); }
    g.set(this.body, b.a, this.h); this.body.scaleX = b.dir * Math.abs(this.body.scaleY);
    this.tail.forEach((t, i) => { const back = Math.min(b.flown, 6 + i * 4.4); g.set(t, b.a - b.dir * back, this.h); t.alpha = (0.75 - i * 0.13) * (b.slow ? 0.6 : 1); });
    // A ring round what is about to arrive from behind.
    const d = R.gap(b.a, w.a) * b.dir, soon = b.lane === 0 && b.flown > 60 && d > 0 && d < 70; this.ring.visible = soon; if (soon) { g.set(this.ring, b.a, this.h); this.ring.scaleX = this.ring.scaleY = 0.75 + (d / 70) * 0.7; }
  }
}
