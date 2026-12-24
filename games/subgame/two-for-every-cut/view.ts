// The wall on screen: bricks, windows, stones, pots, the two plants drawn stroke by stroke, and the saved street.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { ART, wall as wallArt } from './art';
import { line, lum, mix, noise, Sheet, type P } from './brush';
import { back, look, type Stage } from './kit';
import { WALLS } from './levels';
import { DX, DY, type Garden, type Wall } from './rules';

// ───────── What is kept ─────────
export type ToolName = 'rice' | 'twine' | 'bud';
export const TOOLS: ToolName[] = ['rice', 'twine', 'bud'];
export const PRICE: Record<ToolName, number> = { rice: 15, twine: 25, bud: 35 };
export interface Saved { best: number[]; gain: number[]; petals: number; tools: ToolName[]; with: ToolName | ''; glazes: number[]; glaze: number; fails: number[]; watered: boolean[]; own: { code: string; best: number }[]; ended: boolean; helped: number }
const NEW: Saved = { best: [], gain: [], petals: 0, tools: [], with: '', glazes: [0], glaze: 0, fails: [], watered: [], own: [], ended: false, helped: 0 };
export const load = (ctx: Ctx): Saved => ({ ...JSON.parse(JSON.stringify(NEW)) as Saved, ...ctx.save.get<Partial<Saved>>('street', {}) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('street', s);
export const isOpen = (s: Saved, i: number): boolean => { const c = Math.floor(i / 3); for (let k = 0; k < c; k++) if ([0, 1, 2].filter((j) => s.best[k * 3 + j]).length < 2) return false; return true; };
export const houseDone = (s: Saved, h: number): boolean => [0, 1, 2].filter((j) => s.best[h * 3 + j]).length >= 2 && isOpen(s, h * 3);
export const nextWall = (s: Saved): number => { for (let i = 0; i < 24; i++) if (!s.best[i] && isOpen(s, i)) return i; return 23; };

// ───────── A wall and what hangs on it ─────────
export class WallView {
  readonly cell: number; readonly x0: number; readonly y0: number;
  readonly pots = new Map<number, Actor>(); readonly panes = new Map<number, Actor>(); readonly flowers = new Map<number, Actor>(); readonly halos = new Map<number, Actor>();
  constructor(readonly s: Stage, readonly w: number, readonly h: number, cy: number, maxW: number, maxH: number) {
    this.cell = Math.min(maxW / w, maxH / h, 88);
    this.x0 = -w * this.cell / 2; this.y0 = cy - h * this.cell / 2;
    const name = `wall-${w}x${h}`, art = wallArt(w, h, this.cell);
    ART[name] = ART[name] ?? art;
    s.pic(name, 0, cy, 1);
  }
  at(c: number): P { return this.xy(c % this.w, Math.floor(c / this.w)); }
  xy(x: number, y: number): P { return [this.x0 + (x + 0.5) * this.cell, this.y0 + (y + 0.5) * this.cell]; }
  cellAt(x: number, y: number): number { const a = Math.floor((x - this.x0) / this.cell), b = Math.floor((y - this.y0) / this.cell); return a < 0 || b < 0 || a >= this.w || b >= this.h ? -1 : a + b * this.w; }
  furnish(l: Wall, glaze: number): void {
    const k = this.cell / 100;
    for (const c of l.stones) { const [x, y] = this.at(c); this.s.pic('stone', x, y, 6, { w: 100 * k }); }
    // What the player wants stands in light: the pots glow, one after the other a little more.
    l.pots.forEach((c, i) => { const [x, y] = this.at(c), g = this.s.pic('goal', x, y, 7, { w: 210 * k }); this.halos.set(c, g); this.s.each(() => { if (g.alive) g.alpha = 0.78 + 0.22 * Math.sin(this.s.now * 2.2 - i); }); });
    for (const c of l.windows) { const [x, y] = this.at(c); this.panes.set(c, this.s.pic('pane', x, y, 14, { w: 104 * k })); }
    for (const c of l.pots) { const [x, y] = this.at(c); this.pots.set(c, this.s.pic('pot-' + glaze, x, y - 4 * k, 15, { w: 92 * k })); }
    const [rx, ry] = this.xy(l.w >> 1, 0);
    this.s.pic('root', rx, ry - this.cell * 0.42, 9, { w: 130 * k });
  }
  bloom(c: number): void {
    const [x, y] = this.at(c), k = this.cell / 100;
    [[0, 24, 1, 0], [-22, 12, 0.6, 1], [22, 14, 0.66, 2]].forEach(([dx, dy, z, i]) => {
      const f = this.s.pic('flower-' + ((c + i * 2) % 6), x + dx * k, y + dy * k, 16, { w: 62 * k });
      if (!i) this.flowers.set(c, f);
      f.scaleX = f.scaleY = 0.01;
      void this.s.wait(i * 0.12).then(() => this.s.run(0.45, (t) => { if (f.alive) { f.scaleX = f.scaleY = Math.max(0.01, t * z); f.angle = (1 - t) * 60; } }, back));
    });
    this.s.fx.burst('leaves', x, y + 10, { scale: 0.6 });
  }
}

// ───────── The plants ─────────
interface Seg { a: P; b: P; up: number; n: number; grey: boolean; leaves: Actor[] }
export class Plants {
  private readonly p: Pixels; private readonly sheet: Sheet; private readonly ox: number; private readonly oy: number;
  segs: Seg[] = []; private age = 0;
  constructor(readonly v: WallView) {
    const { s, cell, w, h } = v, W = Math.ceil(w * cell + 20), H = Math.ceil(h * cell + 20), k = 1.25;
    this.ox = 0; this.oy = v.y0 + h * cell / 2;
    this.p = pixels(s.ctx, { x: this.ox, y: this.oy, width: W, height: H, cols: Math.round(W * k), rows: Math.round(H * k), layer: 10, smooth: true });
    this.sheet = new Sheet(W, H, k, this.p.data);
  }
  private pt(q: P): P { return [q[0] - this.ox, q[1] - this.oy]; }
  /** Points of a piece from the middle of the one before to `t` of its own way. */
  private way(g: Seg, t: number): P[] {
    const u = g.up >= 0 ? this.segs[g.up] : null, a = this.pt(g.a), b = this.pt(g.b), o: P[] = [];
    if (u) {
      const c = this.pt(u.a), m: P = [(c[0] + a[0]) / 2, (c[1] + a[1]) / 2], e: P = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], end = Math.min(1, t * 2);
      for (let i = 0; i <= 5; i++) { const q = i / 5 * end, r = 1 - q; o.push([r * r * m[0] + 2 * r * q * a[0] + q * q * e[0], r * r * m[1] + 2 * r * q * a[1] + q * q * e[1]]); }
      if (t > 0.5) o.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
    } else o.push(a, [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
    return o;
  }
  private stroke(g: Seg, t: number): void {
    const { cell } = this.v, old = Math.min(1, (this.age - g.n) / 14), w = cell * (0.105 + 0.125 * old) * (g.grey ? 1.05 : 1), q = this.way(g, t);
    const c = g.grey ? mix('#7f8f86', '#6d7a70', old) : mix('#9cc05a', '#7a8648', old), d = g.grey ? '#4f5f58' : '#4c6b38';
    s2(this.sheet, q, w, (x, y) => lum(c, 0.9 + noise(x / 7, y / 7) * 0.26));
    s2(this.sheet, q.map(([x, y]) => [x - w * 0.16, y + w * 0.18] as P), w * 0.26, () => [255, 255, 235, 0.3]);
    this.sheet.put(line(q, w + 3.4, 1), d, { mode: 'under', alpha: 0.95 });
  }
  /** Draws everything anew: older parts have become thicker. */
  redraw(age: number): void {
    this.age = age;
    this.sheet.clear();
    for (const g of this.segs) { this.stroke(g, 1); for (const l of g.leaves) if (!g.grey && age - g.n > 2) l.setImage(look(this.v.s.ctx, 'leaf')); }
    this.p.paint();
  }
  add(from: number, to: number, up: number, grey: boolean): number { this.segs.push({ a: this.v.at(from), b: this.v.at(to), up, n: ++this.age, grey, leaves: [] }); return this.segs.length - 1; }
  /** The piece grows in so many seconds: first it feels its way, then the body follows. */
  async grow(i: number, seconds: number): Promise<void> {
    const g = this.segs[i], { s, cell } = this.v;
    if (seconds > 0) await s.run(seconds, (t) => { if (t > 0) { this.stroke(g, t); this.p.paint(); } }, (t) => (t < 0.35 ? t * 0.5 : 0.175 + (t - 0.35) * 1.27));
    else { this.stroke(g, 1); this.p.paint(); }
    const ang = Math.atan2(g.b[1] - g.a[1], g.b[0] - g.a[0]) * 180 / Math.PI, k = cell / 94;
    for (const [t, q] of [[0.35, i % 2 ? 1 : -1], [0.8, i % 2 ? -1 : 1]]) {
      if (g.grey && t > 0.5) continue;
      const a = ang + q * (g.grey ? 40 : 58), z = (g.grey ? 0.72 : 0.62 + (i * 7 % 5) * 0.05) * k, r = a * Math.PI / 180;
      const l = s.pic(g.grey ? 'leaf-kudzu' : 'leaf-young', g.a[0] + (g.b[0] - g.a[0]) * t + Math.cos(r) * 22 * z, g.a[1] + (g.b[1] - g.a[1]) * t + Math.sin(r) * 22 * z, g.grey ? 11 : 12, { angle: a });
      g.leaves.push(l);
      if (seconds > 0) void s.run(0.35, (e) => { if (l.alive) l.scaleX = l.scaleY = Math.max(0.01, e * z); }, back); else l.scaleX = l.scaleY = z;
    }
  }
  leaves(grey = false): Actor[] { return this.segs.filter((g) => g.grey === grey).flatMap((g) => g.leaves); }
  sway(now: number): void { this.segs.forEach((g, i) => g.leaves.forEach((l, j) => { l.angle += Math.sin(now * 1.3 + i + j) * 0.05; })); }
}
const s2 = (sh: Sheet, q: P[], w: number, ink: (x: number, y: number) => [number, number, number, number]): void => { sh.put(line(q, w, 1), ink); };

/** Where the head of a shoot is drawn. */
export const tipAt = (v: WallView, g: Garden, i: number): P => { const t = g.tips[i], [x, y] = v.xy(t.x, t.y), r = v.cell * 0.34 / Math.hypot(DX[t.d], DY[t.d]); return [x + DX[t.d] * r, y + DY[t.d] * r]; };
export const angleOf = (d: number): number => 90 - d * 45;
export const wallsDone = (s: Saved): number => WALLS.filter((_, i) => s.best[i]).length;
