// The book of guests: everybody who may live here, what they like, and who has been met.
import type { Ctx } from '../../../engine/api/core';
import { BEASTS } from './beings';
import { PAL } from './look';
import { Panel } from './panel';
import { hear } from './sounds';
import { BEASTS_T, UI, type Lang } from './words';

const COLS = 6;
let last = 0;
export class BookPanel extends Panel {
  private page: Panel | null = null;
  constructor(ctx: Ctx, private lang: Lang, private known: Set<string>, close: () => void) {
    super(ctx, 80);
    this.shade(); this.board(0, 0, 1200, 660); this.title(-250, 276, UI.book[lang], 38);
    this.text(-250, 230, UI.met[lang].replace('#', String(BEASTS.filter((b) => known.has(b.id)).length)).replace('@', String(BEASTS.length)), 23, PAL.soft);
    BEASTS.forEach((b, i) => {
      const x = -505 + (i % COLS) * 102, y = 162 - Math.floor(i / COLS) * 98, met = known.has(b.id), parts = [this.board(x, y, 94, 90, 'slot', 1)];
      parts.push(b.way === 'glow' ? this.keep(ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 10, color: '#d8e04a' }, layer: this.base + 4 })) : this.still(x, y, b.sheet, b.row * 4, 84, 68));
      if (!met) { parts[1].alpha = 0.16; parts.push(this.text(x, y, '?', 34, PAL.soft)); }
      this.area(x, y, 98, 94, () => { hear(ctx, 'tap'); this.show(i); }, parts);
    });
    this.button(515, 262, 84, 66, 'side', close, '×', 34);
    this.back = close; this.first = last; this.show(last);
  }
  private show(i: number): void {
    last = i; this.page?.close(); const b = BEASTS[i], met = this.known.has(b.id), [name, likes, about] = BEASTS_T[b.id], { lang } = this, m = (this.page = new Panel(this.ctx, this.base + 6, 0)), x = 345;
    m.board(x, -36, 420, 500, 'plaque');
    if (b.way === 'glow') m.keep(this.ctx.world.spawn({ x, y: 110, shape: { kind: 'circle', radius: 20, color: '#d8e04a' }, layer: m.base + 4 })); else m.still(x, 105, b.sheet, b.row * 4, 210, 170).alpha = met ? 1 : 0.16;
    m.text(x, 0, met ? name[lang] : UI.unseen[lang], 30); m.text(x, -52, UI.likes[lang], 24, PAL.warm); m.text(x, -112, likes[lang], 26, PAL.ink, 'center', 370);
    if (met) m.text(x, -214, about[lang], 24, PAL.soft, 'center', 370);
  }
  close(): void { this.page?.close(); super.close(); }
}
