// Dew & Dye, pieces shared by the scenes: the garden, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import { BLUE, CREAM, Group, H, INK, L, Stage, W } from './kit';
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
  ctx.audio.music('morning', { volume: 0.32 });
}

/** Early light over hills. */
export function garden(s: Stage): void {
  ['#d9f2ee', '#e2f5e9', '#ebf7e1', '#f4f8da', '#fbf6d6'].forEach((color, i) => s.box(0, 560 - i * 230, W + 40, 236, color, L.back));
  s.dot(230, 330, 150, '#fff6c4', L.back).alpha = 0.6;
  s.dot(230, 330, 100, '#fffbe2', L.back).alpha = 0.8;
  s.dot(-240, -760, 460, '#c5e6ae', L.back + 1);
  s.dot(270, -800, 470, '#b2dc9c', L.back + 1);
  s.dot(0, -960, 520, '#9dcf88', L.back + 1);
}

/** The leafy branch the dew hangs from. */
export function branch(s: Stage, y: number): void {
  s.box(0, y, W + 40, 16, '#8a6a48', L.vine, 8);
  for (let i = 0; i < 13; i++) {
    const x = -342 + i * 57;
    s.box(x, y + (i % 2 ? 10 : -2), 66, 30, i % 3 ? '#76bb68' : '#5fa857', L.vine, 15, i % 2 ? 24 : -20);
  }
}

export class Panel {
  parts: Actor[] = [];
  groups: Group[] = [];
  private shade: Actor;
  private s: Stage;

  constructor(s: Stage, height: number, title: string, color: string, width = 600) {
    this.s = s;
    this.shade = s.box(0, 0, W + 40, H + 40, '#24403a', L.shade);
    this.shade.alpha = 0;
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.6 * k; });
    // The shade also keeps taps away from the buttons under it.
    this.shade.onTap(() => undefined);
    const top = height / 2;
    this.parts = [
      s.box(0, -9, width, height, '#00000040', L.panel, 34), s.box(0, 0, width, height, CREAM, L.panel, 34),
      s.box(0, top, width - 110, 88, color, L.panel, 30), s.text(0, top, title, title.length > 20 ? 34 : 42, '#ffffff', L.panel + 1),
    ];
  }

  text(x: number, y: number, text: string, size: number, color = INK): Actor {
    const a = this.s.text(x, y, text, size, color, L.panel + 1);
    this.parts.push(a);
    return a;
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

  close(): void {
    for (const a of this.parts) if (a.alive) a.kill();
    for (const g of this.groups) g.kill();
    void this.s.run(0.15, (k) => { this.shade.alpha = 0.6 * (1 - k); }).then(() => this.shade.kill());
  }
}

export function showHelp(s: Stage, done: () => void): void {
  const p = new Panel(s, 860, s.say('help'), BLUE, 670);
  const size = s.lang === 'en' ? 26 : 27;
  for (const [i, k] of ['r', 'r', 'r'].entries()) p.icon(k, -44 + i * 44, 320, 0.56);
  p.text(0, 248, s.say('help1'), size);
  p.mixes(130);
  p.text(0, 58, s.say('help2'), size);
  p.icon('l', -46, -60, 0.9);
  p.icon('awake', 46, -56, 0.95);
  p.text(0, -148, s.say('help3'), size);
  p.button(0, -322, 320, 92, s.say('ok'), '#e8595c', 'ok', () => { p.close(); done(); });
}
