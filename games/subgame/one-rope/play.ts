// In the tower: one day of the year, the long day of requests, or the empty tower where anything may ring.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { Ringer, Tower } from './bells';
import { DAYS, crowd, visitor } from './days';
import { Beat, helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { has, keep, lights, memory, type Memory } from './store';
import { Panel } from './ui';
import { FLOOR, HANG, View } from './view';
import { TEXT, langOf, pick, type Words } from './words';

export type Setup = { day: number } | { kind: 'long' } | { kind: 'free' };
interface Call { set: number[]; dove: number | null; until: number; wait: number; done: boolean; x: number; who: number; parts: Panel; person: Actor; board: Actor; icons: Actor[]; stars: Actor[]; bar: Actor | null; hurry: boolean }
const GRAB = 0.4, SIDES = 306;
export class Play {
  private ctx: Ctx;
  private setup: Setup;
  private w: Words;
  private mem: Memory;
  private tower = new Tower();
  private view: View;
  private hud: Panel;
  private strip: Panel | null = null;
  private over: Panel | null = null;
  private calls: Call[] = [];
  private at = -1;
  private since = -99;
  /** The snow on the rope, or a dove that has not landed yet: nothing counts until then. */
  private block: 'snow' | 'dove' | null = null;
  private snow: Actor[] = [];
  private pulls = 0;
  private startled = 0;
  private begun = false;
  private clock = 0;
  private done = false;
  private down = -1;
  private stick = 0;
  private fuse: Actor | null = null;
  private spark: Actor | null = null;
  private knock = new Ringer();
  private knocks = false;
  private couple: Actor | null = null;
  private came = 0;
  private served = 0;
  private lost = 0;
  private count: Actor | null = null;
  private left: Actor[] = [];
  private hinted = new Set<string>();
  private bad = 0;
  constructor(ctx: Ctx, setup: Setup) {
    this.ctx = ctx; this.setup = setup; this.w = TEXT[langOf(ctx)]; this.mem = memory(ctx); const { w, mem } = this, i = this.day, d = DAYS[i], long = 'kind' in setup && setup.kind === 'long', free = 'kind' in setup && setup.kind === 'free';
    this.view = new View(ctx, this.tower, d ? d.look : long ? 'evening' : 'night'); prepare(ctx, ['fuse', 'spark', 'hand', ...[0, 1, 2, 3, 4].flatMap((n) => [`person${n}`, `person${n}-glad`, `sign${n}`])]);
    this.tower.bells[2].v = 0.35; const h = (this.hud = new Panel(ctx, 40, 0.15)); h.button(SIDES, 588, 82, 78, 'side', () => this.pause()); for (const s of [-1, 1]) h.keep(ctx.world.spawn({ x: SIDES + s * 11, y: 590, shape: { kind: 'rect', width: 10, height: 34, color: PAL.ink }, layer: 46 }));
    ctx.audio.loop('wind', { volume: 0.25 }); ctx.platform.mayLeave(false); ctx.platform.event('level_start', { level: i + 1, long, free });
    if (d) {
      mem.tries[i] = (mem.tries[i] ?? 0) + 1; keep(ctx); this.fuse = h.keep(ctx.world.spawn({ x: 0, y: 606, image: 'fuse', size: { width: 560, height: 24 }, layer: 41 })); this.spark = h.keep(ctx.world.spawn({ x: 0, y: 606, image: 'spark', size: { width: 54, height: 54 }, layer: 43 }));
      const q = h.picture(-340 + 560 * 0.25, 606, 'star', 40, 40, 1.5); q.alpha = 1; this.burn(1);
      d.calls.forEach((c, k) => this.add(c, d.doves?.[k] ?? null, 0, (k - (d.calls.length - 1) / 2) * Math.min(224, 660 / d.calls.length)));
      if (d.wait) { prepare(ctx, ['couple']); this.couple = ctx.world.spawn({ x: -430, y: -582, image: 'couple', layer: 5.5 }); }
      this.knocks = mem.tries[i] > 3 && !((mem.windows[i] ?? 0) & 1); this.card(`${w.day(i + 1)}  ${w.names[i]}`, i === 0 && !mem.windows[0] ? pick(ctx, w.tipPull) : w.intro[i]);
      if (i === 0 && !mem.windows[0]) this.teach(); else if (i === 1 && !mem.windows[1]) ctx.time.after(3.8, () => this.say(w.tipHold, 5)); else if (i === 2 && !mem.windows[2]) ctx.time.after(3.8, () => this.say(w.tipBoard, 5));
      else if (this.knocks) ctx.time.after(3.8, () => this.say(w.tipKnock, 5)); else if ((mem.tries[i] ?? 0) === 2) ctx.time.after(3.8, () => this.say(w.tipSlow, 4));
      this.choose(0);
    } else if (long) {
      h.plate(-250, 588, 180, 82, 'note'); this.count = h.text(-250, 589, '0', 50, { color: PAL.red, font: 'title' }); for (let k = 0; k < 3; k++) this.left.push(h.picture(90 + k * 62, 588, 'person2-glad', 54, 76));
      this.card(w.long, w.longLine); this.fill(); this.choose(0); this.begun = true;
    } else { this.view.set = [0, 1, 2, 3, 4]; this.begun = true; this.card(w.free, w.freeLine); this.freeButtons(); }
  }
  private get day(): number { return 'day' in this.setup ? this.setup.day : -1; }
  // ───────── People and boards ─────────
  private add(set: number[], dove: number | null, wait: number, x: number): void {
    const { ctx } = this, k = Math.max(2, set.length), who = this.came++ % 5, p = new Panel(ctx, 3, 0), y = -574; prepare(ctx, [`board${k}`, `board${k}-on`, `board${k}-done`]);
    const person = p.picture(x, y, `person${who}`, 80, 112, 1.5), board = p.picture(x, y + 90, `board${k}`, 26 + k * 48, 132, 1), at = (j: number): number => (j - (set.length - 1) / 2) * 48, icons = set.map((n, j) => p.picture(x + at(j), y + 104, `sign${n}`, 54, 54, 2)), stars = set.map((_, j) => { const a = p.picture(x + at(j) + 17, y + 130, 'star', 34, 34, 3); a.alpha = 0; return a; });
    let bar: Actor | null = null; if (wait) { p.keep(ctx.world.spawn({ x, y: y - 48, shape: { kind: 'rect', width: 116, height: 22, color: PAL.ink }, layer: 6 })); bar = p.keep(ctx.world.spawn({ x, y: y - 48, shape: { kind: 'rect', width: 106, height: 12, color: PAL.gold }, layer: 7 })); }
    const c: Call = { set, dove, until: this.clock + wait, wait, done: false, x, who, parts: p, person, board, icons, stars, bar, hurry: false }; this.calls.push(c);
    for (const a of p.all) { const to = a.y; a.y -= 220; void a.tween({ y: to }, 0.5 + (this.calls.length - 1) * 0.12, 'out'); }
  }
  private boardOf(c: Call): string { const k = Math.max(2, c.set.length); return `board${k}${c.done ? '-done' : this.calls[this.at] === c ? '-on' : ''}`; }
  /** The board that is rung for now. */
  private choose(i: number): void {
    const c = this.calls[i]; if (!c || c.done || i === this.at) return;
    this.at = i; this.since = this.tower.time; this.view.set = c.set; this.calls.forEach((q) => { const on = q === c, s = on ? 1.16 : 1, base = -574; q.board.setImage(this.boardOf(q)); const all = [q.board, ...q.icons, ...q.stars]; for (const a of all) { a.scaleX = a.scaleY = s; } q.board.y = base + 90 + (on ? 10 : 0); q.icons.forEach((a, j) => { a.x = q.x + (j - (q.set.length - 1) / 2) * 48 * s; a.y = base + 104 + (on ? 12 : 0); a.alpha = on || q.done ? 1 : 0.75; }); q.stars.forEach((a, j) => { a.x = q.icons[j].x + 17 * s; a.y = q.icons[j].y + 26 * s; }); });
    this.tower.doves.clear(); this.view.dove(c.dove); if (c.dove !== null) { if (this.block !== 'snow') this.block = 'dove'; } else if (this.block === 'dove') this.block = null;
  }
  private step(by: number): void { if (DAYS[this.day]?.fixed) return; const n = this.calls.length; for (let k = 1; k <= n; k++) { const j = (this.at + by * k + n * k) % n; if (!this.calls[j].done) { if (j !== this.at) { hear(this.ctx, 'tap', { volume: 0.5 }); this.choose(j); } return; } } }
  private boardAt(x: number, y: number): number { if (y > -376 || y < -640) return -1; let best = -1, far = 92; this.calls.forEach((c, i) => { const d = Math.abs(c.x - x); if (!c.done && d < far) { far = d; best = i; } }); return best; }
  private rung(): void {
    const { ctx, view } = this, c = this.calls[this.at], d = DAYS[this.day]; c.done = true; c.person.setImage(`person${c.who}-glad`); c.board.setImage(this.boardOf(c)); c.stars.forEach((a) => { a.alpha = 1; }); view.cheer(); view.confetti(c.x, -420); this.block = null; hear(ctx, 'window', { volume: 0.7 }); this.bad = 0;
    for (const m of [0, 1, 2]) view.masters[m].setImage(`master${m}-glad`); ctx.time.after(1.6, () => { if (!this.done) for (const m of [0, 1, 2]) view.masters[m].setImage(`master${m}`); });
    if (d) {
      if (d.snow && this.calls.some((q) => !q.done)) { this.block = 'snow'; this.frost(); this.say(this.w.tipSnow, 6); }
      if (this.calls.every((q) => q.done)) { this.finish(true); return; }
      const next = this.calls.findIndex((q) => !q.done); this.choose(next);
    } else {
      this.served++; this.count?.setText(String(this.served)); this.at = -1; this.away(c); this.fill(); this.pickNext();
    }
  }
  private away(c: Call): void { const i = this.calls.indexOf(c); if (i >= 0) this.calls.splice(i, 1); for (const a of c.parts.all) void a.tween({ y: a.y - 260, alpha: 0 }, 0.8, 'in'); this.ctx.time.after(0.85, () => c.parts.close()); }
  private pickNext(): void { let k = -1; this.calls.forEach((c, i) => { if (k < 0 || c.until < this.calls[k].until) k = i; }); this.at = -1; if (k >= 0) this.choose(k); else this.view.set = []; }
  /** The long day: free places in the street are taken again. */
  private fill(): void {
    const most = crowd(this.came), places = [-255, -85, 85, 255]; while (this.calls.length < most) { const x = [...places].sort((a, b) => Math.abs(a) - Math.abs(b)).find((q) => !this.calls.some((c) => c.x === q)); if (x === undefined) return; const v = visitor(this.came, () => this.ctx.random.next()); this.add(v.set, null, v.wait, x); }
  }
  private frost(): void { for (let k = 0; k < 7; k++) { const a = this.ctx.world.spawn({ x: (k % 2 ? 7 : -7), y: 380 - k * 92, shape: { kind: 'circle', radius: 15 + (k % 3) * 3, color: '#ffffff' }, layer: -6.9 }); this.snow.push(a); a.alpha = 0; void a.tween({ alpha: 1 }, 0.6); } }
  // ───────── Words on the picture ─────────
  private card(big: string, small: string): void {
    const p = new Panel(this.ctx, 45, 0), b = p.text(0, 408, small, 30, { color: PAL.ink, width: 590 }), h = b.height, a = p.text(0, 408 + h / 2 + 40, big, 48, { color: PAL.red, font: 'title', fit: 590 }); p.plate(0, 408 + 30, Math.max(a.width, b.width, 420) + 56, h + 132, 'note');
    for (const q of p.all) { q.alpha = 0; void q.tween({ alpha: 1 }, 0.25); }
    this.ctx.time.after(3.1, () => { for (const q of p.all) void q.tween({ alpha: 0 }, 0.35); this.ctx.time.after(0.4, () => p.close()); });
  }
  private say(text: string, seconds = 4): void {
    if (this.done) return; this.strip?.close(); const p = (this.strip = new Panel(this.ctx, 42, 0)), t = p.text(0, 490, pick(this.ctx, text), 31, { color: PAL.cream, width: 600 }); p.plate(0, 490, t.width + 48, t.height + 34, 'strip');
    for (const q of p.all) { q.alpha = 0; void q.tween({ alpha: 1 }, 0.2); } this.ctx.time.after(seconds, () => { if (this.strip === p) { p.close(); this.strip = null; } });
  }
  private once(key: string, text: string, seconds = 5): void { if (this.hinted.has(key)) return; this.hinted.add(key); this.say(text, seconds); }
  /** The first day shows with a hand at which moment to pull. */
  private teach(): void {
    const p = new Panel(this.ctx, 19, 0), word = p.text(196, FLOOR + 72, this.w.now, 40, { color: PAL.cream, font: 'title' }), tag = p.plate(196, FLOOR + 72, word.width + 44, 72, 'strip'); this.ctx.time.after(3.5, () => { if (this.helper) this.say(this.w.tipPull, 40); }); const hand = this.ctx.world.spawn({ x: 74, y: FLOOR + 60, image: 'hand', size: { width: 92, height: 98 }, layer: 20 }); let shown = 0; this.helper = (dt) => { if (this.pulls > 4 || this.done) { hand.kill(); p.close(); this.helper = null; this.strip?.close(); this.strip = null; return; } shown -= dt; if (this.guide.now(this.tower, this.view.set, 0.2)) shown = 0.34; word.alpha = tag.alpha = shown > 0 ? 1 : 0; hand.scaleX = hand.scaleY = shown > 0 ? 0.8 : 1; hand.y = FLOOR + (shown > 0 ? 46 : 60); };
  }
  private guide = new Ringer();
  private helper: ((dt: number) => void) | null = null;
  // ───────── Hands ─────────
  private pull(): void {
    if (this.done) return; const { tower: t } = this, i = this.calls[this.at]?.set ?? this.view.set; if (!this.begun) { this.begun = true; this.since = t.time; }
    const good = i.some((k) => t.bells[k].way > 0.2); this.pulls++; this.bad = good ? Math.max(0, this.bad - 1) : this.bad + 1; if (this.bad > 5) { this.bad = 0; if (this.day >= 0) this.once('hold', this.w.tipHold); }
    t.pull(); this.view.pull(); if (this.tape) this.tape.push(t.time - this.tapeFrom);
  }
  private hands(dt: number): void {
    const { input } = this.ctx, p = input.pointer; let pressed = false, held = false;
    if (p.pressed && !this.hud.hit(p.x, p.y)) { const b = DAYS[this.day]?.fixed ? -1 : this.boardAt(p.x, p.y); if (b >= 0 && b !== this.at) { hear(this.ctx, 'tap', { volume: 0.5 }); this.choose(b); this.finger = false; } else { pressed = true; this.finger = true; } }
    if (!p.down) this.finger = false; if (input.pressed('ok')) pressed = true; held = this.finger || input.down('ok');
    if (pressed) { this.pull(); this.down = 0; } else if (held && this.down >= 0) this.down += dt; else if (!held) this.down = -1;
    const grab = held && this.down >= GRAB; if (grab && !this.tower.held) hear(this.ctx, 'hold', { volume: 0.5 }); this.tower.held = grab;
    const s = input.stick('move').x, q = s > 0.5 ? 1 : s < -0.5 ? -1 : 0; if (q && q !== this.stick && this.calls.length > 1) this.step(q); this.stick = q;
  }
  private finger = false;
  private burn(k: number): void { if (!this.fuse || !this.spark) return; const w = 560 * Math.max(0.001, k); this.fuse.scaleX = Math.max(0.001, k); this.fuse.x = -340 + w / 2; this.spark.x = -340 + w; }
  update(dt: number): void {
    const { ctx, tower: t, view } = this, d = DAYS[this.day];
    if (this.over) { this.over.update(dt); if (this.done) { t.held = false; t.step(Math.min(dt, 0.1)); view.news(); view.update(dt); } return; }
    this.hud.touch(dt); if (this.over) return;
    if (!this.done) {
      if (ctx.input.pressed('pause') || ctx.input.pressed('back')) { this.pause(); return; }
      this.hands(dt); this.auto();
    }
    const step = Math.min(dt, 0.1); t.step(step);
    for (const n of t.news) if (n.what === 'dove') { this.startled++; this.say(this.w.woke, 3); }
    view.news(); view.update(dt); this.helper?.(dt); if (this.done) return;
    if (this.begun) this.clock += step;
    const c = this.calls[this.at];
    if (this.block === 'dove' && c && c.dove !== null) { if (t.bells[c.dove].high < 0.42) { this.block = null; t.doves.add(c.dove); view.settle(c.dove); this.since = t.time; } else this.once('dove' + this.at, this.w.tipDove, 6); }
    if (this.block === 'snow' && t.held && this.down > GRAB + 0.45) { this.block = null; this.since = t.time; for (const a of this.snow.splice(0)) { view.fx.burst({ look: 'dot', count: 6, life: [0.5, 0.9], speed: [60, 200], size: [12, 6], gravity: 500, color: '#ffffff' }, a.x, a.y); a.kill(); } }
    if (d?.wait && this.couple) { const k = Math.min(1, this.clock / d.wait); this.couple.x = -430 + k * 318; this.couple.y = -582 + Math.abs(Math.sin(k * 22)) * 5 * (k < 1 ? 1 : 0); if (k < 1 && this.begun) this.once('wait', this.w.tipWait); if (k < 1) this.since = Math.max(this.since, t.time - 5); }
    // Stars on the boards: who has rung a moment ago.
    this.calls.forEach((q, i) => { if (!q.done) q.stars.forEach((a, j) => { const b = t.bells[q.set[j]], ago = t.time - b.rang; a.alpha = i === this.at && b.rang > this.since && ago < 5 ? 1 - (ago / 5) * 0.65 : 0; }); if (q.bar) { const k = Math.max(0, (q.until - this.clock) / q.wait); q.bar.scaleX = Math.max(0.001, k); q.bar.x = q.x - 53 * (1 - k); if (k < 0.3 && !q.hurry) { q.hurry = true; const b = q.bar; q.bar = q.parts.keep(ctx.world.spawn({ x: b.x, y: b.y, shape: { kind: 'rect', width: 106, height: 12, color: PAL.red }, layer: 8 })); q.bar.scaleX = b.scaleX; b.visible = false; } } });
    if (this.day >= 0 && this.day < 2 && !(this.mem.windows[this.day] ?? 0)) { const m = c ? Math.max(0, t.bells[c.set[0]].way) : 0; view.shine.alpha = m > 0.6 ? 0.85 : 0; }
    if (this.knocks && c && this.knock.now(t, c.set)) { const a = view.masters[0]; void a.tween({ y: FLOOR + 96 }, 0.07).then(() => a.tween({ y: FLOOR + 84 }, 0.16)); hear(ctx, 'tap', { volume: 0.55 }); }
    if (c && !this.block && (!d?.wait || this.clock > d.wait) && t.together(c.set, this.since)) { this.rung(); return; }
    if (d) { this.burn(1 - this.clock / d.seconds); if (this.clock >= d.seconds) this.finish(false); }
    else if (this.calls.length) { for (const q of [...this.calls]) if (q.until <= this.clock) { const mine = q === c; this.lost++; this.left[3 - this.lost] && (this.left[3 - this.lost].alpha = 0.18); hear(ctx, 'lost', { volume: 0.4 }); this.away(q); if (this.lost >= 3) { this.finishLong(); return; } this.fill(); if (mine) this.pickNext(); else { const j = this.calls.indexOf(c); this.at = j; } } }
    else this.five();
  }
  // ───────── The empty tower ─────────
  private tape: number[] | null = null;
  private tapeFrom = 0;
  private loop: { long: number; pulls: number[]; from: number; last: number } | null = null;
  private master = -1;
  private feed = new Ringer();
  private bar: Panel | null = null;
  private lastFive = -99;
  private freeButtons(): void {
    this.bar?.close(); for (const b of this.hud.buttons.splice(1)) b.on = false; const { w, ctx } = this, p = (this.bar = new Panel(ctx, 40, 0.1)), y = -590, put = (x: number, wide: number, kind: string, fn: () => void, label: string): void => { p.button(x, y, wide, 84, kind, fn, label, 31); };
    if (this.tape) put(0, 300, 'main', () => this.recorded(), w.stop); else if (this.loop) { put(-120, 250, 'side', () => this.record(), w.over); put(150, 220, 'calm', () => { this.loop = null; this.freeButtons(); }, w.clear); } else put(0, 300, 'side', () => this.record(), w.rec);
    if (has(this.mem, 'masters')) [0, 1, 2].forEach((m) => { const x = -216 + m * 216, on = this.master === m; p.button(x, -492, 204, 84, on ? 'main' : 'calm', () => { this.master = on ? -1 : m; this.view.set = on ? [0, 1, 2, 3, 4] : [[0, 2], [1, 3], [1, 2, 3]][m]; if (!on) this.say(w.masterLine[m], 4); this.freeButtons(); }, w.masters[m], 29); });
    this.hud.buttons.push(...p.buttons);
  }
  private record(): void { this.tape = []; this.tapeFrom = this.loop ? this.loop.from : this.tower.time; this.freeButtons(); }
  private recorded(): void {
    const t = this.tower.time, tape = this.tape ?? []; this.tape = null; if (this.loop) { const l = this.loop; l.pulls.push(...tape.map((q) => q % l.long)); } else if (tape.length) this.loop = { long: Math.max(1, t - this.tapeFrom), pulls: tape, from: t, last: 0 }; this.freeButtons();
  }
  /** Pulls that nobody makes with a finger: the loop, and a master who shows something. */
  private auto(): void {
    const { tower: t, loop: l } = this; if (l) { const at = (t.time - l.from) % l.long; for (const q of l.pulls) if (at >= l.last ? q > l.last && q <= at : q > l.last || q <= at) { t.pull(); this.view.pull(); } l.last = at; }
    if (this.master >= 0 && this.feed.now(t, this.view.set)) { t.pull(); this.view.pull(); const a = this.view.masters[this.master]; void a.tween({ y: FLOOR + 94 }, 0.07).then(() => a.tween({ y: FLOOR + 84 }, 0.16)); }
  }
  private five(): void {
    const { tower: t, view, ctx } = this; if (t.time - this.lastFive < 12 || !t.together([0, 1, 2, 3, 4], this.lastFive)) return;
    this.lastFive = t.time; view.masters.forEach((a, i) => { a.setImage(`master${i}-glad`); void a.tween({ y: FLOOR + 100 }, 0.12).then(() => a.tween({ y: FLOOR + 84 }, 0.25, 'back')); }); HANG.forEach((h) => view.confetti(h.x, h.y - 60)); view.cheer(3); hear(ctx, 'done', { volume: 0.6 }); this.card(this.w.clap, this.w.clapLine); this.mem.clap = true; keep(ctx); ctx.time.after(4, () => view.masters.forEach((a, i) => a.setImage(`master${i}`)));
  }
  // ───────── The end ─────────
  private finish(good: boolean): void {
    const { ctx, view, mem } = this, i = this.day, d = DAYS[i], pulls = this.pulls + this.startled * 10; this.done = true; this.tower.held = false; this.strip?.close(); this.strip = null; view.shine.alpha = 0; this.helper?.(0);
    const now = good ? 1 | (this.clock <= d.seconds * 0.75 ? 2 : 0) | (pulls <= d.pulls ? 4 : 0) : 0; mem.windows[i] = (mem.windows[i] ?? 0) | now; if (good) { mem.tries[i] = 0; mem.best[i] = Math.min(mem.best[i] ?? 999, Math.round(this.clock)); } keep(ctx);
    ctx.platform.event('level_end', { level: i + 1, won: good, seconds: Math.round(this.clock) });
    if (good) { view.cheer(6); view.set = [0, 1, 2, 3, 4]; this.calls.forEach((c, k) => ctx.time.after(0.2 * k, () => view.confetti(c.x, -400))); ctx.time.after(0.5, () => hear(ctx, 'done', { volume: 0.7 })); } else { hear(ctx, 'lost', { volume: 0.6 }); this.calls.forEach((c) => { if (!c.done) for (const a of c.parts.all) void a.tween({ y: a.y - 240 }, 1.1, 'in'); }); }
    ctx.time.after(good ? 2 : 1.5, () => this.result(good, now, pulls));
  }
  private result(good: boolean, now: number, pulls: number): void {
    const { ctx, w, mem } = this, i = this.day, d = DAYS[i], p = (this.over = new Panel(ctx, 60, 0.35)), y = -250; prepare(ctx, ['window-on', 'window-off', 'tao-glad', 'tao-stand']); for (const c of this.calls) c.parts.close(); for (const a of this.hud.all) a.visible = false;
    p.plate(0, y, 684, good ? 700 : 500, 'sheet'); const top = y + (good ? 292 : 190); p.text(0, top, good ? w.won : w.lost, 50, { color: PAL.red, font: 'title', fit: 610 });
    const street = (): void => ctx.goto('street');
    if (good) {
      [1, 2, 4].forEach((bit, k) => { const x = -212 + k * 212, on = !!(now & bit); p.picture(x, y + 154, 'window-off', 128, 146); if (on) { const a = p.picture(x, y + 154, 'window-on', 128, 146, 6); a.alpha = 0; ctx.time.after(0.3 + k * 0.35, () => { if (!a.alive) return; void a.tween({ alpha: 1 }, 0.2); hear(ctx, 'window', { volume: 0.55, rate: 1 + k * 0.12 }); }); } p.text(x, y + 56, w.panes[k], 30, { color: PAL.ink, fit: 200 }); });
      p.text(-150, y - 6, `${w.seconds(Math.round(this.clock))}${now & 2 ? '' : ` · ${w.quarter(Math.floor(d.seconds * 0.75))}`}`, 26, { color: PAL.brown, fit: 300 }); p.text(160, y - 6, w.pulls(pulls, d.pulls), 26, { color: PAL.brown, fit: 320 }); p.text(0, y - 72, w.win[i % 3], 30, { color: PAL.teal, fit: 610 });
    } else { p.text(0, y + 112, w.got(this.calls.filter((c) => c.done).length), 32, { color: PAL.ink }); p.text(0, y + 48, w.lose[((mem.tries[i] ?? 1) - 1) % 3], 30, { color: PAL.teal, fit: 610 }); }
    const low = y - (good ? 160 : 50), again = (): void => ctx.goto('play', { day: i }), gift = Object.keys(w.gifts).some((g) => has(mem, g as never) && !mem.told.includes(g));
    if (good && i < 11 && !gift) p.button(0, low, 460, 100, 'main', () => ctx.goto('play', { day: i + 1 }), w.next, 42); else if (good) p.button(0, low, 460, 100, 'main', street, w.street, 40); else p.button(0, low, 460, 100, 'main', again, w.again, 42);
    if (good) p.button(-116, low - 112, 220, 82, 'side', again, w.again, 28); p.button(good ? 116 : 0, low - 112, good ? 220 : 300, 82, 'side', good && i < 11 && !gift ? street : good ? () => ctx.goto('title') : street, good && (i === 11 || gift) ? w.home : w.street, 28); p.back = street; ctx.platform.mayLeave(true);
  }
  private finishLong(): void {
    const { ctx, w, mem } = this, n = this.served, old = mem.long; this.done = true; this.strip?.close(); if (n > old) mem.long = n; keep(ctx); ctx.platform.event('game_over', { served: n });
    ctx.time.after(1.2, () => { const p = (this.over = new Panel(ctx, 60, 0.4)); p.veil('#1b172090'); p.plate(0, 0, 620, 600, 'sheet'); p.text(0, 220, w.longEnd, 48, { color: PAL.red, font: 'title', fit: 540 }); p.text(0, 110, w.served(n), 70, { color: PAL.ink, font: 'title', fit: 540 }); p.text(0, 24, n > old ? w.record : w.bestIs(old), 31, { color: PAL.teal, fit: 540 }); p.button(0, -92, 420, 100, 'main', () => ctx.goto('play', { kind: 'long' }), w.again, 40); p.button(0, -208, 300, 82, 'side', () => ctx.goto('street'), w.street, 30); p.back = () => ctx.goto('street'); ctx.platform.mayLeave(true); });
  }
  private pause(): void {
    const { ctx, w } = this, p = (this.over = new Panel(ctx, 60)), close = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); }, back = (): void => this.pause(), rows: [string, () => void][] = [[w.help, () => { p.close(); this.over = helpSheet(ctx, back); }], [w.beat, () => { p.close(); this.over = new Beat(ctx, back); }]];
    if (this.day >= 0) rows.push([w.restart, () => ctx.goto('play', this.setup)]); rows.push([w.street, () => ctx.goto('street')], [w.home, () => ctx.goto('title')]); this.finger = false; this.tower.held = false;
    p.veil('#1b1720a0'); const h = 300 + rows.length * 100; p.plate(0, 0, 580, h, 'sheet'); p.text(0, h / 2 - 66, w.pause, 52, { color: PAL.red, font: 'title', fit: 500 }); p.button(0, h / 2 - 170, 470, 100, 'main', close, w.resume, 40); rows.forEach(([t, fn], k) => p.button(0, h / 2 - 282 - k * 98, 470, 80, 'side', fn, t, 30));
    p.back = close; ctx.platform.mayLeave(true);
  }
}
