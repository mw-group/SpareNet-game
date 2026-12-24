// The ship on the screen: rooms, the water in them, doors, the diver. It shows a state and moves from one to the next; what is allowed is decided in rules.ts.
import type { Actor } from '../../../engine/api/core';
import { AIR, FOAM, picture, RH, RW, SHIP_X, SHIP_Y, SIZES, U } from './art';
import { easeBoth, easeOut, type Stage } from './kit';
import { BREATH, isOpen, type Rise, type Ship, type State } from './rules';
import { hear } from './sounds';

export const L = { back: 0, ship: 2, thing: 3, diver: 6, water: 8, line: 9, door: 10, top: 12, hud: 20, text: 24, over: 40 } as const;
/** Bright enough to stay blue over warm wood. */
const WATER = '#0e6a88';
const top = (air: number): number => (air <= 0 ? 0 : 3 + air * 2.75);

export class Cut {
  readonly k: number;
  private x0: number;
  private y0: number;
  private water: Actor[] = [];
  private light: Actor[] = [];
  private line: Actor[] = [];
  private count: Actor[] = [];
  private doors: Actor[] = [];
  readonly diver: Actor;
  private bubbles: Actor[] = [];
  private thing: Actor;
  private exit: Actor;
  private air: number[];
  private facing = 1;

  constructor(readonly s: Stage, readonly ship: Ship, no: number, st: State, o: { cx: number; cy: number; w: number; h: number; gauge: boolean; lamp: boolean }) {
    const [w, h] = SIZES['ship' + no];
    this.k = Math.min(o.w / w, o.h / h, 1.4);
    this.x0 = o.cx - w * this.k / 2 + SHIP_X * U * this.k; this.y0 = o.cy + h * this.k / 2 - SHIP_Y * U * this.k;
    s.pic('ship' + no, o.cx, o.cy, L.ship, this.k);
    this.air = st.air.slice();
    for (let i = 0; i < ship.air.length; i++) {
      const p = this.at(i, RW / 2, RH / 2);
      this.light.push(s.box(p.x, p.y, 100, 100, AIR, L.ship + 0.5)); this.light[i].alpha = 0.3;
      this.water.push(s.box(p.x, p.y, 100, 100, WATER, L.water)); this.water[i].alpha = o.lamp ? 0.7 : 0.82;
      this.line.push(s.box(p.x, p.y, RW * U * this.k, 5 * this.k, FOAM, L.line));
      if (o.gauge) { const q = this.at(i, 7, 30); s.box(q.x, q.y, 44, 36, '#0a2436', L.top).alpha = 0.75; this.count.push(s.print(q.x, q.y, '0', 28, '#fff3d4', L.top + 0.5, 44)); }
    }
    this.level(st.air);
    ship.ways.forEach((v) => { if (v.door < 0) return; const p = this.doorAt(v.door), side = v.b === v.a + 1; this.doors[v.door] = s.pic(side ? 'doorShut' : 'hatchShut', p.x, p.y, L.door, this.k * (side ? 0.92 : 1)); });
    this.show(st.open);
    const e = this.at(ship.exit, 8, 22);
    this.exit = s.pic('exitDim', e.x, e.y, L.line + 0.4, this.k);
    const g = this.at(ship.thing, 22, 27);
    this.thing = s.pic('thing' + no, g.x, g.y, L.line + 0.5, this.k * 0.8);
    this.diver = s.pic('stand', 0, 0, L.diver, this.k);
    const d = this.rest(st);
    this.diver.x = d.x; this.diver.y = d.y; this.pose(st, false);
    for (let i = 0; i < 3; i++) this.bubbles.push(s.pic('breath', 0, 0, L.top + 2, 0.82));
    this.lungs(st);
    if (st.got) { this.thing.visible = false; picture(s.ctx, 'exit'); this.exit.setImage('exit'); }
    // The diver breathes and floats a little.
    let t = 0, base = 0;
    s.sheet.add(s.ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { t += dt; const want = Math.round(Math.sin(t * 1.7) * 1.4) * 2 * (this.floating ? 1 : 0); this.diver.y += want - base; base = want; if (this.thing.visible) this.thing.y = g.y + Math.round(Math.sin(t * 1.3) * 1.5) * 3; for (const b of this.bubbles) { b.y = this.diver.y + 74 * this.k; } this.bubbles.forEach((b, i) => { b.x = this.diver.x + (i - 1) * 46; }); } }));
  }
  private floating = false;
  /** A place inside a room, in squares from its upper left corner. */
  at(room: number, u: number, v: number): { x: number; y: number } { const q = U * this.k; return { x: this.x0 + ((room % this.ship.cols) * RW + u) * q, y: this.y0 - (Math.floor(room / this.ship.cols) * RH + v) * q }; }
  doorAt(d: number): { x: number; y: number } { const w = this.ship.ways.find((v) => v.door === d)!; return w.b === w.a + 1 ? this.at(w.a, RW, 19.5) : this.at(w.a, 36, RH - 2); }
  /** What lies under a point: a door first, then a room. */
  hit(x: number, y: number): { door?: number; room?: number } {
    let best = 1e9, door = -1;
    for (const w of this.ship.ways) if (w.door >= 0) { const p = this.doorAt(w.door), side = w.b === w.a + 1, dx = Math.abs(x - p.x) / (side ? 44 : 62), dy = Math.abs(y - p.y) / (side ? 74 * this.k : 40), d = Math.max(dx, dy); if (d < 1 && d < best) { best = d; door = w.door; } }
    if (door >= 0) return { door: door };
    const q = U * this.k, c = Math.floor((x - this.x0) / (RW * q)), r = Math.floor((this.y0 - y) / (RH * q));
    return c >= 0 && r >= 0 && c < this.ship.cols && r < this.ship.rows ? { room: r * this.ship.cols + c } : {};
  }
  private level(air: number[]): void {
    const q = U * this.k;
    air.forEach((a, i) => {
      const t = top(a), full = a >= 11.95, h = full ? 0 : RH - t, w = this.water[i], g = this.light[i], l = this.line[i];
      w.visible = h > 0.01; if (h > 0.01) { w.scaleX = RW * q / 100; w.scaleY = h * q / 100; w.y = this.at(i, 0, t + h / 2).y; }
      g.visible = a >= BREATH - 0.05; const ah = (full ? 36 : t) - 3; if (g.visible) { g.scaleX = (RW - 4) * q / 100; g.scaleY = ah * q / 100; g.y = this.at(i, 0, 3 + ah / 2).y; }
      l.visible = a > 0.05 && !full; l.y = this.at(i, 0, t).y; l.alpha = a >= BREATH - 0.05 ? 1 : 0.45;
      if (this.count[i]) this.count[i].setText(String(Math.round(a)));
    });
  }
  show(open: number): void { this.ship.ways.forEach((v) => { if (v.door < 0) return; const side = v.b === v.a + 1, name = (side ? 'door' : 'hatch') + (isOpen(v, open) ? 'Open' : 'Shut'); picture(this.s.ctx, name); this.doors[v.door].setImage(name); }); }
  private rest(st: State): { x: number; y: number } { const a = st.air[st.at], v = a >= 11.9 ? 20.5 : a >= BREATH ? Math.min(20.5, top(a) + 7) : 21; return this.at(st.at, 19, v); }
  private pose(st: State, moving: boolean): void {
    const a = st.air[st.at], name = (a >= 11.9 ? (moving ? 'walk' : 'stand') : a >= BREATH && !moving ? 'up' : 'swim') + (st.pail ? 'Pail' : '');
    picture(this.s.ctx, name); this.diver.setImage(name); this.diver.scaleX = this.facing; this.floating = a < 11.9;
  }
  private lungs(st: State): void { const wet = st.air[st.at] < BREATH || st.breath < 3; this.bubbles.forEach((b, i) => { b.visible = wet; const n = i < st.breath ? 'breath' : 'noBreath'; picture(this.s.ctx, n); b.setImage(n); }); }

  /** Water and air go to where they are in `to`; big bubbles show the way first. */
  private async rise(from: number[], to: number[], moves: Rise[]): Promise<void> {
    const { s } = this;
    if (moves.length) {
      const amount = moves.reduce((n, m) => n + m.amount, 0);
      for (let i = 0; i < Math.min(4, 1 + Math.ceil(amount / 4)); i++) void s.run(0.01, () => undefined, i * 0.13).then(() => hear(s.ctx, 'rise', { volume: 0.7, rate: 1.05 - Math.min(0.35, amount * 0.02) + i * 0.14 }));
      moves.slice(0, 5).forEach((m, k) => {
        const a = this.at(m.from, 36, 14), b = this.at(m.to, 36, 12);
        for (let i = 0; i < Math.min(6, 2 + m.amount / 2); i++) { const q = s.pic('airBubble', a.x, a.y, L.top + 1, this.k * (0.7 + (i % 3) * 0.25)); q.alpha = 0; const dx = ((i * 37) % 5 - 2) * 9; void s.run(0.5, (t) => { q.alpha = t < 0.1 ? t * 10 : t > 0.85 ? (1 - t) / 0.15 : 1; q.x = a.x + dx * Math.sin(t * 3); q.y = a.y + (b.y - a.y) * t; }, k * 0.14 + i * 0.05).then(() => q.kill()); }
      });
    } else if (from.some((v, i) => v !== to[i])) hear(s.ctx, 'slosh', { volume: 0.5 });
    await s.run(moves.length ? 0.6 : 0.4, (t) => { const e = easeBoth(t); this.air = from.map((v, i) => v + (to[i] - v) * e); this.level(this.air); }, moves.length ? 0.22 : 0);
    this.air = to.slice(); this.level(this.air);
  }
  /** One step of the game on the screen. */
  async go(before: State, after: State, moves: Rise[], door: number): Promise<void> {
    const { s } = this;
    if (after.at !== before.at) {
      const side = Math.floor(after.at / this.ship.cols) === Math.floor(before.at / this.ship.cols), d = this.diver, end = this.rest(after), x = d.x, y = d.y;
      if (side) this.facing = after.at > before.at ? 1 : -1;
      this.pose({ ...after, air: after.air.map((a, i) => (i === after.at ? Math.min(a, before.air[before.at]) : a)) }, true);
      hear(s.ctx, after.air[after.at] < BREATH ? 'swim' : 'step', { volume: 0.5 });
      this.floating = false;
      if (side) await s.run(0.3, (t) => { d.x = x + (end.x - x) * easeBoth(t); d.y = y + (end.y - y) * t; });
      else { const lx = this.at(before.at, 36, 0).x; await s.run(0.12, (t) => { d.x = x + (lx - x) * t; }); await s.run(0.26, (t) => { d.y = y + (end.y - y) * t; }); await s.run(0.14, (t) => { d.x = lx + (end.x - lx) * easeOut(t); }); }
      if (after.got && !before.got) { hear(s.ctx, 'got', { volume: 0.8 }); const g = this.thing, x1 = g.x, y1 = g.y; picture(s.ctx, 'exit'); this.exit.setImage('exit'); await s.run(0.4, (t) => { g.x = x1 + (d.x - x1) * t; g.y = y1 + (d.y - y1) * t + 40 * Math.sin(t * 3.14); g.alpha = 1 - t * 0.6; }); g.visible = false; }
    } else {
      if (door >= 0) {
        this.show(after.open); hear(s.ctx, after.open >> door & 1 ? 'open' : 'shut', { volume: 0.7 });
        const d = this.doors[door], size = 1; await s.run(0.16, (t) => { d.scaleX = d.scaleY = size + 0.22 * Math.sin(t * 3.14); });
        d.scaleX = d.scaleY = size;
      } else hear(s.ctx, after.pail ? 'scoop' : 'pour', { volume: 0.7 });
      await this.rise(before.air, after.air, moves);
      const e = this.rest(after), d = this.diver, x = d.x, y = d.y;
      this.floating = false;
      await s.run(0.14, (t) => { d.x = x + (e.x - x) * t; d.y = y + (e.y - y) * t; });
    }
    this.pose(after, false); this.lungs(after);
  }
  /** Without any movement, after steps were taken back. */
  put(st: State): void {
    this.air = st.air.slice(); this.level(this.air); this.show(st.open);
    const d = this.rest(st); this.diver.x = d.x; this.diver.y = d.y; this.pose(st, false); this.lungs(st);
    this.thing.visible = !st.got; this.thing.alpha = 1; const g = this.at(this.ship.thing, 22, 27); this.thing.x = g.x; this.thing.y = g.y;
    const n = st.got ? 'exit' : 'exitDim'; picture(this.s.ctx, n); this.exit.setImage(n);
  }
  /** What the water would do: shown, not done. */
  async ghost(air: number[], open: number, span = 0.35): Promise<void> { const from = this.air.slice(); this.show(open); await this.s.run(span, (t) => { this.air = from.map((v, i) => v + (air[i] - v) * easeOut(t)); this.level(this.air); }); }
  /** A frame round a room or a door. */
  mark(what: { room?: number; door?: number }, color: string, layer = L.top): Actor[] {
    const q = U * this.k, p = what.door !== undefined ? this.doorAt(what.door) : this.at(what.room!, RW / 2, RH / 2), way = this.ship.ways.find((w) => w.door === what.door), side = !!way && way.b === way.a + 1, w = what.door === undefined ? (RW - 4) * q : side ? 66 : 110, h = what.door === undefined ? (RH - 4) * q : side ? 160 * this.k : 66;
    return [[0, h / 2, w, 6], [0, -h / 2, w, 6], [-w / 2, 0, 6, h], [w / 2, 0, 6, h]].map(([x, y, a, b]) => this.s.box(p.x + x, p.y + y, a, b, color, layer));
  }
}
