// The quay: twelve small paintings on the harbour wall are the nights, the workbench below is where oil becomes a better lamp.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CARD, PAL, prepare } from './art';
import { NIGHTS, PRICES, SEAS, type Item } from './nights';
import { hear } from './sounds';
import { allWon, bits, isOpen, keep, memory, nextNight, seaOfWeek } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export class Wall {
  private panel: Panel;
  private over: Panel | null = null;
  private note: Panel | null = null;
  private ctx: Ctx;
  constructor(ctx: Ctx, data: { end?: boolean; long?: boolean }) {
    this.ctx = ctx; const w = TEXT[langOf(ctx)], mem = memory(ctx), p = (this.panel = new Panel(ctx, 10, 0.25)), next = nextNight(mem), all = allWon(mem);
    prepare(ctx, ['wall', 'shut', 'can', 'shell-on', 'shell-off', 'glow', 'item-turn', 'item-wick', 'item-horn', 'mai-glad', ...NIGHTS.flatMap((_, i) => (isOpen(mem, i) ? [`scene${i}`, `scene${i}-plain`] : []))]);
    ctx.world.spawn({ x: 0, y: 0, image: 'wall', layer: -9 });
    p.text(-40, 586, w.wallTitle, 44, { color: '#6b4524', fit: 380 }); p.button(-300, 586, 84, 72, 'side', () => ctx.goto('title'), '←', 38);
    p.plate(268, 586, 150, 66, 'tag'); p.picture(222, 588, 'can', 46); this.oil = p.text(284, 586, String(mem.oil), 34, { color: '#5a3a1c', font: 'title' });
    NIGHTS.forEach((_, i) => {
      const x = -222 + (i % 3) * 222, y = 452 - Math.floor(i / 3) * 170, open = isOpen(mem, i), n = bits(mem.shells[i]), parts: Actor[] = [];
      if (i === next) { p.picture(x, y, 'glow', 310, 270, -1); }
      parts.push(p.picture(x, y, open ? `scene${i}-plain` : 'shut', CARD.w, CARD.h, 1)); if (n) { const a = p.picture(x, y, `scene${i}`, CARD.w, CARD.h, 2); a.alpha = [0, 0.35, 0.65, 1][n]; parts.push(a); }
      parts.push(p.plate(x - 70, y + 50, 46, 42, 'tag', 3), p.text(x - 70, y + 51, String(i + 1), 28, { color: '#5a3a1c', font: 'title' }));
      if (open && n) for (let k = 0; k < 3; k++) parts.push(p.picture(x - 34 + k * 34, y - 58, (mem.shells[i] ?? 0) & (1 << k) ? 'shell-on' : 'shell-off', 36, 33, 6));
      if (i === next) { p.first = p.buttons.length; parts.push(p.plate(x, y - 58, 150, 44, 'main', 4), p.text(x, y - 57, w.start, 25, { color: '#4a2a14', fit: 130 }, 6)); }
      p.spot(x, y, CARD.w, CARD.h, () => { if (open) ctx.goto('play', { night: i }); else this.say(w.shut); }, parts);
    });
    if (all) p.first = p.buttons.length;
    p.button(0, -202, 640, 76, all ? 'main' : 'off', () => { if (all) this.long(); else this.say(w.longShut); }, all ? w.long : `${w.long} · ${w.longShut}`, all ? 34 : 26);
    (['turn', 'wick', 'horn'] as Item[]).forEach((k, i) => this.bench(k, -222 + i * 222));
    p.back = () => ctx.goto('title');
    if (data.long && all) this.long(); else if (data.end || (all && !mem.told)) { mem.told = true; keep(ctx); ctx.time.after(0.8, () => this.finale()); }
  }
  private oil: Actor;
  /** One thing on the workbench: picture, how good it is, what the next step costs. */
  private bench(k: Item, x: number): void {
    const { ctx, panel: p } = this, w = TEXT[langOf(ctx)], mem = memory(ctx), list = PRICES[k], shut = k === 'horn' && !isOpen(mem, 4), art = p.picture(x, -352, `item-${k}`, 134, 120); let price: Actor | null = null;
    p.text(x, -434, w.items[k][0], 32, { color: '#fff2d2', shadow: { color: '#3a2010', dy: -2, blur: 3 }, fit: 200 }); p.text(x, -470, w.items[k][1], 24, { color: '#ffe3b4', fit: 208 });
    const pips = list.map((_, i) => { const q = x + (i - (list.length - 1) / 2) * 26; p.keep(ctx.world.spawn({ x: q, y: -503, shape: { kind: 'circle', radius: 9, color: '#5a3218' }, layer: 12 })); const on = p.keep(ctx.world.spawn({ x: q, y: -503, shape: { kind: 'circle', radius: 7, color: PAL.amber }, layer: 13 })); return on; });
    const show = (): void => {
      const n = mem.own[k], cost = list[n]; pips.forEach((a, i) => { a.visible = i < n; }); this.oil.setText(String(mem.oil)); b.parts.forEach((a) => { a.alpha = shut || cost === undefined || cost > mem.oil ? 0.55 : 1; });
      p.drop(price); price = p.text(cost === undefined || shut ? x : x + 20, -567, cost === undefined ? w.full : shut ? '…' : String(cost), cost === undefined ? 25 : 34, { color: '#4a2a14', font: cost === undefined ? 'text' : 'title', fit: 170 }); can.visible = cost !== undefined && !shut; price.alpha = b.parts[0].alpha === 1 ? 1 : 0.75;
    };
    const b = p.button(x, -568, 190, 78, 'main', () => {
      const cost = list[mem.own[k]]; if (cost === undefined) return; if (shut) { this.say(w.shut); return; } if (cost > mem.oil) { this.say(w.poor); return; }
      mem.oil -= cost; mem.own[k]++; keep(ctx); hear(ctx, 'buy', { volume: 0.6 }); void art.tween({ scaleX: 1.15, scaleY: 1.15 }, 0.12).then(() => art.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'back')); this.shows.forEach((f) => f());
    }), can = p.picture(x - 36, -566, 'can', 42);
    this.shows.push(show); show();
  }
  private shows: (() => void)[] = [];
  private say(text: string): void { this.note?.close(); const p = (this.note = new Panel(this.ctx, 50, 0)), t = p.text(0, -290, text, 30, { color: PAL.cream, fit: 600 }); p.plate(0, -290, t.width + 60, 66, 'strip'); this.ctx.time.after(2.4, () => { if (this.note === p) { p.close(); this.note = null; } }); }
  private long(): void {
    const { ctx } = this, w = TEXT[langOf(ctx)], mem = memory(ctx), p = (this.over = new Panel(ctx, 60, 0.25)), week = seaOfWeek(), close = (): void => { p.close(); this.over = null; };
    p.veil('#040c1ea0'); p.plate(0, 0, 680, 1060, 'sheet'); p.text(0, 452, w.long, 54, { color: PAL.amber, font: 'title', fit: 560 }); p.text(0, 366, w.longLine, 27, { color: PAL.foam, width: 580 });
    SEAS.forEach((s, i) => { const y = 236 - i * 132, best = mem.long[s], here = s === week, b = p.button(0, y, 600, 118, 'side', () => ctx.goto('play', { sea: s })); if (here) p.first = i; const t = p.text(-268, y + 24, w.seas[s][0], 33, { color: PAL.cream, align: 'left', fit: 270 }); b.parts.push(t, p.text(-268, y - 24, w.seas[s][1], 24, { color: PAL.foam, align: 'left', fit: 350 }), p.text(268, best ? y - 2 : y, best ? w.boats(best.boats) : w.none, best ? 34 : 24, { color: PAL.amber, font: best ? 'title' : 'text', align: 'right', fit: 170 })); if (here) { const q = p.text(0, y + 26, w.week, 22, { color: '#5a3a1c' }, 7); q.x = Math.min(60, t.x + t.width / 2 + q.width / 2 + 28); p.plate(q.x, y + 26, q.width + 24, 36, 'tag', 6); } });
    p.button(0, -452, 300, 80, 'side', close, w.close, 30); p.back = close;
  }
  private finale(): void {
    const { ctx } = this, w = TEXT[langOf(ctx)], p = (this.over = new Panel(ctx, 60, 0.5)), close = (): void => { p.close(); this.over = null; }; hear(ctx, 'dawn', { volume: 0.6 });
    p.veil('#040c1e90'); p.plate(0, 0, 660, 560, 'sheet'); p.picture(0, 250, 'mai-glad', 200, 200, 6); p.text(0, 118, w.endTitle, 46, { color: PAL.amber, font: 'title', fit: 580 }); p.text(0, -8, w.endLine, 30, { color: PAL.cream, width: 560 });
    p.button(-150, -192, 280, 88, 'side', close, w.close, 30); p.button(150, -192, 280, 88, 'main', () => { close(); this.long(); }, w.long, 30); p.first = 1; p.back = close;
  }
  update(dt: number): void { (this.over ?? this.panel).update(dt); }
}
