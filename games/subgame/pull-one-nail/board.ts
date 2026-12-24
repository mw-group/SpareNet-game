// Pull One Nail, the picture on the wall: nails, rope, picture and pillows, and every movement of them.

import type { Actor } from '../../../engine/api/core';
import type { Pt } from './brush';
import { clamp, easeInOut, easeOut, L, mix, type Stage } from './kit';
import { course, even, gapX, nailX, smooth, type Course } from './rope';
import { loosen, slips, without, type Word } from './rules';
import { hear } from './sounds';

/** The picture hangs this far below the nails. */
const DROP = -296;
/** Where the hand rests between two nails, and how high it may be lifted. */
const REST = -66, HIGH = 88;

export interface BoardOptions { y: number; nails: number; image: string; rope: number; gold?: boolean; begun?: number; pillows?: number }

export class Board {
  word: Word = [];
  gone = 0;
  /** The rope is being moved by the board itself. */
  busy = false;
  fallen = false;
  limit = 99;
  /** Speed of the movements. */
  rate = 1;
  /** The hand holds the bead. */
  held = false;
  head: Pt;
  lit = -1;
  onStep: (added: boolean) => void = () => undefined;
  onStop: (why: 'begun' | 'limit') => void = () => undefined;
  readonly nails: number;
  readonly begun: number;
  readonly y: number;
  private s: Stage;
  private rope: string;
  private pool: Actor[] = [];
  private shown = 0;
  private bead: Actor;
  private picture: Actor[];
  private heads: Actor[] = [];
  private holes: Actor[] = [];
  private halos: Actor[] = [];
  private glow: number[] = [];
  private rest: Actor[] = [];
  private lift = 0;
  private tilt = 0;
  private dip = 0;
  private open = true;
  private stale = true;
  private away = false;
  private readonly soft: number;
  /** Without a bead there is nothing to wind: the picture on the title. */
  bare = false;

  constructor(s: Stage, o: BoardOptions) {
    this.s = s; this.y = o.y; this.nails = o.nails; this.begun = o.begun ?? 0;
    this.rope = 'rope-' + o.rope;
    this.soft = (o.pillows ?? o.y - 560) - (o.y + DROP);
    this.head = [gapX(0, o.nails), REST];
    const back = o.pillows ?? o.y - 560;
    this.rest.push(s.pic('pillows-back', 0, back + 4, L.wall + 2));
    this.picture = [s.pic(o.image, 0, 0, L.wall + 5), s.pic(o.gold ? 'frame-gold' : 'frame', 0, 0, L.wall + 4), s.pic('ring', -104, 0, L.wall + 6), s.pic('ring', 104, 0, L.wall + 6)];
    this.rest.push(s.pic('pillows-front', 0, back - 76, L.wall + 8));
    for (let i = 0; i < o.nails; i++) {
      const x = nailX(i, o.nails);
      const hole = s.pic('hole', x, o.y, L.wall + 1); hole.visible = false;
      const halo = s.pic('halo', x, o.y, L.rope - 1); halo.alpha = 0;
      this.holes.push(hole); this.halos.push(halo); this.glow.push(0);
      this.heads.push(s.pic('nail-' + i, x, o.y, L.nail));
    }
    this.bead = s.pic('bead', this.head[0], o.y + REST, L.nail + 2);
    s.each((dt) => this.tick(dt));
  }

  get pulled(): boolean { return this.gone !== 0; }
  /** Set by the scene: a nail to be chosen with the arrows. */
  mark = -1;

  private tick(dt: number): void {
    if (!this.alive || this.away) return;
    this.halos.forEach((h, i) => {
      this.glow[i] = Math.max(0, this.glow[i] - dt * 2.6);
      h.alpha = Math.max(this.glow[i], this.mark === i ? 0.9 : 0);
      h.scaleX = h.scaleY = 1 + 0.25 * (1 - this.glow[i]) * (this.mark === i ? 0 : 1);
    });
    const [x, y] = this.head;
    this.bead.visible = this.open && !this.bare; this.bead.x = x; this.bead.y = this.y + y + this.dip;
    const k = this.held ? 1.12 : 1;
    this.bead.scaleX = this.bead.scaleY = mix(this.bead.scaleX, k, Math.min(1, dt * 14));
    if (this.stale) { this.stale = false; this.draw(this.now()); }
  }
  get alive(): boolean { return this.bead.alive; }
  kill(): void { for (const a of [...this.pool, this.bead, ...this.picture, ...this.heads, ...this.holes, ...this.halos, ...this.rest]) if (a.alive) a.kill(); }
  /** Out of sight while another board is shown in its place. */
  set hidden(on: boolean) {
    this.away = on; this.bead.visible = !on;
    for (const a of [...this.picture, ...this.heads, ...this.rest]) a.visible = !on;
    this.pool.forEach((a, i) => { a.visible = !on && i < this.shown; });
    this.open = !on; this.holes.forEach((h, i) => { h.visible = !on && !!(this.gone >> i & 1); });
  }
  /** The picture gets its gold frame. */
  gild(): void { this.picture[1].setImage(this.s.art.need('frame-gold')); this.s.fx.burst('pickup', 0, this.y + DROP + 100); }
  /** Another kind of rope. */
  dress(rope: number): void { this.rope = 'rope-' + rope; if (!this.pulled) this.stale = true; }
  refresh(): void { this.stale = true; }

  // ── The rope on the screen ──
  private place(): void {
    const px = 0, py = this.y + DROP + this.lift + this.dip, a = this.tilt * Math.PI / 180;
    this.picture.forEach((p, i) => {
      const u = i === 2 ? -104 : i === 3 ? 104 : 0, v = i > 1 ? 100 : i === 0 ? 0 : 0;
      p.x = px + u * Math.cos(a) - v * Math.sin(a); p.y = py + u * Math.sin(a) + v * Math.cos(a); p.angle = this.tilt;
    });
  }
  /** The course as it hangs now: down to the picture, or up to the hand. */
  private now(): Course {
    if (!this.open || this.bare) return smooth(course(this.word, this.nails));
    const c = smooth(course(this.word, this.nails, this.head)), n = this.word.length, [x, y] = this.head;
    const tail = smooth({ pts: [[x, y], [x + (104 - x) * 0.25, Math.min(y, -150) - 26], [x + (104 - x) * 0.7, -186], [104, -196]], step: [n, n, n, n] });
    return { pts: [...c.pts, ...tail.pts.slice(1)], step: [...c.step, ...tail.step.slice(1)] };
  }
  private draw(c: Course): void {
    let all = 0;
    for (let i = 1; i < c.pts.length; i++) all += Math.hypot(c.pts[i][0] - c.pts[i - 1][0], c.pts[i][1] - c.pts[i - 1][1]);
    const e = even(c, Math.max(8, all / 460)), n = e.pts.length - 1, art = this.s.art;
    const plain = art.need(this.rope), old = art.need(this.rope + '-begun'), lit = art.need(this.rope + '-lit');
    this.place();
    const at = (p: Pt): Pt => {
      // Near the picture the rope goes where the picture goes.
      const k = clamp((-p[1] - 60) / 130, 0, 1);
      if (!this.lift && !this.dip) return [p[0], this.y + p[1]];
      return [p[0], this.y + p[1] + this.dip * k + this.lift * (this.lift ? 1 : 0)];
    };
    let a = at(e.pts[0]);
    for (let i = 0; i < n; i++) {
      const b = at(e.pts[i + 1]), dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy);
      let p = this.pool[i];
      if (!p) { p = this.s.ctx.world.spawn({ x: 0, y: 0, image: plain, layer: L.rope }); this.pool.push(p); }
      const step = e.step[i + 1], name = step === this.lit ? lit : step < this.begun && !this.fallen ? old : plain;
      if (names.get(p) !== name) { p.setImage(name); names.set(p, name); }
      p.visible = true; p.x = (a[0] + b[0]) / 2; p.y = (a[1] + b[1]) / 2; p.angle = Math.atan2(dy, dx) * 180 / Math.PI; p.scaleX = (d + 2.2) / 10; p.scaleY = 1;
      a = b;
    }
    for (let i = n; i < this.shown; i++) this.pool[i].visible = false;
    this.shown = n;
  }

  // ── The hand ──
  /** Moves the bead and counts what it passes above. */
  moveTo(x: number, y: number): void {
    const wide = gapX(this.nails, this.nails) + 30;
    x = clamp(x, -wide, wide); y = clamp(y, -150, HIGH);
    const [ox, oy] = this.head, d = Math.sign(x - ox);
    if (d) {
      const order = [...Array(this.nails).keys()].filter((i) => { const n = nailX(i, this.nails); return (ox - n) * (x - n) < 0 || (x === n); });
      if (d < 0) order.reverse();
      for (const i of order) {
        const n = nailX(i, this.nails), k = (n - ox) / (x - ox), high = oy + (y - oy) * k;
        if (x === n) x += d * 0.5;
        if (high <= 0) continue;
        const step = d * (i + 1), last = this.word[this.word.length - 1];
        if (last === -step) {
          if (this.word.length <= this.begun) { this.head = [n - d * 4, high]; this.stale = true; this.onStop('begun'); return; }
          this.word.pop(); this.step(i, false);
        } else if (this.word.length >= this.limit) { this.head = [n - d * 4, high]; this.stale = true; this.onStop('limit'); return; }
        else { this.word.push(step); this.step(i, true); }
      }
    }
    if (x !== ox || y !== oy) this.stale = true;
    this.head = [x, y];
  }
  private step(nail: number, added: boolean): void {
    this.glow[nail] = 1;
    hear(this.s.ctx, added ? 'wind' : 'unwind', { volume: 0.8, rate: 1 + 0.02 * Math.min(12, this.word.length) });
    this.onStep(added);
  }
  /** The space between two nails in which the bead is. */
  get gap(): number { let g = 0; while (g < this.nails && nailX(g, this.nails) < this.head[0]) g++; return g; }
  /** Takes the bead to the next space, over the nail or under it. */
  async hop(d: number, under = false, span = 0.22): Promise<void> {
    const g = this.gap, to = g + d;
    if (this.busy || this.held || to < 0 || to > this.nails) return;
    this.busy = true;
    const [ox, oy] = this.head, nx = nailX(Math.min(g, to), this.nails), tx = gapX(to, this.nails), top = under ? -96 : 74;
    let stuck = false;
    await this.s.run(span / this.rate, (k) => {
      if (stuck || !this.alive) return;
      const u = 1 - k, wantX = u * u * ox + 2 * u * k * nx + k * k * tx, wantY = k < 0.5 ? mix(oy, top, easeOut(k * 2)) : mix(top, REST, easeInOut(k * 2 - 1));
      this.moveTo(wantX, wantY);
      stuck = Math.abs(this.head[0] - wantX) > 2;
    });
    this.busy = false;
    if (stuck) await this.settle();
  }
  /** The bead goes to its place after it was let go. */
  async settle(): Promise<void> {
    if (!this.alive) return;
    const [ox, oy] = this.head, tx = gapX(this.gap, this.nails);
    if (Math.abs(ox - tx) + Math.abs(oy - REST) < 2) return;
    this.busy = true;
    await this.s.run(0.16, (k) => { if (this.alive) { this.head = [mix(ox, tx, easeOut(k)), mix(oy, REST, easeOut(k))]; this.stale = true; } });
    this.busy = false;
  }
  /** One step back, or the bead under the nails to where the last step ended and then back over it. */
  async undo(): Promise<void> {
    const last = this.word[this.word.length - 1];
    if (last === undefined || this.busy) return;
    if (this.word.length <= this.begun) { this.onStop('begun'); return; }
    const end = last > 0 ? last : -last - 1;
    while (this.alive && this.gap !== end) await this.hop(Math.sign(end - this.gap), true, 0.14);
    await this.hop(last > 0 ? -1 : 1);
  }
  /** A step wherever the bead is: first under the nails to the right place. */
  async wind(step: number, span = 0.4): Promise<void> {
    const from = step > 0 ? step - 1 : -step;
    while (this.alive && this.gap !== from) await this.hop(Math.sign(from - this.gap), true, span * 0.7);
    await this.hop(Math.sign(step), false, span);
  }
  set(word: Word): void {
    this.word = word.slice();
    const last = word[word.length - 1];
    this.head = [gapX(last === undefined ? 0 : last > 0 ? last : -last - 1, this.nails), REST];
    this.stale = true;
  }

  // ── Nails ──
  /** Pulls the nails of `gone` and puts all others back; true when the picture falls. */
  async pull(gone: number): Promise<boolean> {
    if (this.busy) return this.fallen;
    this.busy = true; this.held = false;
    const was = this.gone, back = was & ~gone, out = gone & ~was;
    if (back) await this.restore(back, gone);
    else if (this.open) { const a = this.now(); this.open = false; await this.morph(a, this.now(), 0.16); }
    this.gone = gone;
    if (!gone) { this.busy = false; return false; }
    if (out) {
      hear(this.s.ctx, 'pull');
      await Promise.all([...Array(this.nails).keys()].filter((i) => out >> i & 1).map((i, n) => this.out(i, n * 0.05)));
    }
    // Step by step: first the turns of the lost nails, then what slips off by itself.
    let kept = this.word.map((_s, i) => i).filter((i) => !(was & gone) || !((was & gone) >> (Math.abs(this.word[i]) - 1) & 1));
    if (was & gone) for (const at of slips(kept.map((i) => this.word[i]))) kept.splice(at, 2);
    const after = kept.filter((i) => !(gone >> (Math.abs(this.word[i]) - 1) & 1));
    if (after.length !== kept.length) { await this.leave(kept, after, 0.3); kept = after; }
    for (const at of slips(kept.map((i) => this.word[i]))) {
      const next = kept.slice(); next.splice(at, 2);
      hear(this.s.ctx, 'slip', { rate: 1 + 0.03 * at });
      await this.leave(kept, next, 0.3); kept = next;
    }
    if (!kept.length) await this.fall();
    else { hear(this.s.ctx, 'creak', { volume: 0.5 }); await this.sag(); }
    this.busy = false;
    return this.fallen;
  }
  private async out(i: number, wait: number): Promise<void> {
    const h = this.heads[i], x = nailX(i, this.nails), d = i % 2 ? 1 : -1;
    this.holes[i].visible = true;
    await this.s.run(0.32 / this.rate, (k) => {
      if (!h.alive) return;
      h.x = x + d * 60 * k; h.y = this.y + 90 * k - 330 * k * k; h.angle = d * 260 * k; h.alpha = k < 0.7 ? 1 : (1 - k) / 0.3; h.scaleX = h.scaleY = 1 + 0.2 * Math.sin(k * Math.PI);
    }, wait);
    if (h.alive) h.visible = false;
  }
  /** Nails go back in; the picture rises first when it lies in the pillows. */
  private async restore(back: number, gone: number): Promise<void> {
    if (this.fallen) {
      const from = this.lift, tilt = this.tilt, empty = smooth(course([], this.nails));
      hear(this.s.ctx, 'rise', { volume: 0.6 });
      await this.s.run(0.32 / this.rate, (k) => { if (!this.alive) return; const e = easeInOut(k); this.lift = from * (1 - e); this.tilt = tilt * (1 - e); this.draw(empty); });
      this.fallen = false; this.lift = 0; this.tilt = 0;
    }
    if (!this.alive) return;
    hear(this.s.ctx, 'nail');
    this.heads.forEach((h, i) => {
      if (!(back >> i & 1)) return;
      h.visible = true; h.x = nailX(i, this.nails); h.y = this.y; h.angle = 0; h.alpha = 1; this.holes[i].visible = false; this.glow[i] = 1;
      void this.s.run(0.18 / this.rate, (k) => { if (h.alive) h.scaleX = h.scaleY = 1.7 - 0.7 * easeOut(k); });
    });
    // The rope springs back as it was wound, less what the nails still missing cannot hold.
    const old = this.shape(this.left(this.gone)), now = this.shape(gone ? this.left(gone & this.gone) : this.word);
    this.gone = gone & this.gone;
    await this.morph(old, now, 0.24);
    if (!gone) { const a = this.now(); this.open = true; await this.morph(a, this.now(), 0.14); this.stale = true; }
  }
  private left(gone: number): Word { return loosen(without(this.word, gone)); }
  private shape(w: Word): Course { return smooth(course(w, this.nails)); }
  private async morph(a: Course, b: Course, span: number): Promise<void> {
    const N = 170, p = resample(a, N), q = resample(b, N);
    await this.s.run(span / this.rate, (k) => { if (this.alive) { const e = easeInOut(k); this.draw({ pts: p.pts.map((v, i): Pt => [mix(v[0], q.pts[i][0], e), mix(v[1], q.pts[i][1], e)]), step: q.step }); } });
  }
  /** Turns leave the rope while the others stay on their nails. Both lists hold places in the whole winding. */
  private async leave(from: number[], to: number[], span: number): Promise<void> {
    const w = this.word, a = pieces(this.shape(from.map((i) => w[i])), from.length), b = pieces(this.shape(to.map((i) => w[i])), to.length);
    const pa: Pt[] = [], pb: Pt[] = [], step: number[] = [];
    let at = 0;
    for (let i = 0; i <= to.length; i++) {
      const end = i < to.length ? from.indexOf(to[i]) : from.length, part: Pt[] = [];
      for (let j = at; j <= end; j++) part.push(...a[j]);
      at = end + 1;
      const gone = end - (i ? from.indexOf(to[i - 1]) + 1 : 0) > 0, n = Math.max(24, Math.min(220, Math.round(part.length * 0.9)));
      const u = resample({ pts: part, step: part.map(() => 0) }, n), v = resample({ pts: b[i], step: b[i].map(() => 0) }, n);
      pa.push(...u.pts); pb.push(...v.pts); for (let j = 0; j < n; j++) step.push(gone ? 900 : i < to.length ? to[i] : 901);
    }
    const lit = this.lit;
    this.lit = 900;
    await this.s.run(span / this.rate, (k) => { if (this.alive) { const e = easeInOut(clamp(k * 1.25 - 0.25, 0, 1)); this.draw({ pts: pa.map((v, i): Pt => [mix(v[0], pb[i][0], e), mix(v[1], pb[i][1], e)]), step: step }); } });
    this.lit = lit;
    if (this.alive) this.draw(this.shape(to.map((i) => w[i])));
  }
  private async sag(): Promise<void> {
    const c = this.shape(this.left(this.gone));
    await this.s.run(0.42 / this.rate, (k) => { if (this.alive) { this.dip = -13 * Math.sin(k * Math.PI) * (1 - 0.4 * k); this.draw(c); } });
    this.dip = 0;
    if (this.alive) this.draw(c);
  }
  private async fall(): Promise<void> {
    const c = this.shape([]), d = this.word.length % 2 ? 1 : -1;
    this.fallen = true;
    hear(this.s.ctx, 'fall');
    await this.s.run(0.36 / Math.min(this.rate, 1.8), (k) => { if (this.alive) { this.lift = this.soft * k * k; this.tilt = d * 9 * k; this.draw(c); } });
    if (!this.alive) return;
    hear(this.s.ctx, 'land');
    this.feathers(this.rate > 1.5 ? 5 : 11);
    await this.s.run(0.34 / this.rate, (k) => {
      if (!this.alive) return;
      const b = Math.sin(k * Math.PI) * (1 - k);
      this.lift = this.soft - 34 * b; this.tilt = d * 9; this.rest[1].scaleY = 1 + 0.1 * b; this.rest[0].scaleY = 1 - 0.08 * b;
      this.draw(c);
    });
  }
  feathers(count: number): void {
    this.s.fx.burst({ image: this.s.art.need('feather'), count: count, life: [1.4, 2.6], speed: [120, 330], angle: 90, spread: 150, drag: 2.2, gravity: 90, area: 120, size: [30, 24], alpha: [1, 1, 0], spin: [30, 160] }, 0, this.y - 520);
  }
  /** The nail under a point, or -1. */
  nailAt(x: number, y: number, reach = 46): number {
    for (let i = 0; i < this.nails; i++) if (Math.hypot(x - nailX(i, this.nails), y - this.y) < reach) return i;
    return -1;
  }
  nearBead(x: number, y: number, reach: number): boolean { return this.open && Math.hypot(x - this.head[0], y - this.y - this.head[1]) < reach; }
}
const names = new WeakMap<Actor, string>();

/** The course cut at the top of every step. */
function pieces(c: Course, steps: number): Pt[][] {
  const tops: number[] = [];
  for (let s = 0; s < steps; s++) {
    let best = -1;
    c.step.forEach((v, i) => { if (v === s && (best < 0 || c.pts[i][1] > c.pts[best][1])) best = i; });
    tops.push(best);
  }
  const out: Pt[][] = [];
  let at = 0;
  for (const t of [...tops, c.pts.length - 1]) { out.push(c.pts.slice(at, t + 1)); at = t; }
  return out;
}
/** Exactly n points at even distances. */
function resample(c: Course, n: number): Course {
  let all = 0;
  const far = [0];
  for (let i = 1; i < c.pts.length; i++) far.push(all += Math.hypot(c.pts[i][0] - c.pts[i - 1][0], c.pts[i][1] - c.pts[i - 1][1]));
  const pts: Pt[] = [], step: number[] = [];
  let i = 1;
  for (let k = 0; k < n; k++) {
    const want = all * k / (n - 1);
    while (i < far.length - 1 && far[i] < want) i++;
    if (c.pts.length < 2) { pts.push(c.pts[0]); step.push(c.step[0]); continue; }
    const u = far[i] > far[i - 1] ? clamp((want - far[i - 1]) / (far[i] - far[i - 1]), 0, 1) : 0, a = c.pts[i - 1], b = c.pts[i];
    pts.push([mix(a[0], b[0], u), mix(a[1], b[1], u)]); step.push(c.step[i]);
  }
  return { pts: pts, step: step };
}
