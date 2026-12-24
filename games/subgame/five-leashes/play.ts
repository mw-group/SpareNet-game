// Walked by Five Dogs: one walk. A dog wants to be somewhere else, the player says over or under, and between two
// surprises whistles take crossings off again.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, WANTS, need } from './art';
import { FULL, LEAVE, SITS, TEASE, Walk, loose, match, order, path, roads, sign, stroll, type Cross } from './leash';
import { DOGY, HAND, LAYERS, Tangle } from './tangle';
import { LAYER, Notes, sk, store, write, type Store } from './ui';
import { DOGS, T, langOf, say, type Lang } from './words';

export type Mode = { kind: 'road'; n: number } | { kind: 'stroll'; seed: number } | { kind: 'lesson' };
export interface End { ok: boolean; walk: Walk }
type Phase = 'start' | 'tease' | 'run' | 'gap' | 'sit' | 'home' | 'gate' | 'over';
/** The lesson: Mantou goes over to the other side, comes back, and once more, until it is clear. */
const LESSON = { gap: 1, leave: 9, events: [{ dog: 0, to: 1 }, { dog: 0, to: 0 }, { dog: 1, to: 0 }] };
const FAVOUR = [0, 1, 2, 3, 4];

export class Play {
  readonly mode: Mode; walk: Walk; private ctx: Ctx; private s: Store; private lang: Lang; private on: { pause: () => void; end: (e: End) => void };
  private tangle: Tangle; private ground: Actor[] = []; private lu: Actor; private luStep = 0; private odd = 0; private notes: Notes;
  private phase: Phase = 'start'; private t = 0; private long = 1.6; private wait = false; private over = [true, true, true, true]; private last = true;
  private sign: Actor[] = []; private badges: { a: Actor[]; i: number; good: boolean }[] = []; private rings: { k: number; a: Actor }[] = []; private pick = 0; private mark: Actor | null = null; private dive = false;
  private bar: Actor; private whistles: Actor[] = []; private count: Actor; private hearts: Actor[] = []; private dot: Actor; private friends: { d: number; a: Actor[] }[] = []; private keys: Actor[] = []; private goOn: Actor[] = []; private gate: Actor[] = []; private hand: Actor | null = null;
  private grab: { id: number; y: number; done: boolean } | null = null; private held = false; private comb: Cross[] = []; private shown: Cross[] = []; private combT = 0; private speed = 1; private taught = 0; private speech: Actor[] = [];

  constructor(ctx: Ctx, s: Store, mode: Mode, on: Play['on']) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.on = on; this.lang = langOf(ctx); const l = this.lang, lesson = mode.kind === 'lesson';
    this.walk = new Walk(mode.kind === 'road' ? roads[mode.n] : mode.kind === 'stroll' ? stroll(mode.seed) : LESSON, lesson ? [] : s.friends);
    need(ctx, ['ground', 'lu-0', 'lu-1', 'who-lu-out', 'spot', 'spot-on', 'ring', 'ring-pick', 'arrow', 'whistle', 'heart', 'b-pause', 'b-over', 'b-under', 'gate', 'finger', 'down', ...WANTS.map((n) => 'e-' + n)]);
    for (let i = 0; i < 2; i++) this.ground.push(ctx.world.spawn({ x: 0, y: i * 960, image: 'ground', size: { width: 700, height: 962 }, layer: LAYER.back }));
    this.tangle = new Tangle(ctx, lesson ? 2 : 5); this.lu = ctx.world.spawn({ x: 0, y: HAND - 58, image: 'lu-0', size: { width: 150, height: 150 }, layer: LAYERS.dog });
    this.notes = new Notes(ctx);
    // The bar at the top has its own plate.
    sk.panel({ x: 0, y: 441, width: 524, height: 66, style: 'plate', layer: LAYER.hud }); const p = ctx.world.spawn({ x: -226, y: 441, image: 'b-pause', size: { width: 60, height: 60 }, layer: LAYER.hud + 2 }); p.onTap(() => this.on.pause()); const hit = ctx.world.spawn({ x: -226, y: 441, shape: { kind: 'rect', width: 90, height: 80, color: '#000000' }, layer: LAYER.hud + 3 }); hit.alpha = 0.001; hit.onTap(() => { if (this.phase !== 'over') this.on.pause(); });
    ctx.world.spawn({ x: -80, y: 441, shape: { kind: 'rect', width: 200, height: 8, color: '#2f7a68' }, layer: LAYER.hud + 1 }); this.dot = ctx.world.spawn({ x: -180, y: 441, image: 'e-ball', size: { width: 30, height: 30 }, layer: LAYER.hud + 2 });
    if (mode.kind === 'road') write(ctx, 56, 441, `≤${this.walk.road.leave}`, 30, C.sun, LAYER.hud + 2, { font: 'num' }); this.count = write(ctx, 142, 442, '0', 40, C.cream, LAYER.hud + 2, { font: 'num' }); if (lesson) this.count.visible = false; for (let i = 0; i < SITS && !lesson; i++) this.hearts.push(ctx.world.spawn({ x: 208 + i * 32, y: 441, image: 'heart', size: { width: 34, height: 34 }, layer: LAYER.hud + 2 }));
    this.bar = ctx.world.spawn({ x: 0, y: 396, shape: { kind: 'rect', width: 480, height: 9, color: C.sun }, layer: LAYER.hud }); this.bar.scaleX = 0;
    for (let i = 0; i < 3; i++) { const a = ctx.world.spawn({ x: -236, y: -190 - i * 56, image: 'whistle', size: { width: 58, height: 50 }, layer: LAYERS.sign }); a.visible = false; this.whistles.push(a); }
    // Two big buttons for two thumbs.
    ([['over', true, -134, T.over], ['under', false, 134, T.beneath]] as const).forEach(([n, up, x, text]) => { const a = sk.panel({ x, y: -430, width: 254, height: 82, style: up ? 'main' : 'side', layer: LAYER.hud }), b = ctx.world.spawn({ x: x - 74, y: -429, image: 'b-' + n, size: { width: 82, height: 60 }, layer: LAYER.hud + 1 }); const c = write(ctx, x + 40, -429, say(text, l), 27, C.night, LAYER.hud + 1, { room: 150 }); a.onTap(() => this.choose(up)); this.keys.push(a, b, c); });
    if (lesson) { this.long = 1.2; } else { const n = mode.kind === 'road' ? mode.n : -1; if (n === 1 && !s.seen.whistle) { this.notes.say(say(T.whistleHow, l), 4.5); s.seen.whistle = true; store(ctx, s); } else if (n === 2 && !s.seen.bury) { this.notes.say(say(T.bury, l), 4.5); s.seen.bury = true; store(ctx, s); } else if (n === 5 && !s.seen.look) { this.notes.say(say(T.look, l), 4.5); s.seen.look = true; store(ctx, s); } else if (n === 8 && !s.seen.nine) { this.notes.say(say(T.nine, l), 5); s.seen.nine = true; store(ctx, s); } }
    this.crew(); this.hud(); this.press(false);
  }
  private spawn(image: string, x: number, y: number, w: number, h: number, layer: number): Actor { return this.ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer }); }
  /** Dogs that help when they are called. */
  private crew(): void {
    for (const f of this.friends) for (const a of f.a) a.kill(); this.friends = []; const l = [0, 1, 3].filter((d) => this.walk.friends.has(d) && !this.walk.used.has(d)); need(this.ctx, l.map((d) => 'sit-' + d));
    l.forEach((d, i) => { const y = -190 - i * 76, a = this.spawn('spot', 232, y, 74, 74, LAYERS.sign), b = this.spawn('sit-' + d, 232, y + 4, 62, 66, LAYERS.sign + 1); a.onTap(() => this.call(d)); b.onTap(() => this.call(d)); this.friends.push({ d, a: [a, b] }); });
  }
  private hud(): void {
    const n = this.walk.w.length, r = this.walk.road; this.count.setText(String(n) + '/' + FULL); (this.count as Actor & { color?: string }).scaleX = this.count.scaleY = n > r.leave ? 0.98 : 0.86; this.hearts.forEach((h, i) => { h.alpha = i < SITS - this.walk.sits ? 1 : 0.18; });
    const all = this.mode.kind === 'stroll' ? 60 : r.events.length; void this.dot.tween({ x: -180 + 200 * Math.min(1, this.walk.at / all) }, 0.3); this.whistles.forEach((a, i) => { const v = this.walk.whistles - i; a.visible = v > 0.05; a.alpha = v >= 1 ? 1 : 0.35; a.scaleX = a.scaleY = v >= 1 ? 1 : 0.5 + 0.4 * v; });
  }
  private press(on: boolean): void { this.keys.forEach((a) => { a.alpha = on ? 1 : 0.45; }); }

  // ───────── A dog wants something ─────────
  private tease(): void {
    const e = this.walk.event; if (!e) { this.end(); return; } this.phase = 'tease'; this.t = 0; const from = order(this.walk.w).indexOf(e.dog), first = this.mode.kind === 'road' && this.mode.n === 0 && this.s.at === 0 && this.walk.at < 2; this.wait = this.mode.kind === 'lesson' || first; this.long = TEASE; this.over = [this.last, this.last, this.last, this.last]; this.press(true); this.speed = 0.5;
    const l = this.lang, n = this.walk.at, want = this.mode.kind === 'lesson' ? (n === 0 ? 0 : n === 1 ? 4 : 1) : n % 5 === 4 ? 5 : FAVOUR[e.dog]; const tx = this.tangle.x(e.to), fx = this.tangle.x(from), d = Math.sign(tx - fx); this.sign.push(this.spawn('e-' + WANTS[want], tx, 346, 96, 90, LAYERS.sign)); for (let x = fx + d * 44; Math.abs(x - tx) > 30; x += d * 44) { const a = this.spawn('arrow', x, 324, 40, 40, LAYERS.sign); a.scaleX = d; this.sign.push(a); } const g = this.spawn('down', fx, 324, 46, 46, LAYERS.sign); this.sign.push(g);
    if (this.mode.kind === 'lesson') { const up = this.walk.w[0]?.s === 1; if (n === 0) this.say(say(T.l1, l)); else if (n === 1) this.say(say(up ? T.l2o : T.l2u, l)); this.point(n === 1 ? (up ? 134 : -134) : -134, -404); } else if (first) this.say(say(T.which, l)); this.ctx.audio.play('want', { volume: 0.5, rate: [1.25, 1.1, 0.8, 1, 0.65][e.dog] }); this.label(); this.ring();
  }
  /** The round signs: how the runner will pass every neighbour, and whether an old crossing goes with it. */
  private label(): void {
    for (const b of this.badges) for (const a of b.a) a.kill(); this.badges = []; const e = this.walk.event; if (this.phase !== 'tease' || !e) return; const o = order(this.walk.w), from = o.indexOf(e.dog), w = this.walk.w.slice(); const glow: Cross[] = [];
    path(from, e.to).forEach((i, k) => { const s = sign(from, e.to, this.over[k]), m = match(w, i, s), x = this.tangle.x(i) + 44, other = o[e.to > from ? i + 1 : i], right = e.to > from, up = this.over[k]; const good = m >= 0; if (good) { glow.push(w[m]); w.splice(m, 1); } else w.push({ i, s });
      const bg = this.spawn(good ? 'spot-on' : 'spot', x, 150, good ? 104 : 86, good ? 104 : 86, LAYERS.sign), one = this.spawn((up ? 'over-' : 'under-') + e.dog, x, 150, 76, 50, LAYERS.sign + (up ? 2 : 1)), two = this.spawn((up ? 'under-' : 'over-') + other, x, 150, 76, 50, LAYERS.sign + (up ? 1 : 2)); (right ? two : one).scaleX = -1; for (const a of [bg, one, two]) a.onTap(() => this.flip(k)); this.badges.push({ a: [bg, one, two], i, good }); });
    for (const c of glow) { const p = this.tangle.where(c), a = this.spawn('glow', p.x, p.y, 150, 110, LAYERS.ring - 1); this.badges[0].a.push(a); }
  }
  private flip(k: number): void { if (this.phase !== 'tease' || k >= this.badges.length) return; if (this.wait) { this.choose(!this.over[k]); return; } this.over[k] = !this.over[k]; this.ctx.audio.play(this.over[k] ? 'up' : 'down', { volume: 0.45 }); this.label(); }
  choose(up: boolean): void {
    if (this.phase !== 'tease') return; this.last = up; this.over = [up, up, up, up]; this.ctx.audio.play(up ? 'up' : 'down', { volume: 0.45 }); this.label(); if (this.wait) this.go();
  }
  private go(): void {
    const e = this.walk.event!, before = this.walk.w.slice(), k = path(order(before).indexOf(e.dog), e.to).length; this.say(''); this.point(null); for (const a of this.sign) a.kill(); this.sign = []; const gone = before.map((c) => ({ c, p: this.tangle.where(c) })), u = this.walk.go(this.over); if (this.mode.kind === 'stroll') this.walk.whistles -= Math.min(1.25, this.walk.at * 0.025); this.walk.whistles = Math.max(0, this.walk.whistles); this.last = this.over[Math.max(0, k - 1)];
    this.phase = 'run'; this.t = 0; this.long = 0.5; for (const b of this.badges) for (const a of b.a) a.kill(); this.badges = []; this.clearRings(); this.press(false); this.speed = 1.8; this.tangle.stand(this.walk.w, 0.4); this.tangle.set(this.walk.w); for (const g of gone) if (!this.walk.w.includes(g.c)) this.tangle.pop(g.p);
    if (u) for (let i = 0; i < u; i++) this.ctx.time.after(i * 0.13, () => this.ctx.audio.play('loose', { volume: 0.6, rate: 1 + i * 0.19 })); else this.ctx.audio.play('cross', { volume: 0.5, rate: 0.8 + this.walk.w.length * 0.07 }); this.hud();
  }
  // ───────── Whistles ─────────
  private clearRings(): void { for (const r of this.rings) r.a.kill(); this.rings = []; this.mark?.kill(); this.mark = null; }
  private ring(): void {
    this.clearRings(); if (this.phase === 'run' || this.phase === 'sit' || this.phase === 'home' || this.phase === 'over') return; const w = this.walk.w, l = this.dive ? w.map((_, k) => k).reverse() : this.walk.whistles >= 1 ? loose(w) : [];
    for (const k of l) { const p = this.tangle.where(w[k]), h = Math.max(46, Math.min(74, this.tangle.high + 6)), a = this.spawn('ring', p.x, p.y, 100, h, LAYERS.ring); this.rings.push({ k, a }); const hit = this.ctx.world.spawn({ x: p.x, y: p.y, shape: { kind: 'rect', width: 96, height: Math.max(56, h), color: '#ffffff' }, layer: LAYERS.ring + 1 }); hit.alpha = 0.001; hit.onTap(() => this.whistle(k)); this.rings.push({ k: -1, a: hit }); }
    this.pick = 0; this.show();
  }
  private show(): void { this.mark?.kill(); this.mark = null; const l = this.rings.filter((r) => r.k >= 0); if (!l.length || this.ctx.input.device === 'touch') return; this.pick = Math.min(this.pick, l.length - 1); const a = l[this.pick].a; this.mark = this.spawn('ring-pick', a.x, a.y, 112, a.height + 8, LAYERS.ring); }
  whistle(k: number): void {
    if (!this.walk.w[k]) return; const p = this.tangle.where(this.walk.w[k]); if (this.dive) { this.dive = false; this.walk.help(1, k); } else if (!this.walk.undo(k)) return; this.ctx.audio.play('whistle', { volume: 0.4 }); this.after(p); if (this.mode.kind === 'lesson') this.taught = 2;
  }
  /** The tangle has changed without a runner. */
  private after(...p: { x: number; y: number }[]): void { this.tangle.stand(this.walk.w, 0.3); this.tangle.set(this.walk.w); for (const q of p) this.tangle.pop(q); this.ctx.audio.play('loose', { volume: 0.6 }); this.hud(); this.ring(); if (this.phase === 'tease') { const e = this.walk.event; for (const a of this.sign) a.kill(); this.sign = []; if (e) { const was = this.t, w = this.wait; this.tease(); this.t = was; this.wait = w; } } }
  /** A friend is asked for help. */
  private call(d: number): void {
    if (!this.walk.can(d) || !['tease', 'gap', 'gate'].includes(this.phase)) return; const l = this.lang; this.ctx.audio.play('want', { volume: 0.6, rate: [1.25, 1.1, 0.8, 1, 0.65][d] });
    if (d === 1) { this.dive = !this.dive; if (this.dive) this.notes.say(say(T.h1, l), 2.6); this.ring(); return; } const p = d === 0 ? this.walk.w.slice(-2).map((c) => this.tangle.where(c)) : []; this.walk.help(d); this.crew(); this.notes.say(say(d === 0 ? T.h0 : T.h3, l), 2.4); this.after(...p); if (d === 0) this.t = Math.min(this.t, Math.max(0, this.t - 1)); else if (this.phase === 'gap') this.t = -1.5;
  }
  // ───────── A knot ─────────
  private sit(): void {
    const all = this.walk.w.slice(), had = this.walk.spared, out = this.walk.sit(), l = this.lang; this.tangle.sit(true); this.speed = 0; this.clearRings(); this.dive = false; this.ctx.audio.play('sit', { volume: 0.6 }); this.keys.forEach((a) => { a.alpha = 0; }); this.lu.setImage('who-lu-out'); this.lu.scaleX = 0.8; this.lu.scaleY = 0.86; this.hud();
    if (!out) { this.phase = 'home'; this.t = 0; this.long = 2.2; this.notes.say(say(T.lost, l), 3); this.s.last = all.map((c) => ({ i: c.i, s: c.s })); return; }
    this.phase = 'sit'; this.t = 0; this.comb = out.reverse(); this.shown = all; this.combT = 0.8; this.long = 0.9 + this.comb.length * Math.min(0.55, 2.4 / this.comb.length); this.notes.say(say(!had && this.walk.spared ? T.h2 : this.walk.friends.has(4) ? T.h4 : T.sit, l), 1.6); if (this.walk.sits === SITS) this.notes.say(say(T.last, l), 2, true);
  }
  private combing(dt: number): void {
    this.combT -= dt; if (this.combT > 0 || !this.comb.length) return; const c = this.comb.shift()!; this.combT = Math.min(0.55, 2.4 / Math.max(LEAVE, this.comb.length + 1)); const p = this.tangle.where(c); this.shown = this.shown.filter((x) => x !== c); this.tangle.stand(this.shown, 0.2); this.tangle.set(this.shown); this.tangle.pop(p); this.ctx.audio.play('loose', { volume: 0.5, rate: 1.4 - this.comb.length * 0.1 });
    for (const a of this.speech) a.kill(); const t = write(this.ctx, 0, HAND - 146, say(T.combed, this.lang, say(DOGS[c.by ?? 0], this.lang), c.n ?? 1), 23, C.cream, LAYER.note + 2), b = sk.panel({ x: 0, y: HAND - 146, width: t.width + 40, height: 44, style: 'strip', layer: LAYER.note }); this.speech = [t, b];
  }
  // ───────── The gate ─────────
  private end(): void {
    if (this.mode.kind === 'lesson') { this.phase = 'gap'; return; } const l = this.lang; this.phase = 'gate'; this.t = 0; this.long = 8; this.speed = 0.3; this.press(false); for (const a of this.keys) a.visible = false; const g = this.spawn('gate', 0, 560, 520, 176, LAYERS.dog + 2); void g.tween({ y: 316 }, 1); this.gate = [g]; this.ctx.audio.play('gate', { volume: 0.5 });
    const b = sk.panel({ x: 0, y: -430, width: 380, height: 84, style: 'main', layer: LAYER.hud }), t = write(this.ctx, 0, -429, say(T.enter, l), 30, C.night, LAYER.hud + 1, { room: 340 }); b.onTap(() => this.finish()); this.goOn = [b, t]; this.ring(); this.gateSays();
  }
  private gateSays(): void { const m = this.walk.w.length - this.walk.road.leave; this.notes.say(m > 0 ? say(T.gateNo, this.lang, m) : say(T.gate, this.lang, this.walk.road.leave), 8); }
  private finish(): void { if (this.phase === 'over') return; this.phase = 'over'; this.clearRings(); this.notes.clear(); this.speed = 1; if (!this.walk.ok) this.s.last = this.walk.w.map((c) => ({ i: c.i, s: c.s })); this.ctx.time.after(0.4, () => this.on.end({ ok: this.walk.ok, walk: this.walk })); }

  // ───────── The lesson ─────────
  private say(text: string): void { for (const a of this.speech) a.kill(); this.speech = []; if (!text) return; const t = write(this.ctx, 0, -326, text, 25, C.cream, LAYER.note + 2, { width: 470 }); this.speech = [t, sk.panel({ x: 0, y: -326, width: 520, height: t.height + 26, style: 'strip', layer: LAYER.note })]; }
  private point(x: number | null, y = 0): void { this.hand?.kill(); this.hand = null; if (x === null || this.ctx.input.device === 'pad') return; this.hand = this.spawn('finger', x + (y < -300 ? 100 : 40), y - 60, 72, 88, LAYER.note + 4); void this.hand.tween({ y: y - 30 }, 0.7, 'out'); }
  private lesson(): void {
    const w = this.walk.w, n = this.walk.at, l = this.lang; if (n === 1 || (n === 2 && !w.length)) { if (n === 2 && this.taught === 0) { this.taught = 1; this.say(say(T.l3, l)); this.t = -2.2; return; } this.tease(); return; }
    if (w.length && this.taught !== 3) { this.taught = 3; this.walk.whistles = 3; this.hud(); this.say((n === 2 && w.length > 1 ? say(T.l2x, l) + ' ' : '') + say(T.l4, l)); this.ring(); const r = this.rings[0]; if (r) this.point(r.a.x, r.a.y - 10); return; }
    if (!w.length && this.taught !== 4) { this.taught = 4; this.clearRings(); this.point(null); this.say(say(T.l5, l)); this.t = -2.4; return; } if (!w.length) { this.phase = 'over'; this.on.end({ ok: true, walk: this.walk }); }
  }

  update(dt: number, open: boolean): void {
    if (!open) return; const { input } = this.ctx; this.notes.update(dt); const v = this.tangle.sitting ? 0 : 150 * this.speed; for (const g of this.ground) { g.y -= v * dt; if (g.y < -960) g.y += 1920; } this.tangle.update(dt); if (!this.tangle.sitting) { this.luStep += dt; if (this.luStep > 0.21) { this.luStep = 0; this.odd = 1 - this.odd; this.lu.setImage('lu-' + this.odd); } }
    if (this.phase === 'over') return; if (input.pressed('pause')) { this.on.pause(); return; }
    // Thumb up is over, thumb down is under.
    for (const f of input.pointers) { if (f.pressed) this.grab = { id: f.id, y: f.y, done: false }; else if (this.grab && f.id === this.grab.id && f.down && !this.grab.done && Math.abs(f.y - this.grab.y) > 46) { this.grab.done = true; this.choose(f.y > this.grab.y); } }
    const st = input.stick('move'); if (Math.hypot(st.x, st.y) < 0.4) this.held = false; else if (!this.held) { this.held = true; if (Math.abs(st.y) > Math.abs(st.x)) this.choose(st.y > 0); else { const n = this.rings.filter((r) => r.k >= 0).length; if (n) { this.pick = (this.pick + (st.x > 0 ? 1 : n - 1)) % n; this.show(); this.ctx.audio.play('tap', { volume: 0.3 }); } } }
    if (this.phase === 'gate' && input.pressed('ok') && !this.rings.length) { this.finish(); return; } if (input.pressed('ok')) { const l = this.rings.filter((r) => r.k >= 0); if (l.length) this.whistle(l[Math.min(this.pick, l.length - 1)].k); } [0, 1, 2, 3].forEach((k) => { if (input.pressed('p' + (k + 1))) this.flip(k); }); if (input.pressed('sit')) this.call(0); if (input.pressed('dive')) this.call(1); if (input.pressed('slow')) this.call(3);
    this.t += dt; const left = Math.max(0, 1 - this.t / this.long); this.bar.scaleX = (this.phase === 'tease' && !this.wait) || this.phase === 'gate' ? left : 0;
    switch (this.phase) {
      case 'start': if (this.t > this.long) this.tease(); break;
      case 'tease': if (!this.wait && this.t >= this.long) this.go(); break;
      case 'run': if (this.t >= this.long) { this.crew(); if (this.walk.knotted) this.sit(); else { this.phase = 'gap'; this.t = 0; this.speed = 1; this.long = 0.5 + 0.95 * this.gap; this.ring(); } } break;
      case 'gap': if (this.mode.kind === 'lesson') { if (this.t > 0.3) this.lesson(); break; } if (this.t >= (this.walk.whistles >= 1 && this.walk.w.length ? this.long : Math.min(0.55, this.long))) this.tease(); break;
      case 'sit': this.combing(dt); if (this.t >= this.long && !this.comb.length) { for (const a of this.speech) a.kill(); this.speech = []; this.tangle.sit(false); this.lu.scaleX = this.lu.scaleY = 1; this.lu.setImage('lu-0'); this.tangle.stand(this.walk.w); this.tangle.set(this.walk.w); this.phase = 'gap'; this.t = 0; this.long = 1.6; this.speed = 1; this.press(false); this.hud(); this.ring(); } break;
      case 'home': if (this.t >= this.long) { this.phase = 'over'; this.on.end({ ok: false, walk: this.walk }); } break;
      case 'gate': { const m = this.walk.w.length; if (m !== this.combT) { this.combT = m; if (this.t > 0.2) this.gateSays(); } if (this.t >= this.long || (this.t > 1.8 && (!m || (this.walk.whistles < 1 && !this.dive && ![0, 1, 3].some((d) => this.walk.can(d)))))) this.finish(); break; }
    }
  }
  private get gap(): number { return this.mode.kind === 'stroll' ? Math.max(0.5, this.walk.road.gap - this.walk.at * 0.025) : this.walk.road.gap; }
  get height(): number { return DOGY; }
}
