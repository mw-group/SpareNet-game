// One Longer, One Shorter: one walk over one river, seen from the side.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, need, onStrip, strip } from './art';
import { DAILY, FALLS, PRICE, RIVERS, STEP, Walk, daily, land, paved, type River, type Spot } from './river';
import { LAYER, Notes, sk, store, write, type Store } from './ui';
import { T, langOf, say, type Lang } from './words';

export type Mode = { kind: 'river'; n: number } | { kind: 'daily'; day: number } | { kind: 'ditch' };
export interface End { ok: boolean; walk: Walk }
const CELL = 48, FOOT = -76, STRIP = 760, STRIP_Y = -246;
/** The little ditch where the thumb learns: two, two, three, three, four, and one shorter. */
export const DITCH: River = { cells: '#.#.#..#..#...#..#####', most: 5 };
const TEACH: Record<number, number> = { 4: 1, 10: 1, 14: -1 };
const STAGE = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3];
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Play {
  readonly mode: Mode; walk: Walk; readonly look: number; own: number[]; private ctx: Ctx; private s: Store; private lang: Lang;
  private on: { pause: () => void; end: (e: End) => void; coins: () => number; pay: () => void };
  private phase: 'pan' | 'go' | 'splash' | 'why' | 'shore' | 'over' = 'pan'; private t = 0; private wish = 0; private flight: { from: number; to: number; len: number } | null = null; private odd = 0;
  private pos = 0; private cam = 0; private lead = -170; private camTo: number | null = null; private hold = false; private held = false;
  private cells = new Map<number, Actor>(); private far: Actor[] = []; private near: Actor[] = []; private water: Actor[] = []; private sands: Actor[] = []; private shore: Actor; private po: Actor; private boy: Actor; private pose = '';
  private rings: Actor[] = []; private aim: Actor; private aimText: Actor; private arc: Actor[] = []; private socks: Actor[] = []; private bar: Actor; private here: Actor; private notes: Notes; private left: { a: Actor; at: number | null; y: number }[] = []; private card: { kill(): void }[] = []; private keys: { x: number; y: number; w: number; h: number; fn: () => void }[] = []; private cur = 0; private mark: Actor | null = null; private drops: { a: Actor; x: number; y: number; vx: number; vy: number }[] = []; private grab: { id: number; y: number; x: number; used: number } | null = null; private hand: Actor | null = null; private open = false; private big: Actor[] = [];

  constructor(ctx: Ctx, s: Store, mode: Mode, on: Play['on']) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.on = on; this.lang = langOf(ctx); this.own = mode.kind === 'river' ? s.own[mode.n] ??= [] : mode.kind === 'daily' ? s.days[mode.day]?.own ?? [] : [];
    const raw = mode.kind === 'river' ? RIVERS[mode.n] : mode.kind === 'daily' ? daily(mode.day) : DITCH; this.walk = new Walk(paved(raw, this.own)); this.look = mode.kind === 'river' ? STAGE[mode.n] : mode.kind === 'daily' ? mode.day % 4 : 0; const k = this.look;
    this.img('sky-' + k, 0, 0, 1000, 560, LAYER.sky); for (let i = 0; i < 2; i++) { this.far.push(this.img('far-' + k, i * 960, 14, 962, 220, LAYER.far)); this.near.push(this.img('near-' + k, i * 960, -28, 962, 130, LAYER.near)); this.water.push(this.img('water-' + k, i * 960, -172, 962, 210, LAYER.water)); }
    need(ctx, ['stone-0', 'stone-1', 'stone-2', 'mine', 'lily', 'lily-low', 'moss', 'ring', 'ring-no', 'aim', 'aim-no', 'dot', 'dot-red', 'dot-good', 'drop', 'wave', 'sock', 'sock-wet', 'boy-0', 'boy-1', 'boy-land', 'boy-stand', 'boy-cheer', 'boy-wet', 'finger', 'pebble', 'b-long', 'b-short']);
    for (let i = 0; i < 2; i++) this.sands.push(this.img('bank', 0, -92, 300, 130, LAYER.water + 1)); this.shore = this.img('shore', 0, -110, 560, 360, LAYER.water + 2); this.po = this.img('po', 0, 0, 170, 170, LAYER.water + 3);
    this.boy = this.img('boy-stand', 0, 0, 120, 150, LAYER.boy); for (let i = 0; i < 3; i++) this.rings.push(this.img('ring', 0, 0, 60, 34, LAYER.mark)); this.aim = this.img('aim', 0, 0, 70, 90, LAYER.mark + 2); this.aimText = write(ctx, 0, 0, '2', 34, C.cream, LAYER.mark + 3, { font: 'num' }); for (let i = 0; i < 6; i++) this.arc.push(this.img('dot', 0, 0, 13, 13, LAYER.mark + 1));
    const n = this.walk.river.cells.length; this.bar = this.img(strip(ctx, this.key, raw, this.own), 0, STRIP_Y, STRIP, 23, LAYER.hud); this.here = this.img('dot-red', 0, STRIP_Y, 22, 22, LAYER.hud + 2); for (const b of this.walk.banks) if (mode.kind !== 'ditch') { const f = this.img('dot-good', onStrip(b, n, STRIP), STRIP_Y + 13, 12, 12, LAYER.hud + 1); void f; }
    if (mode.kind === 'ditch') { this.bar.visible = this.here.visible = false; } else for (let i = 0; i < FALLS; i++) this.socks.push(this.img('sock', -452 + i * 42, 236, 38, 45, LAYER.hud));
    const b = this.img('b-pause', 446, 232, 60, 60, LAYER.hud); b.onTap(() => { if (this.phase !== 'over') on.pause(); }); this.notes = new Notes(ctx); this.buttons(); this.cam = mode.kind === 'ditch' ? 0 : Math.min(n, 30); this.intro(); this.place(0);
  }
  get key(): string { const m = this.mode; return m.kind === 'river' ? String(m.n) : m.kind === 'daily' ? 'd' + m.day : 'x'; }
  private img(image: string, x: number, y: number, w: number, h: number, layer: number): Actor { if (!image.startsWith('strip')) need(this.ctx, [image]); return this.ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); }
  private snd(name: string, volume = 0.5, rate = 1): void { this.ctx.audio.play(name, { volume, rate }); }
  /** The two big buttons for those who do not like to swipe. */
  buttons(): void { for (const a of this.big) a.kill(); this.big = []; if (!this.s.two) return; const l = this.img('b-long', 416, -92, 104, 104, LAYER.hud), k = this.img('b-short', -416, -92, 104, 104, LAYER.hud); l.onTap(() => this.turn(1)); k.onTap(() => this.turn(-1)); this.big = [l, k]; for (const a of this.big) a.alpha = 0.92; }
  private intro(): void {
    const m = this.mode, r = this.walk.river, l = this.lang, s = this.s; let t = ''; if (m.kind === 'ditch') return; const once = (k: string, line: string): void => { if (!s.seen[k] && !t) { s.seen[k] = true; store(this.ctx, s); t = line; } };
    if (r.cells.includes('o')) once('lily', say(T.lily, l)); if (r.cells.includes('=')) once('moss', say(T.moss, l)); if (r.most > 4) once('most' + r.most, say(T.most, l, r.most)); if (t) this.notes.say(t, 5);
  }

  // ───────── Where things are ─────────
  private sx(i: number): number { return this.lead + (i - this.cam) * CELL; }
  private place(dt: number): void {
    const c = this.walk.river.cells, n = c.length, a = Math.floor(this.cam - 8), b = Math.ceil(this.cam + 22);
    for (const [i, v] of this.cells) if (i < a || i > b) { v.kill(); this.cells.delete(i); }
    for (let i = Math.max(0, a); i <= Math.min(n - 1, b); i++) { const k = c[i]; if (k === '.') continue; let v = this.cells.get(i); if (!v) { v = this.img(this.own.includes(i) ? 'mine' : k === 'o' ? 'lily' : k === '=' ? 'moss' : 'stone-' + ((i * 7) % 3), 0, -96, 64, 60, LAYER.cell); this.cells.set(i, v); } v.x = this.sx(i); }
    const tile = (l: Actor[], k: number): void => { const o = (((this.cam * CELL * k) % 960) + 960) % 960; l[0].x = -o; l[1].x = 960 - o; }; tile(this.far, 0.16); tile(this.near, 0.5); tile(this.water, 1);
    this.sands.forEach((v, i) => { v.visible = this.mode.kind !== 'ditch'; v.x = this.sx(this.walk.banks[i]) + 24; }); this.shore.x = this.sx(n) + 256; this.po.x = this.sx(n) + 210; this.po.y = 12;
    if (this.phase !== 'splash' && this.phase !== 'why') { const f = this.flight, k = f ? clamp(this.t / STEP, 0, 1) : 0, h = f ? 40 + f.len * 14 : 0; this.boy.x = this.sx(this.pos); const ground = this.pos >= n ? FOOT + 24 : FOOT; this.boy.y = ground + 58 + (f ? 4 * h * k * (1 - k) + (f.to >= n ? 24 * k : 0) : 0); this.dress(!f ? (this.phase === 'shore' ? 'boy-cheer' : 'boy-stand') : k < 0.12 || k > 0.9 ? 'boy-land' : this.odd % 2 ? 'boy-1' : 'boy-0'); }
    this.here.x = onStrip(clamp(this.pos, 0, n - 1), n, STRIP); for (const v of this.left) if (v.at !== null) v.a.x = this.sx(v.at);
    for (const d of this.drops) { d.vy -= 900 * dt; d.x += d.vx * dt; d.y += d.vy * dt; d.a.x = d.x; d.a.y = d.y; if (d.y < -130) d.a.kill(); } this.drops = this.drops.filter((d) => d.a.alive);
  }
  private dress(p: string): void { if (this.pose !== p) { this.pose = p; this.boy.setImage(p); } }
  /** The three places where the step after this one can end. */
  private marks(show: boolean): void {
    const f = this.flight, w = this.walk, from: Spot | null = show && f && f.to < w.river.cells.length ? { at: f.to, len: f.len } : show && !f && this.phase === 'pan' ? null : null, o = from ? (w.river.cells[from.at] === '=' ? [from.len] : [from.len - 1, from.len, from.len + 1].filter((k) => k >= 1 && k <= w.river.most)) : []; const pick = from ? this.next(from) : 0;
    this.rings.forEach((r, i) => { const k = o[i]; r.visible = k !== undefined; if (k === undefined || !from) return; const to = from.at + k, l = land(w.river, to, k); r.x = this.sx(to); r.y = to >= w.river.cells.length ? -52 : -80; r.setImage(l === 'stand' || l === 'across' ? 'ring' : 'ring-no'); });
    this.aim.visible = this.aimText.visible = !!from; for (const a of this.arc) a.visible = !!from; if (!from) return; const to = from.at + pick, l = land(w.river, to, pick), good = l === 'stand' || l === 'across', x = this.sx(to), y0 = to >= w.river.cells.length ? 6 : -20; this.aim.setImage(good ? 'aim' : 'aim-no'); this.aim.x = x; this.aim.y = y0; this.aimText.x = x; this.aimText.y = y0 + 14; this.aimText.setText(String(pick)); this.aimText.alpha = 1; this.arc.forEach((a, i) => { const k = (i + 1) / 7, h = 40 + pick * 14; a.x = this.sx(from.at + pick * k); a.y = FOOT + 20 + 4 * h * k * (1 - k) * 0.8; });
  }
  private next(s: Spot): number { const w = this.walk, o = w.river.cells[s.at] === '=' ? [s.len] : [s.len - 1, s.len, s.len + 1].filter((k) => k >= 1 && k <= w.river.most), v = s.len + this.wish; return o.includes(v) ? v : o.reduce((a, b) => (Math.abs(b - v) < Math.abs(a - v) ? b : a)); }

  // ───────── The walk ─────────
  private leap(): void { const w = this.walk; if (this.mode.kind === 'ditch' && land(w.river, w.now.at + w.length(this.wish), w.length(this.wish)) === 'wet') this.wish = [0, 1, -1].find((v) => land(w.river, w.now.at + w.length(v), w.length(v)) !== 'wet') ?? 0; const len = w.length(this.wish); this.flight = { from: w.now.at, to: w.now.at + len, len }; this.wish = 0; this.t = 0; this.odd++; this.hold = false; this.snd('hop', 0.18, 1.25 - len * 0.06); }
  private landed(): void {
    const f = this.flight!, w = this.walk, l = w.step(f.len), c = w.river.cells[f.to]; this.pos = f.to;
    if (l === 'wet' || l === 'sink') { this.fall(l); return; } if (l === 'across') { this.flight = null; this.phase = 'shore'; this.t = 0; this.snd('step' + f.len, 0.5); this.snd('won', 0.5); this.marks(false); return; }
    this.snd('step' + f.len, 0.55); if (c === 'o') this.snd('lily', 0.4); if (c === '=') this.snd('moss', 0.4); const a = this.cells.get(f.to); if (a) { a.y = -101; void a.tween({ y: -96 }, 0.24, 'out'); } if (this.mode.kind !== 'ditch' && w.trail.length === 1 && w.stage) this.snd('bank', 0.4); this.leap();
  }
  private fall(l: 'wet' | 'sink'): void {
    const f = this.flight!; this.flight = null; this.phase = 'splash'; this.t = 0; this.marks(false); this.dress('boy-wet'); this.boy.x = this.sx(f.to); this.boy.y = -150; void this.boy.tween({ y: -112 }, 0.3, 'out'); this.snd('splash', 0.6); const x = this.sx(f.to); for (let i = 0; i < 12; i++) { const a = this.img('drop', x, -90, 18, 24, LAYER.front); this.drops.push({ a, x: x + (i - 5.5) * 5, y: -90, vx: (i - 5.5) * 34, vy: 260 + ((i * 71) % 150) }); }
    const o = this.img('wave', x, -110, 60, 16, LAYER.front - 1); void o.tween({ scaleX: 3, scaleY: 2.4, alpha: 0 }, 0.7, 'out').then(() => o.kill()); if (l === 'sink') this.cells.get(f.to)?.setImage('lily-low'); const s = this.socks[FALLS - this.walk.falls]; s?.setImage('sock-wet');
  }
  /** Shows from which place on there was no way any more. */
  private why(): void {
    this.phase = 'why'; this.t = 0; const w = this.walk, tr = w.trail, m = w.mistake(), l = this.lang, end = tr[tr.length - 1], sink = land(w.river, end.at, end.len) === 'sink'; this.cur = 0;
    if (m) { const i0 = tr.findIndex((v) => v.at === m.at), ago = tr.length - 1 - i0, path = (from: number, len: number, image: string, size: number, lift = 0): void => { const h = 40 + len * 14, n = Math.max(3, len * 2 + 1); for (let i = 1; i < n; i++) { const k = i / n; this.pin(image, from + len * k, FOOT + 14 + lift + 4 * h * k * (1 - k) * 0.8, size); } };
      for (let i = i0; i < tr.length - 1; i++) path(tr[i].at, tr[i + 1].at - tr[i].at, 'dot-red', 15); path(m.at, m.len, 'dot-good', 17, 6); const g = this.pin('aim', m.at + m.len, m.at + m.len >= w.river.cells.length ? 6 : -20, 70, 90); g.scaleX = g.scaleY = 0.9; const n = write(this.ctx, 0, -7, String(m.len), 32, C.cream, LAYER.mark + 4, { font: 'num' }); this.left.push({ a: n, at: m.at + m.len, y: 0 }); this.pin('ring', m.at, -80, 60, 34);
      const mid = (m.at + end.at) / 2; this.camTo = mid + (this.lead) / CELL; this.text(0, -158, sink ? `${say(T.sink, l)}` : ago <= 1 ? say(T.back1, l, m.len, m.took) : say(T.back, l, m.len, m.took, ago), 25, 860); }
    const p = end, can = w.helps(p) && this.mode.kind !== 'ditch', coins = this.on.coins(), price = this.mode.kind === 'daily' ? 1 : PRICE; if (can && coins >= price) { this.button(-150, -210, 330, 56, say(T.put, l), () => this.lay(p), 'side', price); this.button(190, -210, 250, 56, say(w.lost ? T.see : T.on, l), () => this.up(), 'main'); } else this.button(0, -210, 280, 56, say(w.lost ? T.see : T.on, l), () => this.up(), 'main'); this.cur = this.keys.length - 1;
    this.bar.visible = this.here.visible = false;
  }
  private pin(image: string, at: number, y: number, w: number, h = w): Actor { const a = this.img(image, this.sx(at), y, w, h, LAYER.mark + 3); this.left.push({ a, at, y }); return a; }
  private text(x: number, y: number, t: string, size: number, room: number): void { const a = write(this.ctx, x, y, t, size, C.cream, LAYER.hud + 3, { room: room - 40 }); const p = sk.panel({ x, y, width: Math.min(room, a.width * a.scaleX + 50), height: 46, style: 'strip', layer: LAYER.hud + 1 }); this.card.push(a, p); }
  private button(x: number, y: number, w: number, h: number, label: string, fn: () => void, style: string, price = 0): void { const a = sk.panel({ x, y, width: w, height: h, style, layer: LAYER.hud + 2 }), t = write(this.ctx, x - (price ? 34 : 0), y + 2, label, 25, style === 'main' ? C.cream : C.ink, LAYER.hud + 4, { room: w - (price ? 100 : 30) }); this.card.push(a, t); if (price) { this.card.push(this.img('pebble', x + w / 2 - 64, y + 2, 34, 31, LAYER.hud + 4), write(this.ctx, x + w / 2 - 32, y + 2, String(price), 26, C.ink, LAYER.hud + 4, { font: 'num' })); } const k = { x, y, w, h, fn: () => { if (this.phase === 'why' && this.t > 0.25 && this.open) { this.snd('tap', 0.6); fn(); } } }; this.keys.push(k); a.onTap(k.fn); }
  private lay(p: Spot): void { this.on.pay(); this.own.push(p.at); this.walk.pave(p.at); const m = this.mode; if (m.kind === 'river') this.s.own[m.n] = this.own; store(this.ctx, this.s); this.cells.get(p.at)?.kill(); this.cells.delete(p.at); this.snd('put', 0.6); this.bar.setImage(strip(this.ctx, this.key, m.kind === 'river' ? RIVERS[m.n] : m.kind === 'daily' ? daily(m.day) : DITCH, this.own)); this.ctx.platform.event('stone', { river: m.kind === 'river' ? m.n + 1 : 0 }); this.up(); }
  private up(): void { for (const v of this.left) v.a.kill(); this.left = []; for (const c of this.card) c.kill(); this.card = []; this.keys = []; this.mark?.kill(); this.mark = null; const w = this.walk; if (w.lost) { this.phase = 'over'; this.on.end({ ok: false, walk: w }); return; } for (const [i, a] of this.cells) if (w.river.cells[i] === 'o') a.setImage('lily'); w.again(); this.pos = w.now.at; this.bar.visible = this.here.visible = this.mode.kind !== 'ditch'; this.camTo = null; this.phase = 'pan'; this.t = -0.2; this.wish = 0; }

  // ───────── Hands ─────────
  private turn(d: number): void { if (this.phase !== 'go' && this.phase !== 'pan') return; const was = this.wish; this.wish = clamp(this.wish + d, -1, 1); if (was !== this.wish) this.snd(d > 0 ? 'more' : 'less', 0.3); }
  /** One swipe is one change, however long it is. */
  private hands(): void {
    const { input } = this.ctx; if (input.pressed('pause') && this.phase !== 'over') { this.on.pause(); return; } const v = input.stick('move'), up = Math.abs(v.y) > 0.5 && Math.abs(v.y) >= Math.abs(v.x) ? Math.sign(v.y) : 0;
    if (this.phase === 'why') { const x = Math.abs(v.x) > 0.5 ? Math.sign(v.x) : up; if (!x) this.held = false; else if (!this.held) { this.held = true; this.cur = clamp(this.cur + (this.mark ? x : 0), 0, this.keys.length - 1); this.mark?.kill(); const k = this.keys[this.cur]; this.mark = sk.panel({ x: k.x, y: k.y, width: k.w + 12, height: k.h + 12, style: 'pick', layer: LAYER.hud + 3 }); } if (input.pressed('ok')) this.keys[this.cur]?.fn(); return; }
    if (!up) this.held = false; else if (!this.held) { this.held = true; this.turn(up); } if (input.pressed('longer')) this.turn(1); if (input.pressed('shorter')) this.turn(-1);
    for (const f of input.pointers) { if (f.pressed && !this.grab) { this.grab = { id: f.id, x: f.x, y: f.y, used: 0 }; if (this.phase === 'pan' && this.t < 1.2) this.t = Math.max(this.t, 1.2); } const g = this.grab; if (!g || g.id !== f.id) continue; const d = Math.sign(f.y - g.y); if (d === g.used) g.y = f.y; else if (Math.abs(f.y - g.y) > 24) { this.turn(d); g.y = f.y; g.used = d; } if (!f.down) { if (!g.used && Math.abs(f.x - g.x) < 20) this.tap(f.x, f.y); this.grab = null; } }
    if (this.phase === 'pan' && input.pressed('ok')) this.t = Math.max(this.t, 1.6);
  }
  private tap(x: number, y: number): void { const f = this.flight; if (!f || this.phase !== 'go' || y > 60 || y < -140) return; let b = 0, d = 34; for (const k of [-1, 0, 1]) { const e = Math.abs(this.sx(f.to + f.len + k) - x); if (e < d) { d = e; b = k; } } if (d < 34) { const was = this.wish; this.wish = b; if (was !== b) this.snd(b > was ? 'more' : 'less', 0.3); } }

  update(dt: number, open: boolean): void {
    this.open = open; if (!open) return; this.notes.update(dt); this.hands(); if (this.phase === 'over') return; const w = this.walk;
    if (this.phase === 'pan') { this.t += dt; const back = this.t > (w.trail.length === 1 && w.steps ? 0 : 0.5) || this.mode.kind === 'ditch' || w.steps > 0; if (back) this.cam += (w.now.at - this.cam) * Math.min(1, dt * (w.steps ? 6 : 3.4)); this.pos = w.now.at; if (this.t > (w.steps ? 0.7 : this.mode.kind === 'ditch' ? 1 : 1.9) && Math.abs(this.cam - w.now.at) < 0.4) { this.phase = 'go'; this.leap(); } }
    else if (this.phase === 'go') {
      const f = this.flight!; let on = true; if (this.mode.kind === 'ditch') { const need1 = TEACH[f.to]; if (need1 !== undefined && this.wish !== need1) { if (this.t > STEP * 0.55) { on = false; if (!this.hold) this.teach(need1); } } else if (this.hold) { this.hold = false; this.notes.clear(); this.hand?.kill(); this.hand = null; } if (f.to === 7 && this.t < 0.05) this.notes.say(say(T.same, this.lang), 2); if (f.to === 17 && this.t < 0.05) this.notes.say(say(T.done, this.lang), 3); }
      if (on) this.t += dt; const k = clamp(this.t / STEP, 0, 1); this.pos = f.from + f.len * k; if (this.t >= STEP) { const rest = this.t - STEP; this.landed(); if (this.phase === 'go') { this.t = Math.min(rest, 0.05); this.pos = f.to; } }
    } else if (this.phase === 'splash') { this.t += dt; if (this.t > 0.6) this.why(); } else if (this.phase === 'why') { this.t += dt; if (this.camTo !== null) this.cam += (this.camTo - this.cam) * Math.min(1, dt * 5); this.boy.x = this.sx(w.trail[w.trail.length - 1].at); } else if (this.phase === 'shore') { this.t += dt; if (this.t > 1.5) { this.phase = 'over'; this.on.end({ ok: true, walk: w }); } }
    if (this.phase === 'go' || this.phase === 'shore') { const len = this.flight?.len ?? 2; this.cam += (this.pos - this.cam) * Math.min(1, dt * 14); this.lead += (-150 - (len - 2) * 22 - this.lead) * Math.min(1, dt * 1.6); }
    if (this.hand) { const m = (this.ctx.time.now % 1.2) / 1.2, d = TEACH[this.flight?.to ?? 0] ?? 1; this.hand.y = -70 + d * (m * 90 - 40); this.hand.alpha = m < 0.15 ? m / 0.15 : m > 0.75 ? (1 - m) / 0.25 : 1; }
    this.place(dt); this.marks(this.phase === 'go');
  }
  private teach(d: number): void { this.hold = true; const touch = this.ctx.input.device === 'touch'; this.notes.say(say(d > 0 ? (touch ? T.up : T.upKey) : touch ? T.down : T.downKey, this.lang), 60); if (touch) { this.hand?.kill(); this.hand = this.img('finger', 330, -70, 84, 96, LAYER.hud + 5); } }
}
