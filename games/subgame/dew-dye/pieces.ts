// Dew & Dye, pieces shared by the scenes: the garden, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import { CREAM, Group, H, INK, L, RED, Stage, W } from './kit';
import { LEVELS } from './levels';
import { look } from './look';

export interface Progress { open: number; stars: number[]; best: number[]; seen: boolean }
export const progress = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { open: 1, stars: [], best: [], seen: false });
export const total = (p: Progress): number => p.best.reduce((sum, v) => sum + (v || 0), 0);
export const nextLevel = (p: Progress): number => Math.min(p.open, LEVELS.length);

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('morning', { volume: 0.45 });
}

/** Early light over the garden. */
export function garden(s: Stage): void {
  s.pic('bg-garden', 0, 0, L.back);
}

/** Light and petals in the air, for the title. */
export function air(s: Stage): void {
  s.fx.emitter(FX.motes, { x: 0, y: 160, rate: 3, layer: L.vine });
  s.fx.emitter(FX.petals, { x: 0, y: H / 2 + 20, rate: 0.5, layer: L.vine + 1 });
}

/** The leafy branch the dew hangs from. */
export function branch(s: Stage, y: number): void {
  s.pic('branch', 0, y + 6, L.vine);
}

export class Panel {
  parts: Actor[] = [];
  groups: Group[] = [];
  private shade: Actor;
  private s: Stage;

  constructor(s: Stage, height: number, title: string, width = 600) {
    this.s = s;
    this.shade = s.box(0, 0, W + 40, H + 40, '#24403a', L.shade);
    this.shade.alpha = 0;
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.6 * k; });
    // The shade also keeps taps away from the buttons under it.
    this.shade.onTap(() => undefined);
    const top = height / 2;
    this.parts = [
      s.skin('panel', 0, 0, width, height, L.panel),
      s.skin('banner', 0, top - 4, width - 60, 110, L.panel), s.sign(0, top + 2, title, title.length > 20 ? 34 : 46, CREAM, L.panel + 1),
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

  icon(name: string, x: number, y: number, scale = 1): Group {
    const g = new Group(this.s.ctx, look(name), x, y, L.panel + 1);
    g.scale = scale;
    g.refresh();
    this.groups.push(g);
    return g;
  }

  /** Which two colours make which third. */
  mixes(y: number): void {
    ['ryo', 'ybg', 'rbp'].forEach((m, i) => {
      const x = (i - 1) * 196;
      this.icon(m[0], x - 66, y, 0.54);
      this.icon(m[1], x - 4, y, 0.54);
      this.icon(m[2], x + 64, y, 0.7);
      this.text(x - 35, y, '+', 26);
      this.text(x + 27, y, '=', 26);
    });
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
    void this.s.run(0.15, (k) => { this.shade.alpha = 0.6 * (1 - k); }).then(() => this.shade.kill());
  }
}

export function showHelp(s: Stage, done: () => void): void {
  const p = new Panel(s, 900, s.say('help'), 690);
  const size = s.lang === 'en' ? 26 : 27;
  for (const [i, k] of ['r', 'r', 'r'].entries()) p.icon(k, -44 + i * 44, 320, 0.56);
  p.text(0, 248, s.say('help1'), size);
  p.mixes(130);
  p.text(0, 58, s.say('help2'), size);
  p.icon('l', -46, -60, 0.9);
  p.icon('awake', 46, -56, 0.95);
  p.text(0, -148, s.say('help3'), size);
  p.keys(900);
  p.button(0, -338, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); done(); });
}
