// The island on its cake stand: columns of sponge, icing on top, the volcano in the middle, the sea in front, residents, boat and weather.

import type { Actor, Ctx } from '../../../engine/api/core';
import { CUTS, pic, PICS, ready, sized } from './art';
import { clamp, easeOut, type Stage, Z } from './kit';
import { CELLS, cellOf, PAIRS, sideOf, together, WANTS, type Out, type Side } from './rules';
import { hear } from './sounds';

/** Where a figure stands inside its picture, how large it is on a cell of 40, where its face is. */
const BODY: [foot: number, scale: number, faceX: number, faceY: number][] = [[-50, 0.78, 0, 8], [-50, 0.92, 2, -11], [-50, 0.74, 28, 13], [-52, 0.74, 0, 0], [-50, 0.76, -20, 8], [-50, 0.78, -22, -13], [-73, 0.86, 0, -32], [-54, 0.76, -22, -17], [-52, 0.9, 0, -7], [-52, 0.78, 2, -20], [-72, 0.92, -46, -37], [-57, 0.88, 0, 4], [-52, 0.8, 6, -12], [-60, 0.78, 0, -22]];
export type Sky = 'sun' | 'cloud' | 'rain' | 'wind';
/** The weather changes every three hours and is the same for everybody who looks at the same moment. */
export const weather = (at = Date.now()): Sky => (['sun', 'cloud', 'sun', 'wind', 'rain', 'sun', 'cloud', 'wind'] as Sky[])[(Math.imul(Math.floor(at / 10800000), 40503) >>> 5) & 7];
export const phase = (d = new Date()): 0 | 1 | 2 | 3 => { const h = d.getHours(); return h >= 5 && h < 9 ? 0 : h >= 9 && h < 16 ? 1 : h >= 16 && h < 19 ? 2 : 3; };
/** How a column looks on top. */
const capOf = (h: number[], i: number): string => { const v = h[i], drop = i < CELLS - 1 ? v - h[i + 1] : 0; return v >= 10 ? 'cap-cloud' : v <= 2 ? 'cap-sand' : drop >= 3 ? 'cap-stone' : v >= 6 ? 'cap-wood' : 'cap-grass'; };

interface Figure { g: number; a: Actor; prop: Actor | null; x: number; y: number; seed: number; hop: number; busy: boolean; k: number }
export interface Layout { /** one slope only, the crater at the left */ one?: boolean; top?: number; base?: number; night?: boolean; phase?: 0 | 1 | 2 | 3; sky?: Sky }

export class View {
  readonly ctx: Ctx; readonly cw: number; readonly cr: number; readonly cx: number; readonly base: number; readonly full: number; readonly dark: boolean; readonly sky: Sky;
  uh = 24; private wish = 24; private top: number;
  show: string[][]; private cols: Actor[][][] = [[], []]; private caps: (Actor | null)[][] = [[], []]; private capN: string[][] = [[], []]; private sides: (Actor | null)[][] = [[], []]; private grows: (Actor | null)[][] = [[], []];
  private water: Actor[] = []; private foams: Actor[] = []; private jam: Actor; head: Actor; private mood = ''; private hk: number; private swell = 1; private wantSwell = 1; private bump = 0;
  figures: Figure[] = []; homes: number[] = []; private boat: Actor[] = []; boatAt = { x: 0, y: 0, side: 1 as Side }; private ghosts: Actor[] = []; private lamps: Actor[] = []; private beam: Actor | null = null; private meet = 4; private alive = true;

  constructor(readonly s: Stage, stacks: string[][], readonly floor: number, readonly o: Layout = {}) {
    const ctx = (this.ctx = s.ctx), W = Math.min(1640, Math.max(1280, ctx.screen.full.width)); this.full = Math.max(1280, ctx.screen.full.width); this.base = o.base ?? -236; this.top = o.top ?? 318;
    this.cw = o.one ? 66 : (W - 40) / 31; this.cr = o.one ? 150 : this.cw * 3; this.cx = o.one ? -535 : 0; this.hk = (this.cr * 1.2) / 168; this.show = stacks.map((q) => [...q]);
    const ph = o.phase ?? phase(); this.dark = o.night ?? ph === 3; const now = o.sky ?? weather(); this.sky = this.dark && now === 'sun' ? 'cloud' : now; this.ground(this.dark ? 3 : ph);
    this.jam = sized(ctx, 'jam', this.cx, 0, this.cr + 2, 60, Z.land + 1); this.head = pic(ctx, 'v-calm', this.cx, 0, Z.head, this.hk); this.uh = this.fit(); this.wish = this.uh;
    for (const q of this.sidesUsed()) for (let i = 0; i < CELLS; i++) { this.cols[q][i] = []; this.caps[q][i] = null; this.capN[q][i] = ''; this.sides[q][i] = null; this.grows[q][i] = null; this.column(q, i); }
    this.lay(); s.each((dt) => this.tick(dt), () => this.alive);
  }
  private sidesUsed(): Side[] { return this.o.one ? [1] : [0, 1]; }
  // ───────── measures ─────────
  h(q: Side): number[] { return this.show[q].map((c) => c.length + this.floor); }
  x(q: number, i: number): number { return this.cx + (q ? 1 : -1) * (this.cr / 2 + (i + 0.5) * this.cw); }
  y(h: number): number { return this.base + (h - this.floor) * this.uh; }
  get crater(): number { return Math.max(...this.sidesUsed().map((q) => this.show[q][0].length + this.floor)) + 1; }
  get surface(): number { return this.y(0) + this.uh * 0.5; }
  private fit(): number { const tall = 124 * this.hk; let u = 1e9; const c = this.crater; u = Math.min(u, (this.top - tall - this.base) / (c - this.floor)); for (const q of this.sidesUsed()) this.show[q].forEach((b) => { u = Math.min(u, (this.top - 40 - this.base) / (b.length + 2)); }); return clamp(u, 7, this.o.one ? 27 : 33); }
  cellAt(px: number): { q: Side; i: number } | null { const d = px - this.cx, q: Side = d >= 0 ? 1 : 0, i = Math.floor((Math.abs(d) - this.cr / 2) / this.cw); return i >= 0 && i < CELLS && (q || !this.o.one) ? { q: q, i: i } : null; }
  // ───────── ground ─────────
  private ground(ph: number): void {
    const { ctx, s } = this, w = this.full + 60; sized(ctx, 'sky' + ph, 0, 60, w, 640, Z.sky);
    if (this.sky !== 'rain') { const d = pic(ctx, this.dark ? 'moon' : 'sun', 470, 180, Z.sky + 1, 1); s.each(() => { d.angle = 4 * Math.sin(ctx.time.now * 0.2); }, () => this.alive); }
    if (this.dark) for (let i = 0; i < 26; i++) pic(ctx, 'spark', ((i * 211) % w) - w / 2, 40 + ((i * 97) % 290), Z.sky + 1, 0.6 + (i % 3) * 0.3);
    const n = this.sky === 'sun' ? 3 : this.sky === 'wind' ? 5 : 6; for (let i = 0; i < n; i++) { const c = pic(ctx, 'cloud' + (i & 1), ((i * 397 + 180) % w) - w / 2, 120 + ((i * 83) % 170), Z.sky + 2, 0.8 + (i % 3) * 0.25), v = (this.sky === 'wind' ? 26 : 5) + i * 1.4; c.alpha = this.dark ? 0.3 : 0.92; s.each((dt) => { c.x += v * dt; if (c.x > w / 2 + 130) c.x = -w / 2 - 130; }, () => this.alive); }
    for (const [x, k] of [[-w * 0.36, 1.1], [w * 0.4, 0.9], [w * 0.08, 0.7]]) { const a = pic(ctx, 'hill', x, this.base + 170, Z.far, k); a.alpha = this.dark ? 0.35 : 0.6; }
    if (this.sky === 'rain') for (let i = 0; i < 26; i++) { const d = pic(ctx, 'drop', ((i * 173) % w) - w / 2, 0, Z.effect - 2, 0.9), v = 420 + (i % 5) * 40; d.alpha = 0.7; d.y = 340 - ((i * 131) % 460); s.each((dt) => { d.y -= v * dt; if (d.y < this.surface) { d.y = 370; } }, () => this.alive); }
    this.water.push(sized(ctx, 'sea', 0, 0, w, 128, Z.far + 5), sized(ctx, 'sea', 0, 0, w, 128, Z.sea)); this.water[1].alpha = 0.5;
    for (let x = -Math.ceil(w / 320); x <= Math.ceil(w / 320) + 1; x++) for (const f of [0, 1]) { const a = pic(ctx, 'foam', x * 160, 0, f ? Z.sea + 1 : Z.far + 6, 1.01); a.state.x = x * 160 + f * 60; a.state.f = f; a.alpha = f ? 1 : 0.7; this.foams.push(a); }
    for (let x = -2; x <= 2; x++) { pic(ctx, 'cloth', x * 640, this.base - 130, Z.stand - 1, 1.002); pic(ctx, 'stand', x * 638, this.base - 26, Z.stand, 1.002); }
  }
  // ───────── columns ─────────
  private column(q: Side, i: number): void {
    const have = this.cols[q][i], want = this.show[q][i]; while (have.length && (have.length > want.length || have[have.length - 1].state.k !== want[have.length - 1])) have.pop()?.kill();
    for (let n = have.length; n < want.length; n++) { const a = sized(this.ctx, `k-${want[n]}${(i * 2 + n) % CUTS}`, this.x(q, i), 0, this.cw + 1, 26, Z.land); a.state.k = want[n]; have.push(a); }
  }
  private lay(): void {
    const { uh, cw } = this, k = cw / 46;
    for (const q of this.sidesUsed()) { const h = this.h(q); for (let i = 0; i < CELLS; i++) {
      this.cols[q][i].forEach((a, n) => { a.y = this.base + (n + 0.5) * uh; a.scaleY = (uh + 1) / 26; }); const v = h[i], top = this.y(v), name = v >= 1 ? capOf(h, i) : '';
      if (this.capN[q][i] !== name) { this.caps[q][i]?.kill(); this.caps[q][i] = name ? pic(this.ctx, name, this.x(q, i), 0, Z.cap, k * 1.04) : null; this.capN[q][i] = name; this.grows[q][i]?.kill(); this.grows[q][i] = name === 'cap-wood' && i % 2 === 0 ? pic(this.ctx, 'tree', this.x(q, i) + 4, 0, Z.cap - 1, 0.9) : name === 'cap-cloud' && i % 2 ? pic(this.ctx, 'puffs', this.x(q, i), 0, Z.cap - 1, k) : null; }
      const c = this.caps[q][i], g = this.grows[q][i]; if (c) c.y = top - 4 * k; if (g) { g.y = top + (name === 'cap-wood' ? 23 : 6); g.visible = !this.homes.some((p, r) => p >= 0 && sideOf(p) === q && i >= cellOf(p) && i < cellOf(p) + WANTS[r].len); }
      const low = i < CELLS - 1 ? h[i + 1] : this.floor, dy = Math.max(0, v - Math.max(low, this.floor)) * uh; let e = this.sides[q][i]; if (dy > 0 && !e) { e = this.sides[q][i] = sized(this.ctx, 'side', this.x(q, i) + (q ? 1 : -1) * (cw / 2 - 6), 0, 13, 60, Z.land + 2); e.scaleX = q ? -1 : 1; } if (e) { e.visible = dy > 0; e.y = top - dy / 2; e.scaleY = Math.max(0.01, dy / 60); }
    } }
    const c = this.y(this.crater), tall = c - this.base; this.jam.y = this.base + tall / 2; this.jam.scaleY = tall / 60; this.head.y = c + 76 * this.hk * this.swell - 4; const sea = this.surface - this.base; for (const w of this.water) { w.y = this.base + sea / 2; w.scaleY = sea / 128; } this.moor();
    for (const f of this.figures) if (!f.busy) { const p = this.place(f.g, this.homes[f.g]); f.x = p.x; f.y = p.y; }
  }
  set(stacks: string[][]): void { this.show = stacks.map((q) => [...q]); for (const q of this.sidesUsed()) for (let i = 0; i < CELLS; i++) this.column(q, i); this.wish = this.fit(); this.lay(); }
  push(q: Side, i: number, c: string, hot = true): void {
    this.show[q][i] += c; this.column(q, i); this.wish = this.fit(); this.lay(); if (!hot) return; const n = this.show[q][i].length, a = sized(this.ctx, 'jam', this.x(q, i), 0, this.cw + 1, 26, Z.land + 3); void this.s.run(3, (k) => { a.y = this.base + (n - 0.5) * this.uh; a.scaleY = (this.uh + 1) / 26; a.alpha = 0.95 * (1 - k) * (1 - k); a.visible = this.show[q][i].length >= n; }).then(() => a.kill());
  }
  // ───────── the little volcano ─────────
  face(n: string): void { if (n === this.mood) return; this.mood = n; this.head.setImage(ready(this.ctx, 'v-' + n)); }
  rest(air: number): void { this.wantSwell = 1 + 0.13 * (air / 40); this.face(air >= 40 ? 'full' : air >= 25 ? 'red' : air >= 9 ? 'puff' : air >= 5 ? 'look' : 'calm'); }
  breathe(): void { this.bump = 1; }
  // ───────── letting go: `after` is what lies there at the end ─────────
  async pour(q: Side, out: Out, before: string[], after: string[]): Promise<void> {
    const { s, ctx } = this, h = this.h(q), hot = (x: number, y: number, k: number): Actor => pic(ctx, 'lava', x, y, Z.effect - 1, k), n = out.falls.length, start = (): number => this.y(this.crater) + 130 * this.hk; this.wantSwell = 0.94;
    if (out.shot >= 0) {
      this.face('bang'); this.bump = 2.2; hear(ctx, 'bang', { volume: 0.8 }); const a = pic(ctx, 'lump', this.cx, start(), Z.effect, 0.8), x1 = this.x(q, out.shot), y0 = start(), y1 = this.y(h[out.shot]) + 2 * this.uh, up = Math.min(330, y0 + 110); for (let i = 0; i < 7; i++) this.steam(this.cx + (i - 3) * 14, y0 - 10, 1.2);
      await s.run(0.95, (k) => { a.x = this.cx + (x1 - this.cx) * k; const m = up * 2 - (y0 + y1) / 2; a.y = (1 - k) * (1 - k) * y0 + 2 * k * (1 - k) * m + k * k * y1; a.angle = -220 * k * (q ? 1 : -1); }); a.kill(); hear(ctx, h[out.shot] < 1 ? 'splash' : 'thud', { volume: 0.7 }); this.ring(x1);
      const s0 = Math.max(1 - this.floor, before[0].length - 4), s1 = Math.max(1 - this.floor, before[1].length - 2); this.show[q][0] = before[0].slice(0, s0); this.show[q][1] = before[1].slice(0, s1); this.column(q, 0); this.column(q, 1);
      for (let i = 0; i < 4; i++) this.push(q, out.shot, 'c'); this.push(q, out.shot - 1, 'c'); if (out.shot < CELLS - 1) this.push(q, out.shot + 1, 'c'); await s.wait(0.35);
    } else { this.face('burp'); this.bump = 1.4; hear(ctx, out.kind === 1 ? 'burp' + (1 + (n % 3)) : 'bubble' + (1 + (n % 2)), { volume: 0.7 }); }
    const gap = Math.min(0.13, 2.1 / Math.max(1, n)), line = this.h(q), jobs: Promise<void>[] = [], letter = (i: number): string => after[i][this.show[q][i].length] ?? 'a';
    for (let j = 0; j < n; j++) { const to = out.falls[j], path: [number, number][] = [[this.cx, start()], [this.cx + (q ? 1 : -1) * this.cr * 0.36, start() - 14]]; for (let i = 0; i <= to; i++) path.push([this.x(q, i), line[i]]); line[to]++; const a = hot(path[0][0], path[0][1], out.kind === 1 ? 0.62 : 0.86), step = 0.05 + (out.kind === 2 ? 0.02 : 0); a.visible = false; const last = path.length - 1;
      jobs.push(s.run(step * last + 0.1, (k) => { a.visible = true; const u = k * last, i = Math.min(last - 1, Math.floor(u)), f = u - i, at = (v: number): number => (v < 2 ? path[v][1] : this.y(path[v][1]) + 9); a.x = path[i][0] + (path[i + 1][0] - path[i][0]) * f; a.y = at(i) + (at(i + 1) - at(i)) * f + 9 * Math.sin(Math.PI * f); }, j * gap).then(() => { a.kill(); this.push(q, to, letter(to)); if (j % 3 === 0) hear(ctx, 'plop', { volume: 0.25, rate: 0.9 + (to % 6) * 0.06 }); if (line[to] <= 1) this.steam(this.x(q, to), this.surface, 0.8); })); }
    await Promise.all(jobs); this.set(this.o.one ? [this.show[0], after] : q ? [this.show[0], after] : [after, this.show[1]]); this.face('sigh'); hear(ctx, 'sigh', { volume: 0.5 });
  }
  steam(x: number, y: number, k = 1): void { const a = pic(this.ctx, 'steam', x, y, Z.effect - 2, k); void this.s.run(1.1, (u) => { a.y = y + 50 * easeOut(u); a.scaleX = a.scaleY = 1 + u; a.alpha = 0.8 * (1 - u); }).then(() => a.kill()); }
  ring(x: number): void { const a = pic(this.ctx, 'ring', x, this.surface, Z.sea + 2, 1); void this.s.run(1.1, (u) => { a.scaleX = 0.4 + 2.4 * easeOut(u); a.scaleY = 0.5 + 1.1 * easeOut(u); a.y = this.surface; a.alpha = 1 - u; }).then(() => a.kill()); for (let i = 0; i < 8; i++) this.steam(x + (i - 3.5) * 13, this.surface + 6, 0.7); }
  // ───────── residents ─────────
  scaleOf(g: number): number { return this.o.one ? 1 : (BODY[g][1] * this.cw) / 40; }
  place(g: number, home: number): { x: number; y: number } {
    if (home < 0) return { x: this.boatAt.x, y: this.boatAt.y + 20 }; const q = sideOf(home), i = cellOf(home), l = WANTS[g].len, h = this.h(q); let sum = 0, least = 99; for (let j = i; j < i + l; j++) { sum += h[j]; least = Math.min(least, h[j]); }
    const k = this.scaleOf(g); return { x: (this.x(q, i) + this.x(q, i + l - 1)) / 2, y: this.y(l > 1 ? (sum / l + least) / 2 : least) + 3 - BODY[g][0] * k };
  }
  people(homes: number[]): void { this.homes = [...homes]; for (const f of [...this.figures]) if (homes[f.g] < 0) this.drop(f); homes.forEach((p, g) => { if (p >= 0 && !this.figures.some((f) => f.g === g)) this.enter(g); }); this.lay(); }
  private drop(f: Figure): void { f.a.kill(); f.prop?.kill(); this.figures = this.figures.filter((v) => v !== f); }
  private enter(g: number): Figure { const k = this.scaleOf(g), p = this.place(g, this.homes[g]), a = pic(this.ctx, 'r' + g, p.x, p.y, Z.home + (WANTS[g].len > 1 ? 0 : 1), k), f: Figure = { g: g, a: a, prop: null, x: p.x, y: p.y, seed: g * 1.7, hop: 0, busy: false, k: k }; if (this.o.one) return f;
    const w = { sun: 'w-sun', rain: 'w-rain', cloud: 'w-cloud', wind: 'w-wind' }[this.sky]; if (g !== 6 && g !== 11) { f.prop = pic(this.ctx, w, p.x, p.y, Z.home + 3, k * (this.sky === 'sun' ? 0.72 : 0.9)); f.prop.visible = false; } this.figures.push(f); return f; }
  /** Somebody goes to a new home, from the boat or from the old one, in one long hop. */
  async move(g: number, home: number): Promise<void> {
    let f = this.figures.filter((v) => v.g === g)[0]; const from = f ? { x: f.x, y: f.y } : this.place(g, -1); this.homes[g] = home; if (!f) f = this.enter(g); const me = f; me.busy = true; hear(this.ctx, 'hop', { volume: 0.4 });
    await this.s.run(0.8, (k) => { const to = this.place(g, home); me.x = from.x + (to.x - from.x) * k; me.y = from.y + (to.y - from.y) * k + 90 * Math.sin(Math.PI * k); }); me.busy = false; if (home < 0) this.drop(me); else { me.hop = 1; hear(this.ctx, 'r' + g, { volume: 0.5 }); } this.lay(); this.moor();
  }
  sign(g: number, n: string, seconds = 1.8): void { const p = this.homes[g] >= 0 ? this.place(g, this.homes[g]) : this.place(g, -1), y = p.y + (PICS['r' + g].size[1] / 2) * this.scaleOf(g) + 14, a = pic(this.ctx, n, p.x, y, Z.effect + 2, 1.1); void this.s.run(0.25, (k) => { a.scaleX = a.scaleY = easeOut(k); }).then(() => this.s.run(0.3, (k) => { a.alpha = 1 - k; a.y = y + 14 * k; }, seconds)).then(() => a.kill()); }
  figureAt(x: number, y: number): number { for (const f of this.figures) { const [w, h] = PICS['r' + f.g].size; if (Math.abs(x - f.x) < Math.max(30, (w * f.k) / 2.4) && Math.abs(y - f.y) < (h * f.k) / 2) return f.g; } return -1; }
  // ───────── the boat ─────────
  /** Those who are waiting: the new guest first. */
  board(who: number[]): void { for (const a of this.boat) a.kill(); this.boat = []; if (!who.length) return; const list = who.slice(0, 3); [...list].reverse().forEach((g, k) => { const n = list.length - 1 - k, z = n ? 0.42 : 0.62, a = pic(this.ctx, 'r' + g, 0, 0, Z.sea + 3 - (n ? 0.5 : 0), z * (g === 10 || g === 6 ? 0.7 : 1)); a.state.dx = n ? (n === 1 ? -44 : 44) : 0; a.state.dy = -8 - BODY[g][0] * z * (g === 10 || g === 6 ? 0.7 : 1); this.boat.push(a); }); this.boat.push(pic(this.ctx, 'boat', 0, 0, Z.sea + 4, 0.86)); this.moor(); }
  private moor(): void { const lo = (q: Side): number => Math.max(...this.h(q).slice(10)), q: Side = this.o.one ? 1 : lo(1) <= lo(0) ? 1 : 0, y = Math.max(this.surface + 14, this.y(Math.max(this.h(q)[12], this.h(q)[13])) + 16); this.boatAt = { x: (q ? 1 : -1) * (Math.min(this.full, 1640) / 2 - 92), y: y, side: q }; }
  get aboard(): boolean { return this.boat.length > 0; }
  // ───────── what would happen ─────────
  ghost(q: Side, land: number[] | null, kind = 1): void {
    for (const a of this.ghosts) a.kill(); this.ghosts = []; if (!land) return; const h = this.h(q), put = (n: string, i: number, v: number): void => { const a = sized(this.ctx, n, this.x(q, i), this.y(v) + this.uh / 2, this.cw - 1, this.uh - 1, Z.ghost); this.ghosts.push(a); };
    for (let i = 0; i < CELLS; i++) { for (let v = h[i]; v < land[i]; v++) put('ghost' + kind, i, v); for (let v = land[i]; v < h[i]; v++) put('ghostx', i, v); }
  }
  goal(land: number[]): void { land.forEach((v, i) => { const a = sized(this.ctx, 'goal', this.x(1, i), 0, this.cw - 2, 28, Z.ghost - 1); this.s.each(() => { a.y = this.y(v) - this.uh * 0.5; a.scaleY = this.uh / 28; }, () => this.alive); }); }
  /** Lamps in the windows, one after the other. */
  async lights(): Promise<void> { for (const f of this.figures) { this.lamps.push(pic(this.ctx, 'lamp', f.x, f.y, Z.home + 4, 1.5)); hear(this.ctx, 'lamp', { volume: 0.3, rate: 0.9 + this.lamps.length * 0.03 }); await this.s.wait(0.28); } }
  private tick(dt: number): void {
    const t = this.ctx.time.now; if (Math.abs(this.uh - this.wish) > 0.02) { this.uh += (this.wish - this.uh) * Math.min(1, dt * 4); this.lay(); }
    this.swell += (this.wantSwell - this.swell) * Math.min(1, dt * 5); this.bump = Math.max(0, this.bump - dt * 1.6); const b = 0.05 * Math.sin(Math.min(1, this.bump) * Math.PI) * (this.bump > 1 ? 1.6 : 1), calm = 0.008 * Math.sin(t * 1.3); this.head.scaleX = this.swell + b * 0.6 + calm; this.head.scaleY = this.swell + b - calm; this.head.y = this.y(this.crater) + 76 * this.hk * this.head.scaleY - 4;
    for (const a of this.foams) { const f = a.state.f as number, x = (a.state.x as number) + (f ? 1 : -1) * ((t * 9) % 160); a.x = x; a.y = this.surface + (f ? -1 : 5) + 1.6 * Math.sin(t * 1.1 + f * 2); }
    const [bx, by] = [this.boatAt.x, this.boatAt.y + 26 + 3 * Math.sin(t * 1.2)]; this.boat.forEach((a) => { a.x = bx + ((a.state.dx as number) ?? 0); a.y = by + ((a.state.dy as number) ?? 0); a.angle = 1.2 * Math.sin(t * 0.9); });
    this.meet -= dt; if (this.meet < 0) { this.meet = 7; const l = PAIRS.map((_p, i) => i).filter((i) => together(this.homes, i)); if (l.length && !this.o.one) { const [p, r] = PAIRS[l[Math.floor(t / 7) % l.length]]; for (const f of this.figures) if (f.g === p || f.g === r) f.hop = 1; this.sign(p, 'heart', 1.4); } }
    for (const f of this.figures) { f.hop = Math.max(0, f.hop - dt * 1.7); const w = this.sky === 'wind' ? 3.4 * Math.sin(t * 2.2 + f.seed) + 2.4 : 0, up = 10 * Math.abs(Math.sin(f.hop * Math.PI * 2)); f.a.x = f.x; f.a.y = f.y + up; f.a.scaleY = 1 + 0.014 * Math.sin(t * 1.9 + f.seed); f.a.angle = -w * (WANTS[f.g].len > 1 ? 0.3 : 0.8); const p = f.prop; if (p) { const [, , fx, fy] = BODY[f.g], on = this.sky === 'rain' || (this.sky === 'wind' ? Math.sin(t * 0.8 + f.seed) > 0.2 : Math.sin(t * 0.5 + f.seed * 2) > 0); p.visible = on && !f.busy; const dy = this.sky === 'sun' ? 1 : this.sky === 'rain' ? 34 : this.sky === 'cloud' ? -18 : 6, dx = this.sky === 'cloud' ? 24 : this.sky === 'wind' ? 30 + 12 * Math.sin(t * 0.8 + f.seed) : 0; p.x = f.x + (fx + dx) * f.k; p.y = f.y + up + (fy + dy) * f.k; } }
    if (this.dark || this.lamps.length) { const l = this.figures.filter((f) => f.g === 6)[0]; if (l && !this.beam) this.beam = pic(this.ctx, 'beam', 0, 0, Z.home + 2, 1); if (this.beam) { this.beam.visible = !!l; if (l) { const c = Math.cos(t * 0.5); this.beam.scaleX = Math.abs(c) < 0.05 ? 0.05 : c; this.beam.x = l.x + 150 * c; this.beam.y = l.y + 42 * l.k; this.beam.alpha = 0.35 + 0.5 * Math.abs(c); } } }
  }
  end(): void { this.alive = false; }
}
