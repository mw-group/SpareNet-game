// One's own book: a page, 24 squares of paper, every piece one has met, and somebody to show it to.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { Desk, edgeY, KX } from './desk';
import { paper, shuts, type Piece } from './fold';
import { OWN_SHEET } from './pages-data';
import { DrawSheet, helpSheet, pieceSheet } from './sheets-ui';
import { Sheet, Talk } from './side';
import { hear } from './sounds';
import { books, keep, memory, ownPages, weekNumber, type Leaf, type Memory } from './store';
import { Panel } from './ui';
import { langOf, TEXT, type Words } from './words';

export class Own {
  private ctx: Ctx;
  private w: Words;
  private mem: Memory;
  private at = 0;
  private desk: Desk;
  private hud: Panel;
  private side: Panel;
  private over: { update(dt: number): void } | null = null;
  private sheet: Sheet;
  private talk: Talk;
  private showing = false;
  private flag: Actor;
  private walk = false;
  constructor(ctx: Ctx) {
    this.ctx = ctx; this.w = TEXT[langOf(ctx)]; this.mem = memory(ctx); prepare(ctx, ['table', 'pause', 'photo', 'done']); ctx.world.spawn({ x: 0, y: 0, image: 'table', layer: -20 }); ctx.audio.loop('room', { volume: 0.8 }); ctx.platform.mayLeave(false); this.desk = new Desk(ctx); this.hud = new Panel(ctx, 40, 0.3); this.side = new Panel(ctx, 40, 0.3); this.sheet = new Sheet(ctx, this.hud, -522, 306, OWN_SHEET); this.talk = new Talk(ctx, this.hud); this.hud.button(600, 318, 68, 64, 'side', () => this.pause()); this.hud.picture(600, 320, 'pause', 36); this.flag = ctx.world.spawn({ x: KX, y: 0, shape: { kind: 'rect', width: 60, height: 10, color: PAL.coral, radius: 6 }, layer: 34 }); this.desk.onChange = () => this.save(); this.desk.onJam = () => this.talk.say(this.w.jam[1]); const free = Array.from({ length: ownPages(this.mem) }, (_, i) => i).find((i) => !this.mem.own[i]?.all.length); this.open(free ?? 0);
  }
  private get leaf(): Leaf { return (this.mem.own[this.at] ??= { all: [] }); }
  private open(i: number): void { const n = ownPages(this.mem); this.at = (i + n) % n; for (let k = 0; k <= this.at; k++) this.mem.own[k] ??= { all: [] }; const d = this.desk; d.edit = !this.showing; d.painted = false; d.set(this.leaf.all); d.angle = this.showing ? 0 : 60; d.goal = this.showing ? [] : [90]; d.painted = this.showing; d.pose(); hear(this.ctx, 'page'); this.talk.line(`${this.w.week}${langOf(this.ctx) === 'en' ? ': ' : '：'}${this.w.weekly[weekNumber() % this.w.weekly.length]}`); this.build(); if (!this.leaf.all.length && !this.showing) this.talk.say(this.w.empty, 'jia', 4); }
  private save(): void { this.sheet.show(paper(this.desk.all)); keep(this.ctx); }
  private build(): void {
    this.side.close(); this.walk = false; const p = (this.side = new Panel(this.ctx, 40, 0.1)), w = this.w, n = books(this.mem), d = this.desk; this.sheet.show(paper(d.all)); const m = this.leaf.mark; this.flag.alpha = m !== undefined ? 1 : 0; this.flag.y = edgeY(m ?? 0); const y = this.sheet.bottom - 72; p.text(-522, y, w.pages(this.at + 1), 27, { color: PAL.ink }); p.plate(-522, y, 226, 58, 'slip', 1); p.button(-580, y - 82, 108, 74, 'side', () => this.open(this.at - 1), '◀', 30); p.button(-464, y - 82, 108, 74, 'side', () => this.open(this.at + 1), '▶', 30);
    p.button(-522, y - 178, 226, 84, this.showing ? 'main' : 'side', () => { if (!this.showing && !d.all.length) { this.talk.say(w.empty); return; } if (!this.showing && !shuts(d.all)) { this.talk.say(w.jam[0]); return; } this.showing = !this.showing; this.open(this.at); if (this.showing) this.talk.say(['“你藏了什么？别告诉我。”', '「何をかくした？ 言うなよ。」', '"What have you hidden? No, don\'t tell me."'][['zh', 'ja', 'en'].indexOf(langOf(this.ctx))], 'grandpa', 4); }, this.showing ? w.edit : w.showIt, 28); if (this.showing) { p.button(-522, y - 274, 226, 78, 'side', () => { void this.ctx.platform.photo({ name: 'pop-up' }); }, w.photo, 28); p.first = 2; return; }
    const act: [string, () => void][] = [[w.add, () => this.choose()]]; if (d.all.length) { act.push([w.out, () => { d.remove(d.sel); hear(this.ctx, 'slide'); this.save(); this.build(); }], [w.side, () => { const q = d.all[d.sel], wide = q.to - q.from; if (wide === 2) return; q.from = (q.from + 1) % (3 - wide); q.to = q.from + wide; hear(this.ctx, 'slide'); d.pose(); this.save(); }], [w.tint, () => { const q = d.all[d.sel]; q.tint = ((q.tint ?? 0) + 1) % 6; d.painted = false; this.tinted = 1.6; d.painted = true; d.pose(); this.save(); }]); if (n >= 2) act.push([w.mark, () => { this.leaf.mark = this.leaf.mark === undefined || Math.abs(this.leaf.mark - d.angle) > 4 ? Math.round(d.angle) : undefined; this.save(); this.build(); this.talk.say(w.marked); }]); } act.forEach(([t, fn], i) => p.button(502, 230 - i * 90, 252, 78, i ? 'side' : 'main', fn, t, 28)); p.first = p.buttons.length - act.length;
  }
  private tinted = 0;
  private choose(): void { const back = (): void => { this.over = null; }; this.over = pieceSheet(this.ctx, (id, wide) => { back(); this.put({ id, from: wide === 3 ? 0 : wide === 2 ? 0 : 1, to: wide === 3 ? 2 : 1, d: 1, h: ['stage'].includes(id) ? 2 : 4 }); }, books(this.mem) >= 4 ? () => { this.over = new DrawSheet(this.ctx, (shape) => { back(); this.put({ id: 'own', from: 1, to: 1, d: 1, h: 4, shape }); }, back); } : null, back); }
  /** Puts it on the first free row. */
  private put(p: Piece): void { const all = this.desk.all; for (let d = 1; d < 9; d++) if (!all.some((q) => q.d === d && q.from <= p.to && q.to >= p.from)) { p.d = d; break; } this.desk.add(p); hear(this.ctx, 'cut'); this.save(); this.build(); this.ctx.platform.event('made', { page: this.at }); }
  private pause(): void { const w = this.w, p = new Panel(this.ctx, 80, 0.2), shut = (): void => { p.close(); this.over = null; this.ctx.platform.mayLeave(false); }; this.over = p; this.ctx.platform.mayLeave(true); p.veil('#1c2c34a0'); p.plate(0, 0, 560, 600, 'sheet'); p.text(0, 236, w.pause, 46, { color: PAL.coral, fit: 460 }); ([[w.resume, shut], [w.help, () => { p.close(); this.over = helpSheet(this.ctx, () => { this.over = null; }); }], [w.clear, () => { this.mem.own[this.at] = { all: [] }; keep(this.ctx); shut(); this.open(this.at); }], [w.board, () => this.ctx.goto('shelf')]] as [string, () => void][]).forEach(([t, fn], i) => p.button(0, 142 - i * 104, 400, 84, i ? 'side' : 'main', fn, t, 32)); p.back = shut; }
  hands(dt: number): void {
    const { input } = this.ctx; if (this.walk || !this.desk.all.length) { if (input.pressed('help') || (this.walk && input.pressed('back'))) { this.walk = false; this.side.mark = -1; return; } if (input.pressed('pause')) { this.pause(); return; } if (this.side.keys()) { this.walk = this.side.mark >= 0; return; } } else { if (input.pressed('help')) { this.walk = true; this.side.mark = this.side.first; return; } if (input.pressed('pause') || input.pressed('back')) { this.pause(); return; } if (input.pressed('ok') && !this.desk.turning) { this.desk.fold(); return; } this.desk.keys(dt); } const p = input.pointer; if (p.pressed) { if (this.side.press(p.x, p.y) || this.hud.press(p.x, p.y)) return; if (this.tinted > 0) { this.tinted = 0; this.desk.painted = false; this.desk.pose(); } } this.desk.pointer();
  }
  update(dt: number): void { this.talk.update(dt); this.desk.update(dt); if (this.tinted > 0) { this.tinted -= dt; if (this.tinted <= 0) { this.desk.painted = this.showing; this.desk.pose(); } } if (this.over) { this.over.update(dt); return; } this.side.update0(dt); this.hud.update0(dt); this.hands(dt); }
}
