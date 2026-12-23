// Hedgehog Basket, the keyboard on buttons: the arrows move a yellow frame, Enter or Space presses what is in it,
// Esc or P goes on, goes back or opens the menu.

import type { ActionDef, Actor, Ctx } from '../../../engine/api/core';

/** These lie beside the actions of the game itself and are only read here. */
export const NAV: Record<string, ActionDef> = {
  'nav-left': { kind: 'button', label: '<', keys: ['ArrowLeft', 'KeyA'] },
  'nav-right': { kind: 'button', label: '>', keys: ['ArrowRight', 'KeyD'] },
  'nav-up': { kind: 'button', label: '^', keys: ['ArrowUp', 'KeyW'] },
  'nav-down': { kind: 'button', label: 'v', keys: ['ArrowDown', 'KeyS'] },
  'nav-ok': { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter', 'Space'] },
  pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
};

interface Spot { face: Actor; tag: string; x: number; y: number; layer: number; w: number; h: number; go: () => void }

export class Keys {
  /** A scene of buttons alone: the arrows are for them. In play only an open sheet takes the arrows. */
  free = false;
  /** The button the frame starts on; without it the first one. */
  first = '';
  private ctx: Ctx;
  private sheet: number;
  private spots: Spot[] = [];
  private at: Spot | null = null;
  /** Where the frame was before a sheet came up. */
  private under: Spot | null = null;
  private still = 0;
  private frame: Actor | null = null;
  private framed: Spot | null = null;

  /** Buttons from layer `sheet` on belong to a sheet that covers the rest. */
  constructor(ctx: Ctx, sheet: number) { this.ctx = ctx; this.sheet = sheet; }

  add(face: Actor, tag: string, w: number, h: number, go: () => void): void { this.spots.push({ face: face, tag: tag, x: face.x, y: face.y, layer: face.layer, w: w, h: h, go: go }); }

  update(dt: number): void {
    const input = this.ctx.input, had = this.spots.length;
    this.spots = this.spots.filter((s) => s.face.alive);
    const over = this.spots.filter((s) => s.layer >= this.sheet), all = over.length ? over : this.free ? this.spots : [];
    this.still = had === this.spots.length ? this.still + dt : 0;
    if (!this.at || !all.includes(this.at)) {
      const old = this.at, near = old ? all.find((s) => s.tag === old.tag && Math.hypot(s.face.x - old.x, s.face.y - old.y) < 40) : undefined;
      if (old && old.layer < this.sheet) this.under = old;
      this.at = near ?? (this.under && all.includes(this.under) ? this.under : (over.length ? null : all.find((s) => s.tag === this.first)) ?? all[0] ?? null);
      this.still = 0;
    }
    if (input.pressed('pause')) {
      const names = over.length ? ['resume', 'ok', 'back', 'close'] : ['pause', 'back', 'title'];
      for (const n of names) { const s = (over.length ? over : this.spots).find((q) => q.tag === n); if (s) { s.go(); return; } }
    }
    const x = (input.pressed('nav-right') ? 1 : 0) - (input.pressed('nav-left') ? 1 : 0), y = (input.pressed('nav-up') ? 1 : 0) - (input.pressed('nav-down') ? 1 : 0);
    if (this.at && (x || y)) this.at = this.next(all, this.at, x, x ? 0 : y);
    this.draw();
    // Whoever is still hammering a key must not press a sheet away that has only just come up.
    if (this.at && this.still > 0.35 && input.pressed('nav-ok')) this.at.go();
  }

  /** The nearest button that way; what lies aside counts double. */
  private next(all: Spot[], from: Spot, x: number, y: number): Spot {
    let best = from, least = Infinity;
    for (const s of all) {
      const dx = s.face.x - from.face.x, dy = s.face.y - from.face.y, on = dx * x + dy * y, off = Math.abs(dx * y) + Math.abs(dy * x);
      if (on > 12 && on + 2 * off < least) { least = on + 2 * off; best = s; }
    }
    return best;
  }

  private draw(): void {
    const s = this.ctx.input.device === 'touch' ? null : this.at;
    if (s && this.frame && this.framed === s) { this.frame.x = s.face.x; this.frame.y = s.face.y; return; }
    if (this.frame?.alive) this.frame.kill();
    this.frame = null;
    this.framed = s;
    if (s) this.frame = this.ctx.world.spawn({ x: s.face.x, y: s.face.y, layer: s.face.layer - 0.5, shape: { kind: 'rect', width: s.w + 18, height: s.h + 18, color: '#ffd84a', radius: Math.min(30, s.h / 3) } });
  }
}
