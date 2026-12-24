// The house on the screen: rooms, who is in them at an hour, and the sounds on their way through the walls.
import type { Actor } from '../../../engine/api/core';
import type { Stage } from './kit';
import { col, isRoom, rooms, row, type Fit, type Heard, type Hour, type House, type Plan, type Tenant } from './rules';
import { hear } from './sounds';

/** The noise each of them makes. */
const CLIP: Record<string, string> = { porter: 'v-radio', girl: 'v-piano', nurse: 'v-steps', baker: 'v-knead', parrot: 'v-bird', twins: 'v-laugh', fixer: 'v-radio2', sailor: 'v-snore', tapper: 'v-tap', couple: 'v-laugh', student: 'v-page', joiner: 'v-hammer', baby: 'v-cry', voice: 'v-talk', cricket: 'v-cricket', cello: 'v-cello', runner: 'v-run', lady: 'v-radio3' };
export const BAR = 2.5;
/** One bar of an hour: everybody who makes a noise then, together. */
export function bar(s: Stage, people: Tenant[], who: number[], hour: Hour, only = -1): void {
  const l = who.filter((p) => people[p].vol[hour] > 0 && people[p].kind !== 'none' && (only < 0 || p === only)), all = Math.max(1, Math.sqrt(l.length / 2.2)), used = new Set<string>();
  for (const p of l) { const t = people[p], c = t.id === 'parrot' && t.kind === 'piano' ? 'v-cello' : CLIP[t.id]; if (!c || used.has(c)) continue; used.add(c); hear(s.ctx, c, { volume: Math.min(1, (0.25 + t.vol[hour] * 0.15) / all) }); }
}

interface Arc { x0: number; y0: number; x1: number; y1: number; how: Heard['how']; t: number; every: number; size: number; to: number }
export class HouseView {
  readonly cw: number; readonly ch: number; readonly bottom: number; readonly top: number; readonly gap: number;
  private bits: Actor[] = []; private moving: { a: Actor; base: number; at: number }[] = []; private arcs: Arc[] = []; private ends: Actor[] = [];
  sprite = new Map<number, Actor>(); private readonly depth: number;
  constructor(readonly s: Stage, readonly h: House, readonly people: Tenant[], o: { bottom: number; room: number; width: number; layer?: number }) {
    this.depth = s.layers; const wings = h.court !== undefined; this.gap = wings ? 84 : 0; const cols = h.cols - (wings ? 1 : 0);
    this.ch = Math.min(186, o.room / h.floors); this.cw = Math.min(264, (o.width - this.gap) / cols, this.ch * 1.62); this.bottom = o.bottom; this.top = o.bottom + this.ch * h.floors;
    const parts: [number, number, number][] = wings ? [[0, h.court! - 1, h.floors], [h.court! + 1, h.cols - 1, Math.max(...rooms(h).filter((r) => col(h, r) > h.court!).map((r) => row(h, r))) + 1]] : [[0, h.cols - 1, h.floors]];
    for (const [a, b, f] of parts) { const x0 = this.x(a) - this.cw / 2, x1 = this.x(b) + this.cw / 2, w = x1 - x0, hh = f * this.ch; s.face('house', (x0 + x1) / 2, this.bottom + hh / 2 - 3, Math.round(w + 16), Math.round(hh + 14), 0); s.pic('roof', (x0 + x1) / 2, this.bottom + hh + (w + 60) * 0.052, 0.5, { w: w + 60, h: Math.min(110, (w + 60) * 0.171) }); }
    for (const r of rooms(h)) s.face('room' + ((row(h, r) * 3 + col(h, r) * 5) % 8), this.x(col(h, r)), this.y(row(h, r)), Math.round(this.cw - 7), Math.round(this.ch - 7), 1);
  }
  x(c: number): number { const h = this.h, n = h.cols - (h.court !== undefined ? 1 : 0), i = h.court !== undefined && c > h.court ? c - 1 : c; return (i - (n - 1) / 2) * this.cw + (h.court !== undefined ? (c < h.court ? -this.gap / 2 : this.gap / 2) : 0); }
  y(r: number): number { return this.bottom + this.ch * (r + 0.5); }
  at(r: number): [number, number] { return [this.x(col(this.h, r)), this.y(row(this.h, r))]; }
  /** The room under a point, or -1. */
  over(x: number, y: number): number { for (const r of rooms(this.h)) { const [a, b] = this.at(r); if (Math.abs(x - a) <= this.cw / 2 && Math.abs(y - b) <= this.ch / 2) return r; } return -1; }
  get size(): number { return Math.min(this.cw - 8, ((this.ch - 9) * 150) / 110); }
  person(name: string, r: number, layer: number): Actor { const [x, y] = this.at(r), w = this.size, hh = (w * 110) / 150; return this.s.pic(name, x, y - this.ch / 2 + this.ch * 0.055 + (hh * 48) / 110, layer, { w }); }

  /** Everything that depends on who lives where and what time it is. */
  show(plan: Plan, fit: Fit, hour: Hour, heard: Heard[], o: { treats?: number[]; fine?: boolean; hide?: number; each?: Record<number, { grudge: number; likes: string[] }> } = {}): void {
    const { s } = this; this.clear(); const now = heard.filter((x) => x.hour === hour), roomOf: Record<number, number> = {}; for (const r in plan) roomOf[plan[r]] = +r;
    const k = (a: Actor): Actor => { this.bits.push(a); return a; };
    for (const r of rooms(this.h)) {
      const [x, y] = this.at(r), p = plan[r], wh = this.ch * 0.3; k(s.pic('win-' + hour, x - this.cw / 2 + wh * 0.62, y + this.ch / 2 - wh * 0.72, 2, { w: wh * 0.885 }));
      if (fit.rugs.includes(r)) k(s.pic('rug', x, y - this.ch / 2 + this.ch * 0.07, 4, { w: this.cw * 0.86, h: this.ch * 0.15 }));
      if (p === undefined) continue;
      const t = this.people[p], asleep = t.sleep.includes(hour), woken = asleep && now.some((q) => q.to === p && q.how === 'woken');
      if (o.treats?.includes(p)) { const fw = this.ch * 0.27; k(s.pic('frame', x + this.cw / 2 - fw * 0.75, y + this.ch / 2 - fw * 0.7, 2, { w: fw })); k(s.pic('k-' + t.likes[0], x + this.cw / 2 - fw * 0.75, y + this.ch / 2 - fw * 0.7, 2.1, { w: fw * 0.55 })); }
      const a = k(this.person((asleep ? (woken ? 'w-' : 'z-') : 't-') + t.id, r, 5)); this.sprite.set(p, a); if (o.hide === p) a.alpha = 0.3;
      if (asleep) { k(s.face('dark', x, y, Math.round(this.cw - 7), Math.round(this.ch - 7), 3)); if (!woken) { const z = k(s.pic('zz', x, y, 6, { w: this.ch * 0.16 })); this.moving.push({ a: z, base: a.y, at: r }); } }
      else if (t.vol[hour] > 0 && t.kind !== 'none') this.moving.push({ a, base: a.y, at: -t.vol[hour] });
      const e = o.each?.[p]; if (e && o.hide !== p) { let mx = x + this.cw / 2 - 22; if (e.grudge) { k(s.pic('spike', mx, y + this.ch / 2 - 20, 9, { w: 44 })); k(s.face('bad', mx - 2, y + this.ch / 2 - 20, 40, 36, 9.1)); k(s.text(String(e.grudge), mx - 2, y + this.ch / 2 - 20, 26, { layer: 9.2, color: '#ffffff' })); mx -= 40; } for (let i = 0; i < Math.min(2, e.likes.length); i++) k(s.pic('flower', mx - i * 26, y + this.ch / 2 - 18, 9, { w: 32 })); }
    }
    for (const w of fit.shelves) if (isRoom(this.h, w)) { const [x, y] = this.at(w); k(s.pic('shelf', x + this.cw / 2, y - this.ch * 0.04, 7, { h: this.ch * 0.84, w: Math.min(40, this.ch * 0.3) })); }
    this.arcs = now.filter((q) => o.fine || q.how !== 'fine').map((q, i) => { const [x0, y0] = this.at(roomOf[q.from]), [x1, y1] = this.at(roomOf[q.to]); return { x0, y0, x1, y1, how: q.how, t: -((i * 0.37) % 1.1), every: q.how === 'fine' ? 1.5 : 1.15, size: 0.62 + q.loud * 0.13, to: roomOf[q.to] }; });
    const done = new Set<string>(); for (const q of now) { if (q.how === 'fine') continue; const key = q.to + (q.how === 'like' ? 'l' : 'b'); if (done.has(key)) continue; done.add(key); const [x, y] = this.at(roomOf[q.to]); const e = s.pic(q.how === 'like' ? 'flower' : 'spike', x + (q.how === 'like' ? -1 : 1) * this.size * 0.12, y + this.ch * 0.3, 11, { w: Math.min(46, this.ch * 0.32) }); this.ends.push(e); }
  }
  clear(): void { for (const a of [...this.bits, ...this.ends]) if (a.alive) a.kill(); this.bits = []; this.ends = []; this.moving = []; this.arcs = []; this.sprite.clear(); }
  /** Call every frame. */
  tick(dt: number): void {
    const { s } = this, beat = (s.now / 0.625) % 1;
    for (const m of this.moving) { if (!m.a.alive) continue; if (m.at >= 0) { const k = (s.now * 0.45 + m.at * 0.3) % 1; m.a.x = this.at(m.at)[0] + this.size * (0.05 + 0.13 * k); m.a.y = m.base + this.ch * (0.12 + 0.28 * k); m.a.alpha = Math.sin(Math.PI * k); m.a.scaleX = m.a.scaleY = 0.6 + 0.5 * k; } else { const q = -m.at * 0.007 * Math.abs(Math.sin(Math.PI * beat)); m.a.scaleY = 1 + q; m.a.y = m.base + q * this.ch * 0.42; } }
    this.ends.forEach((a, i) => { if (a.alive) a.scaleX = a.scaleY = 0.9 + 0.12 * Math.sin(s.now * 4 + i); });
    if (s.layers > this.depth) return;
    for (const a of this.arcs) {
      a.t += dt; if (a.t < 0) continue; a.t -= a.every; const dx = a.x1 - a.x0, dy = a.y1 - a.y0, l = Math.hypot(dx, dy), ux = dx / l, uy = dy / l, from = this.ch * 0.18, len = l - from - this.ch * 0.12;
      const p = s.pic(a.how === 'like' ? 'arc-like' : a.how === 'fine' ? 'arc-fine' : 'arc-bad', a.x0 + ux * from, a.y0 + uy * from, 10, { w: 40 * a.size }); p.angle = (Math.atan2(dy, dx) * 180) / Math.PI;
      void s.run(0.55 + l / 420, (k) => { if (!p.alive) return; p.x = a.x0 + ux * (from + len * k); p.y = a.y0 + uy * (from + len * k); p.scaleX = p.scaleY = 1.15 - 0.4 * k; p.alpha = (a.how === 'fine' ? 0.45 : 0.95) * Math.min(1, k * 6, (1 - k) * 5); }, (k) => k).then(() => p.kill());
    }
  }
}
