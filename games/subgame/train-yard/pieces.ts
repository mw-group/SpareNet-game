// Toy Train Yard, pieces shared by the scenes: the room, the yard with its rails, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import { DAYS } from './days';
import { BLUE, CREAM, GOLD, Group, H, INK, L, RED, Stage, W } from './kit';
import { CELL, look, rail, type Part } from './look';
import { COLS, ROWS, type Cell, type Plan, type Side } from './rules';

/** `best` holds points, `stars` stars, both by level. */
export interface Progress { open: number; best: number[]; stars: number[]; seen: boolean }
export const progress = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { open: 1, best: [], stars: [], seen: false });
export const total = (p: Progress): number => p.best.reduce((sum, v) => sum + (v || 0), 0);
export const nextLevel = (p: Progress): number => Math.min(p.open, DAYS.length);

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('yard', { volume: 0.28 });
}

/** A felt mat on the floor of the playroom. */
export function mat(s: Stage): void {
  s.box(0, 0, W + 40, H + 40, '#cfe8c9', L.back);
  for (let i = 0; i < 8; i++) for (let k = 0; k < 15; k++) s.dot(-336 + i * 96 + (k % 2) * 48, -660 + k * 96, 5, '#bcdcb5', L.back);
}

/** Middle of a cell on the screen. */
export const cellX = (i: number): number => ((i % COLS) - (COLS - 1) / 2) * CELL;
export const cellY = (i: number): number => 492 - Math.floor(i / COLS) * CELL;

export function layRails(s: Stage, p: Plan): void {
  p.cells.forEach((c, i) => {
    if (!c) return;
    for (const from of Object.keys(c.ways).map(Number) as Side[]) for (const to of c.ways[from] as Side[]) {
      new Group(s.ctx, rail(from, to, 0, '#a8753a'), cellX(i), cellY(i), L.edge);
      new Group(s.ctx, rail(from, to, 1, '#e8bb7c'), cellX(i), cellY(i), L.wood);
      new Group(s.ctx, rail(from, to, 2, '#b98547'), cellX(i), cellY(i), L.groove);
    }
  });
  // Trees stand where no rail runs near.
  const free = (x: number, y: number): boolean => x < 0 || y < 0 || x >= COLS || y >= ROWS || !(p.cells[y * COLS + x] as Cell | null);
  for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS; x++) if ((x * 5 + y * 3) % 7 === 0 && free(x, y)) new Group(s.ctx, look('tree'), cellX(y * COLS + x) + ((x * 7 + y) % 3) * 8 - 8, cellY(y * COLS + x) + ((x + y * 5) % 3) * 8 - 8, L.low);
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
  const p = new Panel(s, 1120, s.say('help'), BLUE, 696);
  const size = s.lang === 'en' ? 23 : 24;
  const rows = [400, 226, 52, -122, -296];
  rows.forEach((y, i) => p.text(96, y, s.say('help' + (i + 1)), size));
  const x = -238;
  p.art(look('engine0'), x - 40, rows[0], 1.2);
  p.art(look('station0'), x + 44, rows[0], 0.8);
  // A switch: two ways, the golden one is set.
  p.art([['c', 0, 0, 58, '#ffffff'], ...rail(0, 2, 1, '#e8bb7c'), ...rail(0, 1, 1, '#e8bb7c'), ...rail(0, 2, 2, '#b98547'), ...rail(0, 1, 1, GOLD), ...rail(0, 1, 2, '#c98a10')], x, rows[1], 0.95);
  p.art([...rail(3, 1, 1, '#e8bb7c'), ...rail(3, 1, 2, '#b98547'), ['r', 42, 0, 9, 58, RED, 3], ['c', 22, 42, 20, INK], ['c', 22, 42, 14, '#ff4b55']], x, rows[2] - 8);
  p.art(look('engine1'), x + 54, rows[3], 1.05);
  p.art(look('car1'), x, rows[3], 1.05);
  p.art(look('car1'), x - 51, rows[3], 1.05);
  p.art([['c', 0, 0, 44, INK], ['c', 0, 0, 37, '#ffffff'], ['r', 0, 11, 6, 26, INK, 3], ['r', 9, 0, 22, 6, INK, 3], ['c', 0, 0, 5, RED]], x, rows[4]);
  p.button(0, -462, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); done(); });
}
