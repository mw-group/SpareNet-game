// Toybox Golf, pieces shared by the scenes: the room, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import { CREAM, Group, H, INK, L, RED, Stage, W } from './kit';
import { honey, look, puddle, tape, towel, type Part } from './look';
import type { Hole } from './rules';

/** What this game remembers by itself: the stars by hole. The holes, how far they are open and the best scores are the platform's. */
export interface Progress { stars: number[]; seen: boolean }
export const progress = (ctx: Ctx): Progress => {
  const p = ctx.save.get<Partial<Progress>>('progress', {});
  return { stars: (p.stars ?? []).slice(), seen: !!p.seen };
};
export const holeCount = (ctx: Ctx): number => ctx.content.count('holes');
/** The furthest hole that is open, counted from 1. */
export const nextHole = (ctx: Ctx): number => ctx.content.reached('holes') + 1;
export const total = (ctx: Ctx): number => {
  let sum = 0;
  for (let i = 0; i < holeCount(ctx); i++) sum += ctx.content.best('holes', i);
  return sum;
};
/** Hole `n`, counted from 1. */
export const holeOf = (ctx: Ctx, n: number): Promise<Hole> => ctx.content.get<Hole>('holes', n - 1);

let opening = false;
/** Fetches hole `n` and begins it. */
export async function openHole(ctx: Ctx, n: number): Promise<void> {
  if (opening) return;
  opening = true;
  try {
    const board = await holeOf(ctx, n);
    ctx.platform.event('level_start', { level: n });
    ctx.goto('play', { hole: n, board: board });
  } finally { opening = false; }
}

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('toys', { volume: 0.45 });
}

/** The playroom carpet under every course and list. */
export function room(s: Stage): void {
  s.pic('bg-room', 0, 0, L.back);
}

/** Dust floating in the sunlight, for the title. */
export function dust(s: Stage): void {
  s.fx.emitter(FX.motes, { x: 0, y: 200, rate: 3, layer: L.floor });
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
      s.skin('banner', 0, top - 4, width - 60, 110, L.panel), s.sign(0, top + 2, title, title.length > 20 ? 32 : 42, CREAM, L.panel + 1),
    ];
  }

  text(x: number, y: number, text: string, size: number, color = INK): Actor {
    const a = this.s.text(x, y, text, size, color, L.panel + 1);
    this.parts.push(a);
    return a;
  }

  sign(x: number, y: number, text: string, size: number, color = INK, layer = L.panel + 1): void {
    this.parts.push(this.s.sign(x, y, text, size, color, layer));
  }

  add(a: Actor): void { this.parts.push(a); }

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
  const p = new Panel(s, 1040, s.say('help'), 696);
  const size = s.lang === 'en' ? 25 : 26;
  // A pull, drawn: the ball, the band and the way it will go.
  p.art(look('ball-dry'), 0, 376, 1.3);
  for (let i = 1; i < 5; i++) p.art([['c', 0, 0, 5, '#8fa3c4']], 24 + i * 26, 376 + i * 10);
  p.art([['r', 0, 0, 90, 9, '#ef4f4f', 4, 21]], -62, 352);
  p.text(0, 286, s.say('help1'), size);
  const rows: [Part[], string, string][] = [[puddle(150, 90), 'ball-wet', 'help2'], [honey(150, 90), 'ball-honey', 'help3'], [tape(150, 80), 'ball-magnet', 'help4'], [towel(130, 80), 'ball-dry', 'help5']];
  rows.forEach(([zone, ball, text], i) => {
    const y = 156 - i * 122;
    p.art(zone, -250, y, 0.86);
    p.art(look(ball), -250, y, 1.35);
    p.text(76, y, s.say(text), s.lang === 'en' ? 24 : 25);
  });
  p.keys(1040);
  p.button(0, -414, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); done(); });
}
