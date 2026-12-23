// The field as it is seen: one picture for each cell, moved and zoomed as a whole. The rules are always ahead; what
// opens in a wave is only shown a little later.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CLOSED, FLAG, QUERY, type Field } from './rules';

export const PICTURES = ['tile1', 'tile2', 'tile3', 'down', 'open', 'n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n7', 'n8', 'flag', 'query', 'mine', 'hit', 'wrong'] as const;
type Picture = (typeof PICTURES)[number];
/** Every picture has a layer of its own: cells of one kind are then painted in one go. */
const LAYER = Object.fromEntries(PICTURES.map((p, i) => [p, i + 1])) as Record<Picture, number>;
export interface Area { x: number; y: number; w: number; h: number }
const LARGEST = 58, CLOSEST = 72;

export class View {
  /** The width of a cell now, and when everything is in sight. */
  cell: number;
  readonly fit: number;
  private x: number;
  private y: number;
  private cells: Actor[] = [];
  private shown: Picture[] = [];
  private built = 0;
  private calm = 0;
  private tray: Actor[] = [];
  private later: { at: number; i: number; picture: Picture; lift: boolean; then?: () => void }[] = [];
  private pressed: number[] = [];
  private lifted = 0;
  private time = 0;
  private rings: { i: number; parts: Actor[] }[] = [];
  constructor(private ctx: Ctx, private field: Field, private area: Area, start: number) {
    const { w, h } = field.size;
    this.fit = Math.min(area.w / w, area.h / h, LARGEST);
    this.cell = Math.max(this.fit, start);
    this.x = area.x; this.y = area.y;
    this.shown = Array.from(field.shown, (_, i) => this.picture(i));
    this.build();
  }
  get zooms(): boolean { return this.fit < LARGEST - 8; }

  /** What a cell looks like by the rules. */
  private picture(i: number): Picture {
    const f = this.field, s = f.shown[i];
    if (f.result === 'lost') {
      if (i === f.hit) return 'hit';
      if (f.mine[i]) return s === FLAG ? 'flag' : 'mine';
      if (s === FLAG) return 'wrong';
    }
    if (f.result === 'won' && f.mine[i]) return 'flag';
    if (s === FLAG) return 'flag';
    if (s === QUERY) return 'query';
    if (s > 0) return ('n' + s) as Picture;
    return s === 0 ? 'open' : (['tile1', 'tile2', 'tile3'] as const)[(i * 7 + ((i / f.size.w) | 0) * 5) % 3];
  }
  /** New actors in the size that is needed: the engine then takes the sharpest picture for it. */
  private build(): void {
    const { ctx } = this, c = (this.built = this.cell), { w, h } = this.field.size;
    const rect = (more: number, color: string, layer: number, radius: number): Actor => ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: w * c + more, height: h * c + more, color, radius }, layer });
    for (const a of [...this.cells, ...this.tray]) a.kill();
    this.tray = [rect(14, '#1a110d', -3, 8), rect(11, '#b08d4c', -2, 7), rect(8, '#241812', -1, 6)];
    this.cells = this.shown.map((p) => ctx.world.spawn({ x: 0, y: 0, image: p, size: { width: c, height: c }, layer: LAYER[p] }));
    this.place();
  }
  private place(): void {
    const { w, h } = this.field.size, c = this.cell, { area } = this, s = c / this.built;
    // The edge of the board never leaves the edge of its place; a board that fits stays in the middle.
    const inside = (v: number, mid: number, long: number, room: number): number => { const more = (long - room) / 2; return more <= 0 ? mid : Math.max(mid - more - 6, Math.min(mid + more + 6, v)); };
    this.x = inside(this.x, area.x, w * c, area.w); this.y = inside(this.y, area.y, h * c, area.h);
    for (const t of this.tray) { t.x = this.x; t.y = this.y; t.scaleX = t.scaleY = s; }
    this.cells.forEach((a, i) => {
      a.x = this.x + ((i % w) - (w - 1) / 2) * c; a.y = this.y - (Math.floor(i / w) - (h - 1) / 2) * c;
      a.scaleX = a.scaleY = s;
      a.visible = Math.abs(a.x) < 760 && Math.abs(a.y) < 620;
    });
    this.lay();
  }
  /** The cell at a point of the screen, -1 outside. */
  at(x: number, y: number): number {
    const { w, h } = this.field.size, cx = Math.floor((x - this.x) / this.cell + w / 2), cy = Math.floor((this.y - y) / this.cell + h / 2);
    return cx < 0 || cy < 0 || cx >= w || cy >= h ? -1 : cy * w + cx;
  }
  spot(i: number): { x: number; y: number } { return this.cells[i]; }
  pan(dx: number, dy: number): void { this.x += dx; this.y += dy; this.place(); }
  /** Larger or smaller; what lies at (x, y) stays there. */
  zoom(by: number, x = this.area.x, y = this.area.y): void {
    const c = Math.max(this.fit, Math.min(CLOSEST, this.cell * by)), k = c / this.cell;
    if (k === 1) return;
    this.x = x + (this.x - x) * k; this.y = y + (this.y - y) * k; this.cell = c;
    this.calm = 0.12;
    this.place();
  }
  /** Moves a cell into sight, for the cursor of the keys and for a hint. */
  show(i: number): void {
    const a = this.cells[i], { area, cell: c } = this, off = (v: number, mid: number, half: number): number => (v > mid + half ? mid + half - v : v < mid - half ? mid - half - v : 0);
    const dx = off(a.x, area.x, area.w / 2 - c * 1.5), dy = off(a.y, area.y, area.h / 2 - c * 1.5);
    if (dx || dy) this.pan(dx, dy);
  }

  private set(i: number, p: Picture, lift = false): void {
    const a = this.cells[i];
    if (lift && this.lifted < 90 && a.visible) {
      // The old tile comes off and fades away.
      this.lifted++;
      const c = this.cell, t = this.ctx.world.spawn({ x: a.x, y: a.y, image: this.shown[i] === 'down' ? 'tile1' : this.shown[i], size: { width: c, height: c }, layer: 24 });
      void t.tween({ y: a.y + c * 0.16, scaleX: 1.12, scaleY: 1.12, alpha: 0 }, 0.2, 'out').then(() => { this.lifted--; t.kill(); });
    }
    this.shown[i] = p; a.setImage(p); a.layer = LAYER[p];
  }
  /** Cells that opened, as a wave from the finger outwards. Returns how long it runs. */
  opened(list: { i: number; far: number }[]): number {
    const far = Math.max(...list.map((o) => o.far), 1), pace = Math.min(0.03, 0.42 / far);
    for (const o of list) this.later.push({ at: this.time + o.far * pace, i: o.i, picture: this.picture(o.i), lift: true });
    return far * pace;
  }
  /** A flag is set or taken away. */
  marked(i: number): void {
    const p = this.picture(i), a = this.cells[i], s = this.cell / this.built;
    this.set(i, p);
    if (p === 'flag') { a.layer = 23; a.scaleX = a.scaleY = s * 1.22; void a.tween({ scaleX: s, scaleY: s }, 0.16, 'out').then(() => { if (a.alive) a.layer = LAYER[this.shown[i]]; }); }
  }
  /** Shows how it ended, from the hit cell outwards or as light over the whole board. Returns how long it takes. */
  finish(tick: () => void): number {
    const f = this.field, { w, h } = f.size;
    if (f.result === 'lost') {
      this.set(f.hit, 'hit', true);
      let last = 0;
      this.shown.forEach((p, i) => {
        const to = this.picture(i);
        if (to === p || i === f.hit || f.shown[i] >= 0) return;
        const at = 0.35 + Math.min(1, Math.hypot((i % w) - (f.hit % w), ((i / w) | 0) - ((f.hit / w) | 0)) * 0.045);
        last = Math.max(last, at);
        this.later.push({ at: this.time + at, i, picture: to, lift: to === 'mine', then: tick });
      });
      return last + 0.5;
    }
    this.shown.forEach((p, i) => { if (f.mine[i] && p !== 'flag') this.later.push({ at: this.time + 0.3 + (i % w) * (0.6 / w), i, picture: 'flag', lift: false }); });
    // One strip of light for each column.
    for (let k = 0; k < w; k++) {
      const a = this.ctx.world.spawn({ x: this.x + (k - (w - 1) / 2) * this.cell, y: this.y, shape: { kind: 'rect', width: this.cell, height: h * this.cell, color: '#fff3cf' }, layer: 25 });
      a.alpha = 0;
      this.ctx.time.after(0.25 + k * (0.6 / w), () => { void a.tween({ alpha: 0.42 }, 0.25, 'out').then(() => a.tween({ alpha: 0 }, 0.6, 'in-out')).then(() => a.kill()); });
    }
    return 1.6;
  }
  /** Cells under the finger look pushed in. */
  press(list: number[]): void {
    for (const i of this.pressed) if (this.shown[i] === 'down') this.set(i, this.picture(i));
    this.pressed = list.filter((i) => this.field.shown[i] === CLOSED && this.shown[i].startsWith('tile'));
    for (const i of this.pressed) this.set(i, 'down');
  }
  /** Frames round cells: the cursor of the keys, a hint and the numbers it follows from. */
  ring(marks: { i: number; color: string }[]): void {
    for (const r of this.rings) for (const p of r.parts) p.kill();
    this.rings = marks.map((m) => ({ i: m.i, parts: [0, 1, 2, 3].map((k) => this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: k < 2 ? 100 : 10, height: k < 2 ? 10 : 100, color: m.color }, layer: 22 })) }));
    this.lay();
  }
  private lay(): void {
    const c = this.cell, thick = Math.max(3, c * 0.085);
    for (const r of this.rings) {
      const a = this.cells[r.i], d = (c - thick) / 2;
      r.parts.forEach((p, k) => { const flat = k < 2, s = k % 2 ? 1 : -1; p.x = a.x + (flat ? 0 : d * s); p.y = a.y + (flat ? d * s : 0); p.scaleX = flat ? c / 100 : thick / 10; p.scaleY = flat ? thick / 10 : c / 100; });
    }
  }
  update(dt: number): void {
    this.time += dt;
    if (this.later.length) {
      const now = this.later.filter((l) => l.at <= this.time);
      if (now.length) { this.later = this.later.filter((l) => l.at > this.time); for (const l of now) { this.set(l.i, l.picture, l.lift); l.then?.(); } }
    }
    // Once the zoom has come to rest the cells are made anew, sharp for their new size.
    if (this.calm > 0 && (this.calm -= dt) <= 0 && Math.abs(this.cell / this.built - 1) > 0.02) this.build();
  }
}
