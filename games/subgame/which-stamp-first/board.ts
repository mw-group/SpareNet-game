// Which Stamp Went First, the paper and the stamps as they are handled: drag, choose, move, stamp, peel.
import type { Actor } from '../../../engine/api/core';
import { clamp, easeIn, easeOut, L, type Stage } from './kit';
import { fits, high, SIZE, squares, wide, type Put, type Stamp } from './rules';
import { hear, knock } from './sounds';

export const CELL = 72, LEFT = -288, TOP = 226, MIDDLE = TOP - 288;
export interface Placed { i: number; st: Stamp; x: number; y: number }
interface Tile { face: Actor; back: Actor; x: number; y: number; k: number }
export interface Wishes {
  /** Where the stamps lie: middle and scale of number i. */
  place: (i: number, n: number) => [number, number, number];
  /** A stamp of the tray can be used again and again. */
  reuse?: boolean;
  /** May one more be put down? Says why not by itself. */
  can: () => boolean;
  /** After every stamp and every peeling. */
  changed: (put: boolean) => void;
  /** The squares under the ghost, while there is one. */
  ghost?: (cells: number[]) => void;
}

export class Desk {
  placed: Placed[] = [];
  items: Stamp[] = [];
  /** Nothing can be moved while true. */
  locked = false;
  chosen = -1;
  private s: Stage;
  private w: Wishes;
  private cells: Actor[] = [];
  private tiles: Tile[] = [];
  private ghosts: Actor[] = [];
  private edge: Actor;
  private col = 2;
  private row = 2;
  private onPaper = false;
  private drag: { from: number; dx: number; dy: number; x0: number; y0: number } | null = null;
  private busy = 0;
  private held = 0;
  private hands: Actor;
  private was = [0, 0];

  constructor(s: Stage, items: Stamp[], wishes: Wishes) {
    this.s = s; this.w = wishes;
    s.pic('paper', 4, MIDDLE - 6, L.desk);
    for (let c = 0; c < SIZE * SIZE; c++) { const a = s.pic('cell-0', LEFT + 36 + (c % SIZE) * CELL, TOP - 36 - Math.floor(c / SIZE) * CELL, L.ink); a.visible = false; this.cells.push(a); }
    for (let k = 0; k < 16; k++) { const a = s.pic('cell-0', 0, 0, L.over); a.alpha = 0.72; a.visible = false; this.ghosts.push(a); }
    this.edge = s.pic('edge-0', 0, 0, L.over + 1); this.edge.visible = false;
    this.hands = s.pic('hand', 0, 0, L.held + 4, 1.6); this.hands.visible = false;
    this.deal(items);
    s.each((dt) => this.tick(dt));
  }

  /** Lays stamps into the tray. */
  deal(items: Stamp[]): void {
    for (const t of this.tiles) { t.face.kill(); t.back.kill(); }
    this.items = items;
    this.tiles = items.map((st, i) => { const [x, y, k] = this.w.place(i, items.length); return { back: this.s.pic('tile', x, y, L.desk, k), face: this.s.pic(`face-${st.shape}-${st.color}`, x, y + 4, L.desk + 1, k * 0.86), x: x, y: y, k: k }; });
    this.show();
  }
  free(i: number): boolean { return !!this.w.reuse || !this.placed.some((p) => p.i === i); }
  get puts(): Put[] { return this.placed; }
  get picture(): number[] { const out = new Array<number>(64).fill(-1); for (const p of this.placed) for (const c of squares(p.st, { i: 0, x: p.x, y: p.y })) out[c] = p.st.color; return out; }

  /** Paints the paper; `n` stamps of all, for the quick show at the end. */
  show(n = this.placed.length): void {
    const all = this.placed; this.placed = all.slice(0, n);
    const pic = this.picture; this.placed = all;
    this.cells.forEach((a, c) => { a.visible = pic[c] >= 0; if (pic[c] >= 0) a.setImage(this.s.art.need('cell-' + pic[c])); });
    this.tiles.forEach((t, i) => { const free = this.free(i); t.face.visible = free; t.back.setImage(this.s.art.need(!free ? 'slot' : i === this.chosen ? 'tile-on' : 'tile')); });
  }

  choose(i: number, centre = true): void {
    this.chosen = i; this.onPaper = i >= 0 && centre;
    if (i >= 0) { const st = this.items[i]; hear(this.s.ctx, 'pick'); if (centre) { this.col = clamp(this.col, 0, SIZE - wide(st.shape)); this.row = clamp(this.row, 0, SIZE - high(st.shape)); } }
    this.show();
  }

  private stampIt(): void {
    const i = this.chosen, st = this.items[i], x = this.col, y = this.row, s = this.s;
    if (i < 0 || !fits(st, x, y)) return;
    if (!this.w.can()) { this.choose(-1); return; }
    this.placed.push({ i: i, st: st, x: x, y: y });
    if (!this.w.reuse) this.chosen = -1; this.onPaper = false; this.busy = 0.26;
    const px = LEFT + (x + wide(st.shape) / 2) * CELL, py = TOP - (y + high(st.shape) / 2) * CELL, knob = s.pic('knob-' + st.color, px, py + 240, L.held);
    this.ghosts.forEach((g) => { g.visible = false; });
    this.tiles.forEach((t, k) => { if (k === i && !this.w.reuse) { t.face.visible = false; t.back.setImage(s.art.need('slot')); } });
    void s.run(0.11, (k) => { knob.y = py + 74 + 170 * (1 - easeIn(k)); }).then(() => {
      knock(s.ctx, st.shape); this.show();
      for (const c of squares(st, { i: 0, x: x, y: y })) if (c % 2 === 0) s.fx.burst({ image: s.art.need('drop-' + st.color), count: 1, speed: [40, 150], life: [0.2, 0.4], size: [8, 14], gravity: 300 }, LEFT + 36 + (c % SIZE) * CELL, TOP - 36 - Math.floor(c / SIZE) * CELL);
      this.w.changed(true);
      return s.run(0.09, (k) => { knob.scaleY = 1 - 0.16 * Math.sin(k * Math.PI); knob.y = py + 74 - 12 * Math.sin(k * Math.PI); });
    }).then(() => s.run(0.2, (k) => { knob.y = py + 74 + 130 * easeOut(k); knob.alpha = 1 - k; })).then(() => knob.kill());
  }

  /** Takes the uppermost stamp off again. */
  peel(quiet = false): void {
    const p = this.placed.pop(); if (!p) { hear(this.s.ctx, 'nope'); return; }
    const s = this.s, to = this.tiles[p.i], x = LEFT + (p.x + wide(p.st.shape) / 2) * CELL, y = TOP - (p.y + high(p.st.shape) / 2) * CELL;
    if (!quiet) {
      hear(s.ctx, 'peel'); this.show();
      if (!this.w.reuse) { to.face.visible = false; to.back.setImage(s.art.need('slot')); }
      const a = s.pic(`face-${p.st.shape}-${p.st.color}`, x, y, L.held, 3);
      void s.run(0.24, (k) => { const e = easeOut(k); a.x = x + (to.x - x) * e; a.y = y + (to.y + 4 - y) * e + 90 * Math.sin(k * Math.PI); a.scaleX = a.scaleY = 3 + (to.k * 0.86 - 3) * e; }).then(() => { a.kill(); this.show(); });
    } else this.show();
    this.w.changed(false);
  }
  clear(): void { if (!this.placed.length) return; this.placed = []; this.chosen = -1; hear(this.s.ctx, 'peel'); this.show(); this.w.changed(false); }

  /** Shows once how it is done: a hand takes stamp i to its place. Any touch ends it. */
  teach(p: Put): void {
    const s = this.s, t = this.tiles[p.i], st = this.items[p.i], x = LEFT + (p.x + wide(st.shape) / 2) * CELL, y = TOP - (p.y + high(st.shape) / 2) * CELL;
    let on = true, time = -0.4;
    const f = s.pic(`face-${st.shape}-${st.color}`, t.x, t.y, L.held + 3, 1); f.visible = false; f.alpha = 0.85;
    s.each((dt) => {
      if (!on) return;
      if (this.placed.length || this.chosen >= 0) { on = false; f.kill(); this.hands.visible = false; return; }
      time += dt; if (time > 2.4) time = -0.5;
      const k = clamp(time / 1.3, 0, 1), e = k * k * (3 - 2 * k);
      this.hands.visible = f.visible = time > 0 && time < 1.9 && !s.covered;
      f.x = t.x + (x - t.x) * e; f.y = t.y + (y - t.y) * e; f.scaleX = f.scaleY = 1 + 2 * e; this.hands.x = f.x + 26; this.hands.y = f.y - 46;
    });
  }

  private tick(dt: number): void {
    const s = this.s, { input } = s.ctx, p = input.pointer, touch = input.device === 'touch';
    this.busy = Math.max(0, this.busy - dt);
    if (this.locked || s.covered || this.busy > 0) { this.drag = null; this.paintGhost(false); return; }
    // ── Finger and mouse ──
    const moved = p.x !== this.was[0] || p.y !== this.was[1]; this.was = [p.x, p.y];
    if (p.pressed) {
      const at = this.tiles.findIndex((t, i) => this.free(i) && Math.abs(p.x - t.x) < 68 * t.k && Math.abs(p.y - t.y) < 74 * t.k), c = Math.floor((p.x - LEFT) / CELL), r = Math.floor((TOP - p.y) / CELL), paper = c >= 0 && r >= 0 && c < SIZE && r < SIZE;
      const last = this.placed[this.placed.length - 1];
      if (at >= 0) { this.choose(at, false); this.drag = { from: at, dx: 0, dy: touch ? 100 : 0, x0: p.x, y0: p.y }; }
      else if (paper && this.chosen >= 0) this.drag = { from: -1, dx: 0, dy: touch ? 60 : 0, x0: p.x, y0: p.y };
      else if (paper && last && squares(last.st, { i: 0, x: last.x, y: last.y }).includes(r * SIZE + c)) {
        // The uppermost stamp can be taken up straight from the paper.
        const mx = LEFT + (last.x + wide(last.st.shape) / 2) * CELL, my = TOP - (last.y + high(last.st.shape) / 2) * CELL;
        if (this.w.reuse && last.st.color !== this.items[0].color) { this.peel(); return; }
        this.peel(true); hear(s.ctx, 'peel'); this.choose(last.i, true); this.col = last.x; this.row = last.y;
        this.drag = { from: -2, dx: mx - p.x, dy: my - p.y, x0: p.x, y0: p.y };
      }
    }
    const follow = this.drag || (!touch && this.chosen >= 0 && moved);
    if (follow && this.chosen >= 0) {
      const st = this.items[this.chosen], dx = this.drag?.dx ?? 0, dy = this.drag?.dy ?? 0, gx = (p.x + dx - LEFT) / CELL - wide(st.shape) / 2, gy = (TOP - p.y - dy) / CELL - high(st.shape) / 2;
      const near = gx > -1.4 && gy > -1.4 && gx < SIZE - wide(st.shape) + 1.4 && gy < SIZE - high(st.shape) + 1.4;
      if (near) { this.col = clamp(Math.round(gx), 0, SIZE - wide(st.shape)); this.row = clamp(Math.round(gy), 0, SIZE - high(st.shape)); }
      if (this.drag || near) this.onPaper = near;
    }
    if (this.drag && !p.down) {
      const d = this.drag, still = Math.hypot(p.x - d.x0, p.y - d.y0) < 18; this.drag = null;
      if (d.from >= 0 && still) this.choose(d.from, true);
      else if (d.from === -2 && still) { const i = this.chosen; this.choose(-1); void i; }
      else if (this.onPaper) this.stampIt(); else this.choose(-1);
    }
    // ── Keys and gamepad ──
    if (!s.menu) {
      const n = this.items.length;
      for (let k = 1; k <= Math.min(9, n); k++) if (input.pressed('n' + k) && this.free(k - 1)) this.choose(k - 1);
      if (input.pressed('next') || (input.pressed('ok') && this.chosen < 0)) { for (let k = 1; k <= n; k++) { const i = (this.chosen + k + n) % n; if (this.free(i)) { this.choose(i); break; } } }
      else if (input.pressed('ok') && this.onPaper) this.stampIt();
      if (input.pressed('peel')) { if (this.chosen >= 0 && !this.w.reuse) this.choose(-1); else this.peel(); }
      const stick = input.stick('move'), on = Math.hypot(stick.x, stick.y) > 0.5; this.held = on ? this.held + dt : 0;
      let mx = s.dx, my = s.dy;
      if (this.held > 0.34) { this.held -= 0.09; mx = Math.abs(stick.x) > 0.5 ? Math.sign(stick.x) : 0; my = Math.abs(stick.y) > 0.5 ? Math.sign(stick.y) : 0; }
      if ((mx || my) && this.chosen >= 0) { const st = this.items[this.chosen]; this.onPaper = true; this.col = clamp(this.col + mx, 0, SIZE - wide(st.shape)); this.row = clamp(this.row - my, 0, SIZE - high(st.shape)); }
    }
    this.paintGhost(this.chosen >= 0 && this.onPaper);
    // Off the paper the stamp hangs on the finger.
    const t = this.drag && !this.onPaper && this.chosen >= 0 ? this.tiles[this.chosen] : null;
    this.tiles.forEach((q, i) => { const k = q === t ? 1 : q.k * 0.86; q.face.x = q === t ? p.x + this.drag!.dx : q.x; q.face.y = q === t ? p.y + this.drag!.dy : q.y + 4; q.face.layer = q === t ? L.held + 2 : L.desk + 1; q.face.scaleX = q.face.scaleY = k; if (this.free(i)) q.face.visible = !(this.drag && this.onPaper && i === this.chosen && !this.w.reuse); });
  }

  private paintGhost(on: boolean): void {
    const s = this.s, last = this.placed[this.placed.length - 1], st = on ? this.items[this.chosen] : last?.st, x = on ? this.col : last?.x ?? 0, y = on ? this.row : last?.y ?? 0;
    const own = on && st ? squares(st, { i: 0, x: x, y: y }) : [];
    this.ghosts.forEach((g, k) => { g.visible = k < own.length; if (k < own.length) { g.setImage(s.art.need('cell-' + st!.color)); g.x = LEFT + 36 + (own[k] % SIZE) * CELL; g.y = TOP - 36 - Math.floor(own[k] / SIZE) * CELL; } });
    this.edge.visible = !!st && (on || (!this.locked && this.busy <= 0));
    if (st) { this.edge.setImage(s.art.need('edge-' + st.shape)); this.edge.x = LEFT + (x + wide(st.shape) / 2) * CELL; this.edge.y = TOP - (y + high(st.shape) / 2) * CELL; this.edge.alpha = on ? 1 : 0.5; }
    this.w.ghost?.(own);
  }
}
