// The sheet of paper: how it looks, and how it is folded and opened by hand.
// A fold is shown by two flat pictures, the side one sees before the paper stands upright and the side one sees after.
import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { mix, noise, rgba } from './brush';
import { clamp, easeBoth, type Stage } from './kit';
import { nextFolds, type Fold } from './rules';
import { hear } from './sounds';

// ───────── How the paper looks ─────────

/** The first is there from the start, the others are for coloured scraps. */
export const COLORS = ['#d3222e', '#2f62b8', '#1d8a5f', '#8f46a8', '#e58f16', '#e0628a', '#e9eef0'];
const pattern: ((x: number, y: number) => number)[] = [
  () => 0,
  (x, y) => (Math.hypot(x * 1.5 - Math.round(x * 1.5), y * 1.5 - Math.round(y * 1.5)) < 0.17 ? 1 : 0),
  (x, y) => (((x + y) * 1.2 + 100) % 1 < 0.16 ? 1 : 0),
  (x, y) => { const row = Math.floor(y * 1.6), u = x * 0.8 + (row % 2) * 0.5, d = Math.hypot((u - Math.floor(u) - 0.5) * 2, (y * 1.6 - row - 1) * 1.1); return Math.abs(d - 0.9) < 0.09 || Math.abs(d - 0.5) < 0.09 ? 1 : 0; },
  (x, y) => { const u = x * 0.75 - Math.round(x * 0.75), v = y * 0.75 - Math.round(y * 0.75), r = Math.hypot(u, v), a = Math.atan2(v, u); return r < 0.3 && Math.abs(Math.sin(a * 3)) * r < 0.032 ? 1 : 0; },
  (x, y) => ((Math.floor(x * 1.5) + Math.floor(y * 1.5)) % 2 ? 0.55 : 0),
];
export const PATTERNS = pattern.length;
export interface Look { color: number; pattern: number }
const P = 48, S = 12 * P;
let made = '', front = new Uint8ClampedArray(0), back = new Uint8ClampedArray(0);
export const backOf = (c: string): string => (c === COLORS[6] ? '#b9c9d3' : mix(c, '#ffffff', 0.42));
/** Long soft fibres and a little cloud, so that it is paper and not a red square. */
function weave(look: Look): void {
  const id = look.color + ':' + look.pattern;
  if (id === made) return;
  made = id;
  front = new Uint8ClampedArray(S * S * 3); back = new Uint8ClampedArray(S * S * 3);
  const a = rgba(COLORS[look.color]), b = rgba(backOf(COLORS[look.color])), t = rgba(look.color === 6 ? '#9db4c4' : '#ffdf9a'), motif = pattern[look.pattern];
  for (let y = 0, i = 0; y < S; y++) for (let x = 0; x < S; x++, i += 3) {
    const f = noise(x * 0.35, y * 0.045, 3) + noise(x * 0.05, y * 0.4, 4), m = 1 + (f - 1) * 0.11 + (noise(x * 0.012, y * 0.012, 6) - 0.5) * 0.12, k = motif(x / P, y / P) * 0.62;
    for (let j = 0; j < 3; j++) { front[i + j] = (a[j] + (t[j] - a[j]) * k) * m; back[i + j] = b[j] * m; }
  }
}
type Where = (x: number, y: number) => boolean;
/** Fills a picture: `at` tells which place of the paper (in cells) a point of the picture shows, `solid` whether there is paper. A flat colour instead of the fibres makes a silhouette. */
function fill(ctx: Ctx, name: string, w: number, h: number, size: [number, number], at: (u: number, v: number) => [number, number], solid: Where, face: Uint8ClampedArray | string): void {
  const data = new Uint8ClampedArray(w * h * 4), flat = typeof face === 'string' ? rgba(face) : null;
  for (let v = 0, i = 0; v < h; v++) for (let u = 0; u < w; u++, i += 4) {
    let n = 0;
    for (const [du, dv] of SUB) { const [x, y] = at(u + du, v + dv); if (x >= 0 && y >= 0 && x < 12 && y < 12 && solid(x, y)) n++; }
    if (!n) continue;
    if (flat) { data[i] = flat[0]; data[i + 1] = flat[1]; data[i + 2] = flat[2]; }
    else { const [x, y] = at(u + 0.5, v + 0.5), k = (Math.min(S - 1, Math.max(0, Math.floor(y * P))) * S + Math.min(S - 1, Math.max(0, Math.floor(x * P)))) * 3, f = face as Uint8ClampedArray; data[i] = f[k]; data[i + 1] = f[k + 1]; data[i + 2] = f[k + 2]; }
    data[i + 3] = n * 63.75;
  }
  paint(ctx).write(name, { width: w, height: h, data: data }, { width: size[0], height: size[1] });
}
const SUB = [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]];
const kept = new Set<string>();
/** An opened paper as a picture of its own, `side` units wide. */
export function sheetPicture(ctx: Ctx, name: string, side: number, cut: Where, look: Look, fresh = false): string {
  if (!fresh && kept.has(name)) return name;
  kept.add(name);
  weave(look);
  const n = Math.min(S, Math.ceil(side * 1.7));
  fill(ctx, name, n, n, [side, side], (u, v) => [u / n * 12, v / n * 12], (x, y) => !cut(x, y), front);
  return name;
}
/** A card of paper for the box: 0 to 5 colours, 6 to 10 patterns. */
export function samplePicture(ctx: Ctx, i: number): string {
  const name = 'sample' + i, n = 170, data = new Uint8ClampedArray(n * n * 4), base = COLORS[i < 6 ? i + 1 : 0], a = rgba(base), b = rgba(backOf(base)), motif = pattern[i < 6 ? 0 : i - 5];
  for (let y = 0, k = 0; y < n; y++) for (let x = 0; x < n; x++, k += 4) {
    // One corner is turned over, so that the back is seen as well.
    const d = x + n - y - n * 1.36, over = d > 0;
    if (over && d > n * 0.3) continue;
    const m = 1 + (noise(x * 0.5, y * 0.07, 3) - 0.5) * 0.12, t = over ? 0 : motif(x / 34, y / 34) * 0.62, c = over ? b : a, g = [255, 223, 154], dark = d > -7 && !over ? 0.72 : 1;
    for (let j = 0; j < 3; j++) data[k + j] = (c[j] + (g[j] - c[j]) * t) * m * dark;
    data[k + 3] = 255;
  }
  paint(ctx).write(name, { width: n, height: n, data: data }, { width: 100, height: 100 });
  return name;
}
export const inCells = (holes: Set<number> | number[]): Where => { const s = holes instanceof Set ? holes : new Set(holes); return (x, y) => s.has(Math.floor(y) * 12 + Math.floor(x)); };
/** Pictures of patterns must be made anew when the paper changes. */
export function forgetSheets(ctx: Ctx): void { for (const n of kept) paint(ctx).drop(n); kept.clear(); }

// ───────── Folding ─────────

const under = (f: string, x: number, y: number): boolean => (f === 'V' ? x <= 6 : f === 'H' ? y <= 6 : f === 'D' ? x <= y : x + y <= 12);
export const region = (folds: string): Where => (x, y) => { for (const f of folds) if (!under(f, x, y)) return false; return true; };
/** Direction from the fold to the flap that comes over, as an angle on the screen. */
const TURN: Record<string, number> = { V: 0, H: -90, D: 45, A: -45 };
const R = 6 * Math.SQRT2;
export interface View { x: number; y: number; k: number }
export function viewOf(folds: string): View {
  const half = folds.includes('V') || (folds.includes('D') && folds.includes('A')), low = folds.includes('H'), w = half ? 6 : 12, h = low ? 6 : 12;
  return { x: w / 2, y: h / 2, k: Math.min(528 / Math.max(w, h), 76) };
}
/** The point of the flap one takes hold of, in cells. */
function tipOf(folds: string, f: Fold): [number, number] {
  const V = folds.includes('V'), H = folds.includes('H');
  return f === 'V' ? [12, H ? 3 : 6] : f === 'H' ? [V ? 3 : folds ? 0 : 6, 12] : f === 'D' ? [V ? 6 : 12, 0] : [12, 12];
}
const over = (f: Fold, [x, y]: [number, number]): [number, number] => (f === 'V' ? [12 - x, y] : f === 'H' ? [x, 12 - y] : f === 'D' ? [y, x] : [12 - y, 12 - x]);

export interface Grip { fold: Fold; opens: boolean; pic: Actor; arrow: Actor; mark: Actor; x: number; y: number }
const BASE = 44;

export class Paper {
  folds = '';
  busy = false;
  view: View = viewOf('');
  grips: Grip[] = [];
  /** Which folds may be made now; opening is always possible. */
  allowed: (f: Fold) => boolean = () => true;
  /** Called when a fold or an opening has come to its end. */
  changed: (opened: boolean) => void = () => undefined;
  private body: Actor; private flapA: Actor; private flapB: Actor; private shade: Actor; private stack: Actor[] = [];
  private from = ''; private fold: Fold = 'V'; private at = 0; private held: { x: number; y: number; far: number; moved: boolean; opens: boolean } | null = null;

  constructor(readonly s: Stage, readonly px: number, readonly py: number, public look: Look, public cut: Where, readonly layer = 10) {
    const pic = (z: number): Actor => { const a = s.sheet.add(s.ctx.world.spawn({ x: px, y: py, image: 'blank', layer: layer + z })); return a; };
    s.pic('blank', 0, 0, layer).visible = false;
    this.shade = pic(-0.5);
    for (let i = 6; i >= 0; i--) this.stack[i] = pic(-0.1 - i * 0.04);
    this.body = pic(0); this.flapA = pic(0.6); this.flapB = pic(0.6);
  }
  place(x: number, y: number, v = this.view): { x: number; y: number } { return { x: this.px + (x - v.x) * v.k, y: this.py - (y - v.y) * v.k }; }
  cellsAt(x: number, y: number): [number, number] { return [(x - this.px) / this.view.k + this.view.x, (this.py - y) / this.view.k + this.view.y]; }

  private whole(name: string, folds: string, back_: boolean): void { const r = region(folds), n = S; weave(this.look); fill(this.s.ctx, name, n, n, [12 * BASE, 12 * BASE], (u, v) => [u / P, v / P], (x, y) => r(x, y) && !this.cut(x, y), back_ ? back : front); }
  /** Paints what lies on the table after a snip, a fold or a step back. */
  refresh(): void {
    const { ctx } = this.s, r = region(this.folds), c = COLORS[this.look.color], half = (n: string, t: string): void => fill(ctx, n, S / 2, S / 2, [12 * BASE, 12 * BASE], (u, v) => [u / P * 2, v / P * 2], (x, y) => r(x, y) && !this.cut(x, y), t);
    this.whole('hand', this.folds, this.folds !== '');
    half('edgeA', mix(c, '#1a0f1c', 0.35)); half('edgeB', mix(c, '#ffffff', 0.62)); half('edgeS', '#0a1220');
    this.view = viewOf(this.folds);
    this.body.setImage('hand');
    this.flapA.visible = this.flapB.visible = false;
    this.lay(2 ** this.folds.length - 1);
    this.makeGrips();
  }
  private lay(n: number): void {
    const v = this.view, p = this.place(6, 6), k = v.k / BASE, set = (a: Actor, x: number, y: number): void => { a.visible = true; a.x = x; a.y = y; a.scaleX = a.scaleY = k; };
    this.body.setImage('hand'); set(this.body, p.x, p.y);
    this.stack.forEach((a, i) => { if (i < n) { a.setImage(i % 2 ? 'edgeB' : 'edgeA'); set(a, p.x + (i + 1) * 2.3, p.y - (i + 1) * 2.6); } else a.visible = false; });
    this.shade.setImage('edgeS'); set(this.shade, p.x + 6 + n * 2.4, p.y - 9 - n * 2.8); this.shade.alpha = 0.4;
  }
  /** Gets the pictures ready for one fold, made or opened. */
  private ready(from: string, f: Fold): void {
    const { ctx } = this.s, inside = region(from), n = Math.ceil(R * 40), t = TURN[f] * Math.PI / 180, c = Math.cos(t), s = Math.sin(t), size: [number, number] = [R * BASE, 2 * R * BASE];
    const spot = (u: number, v: number): [number, number] => [6 + u * c + v * s, 6 - u * s + v * c], solid: Where = (x, y) => inside(x, y) && !under2(f, x, y) && !this.cut(x, y);
    this.from = from; this.fold = f; this.busy = true;
    this.clearGrips();
    this.whole('hand', from + f, from !== '');
    fill(ctx, 'flapA', n, 2 * n, size, (u, v) => spot(u / 40, v / 40 - R), solid, from ? back : front);
    fill(ctx, 'flapB', n, 2 * n, size, (u, v) => spot(R - u / 40, v / 40 - R), solid, back);
    this.flapA.setImage('flapA'); this.flapB.setImage('flapB');
    for (const a of [this.flapA, this.flapB]) a.angle = TURN[f];
    this.stack.forEach((a) => { a.visible = false; });
  }
  /** 0 is open, 1 is folded. */
  private show(k: number): void {
    this.at = k;
    const a = viewOf(this.from), b = viewOf(this.from + this.fold), z = this.held ? (this.held.opens ? 1 : 0) : k, v = this.view = { x: a.x + (b.x - a.x) * z, y: a.y + (b.y - a.y) * z, k: a.k + (b.k - a.k) * z };
    const p = this.place(6, 6), c = Math.cos(k * Math.PI), t = TURN[this.fold] * Math.PI / 180, q = v.k / BASE, far = R / 2 * v.k * c;
    this.body.x = p.x; this.body.y = p.y; this.body.scaleX = this.body.scaleY = q; this.body.visible = true;
    this.shade.visible = false;
    this.flapA.visible = c > 0.01; this.flapB.visible = c < -0.01;
    for (const f of [this.flapA, this.flapB]) { f.x = p.x + Math.cos(t) * far; f.y = p.y + Math.sin(t) * far + (1 - Math.abs(c)) * 10; f.scaleX = Math.max(0.01, Math.abs(c)) * q; f.scaleY = q * (1 + (1 - Math.abs(c)) * 0.035); }
  }
  private async swing(to: number): Promise<void> {
    const a = this.at, held = this.held, v0 = held ? (held.opens ? 1 : 0) : a;
    // The table comes nearer or goes back only now, so that the hand does not lose the paper.
    this.held = null;
    await this.s.run(0.2 + 0.36 * Math.abs(to - a), (k) => {
      const e = easeBoth(k), now = a + (to - a) * e;
      this.show(now);
      if (held) { const p = viewOf(this.from), q = viewOf(this.from + this.fold), z = v0 + (to - v0) * e; this.view = { x: p.x + (q.x - p.x) * z, y: p.y + (q.y - p.y) * z, k: p.k + (q.k - p.k) * z }; this.settle(now); }
    });
    this.folds = to ? this.from + this.fold : this.from;
    this.busy = false;
    this.refresh();
  }
  private settle(k: number): void { const v = this.view, p = this.place(6, 6), c = Math.cos(k * Math.PI), t = TURN[this.fold] * Math.PI / 180, q = v.k / BASE, far = R / 2 * v.k * c; this.body.x = p.x; this.body.y = p.y; this.body.scaleX = this.body.scaleY = q; for (const f of [this.flapA, this.flapB]) { f.x = p.x + Math.cos(t) * far; f.y = p.y + Math.sin(t) * far; f.scaleX = Math.max(0.01, Math.abs(c)) * q; f.scaleY = q; } }

  async bend(f: Fold): Promise<void> {
    if (this.busy || !nextFolds(this.folds).includes(f) || !this.allowed(f)) return;
    this.ready(this.folds, f); this.show(0);
    hear(this.s.ctx, 'fold', { rate: 1.08 - this.folds.length * 0.09, volume: 0.8 });
    await this.swing(1);
    this.changed(false);
  }
  async open(): Promise<void> {
    if (this.busy || !this.folds) return;
    const f = this.folds[this.folds.length - 1] as Fold, from = this.folds.slice(0, -1);
    this.ready(from, f); this.show(1);
    hear(this.s.ctx, 'open' + (from.length + 1), { volume: 0.85 });
    await this.swing(0);
    this.changed(true);
  }

  // ───────── The round grips one drags or taps ─────────

  clearGrips(): void { for (const g of this.grips) { g.pic.kill(); g.arrow.kill(); g.mark.kill(); } this.grips = []; }
  makeGrips(): void {
    this.clearGrips();
    const list: [Fold, boolean][] = nextFolds(this.folds).filter((f) => this.allowed(f)).map((f) => [f, false]);
    if (this.folds) list.push([this.folds[this.folds.length - 1] as Fold, true]);
    for (const [f, opens] of list) {
      const from = opens ? this.folds.slice(0, -1) : this.folds, tip = tipOf(from, f), p = this.place(...(opens ? over(f, tip) : tip)), t = (TURN[f] + (opens ? 180 : 0)) * Math.PI / 180, gap = f === 'D' || f === 'A' ? 30 : 42, x = p.x + Math.cos(t) * gap, y = p.y + Math.sin(t) * gap;
      const pic = this.s.pic(opens ? 'gripOpen' : 'grip', x, y, this.layer + 3), arrow = this.s.pic(opens ? 'arrowOut' : 'arrowIn', x, y, this.layer + 3.1);
      arrow.angle = TURN[f] + (opens ? 0 : 180);
      const mark = this.s.sheet.add(this.s.ctx.world.spawn({ x: x, y: y, tags: ['button', (opens ? 'open-' : 'fold-') + f] }));
      this.grips.push({ fold: f, opens: opens, pic: pic, arrow: arrow, mark: mark, x: x, y: y });
    }
  }
  /** Follows the finger. True while the paper has it. */
  hand(free: boolean): boolean {
    const p = this.s.ctx.input.pointer, h = this.held;
    if (h) {
      const c = this.place(6, 6), t = TURN[this.fold] * Math.PI / 180, d = (p.x - c.x) * Math.cos(t) + (p.y - c.y) * Math.sin(t);
      if (p.down) { if (Math.hypot(p.x - h.x, p.y - h.y) > 14) h.moved = true; if (h.moved) this.show(Math.acos(clamp(d / h.far, -1, 1)) / Math.PI); return true; }
      const to = h.moved ? (h.opens ? (this.at < 0.66 ? 0 : 1) : this.at > 0.34 ? 1 : 0) : h.opens ? 0 : 1, turned = to === (h.opens ? 0 : 1);
      if (turned) hear(this.s.ctx, h.opens ? 'open' + (this.from.length + 1) : 'fold', { volume: 0.8 });
      void this.swing(to).then(() => { if (turned) this.changed(h.opens); });
      return true;
    }
    if (!free || this.busy || !p.pressed) return this.busy;
    const g = this.grips.find((q) => Math.hypot(q.x - p.x, q.y - p.y) < 46);
    if (!g) return false;
    const from = g.opens ? this.folds.slice(0, -1) : this.folds;
    this.ready(from, g.fold);
    this.held = { x: p.x, y: p.y, far: 1, moved: false, opens: g.opens };
    this.show(g.opens ? 1 : 0);
    const c = this.place(6, 6), t = TURN[g.fold] * Math.PI / 180;
    this.held.far = Math.max(60, Math.abs((p.x - c.x) * Math.cos(t) + (p.y - c.y) * Math.sin(t)));
    return true;
  }
}
/** Not on the staying side; the line itself belongs to both. */
const under2 = (f: string, x: number, y: number): boolean => (f === 'V' ? x < 6 : f === 'H' ? y < 6 : f === 'D' ? x < y : x + y < 12);
