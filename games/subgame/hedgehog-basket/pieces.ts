// Hedgehog's Basket, pieces shared by the scenes: the forest floor, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, GREEN, Group, H, INK, L, PLUM, RED, Stage, W } from './kit';
import * as FX from './effects';
import { chip, look, type Part } from './look';
import type { Start } from './rules';

/** What this game remembers by itself. The boards, how far they are open and the best points are the platform's. */
export interface Progress { stars: number[]; seen: boolean }
export const progress = (ctx: Ctx): Progress => {
  const p = ctx.save.get<Partial<Progress>>('progress', {});
  return { stars: (p.stars ?? []).slice(), seen: !!p.seen };
};
export const levelCount = (ctx: Ctx): number => ctx.content.count('boards');
/** The furthest level that is open, counted from 1. */
export const nextLevel = (ctx: Ctx): number => ctx.content.reached('boards') + 1;
export const total = (ctx: Ctx): number => {
  let sum = 0;
  for (let i = 0; i < levelCount(ctx); i++) sum += ctx.content.best('boards', i);
  return sum;
};

let opening = false;
/** Fetches level `n`, counted from 1, and begins it. */
export async function openLevel(ctx: Ctx, n: number): Promise<void> {
  if (opening) return;
  opening = true;
  try {
    const board = await ctx.content.get<Start>('boards', n - 1);
    ctx.platform.event('level_start', { level: n });
    ctx.goto('play', { level: n, board: board });
  } finally { opening = false; }
}
/** Colours of the three tools. */
export const TOOL_COLORS = { turn: GREEN, pick: RED, sign: PLUM };

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('forest', { volume: 0.45 });
}

/** The forest floor under every board and list. */
export function moss(s: Stage): void {
  s.pic('bg-moss', 0, 0, L.back);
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
    this.parts.push(...this.s.line(x, y, text, size, color, L.panel + 1));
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

/** Two numbers as they stand on a turned leaf. */
const numbers = (good: number, bad: number): Part[] => [['i', 'open', 0, 0, 92, 92], ...chip('good', good ? 'full' : 'zero', -21), ...chip('bad', bad ? 'full' : 'zero', 22)];

export function showHelp(s: Stage, done: () => void): void {
  const p = new Panel(s, 1120, s.say('help'), 696);
  const rows = [400, 226, 52, -122, -296], x = -252;
  rows.forEach((y, i) => p.text(78, y, s.say('help' + (i + 1)), s.lang === 'en' ? 24 : 25));
  for (const [row, good, bad] of [[0, 2, 1], [4, 1, 1]]) {
    p.art(numbers(good, bad), x, rows[row], 1.15);
    p.sign(x - 24, rows[row], String(good), 34, CREAM);
    p.sign(x + 25, rows[row], String(bad), 34, CREAM);
  }
  p.art(look('leaf0'), x, rows[1]);
  p.art(look('good'), x, rows[2], 1.2);
  p.art(look('bad'), x - 38, rows[3]);
  p.art(look('sign'), x + 36, rows[3]);
  p.keys(1120);
  p.button(0, -462, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); done(); });
}

/** Leaves that sail down over the whole screen, for the title. */
export function falling(s: Stage): void {
  s.fx.emitter(FX.falling, { x: 0, y: H / 2 + 20, rate: 0.9, layer: L.leaf });
  s.fx.emitter(FX.motes, { x: 0, y: 200, rate: 3, layer: L.soil });
}
