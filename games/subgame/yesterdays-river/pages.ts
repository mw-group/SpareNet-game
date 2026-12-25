// Title, the book of nights, the shop, the window sill, and the other rivers.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { level, NIGHTS, PRICE, WARES, type Ware } from './nights';
import { helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { buy, fresh, memory } from './store';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

const lay = (ctx: Ctx, bg: string): void => { prepare(ctx, [bg]); ctx.platform.mayLeave(true); ctx.audio.loop('night', { volume: 0.5 }); ctx.world.spawn({ x: 0, y: 0, image: bg, layer: -20 }); };
const head = (ctx: Ctx, p: Panel, title: string, back: () => void, coins = -1): void => { p.button(-552, 304, 124, 78, 'side', back, '←', 44); p.back = back; const t = p.text(-456, 304, title, 52, { font: 'title', align: 'left', fit: 560 }); p.plate(t.x, 304, t.width + 48, 78, 'slip', 1); if (coins >= 0) { prepare(ctx, ['coin']); p.plate(520, 304, 190, 72, 'slip', 1); p.picture(462, 304, 'coin', 50); p.text(544, 304, `${coins}`, 38); } };
export class Title {
  private panel: Panel; private over: Panel | null = null;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], m = memory(ctx); lay(ctx, 'poster'); const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(-250, 230, w.title, lang === 'en' ? 100 : 128, { font: 'title', color: '#f2ead6', fit: 700, outline: { color: '#122240', width: 14 } }); const l = p.text(-250, 128, w.line, 30, { fit: 660 }); p.plate(l.x, 128, l.width + 46, 58, 'slip', 1);
    const r = m.run, go = (): void => { if (r) ctx.goto('watch', { mode: r.mode, n: r.n, run: r }); else if (m.done < 12) ctx.goto('watch', { mode: 'story', n: m.done }); else ctx.goto('nights'); }, first = !m.done && !m.tries[0] && !r; p.button(430, -120, 350, 112, 'main', go, first ? w.start : w.go, 46); if (!first) p.button(430, -228, 350, 82, 'side', () => ctx.goto('nights'), w.nights, 34); p.button(first ? 430 : -480, first ? -230 : -306, first ? 350 : 250, 80, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 32);
  }
  update(dt: number): void { if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
export class Nights {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'desk'); head(ctx, p, w.nights, () => ctx.goto('title'), m.coins); prepare(ctx, ['lamp', 'dark', 'lock']);
    NIGHTS.forEach((_, i) => { const x = -465 + (i % 4) * 310, y = 178 - Math.floor(i / 4) * 144, on = i <= m.done, now = i === m.done, fn = (): void => ctx.goto('watch', m.run?.mode === 'story' && m.run.n === i ? { mode: 'story', n: i, run: m.run } : { mode: 'story', n: i }); if (!on) { p.plate(x, y, 294, 130, 'pale', 2); p.text(x, y + 30, w.night(i + 1), 28, { color: PAL.blue }); p.picture(x, y - 22, 'lock', 48); return; } const b = p.button(x, y, 294, 130, now ? 'main' : 'card', fn), c = now ? '#f2ead6' : PAL.ink; b.parts.push(p.text(x, y + 38, w.night(i + 1), 26, { color: now ? '#a8c3d6' : PAL.blue }), p.text(x, y + 3, w.list[i][0], 34, { font: 'title', color: c, fit: 270 })); for (let k = 0; k < 3; k++) b.parts.push(p.picture(x + (k - 1) * 46, y - 40, m.lamps[i] & (1 << k) ? 'lamp' : 'dark', 40)); if (i === Math.min(11, m.done)) p.first = p.buttons.length - 1; });
    const rich = WARES.some((q) => (PRICE[q][level(m.gear, q)] ?? 1e9) <= m.coins), gifts = m.helps.filter((h) => h >= 5).length; p.button(-400, -290, 330, 92, rich ? 'main' : 'side', () => ctx.goto('shop'), w.shop, 36); p.button(-24, -290, 380, 92, 'side', () => ctx.goto('sill'), `${w.sill}  ${gifts}/13`, 34); p.button(368, -290, 360, 92, m.done >= 12 ? 'side' : 'off', () => { if (m.done >= 12) ctx.goto('more'); else { const t = p.text(368, -214, w.closed, 27, { fit: 440 }, 9); p.plate(368, -214, t.width + 30, 46, 'side', 8); } }, w.more, 34);
  }
  update(dt: number): void { this.panel.update(dt); }
}
const ICON: Record<Ware, string> = { riders: 'hat', horse: 'horse', dove: 'dove', bags: 'bags' };
export class Shop {
  private panel: Panel;
  constructor(private ctx: Ctx, private set: { other?: boolean }) { lay(ctx, 'desk'); this.panel = this.build(0); }
  private build(at: number): Panel {
    const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), own = this.set.other && m.other ? m.other : m, p = new Panel(ctx, 20, 0.2); head(ctx, p, w.shop, () => ctx.goto(this.set.other ? 'more' : 'nights'), own.coins); prepare(ctx, ['coin', ...Object.values(ICON), ...[1, 2, 3].map((i) => `rider${i}`)]);
    WARES.forEach((t, i) => { const x = (i - 1.5) * 296, list = PRICE[t], lv = level(own.gear, t), cost = list[lv], can = cost !== undefined && cost <= own.coins, hire = t === 'riders' && cost !== undefined ? lv + 1 : 0; const b = p.button(x, 8, 280, 440, 'card', () => { if (cost === undefined) return; if (buy(ctx, t, own)) { hear(ctx, 'coins'); const keys = p.mark >= 0; p.close(); this.panel = this.build(i); if (keys) this.panel.mark = i + 1; } else { hear(ctx, 'no'); const s = p.text(x, -42, w.lack(cost - own.coins), 30, { color: PAL.red, fit: 240 }, 9); p.plate(x, -42, s.width + 36, 54, 'side', 8); } }); b.parts.push(hire ? p.picture(x, 140, `rider${hire}`, 128, 142) : p.picture(x, 140, ICON[t], 120), p.text(x, 38, hire ? w.hire[hire][0] : w.wares[t][0], 40, { font: 'title', fit: 250 })); const s = p.text(x, 0, hire ? w.hire[hire][1] : w.wares[t][1], 28, { width: 250 }); s.y = 10 - s.height / 2; if (s.height > 80) { s.scaleX = s.scaleY = 80 / s.height; s.y = -30; } b.parts.push(s);
      for (let k = 0; k < list.length; k++) p.keep(ctx.world.spawn({ x: x + (k - (list.length - 1) / 2) * 36, y: -88, shape: { kind: 'circle', radius: 10, color: k < lv ? PAL.red : '#a8c3d6' }, layer: 26 })); if (cost !== undefined) b.parts.push(p.plate(x, -156, 200, 76, can ? 'main' : 'slip', 4), p.picture(x - 48, -156, 'coin', 50, 50, 6), p.text(x + 28, -156, `${cost}`, 38, { color: can ? '#f2ead6' : PAL.ink }, 6)); else b.parts.push(p.text(x, -156, w.maxed, 32, { color: PAL.blue }, 6)); });
    const next = (): void => ctx.goto('watch', this.set.other && m.other ? { mode: 'other', n: m.other.k } : { mode: 'story', n: Math.min(11, m.done) }), l = p.text(-250, -292, w.shopLine, 29, { fit: 600 }); if (this.set.other) l.visible = false; else p.plate(-250, -292, l.width + 46, 58, 'slip', 1); p.button(420, -292, 360, 92, 'main', next, w.next, 38); p.first = at + 1; return p;
  }
  update(dt: number): void { this.panel.update(dt); }
}
export class Sill {
  private panel: Panel; private card: Actor[] = [];
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'sill'); head(ctx, p, w.sill, () => ctx.goto('nights')); prepare(ctx, Array.from({ length: 13 }, (_, i) => [`gift${i}`, `folk${i}`]).flat()); const l = p.text(250, 304, w.sillLine, 28, { fit: 640 }); p.plate(l.x, 304, l.width + 40, 56, 'slip', 1);
    const show = (i: number): void => { for (const a of this.card) p.drop(a); const on = m.helps[i] >= 5; this.card = [p.plate(0, -308, 1060, 100, 'sheet', 6), p.picture(-466, -304, `folk${i}`, 78, 87, 8), p.text(-404, -308, `${w.folk[i]}`, 36, { align: 'left', font: 'title', fit: 220 }, 8), p.text(170, -308, on ? `${w.gifts[i][0]}: ${w.gifts[i][1]}` : w.giftHow(m.helps[i]), 29, { fit: 660 }, 8)]; };
    for (let i = 0; i < 13; i++) { const r = i < 5 ? 0 : i < 9 ? 1 : 2, k = i - [0, 5, 9][r], x = (k - (r ? 1.5 : 2)) * 220, y = [146, -14, -174][r], on = m.helps[i] >= 5, a = p.picture(x, y, on ? `gift${i}` : `folk${i}`, on ? 112 : 84, on ? 112 : 94); if (!on) a.alpha = 0.55; p.spot(x, y, 170, 124, () => show(i), [a]); } p.first = 1; show(0);
  }
  update(dt: number): void { this.panel.update(dt); }
}
export class More {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'desk'); head(ctx, p, w.more, () => ctx.goto('nights')); prepare(ctx, ['rider1', 'rider2']);
    ([[w.other, w.otherLine, w.best(m.bestOther), 'rider1', m.other ? w.otherNight(m.other.k + 1) : w.start, (): void => { const r = m.run; if (r?.mode === 'other' && m.other) ctx.goto('watch', { mode: 'other', n: r.n, run: r }); else { const o = m.other ?? fresh(ctx); if (o.coins >= 35) ctx.goto('shop', { other: true }); else ctx.goto('watch', { mode: 'other', n: o.k }); } }], [w.locked, w.lockedLine, w.best(m.bestLocked), 'rider2', w.start, (): void => ctx.goto('watch', { mode: 'locked', n: 1 })]] as [string, string, string, string, string, () => void][]).forEach(([t, line, best, who, go, fn], i) => { const x = i ? 300 : -300; p.plate(x, -40, 570, 550, 'sheet', 1); p.picture(x - 180, 110, who, 160, 178); p.text(x + 80, 162, t, 50, { font: 'title', fit: 330 }); p.text(x + 80, 92, best, 32, { color: PAL.red, fit: 330 }); const s = p.text(x, 0, line, 31, { width: 500 }); s.y = -10 - s.height / 2; p.button(x, -244, 420, 100, 'main', fn, go, 38); }); p.first = 1;
  }
  update(dt: number): void { this.panel.update(dt); }
}
