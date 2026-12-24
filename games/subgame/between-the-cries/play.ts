// Selling for one day: ninety-six beats, their cries and yours.
import type { Actor, Ctx } from '../../../engine/api/core';
import { HUE, PAL, pic } from './art';
import { BEAT, Basket, CRIES, DAY, REACH, SELLERS, Street, breath, cry, worth, type Gear, type Told } from './rules';
import { even, fill, sk, write } from './ui';
import { CRY, T, WHO, langOf, say, type Lang, type Line } from './words';

const CELL = 36, NOW = 268, ROW = 42, TOP = 26, PAST = 26, AHEAD = 11, LATE = 0.36;
export interface Job { who: number[]; early: number[]; need: number; basket: number[]; look: number; teach: boolean; name: string }
interface Block { a: Actor; from: number; to: number; row: number; live: boolean }
interface Folk { a: Actor; t: number; x: number; y: number; tx: number; ty: number; stay: number; hop: number }

export class Play {
  readonly street: Street; got = 0; /** Time in beats; it starts a little before the first one. */ t = -4; done = false; readonly log: Told[] = [];
  private lang: Lang; private keep: Actor[] = []; private sellers: { a: Actor; open: boolean; pop: number; x: number }[] = []; private me: Actor; private mood = -1; private basket: Basket;
  private blocks: Block[] = []; private ticks: Actor[] = []; private last = -9; private free = 0; private plan: { at: number; slot: number; near: boolean } | null = null; private crying: { from: number; to: number; ok: boolean } | null = null;
  private cards: { all: Actor[]; base: Actor; y: number[]; pop: number; no: number }[] = []; private folk: Folk[] = []; private gone: { a: Actor; t: number; life: number; vy: number }[] = [];
  private count: Actor | null = null; private shown = -1; private hint: Actor[] = []; private hintFor = 0; private hintIs = ''; private swapping = false; private bar: Actor; private sweat: Actor[] = []; private taught = 0; private ghost: Actor; private over = -1; private lull = 0; private calls: Actor[] = []; private pulse = 0; private mark: Actor;

  constructor(readonly ctx: Ctx, readonly job: Job, readonly gear: Gear) {
    this.lang = langOf(ctx); const rnd = (): number => ctx.random.next(); this.street = new Street(job.who, ctx.random.int(0, 23), job.early); this.basket = new Basket(job.basket, 4 + gear.mind, rnd);
    const put = (n: string, x: number, y: number, layer: number, s = 1): Actor => { const a = ctx.world.spawn({ x, y, image: pic(ctx, n), layer }); a.scaleX = a.scaleY = s; this.keep.push(a); return a; }, rect = (x: number, y: number, w: number, h: number, color: string, layer: number, alpha = 1): Actor => { const a = ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width: w, height: h, color } }); a.alpha = alpha; this.keep.push(a); return a; };
    put('street.' + job.look, 0, 0, -20); const n = job.who.length, xs = n === 1 ? [230] : n === 2 ? [60, 400] : [-70, 210, 490]; job.who.forEach((w, i) => { const a = put(`sell.${w}.0`, xs[i], 178, 2, 0.9); this.sellers.push({ a, open: false, pop: 9, x: xs[i] }); }); this.me = put('me.0', -450, 160, 3, 0.95);
    // The ribbon: one row for each of them and one for you. To the right of the thread nobody knows.
    const rows = n + 1, h = rows * ROW, cy = TOP - h / 2; this.keep.push(sk.panel({ x: 0, y: cy, width: 1310, height: h + 22, style: 'ribbon', layer: 10 })); rect((NOW + 660) / 2, cy, 660 - NOW, h, PAL.sun, 11, 0.28); for (let i = 1; i < rows; i++) rect(0, TOP - i * ROW, 1290, 2, '#d8c8a8', 11, 0.9);
    for (let i = 0; i < 38; i++) this.ticks.push(rect(0, cy, 2, h, '#d8c8a8', 11, 0.9)); this.mark = rect(NOW, cy, 6, h + 26, PAL.red, 16); this.ghost = rect(0, TOP - (rows - 0.5) * ROW, 10, ROW - 6, PAL.red, 12, 0); this.bar = rect(-640, 356, 10, 9, PAL.red, 20);
    this.keep.push(sk.panel({ x: -450, y: 324, width: 330, height: 60, style: 'card', layer: 20 })); put('bun', -584, 326, 21, 0.86); this.tally(); for (let i = 0; i < 4 + gear.mind; i++) this.card(i); this.show(0);
    if (job.teach) this.tell(T.h0, 99);
  }
  private get rows(): number { return this.job.who.length + 1; }
  private tally(): void { if (this.shown === this.got) return; this.shown = this.got; this.count?.kill(); this.count = write(this.ctx, -430, 324, `${this.got} / ${this.job.need}`, 38, this.got >= this.job.need ? '#1d8a3a' : PAL.ink, 21, { font: 'title' }); }
  private tell(l: Line | null, time = 1.6): void { const s = l ? say(l, this.lang) : ''; this.hintFor = time; if (s === this.hintIs) return; this.hintIs = s; for (const a of this.hint) a.kill(); this.hint = []; if (!s) return; const w = write(this.ctx, 0, 0, even(s, 30, 620), 30, PAL.ink, 31), y = -this.rows * ROW + 6; w.x = 0; w.y = y; this.hint = [w, sk.panel({ x: 0, y, width: w.width + 60, height: w.height + 26, style: 'hint', layer: 30 })]; }

  // ───────── The lines at hand ─────────

  private spot(i: number): [number, number, number, number] { const n = 4 + this.gear.mind, w = n === 5 ? 214 : 262, all = n * w + (n - 1) * 12; return [-556 + 0 * all + w / 2 - 72 + i * (w + 12), -262, w, 164]; }
  private card(i: number): void {
    const old = this.cards[i]; if (old) for (const a of old.all) a.kill(); const { ctx } = this, [x, y, w, h] = this.spot(i), no = this.basket.hand[i], len = CRIES[no], all: Actor[] = [], base = sk.panel({ x, y, width: w, height: h, style: 'line', layer: 22 }); all.push(base);
    const f = fill(say(CRY[no], this.lang), 28, w - 26, 104), t = write(ctx, x, y + 22, f.text, f.size, PAL.ink, 24, { room: w - 16 }); all.push(t);
    for (let k = 0; k < len; k++) all.push(ctx.world.spawn({ x: x - w / 2 + 24 + k * 23, y: y - 58, layer: 24, shape: { kind: 'rect', width: 19, height: 24, color: PAL.red } })); const c = write(ctx, 0, y - 57, String(worth(len, this.gear, false)), 30, PAL.ink, 24, { font: 'title' }); c.x = x + w / 2 - 14 - (c.width * c.scaleX) / 2; const m = ctx.world.spawn({ x: c.x - (c.width * c.scaleX) / 2 - 16, y: y - 56, image: pic(ctx, 'one'), layer: 24 }); m.scaleX = m.scaleY = 0.72; all.push(c, m);
    if (ctx.input.device !== 'touch') { const k = write(ctx, x - w / 2 + 20, y + h / 2 - 6, ctx.input.device === 'pad' ? ['A', 'X', 'B', 'Y', 'RB'][i] : String(i + 1), 24, PAL.white, 26); all.push(sk.panel({ x: k.x, y: k.y, width: 40, height: 36, style: 'key', layer: 25 }), k); } this.cards[i] = { all, base, y: all.map((a) => a.y), pop: 0, no };
  }
  private slotAt(x: number, y: number): number { for (let i = 0; i < 4 + this.gear.mind; i++) { const [cx, cy, w, h] = this.spot(i); if (Math.abs(x - cx) < w / 2 + 4 && Math.abs(y - cy) < h / 2 + 10) return i; } return -1; }
  get swapSpot(): [number, number, number, number] { return [582, -262, 100, 164]; }
  toggle(): void { if (this.done) return; this.swapping = !this.swapping; this.ctx.audio.play('tap', { volume: 0.6 }); this.tell(this.swapping ? T.swapping : null, 99); }
  get isSwapping(): boolean { return this.swapping; }

  private press(slot: number, ago: number): void {
    const { ctx } = this, x = this.t - ago / BEAT; if (this.done || x < -0.5) return;
    if (this.swapping) { this.swapping = false; this.tell(null); this.basket.use(slot); this.card(slot); this.free = Math.max(this.free, Math.ceil(x) + 2); ctx.audio.play('swap', { volume: 0.7 }); return; }
    if (this.plan) { this.plan = null; }
    if (x < this.free - 0.62) { ctx.audio.play('puff', { volume: 0.5 }); this.tell(T.breath, 0.9); return; }
    const f = Math.floor(x), at = Math.max(this.free, x - f <= LATE ? f : f + 1); this.plan = { at, slot, near: Math.abs(x - at) <= REACH[this.gear.cheek] }; if (at > this.t) { ctx.audio.play('breath', { volume: 0.35 }); } this.voice();
  }
  /** Opens the mouth when the beat has come. */
  private voice(): void {
    const { ctx, plan } = this; if (!plan || this.t < plan.at) return; this.plan = null; const no = this.basket.use(plan.slot), len = CRIES[no], r = cry(this.street, plan.at, len, this.gear, plan.near); this.log.push(r); this.free = r.free; this.crying = { from: plan.at, to: plan.at + len, ok: r.ok }; ctx.audio.play('me' + len, { volume: r.ok ? 1 : 0.55 }); this.card(plan.slot); this.cards[plan.slot].pop = 1;
    this.call(-440, 98, say(CRY[no], this.lang), PAL.sun, len, true); this.block(this.rows - 1, plan.at, plan.at + len, '', r.ok ? PAL.red : '#a49c94');
    if (r.ok) { this.got += r.got; this.come(r.got); if (r.tail) { ctx.audio.play('tail', { volume: 0.8 }); this.burst(say(T.tail, this.lang), '+' + r.got); } else { ctx.audio.play('come', { volume: 0.5 }); this.float('+' + r.got); } } else { ctx.audio.play('drown', { volume: 0.7 }); this.tell(T.drown, 1.6); }
    if (this.job.teach) { this.taught++; if (this.taught === 1 && r.ok) this.tell(T.h2, 5); else if (this.taught === 4) this.tell(T.h3, 5); }
  }
  private float(s: string): void { const a = write(this.ctx, this.me.x + 176, 236, s, 50, PAL.red, 28, { font: 'title' }); this.gone.push({ a, t: 0, life: 1.1, vy: 60 }); }
  private burst(s: string, n: string): void { const { ctx } = this, x = -160, y = 262; for (const [a, d] of [[ctx.world.spawn({ x, y, image: pic(ctx, 'burst'), layer: 27 }), 0], [write(ctx, x, y + 16, even(s, 26, 200), 26, PAL.ink, 28, { room: 236 }), 0], [write(ctx, x, y - 38, n, 40, PAL.red, 28, { font: 'title' }), 0]] as [Actor, number][]) { void d; this.gone.push({ a, t: 0, life: 1.6, vy: 0 }); } }
  /** The words on a strip of paper above a head, for as long as the voice lasts. */
  private call(x: number, y: number, s: string, color: string, len: number, mine = false): void {
    void color; const { ctx } = this, w = write(ctx, x, y, s, mine ? 30 : 32, PAL.ink, 19, { room: 380 }), half = (w.width * w.scaleX) / 2 + 20, cx = Math.max(-634 + half, Math.min((x > 380 ? 560 : 634) - half, x)); w.x = cx; const p = sk.panel({ x: cx, y, width: half * 2, height: 56, style: mine ? 'mine' : 'call', layer: 18 }); for (const a of [w, p]) this.gone.push({ a, t: 0, life: Math.max(0.6, len * BEAT * 0.98), vy: 0 });
  }
  private block(row: number, from: number, to: number, tile: string, color = ''): void { const { ctx } = this; for (let b = from; b < to; b++) { const a = tile ? ctx.world.spawn({ x: 0, y: TOP - (row + 0.5) * ROW, image: pic(ctx, tile), layer: 13 }) : ctx.world.spawn({ x: 0, y: TOP - (row + 0.5) * ROW, layer: 13, shape: { kind: 'rect', width: CELL - 2, height: ROW - 4, color } }); a.visible = false; this.blocks.push({ a, from: b, to: b + 1, row, live: true }); } }
  private come(n: number): void { const { ctx } = this, k = Math.max(1, Math.min(7, Math.round(n / 3))); for (let i = 0; i < k; i++) { while (this.folk.length > 17) this.folk.shift()!.a.kill(); const a = ctx.world.spawn({ x: 700 + i * 40, y: 70, image: pic(ctx, 'p.' + ctx.random.int(0, 7)), layer: 6 }), ty = 64 + ctx.random.range(0, 26); a.scaleX = a.scaleY = 0.86; a.layer = 6 + (90 - ty) / 100; this.folk.push({ a, t: -i * 0.07, x: ctx.random.next() < 0.5 ? 40 : -230, y: ty - 20, tx: ctx.random.range(-590, -290), ty, stay: ctx.random.range(4, 9), hop: ctx.random.range(0, 6) }); } }

  update(dt: number, act: boolean): void {
    const { ctx, street } = this, { input } = ctx;
    if (!this.done) this.t += dt / BEAT;
    if (act && !this.done) {
      (['a', 'x', 'b', 'y', 'five'] as const).forEach((k, i) => { if (i < 4 + this.gear.mind && input.pressed(k)) this.press(i, Math.min(0.1, input.age(k))); }); if (input.pressed('swap')) this.toggle();
      if (input.pointer.pressed) { const s = this.slotAt(input.pointer.x, input.pointer.y); if (s >= 0) this.press(s, Math.min(0.1, input.age())); }
    }
    this.voice(); const now = Math.floor(this.t);
    while (this.last < now && this.last < DAY) { this.last++; const b = this.last; if (b < DAY && !this.done) this.beat(b); }
    if (this.t >= DAY && !this.done) { this.done = true; this.tell(null); }
    this.draw(dt, street.loud(now));
  }
  private beat(b: number): void {
    const { ctx, street } = this; ctx.audio.play(b % 4 === 0 ? 'tock' : 'tick', { volume: b < 0 ? 0.5 : 0.22 }); this.pulse = 1; if (b < 0) return;
    this.job.who.forEach((w, i) => { const n = street.starts(i, b), s = this.sellers[i]; if (n) { ctx.audio.play('cry' + w, { volume: this.job.who.length > 2 ? 0.5 : 0.62 }); const parts = say(WHO[w].cry, this.lang).split(/\s?[/／]\s?/); this.call(s.x, 330, parts.length > 1 ? parts[street.count(i, b) > 5 ? 1 : 0] : parts[0], HUE[w], n); this.block(i, b, b + n, 'tile.' + w); } const o = street.cries(i, b); if (o !== s.open) { s.open = o; s.a.setImage(pic(ctx, `sell.${w}.${o ? 1 : 0}`)); } if (o) s.pop = 0; });
    const loud = street.loud(b), was = b > 0 && street.loud(b - 1); if (this.job.teach && this.taught === 0 && !loud && was) this.tell(T.h1, 3); if (this.job.teach && this.taught === 0 && loud && !was) this.tell(T.h0, 99); this.lull = loud ? 0 : this.lull + 1;
  }
  private show(m: number): void { if (this.mood !== m) { this.mood = m; this.me.setImage(pic(this.ctx, 'me.' + m)); } }
  private draw(dt: number, loud: boolean): void {
    const { ctx } = this, x = (b: number): number => NOW + (b - this.t) * CELL; this.pulse = Math.max(0, this.pulse - dt * 5); this.mark.scaleX = 1 + this.pulse * 0.8; this.bar.scaleX = Math.max(0.01, (Math.max(0, this.t) / DAY) * 128); this.bar.x = -640 + this.bar.scaleX * 5;
    const first = Math.ceil(this.t - PAST); this.ticks.forEach((a, i) => { const b = first + i; a.x = x(b); a.alpha = b % 4 === 0 ? 1 : 0.45; a.visible = b >= 0 && b <= DAY && a.x < 645; });
    this.blocks = this.blocks.filter((v) => { const l = Math.max(0, Math.min(1, this.t - v.from)); if (x(v.to) < -660) { v.a.kill(); return false; } v.a.visible = l > 0.02; v.a.scaleX = Math.max(0.05, l); v.a.x = x(v.from) + (CELL * l) / 2; return true; });
    // Which beats are still needed for breath, and how far the line under the pointer would reach.
    const { input } = ctx; let len = 0, from = Math.max(this.free, this.t); if (input.device === 'keys' && !this.done) { const s = this.slotAt(input.pointer.x, input.pointer.y); if (s >= 0) len = CRIES[this.basket.hand[s]]; } if (this.plan) { len = CRIES[this.basket.hand[this.plan.slot]]; from = this.plan.at; } this.ghost.alpha = len ? 0.35 : 0; if (len) { this.ghost.scaleX = (len * CELL) / 10; this.ghost.x = x(from) + (len * CELL) / 2; }
    const c = this.crying, cry1 = !!c && this.t < c.to, puff = !cry1 && this.t < this.free && this.t > 0; this.show(cry1 ? 1 : puff ? 2 : 0); const wob = cry1 ? Math.abs(Math.sin(this.t * Math.PI)) : 0; this.me.scaleY = 0.95 * (1 + wob * 0.05 + (puff ? 0.02 : 0)); this.me.y = 160 + wob * 7;
    for (const s of this.sellers) { s.pop += dt; const k = s.pop < 0.3 ? Math.sin((s.pop / 0.3) * Math.PI) : 0; s.a.scaleX = 0.9 * (1 + k * 0.04); s.a.scaleY = 0.9 * (1 + k * 0.08 + (s.open ? 0.02 : 0)); s.a.y = 178 + k * 9; }
    // A loud neighbour makes your lines tremble a little; while you breathe in they are pale and fill up again.
    const part = this.free > this.t && !cry1 ? 1 - Math.min(1, (this.free - this.t) / 3) : 1; this.cards.forEach((k, i) => { k.pop = Math.max(0, k.pop - dt * 4); const up = k.pop * 20 + (this.swapping ? Math.sin(this.t * 5 + i) * 4 : 0) + (loud && !this.done ? Math.sin(this.t * 40 + i * 2) * 0.8 : 0); k.all.forEach((a, q) => { a.y = k.y[q] + up; a.alpha = cry1 ? 0.7 : 0.7 + 0.3 * part; }); });
    this.gone = this.gone.filter((g) => { g.t += dt; g.a.y += g.vy * dt; if (g.vy === 0 && g.t < 0.12) g.a.alpha = g.t / 0.12; else g.a.alpha = Math.min(1, (g.life - g.t) * 7); if (g.t < g.life) return true; g.a.kill(); return false; });
    for (const f of this.folk) { f.t += dt; const e = Math.max(0, Math.min(1, f.t / 0.9)), q = e * e * (3 - 2 * e); f.a.x = f.x + (f.tx - f.x) * q; f.a.y = f.y + (f.ty - f.y) * q - 34 + Math.abs(Math.sin(f.t * 9 + f.hop)) * (e < 1 ? 10 : 2.5); f.a.alpha = Math.min(1, Math.max(0, f.t * 5)); if (f.t > f.stay) { f.a.x -= (f.t - f.stay) * 260; f.a.angle = 0; } } this.folk = this.folk.filter((f) => { if (f.a.x > -720) return true; f.a.kill(); return false; });
    this.tally(); this.hintFor -= dt; if (this.hintFor <= 0 && this.hintIs && !this.swapping) this.tell(null);
  }
  /** Beats nobody used, as [from, length]. */
  unused(): [number, number][] { const own = new Set<number>(); for (const r of this.log) for (let b = r.at; b < r.free; b++) own.add(b); const out: [number, number][] = []; let n = 0; for (let b = 0; b <= DAY; b++) { if (b < DAY && !this.street.loud(b) && !own.has(b)) n++; else { if (n > 2) out.push([b - n, n]); n = 0; } } return out; }
  dispose(): void { this.count?.kill(); for (const a of [...this.keep, ...this.hint, ...this.calls, ...this.sweat, ...this.blocks.map((b) => b.a), ...this.folk.map((f) => f.a), ...this.gone.map((g) => g.a), ...this.cards.flatMap((c) => c.all)]) if (a.alive) a.kill(); }
}
export const cycleOf = (w: number): number => SELLERS[w].cycle;
export const lineBreath = breath;
