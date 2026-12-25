// Count to the Second Wave, what lies on the desk: circles, the map with its towns, the list of calls as bars of time.
import type { Actor } from '../../../engine/api/core';
import { CLAY, CREAM, FAINT, GREEN, INK, K, LAMP, mx, my, OCHRE, RED, X0, Y0 } from './art';
import { clamp, L, type Stage } from './kit';
import { hear } from './sounds';
import { HIGH, WIDE } from './waves';
import { TOWNS } from './words';

/** A straight piece whose ends can move. */
export class Stick { readonly a: Actor; constructor(s: Stage, thick: number, color: string, layer: number, alpha = 1) { this.a = s.ctx.world.spawn({ x: 0, y: 0, layer: layer, shape: { kind: 'rect', width: 100, height: thick, color: color } }); this.a.alpha = alpha; this.a.visible = false; } set(x0: number, y0: number, x1: number, y1: number): void { const d = Math.hypot(x1 - x0, y1 - y0); this.a.visible = d > 0.5; this.a.x = (x0 + x1) / 2; this.a.y = (y0 + y1) / 2; this.a.scaleX = d / 100; this.a.angle = Math.atan2(y1 - y0, x1 - x0) * 180 / Math.PI; } hide(): void { this.a.visible = false; } }
/** A circle on the map in kilometres; what would leave the map is not drawn. */
export class Ring {
  private parts: Actor[]; private n: number;
  constructor(s: Stage, n: number, thick: number, color: string, layer: number) { this.n = n; this.parts = Array.from({ length: n }, () => { const a = s.ctx.world.spawn({ x: 0, y: 0, layer: layer, shape: { kind: 'rect', width: 100, height: thick, color: color } }); a.visible = false; return a; }); }
  set(x: number, y: number, r: number, alpha = 1): void { const len = 2 * Math.PI * r * K / this.n + 1.5; this.parts.forEach((a, i) => { const t = i / this.n * Math.PI * 2, u = x + Math.cos(t) * r, v = y + Math.sin(t) * r; a.visible = r > 0.5 && alpha > 0.01 && u > -3 && v > -3 && u < WIDE + 3 && v < HIGH + 3; if (!a.visible) return; a.x = mx(u); a.y = my(v); a.angle = 90 - t * 180 / Math.PI; a.scaleX = len / 100; a.alpha = alpha; }); }
  hide(): void { for (const a of this.parts) a.visible = false; }
}
export const inMap = (x: number, y: number): boolean => x > X0 - 8 && x < X0 + WIDE * K + 8 && y < Y0 + 8 && y > Y0 - HIGH * K - 8;
export const toKm = (x: number, y: number): [number, number] => [clamp((x - X0) / K, 0, WIDE), clamp((Y0 - y) / K, 0, HIGH)];

/** The towns on the map: a house and what is made there. */
export class Towns {
  readonly house: Actor[] = []; readonly ware: Actor[] = []; private s: Stage; private at: readonly (readonly number[])[]; private wares: number[];
  constructor(s: Stage, at: readonly (readonly number[])[], wares: number[], things = false) { this.s = s; this.at = at; this.wares = wares; at.forEach((p, i) => { const x = mx(p[0]), y = my(p[1]); this.house.push(s.pic('town-1', x - 7, y, L.map + 4 - p[1] * -0.004, 0.86)); this.ware.push(s.pic(things ? 'cloth' : 'ware-' + wares[i], x + 20, y + 21, L.map + 5 + p[1] * 0.004, things ? 0.8 : 0.72)); }); }
  near(x: number, y: number): number { let b = -1, m = 40; this.at.forEach((p, i) => { const d = Math.hypot(mx(p[0]) + 4 - x, my(p[1]) + 8 - y); if (d < m) { m = d; b = i; } }); return b; }
  /** What was made there breaks, or gets wet: the house goes dark. */
  lose(i: number, name = 'shards'): void { const w = this.ware[i], h = this.house[i]; if (w.alive) { const a = this.s.pic(name, w.x, w.y - 4, w.layer, name === 'shards' ? 0.7 : 0.8); w.kill(); this.ware[i] = a; } const o = this.s.pic('town-0', h.x, h.y, h.layer, 0.86); h.kill(); this.house[i] = o; }
  save(i: number): void { const w = this.ware[i]; const t = this.s.pic('tick', w.x + 18, w.y + 16, L.map + 8, 0.1); void this.s.run(0.25, (q) => { t.scaleX = t.scaleY = 0.75 * (1 + 0.5 * Math.sin(q * Math.PI)); }); }
  nudge(i: number, k = 1): void { const a = this.ware[i], y = a.y; void this.s.run(0.4, (q) => { if (a.alive) a.y = y + Math.sin(q * Math.PI) * 9 * k; }); }
}

export const COL = 432, WID = 516, BAR0 = 366, BAR1 = 676;
/** The list of calls. Bars start one after the other in the order chosen; the red mark is when the second shake arrives. */
export class Rows {
  order: number[] = []; dl: number[] = []; readonly calls: number[]; sel = 0; live = false; now = 0;
  /** While ringing: when a call began and ended, and what came of it. */
  from: number[] = []; to: number[] = []; fate: ('' | 'call' | 'safe' | 'lost')[];
  onOrder: () => void = () => undefined; onTap: (i: number) => void = () => undefined; locked = false;
  private s: Stage; private n: number; private top: number; private pitch: number; private parts: { plate: Actor; glow: Actor; bits: Actor[]; good: Actor; late: Actor; rest: Actor; mark: Actor; dry: Actor; y: number }[] = []; private line: Actor; private grab: { i: number; y: number; y0: number; moved: boolean; id: number } | null = null; private span = 20;
  constructor(s: Stage, wares: number[], calls: number[], things = false) {
    this.s = s; this.calls = calls; this.n = calls.length; this.pitch = Math.min(78, 474 / this.n); this.top = 284; this.fate = calls.map(() => ''); const h = Math.round(this.pitch - 7), rect = (w: number, hh: number, c: string, layer: number, r = 3): Actor => s.ctx.world.spawn({ x: 0, y: 0, layer: layer, shape: { kind: 'rect', width: w, height: hh, color: c, radius: r } });
    calls.forEach((_, i) => { const name = s.pick(TOWNS[wares[i]]), z = Math.min(25, 112 / s.wide(name)), icon = s.pic(things ? 'cloth' : 'ware-' + wares[i], COL - 230, 0, L.plate + 2, Math.min(0.8, h / 78)), t = s.text(COL - 134, 0, name, z, INK, L.plate + 2); this.parts.push({ glow: rect(WID + 14, h + 10, LAMP, L.plate, 8), plate: s.sheet(COL, 0, WID, h, L.plate + 1), bits: [icon, t], rest: rect(100, h * 0.4, '#b9ac98', L.plate + 2), good: rect(100, h * 0.46, GREEN, L.plate + 3), late: rect(100, h * 0.46, CLAY, L.plate + 3), mark: rect(7, h * 0.84, RED, L.plate + 4, 3), dry: s.text((BAR0 + BAR1) / 2, 0, things ? s.say('dry') : '', 24, FAINT, L.plate + 4), y: this.slot(i) }); });
    this.line = rect(3, this.pitch * this.n, INK, L.plate + 6, 1); this.line.visible = false; this.line.y = this.slot((this.n - 1) / 2);
  }
  private slot(k: number): number { return this.top - this.pitch / 2 - k * this.pitch; }
  /** Rows as they stand: those to be rung, then the others. */
  get shown(): number[] { return [...this.order, ...this.calls.map((_, i) => i).filter((i) => !this.order.includes(i))]; }
  times(): { start: number[]; good: boolean[]; count: number } { let t = 0; const start = this.calls.map(() => 0), good = this.calls.map(() => false); let count = 0; for (const i of this.order) { start[i] = t; t += this.calls[i]; good[i] = t <= this.dl[i] && this.dl[i] < Infinity; if (good[i]) count++; } return { start: start, good: good, count: count }; }
  toggle(i: number): void { if (this.locked) return; const k = this.order.indexOf(i); if (k >= 0) this.order.splice(k, 1); else this.order.push(i); hear(this.s.ctx, k >= 0 ? 'page' : 'dial', { volume: 0.7 }); this.onOrder(); }
  shift(i: number, d: number): void { const k = this.order.indexOf(i), j = k + d; if (k < 0 || j < 0 || j >= this.order.length) return; this.order.splice(k, 1); this.order.splice(j, 0, i); hear(this.s.ctx, 'page'); this.onOrder(); }
  /** Fingers on the list; true when the finger belongs here. */
  touch(f: { id: number; x: number; y: number; down: boolean; pressed: boolean }): boolean {
    if (f.pressed && Math.abs(f.x - COL) < WID / 2 + 8 && f.y < this.top + 4 && f.y > this.top - this.pitch * this.n - 4) { const k = clamp(Math.floor((this.top - f.y) / this.pitch), 0, this.n - 1), i = this.shown[k]; if (this.live) this.onTap(i); else if (f.down) this.grab = { i: i, y: f.y, y0: f.y, moved: false, id: f.id }; else this.toggle(i); return true; }
    const g = this.grab; if (!g || g.id !== f.id) return false; if (f.down) { g.y = f.y; if (Math.abs(f.y - g.y0) > 14) g.moved = true; } else this.drop(); return true;
  }
  private drop(): void { const g = this.grab!; this.grab = null; if (this.locked) return; if (!g.moved) { this.toggle(g.i); return; } const k = clamp(Math.round((this.top - this.pitch / 2 - g.y) / this.pitch), 0, this.n - 1), had = this.order.indexOf(g.i); if (had >= 0) this.order.splice(had, 1); if (k <= this.order.length) this.order.splice(k, 0, g.i); hear(this.s.ctx, 'page'); this.onOrder(); }
  /** No row is lit any more. */
  calm(): void { for (const p of this.parts) p.glow.visible = false; }
  draw(dt: number, marks: boolean, keys: boolean): void {
    if (this.grab && !this.s.ctx.input.pointers.some((f) => f.id === this.grab!.id)) this.drop();
    const { start, good } = this.times(), shown = this.shown, most = Math.max(10, Math.min(Math.max(...this.dl.filter((v) => v < Infinity), 0) * 1.04, this.calls.reduce((a, b) => a + b, 0) * 1.05 + 2)); if (!this.live) this.span += (most - this.span) * Math.min(1, dt * 8); const px = (BAR1 - BAR0) / this.span, X = (t: number): number => BAR0 + clamp(t, 0, this.span) * px;
    const bar = (a: Actor, t0: number, t1: number, y: number, on: boolean): void => { a.visible = on && t1 > t0; if (!a.visible) return; a.x = (X(t0) + X(t1)) / 2; a.y = y; a.scaleX = Math.max(3, X(t1) - X(t0) - 2) / 100; };
    shown.forEach((i, k) => { const p = this.parts[i], g = this.grab?.i === i && this.grab.moved, q = this.order.includes(i), want = g ? this.grab!.y : this.slot(k); p.y += (want - p.y) * Math.min(1, dt * (g ? 30 : 13)); const y = p.y, fate = this.fate[i], up = g ? L.held : 0; p.plate.y = y; p.glow.y = y; p.glow.x = COL; p.glow.visible = keys && k === this.sel; p.plate.alpha = fate === 'lost' ? 0.55 : 1; for (const b of p.bits) { b.y = y + 1; b.alpha = this.live ? (fate === 'lost' ? 0.45 : 1) : q || !this.order.length ? 1 : 0.62; } void up;
      if (this.live) { const a = this.from[i], open = fate === 'call'; bar(p.rest, 0, this.calls[i], y, false); bar(p.good, a ?? 0, open ? this.now : this.to[i] ?? 0, y, a !== undefined && (open || fate === 'safe')); bar(p.late, a ?? 0, this.to[i] ?? 0, y, a !== undefined && fate === 'lost'); if (open || fate === '' && this.now < this.dl[i]) { bar(p.rest, open ? this.now : 0, (open ? a : 0) + this.calls[i], y, true); if (!open) { const w = this.calls[i]; bar(p.rest, this.now, this.now + w, y, true); } } }
      else { bar(p.rest, 0, this.calls[i], y, !q); bar(p.good, start[i], start[i] + this.calls[i], y, q && (good[i] || !marks)); bar(p.late, start[i], start[i] + this.calls[i], y, q && marks && !good[i]); p.late.alpha = 0.5; }
      p.mark.visible = marks && this.dl[i] < Infinity; if (p.mark.visible) { p.mark.x = X(Math.max(0, this.dl[i])); p.mark.y = y; } p.dry.visible = marks && this.dl[i] === Infinity; p.dry.y = y; if (p.dry.visible) { p.rest.visible = p.good.visible = p.late.visible = false; } });
    this.line.visible = this.live; this.line.x = X(this.now);
  }
}
export { CREAM, OCHRE };
