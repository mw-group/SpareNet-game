// The board on the screen, large at the table and small on the result page: pieces, mines, marks, one step shown.
import type { Actor } from '../../../engine/api/core';
import { inOut, out, type Stage } from './kit';
import { gilt, HORSE, kind, type Done, type Game } from './rules';
import { hear } from './sounds';

interface Man { v: number; pic: Actor; halo: Actor | null; leaf: Actor | null; x: number; y: number; lift: number }
export class Floor {
  men = new Map<number, Man>(); private bits: Actor[] = []; private marks: Actor[] = []; private lines: Actor[] = []; private mines: Actor[] = []; lit: Actor[] = [];
  readonly k: number;
  constructor(readonly s: Stage, readonly cx: number, readonly cy: number, readonly cell: number, floor: number) { this.k = cell / 108; s.pic('board-' + floor, cx, cy, 0, { w: 708 * this.k }); }
  at(i: number): [number, number] { return [this.cx + ((i % 6) - 2.5) * this.cell, this.cy + (Math.floor(i / 6) - 2.5) * this.cell]; }
  /** The cell under a point, or -1. */
  over(x: number, y: number): number { const c = Math.floor((x - this.cx) / this.cell + 3), r = Math.floor((y - this.cy) / this.cell + 3); return c < 0 || r < 0 || c > 5 || r > 5 ? -1 : r * 6 + c; }
  private pic(n: string, i: number, layer: number, w: number): Actor { const [x, y] = this.at(i); return this.s.pic(n, x, y, layer, { w: w * this.k }); }
  /** Puts everything where the game has it; `mine` is the side with gold rims: 0 blue, 1 red, null none. */
  set(g: Game, mine: 0 | 1 | null): void {
    for (const m of this.men.values()) this.drop(m); this.men.clear(); for (const a of [...this.bits, ...this.mines, ...this.lit]) a.kill(); this.bits = []; this.clear();
    this.mines = g.mines.map((i) => this.pic('mine', i, 2, 106)); this.lit = g.mines.map((i) => { const a = this.pic('mine-on', i, 1, 124); a.visible = false; return a; });
    g.stone.forEach((v, i) => { if (v) this.bits.push(this.pic('rock', i, 6, 104)); });
    g.b.forEach((v, i) => { if (v) this.man(i, v, mine !== null && (v > 0) === (mine === 0)); });
  }
  private man(i: number, v: number, rim: boolean): void { const [x, y] = this.at(i), side = v > 0 ? 'b' : 'r'; const m: Man = { v, x, y, lift: 0, pic: this.pic(`p-${side}-${kind(v)}`, i, 10, 98), halo: rim ? this.pic('halo-' + side, i, 8, 116) : null, leaf: gilt(v) ? this.pic('gilt', i, 11, 98) : null }; this.men.set(i, m); }
  private drop(m: Man): void { m.pic.kill(); m.halo?.kill(); m.leaf?.kill(); }
  move(m: Man, x: number, y: number, up = 0, big = 1): void { for (const a of [m.halo, m.pic, m.leaf]) if (a?.alive) { a.x = x; a.y = y + up; a.scaleX = a.scaleY = big; } }
  /** A piece under the finger. */
  carry(i: number, x: number, y: number): void { const m = this.men.get(i); if (!m) return; for (const [a, l] of [[m.halo, 28], [m.pic, 30], [m.leaf, 31]] as [Actor | null, number][]) if (a) a.layer = l + this.s.scope.base; this.move(m, x, y, 26 * this.k, 1.12); }
  back(i: number): void { const m = this.men.get(i); if (!m) return; const [x, y] = this.at(i); this.low(m); this.move(m, x, y); }
  private low(m: Man): void { for (const [a, l] of [[m.halo, 8], [m.pic, 10], [m.leaf, 11]] as [Actor | null, number][]) if (a) a.layer = l + this.s.scope.base; }
  /** Not that one: the piece shakes its head. */
  shake(i: number): void { const m = this.men.get(i); if (!m) return; const [x, y] = this.at(i); void this.s.run(0.4, (k) => this.move(m, x + Math.sin(k * 18.8) * 7 * (1 - k), y)); }

  clear(): void { for (const a of this.marks) a.kill(); this.marks = []; this.noLine(); }
  noLine(): void { for (const a of this.lines) a.kill(); this.lines = []; }
  mark(n: string, i: number, w: number, layer = 13): Actor { const a = this.pic(n, i, layer, w); this.marks.push(a); return a; }
  /** Dashes from one cell to another with a head at the end. */
  dashes(from: number, to: number, good = false): void { const [x, y] = this.at(from), [u, v] = this.at(to), l = Math.hypot(u - x, v - y), n = Math.max(1, Math.floor((l - 50 * this.k) / (30 * this.k))), deg = -Math.atan2(v - y, u - x) * 57.2958, t = good ? '-good' : ''; for (let i = 0; i < n; i++) { const q = (i + 0.6) / (n + 0.8); this.lines.push(this.s.pic('dash' + t, x + (u - x) * q, y + (v - y) * q, 24, { w: 24 * this.k, angle: deg })); } this.lines.push(this.s.pic('head' + t, u - ((u - x) / l) * 14 * this.k, v - ((v - y) / l) * 14 * this.k, 25, { w: 50 * this.k, angle: deg })); }

  /** Shows a step already played: `purse` is where a taken piece jumps to. */
  async show(d: Done, purse: [number, number], quick = false): Promise<void> {
    const { s } = this; this.clear(); if (d.from < 0) return; const m = this.men.get(d.from), taken = this.men.get(d.to); if (!m) return; const [x, y] = this.at(d.from), [u, v] = this.at(d.to), sx = m.pic.x, sy = m.pic.y, held = Math.hypot(sx - x, sy - y) > 30 * this.k; this.men.delete(d.from); this.men.set(d.to, m);
    for (const [a, l] of [[m.halo, 28], [m.pic, 30], [m.leaf, 31]] as [Actor | null, number][]) if (a) a.layer = l + s.scope.base; const hop = kind(m.v) === HORSE ? 70 : 20;
    await s.run(held ? 0.12 : quick ? 0.28 : 0.34, (k) => this.move(m, (held ? sx : x) + (u - (held ? sx : x)) * k, (held ? sy : y) + (v - (held ? sy : y)) * k, held ? 0 : Math.sin(k * 3.1416) * hop * this.k, 1 + 0.12 * Math.sin(k * 3.1416))); this.low(m); this.move(m, u, v); hear(s.ctx, taken ? 'take' : 'set');
    if (taken) { const p = taken.pic; taken.halo?.kill(); taken.leaf?.kill(); p.layer = 40 + s.scope.base; s.fx.burst({ look: 'shard', speed: [80, 260], size: [15 * this.k, 0], gravity: 500, count: 12, life: [0.3, 0.6], color: taken.v > 0 ? '#1d5f88' : '#c4532c' }, u, v); for (let i = 0; i < d.coins && i < 10; i++) void s.wait(0.16 + i * 0.07).then(() => hear(s.ctx, 'coin', { rate: 1 + i * 0.05 })); await s.run(quick ? 0.35 : 0.5, (k) => { if (!p.alive) return; p.x = u + (purse[0] - u) * k; p.y = v + (purse[1] - v) * k + Math.sin(k * 3.1416) * 90 * this.k; p.scaleX = p.scaleY = 1 - 0.7 * k; p.angle = k * 300; }, inOut); p.kill(); }
  }
  /** A mine carried one cell on. */
  async dig(i: number, to: number): Promise<void> { const a = this.mines[i], b = this.lit[i], [u, v] = this.at(to), x = a.x, y = a.y; hear(this.s.ctx, 'dig'); await this.s.run(0.5, (k) => { a.x = b.x = x + (u - x) * k; a.y = b.y = y + (v - y) * k; }); }
  light(on: boolean): void { for (const a of this.lit) a.visible = on; }
  /** The gold rims go over to the other army, one piece after the other. */
  async rims(mine: 0 | 1 | null): Promise<void> { const list = [...this.men.values()].sort((a, b) => a.pic.y - b.pic.y); for (const m of list) { const on = mine !== null && (m.v > 0) === (mine === 0); if (!on && m.halo) { m.halo.kill(); m.halo = null; } else if (on && !m.halo) { m.halo = this.s.pic(m.v > 0 ? 'halo-b' : 'halo-r', m.pic.x, m.pic.y, 8, { w: 116 * this.k }); const h = m.halo; void this.s.run(0.25, (k) => { if (h.alive) h.scaleX = h.scaleY = 0.6 + 0.4 * k; }, out); } await this.s.wait(0.02); } }
}
