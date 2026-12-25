// The sheet on which a dance is drawn, thirty times a second, from nothing but the skirt and the time.
import type { Ctx } from '../../../engine/api/core';
import { type Pixels, pixels } from '../../../engine/api/pixels';
import { blank } from './art';
import { type Cam, ghost, legs, LOOKS, partner, shadow, skirt, torso, wanted } from './figure';
import { frame, type Frame } from './motion';
import { LENGTHS, type Move, parts, points, type Skirt, value } from './rules';

export interface Scene { moves: Move[]; skirt: Skirt; dye: number | null; who: string; t: number; ghost?: Skirt | null; marks?: boolean; wish?: boolean; turn?: number; above?: number; mood?: number; duo?: boolean }
export class Sheet {
  private px: Pixels; private pen: ReturnType<typeof blank>; private w: number; private h: number; private k: number; private due = 0; private was = ''; private scale: number; private foot: number; last: Frame | null = null;
  /** x, y, w, h: place on the screen. k: units of the screen for one metre. foot: how far above the lower edge she stands. */
  constructor(ctx: Ctx, x: number, y: number, w: number, h: number, k: number, foot: number, layer = 10, fine = 1.1) { this.scale = fine; this.foot = foot; this.w = Math.round(w * fine); this.h = Math.round(h * fine); this.k = k * fine; this.pen = blank(this.w, this.h); this.px = pixels(ctx, { x, y, width: w, height: h, cols: this.w, rows: this.h, layer, smooth: true }); }
  get actor(): Pixels['actor'] { return this.px.actor; }
  /** Draws if something has changed and the last drawing is old enough. */
  show(s: Scene, dt: number): Frame {
    const f = frame(s.moves, s.skirt, s.t, s.wish); this.last = f; this.due -= dt; const key = JSON.stringify([s.moves[f.move], s.skirt, s.dye, Math.round(s.t * 60), s.ghost, s.marks, s.wish, s.turn, s.above, s.mood, s.moves.length]); if (this.due > 0 || key === this.was) return f; this.was = key; this.due = 0.03;
    const c = this.pen, m = s.moves[f.move], tilt = Math.max(0.06, Math.min(0.75, f.tilt + (s.above ?? 0))), cam: Cam = { x: this.w / 2, y: this.h - this.foot * this.scale, k: this.k * f.zoom, tilt }; f.yaw += s.turn ?? 0; c.clearRect(0, 0, this.w, this.h);
    const L = LENGTHS[s.skirt.length] / 100, v = value(s.skirt, m), good = points(v, m) === 10 && !s.wish, look = LOOKS[s.who] ?? LOOKS.wei; shadow(c, cam, f, f.lie > 0.5 ? f.wide * 0.6 : Math.min(1, L * Math.sin(f.open)));
    if (s.marks !== false) wanted(c, cam, m, f, L, good && f.after, 0.55 + 0.45 * f.peak); if (f.lift > 0) partner(c, cam, f, LOOKS.an);
    if (s.duo) { const g = { ...f, yaw: f.yaw + Math.PI }, side = { ...cam, x: cam.x + cam.k * 0.55, y: cam.y - cam.k * 0.1, k: cam.k * 0.92 }; legs(c, side, g.body, g, LOOKS.qing); skirt(c, side, s.skirt, g, s.dye); torso(c, side, g.body, g, LOOKS.qing, 1); cam.x -= cam.k * 0.55; }
    if (s.ghost) ghost(c, cam, s.ghost, frame(s.moves, s.ghost, s.t)); legs(c, cam, f.body, f, look); if (s.wish) ghost(c, cam, s.skirt, f); else skirt(c, cam, s.skirt, f, s.dye); if (s.marks !== false && m.k === 'kneel' && !s.wish) wanted(c, cam, m, f, L, good && f.after, 0.9, true); torso(c, cam, f.body, f, look, s.mood ?? (good && f.after ? 1 : 0));
    this.px.data.set(c.getImageData(0, 0, this.w, this.h).data); this.px.paint(); return f;
  }
}
/** How loud this cloth is: tulle says nothing, silk whispers, velvet breathes. */
export const rustle = (s: Skirt): [string, number, number] => (s.cloth === 0 ? ['silk', 0.12, 1.5] : s.cloth < 2 ? ['silk', 0.4, 1.15] : s.cloth < 4 ? ['silk', 0.45, 0.85] : ['velvet', 0.5, s.cloth === 4 ? 1.1 : 0.85]);
export const weighty = (s: Skirt): boolean => parts(s).chain > 0;
