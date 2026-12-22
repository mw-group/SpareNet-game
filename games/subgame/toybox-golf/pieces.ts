// Toybox Golf, pieces shared by the scenes: the room, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import { HOLES } from './holes';
import { BLUE, CREAM, Group, H, INK, L, RED, Stage, W } from './kit';
import { honey, look, puddle, tape, towel, type Part } from './look';

/** `best` holds points, `stars` stars, both by hole. */
export interface Progress { open: number; best: number[]; stars: number[]; seen: boolean }
export const progress = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { open: 1, best: [], stars: [], seen: false });
export const total = (p: Progress): number => p.best.reduce((sum, v) => sum + (v || 0), 0);
export const nextHole = (p: Progress): number => Math.min(p.open, HOLES.length);

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('toys', { volume: 0.3 });
}

/** The playroom floor: soft tiles like a play mat. */
export function room(s: Stage): void {
  s.box(0, 0, W + 40, H + 40, '#bfe3f5', L.back);
  for (let i = 0; i < 5; i++) for (let k = 0; k < 9; k++) if ((i + k) % 2) s.box(-320 + i * 160, -640 + k * 160, 160, 160, '#aed9ef', L.back);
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
  const p = new Panel(s, 960, s.say('help'), BLUE, 680);
  const size = s.lang === 'en' ? 25 : 26;
  // A pull, drawn: the ball, the band and the way it will go.
  p.art(look('ball-dry'), 0, 372, 1.3);
  for (let i = 1; i < 5; i++) p.art([['c', 0, 0, 5, '#8fa3c4']], 24 + i * 26, 372 + i * 10);
  p.art([['r', 0, 0, 90, 9, '#ef4f4f', 4, 21]], -62, 348);
  p.text(0, 286, s.say('help1'), size);
  const rows: [Part[], string, string][] = [[puddle(150, 90), 'ball-wet', 'help2'], [honey(150, 90), 'ball-honey', 'help3'], [tape(150, 80), 'ball-magnet', 'help4'], [towel(130, 80), 'ball-dry', 'help5']];
  rows.forEach(([zone, ball, text], i) => {
    const y = 160 - i * 118;
    p.art(zone, -250, y, 0.86);
    p.art(look(ball), -250, y, 1.35);
    p.text(76, y, s.say(text), s.lang === 'en' ? 24 : 25);
  });
  p.button(0, -378, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); done(); });
}
