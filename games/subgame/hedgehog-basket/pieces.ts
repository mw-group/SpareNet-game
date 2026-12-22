// Hedgehog's Basket, pieces shared by the scenes: the forest floor, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import { BOARDS } from './boards';
import { BROWN, CREAM, GREEN, Group, H, INK, L, PLUM, RED, Stage, W } from './kit';
import { chip, look, type Part } from './look';

/** `best` holds points, `stars` stars, both by level. */
export interface Progress { open: number; best: number[]; stars: number[]; seen: boolean }
export const progress = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { open: 1, best: [], stars: [], seen: false });
export const total = (p: Progress): number => p.best.reduce((sum, v) => sum + (v || 0), 0);
export const nextLevel = (p: Progress): number => Math.min(p.open, BOARDS.length);
/** Colours of the three tools. */
export const TOOL_COLORS = { turn: GREEN, pick: '#c8641a', sign: PLUM };

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('forest', { volume: 0.28 });
}

/** Moss with a few lighter tufts. */
export function moss(s: Stage): void {
  s.box(0, 0, W + 40, H + 40, '#5d7d4a', L.back);
  for (let i = 0; i < 8; i++) for (let k = 0; k < 14; k++) {
    const x = -340 + i * 100 + (k % 2) * 50 + ((i * 7 + k * 3) % 5) * 6, y = -650 + k * 102 + ((i * 3 + k * 5) % 4) * 8;
    for (const d of [-1, 0, 1]) s.box(x + d * 7, y, 5, 18, '#6f9158', L.back, 2, -d * 24);
  }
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

/** Two numbers as they stand on a turned leaf. */
const numbers = (good: number, bad: number): Part[] => [['r', 0, 0, 88, 88, '#ead6aa', 14], ...chip('good', good ? 'full' : 'zero', -21), ...chip('bad', bad ? 'full' : 'zero', 22)];

export function showHelp(s: Stage, done: () => void): void {
  const p = new Panel(s, 1120, s.say('help'), BROWN, 696);
  const rows = [400, 226, 52, -122, -296], x = -252;
  rows.forEach((y, i) => p.text(78, y, s.say('help' + (i + 1)), s.lang === 'en' ? 24 : 25));
  for (const [row, good, bad] of [[0, 2, 1], [4, 1, 1]]) {
    p.art(numbers(good, bad), x, rows[row], 1.15);
    p.text(x - 24, rows[row], String(good), 38, '#ffffff');
    p.text(x + 25, rows[row], String(bad), 38, '#ffffff');
  }
  p.art(look('leaf0'), x, rows[1]);
  p.art(look('good'), x, rows[2], 1.2);
  p.art(look('bad'), x - 38, rows[3]);
  p.art(look('sign'), x + 36, rows[3]);
  p.button(0, -462, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); done(); });
}

/** Leaves that sail down over the whole screen, for the title. */
export function falling(s: Stage): void {
  const leaves = Array.from({ length: 9 }, (_, i) => {
    const g = new Group(s.ctx, look('leaf' + (i % 4)), 0, 0, L.soil);
    g.scale = 0.42 + (i % 3) * 0.12;
    return { g: g, x: -330 + i * 82, y: 700 - ((i * 317) % 1300), v: 40 + (i % 4) * 14, p: i * 1.7 };
  });
  s.each((dt) => leaves.forEach((l) => {
    l.y -= l.v * dt;
    if (l.y < -740) l.y = 740;
    l.g.angle = Math.sin(s.ctx.time.now + l.p) * 40 + l.p * 30;
    l.g.at(l.x + Math.sin(s.ctx.time.now * 0.8 + l.p) * 40, l.y);
  }));
}
