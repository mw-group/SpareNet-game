// Tide Solitaire, pieces shared by the scenes: the beach, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import { Card } from './cards';
import { DEALS } from './deals';
import { BLUE, CREAM, Group, H, INK, L, RED, Stage, W } from './kit';
import { look, suit, type Part } from './look';

/** `best` holds points, `stars` stars, both by level. */
export interface Progress { open: number; best: number[]; stars: number[]; seen: boolean }
export const progress = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { open: 1, best: [], stars: [], seen: false });
export const total = (p: Progress): number => p.best.reduce((sum, v) => sum + (v || 0), 0);
export const nextLevel = (p: Progress): number => Math.min(p.open, DEALS.length);

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('beach', { volume: 0.3 });
}

/** Sand with a few things that the sea left there. */
export function beach(s: Stage): void {
  s.box(0, 0, W + 40, H + 40, '#f6e2b5', L.back);
  s.box(0, 560, W + 40, 260, '#fbedca', L.back);
  const spots: [number, number, number][] = [[-300, 420, 9], [-250, 500, 6], [310, 300, 8], [250, 520, 7], [-330, 120, 7], [320, 60, 6], [60, 470, 5], [-40, -40, 6], [180, 180, 5], [-200, 260, 5]];
  for (const [x, y, r] of spots) s.dot(x, y, r, '#e6cb92', L.back);
}

/** The sea: a see-through sheet with a wavy edge. `at` gives the height of its edge. */
export function sea(s: Stage, layer: number, bottom: number, at: () => number): void {
  const sheet = s.box(0, 0, W + 60, 100, '#1fa3d8', layer);
  sheet.alpha = 0.42;
  const foam = Array.from({ length: 13 }, (_, i) => s.dot(-372 + i * 62, 0, 20, '#ffffff', layer));
  const under = Array.from({ length: 13 }, (_, i) => s.dot(-341 + i * 62, 0, 20, '#8bd6f2', layer));
  s.each(() => {
    const top = at(), t = s.ctx.time.now;
    sheet.y = (top + bottom) / 2;
    sheet.scaleY = Math.max(0.001, (top - bottom) / 100);
    foam.forEach((d, i) => { d.y = top - 6 + 5 * Math.sin(t * 1.7 + i * 0.9); d.scaleY = 0.42; d.alpha = 0.85; });
    under.forEach((d, i) => { d.y = top - 14 + 4 * Math.sin(t * 1.3 + i * 1.3); d.scaleY = 0.5; d.alpha = 0.6; });
  });
}

export class Panel {
  parts: Actor[] = [];
  groups: Group[] = [];
  private shade: Actor;
  private s: Stage;

  constructor(s: Stage, height: number, title: string, color: string, width = 600) {
    this.s = s;
    this.shade = s.box(0, 0, W + 40, H + 40, '#23304d', L.shade);
    this.shade.alpha = 0;
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.58 * k; });
    // The shade also keeps taps away from the buttons under it.
    this.shade.onTap(() => undefined);
    const top = height / 2;
    this.parts = [
      s.box(0, -9, width, height, '#00000040', L.panel, 26), s.box(0, 0, width, height, CREAM, L.panel, 26),
      s.box(0, top, width - 110, 88, color, L.panel, 20), s.text(0, top, title, title.length > 20 ? 34 : 42, '#ffffff', L.panel + 1),
    ];
  }

  text(x: number, y: number, text: string, size: number, color = INK): Actor {
    const a = this.s.text(x, y, text, size, color, L.panel + 1);
    this.parts.push(a);
    return a;
  }

  art(parts: Part[], x: number, y: number, scale = 1): Group {
    const g = new Group(this.s.ctx, parts, x, y, L.panel + 1);
    g.scale = scale;
    g.refresh();
    this.groups.push(g);
    return g;
  }

  button(x: number, y: number, w: number, h: number, label: string, color: string, tag: string, fn: () => void): void {
    this.parts.push(...this.s.button(x, y, w, h, label, color, L.panel + 1, tag, fn));
  }

  close(): void {
    for (const a of this.parts) if (a.alive) a.kill();
    for (const g of this.groups) g.kill();
    void this.s.run(0.15, (k) => { this.shade.alpha = 0.58 * (1 - k); }).then(() => this.shade.kill());
  }
}

export function showHelp(s: Stage, done: () => void): void {
  const p = new Panel(s, 1080, s.say('help'), BLUE, 690);
  const size = s.lang === 'en' ? 23 : 25;
  const card = (c: number, x: number, y: number, k: number): void => {
    const g = new Card(s, c, x, y, L.panel + 1);
    g.scale = k;
    g.refresh();
    p.groups.push(g);
  };
  const arrow = (x: number, y: number, up: boolean): Part[] => [['r', x - 9, y, 26, 8, BLUE, 3, up ? 45 : -45], ['r', x + 9, y, 26, 8, BLUE, 3, up ? -45 : 45]];
  const rows = [380, 212, 44, -124, -292];
  rows.forEach((y, i) => p.text(92, y, s.say('help' + (i + 1)), size));
  // 6 takes 7 or 5; spade up, heart down; a wet card; the stock; the bucket.
  card(18, -276, rows[0], 0.78); card(6, -186, rows[0], 0.78);
  p.art([...suit(0, -40, 26), ...suit(2, 0, 26), ...arrow(42, 26, true), ...suit(1, -40, -26), ...suit(3, 0, -26), ...arrow(42, -26, false)], -232, rows[1], 1.15);
  const wet = new Card(s, 34, -232, rows[2], L.panel + 1);
  wet.scale = 0.88;
  wet.mark(false, true);
  wet.refresh();
  p.groups.push(wet);
  p.art([['r', 0, -34, 170, 62, '#1fa3d899', 10], ['r', 0, -4, 170, 7, '#ffffff', 3]], -232, rows[2]);
  p.art(look('back'), -232, rows[3], 0.88);
  p.art(look('bucket'), -232, rows[4], 1.1);
  p.button(0, -440, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); done(); });
}
