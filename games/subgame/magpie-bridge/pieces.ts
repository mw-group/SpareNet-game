// Magpie Bridge, pieces shared by the scenes: the night sky, the two lovers, magpies, panels, the saved progress.

import type { Actor, Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import type { Endless, Level } from './rules';
import { CREAM, Group, H, INK, L, Stage, W } from './kit';
import { look } from './look';
import { hear } from './sounds';

export interface Progress { stars: number[] }
export const progress = (ctx: Ctx): Progress => ctx.save.get<Progress>('progress', { stars: [] });

/** Asks the platform for a stage, or for the endless river when `stage` is 0, and begins it. A stage that is not open yet leads to the list. */
export function start(ctx: Ctx, stage: number): void {
  if (stage - 1 > ctx.content.reached('levels')) { ctx.goto('stages'); return; }
  if (stage) void ctx.content.get<Level>('levels', stage - 1).then((level) => ctx.goto('play', { stage: stage, level: level }));
  else void ctx.content.get<Endless>('endless', 0).then((river) => ctx.goto('play', { stage: 0, endless: river }));
}

let musicOn = false;
export function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('river', { volume: 0.42 });
}

export function sky(s: Stage, picture = 'bg-sky'): void {
  s.pic(picture, 0, 0, L.back);
  s.fx.emitter(FX.sky, { x: 0, y: 260, rate: 1.6, layer: L.back + 1 });
}

/** The weaver or the herder: breathes, takes steps when it moves, leans, and hops for joy or when touched. */
export class Lover {
  private g: Group;
  private x: number;
  private walked = 0;
  private pace = 0;
  private jump = 1;
  private lean = 0;
  /** Where it wants to lean, in degrees: to the other one, or down in sorrow. */
  leanTo = 0;

  constructor(s: Stage, name: 'weaver' | 'herder', x: number, y: number, scale: number, layer: number) {
    this.x = x;
    this.g = new Group(s.ctx, look(name), x, y, layer);
    this.g.scale = scale;
    this.g.parts[0].a.onTap(() => {
      if (this.jump < 1) return;
      this.hop();
      hear(s.ctx, 'star1', { volume: 0.4 });
      s.fx.burst(FX.fond, this.g.x, this.g.y + 40 * scale, { layer: layer + 1 });
    });
  }

  hop(): void { if (this.jump >= 1) this.jump = 0; }

  /** `y` is where it stands, measured to the middle of the picture. */
  at(x: number, y: number, dt: number, time: number): void {
    const moved = Math.abs(x - this.x), g = this.g;
    this.x = x;
    this.walked += moved;
    this.pace += ((dt > 0 ? Math.min(1, moved / dt / 30) : 0) - this.pace) * Math.min(1, dt * 8);
    this.jump = Math.min(1, this.jump + dt / 0.55);
    this.lean += (this.leanTo - this.lean) * Math.min(1, dt * 3);
    const up = Math.sin(this.jump * Math.PI), step = Math.sin((this.walked * Math.PI) / 24);
    g.squash = 1 + 0.018 * Math.sin(time * 1.7) + 0.06 * up;
    g.angle = this.lean + 3 * step * this.pace;
    // The feet stay on the ground while the body stretches.
    g.at(x, y + 55 * g.scale * (g.squash - 1) + 26 * g.scale * up + 7 * g.scale * Math.abs(step) * this.pace);
  }
}

/** A magpie with two pictures, wings up and wings down. */
export class Bird {
  up: Group;
  private down: Group;
  private beat: number;
  angle = 0;

  constructor(s: Stage, x: number, y: number, scale: number, layer: number) {
    this.up = new Group(s.ctx, look('magpie'), x, y, layer);
    this.down = new Group(s.ctx, look('magpie2'), x, y, layer);
    this.up.scale = this.down.scale = scale;
    this.beat = s.ctx.random.range(0, 1);
  }

  /** `time` counts wing beats. */
  at(x: number, y: number, time: number): void {
    const low = (time + this.beat) % 1 > 0.5;
    this.up.angle = this.down.angle = this.angle;
    this.up.at(x, y);
    this.down.at(x, y - 3);
    for (const q of this.up.parts) q.a.visible = !low;
    for (const q of this.down.parts) q.a.visible = low;
  }

  onTap(fn: () => void): void { for (const q of [this.up, this.down]) q.parts[0].a.onTap(fn); }
  fade(alpha: number): void { this.up.fade(alpha); this.down.fade(alpha); }
  kill(): void { this.up.kill(); this.down.kill(); }
}

export class Panel {
  parts: Actor[] = [];
  groups: Group[] = [];
  private shade: Actor;
  private s: Stage;

  constructor(s: Stage, height: number, title: string, width = 600) {
    this.s = s;
    this.shade = s.box(0, 0, W + 40, H + 40, '#070820', L.shade);
    this.shade.alpha = 0;
    void s.run(0.2, (k) => { if (this.shade.alive) this.shade.alpha = 0.7 * k; });
    // The shade also keeps taps away from the buttons under it.
    this.shade.onTap(() => undefined);
    const top = height / 2;
    this.parts = [
      s.skin('panel', 0, 0, width, height, L.panel),
      s.skin('banner', 0, top - 4, width - 60, 110, L.panel), s.sign(0, top + 2, title, title.length > 20 ? 34 : 46, CREAM, L.panel + 1),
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

  icon(name: string, x: number, y: number, scale = 1): Group {
    const g = new Group(this.s.ctx, look(name), x, y, L.panel + 1);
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
    void this.s.run(0.15, (k) => { this.shade.alpha = 0.7 * (1 - k); }).then(() => this.shade.kill());
  }
}
