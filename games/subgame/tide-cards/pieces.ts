// Tide Solitaire, pieces shared by the scenes: the beach, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import { Card } from './cards';
import * as FX from './effects';
import type { Level } from './rules';
import { CREAM, Group, H, INK, L, RED, Stage, W } from './kit';
import { look, SIZES, suit, type Part } from './look';

/** The stars of every level, only to be shown: what is open and the best points are kept by the platform. */
export interface Progress { stars: number[]; seen: boolean }
export const progress = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { stars: [], seen: false });
export function total(ctx: Ctx): number {
  let sum = 0;
  for (let i = 0; i < ctx.content.count('levels'); i++) sum += ctx.content.best('levels', i);
  return sum;
}
/** The last level that is open, counted from 1. */
export const nextLevel = (ctx: Ctx): number => ctx.content.reached('levels') + 1;

/** Asks the platform for a level and begins it. A level that is not open yet leads to the list. */
export function start(ctx: Ctx, level: number): void {
  if (level - 1 > ctx.content.reached('levels')) { ctx.goto('levels'); return; }
  void ctx.content.get<Level>('levels', level - 1).then((plan) => {
    ctx.platform.event('level_start', { level: level });
    ctx.goto('play', { level: level, plan: plan });
  });
}

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('beach', { volume: 0.42 });
}

/** Sand with a few things that the sea left there. */
export function beach(s: Stage): void {
  s.pic('bg-beach', 0, 0, L.back);
}

/** Dust in the sun, for the title. */
export function dust(s: Stage): void {
  s.fx.emitter(FX.motes, { x: 0, y: 260, rate: 3, layer: L.floor });
}

/** The sea: a see-through sheet with foam along its edge. `at` gives the height of the edge. */
export function sea(s: Stage, layer: number, at: () => number): void {
  const sheet = s.pic('sea', 0, 0, layer);
  sheet.alpha = 0.55;
  const far = s.pic('foam', 0, 0, layer), foam = s.pic('foam', 0, 0, layer);
  far.scaleX = -1;
  far.alpha = 0.45;
  const rise = s.fx.emitter(FX.bubbles, { x: 0, y: 0, rate: 1.6, layer: layer });
  s.each(() => {
    const top = at(), t = s.ctx.time.now;
    sheet.y = top - SIZES.sea[1] / 2;
    foam.x = 30 * Math.sin(t * 0.5); foam.y = top - 8 + 3 * Math.sin(t * 0.9);
    far.x = 30 * Math.sin(t * 0.37 + 2); far.y = top - 26 + 4 * Math.sin(t * 0.7 + 1);
    rise.y = top - 240;
  });
}

export class Panel {
  parts: Actor[] = [];
  groups: Group[] = [];
  private shade: Actor;
  private s: Stage;

  constructor(s: Stage, height: number, title: string, width = 600) {
    this.s = s;
    this.shade = s.box(0, 0, W + 40, H + 40, '#23304d', L.shade);
    this.shade.alpha = 0;
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.58 * k; });
    // The shade also keeps taps away from the buttons under it.
    this.shade.onTap(() => undefined);
    const top = height / 2;
    this.parts = [
      s.skin('panel', 0, 0, width, height, L.panel),
      s.skin('banner', 0, top - 4, width - 60, 110, L.panel), s.sign(0, top + 2, title, title.length > 20 ? 34 : 44, CREAM, L.panel + 1),
    ];
  }

  text(x: number, y: number, text: string, size: number, color = INK): Actor {
    const a = this.s.text(x, y, text, size, color, L.panel + 1);
    this.parts.push(a);
    return a;
  }

  sign(x: number, y: number, text: string, size: number, color = INK): void {
    this.parts.push(this.s.sign(x, y, text, size, color, L.panel + 1));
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

  /** What the keys do, on a dark band under the sheet; not on a phone. */
  keys(height: number): void {
    if (this.s.ctx.input.device === 'touch') return;
    const y = -height / 2 - 62, band = this.s.box(0, y, 640, 84, '#1c2746', L.panel, 22);
    band.alpha = 0.8;
    this.parts.push(band, this.s.text(0, y, this.s.say('keys'), 24, CREAM, L.panel + 1));
  }

  close(): void {
    for (const a of this.parts) if (a.alive) a.kill();
    for (const g of this.groups) g.kill();
    void this.s.run(0.15, (k) => { this.shade.alpha = 0.58 * (1 - k); }).then(() => this.shade.kill());
  }
}

export function showHelp(s: Stage, done: () => void): void {
  const p = new Panel(s, 1100, s.say('help'), 696);
  const size = s.lang === 'en' ? 23 : 25;
  const card = (c: number, x: number, y: number, k: number): void => {
    const g = new Card(s, c, x, y, L.panel + 1);
    g.scale = k;
    g.refresh();
    p.groups.push(g);
  };
  const arrow = (x: number, y: number, up: boolean): Part => ['i', up ? 'arrow-up' : 'arrow-down', x, y];
  const rows = [380, 212, 44, -124, -292];
  rows.forEach((y, i) => p.text(92, y, s.say('help' + (i + 1)), size));
  // 6 takes 7 or 5; spade up, heart down; a wet card; the stock; the bucket.
  card(18, -276, rows[0], 0.78); card(6, -186, rows[0], 0.78);
  p.art([...suit(0, -40, 26), ...suit(2, 0, 26), arrow(42, 26, true), ...suit(1, -40, -26), ...suit(3, 0, -26), arrow(42, -26, false)], -232, rows[1], 1.15);
  const wet = new Card(s, 34, -232, rows[2], L.panel + 1);
  wet.scale = 0.88;
  wet.mark(false, true);
  wet.refresh();
  p.groups.push(wet);
  p.art([['r', 0, -34, 150, 62, '#1fa3d899', 10], ['i', 'foam', 0, -4, 160, 16]], -232, rows[2]);
  p.art(look('back'), -232, rows[3], 0.88);
  p.art(look('bucket'), -232, rows[4], 1.1);
  p.keys(1100);
  p.button(0, -448, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); done(); });
}
