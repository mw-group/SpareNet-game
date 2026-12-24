// The brass plate beside the lift: twelve keys are the twelve days, below it the tool room, and what opens later.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { DAYS, KINDS, PRICES, type Item } from './days';
import { DRY } from './dry';
import { hear } from './sounds';
import { FRIEND, isOpen, keep, memory, nextDay, won } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export class Plate {
  private panel: Panel;
  private over: Panel | null = null;
  private note: Panel | null = null;
  private ctx: Ctx;
  private money: Actor;
  private shows: (() => void)[] = [];
  constructor(ctx: Ctx, data: { dry?: boolean }) {
    this.ctx = ctx; const w = TEXT[langOf(ctx)], mem = memory(ctx), p = (this.panel = new Panel(ctx, 10, 0.25)), next = nextDay(mem), all = next < 0; prepare(ctx, ['metal', 'key', 'key-lit', 'key-shut', 'lamp', 'lamp-on', 'coin', 'item-pipe', 'item-seat', 'item-brake', 'item-door']);
    ctx.world.spawn({ x: 0, y: 0, image: 'metal', size: { width: 720, height: 1280 }, layer: -9 }); p.button(-290, 566, 84, 76, 'side', () => ctx.goto('title'), '←', 38); p.text(-20, 568, w.panel, 42, { color: PAL.cream, font: 'title', fit: 380 }); p.plate(262, 566, 150, 70, 'strip'); p.picture(214, 566, 'coin', 40); this.money = p.text(276, 567, String(mem.money), 27, { color: PAL.honey, font: 'num' });
    DAYS.forEach((d, i) => {
      const x = -249 + (i % 4) * 166, y = 416 - Math.floor(i / 4) * 206, open = isOpen(mem, i), got = mem.days[i] ?? 0, parts: Actor[] = [p.picture(x, y, open ? (i === next ? 'key-lit' : 'key') : 'key-shut', 138, 142, 1), p.text(x, y + 8, String(i + 1), i > 8 ? 34 : 42, { color: open ? PAL.ink : '#a894c0', font: 'num' })]; void d;
      if (i === next) p.first = p.buttons.length; p.text(x, y - 88, w.names[i], 25, { color: open ? PAL.cream : '#a894c0', fit: 158 }); if (got) [1, 2, 4].forEach((bit, k) => p.picture(x - 30 + k * 30, y + 82, got & bit ? 'lamp-on' : 'lamp', 28));
      p.spot(x, y, 150, 176, () => { if (open) ctx.goto('play', { day: i }); else this.say(w.shut); }, parts);
    });
    if (won(mem, 0)) { p.text(-300, -178, w.shop, 32, { color: PAL.honey, align: 'left' }); const list = (['pipe', 'brake', 'door', 'seat'] as Item[]).filter((k) => k !== 'seat' || isOpen(mem, 3)); list.forEach((k, i) => this.bench(k, i % 2 ? 163 : -163, -262 - Math.floor(i / 2) * 124)); }
    const doors: [string, () => void][] = [[w.photo, () => this.photo()]]; if (all) doors.unshift([w.long, () => ctx.goto('play', { kind: 'long' })], [w.riddle, () => this.dry()]); if (won(mem, 0)) { if (all) p.first = p.buttons.length; const wide = all ? 208 : 320; doors.forEach(([t, fn], k) => p.button((k - (doors.length - 1) / 2) * (wide + 10), -520, wide, 82, all && k < 2 ? 'main' : 'calm', fn, t, 28)); }
    p.back = () => ctx.goto('title'); ctx.platform.mayLeave(true); if (data.dry) this.dry(); else if (all && !mem.told.includes('end')) { mem.told.push('end'); keep(ctx); ctx.time.after(0.5, () => this.finale()); }
  }
  private bench(k: Item, x: number, y: number): void {
    const { ctx, panel: p } = this, w = TEXT[langOf(ctx)], mem = memory(ctx), list = PRICES[k]; let price: Actor | null = null; const pic = (): Actor => coin;
    const b = p.button(x, y, 318, 112, 'side', () => { const c = list[mem.own[k]]; if (c === undefined) return; if (c > mem.money) { this.say(w.poor); return; } mem.money -= c; mem.own[k]++; keep(ctx); hear(ctx, 'buy', { volume: 0.5 }); this.shows.forEach((f) => f()); }), art = p.picture(x - 112, y + 4, `item-${k}`, 80, 74), coin = p.picture(x + 72, y - 32, 'coin', 30); b.parts.push(art);
    p.text(x - 62, y + 32, w.items[k][0], 28, { color: PAL.ink, align: 'left', fit: 205 }); p.text(x - 62, y, w.items[k][1], 24, { color: '#7a6a5a', align: 'left', fit: 205 }); const pips = list.map((_, i) => p.keep(ctx.world.spawn({ x: x - 54 + i * 18, y: y - 32, shape: { kind: 'rect', width: 13, height: 13, color: '#d4c0a0' }, layer: 16 }))), on = list.map((_, i) => p.keep(ctx.world.spawn({ x: x - 54 + i * 18, y: y - 32, shape: { kind: 'rect', width: 13, height: 13, color: PAL.teal }, layer: 17 }))); void pips;
    const show = (): void => { const n = mem.own[k], c = list[n]; on.forEach((a, i) => { a.visible = i < n; }); pic().visible = c !== undefined; p.drop(price); price = p.text(c === undefined ? x + 100 : x + 118, y - 32, c === undefined ? w.full : String(c), c === undefined ? 24 : 23, { color: c !== undefined && c <= mem.money ? '#1f7a3a' : '#7a6a5a', font: c === undefined ? 'text' : 'num', fit: 100 }); this.money.setText(String(mem.money)); }; this.shows.push(show); show();
  }
  private say(text: string): void { this.note?.close(); const p = (this.note = new Panel(this.ctx, 50, 0)), t = p.text(0, -600, text, 30, { color: PAL.cream, fit: 600 }); p.plate(0, -600, t.width + 60, 66, 'strip'); this.ctx.time.after(2.2, () => { if (this.note === p) { p.close(); this.note = null; } }); }
  private sheet(h: number, title: string): { p: Panel; close: () => void } { const p = (this.over = new Panel(this.ctx, 60, 0.25)), close = (): void => { p.close(); this.over = null; }; p.veil('#2b1c3aa0'); p.plate(0, 0, 684, h, 'sheet'); p.text(0, h / 2 - 66, title, 44, { color: PAL.wine, font: 'title', fit: 600 }); p.back = close; return { p, close }; }
  private dry(): void {
    const { ctx } = this, w = TEXT[langOf(ctx)], mem = memory(ctx), { p, close } = this.sheet(980, w.riddle); p.text(0, 356, w.riddleLine, 28, { color: PAL.ink, width: 580 }); let first = -1;
    DRY.forEach((d, i) => { const x = i % 2 ? 162 : -162, y = 236 - Math.floor(i / 2) * 142, best = mem.dry[i]; if (best === undefined && first < 0) { first = i; p.first = p.buttons.length; } p.button(x, y, 308, 126, best === undefined ? 'main' : 'side', () => ctx.goto('play', { dry: i })); p.text(x - 98, y + 4, String(i + 1), 40, { color: PAL.ink, font: 'num' }); p.text(x + 42, y + 22, w.least(d.stops), 26, { color: PAL.ink, fit: 180 }); if (best !== undefined) p.text(x + 42, y - 20, best <= d.stops ? w.best : w.stops(best), 24, { color: '#14776c', fit: 180 }); });
    p.button(0, -410, 300, 84, 'side', close, w.close, 30);
  }
  private photo(): void {
    const { ctx } = this, w = TEXT[langOf(ctx)], mem = memory(ctx), { p, close } = this.sheet(1160, w.photo), met = KINDS.filter((k) => mem.rides[k]); prepare(ctx, met.flatMap((k) => [`${k}-calm`, `${k}-glad`])); const said = p.text(0, -414, w.photoLine, 29, { color: PAL.wine, width: 600 }); let line = said;
    met.forEach((k, i) => { const x = -216 + (i % 3) * 216, y = 350 - Math.floor(i / 3) * 210, n = mem.rides[k] ?? 0, near = n >= FRIEND, parts = [p.plate(x, y, 200, 194, 'calm', 1), p.picture(x, y + 34, `${k}-${near ? 'glad' : 'calm'}`, k === 'piano' ? 144 : 86, k === 'piano' ? 96 : 108), p.text(x, y - 36, w.people[k][0], 26, { color: PAL.ink, fit: 180 }), p.text(x, y - 67, w.rides(n), 24, { color: '#0f4f48', fit: 180 })]; p.spot(x, y, 200, 194, () => { p.drop(line); line = p.text(0, -414, near ? w.people[k][1] : w.photoLine, 29, { color: PAL.wine, width: 600 }); }, parts); });
    p.first = p.buttons.length; p.button(0, -510, 300, 80, 'main', close, w.close, 30);
  }
  private finale(): void { const { ctx } = this, w = TEXT[langOf(ctx)], { p, close } = this.sheet(720, w.endTitle); hear(ctx, 'done', { volume: 0.6 }); prepare(ctx, ['landlady-glad', 'cat-glad', 'works']); p.picture(0, 160, 'works', 420, 150); p.picture(-60, 60, 'landlady-glad', 112, 140, 5); p.picture(60, 50, 'cat-glad', 96, 120, 5); p.text(0, -100, w.endLine, 29, { color: PAL.ink, width: 580 }); p.button(0, -270, 320, 90, 'main', close, w.close, 34); }
  update(dt: number): void { (this.over ?? this.panel).update(dt); }
}
