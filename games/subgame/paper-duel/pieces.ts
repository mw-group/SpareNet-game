// Paper Duel, pieces shared by the scenes: the desk, cards, panels, the road, the saved run.

import type { Actor, Ctx } from '../../../engine/api/core';
import { BLUE, CREAM, GOLD, GREEN, Group, H, INK, L, RED, Stage, W, WOOD } from './kit';
import { look } from './look';
import { cardOf, costOf, ROAD, strengthOf, valueOf, type Card, type Run } from './rules';
import { cardName } from './words';

export const PLUM = '#6a5a94';
export const STRIP = '#fff4dc';
export const BROWN = '#8a5c36';
export const DARK_WOOD = '#5c3d22';

export interface Progress { open: number; best: number; seen: boolean }
export const progress = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { open: 1, best: 0, seen: false });

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('desk', { volume: 0.35 });
}

export function deskTop(s: Stage, wall = false): void {
  s.box(0, 0, W + 40, H + 40, WOOD, L.back);
  for (let i = 0; i < 9; i++) s.box(0, -620 + i * 150, W + 40, 4, '#a97547', L.back);
  for (let i = 0; i < 14; i++) s.box(s.ctx.random.range(-330, 330), -600 + i * 92, s.ctx.random.range(80, 240), 3, '#c79568', L.back, 1);
  if (!wall) return;
  s.box(0, 540, W + 40, 420, '#e9dcc3', L.back);
  s.box(0, 330, W + 40, 12, BROWN, L.back);
  s.box(0, 316, W + 40, 18, '#00000018', L.back);
}

/** Words that move with a group. */
export function stick(s: Stage, g: Group, x: number, y: number, text: string, size: number, color: string, layer: number): Actor {
  const a = s.text(0, 0, text, size, color, layer);
  g.parts.push({ a: a, x: x, y: y, angle: 0 });
  return a;
}

/** Add a drawing to a group, moved and enlarged. */
export function draw(s: Stage, g: Group, name: string, dx: number, dy: number, k: number, layer: number): void {
  const art = new Group(s.ctx, look(name), g.x, g.y, layer);
  for (const p of art.parts) g.parts.push({ a: p.a, x: p.x * k + dx, y: p.y * k + dy, angle: p.angle, k: k });
}

export const CARD_W = 150;
export const CARD_H = 224;
export const guards = (c: Card): boolean => c.id === 'frog' || c.id === 'turtle' || c.id === 'penguin';

/** A card seen from the front. */
export function makeCard(s: Stage, c: Card, x: number, y: number, layer: number, tags: string[] = []): Group {
  const def = cardOf(c.id);
  const band = c.id === 'soggy' ? '#8b98a3' : def.animal ? GREEN : def.rare === 2 ? PLUM : BLUE;
  const g = new Group(s.ctx, [
    ['r', 3, -5, CARD_W, CARD_H, '#00000040', 14], ['r', 0, 0, CARD_W, CARD_H, band, 14], ['r', 0, 0, CARD_W - 10, CARD_H - 10, CREAM, 10],
    ['r', 0, 34, CARD_W - 26, 112, def.rare === 2 ? '#e6daf3' : '#efe6d2', 8],
  ], x, y, layer, tags);
  draw(s, g, c.id, 0, 32, 1, layer);
  g.add(new Group(s.ctx, [['c', -56, 92, 23, INK], ['c', -56, 92, 19, GOLD]], x, y, layer));
  stick(s, g, -56, 92, String(costOf(c)), 28, INK, layer);
  const name = cardName(c, s.lang);
  stick(s, g, 0, -43, name, Math.min(22, 250 / Math.max(8, name.length * (s.lang === 'en' ? 1 : 1.9))), c.up ? '#b5532a' : INK, layer);
  const v = valueOf(c);
  if (def.animal) {
    g.add(new Group(s.ctx, [['r', -33, -82, 52, 36, GREEN, 10], ['r', 33, -82, 52, 36, guards(c) ? BLUE : RED, 10]], x, y, layer));
    stick(s, g, -33, -82, String(strengthOf(c)), 25, '#ffffff', layer);
    stick(s, g, 33, -82, v + (c.id === 'rabbit' ? '×2' : ''), 25, '#ffffff', layer);
  } else if (c.id !== 'soggy' && c.id !== 'parade' && c.id !== 'weight') {
    const plain = c.id === 'plane' || c.id === 'hat' || c.id === 'glue';
    g.add(new Group(s.ctx, [['r', 0, -82, 70, 36, band, 10]], x, y, layer));
    stick(s, g, 0, -82, c.id === 'confetti' ? v + '×4' : c.id === 'unfold' ? '×' + v : (plain ? '' : '+') + v, 25, '#ffffff', layer);
  }
  g.refresh();
  return g;
}

/** A panel over a darkened scene. */
export class Panel {
  parts: Actor[] = [];
  private shade: Actor;
  private s: Stage;

  constructor(s: Stage, height: number, title: string, color: string, width = 600) {
    this.s = s;
    this.shade = s.box(0, 0, W + 40, H + 40, '#1d1a24', L.shade);
    this.shade.alpha = 0;
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.66 * k; });
    // The shade also keeps taps away from the buttons under it.
    this.shade.onTap(() => undefined);
    const top = height / 2;
    this.parts = [
      s.box(0, -9, width, height, '#00000055', L.panel, 26), s.box(0, 0, width, height, CREAM, L.panel, 26),
      s.box(0, top, width - 130, 88, color, L.panel, 22), s.text(0, top, title, s.lang === 'en' ? 40 : 42, '#ffffff', L.panel + 1),
    ];
  }

  text(y: number, text: string, size: number, color = INK): void {
    this.parts.push(this.s.text(0, y, text, size, color, L.panel + 1));
  }

  button(x: number, y: number, w: number, h: number, label: string, color: string, tag: string, fn: () => void): void {
    this.parts.push(...this.s.button(x, y, w, h, label, color, L.panel + 1, tag, fn));
  }

  close(): void {
    for (const a of this.parts) if (a.alive) a.kill();
    void this.s.run(0.15, (k) => { this.shade.alpha = 0.66 * (1 - k); }).then(() => this.shade.kill());
  }
}

export function showHelp(s: Stage, done: () => void): void {
  const p = new Panel(s, 800, s.say('help'), BLUE, 660);
  const rows: [string, string][] = [['crease', 'help1'], ['crane', 'help2'], ['heart', 'help3'], ['frog', 'help4']];
  const icons = rows.map(([icon, text], i) => {
    const y = 262 - i * 138;
    p.parts.push(s.dot(-252, y, 52, '#ecdfc5', L.panel), s.text(56, y, s.say(text), s.lang === 'en' ? 23 : 25, INK, L.panel + 1));
    const g = new Group(s.ctx, look(icon), -252, y, L.panel + 1);
    g.scale = 0.84;
    g.refresh();
    return g;
  });
  p.button(0, -312, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); for (const g of icons) g.kill(); done(); });
}

/** Save the run and go to wherever it stands. */
export function follow(ctx: Ctx, run: Run): void {
  if (run.at >= ROAD.length) { ctx.goto('over', { run: run, won: true }); return; }
  ctx.save.set('run', run);
  ctx.goto(run.offer ? 'offer' : ROAD[run.at].stop, run);
}

export const battlesDone = (at: number): number => ROAD.slice(0, at).filter((r) => r.stop === 'fight').length;

/** The road along the top: one mark for every stop. */
export function road(s: Stage, run: Run, y = 640): void {
  s.box(0, y, W, 72, '#d8c6a4', L.hud);
  const wide = (ROAD.length - 1) * 50;
  s.box(-30, y, wide, 4, BROWN, L.hud, 2);
  ROAD.forEach((r, i) => {
    const color = i === run.at ? RED : i < run.at ? BROWN : '#f7efdd';
    const size = r.tier === 4 ? 32 : 23;
    const x = -30 - wide / 2 + i * 50, angle = r.stop === 'fight' ? 45 : 0;
    s.box(x, y, size + 6, size + 6, BROWN, L.hud, 4, angle);
    s.box(x, y, size, size, color, L.hud, 3, angle);
  });
}
