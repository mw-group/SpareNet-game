// Open at Eight: one evening. First a look round without a clock, then the gardener walks and waters until the gate opens.
import type { Actor, Ctx } from '../../../engine/api/core';
import { LOOK, STEPC, need, place } from './art';
import { FILL, KINDS, NIGHTS, WELL, off, pour, speed, volume, way, type Night, type P } from './garden';
import { C, LAYER, NOTE, store, type Store } from './look';
import { Notes, sk, write } from './sheet';
import { FLOWER, HABIT, T, langOf, say, type Lang } from './words';

export type Mode = { kind: 'night'; n: number } | { kind: 'own'; garden: Night };
export interface Fate { k: number; off: number | null; end: number }
export interface End { open: number; ok: boolean; all: boolean; corner: boolean; fates: Fate[] }
interface Plant { k: number; c: number; r: number; loose: boolean; bed: Actor; a: Actor; glow: Actor; tag: Actor[]; lamp: Actor | null; hot: boolean; end: number | null; state: 'dry' | 'grow' | 'open' | 'gone'; no: Actor | null; old: Actor[]; ribbon: Actor | null }
const FL = 0.84, FOOT = 38;

export class Play {
  readonly mode: Mode; readonly g: Night; readonly rows: number; phase: 'plan' | 'run' | 'eight' | 'over' = 'plan'; left: number;
  private ctx: Ctx; private s: Store; private l: Lang; private on: { pause: () => void; end: (e: End) => void }; private notes: Notes;
  private plants: Plant[] = []; private order: number[] = []; private at: P = { c: WELL.c, r: WELL.r + 0.15 }; private path: P[] = []; private hero: Actor; private step = 0; private face = 1; private aim = -1; private arm = false; private pouring = 0; private pourAt = -1; private can: number; private filling = 0; private spray: Actor;
  private drops: Actor[] = []; private hands: Actor[]; private secs: Actor; private count: Actor; private ring: Actor; private dusk: Actor; private dark: Actor; private gate: Actor; private plan: Actor[] = []; private card: Actor[] = []; private sel = -1; private drag: { i: number; moved: boolean } | null = null; private down: { x: number; y: number } | null = null; private carry = -1; private held = false;
  private bands: boolean; private peek = 0; private hold = false; private lesson = 0; private finger: Actor | null = null; private tick = 99; private watch: Actor | null = null; private stepT = 0; private readonly own: Store['own']; private wx = 0; private wy = 0;

  constructor(ctx: Ctx, s: Store, mode: Mode, on: Play['on']) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.on = on; this.l = langOf(ctx); this.own = s.own; const n = mode.kind === 'night' ? mode.n : -1; this.g = mode.kind === 'night' ? { ...NIGHTS[mode.n], spots: NIGHTS[mode.n].spots.map((q) => ({ ...q })) } : mode.garden; const g = this.g, l = this.l;
    this.rows = Math.max(3, ...g.spots.map((q) => q.r)); this.left = g.long; this.bands = n >= 0 && n < 6; this.can = volume(this.own); const yard = g.stream ? 'yard-4s' : 'yard-' + this.rows;
    if (g.free) { const used = new Set(g.spots.slice(0, -g.free).map((q) => q.c * 9 + q.r)); let k = g.spots.length - g.free; for (let r = this.rows; r > 0 && k < g.spots.length; r--) for (const c of [5, 0, 4, 1]) if (k < g.spots.length && !used.has(c * 9 + r)) { g.spots[k].c = c; g.spots[k].r = r; used.add(c * 9 + r); k++; } }
    const kinds = [...new Set(g.spots.map((q) => KINDS[q.k].id))]; need(ctx, [yard, 'bed', 'bed-wet', 'ring', 'water', 'well', 'hero-0', 'hero-1', 'hero-2', 'hero-w', 'gate-0', 'gate-1', 'guest-' + g.guest, 'lamp', 'dial', 'hand-h', 'hand-m', 'drop', 'drop-0', 'tick', 'cross', 'ribbon', 'b-pause', 'b-eye', 'finger', ...kinds.flatMap((k) => ['shut-' + k, 'open-' + k, 'gone-' + k, 'glow-' + k])]);
    const pic = (image: string, x: number, y: number, w: number, h: number, layer: number): Actor => ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer });
    pic(yard, 0, 0, 1280, 760, LAYER.back); this.dusk = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 1400, height: 800, color: '#ff8a4a' }, layer: LAYER.tint }); this.dusk.alpha = 0.07; this.dark = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 1400, height: 800, color: '#0d1840' }, layer: LAYER.tint + 1 }); this.dark.alpha = 0;
    const [wx, wy] = place(2.5, 0, this.rows), [ex] = place(2.5, this.rows, this.rows); this.wx = wx; this.wy = wy + 20; const well = pic('well', wx - 6, wy + 26, 100, 117, 20 + 2.5); well.onTap(() => undefined); this.gate = pic('gate-0', ex + 96, wy + 30, 108, 175, 19);
    g.spots.forEach((q, i) => { const id = KINDS[q.k].id, p: Plant = { ...q, loose: i >= g.spots.length - g.free, bed: pic('bed', 0, 0, 84, 50, LAYER.plot), a: pic('shut-' + id, 0, 0, 100 * FL, 116 * FL, 20), glow: pic('glow-' + id, 0, 0, 150, 150, LAYER.plot + 2), tag: [], lamp: null, hot: false, end: null, state: 'dry', no: null, old: [], ribbon: g.must.includes(i) ? pic('ribbon', 0, 0, 34, 29, 40) : null }; p.glow.alpha = 0.45; this.plants.push(p); this.put(p); });
    this.ring = pic('ring', 0, 0, 100, 62, LAYER.plot + 3); this.ring.visible = false; this.hero = pic('hero-0', 0, 0, 91, 105, 21); this.spray = pic('water', 0, 0, 40, 40, 41); this.spray.visible = false; this.stand();
    // Above: what is in the can, the clock, how many are open.
    sk.panel({ x: -318, y: 238, width: 232, height: 50, style: 'dark', layer: LAYER.hud }); const full = volume(this.own); for (let i = 0; i < full; i++) this.drops.push(pic('drop', -318 + (i - (full - 1) / 2) * 27, 238, 24, 29, LAYER.hud + 1));
    sk.panel({ x: 30, y: 238, width: 200, height: 50, style: 'dark', layer: LAYER.hud }); pic('dial', -52, 236, 68, 68, LAYER.hud + 1); this.hands = [pic('hand-h', -52, 236, 7, 34, LAYER.hud + 2), pic('hand-m', -52, 236, 6, 48, LAYER.hud + 3)]; this.secs = write(ctx, 56, 239, '', 34, C.lamp, LAYER.hud + 2, { font: 'num' });
    sk.panel({ x: 268, y: 238, width: 190, height: 50, style: 'dark', layer: LAYER.hud }); pic('open-' + KINDS[g.spots[0].k].id, 204, 244, 50, 58, LAYER.hud + 1); this.count = write(ctx, 284, 239, '', 30, C.pale, LAYER.hud + 2, { font: 'num' });
    const pause = pic('b-pause', -446, 236, 60, 60, LAYER.hud + 1); pause.onTap(() => this.on.pause()); if (!this.bands) { const e = pic('b-eye', 446, 236, 60, 60, LAYER.hud + 1); e.onTap(() => this.look()); }
    this.notes = new Notes(ctx); this.order = n >= 0 ? (s.ordered[n] ?? []).filter((i) => i < this.plants.length) : []; if (this.own.includes('watch')) { this.watch = write(ctx, 0, 0, '', 28, C.lamp, 58, { font: 'num', outline: { color: C.ink, width: 6 } }); this.watch.visible = false; }
    this.tags(); this.clock(); this.hud(); if (n === 0 && !s.at) { this.phase = 'run'; this.hold = true; this.lesson = 1; this.finger = pic('finger', 0, 0, 62, 80, 62); this.notes.say(say(ctx.input.device === 'touch' ? T.first1 : T.first1k, l), 999); } else this.planning(n);
  }
  private seen(id: string): boolean { if (this.s.hints.includes(id)) return true; this.s.hints.push(id); store(this.ctx, this.s); return false; }
  private put(p: Plant): void { const [x, y] = place(p.c, p.r, this.rows); p.bed.x = x; p.bed.y = y; p.a.x = x; p.a.y = y + FOOT; p.a.layer = 20 + p.c; p.glow.x = x; p.glow.y = y + 44; if (p.ribbon) { p.ribbon.x = x + 24; p.ribbon.y = y + 8; } }
  private stand(): void { const [x, y] = place(this.at.c, this.at.r, this.rows); this.hero.x = x; this.hero.y = y + 44; this.hero.layer = 20.5 + this.at.c; this.hero.scaleX = this.face; }

  // ───────── Before the clock ─────────
  private planning(n: number): void {
    const { ctx, l, g } = this, touch = ctx.input.device === 'touch', later: string[] = [];
    const b = sk.panel({ x: 356, y: -236, width: 210, height: 58, style: 'main', layer: LAYER.note + 3 }), t = write(ctx, 356, -235, say(T.start, l), 25, C.ink, LAYER.note + 4, { room: 186 }); b.onTap(() => this.begin()); this.plan = [b, t];
    if (g.free) later.push(say(T.place, l)); if (g.must.length) later.push(say(T.corner, l)); if (n === 6 && !this.seen('noband')) later.push(say(T.noband, l), say(T.eye, l)); if (!this.seen('look')) later.push(say(T.look, l)); if (this.plants.length > 4 && touch && !this.seen('order')) later.push(say(T.order, l));
    this.notes.y = -238; this.notes.x = -110; this.notes.width = 640; later.forEach((x, i) => this.tell(x, i ? 4.5 : 4.5, i > 0)); this.numbers();
    const ghost = n >= 0 ? this.s.ghost[n] : undefined; if (ghost) this.plants.forEach((p, i) => { const v = ghost[i]; if (v === undefined || v === 0) return; const [x, y] = place(p.c, p.r, this.rows), str = v === 999 ? say(T.dry, l) : v > 0 ? say(T.early, l, Math.ceil(v)) : say(T.late, l, Math.ceil(-v)); const a = write(ctx, x, y + 88, str, 19, C.coral, 57, { room: 92, outline: { color: C.ink, width: 5 } }); p.old = [a]; });
  }
  /** In the look-round the words leave room for the button. */
  private tell(text: string, seconds: number, later = false): void { this.notes.say(text, seconds, later); }
  private numbers(): void {
    this.plants.forEach((p, i) => { p.no?.kill(); p.no = null; const k = this.order.indexOf(i); if (k < 0 || this.phase !== 'plan') return; const [x, y] = place(p.c, p.r, this.rows); p.no = write(this.ctx, x - 32, y + 24, String(k + 1), 26, C.lamp, 58, { font: 'num', outline: { color: C.ink, width: 6 } }); });
  }
  private choose(i: number, mark: boolean): void {
    this.sel = i; const p = this.plants[i], q = KINDS[p.k], { ctx, l } = this, [x, y] = place(p.c, p.r, this.rows); this.ring.visible = true; this.ring.x = x; this.ring.y = y; ctx.audio.play('tap', { volume: 0.5 });
    if (mark) { const k = this.order.indexOf(i); if (k >= 0) this.order.splice(k, 1); else this.order.push(i); if (this.mode.kind === 'night') { this.s.ordered[this.mode.n] = this.order; store(ctx, this.s); } this.numbers(); }
    for (const a of this.card) a.kill(); this.notes.clear(); const px = -110; this.card = [sk.panel({ x: px, y: -228, width: 700, height: 72, style: 'strip', layer: LAYER.note + 1 }), ctx.world.spawn({ x: px - 308, y: -222, image: 'open-' + q.id, size: { width: 60, height: 70 }, layer: LAYER.note + 2 }), write(ctx, px - 262, -212, say(FLOWER[p.k], l), 25, C.lamp, LAYER.note + 2, { align: 'left', room: 220 }), write(ctx, px - 262, -243, say(HABIT[p.k], l), 20, C.soft, LAYER.note + 2, { align: 'left', room: 350 })];
    const z = px + 220, w = 200, a = (w * q.wait) / (q.wait + q.open); this.card.push(ctx.world.spawn({ x: z - w / 2 + a / 2, y: -240, shape: { kind: 'rect', width: a, height: 5, color: C.soft }, layer: LAYER.note + 2 }), ctx.world.spawn({ x: z - w / 2 + a + (w - a) / 2, y: -240, shape: { kind: 'rect', width: w - a, height: 15, color: LOOK[p.k].c, radius: 4 }, layer: LAYER.note + 2 }), write(ctx, z - w / 2 + a / 2, -214, String(q.wait), 24, C.pale, LAYER.note + 2, { font: 'num' }), write(ctx, z - w / 2 + a + (w - a) / 2, -214, String(q.open), 24, C.lamp, LAYER.note + 2, { font: 'num' }));
  }
  private begin(): void {
    if (this.phase !== 'plan') return; this.ctx.audio.play('start', { volume: 0.6 }); this.phase = 'run'; for (const a of [...this.plan, ...this.card]) a.kill(); this.plan = []; this.card = []; this.notes.clear(); this.notes.x = 0; this.notes.width = NOTE.width; this.ring.visible = false; this.sel = -1; this.carry = -1; this.numbers(); for (const p of this.plants) { for (const a of p.old) a.kill(); p.old = []; } this.peek = 0; this.tags(); this.path = [];
  }

  // ───────── The band of a flower: thin while it waits, bright while it is open, a lamp for eight o'clock ─────────
  private tags(): void {
    const show = this.bands || this.phase === 'plan' || this.peek > 0;
    for (const p of this.plants) {
      for (const a of p.tag) a.kill(); p.tag = []; p.lamp = null; p.hot = false; if (p.end !== null || this.phase === 'over' || this.phase === 'eight') continue; const { ctx } = this, q = KINDS[p.k], [x, y0] = place(p.c, p.r, this.rows), y = y0 - 19;
      if (show) { const w = 76, a = (w * q.wait) / (q.wait + q.open); p.tag = [sk.panel({ x, y, width: 88, height: 22, style: 'dark', layer: 52 + p.c * 0.1 }), ctx.world.spawn({ x: x - w / 2 + a / 2, y, shape: { kind: 'rect', width: a, height: 4, color: C.soft }, layer: 53 + p.c * 0.1 }), ctx.world.spawn({ x: x - w / 2 + a + (w - a) / 2, y, shape: { kind: 'rect', width: w - a, height: 13, color: LOOK[p.k].c, radius: 4 }, layer: 53 + p.c * 0.1 })]; p.lamp = ctx.world.spawn({ x, y, image: 'lamp', size: { width: 30, height: 30 }, layer: 54 + p.c * 0.1 }); p.tag.push(p.lamp); }
      else p.tag = [sk.panel({ x, y, width: 80, height: 26, style: 'dark', layer: 52 + p.c * 0.1 }), write(ctx, x - 19, y, String(q.wait), 20, C.pale, 53 + p.c * 0.1, { font: 'num' }), write(ctx, x + 19, y, String(q.open), 20, C.lamp, 53 + p.c * 0.1, { font: 'num' })];
    }
    this.lamps();
  }
  private lamps(): void {
    for (const p of this.plants) { if (!p.lamp) continue; const q = KINDS[p.k], all = q.wait + q.open, now = this.left - (this.phase === 'run' ? 0 : 0), [x] = place(p.c, p.r, this.rows), hot = this.phase === 'run' && now <= all && now >= q.wait; p.lamp.x = x - 38 + 76 * Math.max(0, Math.min(1, now / all)); p.lamp.alpha = now > all ? 0.5 : 1; if (hot !== p.hot) { p.hot = hot; p.lamp.scaleX = p.lamp.scaleY = hot ? 1.25 : 1; p.tag[2].scaleY = hot ? 1.3 : 1; } }
  }
  private look(): void { if (this.bands || this.phase !== 'run' || this.peek > 0) return; this.peek = 2; this.tags(); this.ctx.audio.play('tap', { volume: 0.5 }); }
  private clock(): void { const t = 480 - this.left / 2, h = this.hands; h[0].angle = -(t / 720) * 360; h[1].angle = -((t % 60) / 60) * 360; this.secs.setText(String(Math.ceil(Math.max(0, this.left))) + ' s'); }
  private hud(): void { const fine = this.plants.filter((p) => p.end !== null && off(KINDS[p.k], p.end) === 0).length; this.count.setText(this.mode.kind === 'own' ? `${fine} / ${this.plants.length}` : `${fine} / ${this.g.need}`); this.drops.forEach((a, i) => a.setImage(i < this.can ? 'drop' : 'drop-0')); }

  // ───────── Walking and watering ─────────
  private near(): number { let b = -1, least = 0.86; this.plants.forEach((p, i) => { const d = Math.hypot(p.c - this.at.c, p.r - this.at.r) - (i === this.aim ? 0.35 : 0); if (d < least) { least = d; b = i; } }); return b; }
  private go(to: P): void { this.path = way(this.at, to, this.g.stream); }
  private beside(p: Plant): P { return { c: p.c, r: Math.max(0.3, p.r - (this.at.r > p.r + 0.2 ? -0.44 : 0.44)) }; }
  private tapPlant(i: number): void {
    const p = this.plants[i], here = Math.hypot(p.c - this.at.c, p.r - this.at.r) < 0.8; if (here && !this.path.length) { this.aim = i; this.water(i); return; } if (this.aim === i && this.path.length) { this.arm = true; return; } this.stopPour(); this.aim = i; this.arm = false; this.go(this.beside(p)); this.ctx.audio.play('tap', { volume: 0.3 });
  }
  private stopPour(): void { this.pouring = 0; this.pourAt = -1; this.spray.visible = false; }
  private water(i: number): void {
    const p = this.plants[i], { l } = this; if (this.pourAt >= 0) return; if (p.end !== null) { this.notes.say(say(T.once, l), 2); return; } if (!this.can) { this.notes.say(say(T.empty, l), 2.6); this.ctx.audio.play('no', { volume: 0.4 }); return; }
    if (this.lesson && this.lesson < 3 && off(KINDS[p.k], this.left - pour(this.own)) !== 0) { this.notes.say(say(T.wait, l), 2.6); return; }
    this.pourAt = i; this.pouring = pour(this.own); this.face = place(p.c, p.r, this.rows)[0] >= this.hero.x ? 1 : -1; this.ctx.audio.play('pour', { volume: 0.5, rate: this.can === 1 ? 1.25 : 1 });
  }
  private watered(i: number): void {
    const p = this.plants[i], { ctx, l } = this, v = off(KINDS[p.k], this.left); this.stopPour(); this.can--; p.end = this.left; p.state = 'grow'; p.bed.setImage('bed-wet'); for (const a of p.tag) a.kill(); p.tag = []; p.lamp = null; const [x, y] = place(p.c, p.r, this.rows), str = v === 0 ? say(T.just, l) : v > 0 ? say(T.early, l, Math.ceil(v)) : say(T.late, l, Math.ceil(-v));
    const m = ctx.world.spawn({ x, y: y - 18, image: v === 0 ? 'tick' : 'cross', size: { width: 30, height: 30 }, layer: 53 }); p.tag = [m]; const t = write(ctx, x, y + 92, str, 25, v === 0 ? C.lamp : C.coral, 59, { outline: { color: C.ink, width: 7 } }); void t.tween({ y: y + 112 }, 1.6); void t.tween({ alpha: 0 }, 2.2, 'in').then(() => t.kill()); ctx.audio.play(v === 0 ? 'yes' : 'no', { volume: 0.5 });
    if (this.lesson && this.lesson < 4) { this.lesson = 4; this.finger?.kill(); this.finger = null; this.notes.say(say(T.first3, l), 5); } if (!this.can && this.plants.some((q) => q.end === null)) this.notes.say(say(T.empty, l), 3); this.hud();
  }

  // ───────── Every frame ─────────
  update(dt: number, active: boolean): void {
    this.notes.update(active ? dt : 0); if (!active) return; const { input } = this.ctx; if (input.pressed('pause') && this.phase !== 'over' && this.phase !== 'eight') { this.on.pause(); return; }
    if (this.phase === 'plan') this.planFrame(); else if (this.phase === 'run') this.runFrame(dt);
  }
  private hitPlant(x: number, y: number): number { let b = -1, least = 58; this.plants.forEach((p, i) => { const [px, py] = place(p.c, p.r, this.rows), d = Math.hypot(px - x, (py + 26 - y) * 0.85); if (d < least) { least = d; b = i; } }); return b; }
  private cell(x: number, y: number): P { const [x0, y0] = place(0, 0, this.rows), [x1] = place(0, 1, this.rows); return { c: (y0 - y) / STEPC, r: (x - x0) / (x1 - x0) }; }
  private moveTo(i: number, c: number, r: number): boolean { const p = this.plants[i]; c = Math.max(0, Math.min(5, Math.round(c))); r = Math.max(1, Math.min(this.rows, Math.round(r))); if (this.plants.some((q, j) => j !== i && q.c === c && q.r === r)) return false; if (p.c === c && p.r === r) return true; p.c = c; p.r = r; this.put(p); this.tags(); this.numbers(); this.ring.x = p.bed.x; this.ring.y = p.bed.y; this.ctx.audio.play('tap', { volume: 0.4 }); return true; }
  private planFrame(): void {
    const { input } = this.ctx, f = input.pointer, over = Math.abs(f.x - 356) < 110 && Math.abs(f.y + 236) < 34;
    if (f.pressed && !over && f.y < 205) { const i = this.hitPlant(f.x, f.y); this.down = { x: f.x, y: f.y }; this.drag = i >= 0 ? { i, moved: false } : null; }
    if (f.down && this.drag && this.down && this.plants[this.drag.i].loose && Math.hypot(f.x - this.down.x, f.y - this.down.y) > 22) { this.drag.moved = true; const q = this.cell(f.x, f.y - 8); if (this.sel !== this.drag.i) this.choose(this.drag.i, false); this.moveTo(this.drag.i, q.c, q.r); }
    if (!f.down && this.down) { if (this.drag && !this.drag.moved) { this.choose(this.drag.i, true); this.carry = this.plants[this.drag.i].loose ? this.drag.i : -1; } else if (!this.drag && this.carry >= 0) { const q = this.cell(this.down.x, this.down.y); if (q.r > 0.4) this.moveTo(this.carry, q.c, q.r); } this.down = null; this.drag = null; }
    const v = input.stick('move'); if (Math.hypot(v.x, v.y) < 0.4) this.held = false; else if (!this.held) { this.held = true; const x = Math.abs(v.x) > Math.abs(v.y) ? Math.sign(v.x) : 0, y = x ? 0 : Math.sign(v.y); if (this.carry >= 0 && this.sel === this.carry) { const p = this.plants[this.carry]; this.moveTo(this.carry, p.c - y, p.r + x); } else if (this.sel < 0) this.choose(0, false); else { const c = this.plants[this.sel]; let b = -1, least = 1e9; this.plants.forEach((p, i) => { const along = (p.r - c.r) * x - (p.c - c.c) * y, side = Math.abs((p.r - c.r) * y) + Math.abs((p.c - c.c) * x); if (along > 0.1 && along + side * 2 < least) { least = along + side * 2; b = i; } }); if (b >= 0) this.choose(b, false); } }
    if (input.pressed('eye') && this.sel >= 0) { if (this.plants[this.sel].loose) this.carry = this.carry === this.sel ? -1 : this.sel; else this.choose(this.sel, true); } if (input.pressed('ok') && this.ctx.time.now > 0.4) this.begin();
  }
  private runFrame(dt: number): void {
    const { ctx, l, g } = this, { input } = ctx, f = input.pointer, v = input.stick('move'), len = Math.hypot(v.x, v.y);
    if (f.pressed && f.y < 205 && !(f.y > 200 && f.x < -400)) { const i = this.hitPlant(f.x, f.y); if (i >= 0) this.tapPlant(i); else { const q = this.cell(f.x, f.y), well = Math.hypot(f.x - this.wx, f.y - this.wy) < 62; this.stopPour(); this.aim = -1; this.arm = false; this.go(well ? { c: 2.5, r: 0.2 } : { c: Math.max(-0.4, Math.min(5.4, q.c)), r: Math.max(0.1, Math.min(this.rows + 0.4, q.r)) }); } }
    if (input.pressed('eye')) this.look(); let moved = false; const pace = speed(this.own) * dt;
    if (len > 0.3) { this.path = []; this.aim = -1; this.stopPour(); const nx = Math.max(0.1, Math.min(this.rows + 0.45, this.at.r + (v.x / Math.max(1, len)) * pace)), ny = Math.max(-0.4, Math.min(5.4, this.at.c - (v.y / Math.max(1, len)) * pace)); const cross = g.stream && nx > 0.42 && (this.at.c < 2.5) !== (ny < 2.5) && Math.abs(nx - 2.5) > 0.36; this.face = v.x < -0.2 ? -1 : v.x > 0.2 ? 1 : this.face; this.at = { r: nx, c: cross ? this.at.c : ny }; moved = true; }
    else if (this.path.length && this.pourAt < 0) { let go = pace; while (go > 0 && this.path.length) { const q = this.path[0], d = Math.hypot(q.c - this.at.c, q.r - this.at.r); if (d <= go) { this.at = { ...q }; this.path.shift(); go -= d; } else { this.at = { c: this.at.c + ((q.c - this.at.c) / d) * go, r: this.at.r + ((q.r - this.at.r) / d) * go }; if (Math.abs(q.r - this.at.r) > 0.05) this.face = q.r > this.at.r ? 1 : -1; go = 0; } } moved = true; if (!this.path.length && this.arm && this.aim >= 0) { this.arm = false; this.water(this.aim); } }
    this.step += dt * (moved ? 8 : 0); if (moved) { this.stepT -= dt; if (this.stepT <= 0) { this.stepT = 0.34; ctx.audio.play('step', { volume: 0.16 }); } } const near = this.near(); this.ring.visible = near >= 0 && this.plants[near].end === null; if (near >= 0) { this.ring.x = this.plants[near].bed.x; this.ring.y = this.plants[near].bed.y; } if (input.pressed('ok') && near >= 0) { this.aim = near; this.path = []; this.water(near); }
    this.hero.setImage(this.pourAt >= 0 ? 'hero-w' : moved ? (Math.floor(this.step) % 2 ? 'hero-1' : 'hero-2') : 'hero-0'); this.stand();
    if (this.can < volume(this.own) && Math.hypot(this.at.c - 2.5, this.at.r) < 0.8 && !(this.path.length && this.path[this.path.length - 1].r > 0.9)) { this.filling += dt; if (this.filling >= FILL) { this.filling = 0; this.can = volume(this.own); this.hud(); ctx.audio.play('fill', { volume: 0.5 }); this.notes.say(say(T.full, l), 1.4); } } else this.filling = 0;
    if (this.pourAt >= 0) { const p = this.plants[this.pourAt]; this.spray.visible = true; this.spray.x = p.a.x; this.spray.y = p.a.y - 4 + Math.sin(this.pouring * 9) * 4; this.pouring -= dt; }
    if (!this.hold) { this.left -= dt; } if (this.pourAt >= 0 && this.pouring <= 0) this.watered(this.pourAt);
    if (this.lesson) this.teach(near); if (this.peek > 0) { this.peek -= dt; if (this.peek <= 0) { this.peek = 0; this.tags(); } } this.lamps(); this.clock(); this.grow(); const done = 1 - this.left / g.long; this.dusk.alpha = Math.max(0, 0.07 - done * 0.14); this.dark.alpha = done * 0.4;
    if (this.watch) { const p = near >= 0 ? this.plants[near] : null; this.watch.visible = !!p && p.end === null; if (p && p.end === null) { const q = KINDS[p.k], best = this.left - q.wait - q.open * 0.5 - pour(this.own); this.watch.setText(Math.abs(best) < 1 ? '●' : best > 0 ? String(Math.ceil(best)) : '−' + Math.ceil(-best)); this.watch.x = this.hero.x; this.watch.y = this.hero.y + 70; } }
    const n = Math.ceil(this.left); if (n <= 10 && n < this.tick && n > 0) ctx.audio.play('tick', { volume: 0.35 }); this.tick = n; if (this.left <= 0.5 && this.left + dt > 0.5) ctx.audio.music(null, { fade: 0.4 }); if (this.left <= 0) this.eight();
  }
  private grow(): void { for (const p of this.plants) { if (p.end === null) continue; const q = KINDS[p.k], age = p.end - this.left; if (p.state === 'grow') { const t = Math.min(1, age / q.wait); p.a.scaleX = 1 + t * 0.22; p.a.scaleY = 1 + t * 0.24; if (age >= q.wait) this.bloom(p); } if (p.state === 'open' && age >= q.wait + q.open) { p.state = 'gone'; p.a.setImage('gone-' + q.id); void p.glow.tween({ alpha: 0 }, 0.6); this.ctx.audio.play('shut', { volume: 0.25 }); } } }
  private bloom(p: Plant): void { const q = KINDS[p.k]; p.state = 'open'; p.a.setImage('open-' + q.id); p.a.scaleX = p.a.scaleY = 0.5; void p.a.tween({ scaleX: 1, scaleY: 1 }, 0.5, 'back'); void p.glow.tween({ alpha: 1 }, 0.7); this.ctx.audio.play('bloom', { volume: 0.5, rate: Math.max(0.5, 1.5 - q.wait / 95) }); }
  /** The first evening: walk there, wait a moment, water. */
  private teach(near: number): void {
    const { ctx, l } = this, touch = ctx.input.device === 'touch', p = this.plants[0], t = ctx.time.now; if (this.finger) { const q = this.lesson === 1 ? p : this.plants[Math.max(0, near)], k = Math.max(0, Math.sin(t * 3)); this.finger.x = q.a.x + 26; this.finger.y = q.a.y - 30 - k * 10; }
    if (this.lesson === 1 && near >= 0 && !this.path.length) { this.lesson = 2; this.hold = false; this.notes.say(say(T.band, l), 999); if (this.finger) this.finger.visible = false; }
    if (this.lesson === 2 && near >= 0) { const hot = off(KINDS[this.plants[near].k], this.left - pour(this.own)) === 0; if (hot && this.finger && !this.finger.visible) { this.finger.visible = true; this.notes.say(say(T.now, l) + ' ' + say(touch ? T.first2 : T.first2k, l), 999); } }
  }

  // ───────── Eight o'clock ─────────
  private eight(): void {
    const { ctx, l, g } = this; this.left = 0; this.phase = 'eight'; this.stopPour(); this.notes.clear(); this.ring.visible = false; if (this.watch) this.watch.visible = false; this.finger?.kill(); this.hero.setImage('hero-0'); this.clock(); for (const p of this.plants) { for (const a of p.tag) a.kill(); p.tag = []; }
    const fates: Fate[] = this.plants.map((p) => ({ k: p.k, off: p.end === null ? null : off(KINDS[p.k], p.end), end: p.end ?? 0 })), good = this.plants.filter((_, i) => fates[i].off === 0), open = good.length, corner = g.must.every((i) => fates[i].off === 0), ok = open >= g.need && corner;
    ctx.time.after(0.5, () => { this.gate.setImage('gate-1'); ctx.audio.play('gate', { volume: 0.7 }); void this.dark.tween({ alpha: 0.5 }, 0.8); const a = ctx.world.spawn({ x: this.gate.x, y: this.gate.y - 20, image: 'guest-' + g.guest, size: { width: 104, height: 108 }, layer: 23 }); a.alpha = 0; void a.tween({ alpha: 1 }, 0.5); void a.tween({ x: this.gate.x - 46 }, 1.4, 'out');
      good.forEach((p, i) => ctx.time.after(0.5 + i * 0.13, () => { p.a.scaleX = p.a.scaleY = 1.3; void p.a.tween({ scaleX: 1.1, scaleY: 1.1 }, 0.5, 'out'); void p.glow.tween({ alpha: 1, scaleX: 1.5, scaleY: 1.5 }, 0.5); ctx.audio.play('bloom', { volume: 0.4, rate: 0.8 + i * 0.05 }); this.count.setText(`${i + 1} / ${this.mode.kind === 'own' ? this.plants.length : g.need}`); }));
      ctx.time.after(0.9 + open * 0.13, () => this.notes.say(say(T.eight, l), 6)); ctx.time.after(3.2 + open * 0.13, () => { this.phase = 'over'; this.notes.clear(); this.on.end({ open, ok, all: open === this.plants.length, corner, fates }); }); });
    if (this.mode.kind === 'night') { const e: Record<number, number> = {}; fates.forEach((q, i) => { e[i] = q.off === null ? 999 : q.off; }); this.s.ghost[this.mode.n] = e; store(ctx, this.s); }
  }
}
