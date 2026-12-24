// The inn cut open: rooms, the walls that stand or fell, and who is in.

import type { Actor } from '../../../engine/api/core';
import { pic } from './art';
import { AMBER, CREAM, easeOut, Heap, INK, Stage, Z } from './kit';
import { has, LADY, side, suite, suites, wallOf, type Guest, type House, type Rooms } from './rules';

interface Sleeper { a: Actor; x: number; y: number; kind: number; t: number; z: number }
export const lookOf = (g: Guest, kind: number, i: number): string => (g.who >= 0 && i === 0 ? 'r' + g.who : `k${kind}-${(g.look + i) % 3}`);
export class Inn {
  private walls = new Heap(); private folk = new Heap(); private frames = new Heap(); private sleepers: Sleeper[] = []; readonly z: number;
  constructor(private s: Stage, readonly h: House, readonly cx: number, readonly top: number, readonly cw: number, readonly ch: number, seed = 0) {
    const c = s.ctx, w = h.cols * cw, t = h.rows * ch; this.z = Math.min(cw / 138, ch / 126); pic(c, 'rock', cx, top - t - 62, Z.back + 1, (w / 828) * 0.98); const roof = pic(c, 'roof', cx, top + 60 * (w / 828) + 8, Z.back + 2, w / 828); void roof; s.box(cx, top - t / 2, w + 26, t + 16, '#7a4a34', Z.back + 3); s.box(cx, top - t / 2, w + 12, t + 6, INK, Z.back + 4);
    for (let i = 0; i < h.rows * h.cols; i++) {
      const r = Math.floor(i / h.cols), k = i % h.cols, a = pic(c, 'room' + ((k * 2 + r * 5 + seed) % 6), this.X(i), this.Y(i), Z.back + 5); a.scaleX = cw / 140; a.scaleY = ch / 130; const x = this.X(i), y = this.Y(i), z = this.z;
      // What a room has stands beside the bed, always in the same place, so that one learns the house by heart.
      if (has(h, i, 'sea')) pic(c, 'sea', x + 22 * z, y + 20 * z, Z.back + 6, z * 0.92); else if (has(h, i, 'stove')) pic(c, 'stove', x + 42 * z, y - ch / 2 + 44 * z, Z.back + 6, z * 0.74); else if (!has(h, i, 'bath')) pic(c, 'shelf', x + 30 * z, y + 22 * z, Z.back + 6, z * 0.8);
      if (has(h, i, 'bath')) pic(c, 'bath', x + (has(h, i, 'stove') ? -28 : 26) * z, y - ch / 2 + 28 * z, Z.back + 7, z * 0.66); else pic(c, 'futon', x - 26 * z, y - ch / 2 + 17 * z, Z.back + 7, z * 0.74);
    }
    if (h.stair) { const x = cx + (h.stair - h.cols / 2) * cw; s.box(x, top - t / 2, 26, t, '#7a4a34', Z.thing + 3); for (let y = top - 14; y > top - t; y -= 24) s.box(x + ((Math.round((top - y) / 24) % 2) * 2 - 1) * 4, y, 18, 7, '#c98f56', Z.thing + 4); }
    let time = 0; s.each((dt) => { time += dt; for (const q of this.sleepers) if (q.a.alive) this.live(q, time); });
  }
  X(i: number): number { return this.cx + ((i % this.h.cols) - (this.h.cols - 1) / 2) * this.cw; }
  Y(i: number): number { return this.top - (Math.floor(i / this.h.cols) + 0.5) * this.ch; }
  at(x: number, y: number): number { const c = Math.floor((x - this.cx) / this.cw + this.h.cols / 2), r = Math.floor((this.top - y) / this.ch); return c >= 0 && r >= 0 && c < this.h.cols && r < this.h.rows ? r * this.h.cols + c : -1; }
  /** Every kind of guest has a habit: scholars nod over their book, players practise falling, drummers cannot keep still. */
  private live(q: Sleeper, time: number): void {
    const t = time + q.t; q.a.y = q.y; q.a.angle = 0; q.a.scaleY = 1 + 0.014 * Math.sin(t * 2.2);
    if (q.kind === 1) q.a.angle = Math.sin(t * 1.1) * 4; else if (q.kind === 7 || q.kind === 4) q.a.y = q.y + Math.abs(Math.sin(t * 2.6)) * 5 * q.z; else if (q.kind === 10) { const k = (t % 5) / 0.9; if (k < 1) { q.a.angle = -360 * easeOut(k); q.a.y = q.y + Math.sin(k * Math.PI) * 26 * q.z; } } else if (q.kind === 6) q.a.angle = Math.sin(t * 1.8) * 3; else if (q.kind === 3) q.a.x = q.x + Math.sin(t * 0.7) * 8 * q.z;
  }
  draw(r: Rooms, kind: number, fresh: Guest | null = null): void {
    const { s, h, cw, ch, z } = this, c = s.ctx, n = h.rows * h.cols; this.walls.clear(); this.folk.clear(); this.sleepers = [];
    for (let i = 0; i < n; i++) {
      const x = this.X(i), y = this.Y(i), right = (i + 1) % h.cols !== 0, down = i + h.cols < n;
      if (right && side(h, i, i + 1)) { const a = this.walls.add(pic(c, r.gaps.includes(wallOf(i, i + 1)) ? 'stub' : 'wall', x + cw / 2, y, Z.thing + 2)); a.scaleY = ch / 130; a.scaleX = Math.max(0.8, z); }
      if (down) { const gap = r.gaps.includes(wallOf(i, i + h.cols)), a = this.walls.add(pic(c, gap ? 'hole' : 'floor', x, y - ch / 2, Z.thing + (gap ? 1.5 : 1))); a.scaleX = (cw + 2) / 150; a.scaleY = gap ? (ch / 126) * 0.98 : 0.86; }
      if (r.busy[i] && !r.guest[i]) { const a = this.folk.add(pic(c, 'shut', x, y - 8 * z, Z.thing + 5, z * 1.1)); void a; }
    }
    const done = new Set<number>();
    for (let i = 0; i < n; i++) {
      const g = r.guest[i]; if (done.has(i)) continue; const q = suite(r, i); q.forEach((j) => done.add(j)); const x = this.X(i), y = this.Y(i);
      if (!g) { if (q.length > 1 && !r.busy[i]) this.badge(x - cw / 2 + 32 * z, y + ch / 2 - 24, 'rooms', q.length); continue; }
      if (g.who === LADY && q.length === 1 && r.guest[i - 1] === g) continue; const people = g.who === LADY ? 1 : g.n;
      for (let k = 0; k < Math.min(people, q.length); k++) { const j = q[k], px = this.X(j) + (k % 2 ? 14 : -8) * z, py = this.Y(j) - ch / 2 + 64 * z, a = this.folk.add(pic(c, lookOf(g, kind, k), px, py, Z.thing + 5 + k * 0.01, z * 0.94)), who: Sleeper = { a: a, x: px, y: py, kind: g.who === 5 ? 10 : g.who === 4 ? 7 : g.who >= 0 ? -1 : kind, t: (j * 1.7) % 5, z: z }; if (g === fresh) { a.scaleX = a.scaleY = 0.01; void s.run(0.22, (e) => { if (a.alive) { a.scaleX = a.scaleY = easeOut(e); a.y = py + Math.sin(e * Math.PI) * 22 * z; } }, k * 0.07).then(() => { if (a.alive) this.sleepers.push(who); }); } else this.sleepers.push(who); }
      this.badge(x - cw / 2 + 32 * z, y + ch / 2 - 24, 'night', r.busy[i]);
    }
  }
  private badge(x: number, y: number, icon: string, n: number): void { const s = this.s, v = Math.max(0.86, this.z); this.folk.add(s.box(x + 4, y, 60 * v, 34 * v, INK, Z.thing + 6, 5)); this.folk.add(pic(s.ctx, icon, x - 11 * v, y, Z.thing + 7, 0.36 * v)); this.folk.add(s.text(x + 16 * v, y, String(n), 27 * v, icon === 'night' ? AMBER : CREAM, Z.thing + 8, { dark: true })); }
  /** Rooms that will not do lie in the dark, the few that will are framed, and dashes stand on walls worth a blow. */
  frame(free: number[][], walls: [number, number][], dull: number[] = []): void {
    const { s, h, cw, ch } = this; this.frames.clear(); for (const i of dull) { const a = this.frames.add(s.box(this.X(i), this.Y(i), cw - 8, ch - 10, INK, Z.thing + 4)); a.alpha = 0.42; } if (free.length > 7) free = []; const bar = (x: number, y: number, w: number, t: number, c: string, l = 0): void => { this.frames.add(s.box(x, y, w, t, c, Z.thing + 9 + l, 2)); };
    for (const q of free) for (const i of q) { const x = this.X(i), y = this.Y(i), k = i % h.cols; for (const [on, dx, dy] of [[k > 0 && q.includes(i - 1), -1, 0], [k < h.cols - 1 && q.includes(i + 1), 1, 0], [q.includes(i - h.cols), 0, 1], [q.includes(i + h.cols), 0, -1]] as const) if (!on) { const px = x + dx * (cw / 2 - 9), py = y + dy * (ch / 2 - 9), w = dx ? 6 : cw - 12, t = dx ? ch - 12 : 6; bar(px, py, w + 4, t + 4, INK); bar(px, py, w, t, AMBER, 1); } }
    for (const [a, b] of walls) { const x = (this.X(a) + this.X(b)) / 2, y = (this.Y(a) + this.Y(b)) / 2, up = Math.abs(a - b) === 1; for (const k of [-1, 0, 1]) { const px = x + (up ? 0 : k * 26), py = y + (up ? k * 26 : 0); bar(px, py, up ? 11 : 19, up ? 19 : 11, INK); bar(px, py, up ? 7 : 15, up ? 15 : 7, '#ff8a66', 1); } }
  }
  /** Crack, half a second of silence, and then it all comes down. */
  async fall(a: number, b: number, hear: (n: string) => void, then: () => void): Promise<void> {
    const { s, z } = this, x = (this.X(a) + this.X(b)) / 2, y = (this.Y(a) + this.Y(b)) / 2, up = Math.abs(a - b) === 1, h = new Heap(), ham = h.add(pic(s.ctx, 'hammer', x + 40, y + 20, Z.effect + 2, 1.1)); await s.run(0.12, (k) => { ham.angle = 40 - 75 * k; }); hear('crack'); const lines = [[-12, 14, 40], [9, -6, -35], [-4, -24, 60]].map(([dx, dy, w]) => { const q = h.add(s.box(x + (up ? dx / 2 : dx * 2), y + (up ? dy : dy / 4), 24, 4, INK, Z.thing + 11)); q.angle = w; return q; }); void lines; await s.wait(0.3); hear('crumble'); then(); ham.visible = false; for (const q of lines) q.visible = false;
    const bits = Array.from({ length: 9 }, (_, i) => { const q = h.add(pic(s.ctx, 'chunk' + (i % 4), x, y, Z.effect, z * (0.5 + (i % 3) * 0.2))); return { q: q, x: x + (up ? (i % 3) * 6 - 6 : (i - 4) * 14 * z), y: y + (up ? (4 - i) * 12 * z : 0), vx: ((i * 37) % 11 - 5) * 14, vy: 30 + ((i * 23) % 7) * 16 }; }), puff = [-1, 1].map((q) => h.add(pic(s.ctx, 'dust', x + q * 16, y - (up ? 30 * z : 0), Z.effect - 1, 0.8 * z))), low = y - (up ? this.ch / 2 - 14 : this.ch * 0.8);
    void s.run(0.6, (k) => { const t = k * 0.6; bits.forEach((p, i) => { if (!p.q.alive) return; p.q.x = p.x + p.vx * t; p.q.y = Math.max(low, p.y + p.vy * t - 620 * t * t); p.q.angle = i * 40 + p.vx * t * 6; p.q.alpha = Math.min(1, (1 - k) * 4); }); puff.forEach((p, i) => { if (p.alive) { p.scaleX = p.scaleY = 0.7 + k * 0.7; p.x = x + (i * 2 - 1) * (16 + 30 * k); p.alpha = 1 - k; } }); }).then(() => h.clear()); await s.wait(0.16);
  }
  empties(r: Rooms): number { return suites(this.h, r).filter((q) => !r.busy[q[0]]).reduce((n, q) => n + q.length, 0); }
}
/** Snow, petals, rain or leaves in front of the bay: slow, few. */
export function weather(s: Stage, kind: number): void {
  const what = kind === 0 || kind === 11 ? 'flake' : kind === 3 || kind === 2 ? 'petal' : kind === 5 || kind === 8 ? 'drop' : kind === 9 || kind === 10 ? 'leaf' : ''; if (!what) return; const rain = what === 'drop', n = rain ? 40 : 22;
  for (let i = 0; i < n; i++) { const a = pic(s.ctx, what, ((i * 397) % 1300) - 650, ((i * 211) % 760) - 380, Z.back + 0.5, 0.7 + (i % 4) * 0.2), v = rain ? 520 + (i % 5) * 40 : 34 + (i % 5) * 9; if (rain) a.angle = 8; let t = i; s.each((dt) => { t += dt; a.y -= v * dt; if (!rain) { a.x += Math.sin(t * 0.9) * 14 * dt; a.angle += dt * 20; } else a.x -= v * 0.14 * dt; if (a.y < -380) { a.y += 760; a.x = ((i * 397 + Math.floor(t * 7) * 53) % 1300) - 650; } }, () => a.alive); }
}
