// Toy Train Yard, pieces shared by the scenes: the room, the yard with its rails, panels, help, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import { CREAM, Group, H, INK, L, RED, Stage, W } from './kit';
import { CELL, edge, engine, face, grooves, look, station, type Part } from './look';
import { COLS, ROWS, type Cell, type Level, type Plan, type Side } from './rules';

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
  ctx.audio.music('yard', { volume: 0.45 });
}

/** A felt mat on the floor of the playroom. */
export function mat(s: Stage): void {
  s.pic('bg-yard', 0, 0, L.back);
}

/** Dust in the sunlight, for the title. */
export function dust(s: Stage): void {
  s.fx.emitter(FX.motes, { x: 0, y: 200, rate: 3, layer: L.floor });
}

/** Middle of a cell on the screen. */
export const cellX = (i: number): number => ((i % COLS) - (COLS - 1) / 2) * CELL;
export const cellY = (i: number): number => 492 - Math.floor(i / COLS) * CELL;

/** One piece of rail: its edge, its wood and its grooves lie on their own layers, so crossings look whole. */
export function layRail(s: Stage, from: number, to: number, x: number, y: number): void {
  new Group(s.ctx, edge(from, to), x, y, L.edge);
  new Group(s.ctx, face(from, to), x, y, L.wood);
  new Group(s.ctx, grooves(from, to), x, y, L.groove);
}

export function layRails(s: Stage, p: Plan): void {
  p.cells.forEach((c, i) => {
    if (!c) return;
    for (const from of Object.keys(c.ways).map(Number) as Side[]) for (const to of c.ways[from] as Side[]) {
      layRail(s, from, to, cellX(i), cellY(i));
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
  const p = new Panel(s, 1120, s.say('help'), 696);
  const size = s.lang === 'en' ? 23 : 24;
  const rows = [400, 226, 52, -122, -296];
  rows.forEach((y, i) => p.text(96, y, s.say('help' + (i + 1)), size));
  const x = -238;
  p.art(engine(0), x - 40, rows[0], 1.2);
  p.art(station(0), x + 44, rows[0], 0.8);
  // A switch: two ways, the golden one is set.
  p.art([['i', 'turntable'], ...edge(0, 2), ...edge(0, 1), ...face(0, 2), ...grooves(0, 2), ...face(0, 1, 'gold'), ...grooves(0, 1, '#a8720ccc')], x, rows[1], 0.95);
  p.art([...edge(3, 1), ...face(3, 1), ...grooves(3, 1), ['i', 'gate', 42, 0, 64, 14, 90], ['i', 'signal-red', 14, 44]], x, rows[2] - 8);
  p.art(engine(1), x + 54, rows[3], 1.05);
  p.art(look('car1'), x, rows[3], 1.05);
  p.art(look('car1'), x - 51, rows[3], 1.05);
  p.art(look('clock'), x, rows[4]);
  p.keys(1120);
  p.button(0, -462, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); done(); });
}
