// What the yard looks like. Every shadow is painted from the same rule that decides whether a cat lies cool (yard.ts).
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { CATH, PAL, POSES, SLEEVES, STEP, prepare } from './art';
import { hear } from './sounds';
import { HALF, SLEEPER, THINGS, WALKER, shadow, sunAt, walkerAt, type Kind, type Spot, type Thing, type Yard } from './yard';

export const LINE = -190, BAND = 74;
const px = (x: number): number => x * STEP, COLS = 572, ROWS = 37, AIRC = 325, AIRR = 88, AIRH = 352;
interface Shown { thing: Thing; actor: Actor; drop: number }
interface Sleeper { base: Actor; cool: Actor[]; look: string; pose: number | 'up' | 'arch'; heat: Actor; shine: number[]; say: Actor | null; x: number }
export class View {
  private ctx: Ctx;
  yard: Yard;
  readonly fx: Fx;
  private things = new Map<number, Shown>();
  readonly cats: Sleeper[];
  private arms = new Map<number, { actor: Actor; go: boolean }>();
  private floor: Pixels;
  private hint: Pixels;
  private air: Pixels;
  private sun: Actor;
  private skies: Actor[];
  private warm: Actor;
  private cloud: Actor;
  private walkers: Actor[] = [];
  private ghost: Actor | null = null;
  private ghostKind = '';
  private cross: Actor;
  private arrow: Actor | null = null;
  private tick = 0;
  private hintKey = '';
  constructor(ctx: Ctx, yard: Yard, look: number, start: number[] = []) {
    this.ctx = ctx; this.yard = yard; this.fx = fx(ctx, { layer: 8 }); const s = yard.special;
    prepare(ctx, ['sky-morning', 'sky-noon', 'sky-evening', `yard${look}`, 'sun', 'cloud', 'no', 'turn', ...(Object.keys(THINGS) as Kind[]).flatMap((k) => [k, `${k}-down`]), ...SLEEVES.map((_, i) => `arm${i}`)]);
    this.skies = ['sky-morning', 'sky-noon', 'sky-evening'].map((n, i) => ctx.world.spawn({ x: 0, y: 150, image: n, layer: -30 + i }));
    this.sun = ctx.world.spawn({ x: 0, y: 0, image: 'sun', layer: -26 }); this.cloud = ctx.world.spawn({ x: 900, y: 0, image: 'cloud', layer: -25 }); this.cloud.visible = !!s.cloud;
    ctx.world.spawn({ x: 0, y: 0, image: `yard${look}`, layer: -20 }); this.warm = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 1400, height: 800, color: '#ff8a3c' }, layer: -19 }); this.warm.alpha = 0;
    this.air = pixels(ctx, { x: 0, y: LINE + AIRH / 2, width: px(HALF * 2), height: AIRH, cols: AIRC, rows: AIRR, layer: -18, smooth: true }); this.floor = pixels(ctx, { x: 0, y: LINE - 8, width: px(HALF * 2), height: BAND, cols: COLS, rows: ROWS, layer: -17, smooth: true }); this.hint = pixels(ctx, { x: 0, y: LINE - 8, width: px(HALF * 2), height: BAND, cols: 260, rows: 14, layer: -16, smooth: true });
    for (const f of s.fixed ?? []) { prepare(ctx, [f.kind]); if (f.kind === 'sheet') ctx.world.spawn({ x: px(f.x), y: LINE + px(f.y + f.h) - (px(f.h) + 24) / 2 + 16, image: 'sheet', layer: -10 }); else ctx.world.spawn({ x: px(f.x), y: LINE + px(3) / 2, image: 'parasol', layer: -10 }); }
    if (s.walkers) { prepare(ctx, ['walker0', 'walker1']); this.walkers = s.walkers.map(() => { const a = ctx.world.spawn({ x: 0, y: LINE - 30 + px(WALKER.h) / 2, image: 'walker0', layer: 7 }); a.visible = false; return a; }); }
    this.cross = ctx.world.spawn({ x: 0, y: 0, image: 'no', layer: 9 }); this.cross.visible = false;
    this.cats = yard.cats.map((c, i) => { const base = ctx.world.spawn({ x: px(c.x), y: 0, image: 'sun', layer: 4 }), cool = [0, 1, 2].map((q) => ctx.world.spawn({ x: px(c.x), y: 0, image: 'sun', layer: 4.1 + q * 0.01 })), heat = ctx.world.spawn({ x: px(c.x), y: 0, image: 'sun', size: { width: 54, height: 54 }, layer: 6 }); heat.scaleX = heat.scaleY = 0; const s: Sleeper = { base, cool, look: '', pose: 0, heat, shine: [1, 1, 1], say: null, x: c.x }; this.dress(s, c.name, start[i] ?? 0); return s; });
  }
  private dress(s: Sleeper, name: string, pose: number | 'up' | 'arch'): void {
    const look = `${name}-${pose}`; if (s.look === look) return; s.look = look; s.pose = pose; const names = [look, ...(pose === 'arch' ? [] : [0, 1, 2].map((q) => `${look}-cool${q}`))]; prepare(this.ctx, names); const y = LINE - 12 + CATH / 2;
    s.base.setImage(look); s.base.y = y; s.cool.forEach((a, q) => { a.visible = pose !== 'arch'; if (a.visible) a.setImage(names[q + 1]); a.y = y; });
  }
  /** Cat i lies down in another way. */
  pose(i: number, pose: number): void { this.dress(this.cats[i], this.yard.cats[i].name, pose % POSES); }
  evening(): void { this.cats.forEach((s, i) => this.dress(s, this.yard.cats[i].name, 'arch')); }
  say(i: number, text: string): void { const s = this.cats[i], x = px(this.yard.cats[i].x) + 40, y = LINE + 136, a = this.ctx.world.spawn({ x, y, text: { text, size: 26, font: 'text', color: PAL.ink }, layer: 12 }), b = this.ctx.world.spawn({ x, y, shape: { kind: 'rect', width: a.width + 34, height: 46, color: PAL.cream, radius: 20 }, layer: 11.9 }); (s.say?.state.under as Actor | undefined)?.kill(); s.say?.kill(); s.say = a; a.state.under = b; for (const q of [a, b]) { q.alpha = 0; void q.tween({ alpha: 1, y: y + 8 }, 0.3, 'out'); } this.ctx.time.after(2.4, () => { if (b.alive) void b.tween({ alpha: 0 }, 0.4).then(() => b.kill()); }); this.ctx.time.after(2.4, () => { if (!a.alive) return; void a.tween({ alpha: 0 }, 0.4).then(() => { a.kill(); if (s.say === a) s.say = null; }); }); }
  /** The owner stretches out an arm for thing `id`; at `go` it leaves with it. */
  reach(id: number): void { const o = this.things.get(id); if (!o || this.arms.has(id)) return; const a = this.ctx.world.spawn({ x: o.actor.x, y: 640, image: `arm${id % SLEEVES.length}`, layer: 6.5 }); this.arms.set(id, { actor: a, go: false }); }
  private leave(id: number, o: Shown): void {
    this.things.delete(id); o.actor.layer = 6.4; void o.actor.tween({ y: o.actor.y + 620 }, 0.75, 'in').then(() => o.actor.kill()); const arm = this.arms.get(id); if (arm) { arm.go = true; void arm.actor.tween({ y: arm.actor.y + 620 }, 0.75, 'in').then(() => { arm.actor.kill(); this.arms.delete(id); }); }
  }
  /** Shows a thing that is only being thought of, or nothing. */
  think(kind: Kind | null, spot: Spot | null): void {
    if (!kind || !spot) { if (this.ghost) this.ghost.visible = false; this.cross.visible = false; if (this.hintKey) { this.hintKey = ''; this.hint.data.fill(0); this.hint.paint(); } return; }
    const image = spot.slip ? `${kind}-down` : kind; if (!this.ghost) this.ghost = this.ctx.world.spawn({ x: 0, y: 0, image, layer: 8 }); if (this.ghostKind !== image) { this.ghost.setImage(image); this.ghostKind = image; }
    this.ghost.visible = true; this.ghost.alpha = spot.ok ? 0.82 : 0.4; this.ghost.x = px(spot.x); this.ghost.y = LINE + px(spot.y + spot.h / 2); this.cross.visible = !spot.ok; this.cross.x = this.ghost.x; this.cross.y = this.ghost.y + 6;
    const y = this.yard, key = `${kind}${spot.x.toFixed(2)}${spot.y.toFixed(2)}${spot.ok}${Math.floor(y.t * 2)}`; if (key === this.hintKey) return; this.hintKey = key;
    // How long each piece of ground will lie in its shadow.
    const { data, cols, rows } = this.hint, end = Math.min(y.len, y.t + y.kit.borrow), sum = new Float32Array(cols), n = 40; data.fill(0);
    if (spot.ok) { for (let k = 0; k < n; k++) { const [l, r] = shadow(spot, sunAt(y.t + ((k + 0.5) / n) * (end - y.t), y.len)); for (let c = Math.max(0, Math.floor(((l + HALF) / 13) * cols)); c < Math.min(cols, ((r + HALF) / 13) * cols); c++) sum[c]++; }
      for (let c = 0; c < cols; c++) if (sum[c]) for (let j = 1; j < rows - 1; j++) { const i = (j * cols + c) * 4; data[i] = 90; data[i + 1] = 150; data[i + 2] = 255; data[i + 3] = 50 + Math.min(1, (sum[c] / n) * 2.2) * 150; } }
    this.hint.paint();
  }
  private shades(): [number, number][] {
    const y = this.yard, deg = sunAt(y.t, y.len), out = [...y.things, ...(y.special.fixed ?? [])].map((o) => shadow(o, deg)); for (const at of y.special.walkers ?? []) { const x = walkerAt(at, y.t, y.len); if (x !== null) out.push(shadow({ x, y: 0, w: WALKER.w, h: WALKER.h }, deg)); }
    return out;
  }
  private paintFloor(): void {
    const { data } = this.floor, y = this.yard, all = this.shades(), cloudy = !!y.special.cloud?.some(([a, b]) => y.t >= a && y.t < b), scale = COLS / 13; data.fill(0);
    if (cloudy) all.push([-99, 99]);
    for (let j = 0; j < ROWS; j++) {
      const v = (j + 0.5) / ROWS, inset = (1 - Math.sqrt(Math.max(0, 1 - (v * 2 - 1) ** 2))) * 0.26, lean = (v - 0.45) * 0.3 * (90 - sunAt(y.t, y.len)) / 70, edge = Math.min(1, Math.min(j, ROWS - 1 - j) / 1.2 + 0.2);
      for (const [l, r] of all) { const a = (l + inset + lean + HALF) * scale, b = (r - inset + lean + HALF) * scale; for (let c = Math.max(0, Math.floor(a)); c < Math.min(COLS, Math.ceil(b)); c++) { const cover = Math.min(1, c + 1 - a, b - c) * edge, i = (j * COLS + c) * 4; if (cover * 215 > data[i + 3]) { data[i] = 45; data[i + 1] = 95; data[i + 2] = 201; data[i + 3] = cover * 215; } } }
    }
    this.floor.paint();
  }
  /** The air between a thing and its shadow, a breath darker. */
  private paintAir(): void {
    const { data } = this.air, y = this.yard, k = 1 / Math.tan((sunAt(y.t, y.len) * Math.PI) / 180), s = AIRC / 13; data.fill(0);
    const list = [...y.things, ...(y.special.fixed ?? [])]; for (const at of y.special.walkers ?? []) { const x = walkerAt(at, y.t, y.len); if (x !== null) list.push({ id: 0, kind: 'crate', until: 0, x, y: 0, w: WALKER.w, h: WALKER.h }); }
    for (const o of list) for (let j = 0; j < AIRR; j++) {
      const h = ((AIRR - j - 0.5) / AIRR) * (AIRH / STEP); if (h >= o.y + o.h) continue;
      // From height h upwards the ray meets the thing if it passes between its lowest and highest point.
      const low = Math.max(0, o.y - h) * k, top = (o.y + o.h - h) * k, a = (o.x - o.w / 2 + Math.min(low, top) + HALF) * s, b = (o.x + o.w / 2 + Math.max(low, top) + HALF) * s;
      for (let c = Math.max(0, Math.floor(a)); c < Math.min(AIRC, Math.ceil(b)); c++) { const i = (j * AIRC + c) * 4, v = Math.min(1, c + 1 - a, b - c) * 40; if (v > data[i + 3]) { data[i] = 45; data[i + 1] = 95; data[i + 2] = 201; data[i + 3] = v; } }
    }
    this.air.paint();
  }
  update(dt: number): void {
    const { yard: y, ctx } = this, u = y.t / y.len, near = Math.min(1, dt * 9), fall = (c: number, w: number): number => Math.max(0, Math.min(1, 1 - Math.abs(u - c) / w)); this.tick += dt;
    this.skies[1].alpha = Math.min(1, fall(0.5, 0.42) * 1.6); this.skies[2].alpha = Math.max(0, Math.min(1, (u - 0.72) / 0.24)); this.warm.alpha = Math.max(0, (u - 0.72) / 0.28) * 0.3; this.sun.x = -560 + 1120 * u; this.sun.y = 92 + Math.sin(Math.PI * u) * 98;
    const cl = y.special.cloud?.[0]; if (cl) { const mid = (cl[0] + cl[1]) / 2; this.cloud.x = -560 + 1120 * (mid / y.len) + (y.t - mid) * 46; this.cloud.y = 92 + Math.sin((Math.PI * mid) / y.len) * 98 - 10; this.cloud.scaleX = this.cloud.scaleY = 1.25; }
    for (const o of y.things) if (!this.things.has(o.id)) { const a = ctx.world.spawn({ x: px(o.x), y: LINE + px(o.y + o.h / 2) + 26, image: o.fallen ? `${o.kind}-down` : o.kind, layer: 3 }); this.things.set(o.id, { thing: o, actor: a, drop: 0 }); }
    for (const [id, s] of this.things) { const o = y.things.find((q) => q.id === id); if (!o) { this.leave(id, s); continue; } s.actor.x += (px(o.x) - s.actor.x) * near; s.actor.y += (LINE + px(o.y + o.h / 2) - s.actor.y) * Math.min(1, dt * 14); s.actor.layer = 3 + o.y * 0.1; }
    for (const [id, arm] of this.arms) if (!arm.go) { const s = this.things.get(id); if (!s) { void arm.actor.tween({ y: 700 }, 0.6, 'in').then(() => arm.actor.kill()); this.arms.delete(id); continue; } arm.actor.x = s.actor.x + 4; arm.actor.y += (s.actor.y + s.actor.height / 2 + 196 - arm.actor.y) * Math.min(1, dt * 4); }
    this.walkers.forEach((a, i) => { const x = walkerAt((y.special.walkers ?? [])[i], y.t, y.len); a.visible = x !== null && y.t < y.len; if (x !== null) { a.x = px(x); a.setImage(`walker${Math.floor(x / 0.45) & 1}`); } });
    y.cats.forEach((c, i) => {
      const s = this.cats[i], lim = SLEEPER[c.name]; s.x += (c.x - s.x) * Math.min(1, dt * 3); if (s.pose !== 'arch') { if (c.awake && s.pose !== 'up') this.dress(s, c.name, 'up'); else if (!c.awake && s.pose === 'up') this.dress(s, c.name, Math.floor(y.t) % 2 ? 4 : 0); }
      const breath = c.awake || s.pose === 'arch' ? 1 : 1 + 0.018 * Math.sin(this.tick * 1.7 + i); s.base.x = px(s.x); s.base.scaleY = breath; s.base.y = LINE - 12 + (CATH / 2) * breath; s.cool.forEach((a, q) => { s.shine[q] += ((c.shade[q] ? 1 : 0) - s.shine[q]) * Math.min(1, dt * 7); a.alpha = s.shine[q]; a.x = px(s.x); a.scaleY = breath; a.y = s.base.y; });
      const heat = s.pose === 'arch' || c.awake ? 0 : Math.min(1, c.hot / lim), want = heat ? 0.4 + heat * 0.7 : 0; s.heat.scaleX = s.heat.scaleY = s.heat.scaleX + (want - s.heat.scaleX) * Math.min(1, dt * 8); s.heat.x = px(s.x) - 52; s.heat.y = LINE + 104; s.heat.visible = s.heat.scaleX > 0.05;
    });
    if (this.arrow) { const c = y.special.turn; if (c) this.arrow.x = px(y.cats[c.cat].x) + 70; }
    this.paintFloor(); if ((this.air.actor.state.n = ((this.air.actor.state.n as number) ?? 0) + 1) as number % 2) this.paintAir();
  }
  /** The tail of cat i has moved: an arrow shows where it will roll. */
  twitch(i: number): void { this.arrow?.kill(); const by = this.yard.special.turn?.by ?? 1, a = (this.arrow = this.ctx.world.spawn({ x: px(this.yard.cats[i].x) + 70, y: LINE + 118, image: 'turn', layer: 9 })); a.scaleX = by > 0 ? 1 : -1; a.alpha = 0; void a.tween({ alpha: 1 }, 0.3); hear(this.ctx, 'turn', { volume: 0.7 }); }
  turned(): void { const a = this.arrow; this.arrow = null; if (a) void a.tween({ alpha: 0 }, 0.4).then(() => a.kill()); }
  gust(): void { prepare(this.ctx, ['gust']); for (let k = 0; k < 3; k++) { const a = this.ctx.world.spawn({ x: -900 - k * 260, y: LINE + 60 + k * 74, image: 'gust', layer: 10 }); a.alpha = 0.85; void a.tween({ x: 900 }, 1.9 + k * 0.25).then(() => a.kill()); } }
}
