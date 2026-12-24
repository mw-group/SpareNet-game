// The street on screen: camera, houses, road, dominoes, Pim put together from parts; and what is saved.
import type { Actor, Ctx } from '../../../engine/api/core';
import { ART, TALL, THICK } from './art';
import { hash } from './brush';
import { look, type Stage } from './kit';
import { level, NEED, type Case, type Domino, type HeavyKind, type Run, type Street, type Thing } from './rules';

// ───────── What is kept ─────────
export interface Tape { stand: number[]; jump: number[]; mend: number[]; own: string[]; box: Case; lead: number }
export interface Saved { stamps: boolean[][]; blue: boolean[][]; coins: number; own: string[]; box: Case; home: boolean; at: number; best: (Tape | null)[]; longBest: number; longDay: number; ended: boolean; swap: boolean; seen: string[] }
const NEW: Saved = { stamps: [], blue: [], coins: 0, own: [], box: 'sunk', home: false, at: 0, best: [], longBest: 0, longDay: 0, ended: false, swap: false, seen: [] };
export const load = (ctx: Ctx): Saved => ({ ...JSON.parse(JSON.stringify(NEW)) as Saved, ...ctx.save.get<Partial<Saved>>('street', {}) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('street', s);
export const rung = (s: Saved, i: number): boolean => !!s.stamps[i]?.[0];
export const homeRung = (s: Saved, i: number): boolean => !!s.blue[i]?.some((b) => b);
/** The way home begins at the clock tower: street 12 first. */
export const isOpen = (s: Saved, i: number, home: boolean): boolean => (home ? s.ended && (i === 11 || homeRung(s, i + 1)) : i === 0 || rung(s, i - 1));
export const allRung = (s: Saved): boolean => [...Array(12).keys()].every((i) => rung(s, i));

const U = 40;
const RAD = 180 / Math.PI;

/** Pim, or anybody built like her: a body and four limbs, moved by the way she has run. */
export class Pim {
  private body: Actor; private arms: Actor[]; private thighs: Actor[]; private shins: Actor[]; private mood = '';
  placing = 0; flat: Actor | null = null;
  constructor(readonly s: Stage, readonly layer: number) {
    const far = layer - 0.2, near = layer + 0.2;
    this.thighs = [s.pic('pim-thigh', 0, 0, far), s.pic('pim-thigh', 0, 0, near)];
    this.shins = [s.pic('pim-shin', 0, 0, far - 0.05), s.pic('pim-shin', 0, 0, near - 0.05)];
    this.arms = [s.pic('pim-arm', 0, 0, far), s.pic('pim-arm', 0, 0, near + 0.1)];
    this.body = s.pic('pim-body', 0, 0, layer);
  }
  face(m: 'body' | 'hurry' | 'glad'): void { if (m !== this.mood) { this.mood = m; this.body.setImage(look(this.s.ctx, 'pim-' + m)); } }
  show(on: boolean): void { for (const a of [this.body, ...this.arms, ...this.thighs, ...this.shins]) a.visible = on; }
  /** x, y: the ground under her; z: size; way: how far she has run; air: 0 on the ground, else 0 to 1 through the jump. */
  pose(x: number, y: number, z: number, way: number, air: number, still = false, cheer = false): void {
    const f = way * Math.PI / 1.55, fly = air > 0;
    const bob = still ? 0 : fly ? 0 : Math.abs(Math.cos(f)) * 4.5, lean = still ? 0 : fly ? -4 : -7;
    const hipY = y + (50 + bob) * z, hx = x, at = (px: number, py: number): [number, number] => { const a = lean / RAD; return [hx + (px * Math.cos(a) - py * Math.sin(a)) * z, hipY + (px * Math.sin(a) + py * Math.cos(a)) * z]; };
    const [bx, by] = at(-12, 48); this.body.x = bx; this.body.y = by; this.body.angle = lean; this.body.scaleX = this.body.scaleY = z;
    for (let i = 0; i < 2; i++) {
      const p = f + i * Math.PI, a = still ? (i ? 0.06 : -0.06) : fly ? (i ? 1.05 : -0.75) : 0.18 + 0.82 * Math.sin(p), k = still ? 0 : fly ? (i ? 0.5 : 0.75) : 0.22 + 1.25 * Math.max(0, Math.cos(p)) ** 1.3;
      const t = this.thighs[i], q = this.shins[i], b = a - k;
      t.x = hx + 12 * z * Math.sin(a); t.y = hipY - 12 * z * Math.cos(a); t.angle = a * RAD; t.scaleX = t.scaleY = z;
      const kx = hx + 25 * z * Math.sin(a), ky = hipY - 25 * z * Math.cos(a);
      q.x = kx + 12 * z * Math.sin(b); q.y = ky - 12 * z * Math.cos(b); q.angle = b * RAD; q.scaleX = q.scaleY = z;
      const [sx, sy] = at(i ? 1 : 4, 37), put = i && this.placing > 0 ? Math.sin(this.placing * Math.PI) : 0;
      let w = still ? 0.1 : fly ? (i ? 2.4 : -1.6) : -0.95 * Math.sin(p); w = w * (1 - put) - 1.1 * put; if (cheer) w = i ? 2.7 + Math.sin(way * 6) * 0.25 : -2.7 - Math.sin(way * 6) * 0.25;
      const m = this.arms[i]; m.x = sx + 13 * z * Math.sin(w); m.y = sy - 13 * z * Math.cos(w); m.angle = w * RAD; m.scaleX = m.scaleY = z;
    }
  }
}

interface House { a: Actor; x: number; w: number; h: number; flag: Actor | null }
export class Town {
  cx = 6; ch = 0; span = 20; base = -150; S = 64;
  readonly pim: Pim; ode: Actor; private odeT = -1;
  private road: { a: Actor; x: number; w: number; tilt: number }[] = []; private houses: House[] = []; private fars: Actor[] = [];
  private dom = new Map<Domino, Actor>(); private shown = new Map<Domino, string>(); private things = new Map<Thing, Actor>(); private fell = new Map<Thing, { t: number; wet: Actor | null }>(); private feet: Actor[] = [];
  private post: Actor; private bellA: Actor; private rings = 0; ringing = 0; private arc: Actor; private limit: Actor; private broad = 0;
  private readonly place: Stage['scope'];
  bad = -1; marks = true; readonly end: number;
  constructor(readonly s: Stage, readonly street: Street, sky: number, readonly prints: number[] = []) {
    this.end = street.long + 14; this.place = s.scope;
    s.pic('sky-' + sky, 0, 0, -30);
    this.fars = [0, 1, 2].map(() => s.pic('far', 0, 0, -26));
    const night = s.keep(s.ctx.world.spawn({ x: 0, y: 0, layer: -17, shape: { kind: 'rect', width: 1400, height: 760, color: '#14233f' } })); night.alpha = [0, 0.05, 0.2, 0.36][sky];
    const cuts = new Set<number>([-16]); for (const t of street.things) if (t.kind === 'stair') cuts.add(t.x); for (const q of street.slopes) { cuts.add(q.from); cuts.add(q.to); }
    if (street.endless) this.broad = 5; else { const c = [...cuts, this.end].sort((a, b) => a - b); for (let i = 0; i + 1 < c.length; i++) { const n = Math.max(1, Math.round((c[i + 1] - c[i]) / 8)), w = (c[i + 1] - c[i]) / n; for (let k = 0; k < n; k++) this.road.push({ a: s.pic('road', 0, 0, 0), x: c[i] + k * w, w, tilt: (level(street, c[i] + k * w + w - 0.001) - level(street, c[i] + k * w)) / w }); } }
    if (this.broad) for (let i = 0; i < 6; i++) this.road.push({ a: s.pic('road', 0, 0, 0), x: 0, w: 8, tilt: 0 });
    for (let i = 0; i < 9; i++) this.houses.push({ a: s.pic('house-0', 0, 0, -20), x: -1e9, w: 0, h: 0, flag: i < 6 ? s.pic('bunting', 0, 0, -16) : null });
    for (const h of this.houses) h.a.visible = false;
    this.post = s.pic('post', 0, 0, 5); this.bellA = s.pic('bell', 0, 0, 6);
    this.arc = s.pic('arc', 0, 0, 3); this.limit = s.pic('limit', 0, 0, 3); this.arc.alpha = 0.75;
    this.ode = s.pic('ode-stand', 0, 0, 12);
    this.feet = prints.map(() => s.pic('foot', 0, 0, 2));
    this.pim = new Pim(s, 20);
  }
  X(x: number): number { return (x - this.cx) * this.S; }
  Y(x: number, up = 0): number { return this.base + (level(this.street, x) + up - this.ch) * this.S; }
  push(): void { this.odeT = 0; this.ode.setImage(look(this.s.ctx, 'ode-push')); }
  ring(): void { this.ringing = 1; }
  topple(t: Thing): void { this.fell.set(t, { t: 0, wet: t.kind === 'tub' ? this.s.pic('puddle', 0, 0, 4, { alpha: 0 }) : null }); }
  swat(t: Thing): void { this.things.get(t)?.setImage(look(this.s.ctx, 'cat-swat')); }

  /** Where the camera wants to be. */
  aim(run: Run, dt: number, still = false): void {
    let span: number, cx: number;
    if (run.end && run.end !== 'rang') { const at = run.end === 'empty' || run.end === 'water' ? run.x : run.dominoes[Math.max(0, run.endAt)]?.x ?? run.x; span = 19; cx = at + 1.5; }
    else if (run.arrived) { const back = Math.max(4, run.street.long - run.frontX); span = Math.max(19, Math.min(30, back + 13)); cx = Math.min(run.street.long + 5 - span / 2, run.frontX + span * 0.3); if (run.end) cx = run.street.long + 5 - span / 2; }
    else { const behind = run.front < 0 ? 4 : Math.min(18, run.x - run.frontX + 3); span = 15.5 + Math.max(4, behind); cx = run.x + 15.5 - span / 2; }
    const k = still ? 1 : 1 - Math.exp(-dt * (run.arrived || run.end ? 2.6 : 1.6));
    const right = this.cx + this.span / 2;
    this.span += (span - this.span) * k;
    // While she runs the right edge keeps exactly its distance, so nothing swims.
    if (!run.arrived && !run.end) { const want = run.x + 15.5; this.cx = (still || Math.abs(right - want) < 0.3 ? want : right + (want - right) * Math.min(1, k * 2 + 0.05)) - this.span / 2; }
    else this.cx += (cx - this.cx) * k;
    const h = level(this.street, Math.min(run.street.long, this.cx + this.span * 0.1));
    this.ch += (h - this.ch) * (still ? 1 : 1 - Math.exp(-dt * 3));
    this.S = 1280 / this.span;
  }

  /** Drawn also behind an open sheet: whatever is made here belongs to the street, not to the sheet. */
  draw(run: Run, dt: number): void { const now = this.s.scope; this.s.scope = this.place; this.paint(run, dt); this.s.scope = now; }
  private paint(run: Run, dt: number): void {
    const { S } = this, z = S / U, left = this.cx - this.span / 2 - 1, right = this.cx + this.span / 2 + 1, st = this.street;
    // Far roofs
    const fz = 0.8 + z * 0.25, fw = 1278 * fz, fx = -((this.cx * 9) % fw);
    this.fars.forEach((a, i) => { a.x = fx + (i - 1) * fw + fw / 2; a.y = this.base + 100 * fz - this.ch * 8; a.scaleX = a.scaleY = fz; });
    // Houses stand a little behind the street, and pass a little slower.
    const P = 0.78, hz = z * 0.66, x0 = this.cx * P;
    let need: { i: number; x: number; n: number; w: number }[] = [], x = -14, i = 0;
    const from = x0 - (this.span / 2) - 9, to = x0 + this.span / 2 + 2;
    if (st.endless) { const k = Math.max(0, Math.floor((from + 14) / 60)); x = -14 + k * 60; i = k * 11; }
    for (; x < to; i++) { const last = !st.endless && st.n === 12 && !st.home && x > st.long * P - 9; const n = i === 1 ? (st.n - 1) % 8 : Math.floor(hash(i, st.n) * 8), w = last ? 5.4 : ART['house-' + n].w / U * 0.66 - 0.42; if (st.endless && i % 11 === 10) { i++; x = -14 + Math.floor(i / 11) * 60; i--; continue; } if (x + w > from && need.length < 9) need.push({ i, x: x + w / 2, n: last ? -1 : n, w }); x += w; if (last) break; }
    this.houses.forEach((h, q) => {
      const d = need.find((e) => e.i % 9 === q);
      h.a.visible = !!d; if (h.flag) h.flag.visible = !!d;
      if (!d) return;
      const pic = d.n < 0 ? 'tower' : 'house-' + d.n;
      if (h.a.state['pic'] !== pic) { h.a.kill(); h.a = this.s.pic(pic, 0, 0, -20); h.a.state['pic'] = pic; }
      const sx = (d.x - x0) * S, art = ART[pic], wx = this.cx + sx / S, low = Math.min(this.Y(wx), this.Y(wx - d.w / 2), this.Y(wx + d.w / 2));
      h.a.x = sx; h.a.scaleX = h.a.scaleY = hz; h.a.y = low + (art.h / 2) * hz - 2;
      if (h.flag) { h.flag.x = sx + d.w * S / 2; h.flag.y = low + 235 * hz; h.flag.scaleX = h.flag.scaleY = hz * 0.95; }
    });
    // The road
    this.road.forEach((r, q) => {
      if (this.broad) r.x = (Math.floor(left / 8) + q) * 8, r.tilt = 0;
      const on = r.x < right && r.x + r.w > left; r.a.visible = on; if (!on) return;
      const mx = r.x + r.w / 2, y = this.base + (level(st, r.x + 0.001) + r.tilt * r.w / 2 - this.ch) * S;
      r.a.x = this.X(mx); r.a.angle = Math.atan(r.tilt) * RAD; r.a.y = y - 150 * z; r.a.scaleX = r.w / 8 * z * Math.hypot(1, r.tilt); r.a.scaleY = z;
    });
    for (const t of st.things) {
      const on = t.x < right + 3 && t.x + t.w > left - 5 && t.kind !== 'bag' || t.kind === 'bag' && t.x < right && t.x > left; let a = this.things.get(t);
      if (!on) { if (a) { a.kill(); this.things.delete(t); } continue; }
      if (!a) { a = this.s.pic(t.kind === 'bag' ? 'bag' : t.kind, 0, 0, t.kind === 'ditch' || t.kind === 'stair' ? 1 : 6); this.things.set(t, a); }
      const art = ART[t.kind], gx = this.X(t.x), gy = this.Y(t.x);
      a.scaleX = a.scaleY = z;
      if (t.kind === 'ditch') { a.x = this.X(t.x + t.w / 2); a.y = gy - 169 * z; a.scaleX = t.w * U / 112 * z; }
      else if (t.kind === 'stair') { a.x = gx - 20 * z; a.y = this.Y(t.x - 0.01) + 17 * z; }
      else if (t.kind === 'cat') { a.x = gx; a.y = gy + 32 * z; }
      else if (t.kind === 'bag') { a.visible = run.x < t.x; a.x = gx; a.y = gy + (34 + Math.sin(this.s.now * 3) * 4) * z; }
      else {
        const f = this.fell.get(t); let ang = 0;
        if (f) { f.t += dt; const u = Math.min(1, f.t / 0.42); ang = 88 * u * u; if (f.wet) { f.wet.x = gx + 130 * z; f.wet.y = gy + 1; f.wet.alpha = Math.min(1, Math.max(0, f.t - 0.35) * 2.4); f.wet.scaleX = z * (0.5 + 0.7 * Math.min(1, f.t)); f.wet.scaleY = z; } }
        const px = gx + art.w * 0.42 * z, r = ang / RAD, w = -art.w * 0.42 * z, h = art.h / 2 * z;
        a.x = px + w * Math.cos(r) + h * Math.sin(r); a.y = gy - w * Math.sin(r) + h * Math.cos(r) - 2 * z; a.angle = -ang;
        a.alpha = f ? Math.max(0, 1 - Math.max(0, f.t - 1.2)) : 1;
      }
    }
    // The dominoes: each leans on the next one, and sinks as that one falls.
    const list = run.dominoes;
    for (let q = 0; q < list.length; q++) {
      const d = list[q], on = d.x > left - 4 && d.x < right + 1; let a = this.dom.get(d);
      if (!on) { if (a) { a.kill(); this.dom.delete(d); this.shown.delete(d); } continue; }
      const pic = q === this.bad ? 'domino-bad' : 'domino-' + run.dots(d.push);
      if (!a || this.shown.get(d) !== pic) { a?.kill(); a = this.s.pic(pic, 0, 0, 10 - (q % 400) * 0.002); this.dom.set(d, a); this.shown.set(d, pic); a.state['t'] = a.state['t'] ?? (this.shown.size && q < list.length - 1 ? 1 : 0); }
      const next = list[q + 1], gap = next ? next.x - d.x : run.arrived ? st.long - d.x : 9, touch = Math.asin(Math.min(1, gap * U / (TALL * 1.02))) * RAD;
      let ang = 0;
      if (d.falls >= 0 && run.t > d.falls) {
        const nextFalls = next && next.falls >= 0 ? next.falls : -1, long = Math.max(0.12, gap / Math.max(2.2, 5.6 - 0.8 * gap)), reaches = !!next && gap <= run.reach + 0.01 || !next && run.arrived > 0 && gap <= run.reach;
        const u = Math.min(1, (run.t - d.falls) / long);
        if (nextFalls > 0) { const v = Math.min(1, (run.t - nextFalls) / 0.55), rest = 88 - Math.asin(Math.min(1, THICK / (gap * U + 1))) * RAD * 0.8; ang = touch + Math.max(0, rest - touch) * (v * v * (3 - 2 * v)); }
        else ang = reaches ? touch * u ** 1.7 : Math.min(88, touch * u ** 1.7 + (u >= 1 ? Math.min(88 - touch, (run.t - d.falls - long) * 260) : 0));
        if (run.end === 'heavy' && q === run.endAt) ang = Math.min(ang, 26);
      }
      const up = a.state['t'] as number; if (up < 1) a.state['t'] = Math.min(1, up + dt / 0.09);
      const rise = 0.55 + 0.45 * Math.min(1, (a.state['t'] as number) + 0.35), r = ang / RAD, px = this.X(d.x) + THICK / 2 * z, w = -THICK / 2 * z, h = TALL / 2 * z * rise;
      a.x = px + w * Math.cos(r) + h * Math.sin(r); a.y = this.Y(d.x) - w * Math.sin(r) + h * Math.cos(r); a.angle = -ang; a.scaleX = z; a.scaleY = z * rise;
    }
    for (const [d, a] of this.dom) if (!list.includes(d)) { a.kill(); this.dom.delete(d); }
    // How far the last one reaches
    const l = run.last, lim = run.limit(l.x), show = this.marks && !run.end && !run.arrived;
    this.arc.visible = this.limit.visible = show;
    if (show) { const w = lim - l.x; this.arc.scaleX = w * U / 132 * z; this.arc.scaleY = z * 0.98; this.arc.x = this.X(l.x + w / 2); this.arc.y = this.Y(l.x) + 66 * z; this.limit.x = this.X(lim); this.limit.y = this.Y(lim) - 12 * z; this.limit.scaleX = this.limit.scaleY = z * 1.2; }
    this.feet.forEach((a, q) => { const p = this.prints[q]; a.visible = p > left && p < right && !run.end; a.x = this.X(p); a.y = this.Y(p) - 9 * z; a.scaleX = a.scaleY = z * 1.15; a.alpha = p < run.x ? 0.3 : 1; });
    // Pim
    const air = run.air ? (run.x - run.airFrom) / Math.max(0.1, run.airTo - run.airFrom) : 0, k = z * 0.82;
    this.pim.placing = Math.max(0, this.pim.placing - dt / 0.22);
    const after = run.arrived ? Math.min(1, (run.t - run.arrived) / 0.7) : 0, px = run.arrived ? st.long + 3.6 * after : run.x;
    if (run.end === 'caught' || run.end === 'water') { this.pim.show(false); this.pim.flat ??= this.s.pic('pim-flat', 0, 0, 9.5); this.pim.flat.x = this.X(run.x + (run.end === 'water' ? 1.1 : 1.6)); this.pim.flat.y = this.Y(run.x) + (run.end === 'water' ? -1.15 * U : 26) * z; this.pim.flat.scaleX = this.pim.flat.scaleY = z * 0.95; this.pim.flat.angle = Math.sin(this.s.now * 5) * 2; }
    else {
      this.pim.face(run.end === 'rang' || run.arrived && after >= 1 ? 'glad' : run.front >= 0 && !run.arrived && run.ahead < 1.1 ? 'hurry' : 'body');
      const still = after >= 1 || !!run.end || run.t <= 0;
      this.pim.pose(this.X(px), this.Y(px) + (air ? Math.sin(air * Math.PI) * 1.25 * S : 0) - 5 * z, k, run.end === 'rang' ? this.s.now : px, air, still, run.end === 'rang');
    }
    // Ode at the beginning, the bell at the end
    const on = left < 2; this.ode.visible = on;
    if (on) { if (this.odeT >= 0) this.odeT += dt; const w = this.odeT >= 0 && this.odeT < 0.5 ? 0.3 : 0; this.ode.x = this.X(-1.75 + w); this.ode.y = this.Y(0) + 62 * z * 0.98; this.ode.scaleX = this.ode.scaleY = z * 0.95; }
    const bellOn = !st.endless && right > st.long - 2; this.post.visible = this.bellA.visible = bellOn;
    if (bellOn) { const bx = this.X(st.long) + 22 * z, by = this.Y(st.long); this.post.x = bx + 0; this.post.y = by + 146 * z; this.post.scaleX = this.post.scaleY = z; if (this.ringing > 0) { this.rings += dt; this.ringing = Math.max(0, 1 - this.rings / 4); } const sw = Math.sin(this.rings * 9) * 24 * this.ringing; this.bellA.x = bx - 24 * z + Math.sin(sw / RAD) * 30 * z; this.bellA.y = by + (256 - 34 * Math.cos(sw / RAD)) * z; this.bellA.angle = sw; this.bellA.scaleX = this.bellA.scaleY = z; }
  }
}
export const isHeavy = (k: string): k is HeavyKind => k in NEED;
