// Lie of the Land: the land on the table: its tiles, the water, what grows on it, clouds and rain.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Rain, TILE, VARIANTS, cellX, cellY, need, tileY } from './art';
import { CELLS, N, WALL, may, type Board, type House, type Tally } from './land';
import { LAYER } from './ui';

export class LandView {
  board: Board;
  readonly rain: Rain;
  private tiles: (Actor | null)[] = Array<Actor | null>(CELLS).fill(null);
  private grown: (Actor | null)[] = Array<Actor | null>(CELLS).fill(null);
  private marks: Actor[] = [];
  private homes: Partial<Record<House, Actor>> = {};
  private clouds: Actor[] = [];
  private drops: { a: Actor; to: number; v: number }[] = [];
  private pouring = false;
  private clock = 0; private wet = -1;
  readonly ctx: Ctx; private rock: Set<number>;

  constructor(ctx: Ctx, board: Board, rock: number[] = []) {
    this.ctx = ctx; this.board = board.map((h) => (h === WALL ? WALL : -1)); this.rock = new Set(rock);
    need(ctx, ['board', 'mark', 'drop', 'cloud']);
    ctx.world.spawn({ x: 0, y: 68, image: 'board', size: { width: 516, height: 448 }, layer: LAYER.board });
    this.rain = new Rain(ctx, LAYER.water);
    board.forEach((h, i) => { if (h === WALL) { need(ctx, ['wall']); this.tiles[i] = ctx.world.spawn({ x: cellX(i), y: tileY(i), image: 'wall', size: TILE, layer: LAYER.tile + this.row(i) }); } else if (h >= 0) this.put(i, h, false); });
  }
  private row(i: number): number { return Math.floor(i / N); }
  image(i: number, h: number): string { return this.rock.has(i) ? 'rock' : `tile-${h}-${(i * 7 + h) % VARIANTS}`; }
  put(i: number, h: number, fall = true): void {
    const { ctx } = this, im = this.image(i, h);
    need(ctx, [im]); this.tiles[i]?.kill();
    const a = this.tiles[i] = ctx.world.spawn({ x: cellX(i), y: tileY(i) + (fall ? 26 : 0), image: im, size: TILE, layer: LAYER.tile + this.row(i) });
    this.board[i] = h;
    if (fall) { void a.tween({ y: tileY(i) }, 0.12).then(() => { if (!a.alive) return; const x = a.scaleX, y = a.scaleY; a.scaleX = x * 1.05; a.scaleY = y * 0.95; void a.tween({ scaleX: x, scaleY: y }, 0.16); }); }
  }
  take(i: number): void { this.tiles[i]?.kill(); this.tiles[i] = null; this.board[i] = -1; }
  /** The nearest cell to a point; a piece of height h would stand higher or lower. */
  at(x: number, y: number, h = 0): number {
    let best = -1, least = 1.12;
    for (let i = 0; i < CELLS; i++) { if (this.board[i] === WALL) continue; const up = this.board[i] >= 0 ? this.board[i] : may(this.board, i, h) ? h : 0, d = Math.max(Math.abs(x - cellX(i)) / 38, Math.abs(y - cellY(i, up)) / 30); if (d < least) { least = d; best = i; } }
    return best;
  }
  /** Lights the spots where a piece of height h may stand; -1 for none. */
  light(h: number, only = -1): void {
    for (const m of this.marks) m.kill(); this.marks = [];
    if (h < 0) return;
    for (let i = 0; i < CELLS; i++) if (may(this.board, i, h) && (only < 0 || only === i)) this.marks.push(this.ctx.world.spawn({ x: cellX(i), y: cellY(i, h), image: 'mark', size: { width: 76, height: 60 }, layer: LAYER.mark }));
    // On open ground the light stays quiet; with few spots left it calls.
    for (const m of this.marks) m.alpha = this.marks.length > 14 ? 0.42 : this.marks.length > 6 ? 0.75 : 1;
  }

  // ───────── Rain ─────────
  /** Clouds come in and it begins to pour. */
  pour(): void {
    const { ctx } = this; this.pouring = true;
    for (const [s, x, y, k] of [[-1, -120, 316, 1], [1, 112, 330, 1.12]]) { const c = ctx.world.spawn({ x: s * 480, y, image: 'cloud', size: { width: 300 * k, height: 130 * k }, layer: LAYER.cloud }); void c.tween({ x }, 1.1, 'out'); this.clouds.push(c); }
    for (let k = 0; k < 40; k++) { const a = ctx.world.spawn({ x: 0, y: 900, image: 'drop', size: { width: 9, height: 30 }, layer: LAYER.cloud - 1 }); a.alpha = 0.85; this.drops.push({ a, to: -900, v: 0 }); }
  }
  /** The clouds go; what is already falling still lands. */
  dryUp(): void { this.pouring = false; this.clouds.forEach((c, k) => { void c.tween({ x: k ? 520 : -520 }, 1.3).then(() => c.kill()); }); this.clouds = []; }
  /** Water over the land as it is t seconds after the first drop; -1 for none. */
  water(t: number): void { this.wet = t; }
  update(dt: number): void {
    this.clock += dt;
    for (const d of this.drops) {
      d.a.y -= d.v * dt;
      if (d.a.y > d.to) continue;
      if (!this.pouring) { d.a.visible = false; continue; }
      if (this.clouds[1] && Math.abs(this.clouds[1].x) > 260) continue;
      const i = Math.floor(Math.random() * CELLS);
      d.a.x = cellX(i) + (Math.random() - 0.5) * 60; d.a.y = 290 + Math.random() * 60; d.to = cellY(i, Math.max(0, this.board[i])) + (Math.random() - 0.5) * 30; d.v = 620 + Math.random() * 160;
    }
    if (this.wet >= 0) this.rain.draw(this.wet, this.clock);
  }

  // ───────── Afterwards ─────────
  /** Trees, reeds and sheep where the water left room. */
  grow(t: Tally): void {
    const f = t.flow, { ctx, board } = this;
    let wait = 0;
    for (let i = 0; i < CELLS; i++) {
      const h = board[i], q = ((i * 2654435761) >>> 0) / 4294967296;
      if (h < 0 || this.rock.has(i) || f.water[i] > 2 || f.lake[i] >= 0 || t.springs.includes(i) || q > 0.62) continue;
      const im = h === 0 ? 'deco-reed' : h === 1 ? (q < 0.3 ? 'deco-reed' : 'deco-bush') : h === 2 ? (q < 0.16 ? 'deco-sheep' : 'deco-tree') : h === 3 ? (q < 0.3 ? 'deco-bush' : 'deco-tree') : h === 4 ? 'deco-pine' : q < 0.3 ? 'deco-stone' : 'deco-pine', [w, hh] = { 'deco-tree': [40, 48], 'deco-bush': [40, 30], 'deco-pine': [36, 54], 'deco-reed': [34, 44], 'deco-stone': [34, 26], 'deco-sheep': [40, 34] }[im]!;
      need(ctx, [im]);
      const side = f.to[i] % 2 ? 12 : -12, a = this.grown[i] = ctx.world.spawn({ x: cellX(i) + side, y: cellY(i, h) + hh * 0.34, image: im, size: { width: w * 1.1, height: hh * 1.1 }, layer: LAYER.home + this.row(i) }), x = a.scaleX, y = a.scaleY;
      a.scaleX = a.scaleY = 0.01; wait += 0.03;
      ctx.time.after(wait, () => { if (a.alive) void a.tween({ scaleX: x, scaleY: y }, 0.3, 'out'); });
    }
  }
  house(what: House, i: number): void {
    const { ctx } = this; need(ctx, [what]);
    this.homes[what]?.kill();
    const g = this.grown[i]; if (g) { g.kill(); this.grown[i] = null; }
    const a = this.homes[what] = ctx.world.spawn({ x: cellX(i), y: cellY(i, this.board[i]) + 44, image: what, size: { width: 76, height: 86 }, layer: LAYER.home + this.row(i) + 0.5 });
    void a.tween({ y: cellY(i, this.board[i]) + 24 }, 0.14);
  }
}
