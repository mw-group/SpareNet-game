// The valley from the side: seven places, two yards, what grows and lies there, and the giant who walks it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { prepare } from './art';
import type { Land, Mat } from './rules';
import { hear } from './sounds';

export const NAMES = ['', 'wood', 'clay', 'stone'] as const;
export const cellX = (c: number): number => (c - 3) * 152;
const FOOT = -128, K = 0.88;
export class Giant {
  x: number;
  private body: Actor; private legs: Actor[]; private straps: Actor; private pack: Actor | null = null; private ctx: Ctx; private goal: number | null = null; private speed = 0; private done: (() => void) | null = null; private step = 0; private mood = 'giant'; private wink = 3; private beat = 0; private y: number; private k: number;
  constructor(ctx: Ctx, x: number, y = FOOT, k = 1, layer = 0) {
    this.ctx = ctx; this.x = x; this.y = y; this.k = k; prepare(ctx, ['giant', 'giant-shut', 'giant-glad', 'leg', 'strap', 'load-wood', 'load-clay', 'load-stone']);
    const s = K * k; this.legs = [-1, 1].map(() => ctx.world.spawn({ x, y, image: 'leg', size: { width: 68 * s, height: 76 * s }, layer })); this.body = ctx.world.spawn({ x, y, image: 'giant', size: { width: 250 * s, height: 330 * s }, layer: layer + 1 }); this.straps = ctx.world.spawn({ x, y, image: 'strap', size: { width: 250 * s, height: 132 * s }, layer: layer + 2 }); this.straps.visible = false; this.place();
  }
  private get mid(): number { return this.y + (30 + 165) * K * this.k; }
  private place(): void { const s = K * this.k; this.body.x = this.straps.x = this.x; this.body.y = this.mid; this.straps.y = this.mid - 44 * s; if (this.pack) { this.pack.x = this.x; this.pack.y = this.mid + 168 * s; } const go = this.goal !== null; this.legs.forEach((l, i) => { const a = this.step + i * Math.PI; l.x = this.x + (i ? 50 : -50) * s + (go ? Math.sin(a) * 20 * s : 0); l.y = this.y + 34 * s + (go ? Math.max(0, Math.cos(a)) * 13 * s : 0); }); }
  look(mood: 'giant' | 'giant-shut' | 'giant-glad'): void { this.mood = mood; this.body.setImage(mood); }
  carry(m: Mat): void { this.pack?.kill(); this.pack = null; this.straps.visible = !!m; if (m) { const s = K * this.k; this.pack = this.ctx.world.spawn({ x: this.x, y: 0, image: `load-${NAMES[m]}`, size: { width: 220 * s, height: 110 * s }, layer: this.body.layer - 1 }); } this.place(); }
  walk(x: number, seconds: number, done: () => void): void { const way = Math.abs(x - this.x); if (way < 1) { done(); return; } this.goal = x; this.speed = way / seconds; this.done = done; for (const l of this.legs) l.scaleX = Math.abs(l.scaleX) * (x < this.x ? -1 : 1); }
  update(dt: number): void {
    if (this.goal !== null) { const d = this.goal - this.x, s = Math.min(Math.abs(d), this.speed * dt); this.x += Math.sign(d) * s; this.step += dt * 8.4; const b = Math.floor(this.step / Math.PI); if (b !== this.beat) { this.beat = b; hear(this.ctx, 'step', { volume: 0.5 * Math.min(1, this.k * 1.4), rate: b % 2 ? 1 : 0.94 }); } if (Math.abs(this.goal - this.x) < 0.5) { this.x = this.goal; this.goal = null; const f = this.done; this.done = null; this.place(); f?.(); return; } this.place(); return; }
    if (this.mood === 'giant') { this.wink -= dt; if (this.wink < 0) { this.wink = 3.4 + Math.random() * 3; this.body.setImage('giant'); } else if (this.wink < 0.14) this.body.setImage('giant-shut'); }
  }
}
export class Stage {
  giant: Giant; lights: Actor[] = [];
  private ctx: Ctx; private work: Actor[] = []; private heap = [0, 0]; private white: Actor | null = null; private flakes: { a: Actor; v: number }[] = [];
  constructor(ctx: Ctx, land: Land, part: number, at: number) {
    this.ctx = ctx; const names = [...new Set(land.mats.map((m) => `site-${NAMES[m[1]]}`))]; prepare(ctx, ['valley', 'table', `work${part + 1}`, 'glow', ...names]); ctx.world.spawn({ x: 0, y: 0, image: 'valley', layer: -20 }); ctx.world.spawn({ x: 0, y: -335, image: 'table', layer: 8 });
    this.work = [-1, 1].map((s) => { const a = ctx.world.spawn({ x: s * 556, y: -16, image: `work${part + 1}`, size: { width: 176, height: 176 }, layer: -12 }); a.alpha = 0.42; return a; });
    for (const [c, m] of land.mats) ctx.world.spawn({ x: cellX(c) + (c < 3 ? -26 : c > 3 ? 26 : 0), y: 6, image: `site-${NAMES[m]}`, size: { width: 178, height: 191 }, layer: -8 });
    for (let c = 0; c < 7; c++) { const a = ctx.world.spawn({ x: cellX(c), y: FOOT + 8, image: 'glow', size: { width: 150, height: 52 }, layer: -4 }); a.visible = false; this.lights.push(a); }
    this.giant = new Giant(ctx, cellX(at));
  }
  /** How far a side has got, from 0 to 1. */
  built(side: 0 | 1, part: number): void { void this.work[side].tween({ alpha: 0.42 + 0.58 * part }, 0.5, 'out'); }
  /** Something nobody needed any more is left at the edge of the yard. */
  spare(side: 0 | 1, m: Mat): void { prepare(this.ctx, [`spare-${NAMES[m]}`]); const n = this.heap[side]++; this.ctx.world.spawn({ x: (side ? 1 : -1) * (470 - (n % 3) * 46), y: -78 - (n % 2) * 10, image: `spare-${NAMES[m]}`, size: { width: 56, height: 46 }, layer: -5 }); }
  light(cells: number[], now: number): void { this.lights.forEach((a, c) => { a.visible = cells.includes(c); a.alpha = c === now ? 1 : 0.55; a.scaleX = a.scaleY = c === now ? 1.15 : 0.9; }); }
  snow(): void { if (this.white) return; prepare(this.ctx, ['snow', 'flake']); this.white = this.ctx.world.spawn({ x: 0, y: -84, image: 'snow', layer: -6 }); this.white.alpha = 0; void this.white.tween({ alpha: 1 }, 2.5, 'out'); for (let i = 0; i < 34; i++) { const s = 8 + Math.random() * 10; this.flakes.push({ v: 16 + s * 1.6, a: this.ctx.world.spawn({ x: Math.random() * 1700 - 850, y: Math.random() * 600 - 170, image: 'flake', size: { width: s, height: s }, layer: -3 }) }); } }
  update(dt: number): void { this.giant.update(dt); for (const f of this.flakes) { f.a.y -= f.v * dt; f.a.x += f.v * 0.22 * dt; if (f.a.y < -170) { f.a.y = 500; f.a.x = Math.random() * 1700 - 850; } } }
}
