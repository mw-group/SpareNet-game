// Title: the giant between two villages. Road: twelve places along one road, with the shop. Stroll: everybody walks it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { BOWLS, PAGES } from './lands';
import { helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { Giant } from './stage';
import { buy, keep, memory, myRice, reached } from './store';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

export class Title {
  private panel: Panel; private over: Panel | null = null; private giant: Giant;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], m = memory(ctx), n = reached(m), begun = m.done.length > 0 || !!m.run; prepare(ctx, ['valley', 'table', 'man', 'e1', 'pot0', 'pot1', 'bowl0', 'bowl1']); ctx.platform.mayLeave(true); ctx.audio.loop('morning', { volume: 0.6 }); ctx.world.spawn({ x: 0, y: 0, image: 'valley', layer: -20 }); ctx.world.spawn({ x: 0, y: -350, image: 'table', layer: 8 }); this.giant = new Giant(ctx, -330, -165, 1.1); ctx.world.spawn({ x: -555, y: -132, image: 'man', size: { width: 150, height: 184 }, layer: 6 }); ctx.world.spawn({ x: -112, y: -132, image: 'e1', size: { width: 150, height: 184 }, layer: 6 });
    for (const [x, i] of [[-520, 0], [-440, 0], [-150, 1], [-230, 1]]) ctx.world.spawn({ x, y: -252, image: `bowl${i}`, size: { width: 76, height: 76 }, layer: 12 });
    const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(270, 236, w.title, lang === 'en' ? 74 : 96, { font: 'title', color: '#c8562a', fit: 700, outline: { color: '#fdf6e4', width: 7 } }); const t = p.text(270, 122, w.line, 27, { color: PAL.ink, width: 590 }); p.plate(270, 122, 620, Math.max(70, t.height + 32), 'slip', 1);
    p.button(270, -10, 380, 116, 'main', () => { if (m.run) { const { part, year, s, past } = m.run; ctx.goto('season', { part, year, run: { s, past } }); } else if (n < 12) ctx.goto('season', { part: n }); else ctx.goto('road'); }, begun ? w.go : w.start, 44); p.button(170, -130, 300, 84, 'side', () => ctx.goto('road'), w.road, 30); p.button(424, -130, 180, 84, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 28);
  }
  update(dt: number): void { this.giant.update(dt); if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
/** Where the twelve places lie: six along the upper road, six back along the lower one. */
const PLACE: [number, number][] = [...[0, 1, 2, 3, 4, 5].map((i) => [-510 + i * 196, 132] as [number, number]), ...[0, 1, 2, 3, 4, 5].map((i) => [470 - i * 196, -108] as [number, number])];
const EVEN = [1, 2, 3, 5, 6, 8, 11];
export class Road {
  private panel: Panel; private over: Panel | null = null; private ctx: Ctx; private duo: boolean; private giant: Giant | null = null;
  constructor(ctx: Ctx, duo: boolean) { this.ctx = ctx; this.duo = duo; ctx.platform.mayLeave(true); ctx.audio.loop('morning', { volume: 0.6 }); prepare(ctx, ['road', 'seal', 'grain', 'bowl0', 'book', ...Array.from({ length: 12 }, (_, i) => `work${i + 1}`)]); ctx.world.spawn({ x: 0, y: 0, image: 'road', layer: -20 }); this.panel = this.build(); }
  private build(first = -1): Panel {
    const { ctx, duo } = this, w = TEXT[langOf(ctx)], m = memory(ctx), n = reached(m), p = new Panel(ctx, 20, 0.25); p.button(-556, 312, 136, 70, 'side', () => (duo ? ctx.goto('road') : ctx.goto('title')), '←', 40); p.text(duo ? 0 : -20, 312, duo ? w.duoPick : w.road, 44, { font: 'title', color: '#8a4a26', fit: 640 });
    if (!duo) { p.plate(520, 312, 200, 66, 'slip', 1); p.picture(458, 312, 'grain', 44); p.text(540, 312, `${m.grain}`, 34, { color: PAL.ink }); }
    PLACE.forEach(([x, y], i) => {
      const on = duo ? EVEN.includes(i) : i <= n, built = m.done.includes(i) || duo, a = p.picture(x, y + 14, `work${i + 1}`, 140, 140, 3); if (duo && !on) { a.alpha = 0.12; return; } a.alpha = built ? 1 : on ? 0.6 : 0.3; const t = p.text(x, y - 76, w.parts[i].name, 26, { color: PAL.ink, fit: 176 }, 6); t.alpha = on ? 1 : 0.55; const b = p.plate(x, y - 76, Math.max(90, t.width + 30), 44, i === n && !duo ? 'done' : 'slip', 5); if (!on) b.alpha = 0.5;
      if (m.seals.includes(i) && !duo) p.picture(x + 58, y + 62, 'seal', 48, 48, 6); if (on) { p.spot(x, y - 8, 176, 190, () => { if (!duo && m.run?.part === i && !m.run.year) ctx.goto('season', { part: i, run: { s: m.run.s, past: m.run.past } }); else ctx.goto('season', { part: i, duo }); }, [a, t]); if (first < 0 && i === Math.min(n, 11)) p.first = p.buttons.length - 1; }
    });
    if (duo) { p.back = () => ctx.goto('road'); return p; }
    if (n < 12) { this.giant ??= new Giant(ctx, 0, 0, 0.3, 28); const [x, y] = PLACE[n]; this.giant.x = x - 74; this.giant.carry(0); (this.giant as unknown as { y: number }).y = y - 48; this.giant.carry(0); }
    const shop = (x: number, pic: string, label: string, below: string, cost: number | undefined, what: 'bowls' | 'pages'): void => { const can = cost !== undefined && cost <= m.grain, b = p.button(x, -296, 372, 100, cost === undefined ? 'tab' : can ? 'main' : 'off', () => { if (cost === undefined) return; if (buy(ctx, what)) { hear(ctx, what === 'bowls' ? 'bowl' : 'grain'); const at = p.buttons.indexOf(b); p.close(); this.panel = this.build(at); if (ctx.input.device !== 'touch') this.panel.mark = at; } else { const s = p.text(x, -228, `${m.grain} / ${cost}`, 28, { color: '#a83a20' }); p.plate(x, -228, 170, 46, 'slip', 2); void s; } }), col = can ? '#fffaf0' : PAL.ink; b.parts.push(p.picture(x - 146, -294, pic, 56, 56, 6), p.text(x - 108, -276, label, 27, { color: col, align: 'left', fit: cost === undefined ? 270 : 180 }), p.text(x - 108, -314, below, 24, { color: col, align: 'left', fit: cost === undefined ? 270 : 180 })); if (cost !== undefined) b.parts.push(p.picture(x + 98, -294, 'grain', 36, 36, 6), p.text(x + 146, -294, `${cost}`, 32, { color: col })); };
    shop(-436, 'bowl0', m.bowls < 8 ? w.buyBowl : w.have, w.buyBowlNow(myRice(m)), BOWLS[m.bowls], 'bowls'); shop(-50, 'book', m.pages < 5 ? w.buyPage(m.pages + 1) : w.allPages, m.pages < 5 ? w.brief[m.pages] : w.account, PAGES[m.pages], 'pages');
    const all = n >= 12; p.button(258, -296, 220, 100, all ? 'main' : 'off', () => { if (all) ctx.goto('season', { part: Math.floor(Math.random() * 12), year: m.streak + 1 }); else { const t = p.text(258, -228, w.yearLocked, 26, { color: PAL.ink, fit: 280 }); p.plate(258, -228, t.width + 36, 46, 'slip', 2); } }, w.year, 30); p.button(494, -296, 230, 100, 'side', () => ctx.goto('road', { duo: true }), w.duo, 30); if (all) p.button(300, 312, 200, 66, 'side', () => ctx.goto('stroll'), w.stroll, 27);
    p.back = () => ctx.goto('title'); keep(ctx); return p;
  }
  update(dt: number): void { this.giant?.update(dt); if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
/** Everybody walks past all twelve works, the giant last. */
export class Stroll {
  private ctx: Ctx; private far = 0; private moving: { a: Actor; x: number }[] = []; private giant: Giant; private panel: Panel; private crowd: { a: Actor; x: number; y: number }[] = []; private t = 0;
  constructor(ctx: Ctx) {
    this.ctx = ctx; const w = TEXT[langOf(ctx)], names = Array.from({ length: 12 }, (_, i) => `e${i + 1}`); prepare(ctx, ['valley', 'man', ...names, ...names.map((_, i) => `work${i + 1}`)]); ctx.platform.mayLeave(true); ctx.audio.loop('morning', { volume: 0.9 }); ctx.world.spawn({ x: 0, y: -40, image: 'valley', layer: -20 }); names.forEach((_, i) => this.moving.push({ x: 420 + i * 420, a: ctx.world.spawn({ x: 0, y: 30, image: `work${i + 1}`, size: { width: 280, height: 280 }, layer: -10 }) }));
    ['man', ...names].forEach((n, i) => this.crowd.push({ x: 300 - i * 62, y: -168 - (i % 2) * 44, a: ctx.world.spawn({ x: 0, y: -170, image: n, size: { width: 104, height: 128 }, layer: 4 + (i % 2) * 2 }) })); this.giant = new Giant(ctx, -640, -190, 1, 2); this.giant.look('giant-glad'); const p = (this.panel = new Panel(ctx, 40, 0.6)); const t = p.text(0, 306, w.walkAll, 32, { color: PAL.ink, fit: 700 }); p.plate(0, 306, t.width + 60, 62, 'slip', 1); p.button(500, -306, 220, 76, 'main', () => ctx.goto('road'), w.road, 28); p.back = () => ctx.goto('road'); this.place(); hear(ctx, 'built');
  }
  private place(): void { for (const m of this.moving) m.a.x = m.x - this.far; this.crowd.forEach((c, i) => { c.a.x = c.x + 180; c.a.y = c.y + Math.max(0, Math.sin(this.t * 5 + i * 1.7)) * (this.far < 5000 ? 5 : 0); }); }
  update(dt: number): void { this.t += dt; if (this.far < 5000) { this.far += dt * 125; if (this.far >= 5000) hear(this.ctx, 'built'); else this.giant.walk(-600 + Math.min(120, this.t * 20), 1.2, () => {}); } this.place(); this.giant.update(dt); this.panel.update(dt); }
}
