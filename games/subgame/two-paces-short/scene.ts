// One room from the side: wall, furniture, a figure with a lantern. The far wall stays in the dark until one is close to it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { SET, pic, sizeOf } from './art';

/** One pace on the screen. */
export const PACE = 190;
const WALL = -205, FEET = -286, STEP = 0.64, INSET = 58;
export interface Look { /** Paces that are really there. */ wide: number; /** Paces on the plan: decides what stands here. */ plan: number; kind: string; paper: number; floor: number; /** Boards on the left and the right wall. */ boards: [boolean, boolean]; /** Daylight that is left, 0 to 1. */ light: number; night?: boolean; dots?: boolean; /** At home: what the wages have repaired, and which room this is. */ home?: boolean[]; room?: number }
interface Thing { a: Actor; x: number; /** 1 stands in the room, more is nearer to us. */ k: number }

export class RoomView {
  readonly w: number; private things: Thing[] = []; private fixed: Actor[] = []; cam = 0; private want: number | null = null; fx = INSET; private to = INSET; private from = INSET; private t = 0; steps = 0; walking = false; atWall = false; private foot = 0;
  private body: Actor | null = null; private legs: Actor[] = []; private hand: Actor | null = null; private dark: Actor; private chalk: Thing[] = []; private age = 0; private face = 1; private flame: Actor | null = null; private glow: Actor; private shafts: Actor[] = [];
  constructor(readonly ctx: Ctx, readonly o: Look, readonly speed = 1) {
    this.w = o.wide * PACE; const W = this.w, full = ctx.screen.full.width; this.put('side', -60, 66, 20); const r = this.put('side', W + 60, 66, 20); r.scaleX = -1; for (const [x, l] of [[-120 - 700, 19], [W + 120 + 700, 19]]) this.add(ctx.world.spawn({ x: 0, y: 0, layer: l, shape: { kind: 'rect', width: 1402, height: 900, color: '#0d0a08' } }), x, 1);
    for (let x = 160; x < W + 160; x += 320) this.put(`paper.${o.paper}`, x, WALL + 320, 0); for (let x = 240; x < W + 240; x += 480) this.put(`floor.${o.floor}`, x, WALL - 105, 1);
    // What fits into the planned room, squeezed together with its walls.
    const list = SET[o.kind] ?? SET.store, plan = o.plan * PACE - 60, pick: string[] = []; let sum = 0; for (const n of list) { const w = sizeOf(n)[0]; if (sum + w + pick.length * 26 <= plan || !pick.length) { pick.push(n); sum += w; } } const order = list.filter((n, i) => pick.includes(n) && list.indexOf(n) === i), gap = (plan - sum) / (order.length + 1); let x = 30 + gap; const f = W / (o.plan * PACE);
    for (const n of order) { const [w, h, up] = sizeOf(n), mid = Math.min(W - w * 0.5 + 20, Math.max(w * 0.5 - 10, (x + w / 2) * f)); this.put(n, mid, up ? WALL + up - 6 : WALL - 14 + h / 2, up ? 4 : 6); x += w + gap; if (n === 'window') { const s = this.put(o.night ? 'moonlit' : 'shaft', mid + (o.night ? 30 : 130 - o.light * 130), WALL + 40, 9); s.scaleX = o.night ? 1 : 0.8 + (1 - o.light) * 0.9; s.alpha = o.night ? 0.8 : 0.35 + o.light * 0.65; this.shafts.push(s); } }
    const fixed = o.home ?? []; if (fixed[1]) for (const s of this.shafts) s.alpha = Math.min(1, s.alpha * 1.4); if (fixed[2]) { const a = this.put('fix.2', W * 0.42, WALL + 440, 8); a.scaleX = a.scaleY = 2.6; const g = this.put('glow', W * 0.42, WALL + 430, 43); g.scaleX = g.scaleY = 1.5; g.alpha = o.night ? 0.25 : 0.7; } if (fixed[4] && o.kind === 'kitchen') { const g = this.put('glow', W * 0.22, WALL + 130, 43); g.alpha = 0.8; } if (fixed[5] && o.room === 6) { const d = this.put('fix.5', W - 130, WALL + 210, 5); d.scaleX = 3.4; d.scaleY = 4.6; } if (fixed[0] && o.room === 0) { const d = this.put('door', 150, WALL + 258, 5); void d; }
    if (!o.night) this.put('line', 16, FEET - 2, 12); o.boards.forEach((b, i) => { if (b) { const a = this.put('boards', i ? W - 22 : 22, WALL + 190, 22); a.scaleX = i ? -1 : 1; } });
    const tint = this.flat(o.night ? '#101a2c' : o.light < 0.25 ? '#6a3414' : '#1a120a', o.night ? 0.62 : o.light < 0.25 ? 0.3 : (1 - o.light) * 0.3, 40); void tint; this.glow = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'glow'), layer: 42 }); this.dark = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'dark'), layer: 44 }); this.fixed.push(this.glow, this.dark); this.dark.scaleX = this.dark.scaleY = 1; const v = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'veil'), layer: 46 }); v.scaleX = full / 1600; v.scaleY = 720 / 900; this.fixed.push(v);
    if (o.night) { const m = W / 2; this.put('sleeper', m, FEET + 30, 30); this.put('candle', m - 300 > 40 ? m - 290 : m + 270 < W - 30 ? m + 270 : m, FEET - 4, 31); const c = this.things[this.things.length - 1]; this.flame = this.put('flame', c.x, FEET + 46, 32); this.fx = m; this.cam = m; this.glow.scaleX = this.glow.scaleY = 2.2; this.dark.scaleX = this.dark.scaleY = 1.25; }
    else { this.legs = [0, 1].map((i) => ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'leg'), layer: 28 + i })); this.body = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'body'), layer: 30 }); this.fixed.push(...this.legs, this.body); this.cam = this.fx + 250; }
    this.lay();
  }
  private put(name: string, x: number, y: number, layer: number): Actor { const a = this.ctx.world.spawn({ x: 0, y, image: pic(this.ctx, name), layer }); this.add(a, x, 1); return a; }
  private add(a: Actor, x: number, k: number): Thing { const t = { a, x, k }; this.things.push(t); return t; }
  private flat(color: string, alpha: number, layer: number): Actor { const f = this.ctx.screen.full, a = this.ctx.world.spawn({ x: 0, y: 0, layer, shape: { kind: 'rect', width: f.width + 20, height: f.height + 20, color } }); a.alpha = alpha; this.fixed.push(a); return a; }
  /** Stands at one wall, as for knocking and nailing. */
  stand(right: boolean, gap = INSET): void { this.face = right ? 1 : -1; this.fx = right ? this.w - gap : gap; this.cam = this.fx - this.face * 260; this.reach(true); this.lay(); }
  private reach(on: boolean): void { this.hand?.kill(); this.hand = null; if (on) { this.hand = this.ctx.world.spawn({ x: 0, y: 0, image: pic(this.ctx, 'hand'), layer: 31 }); this.hand.scaleX = this.face; } }
  /** The hand goes to the wall and back once. */
  tapWall(): void { const h = this.hand; if (h) { h.state.t = 0.22; } }
  hold(image: string): void { this.reach(false); this.hand = this.ctx.world.spawn({ x: 0, y: 0, image: pic(this.ctx, image), layer: 31 }); this.hand.scaleX = this.face; }
  board(right: boolean): void { const a = this.put('boards', right ? this.w - 22 : 22, WALL + 190, 22); a.scaleX = right ? -1 : 1; a.alpha = 0; void a.tween({ alpha: 1 }, 0.12); this.lay(); }
  get real(): number { return this.o.wide; }
  /** Walks while `go` is held; a pace that has begun is finished. */
  walk(dt: number, go: boolean): 'step' | 'wall' | null {
    if (this.atWall) return null; if (!this.walking) { if (!go) return null; this.walking = true; this.t = 0; this.from = this.fx; const span = (this.w - INSET * 2) / this.o.wide; this.to = INSET + span * (this.steps + 1); }
    this.t += (dt / STEP) * this.speed; if (this.t < 1) { const q = this.t; this.fx = this.from + (this.to - this.from) * (q * 0.7 + 0.3 * q * q * (3 - 2 * q)); return null; }
    this.fx = this.to; this.steps++; this.walking = false; this.foot ^= 1; this.dot(this.fx - 26); if (this.steps >= this.o.wide) { this.atWall = true; this.reach(true); return 'wall'; } return 'step';
  }
  private dot(x: number): void { const a = this.put('chalk', x, FEET - 6 - this.foot * 9, 12); this.chalk.push(this.things[this.things.length - 1]); if (this.o.dots) return; if (this.chalk.length > 3) { const old = this.chalk.shift()!; void old.a.tween({ alpha: 0 }, 0.7); } void a; }
  look(x: number | null): void { this.want = x; }
  /** The wallpaper comes out by the breadth of a hand. */
  bulge(right: boolean): void { const a = this.put('bulge', right ? this.w - 150 : 150, WALL + 260, 7); a.alpha = 0; a.scaleX = 0.5 * (right ? -1 : 1); a.scaleY = 0.8; void a.tween({ alpha: 1, scaleX: right ? -1.1 : 1.1, scaleY: 1.05 }, 3.4, 'in-out'); this.lay(); }
  seam(side: 'left' | 'right' | 'across'): Actor { const a = this.put('seam', side === 'left' ? 26 : side === 'right' ? this.w - 26 : this.w / 2, side === 'across' ? FEET - 50 : WALL + 130, 45); a.alpha = 0; if (side === 'across') { a.scaleX = 4.4; a.scaleY = 0.22; } this.lay(); return a; }
  snuff(): void { if (!this.flame) return; const f = this.flame; this.flame = null; void f.tween({ alpha: 0, scaleY: 0.3 }, 0.5); const t = this.things.find((q) => q.a === f)!, s = this.put('puff', t.x, FEET + 96, 32); s.alpha = 0; void s.tween({ alpha: 0.9, y: FEET + 140 }, 0.9).then(() => { if (s.alive) void s.tween({ alpha: 0, y: FEET + 190 }, 1.4); }); void this.glow.tween({ alpha: 0 }, 0.6); void this.dark.tween({ scaleX: 0.9, scaleY: 0.9 }, 1.2); this.lay(); }
  /** The room as it should be: light comes back. */
  open(): void { void this.dark.tween({ alpha: 0 }, 1.6); const a = this.flat('#ffe2ac', 0, 43); void a.tween({ alpha: 0.2 }, 1.8); }
  update(dt: number): void {
    this.age += dt; const aim = this.want ?? (this.o.night ? this.cam : this.hand && !this.atWall ? this.cam : Math.max(this.fx - 260, Math.min(this.fx + 250, this.w - 330))); this.cam += (aim - this.cam) * Math.min(1, dt * (this.o.night ? 1.6 : 5)); if (this.hand && this.hand.state.t) this.hand.state.t = Math.max(0, (this.hand.state.t as number) - dt); this.lay();
  }
  private lay(): void {
    if (!this.things.length) return;
    const c = this.cam; for (const t of this.things) if (t.a.alive) t.a.x = (t.x - c) * t.k; const x = this.fx - c, breath = Math.sin(this.age * 2) * 1.2;
    if (this.body) {
      const q = this.walking ? this.t : 0, s = this.foot ? 1 : -1, swing = this.walking ? Math.cos(q * Math.PI) * 25 * s : this.steps ? 3 * s : 3, hip = FEET + 220 + (this.walking ? Math.sin(q * Math.PI) * 5 : 0); this.body.x = x; this.body.y = hip + 62 + breath * 0.5; this.body.scaleX = this.face;
      this.legs.forEach((l, i) => { const a = (i ? -swing : swing) * this.face, r = (a * Math.PI) / 180; l.angle = a; l.scaleX = this.face; l.x = x - 4 * this.face + Math.sin(r) * 108; l.y = hip + 6 - Math.cos(r) * 108; });
      if (this.hand) { const k = this.hand.state.t ? Math.sin(((this.hand.state.t as number) / 0.22) * Math.PI) : 0; this.hand.x = x + this.face * (24 + (k ? -14 * k : 0) + 8); this.hand.y = hip + 128 + k * 6; this.hand.angle = 12 * this.face + k * 26 * this.face; }
      this.glow.x = x + 94 * this.face; this.glow.y = hip + 20;
    } else { this.glow.x = (this.flame ? this.things.find((t) => t.a === this.flame)!.x : this.fx) - c; this.glow.y = FEET + 60; if (this.flame) { this.flame.scaleX = 1 + Math.sin(this.age * 7) * 0.05; this.flame.scaleY = 1 + Math.sin(this.age * 5.3 + 1) * 0.06; } }
    this.dark.x = this.o.night ? this.glow.x * 0.5 : x + 60 * this.face; this.dark.y = this.o.night ? -60 : -40;
  }
  kill(): void { for (const t of this.things) t.a.kill(); for (const a of this.fixed) a.kill(); this.hand?.kill(); this.things = []; this.fixed = []; }
}
