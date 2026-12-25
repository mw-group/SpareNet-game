// Title, the choice of the way, and the shore with its parks.
import type { Ctx } from '../../../engine/api/core';
import { FINDS, PAL, prepare } from './art';
import type { Cell } from './ice';
import { helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { cast, memory } from './store';
import { Panel } from './ui';
import { View } from './view';
import { langOf, TEXT } from './words';

const lay = (ctx: Ctx, bg: string): void => { prepare(ctx, [bg]); ctx.platform.mayLeave(true); ctx.audio.loop('calm', { volume: 0.4 }); ctx.audio.loop('sea', { volume: 0.25 }); ctx.world.spawn({ x: 0, y: 0, image: bg, size: { width: 1680, height: 960 }, layer: -20 }); };
export class Title {
  private panel: Panel; private over: { update(dt: number): void } | null = null;
  constructor(private ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], m = memory(ctx); lay(ctx, 'poster'); const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(0, 262, w.title, lang === 'en' ? 92 : 112, { font: 'title', color: '#fffaf0', fit: 1160, outline: { color: '#8f3d2d', width: lang === 'en' ? 9 : 14 } } as never, 6); const l = p.text(0, 168, w.line, 32, { fit: 1100 }); p.plate(0, 168, l.width + 56, 60, 'slip', 1); const go = (): void => { if (m.rest) ctx.goto('drift'); else if (!m.parks.length) { cast(ctx, 0); ctx.goto('drift'); } else this.choose(); };
    const more = m.parks.length > 0; p.button(0, -290, 400, 116, 'main', go, m.rest ? w.go : more ? w.anew : w.start, 48); p.button(350, -290, 250, 98, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 34); if (more) p.button(-350, -290, 250, 98, 'side', () => ctx.goto('shore'), w.parks, 32); else if (m.rest && m.rest.state.sea > 0) p.button(-350, -290, 250, 98, 'side', () => this.choose(), w.anew, 32);
  }
  /** South or round by the north. */
  private choose(): void {
    const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 80, 0.25), open = m.parks.length > 0, done = (): void => { p.close(); this.over = null; }; prepare(ctx, ['sun', 'moon']); p.veil('#2f4a6388'); p.plate(0, 0, 1100, 560, 'sheet'); p.text(0, 214, w.choose, 48, { font: 'title' }); if (m.rest) p.text(0, 156, w.sure, 28, { color: '#b8432c', fit: 1000 });
    ([[w.south, w.southLine, 'sun', 0], [w.winter, open ? w.winterLine : w.locked, 'moon', 1]] as [string, string, string, number][]).forEach(([a, b, pic, r], i) => { const x = i ? 262 : -262, on = !r || open, q = p.button(x, -20, 500, 270, on ? 'card' : 'off', () => { if (!on) { hear(ctx, 'no'); return; } cast(ctx, r); ctx.goto('drift'); }); q.parts.push(p.picture(x, 56, pic, 92, 92), p.text(x, -24, a, 42, { font: 'title', fit: 460 }), p.text(x, -96, b, 28, { width: 450 })); }); p.button(0, -222, 260, 84, 'side', done, w.back, 32); p.back = done; this.over = p;
  }
  update(dt: number): void { if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
/** The harbour: one park at a time, with everything that stood on the ice. */
export class Shore {
  private panel: Panel; private view: View | null = null; private at: number;
  constructor(private ctx: Ctx, fresh: boolean) { lay(ctx, 'quay'); if (fresh) hear(ctx, 'home'); this.at = memory(ctx).parks.length - 1; this.panel = this.build(fresh); }
  private build(fresh: boolean): Panel {
    const { ctx } = this, w = TEXT[langOf(ctx)], { parks } = memory(ctx), p = new Panel(ctx, 40, fresh ? 0.8 : 0.2), k = parks[this.at]; p.text(0, 300, fresh ? w.home : w.parks, 56, { font: 'title', color: '#fffaf0', fit: 900, outline: { color: '#8f3d2d', width: 10 } } as never); this.view?.clear(); this.view = null;
    if (!k) { const t = p.text(0, 0, w.empty, 32, { fit: 1000 }); p.plate(0, 0, t.width + 60, 80, 'slip', 1); } else { const cells: Cell[] = k.cells.map(([q, r, item]) => ({ q, r, t: 60, item: item === 'stove' || !item.startsWith('bed') ? item : '' })); this.view = new View(ctx, { x: 0, y: -40, w: 1000, h: 370 }, true); this.view.show(cells, true); this.view.folk(k.cells.filter((c) => c[2].startsWith('bed')).length, k.cells.some((c) => c[2] === 'bed2')); this.view.men.forEach((m, i) => { const free = k.cells.filter((c) => !c[2] || c[2].startsWith('bed')), c = free[(i * 5 + 2) % Math.max(1, free.length)]; if (c) this.view!.send(i, `${c[0]},${c[1]}`, i % 2 ? 'sit' : 'stand', 0, -4, i % 2 ? -1 : 1); }); this.view.jump(); const things = k.cells.filter((c) => FINDS.includes(c[2])).length, t = p.text(0, 226, fresh ? w.homeLine(k.cells.length) : w.park(this.at + 1, k.cells.length, things), 31, { fit: 1100 }); p.plate(0, 226, t.width + 56, 58, 'slip', 1); }
    p.button(0, -296, 340, 98, 'main', () => ctx.goto('title'), w.out, 36); p.first = 0; p.back = (): void => ctx.goto('title'); if (parks.length > 1) { const go = (d: number) => (): void => { this.at = (this.at + d + parks.length) % parks.length; const m = p.mark; p.close(); this.panel = this.build(false); this.panel.mark = m; }; p.button(-540, -296, 150, 98, 'side', go(-1), '←', 44); p.button(540, -296, 150, 98, 'side', go(1), '→', 44); } return p;
  }
  update(dt: number): void { this.view?.update(dt); this.panel.update(dt); }
}
void PAL;
