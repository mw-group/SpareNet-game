// Title: a book that opens. Shelf: four books of the story and the one that is one's own.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { CX, Desk } from './desk';
import { ready } from './fold';
import { lay, STORY } from './pages-data';
import { helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { books, memory, ownPages } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export class Title {
  private panel: Panel;
  private over: Panel | null = null;
  private desk: Desk;
  private ctx: Ctx;
  constructor(ctx: Ctx) {
    this.ctx = ctx; const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), n = books(mem), begun = n > 0 || Object.keys(mem.pages).length > 0; prepare(ctx, ['table', 'jia']); ctx.platform.mayLeave(true); ctx.audio.loop('room', { volume: 0.7 }); ctx.world.spawn({ x: 0, y: 0, image: 'table', layer: -20 }); const d = (this.desk = new Desk(ctx)); d.edit = false; d.painted = true; d.set(lay(6, [[6, 2], [3, 3], [3, 3], [1, 4]])); d.print = ctx.world.spawn({ x: CX, y: 0, text: { text: w.title, size: lang === 'en' ? 72 : 92, font: 'title', color: PAL.coral, align: 'center' }, layer: 4 }); d.angle = 58; d.speed = 26; /* Half open at once, so that the title can be read from the first moment. */ d.goal = [90]; d.pose();
    const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(CX, -330, w.line, 27, { color: '#fdf6e4', fit: 760 }); p.button(500, 150, 250, 116, 'main', () => (n < 4 ? ctx.goto('book', { book: n }) : ctx.goto('shelf')), begun ? w.go : w.start, 40); p.button(500, 20, 250, 86, 'side', () => ctx.goto('shelf'), w.shelf, 30); p.button(500, -84, 250, 86, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 30); p.picture(500, -260, 'jia', 176, 206);
  }
  update(dt: number): void { this.desk.update(dt); const p = this.ctx.input.pointer; if (this.over) { this.over.update(dt); return; } if (!(p.pressed && this.panel.hit(p.x, p.y))) this.desk.pointer(); this.panel.update(dt); }
}
export class Shelf {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], mem = memory(ctx), n = books(mem), en = langOf(ctx) === 'en'; prepare(ctx, ['table', 'done', 'book0', 'book1', 'book2', 'book3', 'book4']); ctx.platform.mayLeave(true); ctx.audio.loop('room', { volume: 0.7 }); ctx.world.spawn({ x: 0, y: 0, image: 'table', layer: -20 }); const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(0, 304, w.shelf, 50, { color: '#fdf6e4', fit: 600 }); p.button(-540, 306, 160, 70, 'side', () => ctx.goto('title'), w.home, 24);
    for (let i = 0; i < 5; i++) { const x = -496 + i * 248, y = 40 + (i % 2 ? -22 : 14), own = i === 4, on = own ? n > 0 : i <= n, a = p.picture(x, y, `book${i}`, 226, 302, 3); a.angle = [2, -2, 1.5, -1, 2][i]; if (!on) { a.alpha = 0.3; continue; } const t = p.text(x + 6, y + 30, own ? w.mine : w.books[i], en ? 28 : 34, { color: '#fff3cf', width: 156 }, 6); t.angle = a.angle; const go = (): void => (own ? ctx.goto('own') : ctx.goto('book', { book: i, read: !!mem.sewn[i] })); p.spot(x, y, 230, 306, go, [a, t]); if (i === Math.min(n, 4)) p.first = p.buttons.length - 1; if (own) { p.text(x + 6, y - 78, w.pages(ownPages(mem)).replace(/^第 (\d+) 页$/, '$1 页').replace(/^Page (\d+)$/, '$1 pages'), 24, { color: '#fff3cf' }, 6); continue; } for (let k = 0; k < 3; k++) { const m = mem.pages[i * 3 + k], ok = !!mem.sewn[i] || (m && ready(lay(i * 3 + k, m.at), STORY[i * 3 + k].rules)); p.plate(x - 38 + k * 44, y - 78, 34, 34, ok ? 'main' : 'dark', 6); if (ok) p.picture(x - 38 + k * 44, y - 77, 'done', 24, 24, 8); } if (mem.sewn[i]) p.button(x, y - 222, 200, 66, 'side', () => { hear(ctx, 'page'); ctx.goto('book', { book: i }); }, w.redo, 24); }
    if (!n) { const t = p.text(300, -240, w.needs, 26, { color: PAL.ink, fit: 620 }); p.plate(300, -240, t.width + 50, 56, 'slip', 1); } p.back = () => ctx.goto('title');
  }
  update(dt: number): void { this.panel.update(dt); }
}
