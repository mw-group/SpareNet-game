// The book on the table: the page with everything that stands on it, at any angle, and the hands that move the pieces.
import type { Actor, Ctx } from '../../../engine/api/core';
import { COL, FILES, PAL, piece, prepare, U } from './art';
import { clash, DEEP, gone, out, type Piece } from './fold';
import { hear } from './sounds';

export const CX = -70, Y0 = -92, KX = 322;
const rad = Math.PI / 180, rise = (a: number): number => Math.sin(a * rad) - 0.5 * Math.cos(a * rad);
/** Where the edge of the turning page is, and the angle that belongs to a height on the screen. */
export const edgeY = (a: number): number => Y0 + DEEP * U * rise(a);
export function angleAt(y: number): number { let lo = 0, hi = 90; for (let i = 0; i < 18; i++) { const m = (lo + hi) / 2; if (edgeY(m) < y) lo = m; else hi = m; } return (lo + hi) / 2; }
interface Stand { body: Actor; shade: Actor; img: string; /** For a picture from a file: how much it is stretched to the piece. */ fx: number; fy: number }
export class Desk {
  all: Piece[] = [];
  angle = 90;
  /** Where the book turns to by itself. */
  goal: number[] = [];
  speed = 120;
  sel = -1;
  painted = false;
  edit = true;
  /** Pencil marks of where a piece would do. */
  ghosts: { i: number; d: number; h: number }[] = [];
  onChange: () => void = () => {};
  onJam: () => void = () => {};
  /** Something written on the back page: it rises with it. */
  print: Actor | null = null;
  /** Pieces that must vanish within a stretch of the turn. */
  secret: { i: number; lo: number; hi: number } | null = null;
  /** Where it was seen to vanish last, -1 while one has not looked. */
  lost = -1;
  onLost: (a: number) => void = () => {};
  private ctx: Ctx;
  private arc: Actor;
  private eye: Actor;
  private stands: Stand[] = [];
  private back: Actor;
  private lid: Actor;
  private floor: Actor;
  private knob: Actor;
  private top: Actor;
  private foot: Actor;
  private tag: Actor | null = null;
  private tagPlate: Actor;
  private ghostActors: Actor[] = [];
  private hold: { what: 'turn' | 'd' | 'h' | 'both'; y: number; v: number; x: number; col: number } | null = null;
  private heard = 90;
  private jam = false;
  private stick = { x: 0, y: 0, t: 0 };
  constructor(ctx: Ctx) {
    this.ctx = ctx; const w = ctx.world; prepare(ctx, ['page', 'back', 'cover', 'knob', 'grab-h', 'grab-d', 'shade']); const under = w.spawn({ x: CX, y: Y0 - 3 * U - 8, image: 'cover', layer: 1 }); under.scaleY = 0.53; this.back = w.spawn({ x: CX, y: 0, image: 'back', layer: 3 }); this.floor = w.spawn({ x: CX, y: Y0 - 3 * U, image: 'page', layer: 2 }); this.lid = w.spawn({ x: CX, y: 0, image: 'cover', layer: 30 });
    w.spawn({ x: KX, y: (edgeY(0) + edgeY(90)) / 2, shape: { kind: 'rect', width: 8, height: edgeY(90) - edgeY(0), color: '#1f3640', radius: 4 }, layer: 32 }); this.knob = w.spawn({ x: KX, y: 0, image: 'knob', layer: 36 }); this.top = w.spawn({ x: 0, y: 0, image: 'grab-h', layer: 34 }); this.foot = w.spawn({ x: 0, y: 0, image: 'grab-d', layer: 34 }); this.tagPlate = w.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 112, height: 44, color: '#fffdf4', radius: 10 }, layer: 34 }); this.arc = w.spawn({ x: KX, y: 0, shape: { kind: 'rect', width: 26, height: 100, color: PAL.sun, radius: 13 }, layer: 33 }); this.eye = w.spawn({ x: KX, y: 0, shape: { kind: 'rect', width: 58, height: 8, color: PAL.coral, radius: 4 }, layer: 34 }); this.pose();
  }
  set(all: Piece[]): void { for (const s of this.stands) { s.body.kill(); s.shade.kill(); } this.stands = []; this.all = all; this.sel = this.edit && all.length ? 0 : -1; for (const p of all) this.add(p, false); this.pose(); }
  add(p: Piece, push = true): void { if (push) { this.all.push(p); this.sel = this.all.length - 1; } const wide = (p.to - p.from + 1) * COL; this.stands.push({ body: this.ctx.world.spawn({ x: 0, y: 0, image: 'page', layer: 10 }), shade: this.ctx.world.spawn({ x: 0, y: 0, image: 'shade', size: { width: wide - 20, height: 100 }, layer: 9 }), img: '', fx: 1, fy: 1 }); if (push) this.pose(); }
  remove(i: number): void { const [s] = this.stands.splice(i, 1); s.body.kill(); s.shade.kill(); this.all.splice(i, 1); this.sel = this.all.length ? Math.min(i, this.all.length - 1) : -1; this.pose(); }
  get turning(): boolean { return this.goal.length > 0; }
  xOf(p: Piece): number { return CX + ((p.from + p.to) / 2 - 1) * COL; }
  footY(p: Piece): number { return Y0 - 0.5 * p.d * U; }
  topY(p: Piece): number { return this.footY(p) + p.h * U * rise(this.angle); }
  pose(): void {
    const s = rise(this.angle), H = DEEP * U; this.back.scaleY = Math.max(0.002, s); this.back.y = Y0 + (H * s) / 2; this.back.alpha = s > 0 ? 1 : 0; this.lid.alpha = s <= 0.001 ? 1 : 0; this.lid.scaleY = Math.max(0.002, -s); this.lid.y = Y0 + (H * s) / 2; this.knob.y = edgeY(this.angle); if (this.print) { this.print.scaleY = Math.max(0.002, s); this.print.y = Y0 + 9 * U * s; this.print.alpha = s > 0 ? 1 : 0; } const z = this.secret; this.arc.alpha = z ? (this.angle >= z.lo && this.angle <= z.hi ? 1 : 0.55) : 0; if (z) { const a = edgeY(z.lo - 2.5), b = edgeY(z.hi + 2.5); this.arc.y = (a + b) / 2; this.arc.scaleY = (b - a) / 100; } this.eye.alpha = z && this.lost > 0 ? 1 : 0; this.eye.y = edgeY(this.lost);
    this.all.forEach((p, i) => { const q = this.stands[i], img = piece(this.ctx, p.id, p.to - p.from + 1, p.h, this.painted, p.tint ?? 0, p.shape); if (img !== q.img) { q.img = img; q.body.setImage(img); q.fx = q.fy = 1; if (FILES.includes(img)) { q.body.scaleX = q.body.scaleY = 1; q.fx = ((p.to - p.from + 1) * COL) / q.body.width; q.fy = (p.h * U) / q.body.height; } } const y = this.footY(p); q.body.x = this.xOf(p); q.body.scaleX = p.id === 'curtain' && p.from === 2 ? -q.fx : q.fx; q.body.scaleY = (Math.abs(s) < 0.004 ? 0.004 : s) * q.fy; q.body.y = y + (p.h * U * s) / 2; q.body.layer = 10 + p.d + (i === this.sel ? 0.4 : i * 0.02); const l = 9 + p.h * U * 0.22 + p.h * U * 0.28 * Math.max(0, Math.cos(this.angle * rad)); q.shade.x = this.xOf(p) + 8; q.shade.y = y - l / 2; q.shade.scaleY = l / 100; q.shade.alpha = s > 0 ? 1 : 0; q.shade.layer = 9.5 + p.d; });
    const p = this.edit ? this.all[this.sel] : undefined, on = p && this.angle > 80 && !this.painted; for (const a of [this.top, this.foot, this.tagPlate]) a.alpha = on ? 1 : 0; this.tag?.kill(); this.tag = null; if (p && on) { const bad = out(p) > 0 || clash(this.all, this.sel), x = this.xOf(p), wide = p.to - p.from; this.top.x = x + 46; this.top.y = Math.min(300, this.topY(p) + 24); this.foot.x = x - 46; this.foot.y = Math.max(-316, this.footY(p) - 22); const tx = x + (wide === 2 ? 190 : 62), ty = Math.max(-318, this.footY(p) - 22); this.tagPlate.x = tx; this.tagPlate.y = ty; this.tag = this.ctx.world.spawn({ x: tx, y: ty, text: { text: `${p.d} + ${p.h}`, size: 27, font: 'text', color: bad ? '#d23a24' : PAL.ink }, layer: 35 }); this.tag.angle = bad ? 7 : 0; }
    while (this.ghostActors.length) this.ghostActors.pop()!.kill(); if (on) for (const g of this.ghosts) { const q = this.all[g.i]; if (!q || (q.d === g.d && q.h === g.h)) continue; const w = (q.to - q.from + 1) * COL - 30, y = Y0 - 0.5 * g.d * U; for (const [yy, k] of [[y, 1], [y + g.h * U, 0.6]]) this.ghostActors.push(this.ctx.world.spawn({ x: this.xOf(q), y: yy, shape: { kind: 'rect', width: w * k, height: 6, color: PAL.sun, radius: 3 }, layer: 31 })); this.ghostActors.push(this.ctx.world.spawn({ x: this.xOf(q), y: y + (g.h * U) / 2, shape: { kind: 'rect', width: 4, height: g.h * U, color: '#f3bd4c99' }, layer: 31 })); }
  }
  private limit(): number { return this.all.some((p) => out(p) > 0) ? 11 : 0; }
  turnTo(a: number): void { const low = this.limit(), n = Math.max(low, Math.min(90, a)); if (a < low && !this.jam) { this.jam = true; hear(this.ctx, 'jam'); this.onJam(); } if (n > 20) this.jam = false; if (this.secret) { const g = gone(this.all, this.secret.i); if (g > 0 && g < 90 && (this.angle - g) * (n - g) <= 0 && this.lost !== g) { this.lost = g; this.onLost(g); } } if (Math.abs(n - this.heard) > 14) { hear(this.ctx, 'flip', { volume: 0.5, rate: 0.85 + Math.min(0.5, Math.abs(n - this.angle) * 0.05) }); this.heard = n; } if (n < 1 && this.angle >= 1) hear(this.ctx, 'shut'); this.angle = n; this.pose(); }
  /** Shuts the book and opens it again. */
  fold(): void { this.goal = [this.limit() ? 6 : 0, 90]; }
  private change(p: Piece, d: number, h: number): void { d = Math.max(1, Math.min(11, Math.round(d))); h = Math.max(1, Math.min(11, Math.round(h))); if (d === p.d && h === p.h) return; hear(this.ctx, h !== p.h ? 'cut' : 'slide', { rate: h !== p.h ? 0.8 + h * 0.05 : 1.2 - d * 0.04, volume: 0.6 }); p.d = d; p.h = h; this.lost = -1; this.pose(); this.onChange(); }
  next(by = 1): void { if (!this.all.length) return; this.sel = (this.sel + by + this.all.length) % this.all.length; hear(this.ctx, 'tap', { volume: 0.4 }); this.pose(); }
  /** One finger does all of it. Tells whether the press was meant for the book. */
  pointer(): boolean {
    const p = this.ctx.input.pointer; if (p.pressed) {
      this.hold = null; const near = (a: Actor, r: number): boolean => Math.hypot(p.x - a.x, p.y - a.y) < r; if (near(this.knob, 66) || Math.abs(p.x - KX) < 34) { this.hold = { what: 'turn', y: p.y - this.knob.y, v: 0, x: 0, col: 0 }; this.goal = []; return true; } if (!this.edit || this.painted) return false; const q = this.all[this.sel]; if (q && this.angle > 80) { const a = near(this.top, 48), b = near(this.foot, 48); if (a || b) { this.hold = { what: a && (!b || Math.hypot(p.x - this.top.x, p.y - this.top.y) < Math.hypot(p.x - this.foot.x, p.y - this.foot.y)) ? 'h' : 'd', y: p.y, v: a ? q.h : q.d, x: p.x, col: q.from }; if (this.hold.what === 'd') this.hold.v = q.d; return true; } }
      const list = this.all.map((v, i) => ({ v, i })).filter(({ v }) => Math.abs(p.x - this.xOf(v)) < ((v.to - v.from + 1) * COL) / 2 - 14 && p.y > this.footY(v) - 8 && p.y < Math.max(this.footY(v) + 24, this.topY(v))).sort((a, b) => b.v.d - a.v.d); if (!list.length) return false; if (this.angle < 80) { this.goal = [90]; return true; } const now = list.findIndex((l) => l.i === this.sel), one = list[(now + 1) % list.length]; if (one.i !== this.sel) { this.sel = one.i; hear(this.ctx, 'tap', { volume: 0.4 }); this.pose(); } this.hold = { what: 'both', y: p.y, v: one.v.d, x: p.x, col: one.v.from }; return true;
    }
    const h = this.hold; if (!h) return false; if (!p.down) { this.hold = null; return true; } if (h.what === 'turn') { this.turnTo(angleAt(p.y - h.y)); return true; } const q = this.all[this.sel]; if (!q) return true; if (h.what === 'h') this.change(q, q.d, h.v + (p.y - h.y) / U); else this.change(q, h.v - (p.y - h.y) / 26, q.h); return true;
  }
  /** Up and down: height; left and right: towards the spine and away from it. */
  keys(dt: number): boolean {
    const { input } = this.ctx, s = input.stick('move'), z = (v: number): number => (v > 0.5 ? 1 : v < -0.5 ? -1 : 0), x = z(s.x), y = z(s.y), k = this.stick, again = (x || y) && x === k.x && y === k.y ? ((k.t += dt), k.t > 0.42) : ((k.t = 0), x !== k.x || y !== k.y); if (again && k.t > 0.42) k.t = 0.3; k.x = x; k.y = y; const q = this.all[this.sel]; if (this.edit && q && again && (x || y)) { if (this.angle < 80) this.goal = [90]; else this.change(q, q.d + x, q.h + y); } if (input.pressed('next')) this.next(); const turn = (input.down('open') ? 1 : 0) - (input.down('shut') ? 1 : 0); if (turn) { this.goal = []; this.turnTo(this.angle + turn * dt * 70); } return !!(x || y || turn);
  }
  update(dt: number): void { if (!this.goal.length) return; const g = this.goal[0], step = this.speed * dt, d = g - this.angle; if (Math.abs(d) <= step) { this.goal.shift(); this.turnTo(g); } else this.turnTo(this.angle + Math.sign(d) * step); }
}
