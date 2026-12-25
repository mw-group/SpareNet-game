// Things in a shell and beside it: dragging, tapping, turning, and the same with keys or a gamepad.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CELL, pic, sizeOf } from './art';
import { INK, LABEL, TINT } from './look';
import { fits, isCell, near, over, turned, turns, thing, worth, type Kind, type Put, type Shell } from './rules';
import { sk, write } from './ui';

export interface Loose { id: string; x: number; y: number; scale: number; turn: number; tag: string }
export interface Press { x: number; y: number; w: number; h: number; label: string; style: string; fn: () => void; size?: number; icon?: string }
export interface Hooks {
  /** A thing was put into the shell, or turned or moved in it. */
  place(id: string, p: Put, from: string): void;
  /** A thing was let go somewhere else. */
  away(id: string, x: number, y: number, from: string): void;
  /** A thing beside the shell was tapped. */
  tap(id: string, tag: string): void;
  tell(what: 'full' | 'turn'): void;
}
interface Held { id: string; from: string; turn: number; sx: number; sy: number; moved: boolean; keys: boolean; gx: number; gy: number; actor: Actor; was: Put | null; scale: number; ox: number; oy: number }

export class Board {
  puts: Put[] = []; loose: Loose[] = []; kind: Kind = 0; busy = false; private things = new Map<string, Actor>(); private rest: Actor[] = []; private ghost: Actor[] = []; private held: Held | null = null;
  private buttons: Press[] = []; private pressed: { kill(): void }[] = []; private mark: { kill(): void } | null = null; private at: [number, number] = [0, 0]; private stick = true; private glow: string | null = null; private age = 0; private shine: Actor | null = null;
  constructor(private ctx: Ctx, readonly shell: Shell, readonly cx: number, readonly cy: number, readonly c: number, private hooks: Hooks, private badges = true) {}
  get holding(): boolean { return this.held !== null; }
  /** Middle of a cell on the screen. */
  cell(x: number, y: number): [number, number] { const g = this.shell.grid; return [this.cx + (x - g[0].length / 2 + 0.5) * this.c, this.cy - (y - g.length / 2 + 0.5) * this.c]; }
  middle(p: Put): [number, number] { const o = over(p), xs = o.map((q) => q[0]), ys = o.map((q) => q[1]), a = this.cell(Math.min(...xs), Math.min(...ys)), b = this.cell(Math.max(...xs), Math.max(...ys)); return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; }
  private toCell(x: number, y: number): [number, number] { const g = this.shell.grid; return [(x - this.cx) / this.c + g[0].length / 2 - 0.5, (this.cy - y) / this.c + g.length / 2 - 0.5]; }
  actor(id: string): Actor | undefined { return this.things.get(id); }

  draw(pop = ''): void {
    const { ctx } = this; for (const a of [...this.things.values(), ...this.rest]) a.kill(); this.things.clear(); this.rest = [];
    const w = new Map(worth(this.shell, this.puts, this.kind).map((q) => [q.id, q]));
    const bed = this.puts.find((p) => p.id === 'bed'); if (bed && this.badges) { const o = over(bed), full = new Set(o.map((q) => q.join())); for (const [x, y] of o) for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = [x + a, y + b].join(); if (full.has(k) || !isCell(this.shell, x + a, y + b)) continue; full.add(k); const [px, py] = this.cell(x + a, y + b), r = ctx.world.spawn({ x: px, y: py, layer: 3, shape: { kind: 'rect', width: this.c - 8, height: this.c - 8, color: '#ffc85a', radius: 14 } }); r.alpha = 0.5; this.rest.push(r); } }
    for (const p of this.puts) {
      const [x, y] = this.middle(p), a = ctx.world.spawn({ x, y, image: pic(ctx, p.id), layer: 10 }), s = this.c / CELL; a.scaleX = a.scaleY = s; a.angle = -90 * p.turn; this.things.set(p.id, a); if (pop === p.id) { a.scaleX = a.scaleY = s * 1.14; void a.tween({ scaleX: s, scaleY: s }, 0.22, 'back'); }
      const v = w.get(p.id); if (!v || !this.badges || !v.pts) continue; const o = over(p), low = o.reduce((m, q) => (q[1] * 9 + q[0] > m[1] * 9 + m[0] ? q : m)), [bx, by] = this.cell(low[0], low[1]), k = this.c * 0.3;
      const r = ctx.world.spawn({ x: bx + k, y: by - k, layer: 14, shape: { kind: 'circle', radius: v.twice ? 19 : 16, color: v.twice ? '#fff6d0' : '#fff6e8' } }), e = ctx.world.spawn({ x: bx + k, y: by - k, layer: 13, shape: { kind: 'circle', radius: v.twice ? 23 : 18, color: TINT[this.kind] } }); this.rest.push(r, e, write(ctx, bx + k, by - k + 1, String(v.pts), v.twice ? 27 : 24, INK, 15));
      if (pop === p.id && v.twice) { const b = ctx.world.spawn({ x, y, image: pic(ctx, 'warm'), layer: 12 }); b.scaleX = b.scaleY = 0.6; void b.tween({ scaleX: 2.4, scaleY: 2.4, alpha: 0 }, 0.5, 'out').then(() => b.kill()); }
    }
    for (const l of this.loose) { const a = ctx.world.spawn({ x: l.x, y: l.y, image: pic(ctx, l.id), layer: 24 }); a.scaleX = a.scaleY = l.scale; a.angle = -90 * l.turn; this.things.set(l.id, a); }
    if (this.glow) this.warn(this.glow); this.point();
  }
  /** The thing the next tide would take shines wet. */
  warn(id: string | null): void { this.glow = id; this.shine?.kill(); this.shine = null; const p = this.puts.find((q) => q.id === id); if (!p) return; const [x, y] = this.middle(p); this.shine = this.ctx.world.spawn({ x, y, image: pic(this.ctx, 'glint'), layer: 11 }); this.shine.scaleX = this.shine.scaleY = 1.5; }

  buttonsAre(list: Press[]): void {
    const { ctx } = this; for (const a of this.pressed) a.kill(); this.pressed = []; this.buttons = list;
    for (const b of list) { const a = sk.panel({ x: b.x, y: b.y, width: b.w, height: b.h, style: b.style, layer: 30 }), i = b.icon ? 24 : 0; a.onTap(() => { if (!this.busy && !this.held?.moved) { ctx.audio.play('tap', { volume: 0.6 }); b.fn(); } }); this.pressed.push(a); if (b.icon) { const q = ctx.world.spawn({ x: b.x - b.w / 2 + 36, y: b.y + 2, image: pic(ctx, b.icon), layer: 32 }); this.pressed.push(q); } if (b.label) this.pressed.push(write(ctx, b.x + i, b.y + 2, b.label, b.size ?? 30, LABEL[b.style] ?? INK, 32, { room: b.w - 26 - i * 2 })); }
    this.point();
  }

  // ───────── Holding ─────────
  private lift(id: string, from: string, x: number, y: number, keys: boolean): void {
    const was = this.puts.find((p) => p.id === id) ?? null, l = this.loose.find((q) => q.id === id), a = this.things.get(id)!; a.layer = 60; const turn = was ? was.turn : (l?.turn ?? 0), [cx, cy] = [a.x, a.y];
    this.held = { id, from, turn, sx: x, sy: y, moved: keys, keys, gx: was?.x ?? 0, gy: was?.y ?? 0, actor: a, was, scale: a.scaleX, ox: cx - x, oy: cy - y };
    if (keys) { if (!was) { const p = this.any(id, turn); if (p) { this.held.gx = p.x; this.held.gy = p.y; this.held.turn = p.turn; } } a.scaleX = a.scaleY = (this.c / CELL) * 1.06; this.ctx.audio.play('lift', { volume: 0.6 }); this.follow(); }
  }
  /** Some place where a thing would fit, turning it if need be. */
  any(id: string, turn = 0): Put | null { for (let k = 0; k < turns(id); k++) { const g = this.shell.grid, p = near(this.shell, this.puts, { id, x: (g[0].length - 1) / 2, y: (g.length - 1) / 2, turn: (turn + k) % 4 }, 9); if (p) return p; } return null; }
  private wish(): Put | null {
    const h = this.held!; if (h.keys) { const p = { id: h.id, x: h.gx, y: h.gy, turn: h.turn }; return fits(this.shell, this.puts, p) ? p : null; }
    const c = turned(thing(h.id).cells, h.turn), w = Math.max(...c.map((q) => q[0])), t = Math.max(...c.map((q) => q[1])), [x, y] = this.toCell(h.actor.x, h.actor.y); return near(this.shell, this.puts, { id: h.id, x: x - w / 2, y: y - t / 2, turn: h.turn }, 1.05);
  }
  private follow(): void {
    const h = this.held!; for (const a of this.ghost) a.kill(); this.ghost = []; h.actor.angle = -90 * h.turn; if (h.keys) { const p = { id: h.id, x: h.gx, y: h.gy, turn: h.turn }, [x, y] = this.middle(p); h.actor.x = x; h.actor.y = y + 12; }
    const p = this.wish(), cells = p ? over(p) : h.keys ? over({ id: h.id, x: h.gx, y: h.gy, turn: h.turn }) : []; for (const [x, y] of cells) { const [px, py] = this.cell(x, y), a = this.ctx.world.spawn({ x: px, y: py, layer: 8, shape: { kind: 'rect', width: this.c - 6, height: this.c - 6, color: p ? '#7fe0c0' : '#e0705a', radius: 13 } }); a.alpha = 0.6; this.ghost.push(a); } h.actor.alpha = p || !h.keys ? 1 : 0.75;
  }
  private end(): Held { const h = this.held!; this.held = null; for (const a of this.ghost) a.kill(); this.ghost = []; return h; }
  drop(): void {
    const p = this.wish(), h = this.end(), { x, y } = h.actor; if (p) { this.ctx.audio.play('put' + thing(h.id).size); this.hooks.place(h.id, p, h.from); return; }
    const g = this.shell.grid, inside = Math.abs(x - this.cx) < (g[0].length * this.c) / 2 && Math.abs(y - this.cy) < (g.length * this.c) / 2; if (inside || h.keys) { this.ctx.audio.play('no', { volume: 0.5 }); this.hooks.tell('full'); this.draw(); } else this.hooks.away(h.id, x, y, h.from);
  }
  private turn(p: Put): void { const n = turns(p.id); if (n < 2) { const a = this.things.get(p.id); if (a) { const s = a.scaleX; void a.tween({ scaleX: s * 1.1, scaleY: s * 0.92 }, 0.08).then(() => { if (a.alive) void a.tween({ scaleX: s, scaleY: s }, 0.16, 'back'); }); } return; }
    for (let k = 1; k < 4; k++) { const q = near(this.shell, this.puts, { ...p, turn: (p.turn + k) % 4 }, 1.5); if (q) { this.ctx.audio.play('turn', { volume: 0.7 }); this.hooks.place(p.id, q, 'in'); return; } } this.ctx.audio.play('no', { volume: 0.5 }); this.hooks.tell('turn'); }

  // ───────── Input ─────────
  private under(x: number, y: number): [string, string] | null {
    let best: Loose | null = null, least = 46; for (const l of this.loose) { const c = turned(thing(l.id).cells, l.turn), k = CELL * l.scale, w = Math.max(...c.map((q) => q[0])), t = Math.max(...c.map((q) => q[1])); for (const q of c) { const d = Math.hypot(l.x + (q[0] - w / 2) * k - x, l.y - (q[1] - t / 2) * k - y) - k * 0.4; if (d < least) { least = d; best = l; } } } if (best) return [best.id, best.tag];
    const [cx, cy] = this.toCell(x, y).map(Math.round), p = this.puts.find((q) => over(q).some((o) => o[0] === cx && o[1] === cy)); return p ? [p.id, 'in'] : null;
  }
  private spots(): { x: number; y: number; w: number; h: number; fn: () => void }[] {
    return [...this.puts.map((p) => { const [x, y] = this.middle(p), o = over(p), w = (Math.max(...o.map((q) => q[0])) - Math.min(...o.map((q) => q[0])) + 1) * this.c, h = (Math.max(...o.map((q) => q[1])) - Math.min(...o.map((q) => q[1])) + 1) * this.c; return { x, y, w, h, fn: () => this.lift(p.id, 'in', x, y, true) }; }),
      ...this.loose.map((l) => { const [w, h] = sizeOf(l.id), k = CELL * l.scale, s = l.turn % 2; return { x: l.x, y: l.y, w: (s ? h : w) * k + 16, h: (s ? w : h) * k + 16, fn: () => this.lift(l.id, l.tag, l.x, l.y, true) }; }), ...this.buttons.map((b) => ({ x: b.x, y: b.y, w: b.w + 8, h: b.h + 8, fn: b.fn }))];
  }
  private point(): void { if (!this.mark) return; this.mark.kill(); this.mark = null; if (!this.held) this.show(); }
  show(): void { if (this.ctx.input.device === 'touch') return; const s = this.spots(); if (!s.length) return; const b = s.sort((a, c) => Math.hypot(a.x - this.at[0], a.y - this.at[1]) - Math.hypot(c.x - this.at[0], c.y - this.at[1]))[0]; this.at = [b.x, b.y]; this.mark?.kill(); this.mark = this.frame(b.x, b.y, b.w + 8, b.h + 8); }
  private frame(x: number, y: number, w: number, h: number): { kill(): void } {
    const list = [[x, y + h / 2, w + 12, 8], [x, y - h / 2, w + 12, 8], [x - w / 2, y, 8, h], [x + w / 2, y, 8, h]].flatMap(([a, c, p, q]) => [[4, '#a63d28', 39], [0, '#fff6c8', 40]].map(([m, color, layer]) => this.ctx.world.spawn({ x: a, y: c, layer: layer as number, shape: { kind: 'rect', width: p + (m as number), height: q + (m as number), color: color as string, radius: 5 } })));
    return { kill: () => { for (const a of list) a.kill(); } };
  }
  /** Where the keyboard's mark should stand next. */
  aim(x: number, y: number): void { this.at = [x, y]; if (this.mark) this.show(); }
  update(dt: number): void {
    this.age += dt; const { input } = this.ctx, q = input.pointer; if (this.shine) this.shine.alpha = 0.5 + 0.35 * Math.sin(this.age * 3); if (this.busy) return;
    const h = this.held;
    if (h && !h.keys) {
      if (q.down) { const up = input.device === 'touch' ? 105 : 0; if (!h.moved && Math.hypot(q.x - h.sx, q.y - h.sy) > 14) { h.moved = true; this.ctx.audio.play('lift', { volume: 0.6 }); h.actor.scaleX = h.actor.scaleY = (this.c / CELL) * 1.06; } if (h.moved) { h.ox *= Math.pow(0.002, dt); h.oy += (up - h.oy) * Math.min(1, dt * 12); h.actor.x = q.x + h.ox; h.actor.y = q.y + h.oy; this.follow(); } if (input.pressed('turn')) { h.turn = (h.turn + 1) % 4; if (h.moved) this.follow(); } return; }
      if (h.moved) { this.drop(); return; } this.end(); h.actor.layer = 10; if (h.was) this.turn(h.was); else this.hooks.tap(h.id, h.from); return;
    }
    if (q.pressed && !h) { const u = this.under(q.x, q.y); if (this.mark) { this.mark.kill(); this.mark = null; } if (u) { this.lift(u[0], u[1], q.x, q.y, false); return; } }
    const v = input.stick('move'); let sx = 0, sy = 0; if (Math.hypot(v.x, v.y) < 0.4) this.stick = false; else if (!this.stick) { this.stick = true; if (Math.abs(v.x) >= Math.abs(v.y)) sx = Math.sign(v.x); else sy = Math.sign(v.y); }
    if (h) {
      if (sx || sy) { const c = turned(thing(h.id).cells, h.turn), w = Math.max(...c.map((o) => o[0])), t = Math.max(...c.map((o) => o[1])); h.gx = Math.max(0, Math.min(this.shell.grid[0].length - 1 - w, h.gx + sx)); h.gy = Math.max(0, Math.min(this.shell.grid.length - 1 - t, h.gy - sy)); this.ctx.audio.play('tap', { volume: 0.25 }); this.follow(); }
      if (input.pressed('turn')) { h.turn = (h.turn + 1) % 4; const c = turned(thing(h.id).cells, h.turn); h.gx = Math.min(h.gx, this.shell.grid[0].length - 1 - Math.max(...c.map((o) => o[0]))); h.gy = Math.min(h.gy, this.shell.grid.length - 1 - Math.max(...c.map((o) => o[1]))); this.ctx.audio.play('turn', { volume: 0.7 }); this.follow(); }
      if (input.pressed('ok')) { const [x, y] = [h.actor.x, h.actor.y]; this.at = [x, y]; this.drop(); this.show(); } else if (input.pressed('undo')) { this.end(); this.draw(); this.show(); } return;
    }
    if (sx || sy) { if (!this.mark) { this.show(); return; } let best: [number, number] | null = null, least = 1e9; for (const s of this.spots()) { const dx = s.x - this.at[0], dy = s.y - this.at[1], along = dx * sx + dy * sy, off = Math.abs(dx * sy) + Math.abs(dy * sx); if (along > 8 && along + off * 2 < least) { least = along + off * 2; best = [s.x, s.y]; } } if (best) { this.at = best; this.show(); } }
    if (input.device === 'touch' && this.mark) { this.mark.kill(); this.mark = null; }
    if (input.pressed('ok')) { if (!this.mark) { this.show(); return; } const s = this.spots().find((k) => k.x === this.at[0] && k.y === this.at[1]); if (s) { this.mark.kill(); this.mark = null; s.fn(); if (!this.held && !this.busy) this.show(); } }
    if (input.pressed('turn')) { const p = this.puts.find((o) => { const m = this.middle(o); return m[0] === this.at[0] && m[1] === this.at[1]; }); if (p && this.mark) this.turn(p); }
  }
}
