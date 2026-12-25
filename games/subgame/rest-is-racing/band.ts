// The time strip: a wave for how hard the snow is, below it what was done, dark for running and white for sleep, and a thin
// line for now. It slides along in long races.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { PAL, prepare } from './art';
import type { Piece } from './race';

export const clock = (k: number): string => { const m = Math.round((((k % 24) + 24) % 24) * 60) % 1440; return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')}`; };
const LO = [98, 84, 150], HI = [213, 242, 234];
export class Band {
  readonly all: Actor[] = []; private p: Pixels; private marks: { a: Actor; text: string }[] = []; private flag: Actor; private from = 0; private span: number; private due = ''; private total: number;
  constructor(ctx: Ctx, private X: number, private Y: number, private W: number, private H: number, private layer: number, private snow: (t: number) => number, private limit: number, private start: number, window = 999, private words = true, total = 0) {
    this.total = total || Math.max(1, limit * 1.07); this.span = Math.min(window, this.total); this.p = pixels(ctx, { x: X, y: Y, width: W, height: H, cols: Math.round(W), rows: Math.round(H), layer, smooth: true }); this.all.push(this.p.actor); if (words) for (let i = 0; i < 10; i++) { const a = ctx.world.spawn({ x: X, y: Y - H / 2 + 14, text: { text: '0', size: 24, font: 'text', color: '#cfc8ee' }, layer: layer + 1 }); a.visible = false; this.marks.push({ a, text: '0' }); this.all.push(a); } prepare(ctx, ['flag']); this.flag = ctx.world.spawn({ x: X, y: Y + H / 2 - 10, image: 'flag', size: { width: 34, height: 34 }, layer: layer + 1.2 }); this.flag.visible = false; this.all.push(this.flag);
  }
  x(t: number): number { return this.X - this.W / 2 + ((t - this.from) / this.span) * this.W; }
  time(x: number): number { return this.from + ((x - this.X + this.W / 2) / this.W) * this.span; }
  draw(now: number, pieces: Piece[], plan = 0, ring = -1): void {
    this.total = Math.max(this.total, now + 6 * (this.span < this.total ? 1 : 0)); this.from = Math.max(0, Math.min(this.total - this.span, now - this.span * 0.3)); const key = `${now.toFixed(2)} ${plan.toFixed(2)} ${pieces.length}`; if (key === this.due) return; this.due = key; const { data: d, cols, rows } = this.p, foot = this.words ? 28 : 4, bar = 16, wave = rows - foot - bar - 3, dt = this.span / cols; let k = 0; while (k + 1 < pieces.length && pieces[k + 1].at <= this.from) k++;
    for (let i = 0; i < cols; i++) {
      const t = this.from + (i + 0.5) * dt, v = this.snow(t), past = t < now; while (k + 1 < pieces.length && pieces[k + 1].at <= t) k++; const run = pieces[k]?.run ?? true, top = 5 + (1 - v) * (wave - 10), dim = past ? 0.62 : 1, h = (this.start + t) % 24, bg = h < 6 || h > 18.5 ? [30, 25, 62] : [62, 54, 104], on = !past && t < now + plan, late = t > this.limit, red = Math.abs(t - this.limit) < dt * 1.6, line = Math.abs(t - now) < dt * 1.8, circle = ring >= 0 && Math.abs(t - ring) < 0.9;
      for (let j = 0; j < rows; j++) { const o = (j * cols + i) * 4; let r = bg[0], g = bg[1], b = bg[2]; if (j < wave) { const c = Math.max(0, Math.min(1, j - top + 0.5)); if (c > 0) { r += ((LO[0] + (HI[0] - LO[0]) * v) * dim - r) * c; g += ((LO[1] + (HI[1] - LO[1]) * v) * dim - g) * c; b += ((LO[2] + (HI[2] - LO[2]) * v) * dim - b) * c; } if (on) { r = r * 0.45 + 140; g = g * 0.45 + 134; b = b * 0.45 + 120; } } else if (j < wave + bar + 3 && j >= wave + 3) { if (past) { const c = run ? [12, 10, 28] : [247, 244, 236]; [r, g, b] = c; if (run && (j === wave + 3 || j === wave + bar + 2)) { r = 120; g = 108; b = 180; } } else if (on) { r = 247; g = 244; b = 236; } else { r = 48; g = 42; b = 88; } } if (late && j < wave + bar + 3 && (i + j) % 9 < 3) { r = r * 0.6 + 80; g = g * 0.6 + 30; b = b * 0.6 + 36; } if (red && j < wave + bar + 3) { r = 226; g = 116; b = 95; } if (circle && j < wave && (j < 4 || j > wave - 4 || Math.abs(Math.abs(t - ring) - 0.85) < dt * 3)) { r = 240; g = 197; b = 107; } if (line && j < wave + bar + 3) { r = 255; g = 214; b = 122; } d[o] = r; d[o + 1] = g; d[o + 2] = b; d[o + 3] = 255; }
    }
    this.p.paint(); const per = 96 / (this.W / this.span), step = [3, 6, 12, 24].find((q) => q > per) ?? 48; let u = 0; for (let h = Math.ceil((this.start + this.from) / step) * step; h - this.start < this.from + this.span && u < this.marks.length; h += step) { const x = this.x(h - this.start); if (x < this.X - this.W / 2 + 30 || x > this.X + this.W / 2 - 30) continue; const m = this.marks[u++], s = `${h % 24}:00`; if (m.text !== s) { m.text = s; m.a.setText(s); } m.a.visible = true; m.a.x = x; } for (; u < this.marks.length; u++) this.marks[u].a.visible = false; const f = this.x(this.limit); this.flag.visible = f > this.X - this.W / 2 && f < this.X + this.W / 2 - 4; this.flag.x = f + 10;
  }
  hide(on: boolean): void { for (const a of this.all) a.visible = !on && a.visible; }
  clear(): void { for (const a of this.all) a.kill(); this.all.length = 0; }
}
void PAL;
