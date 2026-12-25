// Paper Duel, pieces shared by the scenes: the desk, cards, panels, the road, the saved run.

import type { Actor, Ctx } from '../../../engine/api/core';
import { BLUE, BROWN, clamp, CREAM, Group, H, INK, RUST, L, PLUM, RED, Stage, W } from './kit';
import * as FX from './effects';
import { look } from './look';
import { cardOf, costOf, lay, LEVEL, open, strengthOf, valueOf, type Card, type LevelDef, type Run, type TableDef } from './rules';
import { hear } from './sounds';
import { cardName } from './words';

export interface Progress { seen: boolean }
export const progress = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { seen: false });
/** How many levels are open, and the best score of all. The platform keeps both. */
export const levelCount = (ctx: Ctx): number => ctx.content.count('levels');
export const opened = (ctx: Ctx): number => ctx.content.reached('levels') + 1;
export const bestOf = (ctx: Ctx): number => Math.max(...Array.from({ length: levelCount(ctx) }, (_, i) => ctx.content.best('levels', i)));

/** Puts the cards on the desk; a match of two needs nothing else. */
export const layCards = async (ctx: Ctx): Promise<void> => lay(await ctx.content.get<TableDef>('table'));
/** The cards and a level; everything of a run needs both. */
export const openLevel = async (ctx: Ctx, level: number): Promise<void> => { const [def] = await Promise.all([ctx.content.get<LevelDef>('levels', level - 1), layCards(ctx)]); open(def); };

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('desk', { volume: 0.42 });
}

/** The desk under everything. `wall` adds the night view and the books behind it, where the enemies stand. */
export function deskTop(s: Stage, wall = false): void {
  s.pic('bg-desk', 0, 0, L.back);
  if (wall) s.pic('bg-shelf', 0, 556, L.back);
  s.fx.emitter(FX.motes, { x: 0, y: 260, rate: 2, layer: L.desk });
}

/** Words that move with a group. */
export function stick(s: Stage, g: Group, x: number, y: number, text: string, size: number, color: string, layer: number): Actor {
  const a = s.sign(0, 0, text, size, color, layer);
  g.parts.push({ a: a, x: x, y: y, angle: 0 });
  return a;
}

/** Add a drawing to a group, moved and enlarged. */
export function draw(s: Stage, g: Group, name: string, dx: number, dy: number, k: number, layer: number): void {
  const art = new Group(s.ctx, look(name), g.x, g.y, layer);
  for (const p of art.parts) g.parts.push({ a: p.a, x: p.x * k + dx, y: p.y * k + dy, angle: p.angle, k: k });
}

/** A folded animal that stands by itself: it breathes, and hops when it is touched or glad. */
export function alive(s: Stage, name: string, x: number, y: number, scale: number, layer: number, nth = 0): { hop: () => void } {
  const g = new Group(s.ctx, look(name), x, y, layer);
  let up = 1;
  const hop = (): void => { if (up >= 1) up = 0; };
  g.parts[0].a.onTap(() => { if (up >= 1) { hop(); hear(s.ctx, 'fold', { volume: 0.5 }); s.fx.burst(FX.scraps(['#fffaf0', '#f1e6cf'], 4), x, y - 40 * scale); } });
  s.each((dt) => {
    up = Math.min(1, up + dt / 0.6);
    const t = s.ctx.time.now * 1.2 + nth * 1.3, high = Math.sin(up * Math.PI);
    g.scale = scale;
    g.squash = 1 + 0.022 * Math.sin(t) + 0.07 * high;
    g.angle = 1.6 * Math.sin(t * 0.5) - 5 * Math.sin(up * Math.PI * 2);
    // The feet stay where they are while the paper stretches.
    g.at(x, y + 50 * scale * (g.squash - 1) + 26 * scale * high);
  });
  return { hop: hop };
}

/** The drawing on a card or a desk animal is always its third part. Moves it without the paper under it. */
export function moveArt(g: Group, y: number, k: number, angle = 0): void {
  const p = g.parts[2];
  p.y = y;
  p.k = k;
  p.angle = Math.abs(angle) < 0.1 ? 0 : angle;
}
export const ART_Y = 30;
export const ART_K = 1.06;
/** The drawing of a card looks up when the card is chosen: `up` runs from 0 to 1. */
export const lookUp = (g: Group, up: number): void => { const h = Math.sin(clamp(up, 0, 1) * Math.PI); moveArt(g, ART_Y + 12 * h, ART_K * (1 + 0.12 * h)); };

export const CARD_W = 150;
export const CARD_H = 224;
export const guards = (c: Card): boolean => c.id === 'frog' || c.id === 'turtle' || c.id === 'penguin';

/** A card seen from the front. */
export function makeCard(s: Stage, c: Card, x: number, y: number, layer: number, tags: string[] = []): Group {
  const def = cardOf(c.id);
  const face = c.id === 'soggy' ? 'card-grey' : def.animal ? 'card-green' : def.rare === 2 ? 'card-plum' : 'card-blue';
  const g = new Group(s.ctx, [['r', 3, -6, CARD_W - 4, CARD_H - 4, '#00000048', 16], ['i', face]], x, y, layer, tags);
  draw(s, g, c.id, 0, ART_Y, ART_K, layer);
  g.add(new Group(s.ctx, [['i', 'coin', -54, 90]], x, y, layer));
  stick(s, g, -54, 90, String(costOf(c)), 27, INK, layer);
  const name = cardName(c, s.lang);
  stick(s, g, 0, -41, name, Math.min(22, 236 / Math.max(8, name.length * (s.lang === 'en' ? 1.12 : 1.9))), c.up ? RUST : INK, layer);
  const v = valueOf(c);
  if (def.animal) {
    g.add(new Group(s.ctx, [['i', 'tag-green', -34, -78, 66, 36], ['i', guards(c) ? 'tag-blue' : 'tag-red', 34, -78, 66, 36], ['i', 'heart', -53, -78, 26, 26], ['i', guards(c) ? 'shield' : 'dart', 16, -78, guards(c) ? 24 : 30, guards(c) ? 26 : 17]], x, y, layer));
    stick(s, g, -23, -77, String(strengthOf(c)), 25, CREAM, layer);
    stick(s, g, 47, -77, v + (c.id === 'rabbit' ? '×2' : ''), c.id === 'rabbit' ? 20 : 25, CREAM, layer);
  } else if (c.id !== 'soggy' && c.id !== 'parade' && c.id !== 'weight') {
    const plain = c.id === 'plane' || c.id === 'hat' || c.id === 'glue';
    g.add(new Group(s.ctx, [['i', def.rare === 2 ? 'tag-red' : 'tag-blue', 0, -78, 76, 38]], x, y, layer));
    const mark = c.id === 'plane' ? 'dart' : c.id === 'hat' ? 'shield' : '';
    if (mark) g.add(new Group(s.ctx, [['i', mark, -17, -78, mark === 'dart' ? 30 : 24, mark === 'dart' ? 17 : 26]], x, y, layer));
    stick(s, g, mark ? 15 : 0, -77, c.id === 'confetti' ? v + '×4' : c.id === 'unfold' ? '×' + v : (plain ? '' : '+') + v, 24, CREAM, layer);
  }
  g.refresh();
  return g;
}

/** A panel over a darkened scene. */
export class Panel {
  parts: Actor[] = [];
  private shade: Actor;
  private s: Stage;
  private open = true;

  constructor(s: Stage, height: number, title: string, width = 600) {
    this.s = s;
    s.depth++;
    this.shade = s.box(0, 0, W + 40, H + 40, '#1d1a24', L.shade);
    this.shade.alpha = 0;
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.66 * k; });
    // The shade also keeps taps away from the buttons under it.
    this.shade.onTap(() => undefined);
    const top = height / 2;
    this.parts = [
      s.skin('panel', 0, 0, width, height, L.panel),
      s.skin('banner', 0, top - 4, width - 60, 108, L.panel), s.sign(0, top + 2, title, s.lang === 'en' ? 40 : 44, CREAM, L.panel + 1),
    ];
  }

  text(y: number, text: string, size: number, color = INK): void {
    this.parts.push(this.s.text(0, y, text, size, color, L.panel + 1));
  }

  button(x: number, y: number, w: number, h: number, label: string, color: string, tag: string, fn: () => void): void {
    this.parts.push(...this.s.button(x, y, w, h, label, color, L.panel + 1, tag, fn));
  }

  close(): void {
    if (!this.open) return;
    this.open = false;
    this.s.depth--;
    for (const a of this.parts) if (a.alive) a.kill();
    void this.s.run(0.15, (k) => { this.shade.alpha = 0.66 * (1 - k); }).then(() => this.shade.kill());
  }
}

export function showHelp(s: Stage, done: () => void): void { helpPanel(s, [['crease', 'help1'], ['crane', 'help2'], ['heart', 'help3'], ['frog', 'help4'], ['shield', 'help5']], done); }
/** The same for two people. */
export function showDuelHelp(s: Stage, done: () => void): void { helpPanel(s, [['crease', 'duo1'], ['crane', 'duo2'], ['frog', 'help4'], ['plane', 'duo3'], ['soggy', 'duo4']], done); }

function helpPanel(s: Stage, rows: [string, string][], done: () => void): void {
  // With a keyboard there is one line more: what the keys do.
  const keys = s.ctx.input.device === 'keys', up = keys ? 52 : 0;
  const p = new Panel(s, 980 + 2 * up, s.say('help'), 680);
  if (keys) p.text(-292, s.say('helpKeys'), 24);
  const icons = rows.map(([icon, text], i) => {
    const y = 340 + up - i * 140;
    p.parts.push(s.text(62, y, s.say(text), s.lang === 'en' ? 25 : 28, INK, L.panel + 1));
    const g = new Group(s.ctx, look(icon), -236, y, L.panel + 1);
    g.scale = 1.06;
    g.refresh();
    return g;
  });
  p.button(0, -398 - up, 320, 92, s.say('ok'), RED, 'ok', () => { p.close(); for (const g of icons) g.kill(); done(); });
}

/** Save the run and go to wherever it stands. */
export async function follow(ctx: Ctx, run: Run): Promise<void> {
  await openLevel(ctx, run.level);
  if (run.at >= LEVEL.road.length) { ctx.goto('over', { run: run, won: true }); return; }
  ctx.save.set('run', run);
  ctx.goto(run.offer ? 'offer' : LEVEL.road[run.at].stop, run);
}

export const battlesDone = (at: number): number => LEVEL.road.slice(0, at).filter((r) => r.stop === 'fight').length;

/** The road along the top: one paper mark for every stop. */
export function road(s: Stage, run: Run, y = 640): void {
  s.box(0, y, W, 76, '#1a1210', L.hud - 1).alpha = 0.55;
  const wide = (LEVEL.road.length - 1) * 52;
  s.box(-32, y, wide, 3, '#c99a4a', L.hud - 1, 1);
  LEVEL.road.forEach((r, i) => {
    const x = -32 - wide / 2 + i * 52;
    const now = i === run.at;
    const mark = s.pic(now ? 'aim-hit' : r.tier === 4 ? 'aim-cut' : r.stop === 'fight' ? 'fold' : 'coin', x, y, L.hud, now ? 0.68 : r.tier === 4 ? 0.66 : r.stop === 'fight' ? 0.72 : 0.56);
    if (i < run.at) mark.alpha = 0.4;
  });
}
