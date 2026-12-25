// The floe as it is seen: cells, what stands on them, the people, the dog and the seal. It is told what is so and moves
// everything there; it never decides anything.
import type { Actor, Ctx } from '../../../engine/api/core';
import { ART, FINDS, FOOT, HX, level, LIFT, PH, prepare, PW, ROW, TF, TH } from './art';
import { key, SIDES, SINK, type Cell } from './ice';

export type Does = 'stand' | 'fish' | 'hook' | 'pour' | 'sit';
export interface Man { i: number; a: Actor; x: number; y: number; tx: number; ty: number; does: Does; flip: number; pic: string }
interface Slab { a: Actor; foam: Actor; q: number; r: number; t: number; pic: number; gone: boolean }
interface Thing { a: Actor; name: string; k: string; x: number; y: number; held: boolean; big: number }
const SIZE = (n: string): [number, number, number] => (n === 'hut' ? [168, 176, 158] : [ART[n]?.w ?? 112, TH, TF]);
export const pics = (n: string): string => (n === 'stove' ? 'stove0' : n);
export class View {
  readonly cells = new Map<string, Slab>(); readonly things = new Map<string, Thing>(); readonly men: Man[] = []; private dog: Man | null = null; private seal: Actor | null = null; private sealK = ''; private t = 0; private cx = 0; private cy = 0; z = 1; private gx = 0; private gy = 0; private gz = 1; private glow: Actor; night = 0; storm = 0; asleep = false; private fires = 1;
  /** `room`: the part of the screen that the floe should fill. */
  constructor(private ctx: Ctx, private room = { x: 0, y: -36, w: 1120, h: 384 }, private grass = false) { prepare(ctx, grass ? ['grass0', 'grass1', 'halo'] : ['ice0', 'ice1', 'ice2', 'ice3', 'ice4', 'ice5', 'ice6', 'ice7', 'foam', 'halo', 'seal']); this.glow = ctx.world.spawn({ x: 0, y: 0, image: 'halo', size: { width: 420, height: 300 }, layer: 31 }); this.glow.alpha = 0; }
  /** Where the middle of a cell lies on the screen. */
  at(q: number, r: number): [number, number] { return [this.cx + (q + r / 2) * 2 * HX * this.z, this.cy - r * ROW * this.z]; }
  k(k: string): [number, number] { const [q, r] = k.split(',').map(Number); return this.at(q, r); }
  /** The cell under a point, there or not. */
  hit(x: number, y: number): string { const v = (this.cy - y) / (ROW * this.z), r0 = Math.round(v); let best = '', d = 1e9; for (let r = r0 - 1; r <= r0 + 1; r++) for (let q = Math.floor((x - this.cx) / (2 * HX * this.z) - r / 2) - 1, n = 0; n < 4; n++, q++) { const [a, b] = this.at(q, r), e = Math.hypot((a - x) / HX, (b - y) / 38); if (e < d) { d = e; best = key(q, r); } } return best; }
  /** The thing whose picture lies under a point. */
  grab(x: number, y: number): Thing | null { let best: Thing | null = null, d = 1e9; for (const o of this.things.values()) { const h = (o.name === 'hut' ? 90 : 46) * this.z, w = (o.name === 'hut' ? 66 : 48) * this.z, e = Math.hypot(x - o.x, (y - o.y - h * 0.4) * 0.8); if (Math.abs(x - o.x) < w && y > o.y - 22 * this.z && y < o.y + h && e < d) { d = e; best = o; } } return best; }
  private fit(list: Cell[], now: boolean): void { if (!list.length) return; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const c of list) { const x = (c.q + c.r / 2) * 2 * HX, y = -c.r * ROW; x0 = Math.min(x0, x - HX); x1 = Math.max(x1, x + HX); y0 = Math.min(y0, y - 82); y1 = Math.max(y1, y + 40); } const z = Math.min(1.24, this.room.w / (x1 - x0 + 70), this.room.h / (y1 - y0)); this.gz = z; this.gx = this.room.x - ((x0 + x1) / 2) * z; this.gy = this.room.y - ((y0 + y1) / 2) * z; if (now) { this.z = this.gz; this.cx = this.gx; this.cy = this.gy; } }
  /** Shows these cells. New ones rise, missing ones turn clear and sink. */
  show(list: Cell[], now = false): void {
    const { ctx } = this, keys = new Set(list.map((c) => key(c.q, c.r)));
    for (const c of list) { const k = key(c.q, c.r); let s = this.cells.get(k); if (!s || s.gone) { const foam = ctx.world.spawn({ x: 0, y: 0, image: this.grass ? 'halo' : 'foam', layer: 0.5 }), a = ctx.world.spawn({ x: 0, y: 0, image: this.grass ? `grass${(c.q * 7 + c.r * 3 + 70) % 2}` : `ice${level(c.t)}`, layer: 1 }); if (this.grass) foam.visible = false; s = { a, foam, q: c.q, r: c.r, t: c.t, pic: level(c.t), gone: false }; if (!now) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.35, 'out'); } this.cells.set(k, s); } this.thick(k, c.t); s.foam.visible = !this.grass && SIDES.some(([a, b]) => !keys.has(key(c.q + a, c.r + b))); }
    for (const [k, s] of this.cells) if (!keys.has(k) && !s.gone) { s.gone = true; void s.foam.tween({ alpha: 0 }, 0.6); void s.a.tween({ alpha: 0 }, 1.1, 'in').then(() => { s.a.kill(); s.foam.kill(); if (this.cells.get(k) === s) this.cells.delete(k); }); }
    this.fit(list, now); const names = new Set<string>(); for (const c of list) if (c.item) { names.add(c.item); this.thing(c.item, key(c.q, c.r), now); } for (const [n, o] of this.things) if (!names.has(n)) { o.a.kill(); this.things.delete(n); } this.place(0);
  }
  thick(k: string, t: number): void { const s = this.cells.get(k); if (!s || s.gone || this.grass) return; s.t = t; const l = level(Math.max(SINK, t)); if (l !== s.pic) { s.pic = l; s.a.setImage(`ice${l}`); } }
  private thing(name: string, k: string, now: boolean): void { let o = this.things.get(name); if (!o) { const n = pics(name); prepare(this.ctx, name === 'stove' ? ['stove0', 'stove1'] : [n]); const [w, h] = SIZE(n); o = { a: this.ctx.world.spawn({ x: 0, y: 0, image: n, size: { width: w, height: h }, layer: 5 }), name, k, x: 0, y: 0, held: false, big: 1 }; [o.x, o.y] = this.k(k); this.things.set(name, o); if (!now) { o.big = 0.3; } } else if (now) [o.x, o.y] = this.k(k); o.k = k; }
  /** Everybody who lives here; new ones step in from the rim. */
  folk(n: number, dog: boolean): void { while (this.men.length < n) { const i = this.men.length; prepare(this.ctx, ['stand', 'walk0', 'walk1', 'fish', 'hook', 'pour', 'sit'].map((p) => `f${i}-${p}`)); const a = this.ctx.world.spawn({ x: 0, y: 0, image: `f${i}-stand`, size: { width: PW, height: PH }, layer: 6 }), [x, y] = this.start(i); this.men.push({ i, a, x, y, tx: x, ty: y, does: 'stand', flip: 1, pic: '' }); } if (dog && !this.dog) { prepare(this.ctx, ['dog0', 'dog1']); const [x, y] = this.start(1); this.dog = { i: 9, a: this.ctx.world.spawn({ x, y, image: 'dog0', size: { width: 92, height: 70 }, layer: 6 }), x, y, tx: x, ty: y, does: 'stand', flip: 1, pic: '' }; } }
  private start(i: number): [number, number] { const l = [...this.cells.values()]; if (!l.length) return [0, 0]; const s = l[(i * 5 + 3) % l.length]; return this.at(s.q, s.r); }
  send(i: number, k: string, does: Does, dx = 0, dy = 0, flip = 0): void { const m = this.men[i]; if (!m) return; const [x, y] = this.k(k); m.tx = x + dx * this.z; m.ty = y + dy * this.z; m.does = does; if (flip) m.flip = flip; (m as Man & { turn?: number }).turn = flip; }
  /** Puts everyone where they were sent, at once. */
  jump(): void { for (const m of [...this.men, ...(this.dog ? [this.dog] : [])]) { m.x = m.tx; m.y = m.ty; } }
  /** Beds with or without somebody in them. */
  sleep(on: boolean): void { this.asleep = on; for (let i = 0; i < this.men.length; i++) { const o = this.things.get(`bed${i}`); if (o) { if (on) prepare(this.ctx, [`nap${i}`]); o.a.setImage(on ? `nap${i}` : `bed${i}`); } } if (!on) this.men.forEach((m, i) => { const o = this.things.get(`bed${i}`); if (o) { m.x = o.x; m.y = o.y - 8; } m.tx = m.x; m.ty = m.y; }); }
  sealAt(k: string): void { this.sealK = k; if (k && !this.seal) { this.seal = this.ctx.world.spawn({ x: 0, y: 0, image: 'seal', size: { width: 116, height: 74 }, layer: 6 }); this.seal.alpha = 0; void this.seal.tween({ alpha: 1 }, 0.6); } else if (!k && this.seal) { const a = this.seal; this.seal = null; void a.tween({ alpha: 0, y: a.y - 26 }, 0.7, 'in').then(() => a.kill()); } }
  fire(f: number): void { this.fires = [0.72, 1, 1.28][f]; }
  private place(dt: number): void {
    const { z } = this; for (const s of this.cells.values()) { const [x, y] = this.at(s.q, s.r); s.a.x = x; s.a.y = y - LIFT * z - (s.gone ? 8 : 0); s.a.scaleX = s.a.scaleY = z * 1.005; s.a.layer = 1 + (s.r + 20) * 0.04; s.foam.x = x; s.foam.y = y - 22 * z; const w = z * (1.02 + this.storm * 0.13 + 0.015 * Math.sin(this.t * 1.1 + s.q + s.r * 2)); s.foam.scaleX = s.foam.scaleY = w; if (!s.gone) s.foam.alpha = 0.75 + this.storm * 0.25; }
    const deep = (y: number): number => 5 + (400 - y) * 0.004; for (const o of this.things.values()) { const [x, y] = this.k(o.k); if (!o.held) { const f = dt ? Math.min(1, dt * 9) : o.big < 1 ? 0 : 1; o.x += (x - o.x) * f; o.y += (y - 8 * z - o.y) * f; } o.big += (1 - o.big) * Math.min(1, dt * 8); const [, h, foot] = SIZE(pics(o.name)), s = z * o.big * (o.name === 'hut' ? 0.92 : 0.98); o.a.scaleX = o.a.scaleY = s; o.a.x = o.x; o.a.y = o.y + (foot - h / 2) * s; o.a.layer = o.held ? 12 : deep(o.y); }
    const f = this.things.get('stove'); if (f) { this.glow.x = f.x; this.glow.y = f.y + 30 * z; this.glow.scaleX = this.glow.scaleY = z * (1.15 + 0.03 * Math.sin(this.t * 2.2)) * this.fires; this.glow.alpha = 0.12 + this.night * 0.85; } if (this.seal && this.sealK) { const [x, y] = this.k(this.sealK); this.seal.x = x; this.seal.y = y + 18 * z; this.seal.scaleX = this.seal.scaleY = z; this.seal.layer = deep(y); }
  }
  update(dt: number): void {
    this.t += dt; const f = Math.min(1, dt * 2.4), dx = this.cx, dy = this.cy; this.z += (this.gz - this.z) * f; this.cx += (this.gx - this.cx) * f; this.cy += (this.gy - this.cy) * f; void dx; void dy; this.place(dt); const st = this.things.get('stove'); if (st) st.a.setImage(`stove${Math.floor(this.t * 3.2) % 2}`);
    if (this.dog) { const m = this.men[2] ?? this.men[0]; if (m) { this.dog.tx = m.x - 54 * m.flip * this.z; this.dog.ty = m.y - 6; } } for (const m of [...this.men, ...(this.dog ? [this.dog] : [])]) {
      const d = Math.hypot(m.tx - m.x, m.ty - m.y), v = (m.i === 9 ? 190 : 210) * dt; let pic: string; if (d > (m.i === 9 ? 26 : 5)) { const s = Math.min(1, v / d); m.x += (m.tx - m.x) * s; m.y += (m.ty - m.y) * s; if (Math.abs(m.tx - m.x) > 6) m.flip = m.tx > m.x ? 1 : -1; pic = m.i === 9 ? 'dog0' : `f${m.i}-walk${Math.floor(this.t * 6 + m.i * 0.4) % 2}`; } else { const turn = (m as Man & { turn?: number }).turn; if (turn) m.flip = turn; pic = m.i === 9 ? (this.night > 0.4 ? 'dog1' : 'dog0') : `f${m.i}-${m.does}`; }
      if (pic !== m.pic) { m.pic = pic; m.a.setImage(pic); } m.a.visible = !this.asleep || m.i === 9; const s = this.z * (m.i === 9 ? 0.92 : 0.98), h = m.i === 9 ? 70 : PH, foot = m.i === 9 ? 63 : FOOT; m.a.scaleX = s * m.flip; m.a.scaleY = s; m.a.x = m.x + (m.i === 9 ? 0 : 20 * s * m.flip); m.a.y = m.y + (foot - h / 2) * s; m.a.layer = 5 + (400 - m.y) * 0.004 + 0.02;
    }
  }
  clear(): void { for (const s of this.cells.values()) { s.a.kill(); s.foam.kill(); } for (const o of this.things.values()) o.a.kill(); for (const m of this.men) m.a.kill(); this.dog?.a.kill(); this.seal?.kill(); this.glow.kill(); this.cells.clear(); this.things.clear(); this.men.length = 0; this.dog = null; }
}
void FINDS;
