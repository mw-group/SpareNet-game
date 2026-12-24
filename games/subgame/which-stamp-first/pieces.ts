// Which Stamp Went First, parts used by several scenes: music, the one who speaks, the pages that explain.
import type { Actor, Ctx } from '../../../engine/api/core';
import { FAINT, L, Panel, type Stage } from './kit';
import { picture, type Stamp } from './rules';

let playing = '';
export function music(ctx: Ctx, name = 'desk'): void {
  if (playing === name) return;
  playing = name;
  ctx.audio.music(name, { volume: name === 'desk' ? 0.4 : 0.6, fade: 1.4 });
}

/** One of the four who live in the shop. They breathe, and hop when something went well. */
export class Who {
  readonly a: Actor; readonly n: number;
  private s: Stage; private y: number; private hopT = 1; private glad = 0; private seed: number;
  constructor(s: Stage, n: number, x: number, y: number, layer: number, k = 1) {
    this.s = s; this.n = n; this.y = y; this.seed = n * 1.7;
    this.a = s.pic('who-' + n, x, y, layer, k);
    s.each((dt) => {
      if (!this.a.alive) return;
      this.hopT = Math.min(1, this.hopT + dt * 3); this.glad -= dt;
      this.a.setImage(s.art.need(`who-${n}${this.glad > 0 ? '-glad' : ''}`));
      // Whole dots only: pixel people do not slide by halves.
      const up = Math.sin(s.ctx.time.now * 2.2 + this.seed) > 0.4 ? 4 : 0;
      this.a.y = this.y + up + Math.round(Math.sin(this.hopT * Math.PI) * 9) * 4;
    });
  }
  hop(glad = 1.6): void { this.hopT = 0; this.glad = glad; }
}

/** Help in four pages. */
export function showHelp(s: Stage, done: () => void): void {
  let page = 0;
  const hand: Stamp[] = [{ shape: 0, color: 0 }, { shape: 1, color: 1 }, { shape: 5, color: 2 }];
  const card = (n: number): string => s.art.card('help' + n, picture(hand, [{ i: 0, x: 2, y: 2 }, { i: 1, x: 1, y: 4 }, { i: 2, x: 2, y: 3 }].slice(0, n)), 7);
  const open = (): void => {
    const p = new Panel(s, 660, 860, s.say('help')), on = L.panel + 1, y = 90;
    const pic = (name: string, x: number, v: number, k = 1): Actor => { const a = s.ctx.world.spawn({ x: x, y: v, image: name, layer: on }); a.scaleX = a.scaleY = k; p.add(a); return a; };
    if (page === 0) { pic(card(1), -150, y, 1.1); pic(s.art.need('face-1-1'), 150, y - 70, 1.3); pic(s.art.need('knob-1'), 150, y + 40, 1.2); pic(s.art.need('i-next'), 20, y).alpha = 0; }
    if (page === 1) { pic(card(1), -160, y, 1.05); pic(card(2), 160, y, 1.05); }
    if (page === 2) { [3, 2, 1].forEach((n, i) => pic(card(n), (i - 1) * 204, y, 0.78)); }
    if (page === 3) { pic(card(2), -140, y, 1.1); pic(s.art.need('face-5-2'), 170, y + 50, 1.3); pic(s.art.need('i-turn'), 170, y - 70, 1.4); pic(s.art.sheet(100, 80, '#443a72'), 170, y - 70); pic(s.art.need('i-turn'), 170, y - 70, 1.3); }
    p.text(0, -140, s.fold(s.say('help' + (page + 1)), 34, 560), 34);
    p.text(0, -262, `${page + 1} / 4`, 28, 'center', FAINT);
    p.button(-155, -350, 280, 96, page ? s.say('back') : s.say('ok'), 'dark', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(155, -350, 280, 96, page < 3 ? '' : s.say('ok'), 'red', page < 3 ? 'next' : 'ok', () => { p.close(); if (page < 3) { page++; open(); } else done(); }, page < 3 ? 'i-next' : undefined);
  };
  s.first = 'next';
  open();
}
