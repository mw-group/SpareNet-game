// Two people at one phone or tablet: each has the outer corner of the own half as a stick and two round buttons beside it.
// The engine draws its controls only for one person, so these are the game's own. Shown only while fingers are used.

import type { Actor, Ctx } from '../../../engine/api/core';
import { COLORS, TEAM } from './look';
import { LIGHT, write, type Lang } from './ui';
import { BUTTONS } from './words';

const REACH = 52, Y = -194;
interface Side { k: number; id: number; x: number; y: number; hit: boolean; soft: boolean; hold: boolean; knob: Actor; all: Actor[] }

export class Thumbs {
  private sides: Side[] = []; private shown = true;
  constructor(private ctx: Ctx, lang: Lang, teams: number[]) {
    this.sides = teams.map((team, n) => {
      const k = n ? 1 : -1, all: Actor[] = [];
      const disc = (x: number, r: number, color: string, alpha: number, layer: number): Actor => { const a = ctx.world.spawn({ x, y: Y, layer, shape: { kind: 'circle', radius: r, color } }); a.alpha = alpha; all.push(a); return a; };
      disc(k * 386, 66, COLORS.cream, 0.5, 90); disc(k * 386, 62, '#14244a', 0.55, 91);
      const knob = disc(k * 386, 28, TEAM[team], 0.9, 92);
      for (const [name, x, r, color] of [['hit', this.hitX(k), 45, TEAM[team]], ['soft', this.softX(k), 37, '#1f5f8c']] as const) { disc(x, r + 4, COLORS.cream, 0.85, 90); disc(x, r, color, 0.85, 91); all.push(write(ctx, x, Y, BUTTONS[name][lang], name === 'hit' ? 23 : 15, { ...LIGHT, layer: 93, width: r * 2 })); }
      return { k, id: -1, x: 0, y: 0, hit: false, soft: false, hold: false, knob, all };
    });
    this.show(ctx.input.device === 'touch');
  }
  private hitX(k: number): number { return k * 74; }
  private softX(k: number): number { return k * 174; }
  private show(on: boolean): void { if (on === this.shown) return; this.shown = on; for (const s of this.sides) for (const a of s.all) a.visible = on; }
  update(): void {
    this.show(this.ctx.input.device === 'touch');
    for (const s of this.sides) {
      s.hit = s.soft = s.hold = false; let held = false;
      for (const f of this.ctx.input.pointers) {
        if (f.x * s.k < 0 && f.id !== s.id) continue;
        const out = f.x * s.k;
        if (f.pressed && s.id < 0 && out > 262 && f.y < 60) s.id = f.id;
        if (f.id === s.id) {
          if (!f.down) continue;
          held = true; const dx = f.x - s.k * 386, dy = f.y - Y, far = Math.max(1, Math.hypot(dx, dy) / REACH); s.x = dx / REACH / far; s.y = dy / REACH / far; continue;
        }
        if (f.y > -40) continue;
        const hit = Math.abs(f.x - this.hitX(s.k)) <= Math.abs(f.x - this.softX(s.k));
        if (out <= 262 && f.down) { if (f.pressed) { if (hit) s.hit = true; else s.soft = true; } s.hold = true; }
      }
      if (!held) { s.id = -1; s.x = s.y = 0; }
      s.knob.x = s.k * 386 + s.x * REACH * 0.7; s.knob.y = Y + s.y * REACH * 0.7;
    }
  }
  read(n: number): { x: number; y: number; hit: boolean; soft: boolean; hold: boolean } { return this.sides[n]; }
}
