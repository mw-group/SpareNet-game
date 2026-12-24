// The pages between the trips: the first page with the summit under the stars, and the shop at the foot of the mountain.
import type { Ctx } from '../../../engine/api/core';
import { isReady, PAL, prepare, scenery } from './art';
import { Lane, NATURE, TOP } from './lane';
import { helpSheet, noteSheet } from './sheets-ui';
import { allBays, isOpen, memory, nextTrip, oldOpen, today, won } from './store';
import { DIG, MOST, traffic, TRIPS } from './trips';
import { Panel } from './ui';
import { View } from './view';
import { TEXT, langOf } from './words';

export class Title {
  private panel: Panel;
  private over: Panel | null = null;
  private view: View;
  private lane: Lane;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), n = nextTrip(mem), begun = Object.keys(mem.tries).length > 0; ctx.audio.loop('night', { volume: 0.8 }); ctx.platform.mayLeave(true); this.lane = new Lane(TOP, allBays(mem, false), traffic({ every: 22, mix: { car: 0.5, bus: 0.35, timber: 0.15 } }, 77), TOP + 20); this.lane.x = 0; this.view = new View(ctx, 0, this.lane, { own: mem.bays, end: TOP, driver: false }); this.view.cam = 1430; void NATURE;
    const p = (this.panel = new Panel(ctx, 40, 0.2)), t = p.text(0, 262, w.title, lang === 'zh' ? 128 : lang === 'ja' ? 96 : 118, { font: 'title', color: PAL.cream, fit: 1180 }), l = p.text(0, 164, w.line, 29, { color: PAL.cream, fit: 1000 }); void t; p.plate(0, 164, l.width + 50, 54, 'dark'); p.button(0, -170, 420, 112, 'main', () => (!begun ? ctx.goto('play', { trip: 0 }) : n >= 0 ? ctx.goto('play', { trip: n }) : ctx.goto('shop')), begun ? w.go : w.start, 44); p.button(-112, -290, 204, 84, 'side', () => ctx.goto('shop'), w.shop, 29); p.button(112, -290, 204, 84, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 29);
  }
  update(dt: number): void { const l = this.lane; l.step(dt, 0); l.news.length = 0; this.view.update(dt, false); (this.over ?? this.panel).update(dt); }
}
/** The wall of pigeonholes: what has to go up the mountain tonight. */
export class Shop {
  private ctx: Ctx;
  private panel: Panel;
  private over: Panel | null = null;
  private wait = 0.6;
  constructor(ctx: Ctx, data?: { end?: boolean }) {
    this.ctx = ctx; const w = TEXT[langOf(ctx)], mem = memory(ctx), n = nextTrip(mem); ctx.platform.mayLeave(true); ctx.audio.loop('night', { volume: 0.4 }); prepare(ctx, ['shop', 'thanks', 'thanks-off', 'spade']); ctx.world.spawn({ x: 0, y: 0, image: 'shop', layer: -20 }); const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(-150, 302, w.shopTitle, 52, { font: 'title', color: PAL.cream, fit: 560 }); p.button(-548, 304, 160, 74, 'side', () => ctx.goto('title'), w.home, 24);
    TRIPS.forEach((_, i) => { if (!isOpen(mem, i)) return; const x = -478 + (i % 4) * 218, y = 143 - Math.floor(i / 4) * 178, ok = won(mem, i); prepare(ctx, [`parcel${i}`]); const a = p.picture(x - (ok ? 34 : 0), y + 14, `parcel${i}`, ok ? 92 : 112), t = p.text(x, y - 60, w.names[i], 24, { color: PAL.ink, fit: 180 }), parts = [a, t, p.plate(x, y - 60, 196, 38, i === n ? 'main' : 'tag', 2)]; if (ok) { if (mem.clean[i]) { prepare(ctx, [`drawing${i}`]); const d = p.picture(x + 54, y + 26, `drawing${i}`, 82); d.angle = i % 2 ? 5 : -6; parts.push(d); } else parts.push(p.text(x + 52, y + 14, `${mem.best[i]}″`, 27, { color: PAL.lamp })); } p.spot(x, y, 206, 164, () => ctx.goto('play', { trip: i }), parts); if (i === n) p.first = p.buttons.length - 1; });
    // Thanks saved up for the next bay, moving one, and the days after.
    const have = Math.min(DIG, mem.thanks); p.plate(468, 268, 300, 118, 'dark'); p.text(484, 296, w.saved(mem.thanks, DIG), 27, { color: PAL.lamp, fit: 210 }); p.picture(352, 270, 'spade', 62, 70); for (let i = 0; i < DIG; i++) p.picture(400 + i * 26, 250, i < have ? 'thanks' : 'thanks-off', 28); if (mem.bays.length) p.button(465, -326, 250, 58, 'side', () => ctx.goto('play', { move: true }), w.move, 25);
    if (n < 0) { const done = !!mem.daily[today()]; p.first = p.buttons.length; p.button(465, -80, 226, 110, 'main', () => ctx.goto('play', { daily: true }), w.daily, 31); const t = p.text(465, -8, done ? w.dailyDone : w.dailyLine, 21, { color: PAL.cream, width: 210 }); t.y = 20 + t.height / 2; p.plate(465, t.y, 236, t.height + 18, 'dark'); if (oldOpen(mem)) p.button(465, -210, 226, 92, 'side', () => ctx.goto('play', { daily: true, old: true }), mem.oldBest ? `${w.old}\n${mem.oldBest}″` : w.old, 25); else { const o = p.text(465, -200, `${w.oldLock}\n${allBays(mem, false).length} / ${MOST}`, 21, { color: PAL.cream, width: 210 }); p.plate(465, -200, 236, o.height + 18, 'dark'); } } p.back = () => ctx.goto('title'); if (data?.end) this.over = noteSheet(ctx, w.endTitle, w.endLine, () => { this.over = null; });
  }
  /** While one looks around, the next skies are painted piece by piece. */
  update(dt: number): void { (this.over ?? this.panel).update(dt); this.wait -= dt; if (this.wait < 0) { const next = ([1, 2, 0] as const).flatMap((s) => scenery(s)).find((q) => !isReady(q)); if (next) { prepare(this.ctx, [next]); this.wait = 0.12; } else this.wait = 99; } }
}
