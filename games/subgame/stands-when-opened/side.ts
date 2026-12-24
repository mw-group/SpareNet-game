// The sheet of paper at the left edge, and the line of words under the book with whoever says it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export class Sheet {
  private cells: Actor[] = [];
  private words: Actor | null = null;
  private p: Panel;
  private place: [number, number];
  private total: number;
  private ctx: Ctx;
  constructor(ctx: Ctx, p: Panel, x: number, top: number, total: number) { this.ctx = ctx; this.total = total; const cols = total > 50 ? 10 : 8, s = 200 / cols, rows = Math.ceil(total / cols), h = rows * s; p.plate(x, top - h / 2 - 22, 226, h + 66, 'slip'); for (let i = 0; i < total; i++) this.cells.push(p.keep(ctx.world.spawn({ x: x - 100 + s * ((i % cols) + 0.5), y: top - s * (Math.floor(i / cols) + 0.5), shape: { kind: 'rect', width: s - 3, height: s - 3, color: PAL.sun, radius: 2 }, layer: 44 }))); this.p = p; this.place = [x, top - h - 24]; this.bottom = top - h - 58; }
  readonly bottom: number;
  show(used: number): void { const w = TEXT[langOf(this.ctx)], n = this.total - used; this.cells.forEach((c, i) => { c.alpha = i < used ? 0.2 : 1; }); this.p.drop(this.words); this.words = this.p.text(...this.place, n < 0 ? w.over(-n) : w.left(n), 25, { color: n < 0 ? '#c8321c' : PAL.ink, fit: 208 }); }
}
export class Talk {
  private ctx: Ctx;
  private panel: Panel;
  private a: Actor[] = [];
  private who: Actor;
  private t = 0;
  private rest = '';
  constructor(ctx: Ctx, panel: Panel) { this.ctx = ctx; this.panel = panel; prepare(ctx, ['jia', 'grandpa']); this.who = panel.picture(574, -280, 'jia', 132, 154, 6); }
  private put(s: string, style: string): void { for (const a of this.a) this.panel.drop(a); const en = langOf(this.ctx) === 'en', t = this.panel.text(-70, -332, s, en ? 24 : 26, { color: style === 'dark' ? '#fdf6e4' : PAL.ink, fit: 960 }); this.a = [t, this.panel.plate(-70, -332, Math.max(360, t.width + 50), 48, style, 1)]; }
  /** What stands there while nobody says anything. */
  line(s: string): void { this.rest = s; if (this.t <= 0) this.put(s, 'dark'); }
  say(s: string, who: 'jia' | 'grandpa' = 'jia', time = 4): void { this.t = time; this.who.setImage(who); this.put(s, 'slip'); const y = -280; this.who.y = y - 10; void this.who.tween({ y }, 0.3, 'out'); }
  update(dt: number): void { if (this.t > 0) { this.t -= dt; if (this.t <= 0) { this.who.setImage('jia'); this.put(this.rest, 'dark'); } } }
}
