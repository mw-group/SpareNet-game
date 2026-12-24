// Title, the board of samples, the old charts, and the shop with its wall.
import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { PAL, prepare } from './art';
import { copy, draftOf, type Draft } from './cloth';
import { SAMPLES } from './samples';
import { colorOf, helpSheet, madeOf } from './sheets-ui';
import { hear } from './sounds';
import { dayNumber, has, isOpen, keep, memory, nextCloth } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';
import { MILK, NIGHT, pairOf, weave } from './yarn';

/** The whole screen is one cloth; every few seconds one square is moved and all of it answers. */
export class Title {
  private ctx: Ctx;
  private panel: Panel;
  private over: Panel | null = null;
  private d: Draft = draftOf(SAMPLES[6]);
  private at = 0;
  private wait = 2.6;
  private two: Actor[];
  constructor(ctx: Ctx) {
    this.ctx = ctx; const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), n = nextCloth(mem), begun = mem.done.length > 0 || Object.keys(mem.work).length > 0; ctx.platform.mayLeave(true); ctx.audio.loop('morning', { volume: 0.8 }); this.paint('title-a'); this.two = [ctx.world.spawn({ x: 0, y: 0, image: 'title-a', layer: -20 }), ctx.world.spawn({ x: 0, y: 0, image: 'title-a', layer: -19 })]; this.two[1].alpha = 0;
    const p = (this.panel = new Panel(ctx, 40, 0.2)), t = p.text(0, 176, w.title, lang === 'en' ? 128 : 124, { font: 'title', color: PAL.madder, fit: 860 }); p.plate(0, 150, Math.max(720, t.width + 110), 280, 'sheet'); p.text(0, 70, w.line, 28, { color: PAL.ink, fit: 700 }); p.button(0, -96, 460, 112, 'main', () => (n >= 0 ? ctx.goto('loom', { sample: n }) : ctx.goto('samples')), begun ? w.go : w.start, 40); p.button(-120, -236, 220, 84, 'side', () => ctx.goto('samples'), w.samples, 29); p.button(120, -236, 220, 84, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 29); prepare(ctx, ['room']);
  }
  private paint(name: string): void { paint(this.ctx).write(name, weave(this.d, (_, v) => (v ? '#e9dcc0' : '#2f5f9e'), 64, 36, 20), { width: 1280, height: 720 }); }
  update(dt: number): void { this.wait -= dt; if (this.wait < 0 && !this.over) { this.wait = 4.2; const to = SAMPLES[[6, 9, 14, 16, 10, 18][Math.floor(this.at / 3) % 6]], g = draftOf(to), r = (['t', 'p', 'a'] as const)[this.at % 3]; this.d[r] = [...g[r]]; if (r === 'a') this.d.b = [...g.b]; this.at++; const [a, b] = this.two; a.setImage(this.at % 2 ? 'title-a' : 'title-b'); this.paint(this.at % 2 ? 'title-b' : 'title-a'); b.setImage(this.at % 2 ? 'title-b' : 'title-a'); b.alpha = 0; void b.tween({ alpha: 1 }, 1.6, 'in-out'); } (this.over ?? this.panel).update(dt); }
}
/** Twenty small cloths on three rods, and the ways to the other rooms behind them. */
export class Samples {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], mem = memory(ctx), n = nextCloth(mem); prepare(ctx, ['rods', 'done', 'peg', 'cut', 'mei']); ctx.platform.mayLeave(true); ctx.audio.loop('morning', { volume: 0.6 }); ctx.world.spawn({ x: 0, y: 0, image: 'rods', layer: -20 }); const p = (this.panel = new Panel(ctx, 40, 0.2)), t = p.text(0, 308, w.samples, 50, { font: 'title', color: PAL.madder, fit: 500 }); p.plate(0, 306, t.width + 60, 74, 'sheet', 1); p.button(-544, 308, 160, 70, 'side', () => ctx.goto('title'), w.home, 24);
    for (let i = 0; i < 20; i++) { const x = -539 + (i % 8) * 154, y = 176 - Math.floor(i / 8) * 200, c = pairOf(i); if (!isOpen(mem, i)) { p.picture(x, y + 58, 'peg', 40, 36, -34); continue; } paint(ctx).write(`swatch${i}`, weave(draftOf(SAMPLES[i]), (_, v) => c[v], 20, 16, 12, (_, Y) => (Y > 0.965 ? 0.5 : 1)), { width: 130, height: 104 }); const a = p.picture(x, y + 12, `swatch${i}`, 130, 104), l = p.text(x, 0, w.names[i], 26, { color: PAL.ink, ...(w.names[i].includes(' ') ? { width: 142 } : { fit: 142 }) }), H = l.height + 6, parts = [a, l, p.plate(x, y - 48 - H / 2, 150, H, i === n ? 'next' : 'tag', 2)]; l.y = y - 48 - H / 2; if (mem.done.includes(i)) { parts.push(p.plate(x + 50, y - 24, 40, 40, 'main', 5), p.picture(x + 50, y - 22, 'done', 28, 28, 7)); } p.spot(x, y, 150, 178, () => ctx.goto('loom', { sample: i }), parts); if (i === n) p.first = p.buttons.length - 1; }
    const doors: [string, () => void, boolean][] = [[w.loom, () => ctx.goto('loom', { free: true }), has(mem, 'free')], [w.shop, () => ctx.goto('shop'), has(mem, 'free')], [mem.days.includes(dayNumber()) ? w.dayDone : w.day, () => ctx.goto('loom', { day: true }), mem.done.length >= 20 || has(mem, 'charts')], [w.charts, () => ctx.goto('charts'), has(mem, 'charts')]]; doors.forEach(([t, fn, on], i) => { if (on) p.button(231 + (i % 2) * 234 + (i % 2 ? 3 : 0), -178 - Math.floor(i / 2) * 104, 222, 88, 'side', fn, t, 27); }); if (n < 0) p.first = p.buttons.length - 1; p.back = () => ctx.goto('title');
  }
  update(dt: number): void { this.panel.update(dt); }
}
/** Twelve old charts, of which half cannot be read any more. */
export class Charts {
  private panel: Panel;
  constructor(ctx: Ctx) { const w = TEXT[langOf(ctx)], mem = memory(ctx), en = langOf(ctx) === 'en'; prepare(ctx, ['desk', 'done']); ctx.platform.mayLeave(true); ctx.audio.loop('morning', { volume: 0.6 }); ctx.world.spawn({ x: 0, y: 0, image: 'desk', layer: -20 }); const p = (this.panel = new Panel(ctx, 40, 0.2)); const t = p.text(0, 308, w.charts, 50, { font: 'title', color: PAL.madder, fit: 500 }); p.plate(0, 306, t.width + 60, 74, 'sheet', 1); p.button(-544, 308, 160, 70, 'side', () => ctx.goto('samples'), w.samples, 26); w.says.forEach((s, i) => { const x = -412 + (i % 3) * 412, y = 180 - Math.floor(i / 3) * 146, a = p.text(x, y, s.replace(/\n(?=.*\n)/g, en ? ' ' : ''), 23, { color: '#4a3424', width: 356 }), b = p.plate(x, y, 398, 134, 'side', 2), parts = [a, b]; if (mem.charts.includes(i)) parts.push(p.plate(x + 178, y + 46, 40, 40, 'main', 5), p.picture(x + 178, y + 48, 'done', 28, 28, 7)); p.spot(x, y, 398, 134, () => ctx.goto('loom', { chart: i }), parts); }); p.first = 1 + Math.max(0, w.says.findIndex((_, i) => !mem.charts.includes(i))); p.back = () => ctx.goto('samples'); }
  update(dt: number): void { this.panel.update(dt); }
}
/** Everything one has made, on 24 hooks, and somebody who has come in. */
export class Shop {
  private panel: Panel;
  private over: Panel | null = null;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], mem = memory(ctx); prepare(ctx, ['shop', 'peg', 'mei', 'roy', 'moon']); ctx.platform.mayLeave(true); ctx.audio.loop('morning', { volume: 0.6 }); ctx.world.spawn({ x: 0, y: 0, image: 'shop', layer: -20 }); const p = (this.panel = new Panel(ctx, 40, 0.25)), t = p.text(-120, 312, w.shop, 48, { font: 'title', color: PAL.madder, fit: 400 }); p.plate(-120, 310, t.width + 60, 72, 'sheet', 1); p.button(-544, 310, 160, 70, 'side', () => ctx.goto('samples'), w.samples, 26); p.button(512, 310, 220, 76, 'main', () => ctx.goto('loom', { free: true }), w.loom, 28);
    for (let i = 0; i < 24; i++) { const x = -556 + (i % 8) * 126, y = 146 - Math.floor(i / 8) * 190, it = mem.wall[i]; if (!it) { p.picture(x, y + 60, 'peg', 40, 36, -34); continue; } const a = p.picture(x, y, madeOf(ctx, `wall${i}`, it, (a, v) => it.dye[(a ? 0 : 2) + v], it.cut, 152, 10), 152); p.spot(x, y, 124, 150, () => this.look(ctx, i), [a]); } p.first = 1;
    // One after the other they come in: Mei, Roy, and little Moon who only wants plain ones.
    const k = mem.visits, who = k % 3, lines = [w.mei, w.roy, w.moon][who]; if (mem.wall.length) { p.picture(522, -168, ['mei', 'roy', 'moon'][who], 180, 200, -20); const s = p.text(512, 76, lines[Math.floor(k / 3) % 3], 24, { color: PAL.ink, width: 214 }); p.plate(512, 76, 238, s.height + 40, 'note', 1); } else { const s = p.text(-116, 30, w.empty, 28, { color: PAL.ink, width: 560 }); p.plate(-116, 30, s.width + 60, s.height + 40, 'note', 1); } p.back = () => ctx.goto('samples'); void MILK; void NIGHT; void colorOf;
  }
  private look(ctx: Ctx, i: number): void { const w = TEXT[langOf(ctx)], mem = memory(ctx), it = mem.wall[i], p = (this.over = new Panel(ctx, 80, 0.2)), close = (): void => { p.close(); this.over = null; }; p.veil('#2b314890'); p.plate(0, 0, 640, 680, 'sheet'); p.text(0, 288, w.cuts[it.cut], 44, { color: PAL.madder, font: 'title', fit: 500 }); p.picture(0, 40, madeOf(ctx, 'wall-big', it, (a, v) => it.dye[(a ? 0 : 2) + v], it.cut, 420, 12), 420); p.button(-150, -226, 280, 74, 'main', () => { mem.free = { d: copy(it.d), dye: [...it.dye], cut: 0 }; keep(ctx); ctx.goto('loom', { free: true }); }, w.putBack, 28); p.button(150, -226, 280, 74, 'side', () => { mem.wall.splice(i, 1); keep(ctx); hear(ctx, 'page'); ctx.goto('shop'); }, w.takeDown, 28); p.button(0, -304, 220, 60, 'side', close, w.close, 26); p.back = close; }
  update(dt: number): void { (this.over ?? this.panel).update(dt); }
}
