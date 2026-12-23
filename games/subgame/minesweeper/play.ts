// One game: finger, mouse, keys and gamepad on the field, the column with the buttons, and what comes at the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { helpPanel, settingsPanel } from './menus';
import { Panel } from './panel';
import { FLAG, Field, SIZES, type Move, type Size } from './rules';
import { PAL } from './skin';
import { hear } from './sounds';
import { clock, record, setLeft, setSettings, settings, type Settings } from './store';
import { View, type Area } from './view';
import { TEXT, langOf, pick, type Words } from './words';

declare const performance: { now(): number };
export const W = 960, H = 540;
/** The column's width, how long a long press is, and how far a finger may slip and still mean one cell. */
const RAIL = 150, HOLD = 0.35, SLIP = 10;
const GOLD = '#ffc23d', BLUE = '#3f97f2', CURSOR = '#e2572f';
/** `kind` is 0 to 2 for the three sizes and 3 for an own one. `field` goes on with a game that was begun. */
export interface Setup { kind: number; size: Size; field?: Field; time?: number }
interface Grip { x: number; y: number; px: number; py: number; age: number; frames: number; button: 0 | 1 | 2; slid: boolean; done: boolean }

export class Play {
  private field: Field;
  private view: View;
  private rail!: Panel;
  private over: Panel | null = null;
  private set: Settings;
  private words: Words;
  private time: number;
  private last = performance.now();
  /** Whether a tap or the left button sets flags. */
  private flagging = false;
  private paint: () => void = () => {};
  private grip: Grip | null = null;
  private pinch: { far: number; x: number; y: number } | null = null;
  private cursor = -1;
  private step = { x: 0, y: 0, wait: 0 };
  private digits: { mines: Actor | null; time: Actor | null; second: number; count: number } = { mines: null, time: null, second: -1, count: -999 };
  private toast: { panel: Panel; since: number; until: number } | null = null;
  /** The first cell while the mines are being laid. */
  private dealing = -1;
  private ending = 0;
  private best = false;
  private fell: 'seen' | 'guess' | 'flag' | '' = '';
  private kept = 0;
  private quiet = 0;
  private hinted = false;

  constructor(private ctx: Ctx, private setup: Setup) {
    this.set = settings(ctx); this.words = TEXT[langOf(ctx)];
    this.field = setup.field ?? new Field(setup.size, this.set.pure, () => ctx.random.next());
    this.time = setup.time ?? 0;
    ctx.world.spawn({ x: 0, y: 0, image: 'bg', size: { width: 1720, height: 968 }, layer: -8 });
    const a = this.area(), fit = Math.min(a.w / this.field.size.w, a.h / this.field.size.h);
    // A finger needs larger cells than a mouse.
    this.view = new View(ctx, this.field, a, ctx.input.device === 'touch' && fit < 44 ? 54 : 0);
    this.column();
    if (this.field.again && !this.field.clicks) this.apply(this.field.open(this.field.first));
    else if (!setup.field && !(this.set.tips & 1)) this.say(this.words.tipFirst, 600);
    else if (this.view.cell > this.view.fit + 1 && !(this.set.tips & 8)) { this.learnt(8); this.say(pick(ctx, this.words.tipMove), 6); }
  }
  /** The middle of the column. */
  private get side(): number { return (this.set.left ? -1 : 1) * (W / 2 - RAIL / 2); }
  private area(): Area {
    const small = this.field.size.h < 12;
    // A small board leaves a strip below for the first words.
    return { x: this.set.left ? RAIL / 2 : -RAIL / 2, y: small ? 16 : 0, w: W - RAIL - 26, h: small ? H - 62 : H - 18 };
  }
  private column(): void {
    const { words: w, side: x, ctx } = this, out = this.set.left ? -1 : 1, r = (this.rail = new Panel(ctx, 30, 0));
    r.plate(x + out * 600, 0, RAIL + 1200, 1600, '#1c120d', 0, -1);
    r.board(x, 0, RAIL, H, 'rail');
    r.picture(x - 32, 224, 'ic-mine', 42);
    r.light(x, 184, w.time, 16, PAL.haze);
    // The switch: what a tap or the left button does.
    const lit: Actor[] = [];
    ([['tile1', w.dig, false], ['ic-flag', w.flag, true]] as const).forEach(([image, name, flag], k) => {
      const y = 78 - k * 82, b = r.button(x, y, 122, 74, 'dark', () => { this.flagging = flag; hear(ctx, 'tap'); this.paint(); }), l = r.board(x, y, 122, 74, 'lit', 3);
      let word = r.light(x + 26, y, name, 21);
      if (word.width > 58) { const fit = (21 * 58) / word.width; r.drop(word); word = r.light(x + 26, y, name, fit); }
      lit.push(l); b.parts.push(l, r.picture(x - 30, y, image, flag ? 48 : 38), word);
    });
    this.paint = () => { lit[0].visible = !this.flagging; lit[1].visible = this.flagging; };
    this.paint();
    if (this.view.zooms) for (const s of [-1, 1]) r.button(x + s * 32, -88, 58, 50, 'side', () => { hear(ctx, 'tap'); this.view.zoom(s < 0 ? 1 / 1.35 : 1.35); }, s < 0 ? '-' : '+', 32);
    r.button(x, -152, 124, 54, 'side', () => { hear(ctx, 'tap'); this.fresh(); }, w.fresh, 20);
    r.button(x, -216, 124, 54, 'side', () => { hear(ctx, 'tap'); this.pause(); }, w.menu, 20);
    this.count();
  }
  private count(): void {
    const { digits: d, rail: r, side: x } = this, n = this.field.result === 'won' ? 0 : this.field.size.mines - this.field.flags, s = Math.min(9999, Math.floor(this.time));
    if (n !== d.count) { r.drop(d.mines); d.count = n; d.mines = r.light(x + 22, 224, String(n), 32, PAL.paper, { font: 'number' }); }
    if (s !== d.second) { r.drop(d.time); d.second = s; d.time = r.light(x, 152, String(s), 32, PAL.gold, { font: 'number' }); }
  }
  /** Words at the lower or upper edge of the board; taps go through them. */
  private say(text: string, seconds: number, high = false): void {
    this.hush();
    const p = new Panel(this.ctx, 40), a = this.area(), y = (high ? 1 : -1) * (H / 2 - 26), t = p.light(a.x, y, text, 19), k = Math.min(1, (a.w - 40) / t.width);
    t.scaleX = t.scaleY = k;
    p.board(a.x, y, t.width * k + 40, 38, 'dark');
    this.toast = { panel: p, since: this.ctx.time.now, until: this.ctx.time.now + seconds };
  }
  /** Where words do not hide the cell they speak of. */
  private sayBy(i: number, text: string, seconds: number): void { this.say(text, seconds, this.view.spot(i).y < 0); }
  private hush(): void { this.toast?.panel.close(); this.toast = null; }
  private learnt(bit: number): void { this.set.tips |= bit; setSettings(this.ctx, this.set); }
  private fresh(size = this.setup.size, kind = this.setup.kind): void { setLeft(this.ctx, null); this.field.result ||= 'lost'; this.ctx.goto('play', { kind, size } satisfies Setup); }
  private keep(): void { this.kept = 0; if (this.field.dealt && !this.field.result) setLeft(this.ctx, { kind: this.setup.kind, time: this.time, field: this.field.keep() }); }

  // ───────── Moves ─────────
  /** A press on a cell; `other` is the long press, which does what the switch does not. */
  private act(i: number, other: boolean): void {
    if (i < 0 || this.field.result || this.dealing >= 0) return;
    this.unhint();
    if (this.field.shown[i] >= 0) this.around(i); else if (this.field.dealt && this.flagging !== other) this.flag(i); else this.dig(i);
  }
  private dig(i: number): void {
    const f = this.field;
    if (!f.dealt) { this.dealing = i; this.hush(); this.lay(); return; }
    if (f.shown[i] === FLAG) { hear(this.ctx, 'no', { volume: 0.6 }); return; }
    if (f.mine[i]) this.fell = f.advise().sure ? 'seen' : 'guess';
    this.apply(f.open(i));
  }
  private lay(): void {
    const i = this.dealing;
    if (!this.field.deal(i, 14)) { if (!this.toast) this.say(this.words.laying, 60); return; }
    this.dealing = -1; this.hush();
    this.ctx.platform.event('level_start', { level: this.setup.kind + 1 });
    this.apply(this.field.open(i));
    if (this.field.pure && !this.field.logic) this.say(this.words.mayGuess, 6);
    else if (!(this.set.tips & 1)) { this.learnt(1); this.say(pick(this.ctx, this.words.tipFlag), 14); }
  }
  private around(i: number): void {
    const f = this.field;
    if (!f.round(i).length) return;
    if (!f.full(i)) { hear(this.ctx, 'no', { volume: 0.6 }); this.sayBy(i, this.words.needFlags, 2.5); return; }
    this.learnt(4); this.fell = 'flag';
    this.apply(f.chord(i));
  }
  private flag(i: number): void {
    const f = this.field;
    if (!f.dealt || !f.mark(i, this.set.ask)) return;
    const on = f.shown[i] === FLAG;
    hear(this.ctx, on ? 'flag' : 'unflag', { volume: 0.8 });
    this.view.marked(i); this.count(); this.keep();
    // The first number that has all its flags is the moment to speak of the short way.
    const n = on && !(this.set.tips & 4) ? f.near[i].find((j) => f.full(j) && f.round(j).length) : undefined;
    if (n !== undefined) { this.learnt(4); this.point(n); this.hinted = true; this.sayBy(n, this.words.tipChord, 9); }
  }
  /** The right button always sets a flag, whatever the switch says. */
  private other(i: number): void { if (i < 0 || this.field.result) return; this.unhint(); if (this.field.shown[i] < 0) this.flag(i); else this.around(i); }
  private apply(m: Move | null): void {
    if (!m) return;
    const runs = m.open.length ? this.view.opened(m.open) : 0, many = m.open.length > 5;
    if (m.hit < 0) hear(this.ctx, many ? 'area' : 'open', { volume: many ? 0.8 : 0.7 });
    this.count();
    if (this.field.result) this.finish(runs); else this.keep();
  }
  private finish(runs: number): void {
    const f = this.field, { ctx } = this, { kind } = this.setup, won = f.result === 'won', counts = !f.hints && !f.again;
    setLeft(ctx, null); this.hush(); this.cursor = -1; this.hinted = false; this.view.ring([]);
    this.best = counts && record(ctx, kind, won, this.time);
    // Boards differ, so the ranking goes by cells of thought a second, not by the bare time.
    if (won && counts && kind < 3) ctx.platform.rank.submit(Math.round((f.least() / Math.max(0.5, this.time)) * 1000), ['beginner', 'intermediate', 'expert'][kind]);
    ctx.platform.event('level_end', { level: kind + 1, won, seconds: Math.round(this.time) });
    hear(ctx, won ? 'won' : 'lost', { volume: 0.8 });
    if (this.best) ctx.time.after(1.5, () => hear(ctx, 'best', { volume: 0.7 }));
    ctx.time.after(won ? runs : 0, () => { this.ending = this.view.finish(() => { if (this.quiet <= 0) { this.quiet = 0.05; hear(ctx, 'reveal'); } }); });
  }
  /** Shows a cell that is certain and the numbers that prove it. */
  private hint(): void {
    const f = this.field, w = this.words;
    if (f.result || this.dealing >= 0) return;
    hear(this.ctx, 'hint', { volume: 0.7 });
    if (!f.dealt) { this.say(w.hintFirst, 4); return; }
    const a = f.advise();
    f.hints++; this.keep();
    if (a.cell < 0) { this.say(w.hintNone, 8); return; }
    this.view.show(a.cell); this.hinted = true; if (this.cursor >= 0) this.cursor = a.cell;
    this.view.ring([...a.why.map((i) => ({ i, color: BLUE })), { i: a.cell, color: GOLD }]);
    this.sayBy(a.cell, a.kind === 'wrong' ? w.hintWrong : !a.why.length ? w.hintCount : a.kind === 'safe' ? w.hintSafe : w.hintMine, 600);
  }
  /** The next move takes the hint away, and any words that could be read by now. */
  private unhint(): void {
    if (this.toast && this.ctx.time.now - this.toast.since > 2.5) this.hush();
    if (this.hinted) { this.hinted = false; this.point(this.cursor); this.hush(); }
  }
  private point(i: number): void { this.view.ring(i >= 0 ? [{ i, color: CURSOR }] : []); }

  // ───────── Panels ─────────
  private show(p: Panel | null): void { this.over?.close(); this.over = p; if (!p) this.ctx.platform.mayLeave(false); this.grip = null; this.pinch = null; this.view.press([]); }
  private pause(): void {
    const { ctx, words: w } = this;
    if (this.field.result) { this.card(); return; }
    this.keep();
    const p = new Panel(ctx, 60), go = (fn: () => void) => (): void => { hear(ctx, 'tap'); fn(); }, on = (): void => this.show(null);
    // Nobody works out the board while the clock stands.
    p.plate(0, 0, 3000, 1600, '#17100cff');
    p.board(0, 0, 440, 460); p.text(0, 178, w.pause, 38, PAL.ink, 'center', undefined, { font: 'title' });
    p.button(0, 110, 324, 62, 'main', go(on), w.resume, 26);
    p.button(-83, 42, 158, 56, 'side', go(() => { on(); this.hint(); }), w.hint, 21);
    p.button(83, 42, 158, 56, 'side', go(() => this.fresh()), w.fresh, 21);
    p.button(-83, -24, 158, 56, 'side', go(() => this.show(helpPanel(ctx, () => this.pause()))), w.help, 21);
    p.button(83, -24, 158, 56, 'side', go(() => this.show(settingsPanel(ctx, () => { if (!this.changed()) this.pause(); }))), w.settings, 21);
    p.button(0, -92, 324, 56, 'side', go(() => { this.keep(); ctx.goto('title'); }), w.home, 21);
    p.text(0, -160, this.field.dealt ? w.leave : this.words.tipFirst, 16, PAL.dim, 'center', 360);
    p.back = go(on);
    this.show(p); ctx.platform.mayLeave(true);
  }
  /** New settings that change the board or its place take a new start; true if so. */
  private changed(): boolean {
    const was = this.set, f = this.field;
    this.set = settings(this.ctx);
    if (was.left === this.set.left && (f.dealt || was.pure === this.set.pure)) return false;
    this.ctx.goto('play', (f.dealt ? { ...this.setup, field: f, time: this.time } : { kind: this.setup.kind, size: this.setup.size }) satisfies Setup);
    return true;
  }
  private card(): void {
    const { ctx, words: w, field: f } = this, { kind } = this.setup, won = f.result === 'won', p = new Panel(ctx, 60, 0.45), go = (fn: () => void) => (): void => { hear(ctx, 'tap'); fn(); };
    this.ending = 0;
    p.plate(0, 0, 3000, 1600, '#17100c70');
    p.board(0, 0, 510, 410);
    p.text(0, 146, won ? w.won : w.lost, 44, won ? PAL.teal : PAL.red, 'center', undefined, { font: 'title' });
    if (won) {
      if (this.best) p.text(0, 104, w.record, 21, PAL.red);
      p.text(-16, 62, w.time, 20, PAL.dim, 'right'); p.text(16, 63, clock(this.time), 32, PAL.ink, 'left', undefined, { font: 'number' });
      p.text(-16, 22, w.presses, 20, PAL.dim, 'right'); p.text(16, 22, w.pressesOf(f.least(), f.clicks), 21, PAL.ink, 'left');
    } else {
      p.text(0, 76, w.restCells(f.rest), 24, PAL.ink);
      if (this.fell) p.text(0, 34, { seen: w.couldSee, guess: w.wasGuess, flag: w.wrongFlag }[this.fell], 18, PAL.dim, 'center', 430);
    }
    if (f.hints || f.again) p.text(0, -15, w.uncounted, 15, PAL.dim, 'center', 440);
    const step = won && kind < 2;
    p.button(won && !step ? 0 : -114, -70, won && !step ? 300 : 218, 62, 'main', go(() => this.fresh()), w.more, 24);
    if (step) p.button(114, -70, 218, 62, 'side', go(() => this.fresh(SIZES[kind + 1], kind + 1)), w.next(w.sizes[kind + 1]), 21);
    if (!won) p.button(114, -70, 218, 62, 'side', go(() => ctx.goto('play', { kind, size: this.setup.size, field: f.replay() } satisfies Setup)), w.same, 21);
    p.button(-114, -140, 218, 54, 'side', go(() => this.show(null)), w.look, 20);
    p.button(114, -140, 218, 54, 'side', go(() => ctx.goto('title')), w.home, 20);
    p.back = go(() => this.show(null));
    this.show(p);
  }

  // ───────── Every picture ─────────
  update(dt: number): void {
    const { ctx, over: p } = this, { pointer } = ctx.input, now = performance.now(), real = (now - this.last) / 1000;
    this.last = now; this.quiet -= dt;
    this.view.update(dt);
    if (p) { p.update(dt); if (pointer.pressed) p.press(pointer.x, pointer.y); else p.keys(); return; }
    if (this.toast && ctx.time.now > this.toast.until) { if (this.hinted) this.unhint(); else this.hush(); }
    if (this.dealing >= 0) { this.lay(); return; }
    // The true time, also where pictures come slowly; a page that slept is not counted.
    if (this.field.dealt && !this.field.result) { this.time += real < 1 ? real : dt; this.count(); if ((this.kept += dt) > 4) this.keep(); }
    if (this.ending > 0 && (this.ending -= dt) <= 0) { this.card(); return; }
    this.fingers(dt);
    if (!this.over) this.keys(dt);
  }
  private fingers(dt: number): void {
    const { input } = this.ctx, p = input.pointer, two = input.pointers.filter((f) => f.down);
    if (two.length >= 2) {
      const [a, b] = two, far = Math.hypot(a.x - b.x, a.y - b.y), x = (a.x + b.x) / 2, y = (a.y + b.y) / 2;
      if (this.pinch) { this.view.pan(x - this.pinch.x, y - this.pinch.y); if (this.pinch.far > 0) this.view.zoom(far / this.pinch.far, x, y); }
      // What became a zoom never opens a cell.
      this.pinch = { far, x, y }; this.grip = null; this.view.press([]);
      return;
    }
    if (this.pinch) { if (!two.length) this.pinch = null; return; }
    if (p.pressed) {
      if (this.rail.press(p.x, p.y) || (this.set.left ? p.x < -W / 2 + RAIL : p.x > W / 2 - RAIL)) return;
      this.grip = { x: p.x, y: p.y, px: p.x, py: p.y, age: 0, frames: 0, button: 0, slid: false, done: false };
      if (this.cursor >= 0) { this.cursor = -1; if (!this.hinted) this.point(-1); }
    }
    const h = this.grip;
    if (!h) return;
    h.age += dt; h.frames++;
    // The button of the mouse may come one picture before or after its press.
    if (h.frames < 4 && !h.button) h.button = input.down('alt') || input.pressed('alt') ? 2 : input.down('mid') || input.pressed('mid') ? 1 : 0;
    const i = this.view.at(h.x, h.y), closed = i >= 0 && this.field.shown[i] < 0;
    if (h.button === 2 && !h.done) { h.done = true; this.view.press([]); this.other(i); }
    if (p.down) {
      if (h.done) return;
      if (!h.slid && Math.hypot(p.x - h.x, p.y - h.y) > SLIP) { h.slid = true; this.view.press([]); }
      if (h.slid) { this.view.pan(p.x - h.px, p.y - h.py); h.px = p.x; h.py = p.y; return; }
      if (this.field.result) return;
      if (h.frames === 3 && i >= 0) this.view.press(!closed ? this.field.round(i) : this.flagging ? [] : [i]);
      // On glass only: with a mouse one may think while holding.
      if (h.age > HOLD && !h.button && input.device === 'touch' && closed && this.field.dealt) { h.done = true; this.view.press([]); this.act(i, true); }
      return;
    }
    // Lifted at once: one more picture is waited for, it may have been the right button.
    if (h.frames < 3 && !h.button) return;
    this.view.press([]); this.grip = null;
    if (h.done || h.slid || i < 0) return;
    if (h.button === 0) this.act(i, false); else if (!closed) this.act(i, false);
  }
  private keys(dt: number): void {
    const { input } = this.ctx, { w, h } = this.field.size, middle = Math.floor(h / 2) * w + Math.floor(w / 2);
    if (input.pressed('pause') || input.pressed('back')) { this.pause(); return; }
    if (input.pressed('fresh')) { this.fresh(); return; }
    if (input.pressed('hint')) { this.hint(); return; }
    if (input.pressed('larger')) this.view.zoom(1.2);
    if (input.pressed('smaller')) this.view.zoom(1 / 1.2);
    if (this.field.result) { if (input.pressed('ok') && this.ending <= 0) this.card(); return; }
    const s = input.stick('move'), way = (v: number): number => (v > 0.5 ? 1 : v < -0.5 ? -1 : 0), x = way(s.x), y = way(s.y), turned = x !== this.step.x || y !== this.step.y;
    this.step.wait -= dt; this.step.x = x; this.step.y = y;
    const ok = input.pressed('ok'), flag = input.pressed('flag');
    if (this.cursor < 0) {
      // The first key only shows where the cursor is.
      if (((x || y) && turned) || ok || flag) { this.cursor = middle; this.step.wait = 0.26; this.unhint(); this.point(middle); this.view.show(middle); }
      return;
    }
    if ((x || y) && (turned || this.step.wait <= 0)) {
      this.step.wait = turned ? 0.26 : 0.075;
      const cx = Math.max(0, Math.min(w - 1, (this.cursor % w) + x)), cy = Math.max(0, Math.min(h - 1, Math.floor(this.cursor / w) - y));
      this.cursor = cy * w + cx;
      if (this.hinted) this.unhint();
      this.point(this.cursor); this.view.show(this.cursor);
    }
    if (ok) this.act(this.cursor, false); else if (flag) this.other(this.cursor);
  }
  leave(): void { this.keep(); }
}
