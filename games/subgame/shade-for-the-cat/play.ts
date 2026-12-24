// In the yard: one of the twelve days, the endless nap, or one of the twenty riddles with exactly five things.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { NAMES, PAL, POSES, STEP, prepare } from './art';
import { Bringer, DAYS, NAP, kitOf } from './days';
import { FIVE } from './five';
import { helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { bits, keep, memory, nextDay, price, won, type Memory } from './store';
import { Panel } from './ui';
import { LINE, View } from './view';
import { TEXT, langOf, pick, type Words } from './words';
import { HALF, THINGS, Yard, type Kind, type Spot } from './yard';

export type Setup = { day: number } | { kind: 'nap' } | { five: number };
const PITCH = 28, BAR = 560, CELLS = 280, CARD = -304;
interface Card { kind: Kind | null; plate: Actor; pic: Actor | null; x: number }
/** Whether some neighbour can be thanked now. */
const GIFTS_OPEN = (m: Memory): boolean => (['borrow', 'quick', 'rope'] as const).some((g) => (price(m, g) ?? 1e9) <= m.fish);
/** Where the sun got through at the last try of a day, cat by cat. */
const burnt: Record<number, number[][]> = {};
export class Play {
  private ctx: Ctx;
  private w: Words;
  private mem: Memory;
  yard!: Yard;
  private view!: View;
  private hud: Panel;
  private over: Panel | null = null;
  private strip: Panel | null = null;
  private stripUntil = 0;
  private cards: Card[] = [];
  hand: (Kind | null)[] = [];
  private queue: Kind[] = [];
  private nextPic: Actor | null = null;
  private bringer: Bringer | null = null;
  private come = 0;
  private every = 6;
  private at = 0;
  private drag = false;
  private keysX: number | null = null;
  private fast = 1;
  private begun = false;
  private ended = false;
  private bar!: Pixels;
  private mark!: Actor;
  private barKey = '';
  private barWait = 0;
  private score: Actor | null = null;
  private fill: Actor | null = null;
  private heats: number[][];
  private runs: number[];
  private hinted = new Set<string>();
  private grandpa = 0;
  private suns = 0;
  private wakes = 0;
  private track: { kind: Kind; x: number }[] = [];
  private poseAt: number[] = [];
  private stick = 0;
  readonly day: number;
  readonly five: number;
  readonly nap: boolean;
  constructor(ctx: Ctx, setup: Setup) {
    this.ctx = ctx; this.w = TEXT[langOf(ctx)]; const mem = (this.mem = memory(ctx)), { w } = this; this.day = 'day' in setup ? setup.day : -1; this.five = 'five' in setup ? setup.five : -1; this.nap = 'kind' in setup; const d = DAYS[this.day], f = FIVE[this.five];
    prepare(ctx, ['nap', 'fish', 'pause', 'fast', 'hand', 'paw', 'paw-off', ...NAMES.map((n) => `face-${n}`)]);
    const kit = d ? kitOf(this.day, mem.gifts) : { borrow: f ? 999 : NAP.borrow(0), rope: f ? 0 : 3, every: 1 - 0.05 * mem.gifts.quick }; this.every = d ? d.every * kit.every : NAP.every;
    this.lay(d ? new Yard(d.len, d.cats, d.special, kit) : f ? new Yard(50, f.cats, {}, kit) : new Yard(NAP.len, NAP.cats, {}, kit), d ? [0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 0, 2][this.day] : f ? this.five % 3 : 2);
    this.heats = this.yard.cats.map(() => []); this.runs = this.yard.cats.map(() => 0);
    const hands = d ? d.hands : f ? 1 : 3; if (f) this.queue = [...f.things]; else this.bringer = new Bringer(d ?? NAP);
    const h = (this.hud = new Panel(ctx, 40, 0.1)); this.buildHud(h, hands); this.hand = Array.from({ length: hands }, () => null); this.give(0); this.come = this.every;
    ctx.platform.mayLeave(false); ctx.platform.event('level_start', d ? { level: this.day + 1 } : f ? { five: this.five + 1 } : { nap: true }); ctx.audio.loop('cicada', { volume: 0.5 }); ctx.audio.loop('purr', { volume: 0.3 });
    if (d) { mem.tries[this.day] = (mem.tries[this.day] ?? 0) + 1; keep(ctx); this.intro(); } else if (f) this.hint(w.fiveLine, 7); else this.hint(w.napLine, 5);
  }
  private lay(yard: Yard, look: number): void { this.yard = yard; const start = yard.cats.map((c) => { const seen = Array.from({ length: POSES }, (_, i) => i).filter((i) => this.mem.seen[c.name] & (1 << i)); return seen.length ? seen[Math.floor(Math.random() * seen.length)] : 0; }); this.poseAt = start; this.view = new View(this.ctx, yard, look, start); }
  // ───────── What stands on the edge of the picture ─────────
  private buildHud(h: Panel, hands: number): void {
    const { ctx, w, yard: y } = this, n = y.cats.length, H = 22 + n * PITCH;
    // The whole day as a strip, one line for each cat.
    h.plate(0, 350 - H / 2, BAR + 86, H, 'strip'); this.bar = pixels(ctx, { x: 24, y: 350 - H / 2, width: BAR, height: n * PITCH, cols: CELLS, rows: n * 11, layer: 42 });
    y.cats.forEach((c, i) => { h.picture(-BAR / 2 + 24 - 24, 350 - 11 - PITCH / 2 - i * PITCH, `face-${c.name}`, 32); });
    this.mark = h.keep(ctx.world.spawn({ x: 24 - BAR / 2, y: 350 - H / 2, shape: { kind: 'rect', width: 6, height: H - 4, color: '#ffffff', radius: 3 }, layer: 44 }));
    h.plate(-490, 318, 268, 60, 'strip'); h.picture(-596, 318, 'nap', 38); if (this.five < 0) { h.keep(ctx.world.spawn({ x: -470, y: 304, shape: { kind: 'rect', width: 196, height: 12, color: '#ffffff33', radius: 6 }, layer: 43 })); this.fill = h.keep(ctx.world.spawn({ x: -470, y: 304, shape: { kind: 'rect', width: 196, height: 12, color: PAL.sun, radius: 6 }, layer: 44 })); this.fill.scaleX = 0.001; } this.score = h.text(-470, this.five < 0 ? 328 : 318, this.five < 0 ? '0' : `${this.five + 1} / ${FIVE.length}`, 28, { color: '#ffffff' });
    h.button(596, 318, 64, 58, 'side', () => this.pause()); h.picture(596, 319, 'pause', 34); if (this.five < 0) { h.button(520, 318, 64, 58, 'side', () => this.hurry()); h.picture(520, 319, 'fast', 34); }
    const W = 206, x0 = this.five >= 0 ? -220 : -((hands - 1) * (W + 16)) / 2; for (let i = 0; i < hands; i++) { const x = x0 + i * (W + 16); this.cards.push({ kind: null, plate: h.plate(x, CARD, W, 96, 'empty'), pic: null, x }); }
    if (this.five >= 0) { h.button(300, CARD, 210, 78, 'side', () => this.undo(), w.undo, 28); h.button(520, CARD, 190, 78, 'main', () => this.watch(), w.watch, 28); h.text(-460, CARD, w.order, 24, { color: PAL.ink }); }
  }
  /** Draws card i anew: what is held, and which one is chosen. */
  private showCard(i: number): void {
    const c = this.cards[i], k = this.hand[i], on = i === this.at && !!k, h = this.hud; h.drop(c.plate); h.drop(c.pic); c.kind = k; c.pic = null; c.plate = h.plate(c.x, CARD, 206, 96, !k ? 'empty' : on ? 'chosen' : 'card');
    if (k) { const t = THINGS[k], s = Math.min(176 / (t.w * STEP), 76 / (t.h * STEP), 1); c.pic = h.picture(c.x, CARD + 2, k, t.w * STEP * s, t.h * STEP * s, 3); if (k === 'broom') { c.pic.angle = 90; c.pic.scaleX = c.pic.scaleY = 2.1; } }
  }
  private showNext(): void {
    const h = this.hud; h.drop(this.nextPic); this.nextPic = null; const last = this.cards[this.cards.length - 1], put = (k: Kind, x: number, most: number): Actor => { const t = THINGS[k], s = Math.min(most / (t.w * STEP), 56 / (t.h * STEP)), a = h.picture(x, CARD - 4, k, t.w * STEP * s, t.h * STEP * s, 3); if (k === 'broom') { a.angle = 90; a.scaleX = a.scaleY = 1.7; } a.alpha = 0.55; return a; };
    if (this.queue[0]) this.nextPic = put(this.queue[0], last.x + 172, 90);
  }
  private give(i: number): void { const k = this.queue.shift() ?? this.bringer?.next() ?? null; if (this.bringer && !this.queue.length) this.queue.push(this.bringer.next()); this.hand[i] = k; if (!this.hand[this.at]) this.at = i; this.cards.forEach((_, j) => this.showCard(j)); this.showNext(); if (k) { hear(this.ctx, 'card', { volume: 0.7 }); const p = this.cards[i].pic, q = this.cards[i].plate; for (const a of [p, q]) if (a) { const y = a.y; a.y = y - 90; void a.tween({ y }, 0.3, 'out'); } } }
  private hint(text: string, seconds = 4): void { const t = pick(this.ctx, text); this.strip?.close(); const p = (this.strip = new Panel(this.ctx, 46, 0)), a = p.text(0, -118, t, 28, { color: '#ffffff', width: 1000 }); a.y = 210 - a.height / 2 + 14; p.plate(0, a.y, a.width + 56, a.height + 26, 'strip'); this.stripUntil = this.ctx.time.now + seconds; }
  private once(key: string, text: string, seconds?: number): boolean { if (this.hinted.has(key)) return false; this.hinted.add(key); this.hint(text, seconds); return true; }
  private teach: Actor | null = null;
  private intro(): void {
    const { ctx, w, day } = this, d = DAYS[day], p = (this.strip = new Panel(ctx, 46, 0)); prepare(ctx, ['neighbour1']); const a = p.text(56, 150, w.intro[day], 30, { color: PAL.ink, width: 640 }), b = p.text(56, 150 - a.height / 2 - 26, w.need(d.need), 28, { color: PAL.red }), H = Math.max(140, a.height + 84), y = 214 - H / 2; a.y = y + 20; b.y = y - a.height / 2 - 6; p.plate(0, y, 860, H, 'sheet'); p.picture(-344, y, 'neighbour1', 116); this.stripUntil = ctx.time.now + 60;
    if (day === 0) { const c = this.cards[0]; const h = (this.teach = ctx.world.spawn({ x: c.x + 20, y: CARD - 20, image: 'hand', layer: 60 })), run = (): void => { if (!h.alive) return; h.x = c.x + 20; h.y = CARD - 20; h.alpha = 1; void h.tween({ x: -170, y: LINE - 40 }, 1.3, 'in-out').then(() => (h.alive ? h.tween({ alpha: 0 }, 0.5) : undefined)).then(() => ctx.time.after(0.5, run)); }; run(); ctx.time.after(4.5, () => { if (!this.begun) this.hint(w.tipDrag, 60); }); }
    if (burnt[day]) ctx.time.after(4, () => { if (!this.begun) this.hint(w.hot, 60); });
  }
  private hurry(): void { this.fast = this.fast === 1 ? 3 : 1; }
  private pause(): void {
    if (this.over || this.ended) return; const { ctx, w } = this, p = (this.over = new Panel(ctx, 80, 0.15)), close = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); }; ctx.platform.mayLeave(true); this.cancel(); hear(ctx, 'page');
    p.veil('#1d2b5a99'); p.plate(0, 0, 560, 620, 'sheet'); p.text(0, 250, w.pause, 50, { color: PAL.red, font: 'title', fit: 480 }); const again = (): void => ctx.goto('play', this.day >= 0 ? { day: this.day } : this.five >= 0 ? { five: this.five } : { kind: 'nap' });
    ([[w.resume, close, 'main'], [w.help, () => { p.open = false; const q = helpSheet(ctx, () => { this.over = p; p.open = true; }); this.over = q; }, 'side'], [w.restart, again, 'side'], [this.five >= 0 ? w.five : w.days, () => ctx.goto(this.five >= 0 ? 'five' : 'days'), 'side'], [w.home, () => ctx.goto('title'), 'side']] as [string, () => void, string][]).forEach(([t, fn, k], i) => p.button(0, 156 - i * 94, 420, 78, k, fn, t, 32)); p.back = close;
  }
  // ───────── Putting things down ─────────
  private spot(x: number): Spot | null { const k = this.hand[this.at]; return k ? this.yard.spot(k, Math.round((x / STEP) * 10) / 10) : null; }
  private cancel(): void { this.drag = false; this.keysX = null; this.view.think(null, null); }
  private put(x: number): void {
    const { ctx, w, yard: y } = this, k = this.hand[this.at], s = this.spot(x); if (!k || !s) return;
    if (!s.ok) { hear(ctx, 'tap', { rate: 0.6 }); this.hint(this.blocked(k, x) === 'broom' ? w.onBroom : w.near, 3); return; }
    if (this.five >= 0 && s.slip) { hear(ctx, 'tap', { rate: 0.6 }); this.hint(w.slips, 3); return; }
    const o = y.put(k, Math.round((x / STEP) * 10) / 10); if (!o) return; this.track.push({ kind: k, x: Math.round((x / STEP) * 10) / 10 }); hear(ctx, s.slip ? 'slip' : 'put', { volume: 0.9 }); this.view.fx.burst({ look: 'soft', count: 7, color: '#fff3cf', size: [14, 26], speed: [20, 70], life: [0.3, 0.6], gravity: -20 }, s.x * STEP, LINE + s.y * STEP);
    this.hand[this.at] = null; if (!this.begun && this.five < 0) { this.begun = true; this.teach?.kill(); this.teach = null; this.strip?.close(); this.strip = null; }
    const i = this.at, other = this.hand.findIndex((q) => q); if (other >= 0) this.at = other; this.cards.forEach((_, j) => this.showCard(j)); this.showNext(); if (this.five >= 0 && this.queue.length) this.give(0); else if (this.five < 0 && this.come <= 0) { this.give(i); this.come = this.every; } this.barKey = '';
  }
  /** Where the keys begin: left of the first cat. */
  private get start(): number { return (this.yard.cats[0].x - 1.7) * STEP; }
  private blocked(k: Kind, x: number): 'broom' | 'near' { const X = x / STEP; return this.yard.things.some((o) => o.kind === 'broom' && !o.fallen && Math.abs(o.x - X) < (o.w + THINGS[k].w) / 2) ? 'broom' : 'near'; }
  private undo(): void { if (this.begun || !this.track.length) return; const f = FIVE[this.five], list = this.track.slice(0, -1); this.yard.things = []; this.track = []; this.hand = [null]; for (const t of list) { this.yard.put(t.kind, t.x); this.track.push(t); } this.queue = f.things.slice(list.length); this.at = 0; this.give(0); this.barKey = ''; }
  private watch(): void { if (this.begun || this.track.length < 5) { hear(this.ctx, 'tap', { rate: 0.6 }); return; } this.begun = true; this.fast = 5; this.cancel(); this.strip?.close(); this.strip = null; }
  /** Finger, mouse, keys and gamepad; one method for all of them. */
  hands(dt: number): void {
    const { input } = this.ctx, p = input.pointer, held = this.hand[this.at], frozen = this.five >= 0 && this.begun;
    if (input.pressed('pause') || input.pressed('back')) { if (this.keysX !== null && input.pressed('back')) { this.cancel(); return; } this.pause(); return; }
    if (this.five < 0 && input.pressed('fast')) this.hurry(); if (frozen) { this.hud.touch(dt); return; }
    if (input.pressed('swap')) { for (let k = 1; k <= this.hand.length; k++) { const j = (this.at + k) % this.hand.length; if (this.hand[j]) { this.at = j; break; } } this.cards.forEach((_, j) => this.showCard(j)); hear(this.ctx, 'tap'); }
    if (p.pressed) {
      const c = this.cards.findIndex((q, i) => this.hand[i] && Math.abs(p.x - q.x) < 111 && p.y < CARD + 62);
      if (c >= 0) { this.at = c; this.cards.forEach((_, j) => this.showCard(j)); this.drag = true; this.keysX = null; hear(this.ctx, 'lift'); }
      else if (this.hud.hit(p.x, p.y)) { this.hud.touch(dt); return; }
      else if (this.five < 0 && this.begun && Math.hypot(p.x - (-560 + 1120 * this.yard.t / this.yard.len), p.y - (92 + Math.sin((Math.PI * this.yard.t) / this.yard.len) * 98)) < 70) { this.hurry(); hear(this.ctx, 'tap'); }
      else if (held && p.y < 160) { this.drag = true; this.keysX = null; hear(this.ctx, 'lift'); }
    }
    if (!p.pressed) this.hud.touch(dt); if (this.over) return;
    if (this.drag) { if (!held) { this.cancel(); return; } const inside = p.y > CARD + 66; if (p.down) this.think(inside ? p.x : null); else { this.drag = false; this.view.think(null, null); if (inside) this.put(p.x); } return; }
    const s = input.stick('move').x; if (Math.abs(s) > 0.3 && held) { this.keysX ??= this.start; this.stick += dt; const v = this.stick < 0.25 ? 160 : 520; this.keysX = Math.max(-HALF * STEP, Math.min(HALF * STEP, this.keysX + s * v * dt)); } else this.stick = 0;
    if (this.keysX !== null && !held) this.cancel(); if (this.keysX !== null) { this.think(this.keysX); if (input.pressed('ok')) { const x = this.keysX; this.put(x); if (!this.hand[this.at]) this.view.think(null, null); } } else if (input.pressed('ok') && held) this.keysX = this.start;
  }
  private thought: Spot | null = null;
  private think(x: number | null): void { const s = x === null ? null : this.spot(x), k = this.hand[this.at]; this.thought = s; this.view.think(k, s); if (s?.slip) this.once('slip', this.w.slips, 3); else if (s && s.y > 0 && s.ok) this.once('stack', this.w.tipStack, 5); }
  // ───────── The strip of the day ─────────
  private showBar(dt: number): void {
    const y = this.yard, n = y.cats.length, k = this.hand[this.at], s = this.drag || this.keysX !== null ? this.thought : null, key = `${s?.x}|${s?.y}|${s?.ok}|${y.things.map((o) => o.id + ':' + o.x).join()}|${Math.floor(y.t)}|${k}`; this.barWait -= dt; this.mark.x = 24 - BAR / 2 + (BAR * y.t) / y.len;
    if (key === this.barKey || this.barWait > 0) return; this.barKey = key; this.barWait = 0.08; const { data } = this.bar, now = y.ahead(), then = s?.ok && k ? y.ahead({ kind: k, spot: s }) : null, old = burnt[this.day], col = (i: number, c: number[]): void => { for (let q = 0; q < 4; q++) data[i + q] = c[q]; };
    for (let c = 0; c < CELLS; c += 2) { const t = ((c + 1) / CELLS) * y.len, a = now.find((q) => t >= q.from && t < q.to), b = then?.find((q) => t >= q.from && t < q.to); for (let i = 0; i < n; i++) {
      let color = [255, 200, 60, 255]; if (t < y.t) color = this.pastHot(i, t) ? [238, 78, 52, 255] : [120, 150, 220, 255]; else if (a && y.cool(i, t, a.things)) color = [70, 130, 240, 255]; else if (b && y.cool(i, t, b.things)) color = [150, 215, 255, 255]; const dot = t >= y.t && old?.[i]?.some((q) => Math.abs(q - t) < 0.5);
      for (let r = 0; r < 11; r++) for (const d of [0, 1]) { const j = ((i * 11 + r) * CELLS + c + d) * 4; if (r === 0 || r === 10) col(j, [0, 0, 0, 0]); else col(j, dot && r > 7 ? [238, 78, 52, 255] : color); } } }
    this.bar.paint();
  }
  private hotSeconds: Set<number>[] = [];
  private pastHot(i: number, t: number): boolean { return !!this.hotSeconds[i]?.has(Math.floor(t * 2)); }
  // ───────── Time ─────────
  update(dt: number): void {
    const { ctx, yard: y } = this; if (this.over) { this.over.update(dt); return; }
    if (this.strip && ctx.time.now > this.stripUntil) { this.strip.close(); this.strip = null; } if (!this.ended) this.hands(dt); if (this.over) return;
    if (this.begun && !this.ended) {
      let left = Math.min(dt, 0.1) * this.fast; while (left > 0 && !this.ended) { const s = Math.min(0.05, left); left -= s; y.step(s); this.after(s); if (y.t >= y.len) this.evening(); }
      if (this.five < 0) { this.come -= dt * this.fast; const free = this.hand.findIndex((k) => !k); if (this.come <= 0) { if (free >= 0) { this.give(free); this.come = this.every; } else this.once('full', this.w.tipFull, 3); } }
      if (this.day === 0) { if (y.t > 3) this.once('blue', this.w.tipBlue, 6); if (y.t > 12) this.once('bar', this.w.tipBar, 6); if (y.t > 26) this.once('fast', this.w.tipFast, 5); } if (y.used >= 5 && this.five < 0 && this.wakes >= 0) this.showScore();
    }
    this.view.update(dt); this.showBar(dt); this.showScore();
  }
  private shown = '';
  private showScore(): void { if (this.five >= 0) return; const need = this.day >= 0 ? DAYS[this.day].need : NAP.wakes, n = Math.floor(this.yard.slept), t = this.nap ? `${this.w.sun(this.suns + 1)}  ${need - this.wakes}` : `${n} / ${need}`; if (t === this.shown) return; this.shown = t; this.score?.setText(t); if (this.fill) { const u = Math.min(1, this.nap ? (need - this.wakes) / need : n / need); this.fill.scaleX = Math.max(0.001, u); this.fill.x = -568 + 98 * u; } }
  private after(dt: number): void {
    const { ctx, yard: y, view: v, w, mem } = this; y.cats.forEach((c, i) => {
      if (c.shade.filter(Boolean).length < 2) { (this.hotSeconds[i] ??= new Set()).add(Math.floor(y.t * 2)); if (!this.heats[i].length || y.t - this.heats[i][this.heats[i].length - 1] > 0.9) this.heats[i].push(y.t); }
      // After twenty seconds of unbroken sleep a cat turns to another way of lying, sooner one not seen yet.
      const turns = Math.floor(c.run / 20); if (c.run < dt * 1.5) this.runs[i] = 0; if (turns > this.runs[i] && !c.awake) { this.runs[i] = turns; const all = Array.from({ length: POSES }, (_, q) => q).filter((q) => q !== this.poseAt[i]), fresh = all.filter((q) => !(mem.seen[c.name] & (1 << q))), from = fresh.length && Math.random() < 0.7 ? fresh : all, pose = from[Math.floor(Math.random() * from.length)]; this.poseAt[i] = pose; mem.seen[c.name] |= 1 << pose; v.pose(i, pose); keep(ctx); if (Math.random() < 0.6) v.say(i, w.mumble[c.name][Math.floor(Math.random() * 3)]); }
    });
    for (const n of y.news.splice(0)) {
      if (n.what === 'warn') { v.reach(n.id); if (this.once('gone', w.tipGone, 5)) continue; if (this.grandpa < 3 && this.day > 0 && n.id % 6 === 3) { const t = w.grandpa[this.grandpa++]; this.hint(t, 3); } }
      else if (n.what === 'gone') hear(ctx, 'take', { volume: 0.7 }); else if (n.what === 'along') v.reach(n.id); else if (n.what === 'land') hear(ctx, 'put', { volume: 0.5 });
      else if (n.what === 'gust') { v.gust(); hear(ctx, 'gust'); this.hint(w.wind, 2.5); } else if (n.what === 'twitch') { v.twitch(n.cat); this.hint(w.twitch, 4.5); } else if (n.what === 'turn') v.turned();
      else if (n.what === 'wake') { const c = y.cats[n.cat]; hear(ctx, 'meow', { volume: 0.5, rate: { sesame: 1.15, persimmon: 1, tofu: 0.85 }[c.name] }); v.say(n.cat, w.wakes[c.name]); this.wakes++; if (this.nap && this.wakes >= NAP.wakes) this.napOver(); }
      else if (n.what === 'sleep') hear(ctx, 'cool', { volume: 0.7 });
    }
  }
  private evening(): void {
    const { ctx } = this; if (this.ended) return; this.cancel();
    if (this.nap) { this.suns++; const next = NAP.borrow(this.suns), old = this.yard; old.t = 0; old.kit.borrow = next; for (const o of [...old.things]) o.until = Math.min(o.until - NAP.len, next); this.hotSeconds = []; this.barKey = ''; this.hint(this.w.shorter(next), 4); hear(ctx, 'done', { volume: 0.6 }); return; }
    this.ended = true; this.view.evening(); ctx.time.after(1.6, () => (this.five >= 0 ? this.fiveOver() : this.result()));
  }
  private result(): void {
    const { ctx, w, mem, yard: y, day } = this, d = DAYS[day], ok = y.slept >= d.need, first = !won(mem, day), got = ok ? 1 | (y.best >= d.calm ? 2 : 0) | (y.used <= d.few ? 4 : 0) : 0, had = mem.paws[day] ?? 0, fish = ok ? (first ? 3 : 1) + (first ? 0 : bits(got & ~had)) : 1; mem.fish += fish; mem.paws[day] = had | got; mem.best[day] = Math.max(mem.best[day] ?? 0, Math.floor(y.slept)); if (ok) delete burnt[day]; else burnt[day] = this.heats; keep(ctx);
    ctx.platform.event(ok ? 'level_clear' : 'level_fail', { level: day + 1, slept: Math.floor(y.slept), used: y.used }); ctx.platform.mayLeave(true); hear(ctx, ok ? 'done' : 'lost'); this.strip?.close(); this.strip = null;
    const p = (this.over = new Panel(ctx, 80, 0.5)); p.veil('#1d2b5a80'); p.plate(0, -10, 900, ok ? 600 : 520, 'sheet'); const top = ok ? 230 : 190; p.text(0, top, ok ? w.won : w.lost, 50, { color: ok ? PAL.red : PAL.shade, font: 'title', fit: 740 }); p.text(0, top - 62, w.slept(Math.floor(y.slept), d.need), 30, { color: PAL.ink, fit: 740 });
    if (ok) [w.paws[0], w.paws[1](d.calm), w.paws[2](d.few)].forEach((t, i) => { const on = !!(got & (1 << i)), yy = 96 - i * 62, a = p.picture(-270, yy, on ? 'paw' : 'paw-off', 48); if (on) { a.scaleX = a.scaleY = 0; ctx.time.after(0.3 + i * 0.28, () => { if (a.alive) { void a.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'back'); hear(ctx, 'coin', { rate: 1 + i * 0.12, volume: 0.7 }); } }); } p.text(-230, yy, t, 28, { color: on ? PAL.ink : '#8b91a8', align: 'left', fit: 560 }); });
    else { p.text(0, 60, w.hot, 27, { color: PAL.red, fit: 720 }); prepare(ctx, y.cats.map((c) => `${c.name}-2`)); y.cats.forEach((c, i) => p.picture((i - (y.cats.length - 1) / 2) * 190, -20, `${c.name}-2`, 150, 100)); }
    const yy = ok ? -112 : -112; p.picture(-70, yy, 'fish', 60, 36); p.text(-28, yy, w.got(fish), 30, { color: PAL.shade, align: 'left' });
    const can = ok && day + 1 < DAYS.length, y0 = ok ? -222 : -200, again = (): void => ctx.goto('play', { day }); if (ok) { p.button(210, y0, 380, 92, 'main', () => (can ? ctx.goto('play', { day: day + 1 }) : ctx.goto('days')), can ? w.next : w.days, 34); p.button(-95, y0, 200, 92, 'side', again, w.again, 28); p.button(-315, y0, 210, 92, GIFTS_OPEN(mem) ? 'calm' : 'side', () => ctx.goto('days'), w.thanks, 26); } else { p.button(150, y0, 380, 92, 'main', again, w.again, 36); p.button(-190, y0, 260, 92, GIFTS_OPEN(mem) ? 'calm' : 'side', () => ctx.goto('days'), w.thanks, 30); } p.back = () => ctx.goto('days');
  }
  private fiveOver(): void {
    const { ctx, w, mem, five, yard: y } = this, ok = this.wakes === 0; ctx.platform.event(ok ? 'level_clear' : 'level_fail', { five: five + 1 }); ctx.platform.mayLeave(true); if (ok) { if (!mem.five[five]) mem.fish++; mem.five[five] = true; keep(ctx); } hear(ctx, ok ? 'done' : 'lost');
    const p = (this.over = new Panel(ctx, 80, 0.4)); p.veil('#1d2b5a66'); p.plate(0, 0, 700, 400, 'sheet'); p.text(0, 120, ok ? w.solved : w.unsolved, 50, { color: ok ? PAL.red : PAL.shade, font: 'title', fit: 620 }); prepare(ctx, y.cats.map((c) => `${c.name}-${ok ? 3 : 'up'}`)); y.cats.forEach((c, i) => p.picture((i - (y.cats.length - 1) / 2) * 200, 20, `${c.name}-${ok ? 3 : 'up'}`, 176, 118));
    const change = (): void => { p.close(); this.over = null; this.ended = false; this.begun = false; const list = this.track.slice(0, -1), last = this.track[4]; ctx.goto('play', { five, keep: [...list, last] } as never); }; if (ok) { const n = FIVE.findIndex((_, i) => !mem.five[i]); p.button(150, -122, 330, 88, 'main', () => (n >= 0 ? ctx.goto('play', { five: n }) : ctx.goto('five')), n >= 0 ? w.next : w.five, 32); p.button(-180, -122, 260, 88, 'side', () => ctx.goto('five'), w.five, 28); } else { p.button(150, -122, 330, 88, 'main', change, w.retry, 34); p.button(-180, -122, 260, 88, 'side', () => ctx.goto('five'), w.five, 28); } p.back = () => ctx.goto('five');
  }
  /** A riddle continued with the things as they stood. */
  restore(list: { kind: Kind; x: number }[]): void { for (const t of list) { this.yard.put(t.kind, t.x); this.track.push(t); } this.queue = FIVE[this.five].things.slice(list.length); this.hand = [null]; if (this.queue.length) this.give(0); else { this.showCard(0); this.showNext(); } this.barKey = ''; }
  private napOver(): void {
    if (this.ended) return; this.ended = true; const { ctx, w, mem } = this, n = this.suns, record = n > mem.nap; if (record) { mem.nap = n; } mem.fish += Math.min(3, n); keep(ctx); ctx.platform.event('level_clear', { nap: n }); ctx.platform.mayLeave(true);
    ctx.time.after(1.2, () => { hear(ctx, n ? 'done' : 'lost'); const p = (this.over = new Panel(ctx, 80, 0.4)); p.veil('#1d2b5a80'); p.plate(0, 0, 700, 420, 'sheet'); p.text(0, 130, w.napEnd, 50, { color: PAL.red, font: 'title', fit: 620 }); p.text(0, 46, w.suns(n), 36, { color: PAL.ink, fit: 620 }); p.text(0, -14, record && n ? w.record : w.best(mem.nap), 28, { color: PAL.shade, fit: 620 }); p.button(150, -128, 330, 88, 'main', () => ctx.goto('play', { kind: 'nap' }), w.again, 34); p.button(-180, -128, 260, 88, 'side', () => ctx.goto('days'), w.days, 28); p.back = () => ctx.goto('days'); });
  }
}
