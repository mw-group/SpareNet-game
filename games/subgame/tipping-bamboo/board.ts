// One stream of water on the screen: the tree of bamboo, stones and bowls, how it moves, and how it is put together.

import type { Actor } from '../../../engine/api/core';
import { pic, PICS, ready, tubeSize } from './art';
import { AMBER, clamp, CREAM, easeOut, Heap, PALE, Z, type Stage } from './kit';
import { at, B, bowls, copy, every, Flow, heard, matched, MOST, parts, put, settled, type Beat, type Drop, type Tree, type Way } from './rules';
import { hear } from './sounds';
import { toneOf } from './state';

export type Tool = 'T' | 'L' | 'H' | 'B';
export interface Node { way: Way; part: Tree; x: number; y: number; depth: number }
/** Where every piece stands: bowls and open outlets side by side, whatever feeds them above their middle. */
export function arrange(t: Tree, x: number, w: number, top: number, bottom: number, most = 150): { nodes: Node[]; gap: number; wide: number } {
  const all = every(t), leaves = all.filter((v) => !v.part || v.part.k === 'B').length, deep = Math.max(...all.map((v) => v.way.length)), wide = w / leaves, gap = Math.min(most, (top - bottom) / (deep + 0.6)), nodes: Node[] = [];
  let n = 0;
  const walk = (p: Tree, way: Way): number => {
    const kids = p ? p.kids.map((k, i) => walk(k, way + i)) : [], mid = kids.length ? kids.reduce((a, b) => a + b, 0) / kids.length : x - w / 2 + (n++ + 0.5) * wide;
    nodes.push({ way: way, part: p, x: mid, y: top - way.length * gap, depth: way.length });
    return mid;
  };
  walk(t, '');
  return { nodes: nodes, gap: gap, wide: wide };
}
interface Live { node: Node; body?: Actor; tip: number; pips: Actor[]; ring?: Actor; label?: Actor; dots: Actor[]; swing: number }
/** Which outlet or piece a spot stands for. */
export const ways = new WeakMap<object, Way>();

export interface BoardOptions { x: number; w: number; top: number; bottom: number; tree: Tree; wish: Beat[]; sand?: boolean; book?: boolean; snow?: boolean; changed?: () => void; rang?: (way: Way) => void; tapped?: (way: Way) => void }
export class Board {
  tree: Tree; flow: Flow;
  beats: Record<Way, Beat | null> = {}; match: Record<Way, number> = {};
  /** How often each bowl has been heard right, one after the other. */
  right: Record<Way, number> = {};
  chosen: Way | null = null;
  fast = false;
  scale = 1;
  private log: Record<Way, [number, number][]> = {};
  private live: Record<Way, Live> = {};
  private heap = new Heap();
  private past: string[] = [];
  private clock = 0;
  constructor(readonly s: Stage, readonly o: BoardOptions) { this.tree = copy(o.tree); this.flow = new Flow(this.tree); this.build(); s.each((dt) => this.move(dt)); }

  // ───────── changing it ─────────
  change(t: Tree, keep = true): void {
    if (keep) { this.past.push(JSON.stringify(this.tree)); if (this.past.length > 60) this.past.shift(); }
    this.tree = t; this.flow = new Flow(t); this.clock = 0; this.build(); this.o.changed?.();
  }
  undo(): boolean { const p = this.past.pop(); if (p === undefined) return false; this.chosen = null; this.change(JSON.parse(p) as Tree, false); return true; }
  /** Sets a piece at an open outlet, or above what already stands there. */
  place(way: Way, k: Tool, c: number): boolean {
    const old = at(this.tree, way), { ctx } = this.s;
    if (k === 'B') { if (old) return false; this.change(put(this.tree, way, B())); hear(ctx, 'place', { rate: 0.8 }); return true; }
    if (parts(this.tree) >= MOST) { hear(ctx, 'nope'); this.s.float(0, this.o.bottom + 30, this.s.say('full'), 28, AMBER); return false; }
    this.change(put(this.tree, way, { k: k, c: k === 'H' ? 0 : c, kids: k === 'T' ? [old] : [old, null] })); hear(ctx, 'place');
    return true;
  }
  /** A chosen piece becomes another kind; a chosen bowl gets the piece above it. */
  turnInto(way: Way, k: Tool, c: number): void {
    const p = at(this.tree, way);
    if (!p) return;
    if (p.k === 'B') { if (k !== 'B') { this.chosen = null; this.place(way, k, c); } return; }
    if (k === 'B') return;
    this.change(put(this.tree, way, { k: k, c: k === 'H' ? 0 : p.c || c, kids: k === 'T' ? [p.kids[0] ?? p.kids[1] ?? null] : [p.kids[0], p.kids[1] ?? null] })); hear(this.s.ctx, 'place');
  }
  size(way: Way, c: number): void { const p = at(this.tree, way); if (p && p.c && p.c !== c) { this.change(put(this.tree, way, { ...p, c: c })); hear(this.s.ctx, 'place', { rate: 1.3 - c * 0.05 }); } }
  /** Takes one piece out; what hung below it moves up. */
  remove(way: Way): void { const p = at(this.tree, way); if (!p) return; this.chosen = null; this.change(put(this.tree, way, p.kids.filter((k) => k).sort((a, b) => every(b).length - every(a).length)[0] ?? null)); hear(this.s.ctx, 'lift'); }
  carry(from: Way, to: Way): void { const p = at(this.tree, from); if (!p || to.startsWith(from) || at(this.tree, to)) return; this.chosen = null; this.change(put(put(this.tree, from, null), to, p)); hear(this.s.ctx, 'place'); }
  choose(way: Way | null): void { this.chosen = way; for (const w in this.live) { const r = this.live[w].ring; if (r) r.visible = w === way; } }
  isLit(w: Way): boolean { return this.match[w] >= 0 && (this.right[w] ?? 0) >= heard(this.o.wish[this.match[w]]); }
  get solved(): boolean { const b = bowls(this.tree); return b.length === this.o.wish.length && b.every((w) => this.isLit(w)); }
  /** Rings heard for each wish. */
  progress(): number[] { return this.o.wish.map((_, i) => { const w = Object.keys(this.match).find((v) => this.match[v] === i); return w === undefined ? 0 : this.right[w] ?? 0; }); }
  spot(way: Way): { x: number; y: number } | null { const l = this.live[way]; return l ? { x: l.node.x, y: l.node.y } : null; }

  // ───────── building the picture ─────────
  private build(): void {
    const { s, o } = this, { ctx } = s, h = this.heap;
    h.clear(); this.live = {}; this.log = {}; this.right = {};
    this.beats = settled(this.tree); this.match = matched(this.beats, o.wish);
    if (this.chosen !== null && !at(this.tree, this.chosen)) this.chosen = null;
    const { nodes, gap, wide } = arrange(this.tree, o.x, o.w, o.top - 98, o.bottom + 8, 215), k = clamp(Math.min(wide / 148, gap / 126), 0.52, 1.6), by: Record<Way, Node> = {};
    this.scale = k;
    for (const n of nodes) by[n.way] = n;
    const add = (name: string, x: number, y: number, z: number, scale = k): Actor => h.add(pic(ctx, name, x, y, z, scale));
    add('pipe', by[''].x - 40 * clamp(k, 1, 1.3), o.top, Z.tree + 1, clamp(k, 1, 1.3));
    const minutes: Record<Way, number> = {};
    if (o.book) { const f = new Flow(this.tree); for (let i = 0; i < 720; i++) for (const d of f.tick()) if (d.k !== 'fill') minutes[d.way] = (minutes[d.way] ?? 0) + d.m; }
    for (const n of nodes) {
      const p = n.part, z = Z.tree + n.depth, live: Live = { node: n, tip: 0, pips: [], dots: [], swing: 9 };
      this.live[n.way] = live;
      if (p && p.k !== 'T') p.kids.forEach((_, i) => {
        const c = by[n.way + i], side = i ? 1 : -1, ax = n.x + side * 34 * k, ay = n.y - 24 * k, bx = c.x - side * 4, end = c.y + gap * 0.38, g = add('gutter', (ax + bx) / 2, (ay + end) / 2 - 7 * k, z - 0.5, 1);
        g.scaleX = Math.hypot(bx - ax, end - ay) / 112; g.scaleY = k;
        g.angle = (Math.atan((end - ay) / (bx - ax)) * 180) / Math.PI;
      });
      if (!p) add('hole', n.x, n.y, z, clamp(k, 0.75, 1.15));
      else if (p.k === 'T') {
        const long = tubeSize(p.c).long, px = n.x - long * 0.5 * k;
        add('knock', px - long * 0.5 * k, n.y - 34 * k, z, k * 0.8); add('legs', px, n.y - 26 * k, z);
        live.body = add('tube' + p.c, px, n.y, z + 0.3); live.body.angle = 15;
      } else if (p.k === 'L') {
        for (const d of [-1, 1]) add('knock', n.x + d * (40 + p.c * 4) * k, n.y - 44 * k, z, k * 0.7);
        add('legs', n.x, n.y - 28 * k, z); live.body = add('swing' + p.c, n.x, n.y, z + 0.3); live.body.angle = 11;
      } else live.body = add(p.k === 'H' ? 'split' : 'bowl', n.x, n.y, z + 0.3);
      if (p && p.c) {
        // How full it is: one point for every spoon.
        const cx = p.k === 'T' ? n.x - tubeSize(p.c).long * 0.5 * k : n.x, y = n.y - 70 * k, step = 13, w = p.c * step;
        h.add(s.box(cx, y, w + 40, 24, '#16201acc', z + 0.5, 12)); h.add(s.text(cx - w / 2 - 5, y + 1, String(p.c), 21, CREAM, z + 0.7, { dark: true }));
        for (let i = 0; i < p.c; i++) { const x = cx - w / 2 + 14 + i * step; h.add(s.dot(x, y, 4.6, '#5a6a5c', z + 0.6)); const d = h.add(s.dot(x, y, 4.6, PALE, z + 0.7)); d.visible = false; live.pips.push(d); }
      }
      if (p?.k === 'B') {
        live.label = h.add(s.text(n.x, n.y - 48 * k, ' ', Math.max(17, 22 * k), CREAM, z + 0.7));
        if (p.soft) h.add(s.dot(n.x, n.y + 10 * k, 13 * k, '#7f9a3f', z + 0.6));
        if (o.sand) for (let i = 0; i < 8; i++) { const d = h.add(s.dot(0, n.y - 72 * k, 4, CREAM, z + 0.7)); d.visible = false; live.dots.push(d); }
      }
      if (o.book && p && minutes[n.way]) h.add(s.text(n.x + (p.k === 'B' ? 0 : 62 * k), n.y + (p.k === 'B' ? 44 : -4) * k, s.say('average', Math.round(minutes[n.way] / 1.2) / 10), 18, '#dfe7c4', z + 0.8));
      if (p) { const r = h.add(s.box(n.x - (p.k === 'T' ? tubeSize(p.c).long * 0.4 * k : 0), n.y - 6, 150 * k, 96 * k, '#e8a55355', z - 0.6, 20)); r.visible = n.way === this.chosen; live.ring = r; }
      const x = p?.k === 'T' ? n.x - tubeSize(p.c).long * 0.35 * k : n.x;
      ways.set(s.spot({ x: x, y: n.y, w: Math.min(wide, 150 * Math.max(k, 0.8)), h: Math.min(gap, 112), layer: Z.tree + 5, tag: p ? 'part' : 'hole', grab: true, go: () => this.o.tapped?.(n.way), alive: () => this.live[n.way] === live }), n.way);
    }
  }

  // ───────── running it ─────────
  /** Lets time pass; ten times as much while the player hurries the water. */
  pass(dt: number, fast: boolean): void { this.fast = fast; this.clock += dt * (fast ? 10 : 1); while (this.clock >= 1) { this.clock--; this.second(fast); } }
  private second(quick: boolean, quiet = false): void {
    const drops = this.flow.tick(), { t } = this.flow;
    for (const d of drops) if (d.k === 'ring') {
      const l = (this.log[d.way] ??= []), before = l[l.length - 1], b = this.beats[d.way], ok = b && b.m === d.m;
      this.right[d.way] = ok ? (before && t - before[0] === b.every ? (this.right[d.way] ?? 0) + 1 : 1) : 0;
      l.push([t, d.m]); if (l.length > 8) l.shift();
    }
    if (quiet) return;
    this.drip(quick);
    const born = this.live;
    for (const d of drops) { if (quick || !d.way) this.show(d, quick); else void this.s.wait(0.12 + 0.13 * d.way.length).then(() => { if (this.live === born) this.show(d, quick); }); }
  }
  /** Runs on to one second before the slowest bowl rings. */
  leap(): void {
    const slow = Object.entries(this.beats).sort((a, b) => (b[1]?.every ?? 0) - (a[1]?.every ?? 0))[0];
    if (!slow) return;
    const f = new Flow(this.tree); f.held = { ...this.flow.held }; f.side = { ...this.flow.side };
    let n = 0;
    while (n < 400) { n++; if (f.tick().some((d) => d.k === 'ring' && d.way === slow[0])) break; }
    for (let i = 0; i < n - 1; i++) this.second(true, true);
    for (const w in this.live) this.pips(w);
    this.labels();
  }
  private drip(quick: boolean): void {
    const root = this.live[''], { s, o } = this;
    if (!root) return;
    const d = pic(s.ctx, 'drop', root.node.x - 2, o.top - 8, Z.tree, clamp(this.scale, 1, 1.4)), to = root.node.y + 16, from = o.top - 8;
    void s.run(quick ? 0.07 : 0.2, (k) => { d.y = from + (to - from) * k * k; }).then(() => d.kill());
    if (!quick) hear(s.ctx, 'drip', { volume: 0.16, rate: 0.95 + s.ctx.random.next() * 0.1 });
  }
  private pips(w: Way): void { this.live[w]?.pips.forEach((p, i) => { p.visible = i < (this.flow.held[w] ?? 0); }); }
  /** Water falling: first its head, then the tail follows. */
  private stream(x: number, y0: number, y1: number, m: number, quick: boolean): void {
    if (y0 - y1 < 6) return;
    const a = pic(this.s.ctx, 'stream', x, y0, Z.water + 8, 1), long = y0 - y1;
    a.scaleX = (0.35 + m * 0.1) * this.scale; a.scaleY = 0.01; a.alpha = 0.95;
    void this.s.run(quick ? 0.09 : 0.36, (k) => { const head = Math.min(1, k * 2.2), t = Math.max(0, (k - 0.55) / 0.45), tail = t * t; a.scaleY = Math.max(0.01, ((head - tail) * long) / 80); a.y = y0 - (long * (head + tail)) / 2; }).then(() => a.kill());
  }
  /** Water running down a channel and falling at its end. */
  private roll(ax: number, ay: number, to: Node, m: number, quick: boolean): void {
    const bx = to.x, by = to.y + 48 * this.scale, long = Math.hypot(bx - ax, by - ay), a = pic(this.s.ctx, 'stream', ax, ay, Z.tree + to.depth, 1);
    a.angle = 90 + (Math.atan2(by - ay, bx - ax) * 180) / Math.PI; a.scaleX = (0.3 + m * 0.07) * this.scale;
    void this.s.run(quick ? 0.09 : 0.3, (k) => { const h = Math.min(1, k * 1.8), t = Math.max(0, (k - 0.5) * 2), mid = (h + t) / 2; a.x = ax + (bx - ax) * mid; a.y = ay + (by - ay) * mid; a.scaleY = Math.max(0.01, ((h - t) * long) / 80); }).then(() => a.kill());
    void this.s.wait(quick ? 0.03 : 0.14).then(() => this.stream(bx, by, to.y + 12 * this.scale, m, quick));
  }
  private show(d: Drop, quick: boolean): void {
    const l = this.live[d.way];
    if (!l) return;
    const { s } = this, { ctx } = s, k = this.scale, n = l.node, p = n.part;
    if (d.k === 'fill') { this.pips(d.way); return; }
    if (d.k === 'lost') { this.stream(n.x, n.y + 20, n.y - 46, d.m, quick); if (!quick) s.fx.burst('splash', n.x, n.y - 46, { scale: 0.35, amount: 0.4, color: PALE }); return; }
    if (!p) return;
    if (d.k === 'tip') {
      l.swing = 0; l.tip = p.k === 'T' ? -33 : d.side ? -31 : 31; this.pips(d.way);
      const side = d.side ? 1 : -1, kid = this.live[d.way + (p.k === 'T' ? 0 : d.side)];
      if (kid && p.k === 'T') this.stream(n.x + 4, n.y - 16 * k, kid.node.y + 14 * k, d.m, quick); else if (kid) this.roll(n.x + side * 44 * k, n.y - 26 * k, kid.node, d.m, quick);
      hear(ctx, 'pour', { volume: quick ? 0.05 : 0.08 + d.m * 0.012, rate: 1.25 - d.m * 0.04 });
      return;
    }
    if (d.k === 'split') { for (const i of [0, 1]) { const m = i ? Math.floor(d.m / 2) : Math.ceil(d.m / 2), kid = this.live[d.way + i]; if (m && kid) this.roll(n.x + (i ? 40 : -40) * k, n.y - 8 * k, kid.node, m, quick); } return; }
    hear(ctx, 'bowl', { volume: clamp(0.26 + d.m * 0.035, 0, 0.62) * (quick ? 0.6 : 1), rate: toneOf(d.m, p.note, p.soft) });
    this.o.rang?.(d.way);
    if (this.live[d.way] !== l) return;
    const lit = this.isLit(d.way);
    for (let i = 0; i < (quick ? 1 : 3); i++) { const r = pic(ctx, 'ring', n.x, n.y + 9 * k, Z.tree + n.depth + 0.6, k * 0.4); r.alpha = 0; void s.run(quick ? 0.4 : 1.3, (q) => { r.scaleX = r.scaleY = 0.5 + 1.5 * easeOut(q); r.alpha = (1 - q) * (lit ? 0.95 : 0.6); }, i * 0.24).then(() => r.kill()); }
    if (lit) { const g = pic(ctx, 'glow', n.x, n.y + 8 * k, Z.tree + n.depth + 0.5, k); g.alpha = 0; void s.run(1.4, (q) => { g.alpha = Math.sin(Math.PI * q) * 0.9; }).then(() => g.kill()); }
    if (!quick) s.fx.burst('splash', n.x, n.y + 12 * k, { scale: 0.28 + d.m * 0.02, amount: 0.5, color: PALE });
    this.labels();
  }
  private labels(): void {
    const { s } = this;
    for (const w in this.live) {
      const l = this.live[w], g = this.log[w];
      if (!l.label || !g?.length) continue;
      const a = g[g.length - 2], b = g[g.length - 1];
      l.label.setText(a ? `${s.say('wish', b[0] - a[0])} · ${s.say('spoons', b[1])}` : s.say('spoons', b[1]));
      const far = Math.max(8, (this.beats[w]?.every ?? 8) * 7), wide = 120 * this.scale;
      l.dots.forEach((d, i) => { const v = g[g.length - 1 - i]; d.visible = !!v; if (v) { d.x = l.node.x + wide / 2 - ((this.flow.t - v[0]) / far) * wide; d.scaleX = d.scaleY = 0.5 + v[1] * 0.09; d.alpha = 1 - i * 0.09; } });
    }
  }
  /** What a bowl that rings wrongly needs, in a few words. */
  remark(): { way: Way; key: string } | null {
    const used = Object.values(this.match);
    for (const w of bowls(this.tree)) if (this.match[w] < 0 && (this.log[w]?.length ?? 0) > 1) {
      const b = this.beats[w], left = this.o.wish.filter((_, i) => !used.includes(i));
      if (!b) return { way: w, key: 'uneven' };
      if (!left.length) return { way: w, key: 'spare' };
      const off = (p: Beat): number => Math.abs(p.every - b.every) + Math.abs(p.m - b.m), n = left.sort((p, q) => off(p) - off(q))[0];
      return { way: w, key: b.every < n.every ? 'early' : b.every > n.every ? 'late' : b.m > n.m ? 'much' : 'less' };
    }
    return null;
  }
  private move(dt: number): void {
    for (const w in this.live) {
      const l = this.live[w], p = l.node.part;
      if (!l.body || !p || (p.k !== 'T' && p.k !== 'L')) continue;
      const rest = p.k === 'T' ? 15 - ((this.flow.held[w] ?? 0) / p.c) * 11 : (this.flow.side[w] ?? 0) ? -11 : 11, was = l.swing;
      l.swing += dt * (this.fast ? 5 : 1);
      const t = l.swing;
      if (t < 0.62) {
        // Down slowly, empty at once, back with a knock.
        const back = p.k === 'T' ? 15 : rest;
        l.body.angle = t < 0.14 ? rest + (l.tip - rest) * (t / 0.14) ** 2 : t < 0.36 ? l.tip : t < 0.5 ? l.tip + (back - l.tip) * ((t - 0.36) / 0.14) ** 2 : back - Math.sin(((t - 0.5) / 0.12) * Math.PI) * 4 * Math.sign(back);
      } else l.body.angle += (rest - l.body.angle) * Math.min(1, dt * 6);
      if (was < 0.5 && t >= 0.5) hear(this.s.ctx, 'knock', { volume: this.fast ? 0.2 : 0.5, rate: (1.42 - p.c * 0.075) * (this.o.snow ? 1.12 : 1) });
    }
  }
}
/** Paints all pictures a board can need, so that nothing is painted in the middle of play. */
export function paintAll(s: Stage): void { for (const n of Object.keys(PICS)) if (/^(pipe|legs|knock|split|bowl|glow|ring|gutter|stream|drop|hole|tube|swing)/.test(n)) ready(s.ctx, n); }
