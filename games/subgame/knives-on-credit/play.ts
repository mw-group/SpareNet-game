// One road on the screen: draws what debt.ts holds, takes hands from fingers, keys and pad, and says what happened.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CLOTH, PAL, curseTerm, nine, pic, plate, sizeOf } from './art';
import { Debt, LATE, ROADS, RULE, known, type Foe, type Hand, type Knife, type Mode, type News, type Term } from './debt';
import { Desk, type Sheet } from './desk';
import { hear, tune } from './sounds';
import { affordable, load, store, type Kept } from './store';
import { HELP, PLACE, TERMN, W, say, type T3 } from './words';

export interface Trip { n: number; terms: Term[]; mode: Mode }
/** Points per metre across and into the picture: seen from above at a slant. */
/** The ground goes on past its edges, mirrored, for screens of another shape. */
const ROUND = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]] as const;
const MX = 66, MY = 50, X = (x: number): number => (x - 11) * MX, Y = (y: number): number => (y - 5.6) * MY - 45;
export const theme = (font = 'text') => ({ font, ink: PAL.ink, plate, nine, hear });
/** How large each is drawn, and where its feet are below the middle of the picture. */
const SIZE: Record<string, number> = { hare: 1.18, crow: 1.18, pig: 1.28, coon: 1.18, toad: 1.28, mantis: 1.28, monk: 1.32, twin: 1.18, king: 0.92, ferry: 0.86, clerk: 0.86 };
interface Look { body: Actor; shade: Actor; back: Actor; fill: Actor; warn: Actor; step: number; pop: number }
interface Pad { x: number; y: number; r: number; back: Actor; face: Actor; key: Actor; veil: Actor }
const depth = (y: number): number => 20 + (12 - y) * 3;

export class Play {
  sim: Debt; private keep: Kept; private desk: Desk; private base: Sheet; private camX = 0; private around: Actor[] = [];
  private ground: Actor; private wall: Actor; private rocks: Actor[] = []; private pools: Actor[] = []; private shots: Actor[] = []; private shotTargets: Actor[] = []; private looks = new Map<number, Look>(); private blades: Actor[] = []; private cloths: Actor[] = []; private links: Actor[] = [];
  private me: Actor; private myShade: Actor; private aim: Actor; private bowl: Actor; private arrow: Actor; private lead: Actor; private words: Actor[] = [];
  private hp!: Actor; private coins!: Actor; private shown = -1; private dots: Actor[] = []; private strip: Actor[] = []; private stripKey = ''; private boss: { parts: Actor[]; fill: Actor } | null = null; private count!: Actor;
  private pads: Pad[] = []; private hold = new Map<number, number>(); private thumb: { id: number; x: number; y: number } | null = null; private dish: Actor; private knob: Actor;
  private bub: { back: Actor; text: Actor; t: number; who: () => { x: number; y: number } } | null = null; private line: { back: Actor; text: Actor; t: number } | null = null; private queue: T3[] = []; private quiet = 0; private field = -1; private toss = 0; private step = 0; private done = false; private pausing = false; private taught = 0; private tick = 0; private big: Actor | null = null; private lastTune = '';

  constructor(private ctx: Ctx, private trip: Trip) {
    const keep = (this.keep = load(ctx)), { world } = ctx, put = (n: string, w: number, h: number, layer: number): Actor => world.spawn({ x: 0, y: 0, image: pic(ctx, n), size: { width: w, height: h }, layer });
    this.sim = new Debt(trip.n, trip.terms, keep.gear, () => ctx.random.next(), { mode: trip.mode, learned: trip.mode === 'road' ? Math.max(trip.n, Math.min(14, keep.done)) : 14 });
    const g = sizeOf('ground-0'); this.ground = put('ground-' + this.sim.road.land, g.w, g.h, 0); this.around = ROUND.map(([dx, dy]) => { const a = put('ground-' + this.sim.road.land, g.w, g.h, 0); a.scaleX = dx ? -1 : 1; a.scaleY = dy ? -1 : 1; return a; }); this.wall = put('wall', 1680, 150, 2); this.myShade = put('shadow', 122, 48, 6); this.me = put('orin-stand', 160, 185, 20); this.aim = put('aim', 110, 50, 7); this.bowl = put('bowl', 110, 100, 20); this.arrow = put('arrow', 100, 90, 90); this.lead = put('mark-wall', 74, 74, 90); this.lead.visible = false;
    for (const k of this.sim.knives) { this.cloths[k.id] = put('cloth-wall', 34, 96, 30); this.blades[k.id] = put('knife', 78, 24, 30); }
    this.desk = new Desk(ctx, theme(), { move: 'move', ok: 'grab', back: 'put', shut: 'pause' }); this.base = this.desk.sheet(100); this.base.own = true;
    this.dish = put(plate(ctx, 'dish', 190, 190), 190, 190, 101); this.knob = put(plate(ctx, 'knob', 92, 92), 92, 92, 102); this.dish.visible = this.knob.visible = false; this.hud(); this.enter(); this.update(0);
    ctx.platform.event('level_start', { level: trip.n + 1, mode: trip.mode });
    const d = ctx.input.device, by = (t: T3, p: T3, k: T3): T3 => (d === 'touch' ? t : d === 'pad' ? p : k);
    if (trip.mode === 'road') { if (trip.n === 0 && keep.done === 0) { this.queue.push(by(W.tThrowT, W.tThrowP, W.tThrowK)); } if (trip.n === 1) { this.tip('dodge', W.tDodge); this.tip('flip', W.tFlip); } if (trip.n === RULE.interest) this.tip('interest', W.tInterest); if (trip.n === 5) this.tip('jump', W.tJump); if (trip.n === RULE.forgive) this.tip('forgive', W.tForgive); if (trip.n === RULE.tear) this.tip('tear', W.tTear); if (trip.n === 12) this.tip('bell', TERMN.bell.long); if (trip.n === RULE.move) this.tip('move', W.tMove); if (trip.n === RULE.chain) this.tip('chain', W.tChain); }
  }

  // What lies still on the glass.
  private hud(): void {
    const { base: s, ctx } = this, rect = (x: number, y: number, w: number, h: number, color: string, up: number): Actor => s.put(ctx.world.spawn({ x, y, shape: { kind: 'rect', width: w, height: h, color, radius: 3 }, layer: 100 + up }));
    s.plate('hint', -480, 316, 290, 70, 0); s.pic(pic(ctx, 'heart'), -596, 317, 46, 46, 3); rect(-462, 317, 210, 24, PAL.ink, 2); this.hp = rect(-462, 317, 202, 16, '#e0614e', 3);
    s.plate('hint', -245, 316, 160, 70, 0); s.pic(pic(ctx, 'coin'), -296, 317, 42, 42, 3); this.coins = s.text(-266, 317, '0', 32, { at: 'left' });
    for (let i = 0; i < 3 && this.trip.mode !== 'night'; i++) this.dots.push(s.put(ctx.world.spawn({ x: -590 + i * 26, y: 266, shape: { kind: 'circle', radius: 8, color: PAL.ink }, layer: 103 })));
    if (this.trip.mode === 'night') this.dots.push(s.text(-600, 262, '', 28, { at: 'left' }));
    s.button(588, 314, 84, 72, 'side', '', () => this.pause(), { icon: pic(ctx, 'pause') });
    ([[516, -238, 96], [348, -288, 64], [560, -66, 64]] as const).forEach(([x, y, r], i) => {
      const back = s.pic(plate(ctx, i ? 'round' : 'round-main', r * 2, r * 2), x, y, r * 2, r * 2, 1); back.alpha = 0.9; const face = i === 0 ? s.pic(pic(ctx, 'knife'), x, y + 16, 122, 38, 3) : i === 1 ? s.pic(pic(ctx, 'mark-wall'), x, y, 76, 76, 3) : s.pic(pic(ctx, 'orin-slip'), x, y + 2, 88, 101, 3); if (i === 0) face.angle = 28;
      const veil = s.put(ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: r - 8, color: PAL.ink }, layer: 104 })); veil.alpha = 0; this.pads.push({ x, y, r, back, face, veil, key: s.text(x + r * 0.7, y + r * 0.74, 'Z', 26, { outline: { color: PAL.sheet, width: 6 }, up: 6 }) });
    });
    this.count = s.text(516, -282, '6', 42, { up: 5 });
  }
  /** The terms that go along; the open one large and with its words. */
  private terms(): void {
    const { sim: s, ctx } = this, key = s.terms.join() + s.at + (s.foes.find((f) => f.boss)?.no ?? ''); if (key === this.stripKey) return; this.stripKey = key; for (const a of this.strip) a.kill(); this.strip = [];
    const no = s.foes.find((f) => f.boss)?.no, n = s.terms.length, wide = 268, small = 74, total = wide + (n - 1) * small; let x = 80 - total / 2; const put = (a: Actor): void => { this.strip.push(a); };
    s.terms.forEach((t, i) => { const on = i === s.at, w = on ? wide : small, cx = x + w / 2; x += w; put(ctx.world.spawn({ x: cx, y: 314, image: plate(ctx, on ? 'lit' : 'slot', w - 6, 74), size: { width: w - 6, height: 74 }, layer: 101 })); const m = ctx.world.spawn({ x: on ? cx - w / 2 + 42 : cx, y: 316, image: pic(ctx, 'mark-' + t), size: { width: 50, height: 50 }, layer: 103 }); put(m); if (on) { const l = ctx.world.spawn({ x: cx + 32, y: 316, text: { text: say(ctx, TERMN[t].short), size: 28, font: 'text', bold: true, color: PAL.ink }, layer: 103 }); if (l.width > 178) l.scaleX = l.scaleY = 178 / l.width; put(l); } if (no === t) { m.alpha = 0.35; const c = ctx.world.spawn({ x: m.x, y: 316, shape: { kind: 'rect', width: 58, height: 8, color: PAL.seal, radius: 3 }, layer: 104 }); c.angle = -35; put(c); } });
    this.pads[1].face.setImage(pic(ctx, 'mark-' + s.terms[(s.at + 1) % n])); for (const a of [this.pads[1].back, this.pads[1].face]) a.visible = n > 1;
  }
  /** A new clearing. */
  private enter(): void {
    const { sim: s, ctx } = this; this.field = s.field + s.li * 100; for (const a of this.rocks) a.kill(); this.dots.forEach((d, i) => { if (this.trip.mode !== 'night') d.alpha = i <= s.field ? 1 : 0.28; }); if (this.trip.mode === 'night') this.dots[0].setText(`${s.li + 1} li`.replace('li', say(ctx, ['li', '里', '里'])));
    this.ground.setImage(pic(ctx, 'ground-' + s.road.land)); for (const a of this.around) a.setImage(pic(ctx, 'ground-' + s.road.land)); this.wall.visible = s.road.wall; this.rocks = s.rocks.map((r) => { const n = r.kind === 'boat' ? 'boat' : 'rock-' + s.road.land, z = sizeOf(n), k = r.kind === 'boat' ? 1.1 : 0.92; return ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, n), size: { width: z.w * k, height: z.h * k }, layer: depth(r.y) }); });
    const boss = s.foes.find((f) => f.boss); if (boss && !this.boss) { const p = this.base, y = 250, back = p.put(ctx.world.spawn({ x: 80, y, shape: { kind: 'rect', width: 500, height: 24, color: PAL.ink, radius: 3 }, layer: 101 })), fill = p.put(ctx.world.spawn({ x: 80, y, shape: { kind: 'rect', width: 492, height: 16, color: '#e0614e', radius: 2 }, layer: 102 })), cuts = [-1, 1].map((q) => p.put(ctx.world.spawn({ x: 80 + q * 82, y, shape: { kind: 'rect', width: 5, height: 24, color: PAL.ink }, layer: 103 }))); this.boss = { parts: [back, fill, ...cuts], fill }; this.tip('boss', W.tBoss); this.tip('boss-' + boss.kind, boss.kind === 'king' ? W.tKing : boss.kind === 'ferry' ? W.tFerry : W.tClerk); if (boss.kind === 'clerk') this.speak(W.c1, () => this.foeAt(boss)); }
    if (s.foes.some((f) => f.big)) this.tip('big', W.tBig);
    const t = this.trip.mode === 'night' || s.field === 2 ? 'last' : 'road'; if (t !== this.lastTune) { this.lastTune = t; tune(ctx, this.keep.sound, t); }
  }
  private foeAt(f: Foe): { x: number; y: number } { return { x: X(f.x) - this.camX, y: Y(f.y) + (f.boss ? 200 : 96) }; }
  /** An advice that comes only once in a lifetime. */
  private tip(key: string, t: T3): void { if (this.keep.tips.includes(key)) return; this.keep.tips.push(key); store(this.ctx, this.keep); this.queue.push(t); }
  private speak(t: T3, who: () => { x: number; y: number }, n = ''): void { const { ctx } = this; this.bub?.back.kill(); this.bub?.text.kill(); const text = ctx.world.spawn({ x: 0, y: 0, text: { text: say(ctx, t, n), size: 26, font: 'text', bold: true, color: PAL.ink, width: 400 }, layer: 96 }), w = Math.round((text.width + 60) / 20) * 20, h = Math.round((text.height + 50) / 10) * 10; this.bub = { text, back: ctx.world.spawn({ x: 0, y: 0, image: plate(ctx, 'bubble', w, h), size: { width: w, height: h }, layer: 95 }), t: 3.4, who }; }

  update(dt: number): void {
    const { ctx, sim: s } = this;
    if (this.desk.stack.length > 1) { if (this.pausing && ctx.input.pressed('pause')) { this.desk.top!.back!(); return; } this.desk.update(dt); return; }
    if (ctx.input.pressed('pause') && !this.done) { this.pause(); return; }
    if (!this.done) {
      const h = this.hands(dt); s.step(Math.min(dt, 0.05), h); for (const n of s.news) this.told(n);
      if (s.field + s.li * 100 !== this.field) { hear(ctx, 'gate'); this.enter(); if (this.trip.mode === 'night' && s.li % 3 === 0) this.swap(); }
      if (s.over && !this.done) { this.done = true; ctx.time.after(s.over === 'won' ? 0.9 : 1.2, () => this.result()); }
    }
    this.draw(dt);
  }

  // Hands.
  private hands(dt: number): Hand {
    const { input } = this.ctx, v = input.stick('move'), h: Hand = { x: v.x, y: v.y, toss: input.down('grab'), flip: false, flipHeld: input.down('next'), dodge: input.pressed('put'), dodgeHeld: input.down('put') }; if (this.desk.update(dt, false)) return h;
    for (const f of input.pointers) {
      if (f.pressed) { const i = this.pads.findIndex((p) => Math.hypot(p.x - f.x, p.y - f.y) < p.r + 12); if (i >= 0) { this.hold.set(f.id, i); if (i === 0) h.toss = true; if (i === 2) h.dodge = true; } else if (!this.thumb && f.x < 230 && f.y < 250) this.thumb = { id: f.id, x: f.x, y: f.y }; }
      if (this.thumb?.id === f.id) { if (!f.down) this.thumb = null; else { const dx = f.x - this.thumb.x, dy = f.y - this.thumb.y, d = Math.hypot(dx, dy); if (d > 10) { h.x = dx / Math.max(60, d); h.y = dy / Math.max(60, d); } if (d > 78) { this.thumb.x = f.x - (dx / d) * 78; this.thumb.y = f.y - (dy / d) * 78; } this.knob.x = this.thumb.x + (dx / Math.max(1, d)) * Math.min(d, 60); this.knob.y = this.thumb.y + (dy / Math.max(1, d)) * Math.min(d, 60); this.dish.x = this.thumb.x; this.dish.y = this.thumb.y; } }
      const i = this.hold.get(f.id); if (!f.down) this.hold.delete(f.id); else if (i === 0) h.toss = true; else if (i === 1) h.flipHeld = true; else if (i === 2) h.dodgeHeld = true;
    }
    this.dish.visible = this.knob.visible = !!this.thumb; this.dish.alpha = 0.5; this.knob.alpha = 0.85; return h;
  }

  // Things that happened.
  private told(n: News): void {
    const { ctx, sim: s } = this, at = (): { x: number; y: number } => ({ x: this.me.x, y: this.me.y + 60 });
    if (n.k === 'throw') { hear(ctx, 'throw', 1, 0.95 + Math.random() * 0.1); this.toss = 0.22; if (this.trip.n === 0 && this.trip.mode === 'road' && this.taught === 0) { this.taught = 1; this.queue = [W.tOwes]; if (!this.keep.done) this.lead.visible = true; } if (s.inHand === 0 && s.knives.length > 7) { if (!this.keep.tips.includes('o3')) { this.keep.tips.push('o3'); this.speak(W.o3, at); } } }
    else if (n.k === 'bill') {
      const l = this.looks.get(n.id); if (l) l.pop = 0.25; hear(ctx, 'bill', 1, Math.min(1.6, 0.9 + n.foes * 0.09)); hear(ctx, 'home'); this.float(String(n.sum), n.x, n.y, 34 + Math.min(30, n.sum / 14), CLOTH[n.term]); this.flash('puff', n.x, n.y + 0.5, 150);
      if (n.half) this.float(say(ctx, W.half), n.x, n.y - 1, 26, PAL.wash); if (n.chain) this.float(say(ctx, W.chain, (1 + 0.2 * n.chain).toFixed(1)), n.x + 1, n.y + 0.7, 30, PAL.seal); if (n.foes >= 2) this.shout(say(ctx, W.bill, n.foes), n.foes); if (this.taught === 1) { this.taught = 2; this.lead.visible = false; this.queue = [W.tPaid]; this.tip('dodge', W.tDodge); }
      if (n.foes >= 4 && !this.keep.tips.includes('o2')) { this.keep.tips.push('o2'); this.speak(W.o2, at); }
    } else if (n.k === 'fall') { const r = this.flash('receipt', n.x, n.y + 0.6, 78, 0.9); void r.tween({ y: r.y + 120 }, 0.9, 'out'); this.pay(n.x, n.y, Math.min(5, Math.ceil(n.coins / 4))); if (n.kind === 'clerk') this.speak(W.c3, at); }
    else if (n.k === 'no') { const b = s.foes.find((f) => f.boss); hear(ctx, 'no'); if (b && b.page > 11.5) { hear(ctx, 'page'); this.speak(W.c2, () => this.foeAt(b), say(ctx, TERMN[n.term].short)); } else this.float(say(ctx, W.refuse), n.x, n.y + 1, 30, PAL.wash); }
    else if (n.k === 'late') { hear(ctx, 'late'); this.float(say(ctx, W.late), n.x, n.y + 0.6, 28, PAL.wash); this.tip('late', W.tLate); }
    else if (n.k === 'ouch') { hear(ctx, 'ouch'); this.flash('puff', s.me.x, s.me.y + 0.6, 110); if (this.trip.n > 0) this.tip('dodge', W.tDodge); }
    else if (n.k === 'jump') { hear(ctx, 'bead'); this.float('+1', n.x, n.y + 1, 32, PAL.seal); } else if (n.k === 'dodge') hear(ctx, 'dodge'); else if (n.k === 'flip') hear(ctx, 'flip'); else if (n.k === 'pick') hear(ctx, 'pick'); else if (n.k === 'catch') { hear(ctx, 'pick'); this.flash('puff', n.x, n.y, 100); }
    else if (n.k === 'empty') { hear(ctx, 'no', 0.6); if (!s.inHand) this.float(say(ctx, W.out), s.me.x, s.me.y + 1.2, 26, PAL.wash); } else if (n.k === 'spit') hear(ctx, 'spit'); else if (n.k === 'splash') { hear(ctx, 'splash'); this.flash('splash', n.x, n.y + 0.3, 150); } else if (n.k === 'seg') { hear(ctx, 'seg'); this.flash('puff', n.x, n.y + 1, 300); } else if (n.k === 'rub') hear(ctx, 'rub');
    else if (n.k === 'ring') { hear(ctx, 'ring'); const a = ctx.world.spawn({ x: X(s.me.x) - this.camX, y: Y(s.me.y), image: pic(ctx, 'chime'), size: { width: 420, height: 220 }, layer: 8 }); a.scaleX = a.scaleY = 0.3; void a.tween({ scaleX: 3, scaleY: 3, alpha: 0 }, 0.8, 'out').then(() => a.kill()); }
    else if (n.k === 'forgive') { hear(ctx, 'forgive'); this.flash('puff', n.x, n.y, 130); } else if (n.k === 'tear') { hear(ctx, 'tear'); for (let i = 0; i < 5; i++) { const r = this.flash('receipt', n.x + (i - 2) * 0.6, n.y + 0.5, 60, 1); void r.tween({ y: r.y + 70 + i * 14, angle: (i - 2) * 50 }, 1, 'out'); } } else if (n.k === 'tea') hear(ctx, 'tea'); else if (n.k === 'clear') { hear(ctx, 'stamp'); if (!s.over) this.tip('tea', W.tTea); } else if (n.k === 'cursed') { hear(ctx, 'stick'); this.tip('curse', W.tCurse); } else if (n.k === 'curse') hear(ctx, 'throw', 0.7, 0.7);
  }
  private flash(n: string, x: number, y: number, size: number, time = 0.36): Actor { const z = sizeOf(n), a = this.ctx.world.spawn({ x: X(x) - this.camX, y: Y(y), image: pic(this.ctx, n), size: { width: size, height: (size * z.h) / z.w }, layer: 70 }); a.scaleX = a.scaleY = 0.7; void a.tween({ scaleX: 1.1, scaleY: 1.1 }, time * 0.5, 'out').then(() => a.tween({ alpha: 0 }, time * 0.5)).then(() => a.kill()); return a; }
  private float(t: string, x: number, y: number, size: number, color: string): void { const a = this.ctx.world.spawn({ x: Math.max(-560, Math.min(560, X(x) - this.camX)), y: Math.min(210, Y(y) + 70), text: { text: t, size: Math.round(size), font: 'text', bold: true, color, outline: { color: PAL.sheet, width: 8 } }, layer: 92 }); void a.tween({ y: a.y + 54 }, 0.75, 'out').then(() => a.tween({ alpha: 0 }, 0.25)).then(() => a.kill()); }
  /** "Five on one bill": large, over the middle, replaced while it grows. */
  private shout(t: string, n: number): void { this.big?.kill(); const a = (this.big = this.ctx.world.spawn({ x: 0, y: 120, text: { text: t, size: 60 + Math.min(40, n * 6), font: 'title', color: PAL.seal, outline: { color: PAL.sheet, width: 14 } }, layer: 93 })); a.scaleX = a.scaleY = 0.6; void a.tween({ scaleX: 1, scaleY: 1 }, 0.16, 'back').then(() => this.ctx.time.wait(0.8)).then(() => a.alive ? a.tween({ alpha: 0, y: 150 }, 0.3) : undefined).then(() => a.kill()); }
  private pay(x: number, y: number, n: number): void { for (let i = 0; i < n; i++) { const a = this.ctx.world.spawn({ x: X(x) - this.camX + (i - n / 2) * 22, y: Y(y) + 20, image: pic(this.ctx, 'coin'), size: { width: 34, height: 34 }, layer: 94 }); void a.tween({ y: a.y + 40 + i * 8 }, 0.24, 'out').then(() => a.tween({ x: -296, y: 317 }, 0.45 + i * 0.07, 'in')).then(() => { a.kill(); if (!i) hear(this.ctx, 'coin'); }); } }

  // The picture of this moment.
  private draw(dt: number): void {
    const { sim: s, ctx } = this, { me } = s, now = ctx.time.now; this.tick += dt; this.camX += (Math.max(-86, Math.min(86, X(me.x) * 0.16)) - this.camX) * (dt ? 1 - Math.exp(-dt * 5) : 1); const cx = this.camX;
    this.ground.x = -cx; this.ground.y = -66; { const z = sizeOf('ground-0'); this.around.forEach((a, i) => { a.x = this.ground.x + ROUND[i][0] * (z.w - 2); a.y = this.ground.y + ROUND[i][1] * (z.h - 2); }); } this.wall.x = -cx; this.wall.y = Y(9.8) + 72; s.rocks.forEach((r, i) => { const a = this.rocks[i]; if (a) { a.x = X(r.x) - cx; a.y = Y(r.y) + (r.kind === 'boat' ? 6 : 30); } });
    this.pool(this.pools, s.pools, 'puddle', 300, 3, (a, p) => { a.x = X(p.x) - cx; a.y = Y(p.y) - 4; a.scaleX = (p.r * 2 * MX) / 262; a.scaleY = (p.r * 2 * MY) / 184; a.alpha = Math.min(1, p.t); });
    // Orin.
    const down = s.over === 'down', going = Math.hypot(me.x - (this.me.state.wx as number ?? me.x), me.y - (this.me.state.wy as number ?? me.y)) > 0.01 && dt > 0; this.me.state.wx = me.x; this.me.state.wy = me.y; this.step += going ? dt * 11 : 0; this.toss -= dt; const bob = going ? Math.abs(Math.sin(this.step)) * 7 : Math.sin(now * 2.4) * 1.5, px = X(me.x) - cx, py = Y(me.y);
    this.me.setImage(pic(ctx, down ? 'orin-sit' : me.dodge > 0 ? 'orin-slip' : this.toss > 0 ? 'orin-throw' : going && Math.sin(this.step * 2) > 0 ? 'orin-step' : 'orin-stand')); const face = me.dodge > 0 ? me.dx : me.lx; if (Math.abs(face) > 0.15) this.me.scaleX = Math.sign(face); this.me.x = px; this.me.y = py + 69 + bob; this.me.angle = me.dodge > 0 ? -14 * this.me.scaleX : 0; this.me.layer = depth(me.y); this.me.alpha = me.hurt > 0 && !down ? 0.55 : 1; this.myShade.x = px; this.myShade.y = py;
    const seen = new Set<number>(); let links = 0; for (const f of s.foes) { seen.add(f.id); this.foe(f, dt, cx, now); const w = f.twin > f.id ? undefined : f.twin ? s.foe(f.twin) : undefined; if (w) this.link(links++, f, w, cx); } for (let i = links; i < this.links.length; i++) this.links[i].visible = false;
    for (const [id, l] of this.looks) if (!seen.has(id)) { for (const a of [l.body, l.shade, l.back, l.fill, l.warn]) a.kill(); this.looks.delete(id); }
    this.hang(cx, now);
    this.pool(this.shots, s.shots, 'drop', 54, 72, (a, o) => { const n = o.kind === 'spit' ? 'drop' : o.kind === 'curse' ? 'mark-' + curseTerm(o.word!) : o.kind, u = o.t / o.T, z = sizeOf(n); a.setImage(pic(ctx, n)); a.scaleX = z.w / 54; a.scaleY = z.h / 54; if (o.kind === 'spit') { a.x = X(o.x + (o.tx - o.x) * u) - cx; a.y = Y(o.y + (o.ty - o.y) * u) + 60 * (1 - u) + Math.sin(u * Math.PI) * 120; a.angle = 0; } else { a.x = X(o.x) - cx; a.y = Y(o.y) + 34; a.angle = o.kind === 'oar' ? (Math.atan2(o.dy, o.dx) * 180) / Math.PI - 90 : o.kind === 'knife' ? now * 700 : o.kind === 'bead' ? now * 300 : 0; } });
    this.pool(this.shotTargets, s.shots.filter((o) => o.kind === 'spit'), 'ring', 200, 5, (a, o) => { a.x = X(o.tx) - cx; a.y = Y(o.ty); a.scaleX = (1.15 * 2 * MX) / 190; a.scaleY = (1.15 * 2 * MY) / 84; a.alpha = 0.4 + 0.6 * (o.t / o.T); });
    this.pool(this.words, s.curses, 'mark-wall', 48, 80, (a, c) => { const i = s.curses.indexOf(c); a.setImage(pic(ctx, 'mark-' + curseTerm(c.word))); a.x = px + (i - (s.curses.length - 1) / 2) * 50; a.y = py + 190; a.scaleX = a.scaleY = c.age > 8.5 ? 0.8 : 1; });
    const t = s.over ? null : s.aim(); this.aim.visible = !!t; if (t) { this.aim.x = X(t.x) - cx; this.aim.y = Y(t.y); this.aim.scaleX = this.aim.scaleY = t.r * 1.9; } this.bowl.visible = !!s.tea; if (s.tea) { this.bowl.x = X(s.tea.x) - cx; this.bowl.y = Y(s.tea.y) + 36 + Math.sin(now * 3) * 4; }
    this.arrow.visible = s.clear && !this.done; this.arrow.x = 540 + Math.sin(now * 5) * 12; this.arrow.y = 60; if (this.lead.visible) { const h = s.foes.find((f) => s.on(f).length) ?? s.foes[0]; this.lead.x = X(h?.x ?? 9) - cx; this.lead.y = Y(9.8) + 26 + Math.abs(Math.sin(now * 4)) * 16; }
    this.glass(dt); this.talk(dt);
  }
  private pool<T>(have: Actor[], want: readonly T[], image: string, size: number, layer: number, set: (a: Actor, o: T) => void): void { const z = sizeOf(image); while (have.length < want.length) have.push(this.ctx.world.spawn({ x: 0, y: 0, image: pic(this.ctx, image), size: { width: size, height: (size * z.h) / z.w }, layer })); have.forEach((a, i) => { const o = want[i]; a.visible = o !== undefined; if (o !== undefined) set(a, o); }); }
  /** What binds two shades together. */
  private link(i: number, a: Foe, b: Foe, cx: number): void { const l = (this.links[i] ??= this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 100, height: 5, color: PAL.wash, radius: 2 }, layer: 18 })), x = X(a.x), y = Y(a.y), u = X(b.x), v = Y(b.y); l.visible = true; l.x = (x + u) / 2 - cx; l.y = (y + v) / 2 + 30; l.scaleX = Math.hypot(u - x, v - y) / 100; l.angle = (Math.atan2(v - y, u - x) * 180) / Math.PI; l.alpha = 0.7; }
  private foe(f: Foe, dt: number, cx: number, now: number): void {
    const { ctx } = this, z = sizeOf(f.kind), k = SIZE[f.kind] * (f.big ? 1.5 : 1), h = z.h * k; let l = this.looks.get(f.id);
    if (!l) { const put = (n: string, w: number, q: number, layer: number): Actor => ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, n), size: { width: w, height: q }, layer }), bar = f.big ? 96 : 60, rect = (w: number, q: number, color: string, layer: number): Actor => ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: w, height: q, color, radius: 2 }, layer }); l = { body: put(f.kind, z.w * k, h, 20), shade: put('shadow', 100, 40, 6), back: rect(bar + 6, 13, PAL.ink, 66), fill: rect(bar, 7, '#e0614e', 67), warn: put('warn', 30, 48, 68), step: f.id, pop: 0 }; this.looks.set(f.id, l); }
    const b = l.body, x = X(f.x) - cx, floor = Y(f.y), fly = f.kind === 'crow' && f.state !== 'rest' ? 44 + Math.sin(now * 6 + f.id) * 7 : f.state === 'fly' ? Math.sin(Math.max(0, 1 - f.t / 1.1) * Math.PI) * 130 : 0, still = f.still > 0.12 || f.state === 'stun', up = f.state === 'wind' || f.state === 'act'; l.step += dt * (still ? 0 : f.state === 'act' ? 16 : 9); l.pop -= dt;
    if (f.state === 'wind' && !l.warn.visible) hear(ctx, 'wind'); b.setImage(pic(ctx, f.kind + (up ? '-up' : ''))); const base = f.boss ? 122 * k : 62 * k; b.x = x; b.y = floor + base + fly + (still ? 0 : Math.abs(Math.sin(l.step)) * 7); b.layer = depth(f.y); if (Math.abs(f.lx) > 0.12) b.scaleX = Math.sign(f.lx) * (f.kind === 'ferry' ? 1 : 1); b.scaleY = f.state === 'come' ? Math.max(0.1, 1 - Math.max(0, f.t) * 1.4) : l.pop > 0 ? 0.8 + Math.abs(l.pop - 0.12) : 1; b.angle = f.state === 'stun' ? Math.sin(now * 5) * 8 : f.state === 'act' && !f.boss ? -8 * Math.sign(f.lx || 1) : 0; b.alpha = f.friend > 0 ? 0.65 : 1;
    l.shade.x = x; l.shade.y = floor; l.shade.scaleX = f.r * 2.5; l.shade.scaleY = f.r * 2; const top = floor + base + h * 0.44 + fly; l.warn.visible = f.state === 'wind' || f.state === 'stun'; l.warn.setImage(pic(ctx, f.state === 'stun' ? 'dizzy' : 'warn')); l.warn.scaleX = f.state === 'stun' ? 2.4 : 1; l.warn.scaleY = f.state === 'stun' ? 0.7 : 1; l.warn.x = x; l.warn.y = Math.min(top + 14, 262);
    const show = !f.boss && f.hp < f.max && f.state !== 'come', w = f.hp / f.max; l.back.visible = l.fill.visible = show; if (show) { const n = l.fill.width; l.back.x = x; l.back.y = l.fill.y = floor - 16; l.fill.scaleX = Math.max(0.03, w); l.fill.x = x - (n * (1 - w)) / 2; }
    if (f.boss && this.boss) { const q = Math.max(0.004, w); this.boss.fill.scaleX = q; this.boss.fill.x = 80 - 246 * (1 - q); for (const p of this.boss.parts) p.visible = true; }
  }
  /** Knives wherever they are, and the cloths that say how much is owed. */
  private hang(cx: number, now: number): void {
    const { sim: s, ctx } = this, groups = new Map<number, Knife[]>(); for (const k of s.knives) if (k.state === 'on') groups.set(k.on, [...(groups.get(k.on) ?? []), k]);
    for (const k of s.knives) {
      const a = this.blades[k.id], c = this.cloths[k.id], hide = k.state === 'hand' || k.state === 'lent'; a.visible = !hide; c.visible = k.state === 'on' || k.state === 'fly' || k.state === 'ground'; if (hide) continue; const last = k.state === 'on' && k.age > LATE - 2; c.setImage(pic(ctx, last || k.state === 'ground' ? 'cloth-late' : 'cloth-' + k.term));
      if (k.state === 'on') {
        const f = s.foe(k.on); if (!f) { a.visible = c.visible = false; continue; } const g = groups.get(k.on)!, i = g.indexOf(k), n = g.length, wide = (f.boss ? 190 : f.big ? 120 : 66) * 1, x = X(f.x) - cx + (n > 1 ? (i / (n - 1) - 0.5) * Math.min(wide, (n - 1) * 30) : 0), fly = f.kind === 'crow' && f.state !== 'rest' ? 44 : 0, y = Y(f.y) + (f.boss ? 128 : f.big ? 96 : 64) + fly + (i % 2) * 10, len = 0.5 + 0.55 * Math.min(1, k.age / 10);
        a.x = x; a.y = y + 12; a.angle = -72; a.scaleX = a.scaleY = 0.72; a.layer = depth(f.y) + 0.6; c.layer = depth(f.y) + 0.8; c.scaleX = 0.9; c.scaleY = len; c.x = x; c.y = y + 14 - 46 * len; c.angle = Math.sin(now * 3 + k.id) * 5; c.alpha = 1;
      } else if (k.state === 'fly') { const f = s.foe(k.on), d = f ? Math.atan2(Y(f.y) - Y(k.y), X(f.x) - X(k.x)) : 0; a.x = X(k.x) - cx; a.y = Y(k.y) + 50; a.angle = (d * 180) / Math.PI; a.scaleX = a.scaleY = 1; a.layer = c.layer = 73; c.x = a.x - Math.cos(d) * 44; c.y = a.y - Math.sin(d) * 44; c.angle = (d * 180) / Math.PI + 90; c.scaleX = 0.7; c.scaleY = 0.5; c.alpha = 1; }
      else if (k.state === 'back') { const u = Math.min(1, k.t / 0.35), x0 = X(k.x), y0 = Y(k.y) + 50, x1 = X(s.me.x), y1 = Y(s.me.y) + 50; a.x = x0 + (x1 - x0) * u - cx; a.y = y0 + (y1 - y0) * u + Math.sin(u * Math.PI) * 90; a.angle = u * 540; a.scaleX = a.scaleY = 1; a.layer = 74; }
      else { a.x = X(k.x) - cx; a.y = Y(k.y) + 8 + Math.abs(Math.sin(now * 3 + k.id)) * 6; a.angle = -30; a.scaleX = a.scaleY = 1.1; a.layer = depth(k.y); c.layer = depth(k.y) - 0.2; c.x = a.x - 26; c.y = a.y + 6; c.angle = 80; c.scaleX = 0.8; c.scaleY = 0.5; c.alpha = 0.9; }
    }
  }
  private glass(dt: number): void {
    const { sim: s, ctx } = this, f = Math.max(0.004, s.me.hp / s.me.max); this.hp.scaleX += (f - this.hp.scaleX) * Math.min(1, dt * 10 + 0.02); this.hp.x = -462 - 101 * (1 - this.hp.scaleX); if (s.coins !== this.shown) { this.shown = s.coins; this.coins.setText(String(s.coins)); } this.terms(); const d = ctx.input.device, names = d === 'pad' ? ['A', 'X', 'B'] : ['Z', 'X', 'C'];
    this.pads.forEach((p, i) => { p.key.visible = d !== 'touch' && (i !== 1 || s.terms.length > 1); if (p.key.state.t !== names[i]) { p.key.state.t = names[i]; p.key.setText(names[i]); } }); const n = String(s.inHand); if (this.count.state.t !== n) { this.count.state.t = n; this.count.setText(n); } this.pads[0].face.alpha = s.inHand ? 1 : 0.25; const w = Math.max(0, s.me.wait) / 1.2; this.pads[2].veil.alpha = w > 0.02 ? 0.3 : 0; this.pads[2].veil.scaleX = this.pads[2].veil.scaleY = Math.max(0.05, w);
    if (this.boss && !s.foes.some((q) => q.boss)) for (const p of this.boss.parts) p.visible = false;
  }
  private talk(dt: number): void {
    const { ctx } = this; if (this.bub) { const b = this.bub; b.t -= dt; const p = b.who(), w = b.back.width; b.back.x = Math.max(-630 + w / 2, Math.min(630 - w / 2, p.x)); b.back.y = Math.min(200, p.y + 40 + b.back.height / 2); b.text.x = b.back.x; b.text.y = b.back.y + 6; if (b.t <= 0) { b.back.kill(); b.text.kill(); this.bub = null; } }
    this.quiet -= dt; if (this.line) { const l = this.line; l.t -= dt; const a = Math.min(1, Math.max(0, l.t * 3)); l.back.alpha = l.text.alpha = a; if (l.t <= 0) { l.back.kill(); l.text.kill(); this.line = null; this.quiet = 0.4; } else if (this.queue.length && l.t > 0.4 && this.queue[0] !== W.tThrowT && l.t < 1.2) l.t = 0.4; }
    else if (this.queue.length && this.quiet <= 0 && !this.done) { const t = say(ctx, this.queue.shift()!), text = ctx.world.spawn({ x: -160, y: 0, text: { text: t, size: 29, font: 'text', bold: true, color: PAL.ink, width: 760 }, layer: 116 }), h = Math.max(74, Math.round((text.height + 40) / 10) * 10), w = Math.round((text.width + 70) / 20) * 20, y = -340 + h / 2; text.y = y + 1; this.line = { back: ctx.world.spawn({ x: -160, y, image: plate(ctx, 'hint', w, h), size: { width: w, height: h }, layer: 115 }), text, t: 2.6 + t.length * (/[a-z]/.test(t) ? 0.045 : 0.1) }; }
  }

  /** On the night road, every three li: one of three terms for one of one's own. */
  private swap(): void {
    const { ctx, sim: s } = this, w = this.desk.over(PAL.ink, 0.5), rest = known(14).filter((t) => !s.terms.includes(t)), offer: Term[] = []; while (offer.length < 3 && rest.length) offer.push(rest.splice(Math.floor(ctx.random.next() * rest.length), 1)[0]); let want: Term | null = null; w.back = () => w.close(); w.plate('paper', 0, 0, 940, 560); w.text(0, 214, say(ctx, W.swap), 42, { font: 'title' }); w.text(0, 160, say(ctx, W.swapD), 28); const frames: Actor[] = [];
    offer.forEach((t, i) => { const x = (i - 1) * 286, parts = [w.plate('slot', x, 78, 270, 90, 2), w.pic(pic(ctx, 'mark-' + t), x - 90, 80, 58, 58, 4)], l = w.text(x + 30, 80, say(ctx, TERMN[t].short), 27); if (l.width > 170) l.scaleX = l.scaleY = 170 / l.width; const f = w.plate('lit', x, 78, 270, 90, 3); f.visible = false; frames.push(f); w.hot(x, 78, 270, 90, [...parts, l, f], () => { want = t; frames.forEach((q, j) => { q.visible = j === i; }); }); });
    s.terms.forEach((t, i) => { const x = (i - (s.terms.length - 1) / 2) * 216, parts = [w.plate('side', x, -64, 204, 90, 2), w.pic(pic(ctx, 'mark-' + t), x - 64, -62, 54, 54, 4)], l = w.text(x + 26, -62, say(ctx, TERMN[t].short), 25); if (l.width > 122) l.scaleX = l.scaleY = 122 / l.width; w.hot(x, -64, 204, 90, [...parts, l], () => { if (!want) { hear(ctx, 'no'); return; } s.terms[i] = want; s.at = i; hear(ctx, 'page'); w.close(); }); }); w.button(0, -196, 280, 84, 'main', say(ctx, W.keep), () => w.close(), { size: 32, color: PAL.sheet });
  }

  // The end of the road.
  private result(): void {
    const { ctx, sim: s, keep, trip } = this, won = s.over === 'won', n = trip.n, night = trip.mode === 'night', road = ROADS[n], gain = night ? Math.round(s.coins * 0.5) : won ? Math.round((s.coins + road.fee) * (trip.mode === 'old' ? 0.5 : 1)) : Math.round(s.coins * 0.7), before = keep.stamps[n]; let fresh = false, last = false; keep.coins += gain; keep.bill = Math.max(keep.bill, s.most);
    if (night) keep.li = Math.max(keep.li, s.li + (s.clear ? 1 : 0)); else if (won) { if (trip.mode === 'road') { keep.stamps[n] |= 1 | (s.most >= road.big ? 2 : 0) | (s.bad === 0 ? 4 : 0); if (keep.done === n) { keep.done = n + 1; fresh = true; last = n === 14; } } else keep.old = Math.max(keep.old, 15 - n); }
    store(ctx, keep); ctx.platform.event(won ? 'level_complete' : 'level_fail', { level: n + 1, mode: trip.mode, seconds: Math.round(s.time), bill: s.most }); hear(ctx, won || night ? 'done' : 'fail'); tune(ctx, keep.sound, 'stall');
    const w = this.desk.over(PAL.ink, 0.5), got = known(n + 1).filter((t) => !known(n).includes(t))[0] as Term | undefined, rule: Record<number, T3> = { 3: W.tInterest, 8: W.tForgive, 11: W.tTear, 13: W.tMove, 14: W.tChain }, neu = fresh && !last && (got || rule[n + 1]); w.plate('paper', 0, 0, 1120, 650); w.text(0, 262, night ? say(ctx, W.night) : say(ctx, PLACE[n]), 48, { font: 'title' }); const say1 = w.text(0, 196, say(ctx, night ? W.nightEnd : won ? W.won : W.lost, night ? s.li + (s.clear ? 1 : 0) : won ? s.most : gain), 31); if (say1.width > 980) say1.scaleX = say1.scaleY = 980 / say1.width;
    const left = -290; w.pic(pic(ctx, won || night ? 'orin-stand' : 'orin-sit'), left - 140, 60, 156, 180, 3); w.pic(pic(ctx, 'coin'), left - 10, 90, 60, 60, 4); w.text(left + 34, 91, '+' + gain, 46, { at: 'left' }); w.text(left + 34, 40, `= ${keep.coins}`, 30, { at: 'left', color: PAL.wash });
    if (night) { w.text(250, 90, say(ctx, W.best, keep.li), 32); w.text(250, 36, say(ctx, W.bestBill, keep.bill), 30); }
    else if (trip.mode === 'road') ([[W.stampRoad, 1], [say(ctx, W.stampBig, road.big), 2], [W.stampClean, 4]] as const).forEach(([t, bit], i) => { const y = 116 - i * 70, has = (keep.stamps[n] & bit) > 0, now = (won ? keep.stamps[n] : before) & bit; const a = w.pic(pic(ctx, has ? 'stamp' : 'stamp-no'), 90, y, 60, 60, 4); if (now && !(before & bit)) { a.scaleX = a.scaleY = 1.8; a.alpha = 0; ctx.time.after(0.5 + i * 0.35, () => { if (a.alive) { a.alpha = 1; void a.tween({ scaleX: 1, scaleY: 1 }, 0.14, 'in'); hear(ctx, 'stamp'); } }); } const l = w.text(134, y, typeof t === 'string' ? t : say(ctx, t), 28, { at: 'left', color: has ? PAL.ink : PAL.wash }); if (l.width > 380) { l.scaleX = l.scaleY = 380 / l.width; l.x = 134 + 190; } });
    if (neu) { w.plate('lit', 0, -118, 1000, 104, 2); w.text(-484, -116, say(ctx, W.fresh), 34, { at: 'left', font: 'title', color: PAL.seal }); if (got) w.pic(pic(ctx, 'mark-' + got), -336, -116, 66, 66, 4); const t = w.text(80, -116, got ? `${say(ctx, TERMN[got].short)}  ${say(ctx, TERMN[got].long)}` : say(ctx, rule[n + 1]), 27, { width: 750 }); if (t.height > 84) t.scaleX = t.scaleY = 84 / t.height; }
    const rich = affordable(keep), row: [string, string, () => void][] = [['side', say(ctx, W.map), () => ctx.goto('map')], [rich ? 'lit' : 'side', say(ctx, W.shop), () => ctx.goto('shop')]]; if (won && trip.mode === 'road' && !last) row.push(['side', say(ctx, W.again), () => ctx.goto('map', n)]); row.push(['main', last ? say(ctx, W.ok) : won && trip.mode === 'road' ? say(ctx, W.next) : say(ctx, W.again), () => { if (last) ctx.goto('end'); else if (won && trip.mode === 'road' && n < 14) ctx.goto('map', Math.min(keep.done, n + 1)); else if (won) ctx.goto('map'); else ctx.goto('play', { ...trip, terms: night ? trip.terms : trip.terms }); }]);
    row.forEach(([kind, t, fn], i) => w.button((i - (row.length - 1) / 2) * 262, -250, 246, 88, kind, t, fn, { size: 30, color: kind === 'main' ? PAL.sheet : PAL.ink })); w.first = row.length - 1;
  }
  private pause(): void {
    const { ctx, keep } = this; if (this.done || this.pausing) return; this.pausing = true; const s = this.desk.over(PAL.ink, 0.5), shut = (): void => { this.pausing = false; ctx.platform.mayLeave(false); s.close(); }; ctx.platform.mayLeave(true); s.back = shut; s.plate('paper', 0, 0, 760, 500); s.text(0, 184, say(ctx, W.rest), 46, { font: 'title' }); s.button(0, 92, 420, 92, 'main', say(ctx, W.resume), shut, { size: 36, color: PAL.sheet });
    const label = (): string => `${say(ctx, W.music)}  ${say(ctx, keep.sound ? W.on : W.off)}`, b = s.button(-172, -20, 320, 84, 'side', label(), () => { keep.sound = !keep.sound; store(ctx, keep); tune(ctx, keep.sound, this.lastTune as 'road'); b.parts[1].setText(label()); }, { size: 29 }); s.button(172, -20, 320, 84, 'side', say(ctx, W.help), () => helpSheet(this.desk, ctx), { size: 29 }); s.button(0, -128, 420, 84, 'side', say(ctx, W.leave), () => ctx.goto('map'), { size: 29 });
  }
}
export function helpSheet(desk: Desk, ctx: Ctx): void {
  const s = desk.over(PAL.ink, 0.5), ts = HELP.map((l) => s.text(-520, 0, say(ctx, l), 27, { width: 1040, at: 'left', align: 'left' })), total = ts.reduce((a, t) => a + t.height + 16, 0), k = Math.min(1, 440 / total); let y = 212; s.back = () => s.close(); s.plate('paper', 0, 0, 1180, 680); s.text(0, 268, say(ctx, W.help), 44, { font: 'title' }); for (const t of ts) { t.scaleX = t.scaleY = k; t.x = -520 + (t.width * k) / 2; t.y = y - (t.height * k) / 2; y -= (t.height + 16) * k; } s.button(0, -276, 260, 84, 'main', say(ctx, W.ok), () => s.close(), { size: 32, color: PAL.sheet });
}
