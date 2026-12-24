// Puts the picture of a chart (charts.ts, view) on the screen and lets it follow every movement of the handles. Shapes are kept and moved, never made anew.
import type { Actor, Ctx } from '../../../engine/api/core';
import { BRICK, INK, NEWS, RIVER } from './art';
import { type Chart, PH, PW, view, type View } from './charts';
import { pic, text } from './kit';
import type { Lang } from './words';

const COLOUR = [INK, BRICK, RIVER], GREY = [INK, '#4f4c58', '#a39b8b'];
export class Plate {
  private parts = new Map<string, { a: Actor; words: string; used: number; w: number; h: number }>(); private turn = 0; private frame: Actor[] = [];
  private ctx: Ctx; private c: Chart; private x: number; private y: number; private k: number; private layer: number; private lang: Lang; private tone: string[];
  /** x, y: the lower left corner of the plot; k: size, 1 = 700 x 350. */
  constructor(ctx: Ctx, c: Chart, x: number, y: number, k: number, layer: number, lang: Lang, colour = true) { this.ctx = ctx; this.c = c; this.x = x; this.y = y; this.k = k; this.layer = layer; this.lang = lang; this.tone = colour ? COLOUR : GREY; }
  private part(key: string, make: () => Actor, w = 1, h = 1, words = ''): { a: Actor; w: number; h: number } { let p = this.parts.get(key); if (p && p.words !== words) { p.a.kill(); p = undefined; } if (!p) { p = { a: make(), words, used: 0, w, h }; this.parts.set(key, p); } p.used = this.turn; p.a.visible = true; return p; }
  private bar(key: string, color: string, layer: number): Actor { return this.part(key, () => this.ctx.world.spawn({ x: 0, y: 0, layer, shape: { kind: 'rect', width: 100, height: 100, color } })).a; }
  private words(key: string, s: string, size: number, color: string, layer: number, font = 'body'): Actor { return this.part(key, () => text(this.ctx, 0, 0, s, Math.max(this.k < 0.6 ? 13 : 20, size * this.k), layer, { color, font }), 1, 1, s).a; }
  update(u: Record<string, number>): View {
    const v = view(this.c, u), { k, layer: l } = this, w = PW * k, h = PH * k, flat = v.flat, small = k < 0.6; this.turn++;
    const at = (px: number, py: number): [number, number] => (flat ? [this.x + py * w, this.y + (1 - px) * h] : [this.x + px * w, this.y + py * h]);
    if (!this.frame.length && v.axis) { const up = pic(this.ctx, 'spot', 0, 0, 0); up.kill(); const line = (x: number, y: number, W: number, H: number): void => { this.frame.push(this.ctx.world.spawn({ x, y, layer: l + 0.6, shape: { kind: 'rect', width: W, height: H, color: INK } })); }; line(this.x, this.y + h / 2, 5 * k + 1, h + 14 * k); line(this.x + w / 2, this.y, w + 14 * k, 5 * k + 1); }
    for (const t of v.ticks) { if (t.at < -0.005 || t.at > 1.03) continue; const g = this.bar('g' + t.s, '#cbbd9f', l), [x, y] = flat ? [this.x + t.at * w, this.y + h / 2] : [this.x + w / 2, this.y + t.at * h]; g.x = x; g.y = y; g.scaleX = (flat ? 2 : w) / 100; g.scaleY = (flat ? h : 2) / 100; g.alpha = t.a; if (small) continue; const s = this.words('t' + t.s, t.s, Math.max(27, 25 / k), INK, l + 0.7, 'num'); s.x = flat ? x : this.x - Math.max(38 * k + 4, 34); s.y = flat ? this.y - 26 * k : y; s.alpha = Math.min(1, t.a + 0.3); }
    if (!small) for (const t of v.right) { if (t.at < -0.01 || t.at > 1.03) continue; const s = this.words('r' + t.s, t.s, 26, RIVER, l + 0.7, 'num'); s.x = this.x + w + 24; s.y = this.y + t.at * h; s.alpha = t.a; }
    v.wires.forEach((q, i) => { const [x, y] = at(q.x, q.y), [X, Y] = at(q.X, q.Y), a = this.part('w' + i + 'c' + q.c, () => this.ctx.world.spawn({ x: 0, y: 0, layer: l + 0.3, shape: { kind: 'rect', width: 100, height: 10, color: this.tone[q.c] } })).a; a.x = (x + X) / 2; a.y = (y + Y) / 2; a.angle = (Math.atan2(Y - y, X - x) * 180) / Math.PI; a.scaleX = Math.hypot(X - x, Y - y) / 100; a.scaleY = Math.max(0.35, k); a.alpha = q.a; });
    for (const m of v.marks) {
      if (m.a <= 0.02) continue; const [x, y] = at(m.x, m.y);
      if (m.t === 'bar') { const a = this.bar(m.k + 'c' + m.c, this.tone[m.c], l + 0.2), W = m.w * (flat ? h : w), H = Math.max(0.002, m.h) * (flat ? w : h); a.x = flat ? this.x + H / 2 : x; a.y = flat ? y : this.y + H / 2; a.scaleX = (flat ? H : W) / 100; a.scaleY = (flat ? W : H) / 100; a.alpha = m.a; }
      else if (m.t === 'dot') { const a = this.part(m.k + 'c' + m.c, () => this.ctx.world.spawn({ x: 0, y: 0, layer: l + 0.35, shape: { kind: 'circle', radius: 50, color: this.tone[m.c] } })).a; a.x = x; a.y = y; a.scaleX = a.scaleY = (m.w * Math.max(k, 0.5)) / 100; a.alpha = m.a; }
      else if (m.t === 'pic') { const p = this.part(m.k + m.img, () => pic(this.ctx, m.img!, 0, 0, l + 0.2)), a = p.a, ring = m.rot !== undefined || m.img!.startsWith('hand'), base = a.state.w as number | undefined; if (base === undefined) { a.state.w = a.width; a.state.h = a.height; } a.scaleX = (m.w * k) / (a.state.w as number); a.scaleY = (m.h * k) / (a.state.h as number); a.x = x; a.y = ring ? y : y + (m.h * k) / 2; if (m.rot !== undefined) a.angle = m.rot; a.alpha = m.a; }
      else { if (small && m.k !== 'pc') continue; const s = typeof m.s === 'string' ? m.s : m.s![this.lang], inside = flat && m.k[0] === 'l', a = this.words(m.k, s, m.size!, inside ? NEWS : this.tone[m.c], l + 0.8, /^[\d.%–]+$/.test(s) ? 'num' : 'body'); a.x = inside ? this.x + 90 * k : x; a.y = inside ? this.y + (1 - m.x) * h : y - (this.c.kind === 'two' && k < 0.7 && this.lang === 'en' && /^l[AB]1$/.test(m.k) ? 23 : 0); a.alpha = m.a; }
    }
    for (const p of this.parts.values()) if (p.used !== this.turn) p.a.visible = false; return v;
  }
  remove(): void { for (const p of this.parts.values()) p.a.kill(); for (const a of this.frame) a.kill(); this.parts.clear(); this.frame = []; }
}
