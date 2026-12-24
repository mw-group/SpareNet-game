// The scissors on the paper: which cells they would cut, and how finger, mouse, keys and gamepad move them.
import type { Actor } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { INK } from './art';
import { Brush, poly } from './brush';
import type { Stage } from './kit';
import type { Paper } from './paper';
import { HOLDS, N, snipAt, turned } from './rules';
import { hear } from './sounds';

/** Draws the outline of a group of cells into a picture of 12 x 12 cells of `k` units. */
export function outline(b: Brush, cells: Set<number>, k: number, color: string, width: number, hand = 0.6): void {
  const at = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < N && y < N && cells.has(y * N + x);
  for (const c of cells) {
    const x = c % N, y = Math.floor(c / N), u = x * k, v = y * k;
    if (!at(x, y - 1)) b.line(poly([u, v, u + k, v], false), width, color, 1, hand);
    if (!at(x, y + 1)) b.line(poly([u, v + k, u + k, v + k], false), width, color, 1, hand);
    if (!at(x - 1, y)) b.line(poly([u, v, u, v + k], false), width, color, 1, hand);
    if (!at(x + 1, y)) b.line(poly([u + k, v, u + k, v + k], false), width, color, 1, hand);
  }
}

const CELL = 44, SIDE = 4.4 * CELL;

export class Blades {
  tool: number;
  hold = 0;
  x = 0;
  y = 0;
  /** Set to false while there is nothing to cut with. */
  shown = true;
  readonly pic: Actor;
  private ghost: Actor;
  private places: [number, number][] = [];
  private grab: { x: number; y: number; t: number; moved: boolean; on: boolean; to: [number, number] } | null = null;
  private mouse = { x: 0, y: 0 };
  private rest = 0;
  private far = 0;

  constructor(readonly s: Stage, readonly paper: Paper, tool: number, layer: number) {
    this.tool = tool;
    this.ghost = s.sheet.add(s.ctx.world.spawn({ x: 0, y: 0, image: 'blank', layer: layer }));
    this.pic = s.pic('scissors', 0, 0, layer + 0.5, 0.8);
  }
  get ready(): boolean { return this.places.length > 0; }
  size(): [number, number] { const h = HOLDS[this.tool][this.hold]; return [Math.max(...h.map((q) => q[0])) + 1, Math.max(...h.map((q) => q[1])) + 1]; }
  cells(): number[] | null { return snipAt(this.paper.folds, this.tool, this.hold, this.x, this.y); }
  middle(): [number, number] { const [w, h] = this.size(); return [this.x + w / 2, this.y + h / 2]; }
  hide(): void { this.ghost.visible = this.pic.visible = false; }

  private draw(): void {
    const b = new Brush(SIDE, SIDE, 1.6), cells = new Set(HOLDS[this.tool][this.hold].map(([x, y]) => y * N + x));
    b.at(8, 8, () => { for (const [x, y] of HOLDS[this.tool][this.hold]) b.fill(poly([x * CELL, y * CELL, (x + 1) * CELL, y * CELL, (x + 1) * CELL, (y + 1) * CELL, x * CELL, (y + 1) * CELL]), '#ffffff', 0.5); outline(b, cells, CELL, INK, 8, 0); outline(b, cells, CELL, '#ffffff', 5, 0); });
    paint(this.s.ctx).write('ghost', b.pixels(), { width: SIDE, height: SIDE });
    this.ghost.setImage('ghost');
  }
  /** After a fold, another tool or another turn. */
  renew(): void {
    const m = this.middle();
    this.draw();
    this.places = [];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) if (snipAt(this.paper.folds, this.tool, this.hold, x, y)) this.places.push([x, y]);
    this.near(...m);
  }
  take(tool: number): void { const m = this.middle(); this.tool = tool; this.hold = 0; const [w, h] = this.size(); this.x = m[0] - w / 2; this.y = m[1] - h / 2; this.renew(); }
  turn(flip: boolean): void { const m = this.middle(); this.hold = turned(this.tool, this.hold, flip); const [w, h] = this.size(); this.x = m[0] - w / 2; this.y = m[1] - h / 2; this.renew(); }
  /** To the nearest place where they lie on the paper as a whole; x and y are cells, for the middle. */
  near(x: number, y: number): void {
    const [w, h] = this.size();
    let d = 1e9;
    for (const [u, v] of this.places) { const q = Math.hypot(u + w / 2 - x, v + h / 2 - y); if (q < d - 1e-6) { d = q; this.x = u; this.y = v; } }
    this.set();
  }
  set(): void {
    const seen = this.shown && !this.paper.busy && this.places.length > 0, k = this.paper.view.k, p = this.paper.place(this.x, this.y), [w, h] = this.size();
    this.ghost.visible = this.pic.visible = seen;
    if (!seen) return;
    this.ghost.scaleX = this.ghost.scaleY = k / CELL; this.ghost.x = p.x + (SIDE / 2 - 8) * k / CELL; this.ghost.y = p.y - (SIDE / 2 - 8) * k / CELL;
    this.pic.x = p.x + w * k + 26; this.pic.y = p.y - h * k - 26;
  }
  inZone(x: number, y: number): boolean { const v = this.paper.view, [u, w] = this.paper.cellsAt(x, y); return u > -0.7 && w > -0.7 && u < v.x * 2 + 0.7 && w < v.y * 2 + 0.7; }

  /** Every frame. True when the player wants to cut here. */
  step(dt: number): boolean {
    const { input } = this.s.ctx, p = input.pointer, { paper } = this;
    let go = false;
    if (input.device === 'touch') {
      if (p.pressed && this.inZone(p.x, p.y)) {
        const [u, v] = paper.cellsAt(p.x, p.y), m = this.middle(), own = Math.hypot(u - m[0], v - m[1]) < Math.max(...this.size()) / 2 + 0.5, on = (this.cells() ?? []).includes(Math.floor(v) * N + Math.floor(u));
        this.grab = { x: own ? m[0] - u : 0, y: own ? m[1] - v : 0, t: 0, moved: false, on: on, to: [u, v] };
        this.mouse = { x: p.x, y: p.y };
        if (!own) this.near(u, v);
      } else if (this.grab && p.down) {
        this.grab.t += dt;
        if (Math.hypot(p.x - this.mouse.x, p.y - this.mouse.y) > 12) this.grab.moved = true;
        if (this.grab.moved) { const [u, v] = paper.cellsAt(p.x, p.y); this.near(u + this.grab.x, v + this.grab.y); }
      } else if (this.grab) {
        // A tap on the scissors cuts, a tap beside them calls them there.
        if (!this.grab.moved && this.grab.t < 0.4) { if (this.grab.on) go = true; else this.near(...this.grab.to); }
        this.grab = null;
      }
    } else {
      if ((p.x !== this.mouse.x || p.y !== this.mouse.y) && Math.abs(p.x) < 340) { this.mouse = { x: p.x, y: p.y }; if (this.inZone(p.x, p.y)) this.near(...paper.cellsAt(p.x, p.y)); }
      if (p.pressed && this.inZone(p.x, p.y)) go = true;
    }
    const st = input.stick('walk'), push = Math.hypot(st.x, st.y) > 0.5;
    this.rest = push ? this.rest - dt : 0;
    if (push && this.rest <= 0) {
      this.rest = this.far < 0.02 ? 0.28 : 0.09;
      const dx = Math.abs(st.x) >= Math.abs(st.y) ? Math.sign(st.x) : 0, dy = dx ? 0 : -Math.sign(st.y);
      let d = 1e9, to: [number, number] | null = null;
      for (const [u, v] of this.places) { const a = (u - this.x) * dx + (v - this.y) * dy, b = Math.abs((u - this.x) * dy) + Math.abs((v - this.y) * dx); if (a > 0 && a + b * 1.5 < d) { d = a + b * 1.5; to = [u, v]; } }
      if (to) { [this.x, this.y] = to; this.set(); hear(this.s.ctx, 'tap', { volume: 0.15 }); }
    }
    this.far = push ? this.far + dt : 0;
    if (input.pressed('turn')) this.turn(false);
    if (input.pressed('turnBack')) { this.turn(false); this.turn(false); this.turn(false); }
    if (input.pressed('flip')) this.turn(true);
    return go;
  }
  /** Forgets a finger that has gone to something else. */
  drop(): void { this.grab = null; }
}
