// The film as it is seen: thin walls between two panes of glass, with colours that wander along them.
import type { Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { BH, BW, CELL, DEEP, shimmer } from './art';
import { COLS, ROWS, far, type Dot, type Film } from './film';

const K = 1.4, EDGE = 26;
const seen = (d: Dot): { x: number; y: number } => ({ x: d.sx ?? d.x, y: d.sy ?? d.y });
/** Holes to the screen and back. The board lies around x = 0, y = `top`. */
export class Glass {
  light = 0;
  /** The wave of light that runs out from the last bell: where it began and how far it has come, in holes. */
  wave: { x: number; y: number; r: number } | null = null;
  /** While the glass comes out of the basin the film reaches only up to this column. */
  front = 99;
  private art: Pixels;
  private cols: number;
  private rows: number;
  private scale: number;
  private cx: number;
  private cy: number;
  private cell: number;
  private due = 0;
  constructor(ctx: Ctx, cx = 0, cy = 0, layer = 3, scale = 1) {
    this.scale = scale; this.cx = cx; this.cy = cy; this.cell = CELL * scale;
    const w = BW * scale + EDGE * 2, h = BH * scale + EDGE * 2;
    this.cols = Math.round(w * K); this.rows = Math.round(h * K);
    this.art = pixels(ctx, { x: cx, y: cy, width: w, height: h, cols: this.cols, rows: this.rows, layer, smooth: true });
  }
  x(c: number): number { return this.cx + (c - (COLS - 1) / 2) * this.cell; }
  y(r: number): number { return this.cy - (r - (ROWS - 1) / 2) * this.cell; }
  col(x: number): number { return (x - this.cx) / this.cell + (COLS - 1) / 2; }
  row(y: number): number { return (this.cy - y) / this.cell + (ROWS - 1) / 2; }
  /** `lively` is 0 for a film at rest, up to 1 for one that is being pulled. A film at rest is painted every second time. */
  show(film: Film, time: number, lively: number): void {
    if (lively < 0.02 && !this.wave && this.front > 90 && (this.due = 1 - this.due)) return;
    const { data } = this.art; data.fill(0);
    for (const s of film.strips) {
      const A = seen(s.a), B = seen(s.b), l = far(A, B), cut = (d: Dot): number => (d.air ? Math.min(d.air, l * 0.48) / l : 0), p = cut(s.a), q = 1 - cut(s.b);
      if (l < 0.02) continue;
      this.wall(A.x + (B.x - A.x) * p, A.y + (B.y - A.y) * p, A.x + (B.x - A.x) * q, A.y + (B.y - A.y) * q, time, lively, 0);
    }
    // A bubble on a join is bounded by three arcs that meet the films at equal angles, so the films outside do not move.
    for (const dot of film.joints) {
      if (!dot.air) continue;
      const j = { ...seen(dot), air: dot.air }, way = film.strips.filter((s) => s.a === dot || s.b === dot).map((s) => { const o = seen(s.a === dot ? s.b : s.a), l = far(o, j) || 1; return { x: (o.x - j.x) / l, y: (o.y - j.y) / l, l }; });
      for (let i = 0; i < way.length; i++) for (let k = i + 1; k < way.length; k++) {
        const a = way[i], b = way[k], ra = Math.min(j.air, a.l * 0.48), rb = Math.min(j.air, b.l * 0.48), mx = a.x + b.x, my = a.y + b.y; let px = j.x + a.x * ra, py = j.y + a.y * ra;
        for (let n = 1; n <= 10; n++) { const t = n / 10, bow = Math.sin(t * Math.PI) * 0.232 * j.air, x = j.x + a.x * ra * (1 - t) + b.x * rb * t + mx * bow, y = j.y + a.y * ra * (1 - t) + b.y * rb * t + my * bow; this.wall(px, py, x, y, time, lively, i * 0.3 + t * 0.5); px = x; py = y; }
      }
    }
    this.art.paint();
  }
  private wall(ac: number, ar: number, bc: number, br: number, time: number, lively: number, more: number): void {
    const { cols, rows, light, wave } = this, { data } = this.art, cell = this.cell * K, ox = EDGE * K, oy = EDGE * K;
    const ax = ac * cell + ox, ay = ar * cell + oy, bx = bc * cell + ox, by = br * cell + oy, dx = bx - ax, dy = by - ay, len = Math.hypot(dx, dy) || 1, deep = DEEP * this.scale * K, nx = -dy / len, ny = dx / len;
    // The wall leans back by `deep` pixels upward; in the measure across the film that is this much.
    const back = -deep * ny, wide = Math.abs(back), halo = 7 * K, x0 = Math.max(0, Math.floor(Math.min(ax, bx) - halo)), x1 = Math.min(cols - 1, Math.ceil(Math.max(ax, bx) + halo)), y0 = Math.max(0, Math.floor(Math.min(ay, by) - halo - deep)), y1 = Math.min(rows - 1, Math.ceil(Math.max(ay, by) + halo));
    for (let y = y0; y <= y1; y++) {
      // Only the stretch of this row that can lie near the film.
      let from = x0, to = x1;
      if (Math.abs(dy) > 0.5) { const slope = dx / dy, at = ax + (y - ay) * slope, low = ax + (y + deep - ay) * slope, room = (halo * len) / Math.abs(dy); from = Math.max(x0, Math.floor(Math.min(at, low) - room)); to = Math.min(x1, Math.ceil(Math.max(at, low) + room)); }
      if (this.front < 90) to = Math.min(to, Math.floor(this.front * cell + ox));
      for (let x = from; x <= to; x++) {
        const px = x - ax, py = y - ay, u = (px * dx + py * dy) / len, v = px * nx + py * ny;
        // How far along the wall from the front (0) to the back glass (1).
        const t = wide > 0.6 ? Math.max(0, Math.min(1, v / back)) : 0, uu = u - t * -deep * (dy / len), over = Math.max(0, -uu, uu - len), dist = Math.hypot(v, over), rear = Math.hypot(v - back, over);
        if (over > halo) continue;
        let a = 0;
        if (!over && wide > 0.6 && t > 0 && t < 1) a = 0.3 - 0.12 * t;
        const front = Math.max(0, 1 - Math.max(0, dist - 1.3 * K) / K), far2 = Math.max(0, 1 - Math.max(0, rear - 0.45 * K) / K) * 0.55, glow = dist < halo ? (1 - dist / halo) * (1 - dist / halo) * (0.24 + lively * 0.3) : 0;
        a = Math.max(a, front, far2, glow);
        if (a < 0.02) continue;
        const run = (uu / K) * 0.0052 + t * 0.32 + more - time * 0.045 + Math.sin(uu * 0.021 + time * 0.5) * 0.07, c = shimmer(light, run);
        let lift = front * (0.28 + lively * 0.3);
        if (wave) { const away = Math.abs(Math.hypot((x - ox) / cell - wave.x, (y - oy) / cell - wave.y) - wave.r); if (away < 1.6) { lift += (1 - away / 1.6) * 0.75; a = Math.min(1, a * 1.5); } }
        const i = (y * cols + x) * 4, was = data[i + 3] / 255;
        if (was > a) continue;
        data[i] = c[0] + (255 - c[0]) * Math.min(1, lift); data[i + 1] = c[1] + (255 - c[1]) * Math.min(1, lift); data[i + 2] = c[2] + (255 - c[2]) * Math.min(1, lift); data[i + 3] = a * 255;
      }
    }
  }
}
