// A small painter: soft shapes, gradients, light and grain, put into pictures pixel by pixel.
// Coordinates: the middle of the picture is 0, 0; x to the right, y upward; one unit is one point of the game's screen.

import type { PixelData } from '../../../engine/api/paint';

export type RGB = [number, number, number];
/** Distance to the edge of a shape: below zero inside. */
export type Shape = (x: number, y: number) => number;
export type Ink = string | RGB | ((x: number, y: number, d: number) => RGB);
export interface Stroke { alpha?: number; soft?: number; box?: [x0: number, y0: number, x1: number, y1: number]; over?: boolean }

export const hex = (c: string): RGB => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
export const mix = (a: RGB, b: RGB, k: number): RGB => { k = k < 0 ? 0 : k > 1 ? 1 : k; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; };
export const lit = (c: RGB, k: number): RGB => (k >= 0 ? mix(c, [255, 255, 246], k) : mix(c, [14, 18, 24], -k));
export const step = (a: number, b: number, v: number): number => { const k = Math.max(0, Math.min(1, (v - a) / (b - a))); return k * k * (3 - 2 * k); };

// ───────── shapes ─────────
export const circle = (cx: number, cy: number, r: number): Shape => (x, y) => Math.hypot(x - cx, y - cy) - r;
export const oval = (cx: number, cy: number, rx: number, ry: number): Shape => (x, y) => { const a = (x - cx) / rx, b = (y - cy) / ry, k = Math.hypot(a, b); if (k < 1e-6) return -Math.min(rx, ry); const g = Math.hypot(a / rx, b / ry); return (k * (k - 1)) / g; };
export const rect = (cx: number, cy: number, w: number, h: number, r = 0): Shape => (x, y) => { const a = Math.abs(x - cx) - w / 2 + r, b = Math.abs(y - cy) - h / 2 + r; return Math.hypot(Math.max(a, 0), Math.max(b, 0)) + Math.min(Math.max(a, b), 0) - r; };
/** A stick from one point to another, `ra` thick at the first end and `rb` at the other (radius). */
export const stick = (ax: number, ay: number, bx: number, by: number, ra: number, rb = ra): Shape => { const dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy || 1; return (x, y) => { const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / l)); return Math.hypot(x - ax - dx * t, y - ay - dy * t) - (ra + (rb - ra) * t); }; };
export const poly = (p: number[]): Shape => (x, y) => {
  let d = 1e9, inside = false;
  for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) {
    const ex = p[j] - p[i], ey = p[j + 1] - p[i + 1], wx = x - p[i], wy = y - p[i + 1], t = Math.max(0, Math.min(1, (wx * ex + wy * ey) / (ex * ex + ey * ey || 1)));
    d = Math.min(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2);
    if (p[i + 1] > y !== p[j + 1] > y && x < ((p[j] - p[i]) * (y - p[i + 1])) / (p[j + 1] - p[i + 1]) + p[i]) inside = !inside;
  }
  return inside ? -Math.sqrt(d) : Math.sqrt(d);
};
export const join = (...s: Shape[]): Shape => (x, y) => { let d = 1e9; for (const f of s) d = Math.min(d, f(x, y)); return d; };
export const melt = (k: number, ...s: Shape[]): Shape => (x, y) => { let d = s[0](x, y); for (let i = 1; i < s.length; i++) { const e = s[i](x, y), h = Math.max(k - Math.abs(d - e), 0) / k; d = Math.min(d, e) - (h * h * k) / 4; } return d; };
export const both = (a: Shape, b: Shape): Shape => (x, y) => Math.max(a(x, y), b(x, y));
export const without = (a: Shape, b: Shape): Shape => (x, y) => Math.max(a(x, y), -b(x, y));
export const grow = (a: Shape, r: number): Shape => (x, y) => a(x, y) - r;
export const rim = (a: Shape, w: number): Shape => (x, y) => Math.abs(a(x, y)) - w / 2;
export const turn = (a: Shape, degrees: number, cx = 0, cy = 0): Shape => { const r = (degrees * Math.PI) / 180, c = Math.cos(r), s = Math.sin(r); return (x, y) => a(cx + (x - cx) * c + (y - cy) * s, cy - (x - cx) * s + (y - cy) * c); };
export const shift = (a: Shape, dx: number, dy: number): Shape => (x, y) => a(x - dx, y - dy);
/** An uneven edge, as of stone or torn paper. */
export const rough = (a: Shape, size: number, by: number, seed = 0): Shape => (x, y) => a(x, y) + (fbm(x / size, y / size, seed) - 0.5) * 2 * by;

// ───────── grain ─────────
const spot = (x: number, y: number, s: number): number => { let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(s, 2147483647)) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export function noise(x: number, y: number, seed = 0): number {
  const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  const a = spot(i, j, seed), b = spot(i + 1, j, seed), c = spot(i, j + 1, seed), d = spot(i + 1, j + 1, seed);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
export const fbm = (x: number, y: number, seed = 0, n = 3): number => { let s = 0, a = 0.5, t = 0; for (let i = 0; i < n; i++) { s += noise(x, y, seed + i * 17) * a; t += a; x *= 2.03; y *= 2.03; a *= 0.5; } return s / t; };

export class Brush {
  readonly pw: number; readonly ph: number; readonly px: Float32Array;
  /** `sharp` pixels for each unit. */
  constructor(readonly w: number, readonly h: number, readonly sharp = 2) { this.pw = Math.max(1, Math.round(w * sharp)); this.ph = Math.max(1, Math.round(h * sharp)); this.px = new Float32Array(this.pw * this.ph * 4); }

  /** Fills a shape. `soft` is the width of its edge in units; without a value the edge is clean. */
  fill(s: Shape, ink: Ink, o: Stroke = {}): this {
    const { pw, ph, px, sharp } = this, a = o.alpha ?? 1, soft = o.soft ?? 1 / sharp, c = typeof ink === 'string' ? hex(ink) : ink, fn = typeof c === 'function' ? c : null, flat = c as RGB;
    const b = o.box, x0 = b ? Math.max(0, Math.floor((b[0] + this.w / 2) * sharp)) : 0, x1 = b ? Math.min(pw, Math.ceil((b[2] + this.w / 2) * sharp)) : pw, y0 = b ? Math.max(0, Math.floor((this.h / 2 - b[3]) * sharp)) : 0, y1 = b ? Math.min(ph, Math.ceil((this.h / 2 - b[1]) * sharp)) : ph;
    for (let j = y0; j < y1; j++) {
      const y = this.h / 2 - (j + 0.5) / sharp;
      for (let i = x0; i < x1; i++) {
        const x = (i + 0.5) / sharp - this.w / 2, d = s(x, y);
        if (d >= soft / 2) { const skip = Math.floor((d - soft) * sharp * 0.5); if (skip > 1) i += skip - 1; continue; }
        let k = a * (d <= -soft / 2 ? 1 : 0.5 - d / soft);
        const n = (j * pw + i) * 4, below = px[n + 3];
        if (o.over) k *= below;
        if (k <= 0) continue;
        const q = fn ? fn(x, y, d) : flat, all = k + below * (1 - k), f = k / all;
        px[n] += (q[0] - px[n]) * f; px[n + 1] += (q[1] - px[n + 1]) * f; px[n + 2] += (q[2] - px[n + 2]) * f; px[n + 3] = o.over ? below : all;
      }
    }
    return this;
  }
  /** Paints the whole picture. */
  wash(ink: Ink, alpha = 1): this { return this.fill(() => -1e6, ink, { alpha: alpha }); }
  /** A shape with body: lighter where it faces the light at the upper left, darker below, `deep` units round at the edge. */
  body(s: Shape, base: string | RGB | ((x: number, y: number) => RGB), deep: number, o: Stroke & { light?: number; grain?: number; seed?: number } = {}): this {
    const flat = typeof base === 'function' ? null : typeof base === 'string' ? hex(base) : base, e = 0.6, light = o.light ?? 0.5, grain = o.grain ?? 0;
    return this.fill(s, (x, y, d) => {
      const c = flat ?? (base as (x: number, y: number) => RGB)(x, y);
      const gx = (s(x + e, y) - s(x - e, y)) / (2 * e), gy = (s(x, y + e) - s(x, y - e)) / (2 * e), k = Math.max(0, 1 + Math.min(0, d) / deep);
      let l = (-gx * 0.5 + gy * 0.85) * k * k * light;
      if (grain) l += (fbm(x / 3.2, y / 3.2, o.seed ?? 1) - 0.5) * grain;
      return lit(c, l);
    }, o);
  }
  /** Darkens what lies under a shape, softly. */
  shade(s: Shape, soft: number, alpha: number, color = '#0c1210'): this { return this.fill(s, color, { soft: soft, alpha: alpha }); }
  /** Blurs everything by about `r` units. */
  blur(r: number): this {
    const n = Math.max(1, Math.round((r * this.sharp) / 2)), { pw, ph, px } = this, t = new Float32Array(px.length);
    for (let i = 0; i < px.length; i += 4) { px[i] *= px[i + 3]; px[i + 1] *= px[i + 3]; px[i + 2] *= px[i + 3]; }
    const pass = (from: Float32Array, to: Float32Array, len: number, rows: number, dl: number, dr: number): void => {
      for (let q = 0; q < rows; q++) for (let c = 0; c < 4; c++) {
        const at = q * dr + c; let s = from[at] * (n + 1); for (let i = 1; i <= n; i++) s += from[at + Math.min(len - 1, i) * dl];
        for (let i = 0; i < len; i++) { to[at + i * dl] = s / (2 * n + 1); s += from[at + Math.min(len - 1, i + n + 1) * dl] - from[at + Math.max(0, i - n) * dl]; }
      }
    };
    for (let k = 0; k < 2; k++) { pass(px, t, pw, ph, 4, pw * 4); pass(t, px, ph, pw, pw * 4, 4); }
    for (let i = 0; i < px.length; i += 4) if (px[i + 3] > 0.0005) { px[i] /= px[i + 3]; px[i + 1] /= px[i + 3]; px[i + 2] /= px[i + 3]; }
    return this;
  }
  /** Lays another picture on this one. */
  lay(b: Brush, dx = 0, dy = 0, alpha = 1): this {
    const { px, pw, ph, sharp } = this, ox = Math.round((dx + this.w / 2 - b.w / 2) * sharp), oy = Math.round((this.h / 2 - dy - b.h / 2) * sharp);
    for (let j = 0; j < b.ph; j++) { const y = j + oy; if (y < 0 || y >= ph) continue; for (let i = 0; i < b.pw; i++) { const x = i + ox; if (x < 0 || x >= pw) continue; const m = (j * b.pw + i) * 4, k = b.px[m + 3] * alpha; if (k <= 0) continue; const n = (y * pw + x) * 4, all = k + px[n + 3] * (1 - k), f = k / all; for (let c = 0; c < 3; c++) px[n + c] += (b.px[m + c] - px[n + c]) * f; px[n + 3] = all; } }
    return this;
  }
  /** Lays another picture on this one, made smaller. */
  stamp(b: Brush, dx: number, dy: number, size: number): this {
    const { px, pw, ph, sharp } = this, at = (i: number, j: number, c: number): number => (i < 0 || j < 0 || i >= b.pw || j >= b.ph ? 0 : b.px[(j * b.pw + i) * 4 + c]);
    for (let j = 0; j < ph; j++) for (let i = 0; i < pw; i++) {
      const u = (((i + 0.5) / sharp - this.w / 2 - dx) / size + b.w / 2) * b.sharp - 0.5, v = ((dy - this.h / 2 + (j + 0.5) / sharp) / size + b.h / 2) * b.sharp - 0.5, x = Math.floor(u), y = Math.floor(v); if (x < -1 || y < -1 || x >= b.pw || y >= b.ph) continue;
      const f = u - x, g = v - y, w = [(1 - f) * (1 - g), f * (1 - g), (1 - f) * g, f * g], q = [[x, y], [x + 1, y], [x, y + 1], [x + 1, y + 1]]; let a = 0; const c = [0, 0, 0]; q.forEach(([m, k], z) => { const e = at(m, k, 3) * w[z]; a += e; for (let t = 0; t < 3; t++) c[t] += at(m, k, t) * e; });
      if (a < 0.004) continue; const n = (j * pw + i) * 4, below = px[n + 3], all = a + below * (1 - a), k = a / all; for (let t = 0; t < 3; t++) px[n + t] += (c[t] / a - px[n + t]) * k; px[n + 3] = all;
    }
    return this;
  }
  done(): PixelData {
    const data = new Uint8ClampedArray(this.px.length), { px } = this;
    for (let i = 0; i < px.length; i += 4) { data[i] = px[i]; data[i + 1] = px[i + 1]; data[i + 2] = px[i + 2]; data[i + 3] = px[i + 3] * 255; }
    return { width: this.pw, height: this.ph, data: data };
  }
}
