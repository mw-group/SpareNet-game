// One film to be worked out: the board in the middle, basin and pegs on the left, the old lady on the right.
import type { Actor, Ctx } from '../../../engine/api/core';
import { BH, CELL, LIGHTS, PAL, prepare } from './art';
import { NEAR, filmOf, rings, type Spot } from './film';
import { hash } from './brush';
import { helpSheet, musicButton } from './sheets-ui';
import { SHEETS } from './sheets';
import { hear } from './sounds';
import { doneIn, encode, keep, lightOf, memory, nextSheet, type Memory } from './store';
import { Table } from './table';
import { Panel } from './ui';
import { Glass } from './view';
import { TEXT, langOf, pick, type Words } from './words';

/** A film of the list, or one a friend has sent. */
export interface Setup { sheet: number; riddle?: { nailed: Spot[]; own: Spot[] } }
export const SIDE = 400;

export class Play {
  private glass: Glass;
  private table: Table;
  private hud: Panel;
  private over: Panel | null = null;
  private bubble: Panel | null = null;
  private words: Words;
  private mem: Memory;
  private bells: { at: Spot; actor: Actor; lit: Actor; on: boolean; glow: number }[] = [];
  private nailed: readonly Spot[];
  private way: readonly Spot[];
  private won = false;
  private fresh = false;
  private drags = 0;
  private silence = 0;
  private asked = false;
  private person: Actor;
  private gecko: Actor | null = null;
  private patch: Actor | null = null;
  private mine: Spot[] | null = null;
  private basin: Actor;
  private told = 0;
  private lines = 0;
  /** The edge of the glass where words cover less: 1 above, -1 below. */
  private free: 1 | -1 = -1;
  private ctx: Ctx;
  private setup: Setup;
  constructor(ctx: Ctx, setup: Setup) {
    this.ctx = ctx; this.setup = setup; this.words = TEXT[langOf(ctx)]; this.mem = memory(ctx);
    const { words: w, mem } = this, i = setup.sheet, sheet = SHEETS[i], id = String(i);
    this.nailed = setup.riddle?.nailed ?? sheet.nailed; this.way = setup.riddle?.own ?? sheet.way;
    const bells: readonly Spot[] = setup.riddle ? filmOf(this.nailed, this.way).joins().slice(0, 6).map((j): Spot => [j.x, j.y]) : sheet.bells;
    prepare(ctx, ['desk', 'board', 'peg-nailed', 'peg-own', 'bell', 'bell-lit', 'basin', 'tray', 'granny-calm', 'granny-glad', 'kid-calm', 'kid-glad', 'glow', 'ripple', 'cursor']);
    ctx.world.spawn({ x: 0, y: 0, image: 'desk', size: { width: 1720, height: 968 }, layer: -9 });
    ctx.world.spawn({ x: 0, y: -4, image: 'board', layer: 0 });
    this.glass = new Glass(ctx, 0, 0, 3); this.glass.light = setup.riddle ? 0 : lightOf(mem, i);
    for (const at of bells) {
      const x = this.glass.x(at[0]), y = this.glass.y(at[1]);
      ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: NEAR * CELL + 2, color: '#ffd98c1c' }, layer: 1 });
      const lit = ctx.world.spawn({ x, y, image: 'bell-lit', layer: 2 }); lit.alpha = 0;
      this.bells.push({ at, actor: ctx.world.spawn({ x, y, image: 'bell', layer: 2 }), lit, on: false, glow: 0 });
    }
    ctx.world.spawn({ x: -SIDE, y: 30, image: 'tray', layer: 1 });
    this.basin = ctx.world.spawn({ x: -SIDE, y: -142, image: 'basin', layer: 1 });
    this.person = ctx.world.spawn({ x: SIDE + 4, y: -172, image: 'granny-calm', layer: 1 });
    const own = this.way.length;
    this.table = new Table(ctx, this.glass, { own, tray: (k) => ({ x: -SIDE + (k - (own - 1) / 2) * 42, y: 42 }), dropped: () => this.dropped() });
    const low = [...this.nailed, ...bells].filter(([, y]) => y > 9.5).length, high = [...this.nailed, ...bells].filter(([, y]) => y < 2.5).length;
    this.free = high <= low ? 1 : -1;
    this.table.set(this.nailed, (setup.riddle ? undefined : mem.left[id]) ?? [], true);
    this.drags = setup.riddle ? 0 : (mem.drags[id] ?? 0);
    const h = (this.hud = new Panel(ctx, 20, 0.1));
    h.button(-SIDE, 232, 148, 48, 'side', () => { this.leave(); ctx.goto(setup.riddle ? 'free' : 'window'); }, setup.riddle ? w.free : w.window, 23);
    if (setup.riddle) h.text(-SIDE, 164, w.riddle, 24, { color: PAL.ink, font: 'title', fit: 136 });
    else { h.text(-SIDE, 186, w.sheet(i + 1), 20, { color: PAL.dim }); h.text(-SIDE, 154, sheet.name[langOf(ctx)], 28, { color: PAL.ink, font: 'title', fit: 152 }); }
    h.spot(-SIDE, -138, 150, 116, () => this.dip()); h.text(-SIDE, -214, w.dip, 23, { color: PAL.ink, fit: 156 });
    h.button(SIDE, 232, 148, 48, 'side', () => this.pause(), w.pause, 23);
    h.spot(SIDE, -170, 140, 170, () => this.speak());
    if (!setup.riddle) { mem.last = i; keep(ctx); }
    ctx.platform.event('level_start', { level: i + 1 });
    if (!setup.riddle) this.say('granny', w.about[i]);
    if (i === 0 && !mem.done[0]) { this.told = 1; ctx.time.after(0.9, () => this.show()); }
    this.hint();
    if (this.drags >= 30 && !this.solved) this.sendGecko();
  }
  /** The first film of all: the red peg goes into the glass once by itself, so that nobody has to look for it. */
  private show(): void {
    const { ctx } = this; if (this.table.own.length || this.table.hand || this.over) return;
    const from = { x: -SIDE, y: 42 }, to = { x: this.glass.x(this.way[0][0] - 2), y: this.glass.y(this.way[0][1] + 2) };
    prepare(ctx, ['glow']);
    const g = ctx.world.spawn({ ...from, image: 'glow', size: { width: 120, height: 120 }, layer: 5 }), a = ctx.world.spawn({ ...from, image: 'peg-own', layer: 6 });
    g.alpha = 0; void g.tween({ alpha: 0.9 }, 0.5); a.scaleX = a.scaleY = 1.25;
    void g.tween({ ...to }, 1.9, 'in-out'); void a.tween({ ...to }, 1.9, 'in-out').then(() => { if (!a.alive) return; void g.tween({ alpha: 0 }, 0.7); void a.tween({ alpha: 0 }, 0.7).then(() => { a.kill(); g.kill(); if (!this.table.own.length) ctx.time.after(4, () => this.show()); }); });
  }
  private get solved(): boolean { return this.setup.riddle ? this.won : !!this.mem.done[this.setup.sheet]; }
  // ───────── Words ─────────
  private say(who: 'granny' | 'kid' | 'gecko', text: string, glad = false): void {
    const { ctx } = this; this.bubble?.close();
    this.person.setImage(who === 'gecko' ? who : `${who}-${glad ? 'glad' : 'calm'}`); this.person.y = who === 'kid' ? -184 : -172;
    const p = (this.bubble = new Panel(ctx, 21, 0)), t = p.text(SIDE, 0, text, 20.5, { color: PAL.ink, width: 142 }), h = t.height + 26, y = Math.min(200 - h / 2, -44 + h / 2);
    t.y = y; p.plate(SIDE, y, 162, h, 'say');
    for (const a of p.all) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.25); }
  }
  /** The next thing worth knowing, on a strip under the glass's upper edge. */
  private strip: Panel | null = null;
  private tell(text: string): void {
    this.strip?.close(); this.strip = null;
    if (!text) return;
    const p = (this.strip = new Panel(this.ctx, 22, 0)), t = p.text(0, this.free * (BH / 2 + 8), pick(this.ctx, text), 22, { color: '#fff6dc', fit: 580 });
    p.plate(0, t.y, t.width + 40, 42, 'glass');
  }
  private hint(): void {
    const { words: w, mem } = this, i = this.setup.sheet, n = this.table.own.length;
    if (this.solved || this.setup.riddle) { this.tell(''); return; }
    if (i === 0) this.tell(n === 0 ? w.tipTray : this.drags < 3 ? w.tipTurn : w.tipTwo);
    else if (i === 1 && this.drags < 2) this.tell(w.tipTwo);
    else if (i === 2 && this.drags < 2) this.tell(w.tipBack);
    else if (i === 3 && this.drags < 2) this.tell(w.tipPop);
    else if ((i === 10 || i === 15) && this.drags < 3 && !(mem.tips & (1 << i))) this.tell(w.tipDip);
    else this.tell('');
  }
  private speak(): void {
    const { words: w, setup } = this;
    if (this.won && !setup.riddle) { this.swap(); return; }
    if (this.solved && !setup.riddle && !this.won) { this.say('granny', w.about[setup.sheet]); return; }
    const n = this.lines++;
    if (n % 3 === 2) this.say('kid', w.kid[(n + setup.sheet) % 3], true); else this.say('granny', w.granny[(n + setup.sheet) % w.granny.length]);
  }
  // ───────── What happens ─────────
  private dip(): void { this.table.dip(); this.asked = false; this.silence = 0; if (!(this.mem.tips & (1 << this.setup.sheet))) { this.mem.tips |= 1 << this.setup.sheet; keep(this.ctx); this.hint(); } void this.basin.tween({ scaleX: 1.05, scaleY: 0.95 }, 0.12, 'out').then(() => this.basin.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'out')); }
  private dropped(): void {
    const id = String(this.setup.sheet);
    this.asked = false; this.silence = 0;
    if (this.mine) this.mine = null;
    if (!this.setup.riddle) { this.mem.left[id] = this.table.spots; if (!this.solved) this.mem.drags[id] = ++this.drags; keep(this.ctx); }
    if (this.told === 1) { this.told = 2; this.ctx.time.after(0.7, () => { if (!this.over) this.say('kid', this.words.kid[0], true); }); }
    this.hint();
    if (!this.solved && !this.setup.riddle && (this.drags === 30 || this.drags === 60)) this.sendGecko();
  }
  /** It lies down behind the glass where a peg belongs: four holes by four, never saying which. */
  private sendGecko(): void {
    const { ctx, words: w } = this, k = this.drags >= 60 && this.way.length > 1 ? 1 : 0, [c, r] = this.way[k], i = this.setup.sheet;
    prepare(ctx, ['gecko', 'gecko-asleep', 'patch']);
    const c0 = Math.max(0, Math.min(13, c - Math.floor(hash(i, k, 6) * 4))), r0 = Math.max(0, Math.min(9, r - Math.floor(hash(i, k, 7) * 4))), x = this.glass.x(c0 + 1.5), y = this.glass.y(r0 + 1.5);
    this.patch?.kill(); this.patch = ctx.world.spawn({ x, y, image: 'patch', layer: 1 }); this.patch.alpha = 0; void this.patch.tween({ alpha: 0.55 }, 1.2);
    if (!this.gecko) this.gecko = ctx.world.spawn({ x: 330, y: 130, image: 'gecko', size: { width: 88, height: 114 }, layer: 1 });
    const g = this.gecko; g.setImage('gecko'); g.alpha = 0.8; g.angle = (Math.atan2(y - g.y, x - g.x) * 180) / Math.PI - 90;
    void g.tween({ x, y }, 2.2, 'in-out').then(() => { if (g.alive) { void g.tween({ angle: 12 }, 0.5); ctx.time.after(4, () => { if (g.alive) g.setImage('gecko-asleep'); }); } });
    this.tell(w.tipGecko); ctx.time.after(9, () => this.hint());
    ctx.time.after(2.4, () => { if (!this.won) this.say('gecko', w.gecko[k]); });
  }
  private win(from: Spot): void {
    const { ctx, setup, mem, words: w } = this, i = setup.sheet, id = String(i);
    this.won = true; this.fresh = !setup.riddle && !mem.done[id]; this.table.cursor = null;
    if (!setup.riddle) { mem.done[id] = this.table.spots; mem.left[id] = this.table.spots; keep(ctx); }
    ctx.platform.event('level_end', { level: i + 1, won: true, drags: this.drags });
    this.tell(''); this.patch?.kill(); this.patch = null; if (this.gecko) { const g = this.gecko; void g.tween({ x: 330, y: 240, alpha: 0 }, 1.6, 'in').then(() => g.kill()); this.gecko = null; }
    this.glass.wave = { x: from[0], y: from[1], r: 0 };
    ctx.time.after(0.25, () => hear(ctx, 'done', { volume: 0.7 }));
    const glad = i % 3 === 1 ? 'kid' : 'granny';
    this.say(glad, glad === 'kid' ? w.kid[3] : w.granny[1 + (i % 2)], true);
    ctx.time.after(2.7, () => { this.glass.wave = null; if (!this.over) this.card(); });
  }
  /** Her way and the player's own, one after the other. */
  private swap(): void {
    const { words: w } = this;
    if (this.table.dipping) return;
    this.over?.close(); this.over = null;
    if (this.mine) { const back = this.mine; this.mine = null; this.table.set(this.nailed, back, true); } else { this.mine = this.table.spots; this.table.set(this.nailed, this.way, true); this.say('granny', w.about[this.setup.sheet], true); }
    hear(this.ctx, 'dip', { volume: 0.6 });
    this.ctx.time.after(1, () => { if (!this.over) this.card(); });
  }
  /** What comes after the last bell: the light of the window, and where to go. */
  private card(): void {
    const { ctx, words: w, setup, mem } = this, p = new Panel(ctx, 60, 0.35), i = setup.sheet, group = Math.floor(i / 3), joins = this.table.film.joins(), y = joins.reduce((q, j) => q + j.y, 0) / Math.max(1, joins.length) > 6 ? 186 : -186;
    p.plate(0, y, 610, 142, 'sheet');
    p.text(-284, y + 40, w.every, 32, { color: PAL.coral, font: 'title', align: 'left', fit: 200 });
    if (setup.riddle) {
      const code = encode(this.nailed, this.table.spots, true), f = ctx.ui.input({ anchor: 'center', dx: 130, dy: y + 40, width: 290, height: 42, size: 20, value: code, max: 40, color: PAL.ink, background: '#ffffff' });
      p.text(0, y + 2, w.reply, 18, { color: PAL.dim, fit: 580 });
      const go = (fn: () => void) => (): void => { f.remove(); fn(); };
      p.button(-150, y - 40, 250, 50, 'side', go(() => { p.close(); this.over = null; }), w.again, 19); p.button(150, y - 40, 270, 50, 'main', go(() => ctx.goto('free')), w.free, 21);
      p.back = go(() => { p.close(); this.over = null; }); p.first = 1; this.over = p; return;
    }
    p.text(-284, y + 4, w.light, 18, { color: PAL.dim, align: 'left', fit: 200 });
    const name = p.text(80, y + 4, '', 18, { color: PAL.dim }), marks: Actor[] = [];
    const paint = (): void => { marks.forEach((m, k) => { m.visible = mem.lights[group] === k; }); name.setText(w.lights[mem.lights[group]]); this.glass.light = mem.lights[group]; };
    LIGHTS.forEach((l, k) => {
      const x = -52 + k * 53; marks.push(p.keep(ctx.world.spawn({ x, y: y + 42, shape: { kind: 'circle', radius: 23, color: PAL.coral }, layer: 61 })));
      p.keep(ctx.world.spawn({ x, y: y + 42, shape: { kind: 'circle', radius: 19, color: '#ffffff' }, layer: 62 }));
      p.spot(x, y + 42, 48, 48, () => { mem.lights[group] = k; keep(ctx); paint(); }, [p.keep(ctx.world.spawn({ x: x - 4, y: y + 45, shape: { kind: 'circle', radius: 11, color: l.film[1] }, layer: 63 })), p.keep(ctx.world.spawn({ x: x + 5, y: y + 38, shape: { kind: 'circle', radius: 8, color: l.film[3] }, layer: 63 }))]);
    });
    paint();
    const next = nextSheet(mem, i), whole = this.fresh && doneIn(mem, group) === 3, big = (): void => { this.leave(); ctx.goto('window', { lit: whole ? group : -1 }); };
    p.button(-196, y - 42, 180, 48, 'side', () => { p.close(); this.over = null; }, w.again, 20);
    p.button(0, y - 42, 190, 48, 'side', () => this.swap(), this.mine ? w.mine : w.hers, 20);
    const last = whole || next < 0; p.first = p.buttons.length;
    p.button(198, y - 42, 186, 52, 'main', () => { if (last) big(); else { this.leave(); ctx.goto('play', { sheet: next } satisfies Setup); } }, last ? w.window : w.next, 21);
    p.back = () => { p.close(); this.over = null; };
    this.over = p;
  }
  private pause(): void {
    const { ctx, words: w } = this, p = new Panel(ctx, 70), close = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); };
    this.leave(); this.over?.close();
    p.veil('#1a242c80'); p.plate(0, 0, 420, 420, 'sheet'); p.text(0, 160, w.pause, 34, { color: PAL.ink, font: 'title', fit: 370 }); p.text(0, 122, w.leave, 17, { color: PAL.dim, fit: 370 });
    p.button(0, 68, 310, 58, 'main', close, w.resume, 24);
    p.button(0, 4, 310, 50, 'side', () => { this.table.clear(); this.dropped(); close(); }, w.clear, 20);
    p.button(-80, -56, 150, 50, 'side', () => { p.close(); this.over = helpSheet(ctx, false, () => this.pause()); }, w.help, 19);
    musicButton(ctx, p, 80, -56, 150, 50);
    p.button(0, -116, 310, 50, 'side', () => ctx.goto(this.setup.riddle ? 'free' : 'window'), this.setup.riddle ? w.free : w.window, 20);
    p.button(0, -172, 310, 46, 'side', () => ctx.goto('title'), w.home, 19);
    p.back = close; this.over = p; ctx.platform.mayLeave(true);
  }
  update(dt: number): void {
    const { ctx, table } = this, { input } = ctx, p = input.pointer;
    if (this.over) this.over.update(dt);
    else {
      this.hud.touch(dt);
      if (p.pressed && !this.hud.hit(p.x, p.y)) table.press(p.x, p.y);
      if (!table.hand && input.pressed('pause')) { this.pause(); return; }
      if (!table.hand && input.pressed('back')) { ctx.goto(this.setup.riddle ? 'free' : 'window'); return; }
      if (!table.hand && input.pressed('dip')) this.dip();
      table.control(dt);
    }
    table.update(dt);
    const w = this.glass.wave; if (w) w.r += dt * 8.5;
    // Bells swing while a join stands by them; only when all is still does it count.
    const on = table.dipping ? this.bells.map(() => false) : rings(table.film, this.bells.map((b) => b.at));
    this.bells.forEach((b, i) => {
      if (on[i] && !b.on) { hear(ctx, 'bell', { volume: 0.55, rate: 1.5 + i * 0.19 }); b.glow = 1; table.fx.burst([{ look: 'star', count: 5, life: [0.4, 0.8], speed: [20, 80], size: [13, 0], color: ['#fff6d0', '#ffcf6a'], glow: true, spin: [20, 80] }], b.actor.x, b.actor.y); }
      b.on = on[i]; b.glow = Math.max(b.on ? 0.25 : 0, b.glow - dt * 0.7);
      b.lit.alpha += ((b.on ? 1 : 0) - b.lit.alpha) * Math.min(1, dt * 9); b.actor.alpha = 1 - b.lit.alpha;
      b.lit.angle = b.actor.angle = Math.sin(ctx.time.now * 5) * 9 * Math.max(0, b.glow - 0.25);
    });
    if (this.won || this.mine || !table.still || this.over) return;
    if (on.length && on.every(Boolean)) { this.silence += dt; if (this.silence > 0.25) this.win(this.bells[this.bells.length - 1].at); return; }
    // Every peg in the right hole and yet silence: the water in the basin draws a ring.
    this.silence += dt;
    if (!this.asked && this.silence > 0.8 && !table.left && this.way.every(([x, y]) => table.own.some((q) => q.x === x && q.y === y))) { this.asked = true; this.tell(this.words.tipDip); const r = ctx.world.spawn({ x: -SIDE, y: -136, image: 'ripple', layer: 2 }); r.scaleX = r.scaleY = 0.2; void r.tween({ scaleX: 0.75, scaleY: 0.75, alpha: 0 }, 1.6, 'out').then(() => r.kill()); }
  }
  leave(): void { if (this.table.hand) this.table.drop(); }
}
