// Small helpers every scene of the game uses: text, plain boards, the stage behind, buttons for finger and keys.

import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { skin } from '../../../engine/api/skin';
import type { FighterId } from './fighters';
import { Figure } from './figure';
import { COLORS, IMAGES, LACQUER, stageOf, type StageId } from './look';
import { Fight } from './rules';
import { hear } from './sounds';
import type { Words } from './words';

export const W = 960, H = 540;
/** The floor of the stage, and how far the view may move to either side. */
export const FLOOR = -178, SIDE = 118;
/** How close the view comes. */
export const CLOSE = 1.34;
export const STEP = 1 / 60;

export type Lang = keyof Words;
export const langOf = (ctx: Ctx): Lang => (ctx.platform.lang.startsWith('ja') ? 'ja' : ctx.platform.lang.startsWith('zh') ? 'zh' : 'en');

export function write(ctx: Ctx, x: number, y: number, text: string, size: number, more: Partial<TextDef> & { layer?: number } = {}): Actor {
  const { layer = 120, ...def } = more;
  return ctx.world.spawn({ x, y, layer, text: { text, size, color: COLORS.paper, font: 'sign', outline: { color: COLORS.ink, width: Math.max(2, size * 0.11) }, ...def } });
}

export const rect = (ctx: Ctx, x: number, y: number, width: number, height: number, color: string, layer: number, radius = 0): Actor =>
  ctx.world.spawn({ x, y, layer, shape: { kind: 'rect', width, height, color, radius } });

/** The stage behind the fight: a picture, or plain shapes until there is one. */
export function scenery(ctx: Ctx, id: StageId): void {
  const s = stageOf(id);
  if (IMAGES[s.image]) { ctx.world.spawn({ x: 0, y: 0, image: s.image, size: { width: 1240, height: 560 }, layer: -50 }); return; }
  rect(ctx, 0, 60, 1300, 480, s.sky, -50);
  ctx.world.spawn({ x: 180, y: 120, shape: { kind: 'circle', radius: 74, color: s.moon }, layer: -49 });
  for (let i = -4; i <= 4; i++) ctx.world.spawn({ x: i * 160, y: FLOOR - 40, shape: { kind: 'circle', radius: 150 + (i % 2) * 34, color: s.hill }, layer: -48 });
  rect(ctx, 0, -230, 1300, 150, s.floor, -40);
  for (let i = -7; i <= 7; i++) rect(ctx, i * 92, -230, 2, 150, '#00000022', -39);
  rect(ctx, 0, -157, 1300, 6, '#ffffff22', -39);
}

export const PLAYERS = [
  { move: 'move1', light: 'light', kick: 'kick', heavy: 'heavy', special: 'special' },
  { move: 'move2', light: 'light2', kick: 'kick2', heavy: 'heavy2', special: 'special2' },
] as const;

export interface Item { x: number; y: number; w: number; h: number; act(): void }

/** Lets arrows and buttons walk through what can also be tapped. */
export class Focus {
  private at = 0;
  private was = { x: 0, y: 0 };
  private frame: Actor[] = [];
  private used = false;
  /** Whoever is still hammering a key when the choice comes up must not choose at once. */
  private readonly born: number;
  constructor(private ctx: Ctx, private items: Item[]) {
    this.born = ctx.time.now;
    // With keys or a gamepad the corners stand on the first choice from the start.
    this.used = ctx.input.device !== 'touch';
    this.show();
  }
  /** Other things to choose from; the frame stays where it was when there is still something. */
  set(items: Item[]): void { this.items = items; this.at = Math.min(this.at, Math.max(0, items.length - 1)); this.show(); }
  private show(): void {
    this.frame.forEach((a) => a.kill()); this.frame = [];
    const i = this.items[this.at];
    if (!i || !this.used) return;
    // Four small gold corners.
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) {
      this.frame.push(rect(this.ctx, i.x + sx * (i.w / 2 - 5), i.y + sy * (i.h / 2 + 3), 22, 5, COLORS.gold, 140, 2), rect(this.ctx, i.x + sx * (i.w / 2 + 3), i.y + sy * (i.h / 2 - 5), 5, 22, COLORS.gold, 140, 2));
    }
  }
  /** Returns true when a choice was made. */
  update(): boolean {
    const i = this.ctx.input;
    let x = 0, y = 0;
    for (const p of PLAYERS) { const s = i.stick(p.move); if (Math.abs(s.x) > 0.5) x = Math.sign(s.x); if (Math.abs(s.y) > 0.5) y = Math.sign(s.y); }
    const dx = x !== this.was.x ? x : 0, dy = y !== this.was.y ? y : 0;
    this.was = { x, y };
    if (dx || dy) {
      if (!this.used) { this.used = true; this.show(); return false; }
      const from = this.items[this.at];
      let best = -1, cost = 1e9;
      this.items.forEach((q, n) => {
        const a = (q.x - from.x) * dx + (q.y - from.y) * dy, b = Math.abs((q.x - from.x) * dy) + Math.abs((q.y - from.y) * dx);
        if (n !== this.at && a > 8 && a + b * 2 < cost) { cost = a + b * 2; best = n; }
      });
      if (best >= 0) { this.at = best; hear(this.ctx, 'tap', { volume: 0.25, rate: 1.3 }); this.show(); }
    }
    if (PLAYERS.some((p) => i.pressed(p.light) || i.pressed(p.special)) || i.pressed('ok')) {
      if (this.ctx.time.now - this.born < 0.5) return false;
      if (!this.used) { this.used = true; this.show(); return false; }
      this.items[this.at]?.act();
      return true;
    }
    return false;
  }
}

/** A button that both the finger and the keys can press. */
export function choice(ctx: Ctx, items: Item[], x: number, y: number, w: number, h: number, label: string, act: () => void, style?: string): void {
  skin(ctx, LACQUER).button({ x, y, width: w, height: h, label, style, layer: 110, onTap: act });
  items.push({ x, y, w, h, act: () => { hear(ctx, 'tap', { volume: 0.5 }); act(); } });
}

/** A puppet that stands on a card: its portrait, or the jointed figure itself. */
export function stand(ctx: Ctx, id: FighterId, x: number, y: number, tall: number, layer: number): void {
  if (IMAGES[id]) ctx.world.spawn({ x, y: y + tall / 2, image: id, size: { width: tall * 0.8, height: tall }, layer });
  else { const f = new Fight(id, id), g = new Figure(ctx, id, y, layer, tall / 215); f.figs[0].x = x - (id === 'sao' ? 8 : 0); for (let i = 0; i < 30; i++) g.step(f.figs[0], f); g.draw(1); }
}

