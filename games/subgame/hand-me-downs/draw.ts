// A small painter: fills and lines from SVG-like paths into a block of colours, with soft edges, gradients, paper
// grain and the dark rim that watercolour leaves when it dries. It knows nothing of the game or the engine.
// Units: the middle of the picture is 0,0, x to the right, y DOWN; `k` pixels a unit.

export type Stops = [number, string][];
export type Paint = string | { from: [number, number]; to: [number, number]; stops: Stops } | { at: [number, number]; r: number; stops: Stops };
export interface Wash {
  /** 0 to 1. */
  a?: number;
  /** Softens the edge, in units. */
  blur?: number;
  dx?: number; dy?: number;
  /** Uneven pigment, 0 to 1, and the size of its patches in units. */
  grain?: number; patch?: number;
  /** Darker rim, 0 to 1, and how far it reaches in units. */
  rim?: number; reach?: number;
  /** Paints only where something is already painted. */
  on?: boolean;
  /** Takes colour away instead. */
  rub?: boolean;
}
type Pt = [number, number];

const memo = new Map<string, [number, number, number, number]>();
export function colour(c: string): [number, number, number, number] {
  let v = memo.get(c);
  if (!v) {
    const h = c.slice(1), p = (i: number): number => parseInt(h.slice(i, i + 2), 16) / 255;
    v = [p(0), p(2), p(4), h.length > 6 ? p(6) : 1];
    memo.set(c, v);
  }
  return v;
}
export function mix(a: string, b: string, t: number): string {
  const p = colour(a), q = colour(b);
  return '#' + p.map((v, i) => ('0' + Math.round((v + (q[i] - v) * t) * 255).toString(16)).slice(-2)).join('');
}

// ───────── Noise ─────────
const hash = (x: number, y: number): number => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export function noise(x: number, y: number): number {
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, s = u * u * (3 - 2 * u), t = v * v * (3 - 2 * v);
  const a = hash(i, j), b = hash(i + 1, j), c = hash(i, j + 1), d = hash(i + 1, j + 1);
  return a + (b - a) * s + (c - a + (a - b - c + d) * s) * t;
}
export const cloud = (x: number, y: number): number => noise(x, y) * 0.55 + noise(x * 2.1 + 7, y * 2.1 + 3) * 0.29 + noise(x * 4.3 + 1, y * 4.3 + 9) * 0.16;

// ───────── Paths ─────────
/** Points of an SVG path (M L H V C S Q Z, absolute and relative; no arcs), in runs. */
export function trace(d: string, step = 14): { pts: Pt[]; closed: boolean }[] {
  const tok = d.match(/[a-zA-Z]|-?\d*\.?\d+(?:e-?\d+)?/g) ?? [], runs: { pts: Pt[]; closed: boolean }[] = [];
  let i = 0, x = 0, y = 0, cx = 0, cy = 0, cmd = '', now: Pt[] = [];
  const num = (): number => Number(tok[i++]);
  while (i < tok.length) {
    if (/[a-zA-Z]/.test(tok[i])) cmd = tok[i++];
    const rel = cmd === cmd.toLowerCase(), ox = rel ? x : 0, oy = rel ? y : 0;
    switch (cmd.toUpperCase()) {
      case 'M': x = ox + num(); y = oy + num(); now = [[x, y]]; runs.push({ pts: now, closed: false }); cmd = rel ? 'l' : 'L'; cx = x; cy = y; break;
      case 'L': x = ox + num(); y = oy + num(); now.push([x, y]); cx = x; cy = y; break;
      case 'H': x = ox + num(); now.push([x, y]); cx = x; cy = y; break;
      case 'V': y = oy + num(); now.push([x, y]); cx = x; cy = y; break;
      case 'C': case 'S': {
        let ax: number, ay: number;
        if (cmd.toUpperCase() === 'C') { ax = ox + num(); ay = oy + num(); } else { ax = 2 * x - cx; ay = 2 * y - cy; }
        const bx = ox + num(), by = oy + num(), ex = ox + num(), ey = oy + num();
        for (let n = 1; n <= step; n++) { const t = n / step, u = 1 - t; now.push([u * u * u * x + 3 * u * u * t * ax + 3 * u * t * t * bx + t * t * t * ex, u * u * u * y + 3 * u * u * t * ay + 3 * u * t * t * by + t * t * t * ey]); }
        cx = bx; cy = by; x = ex; y = ey; break;
      }
      case 'Q': {
        const ax = ox + num(), ay = oy + num(), ex = ox + num(), ey = oy + num();
        for (let n = 1; n <= step; n++) { const t = n / step, u = 1 - t; now.push([u * u * x + 2 * u * t * ax + t * t * ex, u * u * y + 2 * u * t * ay + t * t * ey]); }
        x = ex; y = ey; cx = x; cy = y; break;
      }
      case 'Z': { const r = runs[runs.length - 1]; r.closed = true; [x, y] = r.pts[0]; now = [[x, y]]; break; }
      default: i++;
    }
  }
  return runs;
}
const f = (v: number): string => v.toFixed(3);
export const oval = (x: number, y: number, rx: number, ry = rx): string => { const c = 0.5523; return `M${f(x - rx)} ${f(y)}C${f(x - rx)} ${f(y - ry * c)} ${f(x - rx * c)} ${f(y - ry)} ${f(x)} ${f(y - ry)}C${f(x + rx * c)} ${f(y - ry)} ${f(x + rx)} ${f(y - ry * c)} ${f(x + rx)} ${f(y)}C${f(x + rx)} ${f(y + ry * c)} ${f(x + rx * c)} ${f(y + ry)} ${f(x)} ${f(y + ry)}C${f(x - rx * c)} ${f(y + ry)} ${f(x - rx)} ${f(y + ry * c)} ${f(x - rx)} ${f(y)}Z`; };
export const box = (x: number, y: number, w: number, h: number, r = 0): string => { r = Math.min(r, w / 2, h / 2); const l = x - w / 2, t = y - h / 2, e = x + w / 2, b = y + h / 2; return `M${f(l + r)} ${f(t)}L${f(e - r)} ${f(t)}Q${f(e)} ${f(t)} ${f(e)} ${f(t + r)}L${f(e)} ${f(b - r)}Q${f(e)} ${f(b)} ${f(e - r)} ${f(b)}L${f(l + r)} ${f(b)}Q${f(l)} ${f(b)} ${f(l)} ${f(b - r)}L${f(l)} ${f(t + r)}Q${f(l)} ${f(t)} ${f(l + r)} ${f(t)}Z`; };
/** A closed soft shape through the given points. */
export function blob(p: Pt[]): string {
  const n = p.length, at = (i: number): Pt => p[(i + n) % n];
  let d = `M${f(p[0][0])} ${f(p[0][1])}`;
  for (let i = 0; i < n; i++) { const a = at(i - 1), b = at(i), c = at(i + 1), e = at(i + 2); d += `C${f(b[0] + (c[0] - a[0]) / 6)} ${f(b[1] + (c[1] - a[1]) / 6)} ${f(c[0] - (e[0] - b[0]) / 6)} ${f(c[1] - (e[1] - b[1]) / 6)} ${f(c[0])} ${f(c[1])}`; }
  return d + 'Z';
}
/** An open soft line through the given points. */
export function curve(p: Pt[]): string {
  const at = (i: number): Pt => p[Math.max(0, Math.min(p.length - 1, i))];
  let d = `M${f(p[0][0])} ${f(p[0][1])}`;
  for (let i = 0; i < p.length - 1; i++) { const a = at(i - 1), b = at(i), c = at(i + 1), e = at(i + 2); d += `C${f(b[0] + (c[0] - a[0]) / 6)} ${f(b[1] + (c[1] - a[1]) / 6)} ${f(c[0] - (e[0] - b[0]) / 6)} ${f(c[1] - (e[1] - b[1]) / 6)} ${f(c[0])} ${f(c[1])}`; }
  return d;
}

// ───────── The picture ─────────
interface Mask { x: number; y: number; w: number; h: number; v: Float32Array }

export class Pic {
  readonly w: number; readonly h: number; readonly k: number;
  /** Red, green, blue, alpha, the colours already multiplied by alpha, 0 to 1. */
  readonly d: Float32Array;
  private m = [1, 0, 0, 1, 0, 0];
  private only: Mask | null = null;
  /** `width` and `height` in units, `k` pixels a unit. */
  constructor(width: number, height: number, k = 2) { this.k = k; this.w = Math.ceil(width * k); this.h = Math.ceil(height * k); this.d = new Float32Array(this.w * this.h * 4); }

  /** Draws inside `fn` moved, turned (degrees, clockwise) and scaled. */
  at(x: number, y: number, turn: number, sx: number, sy: number, fn: () => void): this {
    const o = this.m, a = (turn * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), n = [c * sx, s * sx, -s * sy, c * sy, x, y];
    this.m = [o[0] * n[0] + o[2] * n[1], o[1] * n[0] + o[3] * n[1], o[0] * n[2] + o[2] * n[3], o[1] * n[2] + o[3] * n[3], o[0] * n[4] + o[2] * n[5] + o[4], o[1] * n[4] + o[3] * n[5] + o[5]];
    fn(); this.m = o; return this;
  }
  /** Draws inside `fn` only within the path. */
  within(path: string, fn: () => void, blur = 0): this {
    const o = this.only, m = this.cover(trace(path).map((r) => r.pts), blur);
    this.only = m; if (m) fn(); this.only = o; return this;
  }
  private get zoom(): number { return Math.sqrt(Math.abs(this.m[0] * this.m[3] - this.m[1] * this.m[2])) * this.k; }
  private px(p: Pt): Pt { const m = this.m; return [(m[0] * p[0] + m[2] * p[1] + m[4]) * this.k + this.w / 2, (m[1] * p[0] + m[3] * p[1] + m[5]) * this.k + this.h / 2]; }

  /** How much of every pixel the outlines cover. With `same` overlapping outlines add up whatever way they run. */
  private cover(runs: Pt[][], blur: number, same = false): Mask | null {
    const all = runs.filter((r) => r.length > 2).map((r) => r.map((p) => this.px(p)));
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const r of all) for (const [x, y] of r) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    const soft = Math.ceil(blur * this.zoom * 1.6) + 1;
    x0 = Math.max(0, Math.floor(x0) - soft); y0 = Math.max(0, Math.floor(y0) - soft); x1 = Math.min(this.w, Math.ceil(x1) + soft); y1 = Math.min(this.h, Math.ceil(y1) + soft);
    const w = x1 - x0, h = y1 - y0;
    if (w <= 0 || h <= 0) return null;
    const W = w + 2, acc = new Float32Array(W * h);
    for (const r of all) {
      let turn = 1;
      if (same) { let a = 0; for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length]; a += p[0] * q[1] - q[0] * p[1]; } turn = a < 0 ? -1 : 1; }
      for (let i = 0; i < r.length; i++) {
        let [ax, ay] = r[i], [bx, by] = r[(i + 1) % r.length], dir = turn;
        if (ay === by) continue;
        if (ay > by) { [ax, ay, bx, by] = [bx, by, ax, ay]; dir = -dir; }
        const slope = (bx - ax) / (by - ay), from = Math.max(ay, y0), to = Math.min(by, y1);
        for (let y = Math.floor(from); y < to; y++) {
          const t = Math.max(from, y), b = Math.min(to, y + 1), dy = (b - t) * dir;
          if (b <= t) continue;
          let p = ax + (t - ay) * slope - x0, q = ax + (b - ay) * slope - x0;
          if (p > q) [p, q] = [q, p];
          p = Math.max(0, Math.min(w, p)); q = Math.max(0, Math.min(w, q));
          const o = (y - y0) * W, i0 = Math.floor(p), i1 = Math.floor(q);
          if (i0 === i1) { const c = 1 - ((p + q) / 2 - i0); acc[o + i0] += dy * c; acc[o + i0 + 1] += dy * (1 - c); }
          else for (let c = i0; c <= i1; c++) { const l = Math.max(p, c), e = Math.min(q, c + 1), part = (dy * (e - l)) / (q - p), g = (l + e) / 2 - c; acc[o + c] += part * (1 - g); acc[o + c + 1] += part * g; }
        }
      }
    }
    const v = new Float32Array(w * h);
    for (let y = 0; y < h; y++) { let s = 0; for (let x = 0; x < w; x++) { s += acc[y * W + x]; v[y * w + x] = Math.min(1, Math.abs(s)); } }
    const m = { x: x0, y: y0, w, h, v };
    if (blur) smear(m, (blur * this.zoom) / 2);
    return m;
  }

  private lay(m: Mask | null, paint: Paint, o: Wash): void {
    if (!m) return;
    const { d, w: W, only } = this, a = o.a ?? 1, z = this.zoom, k = this.k, M = this.m;
    const inside = o.rim ? { ...m, v: m.v.slice() } : null;
    if (inside) smear(inside, ((o.reach ?? 4) * z) / 2);
    let c0: number[] = [0, 0, 0, 1], ramp: Float32Array | null = null, lx = 0, ly = 0, lc = 0, far = 0, cx = 0, cy = 0;
    if (typeof paint === 'string') c0 = colour(paint);
    else {
      ramp = new Float32Array(257 * 4);
      const st = paint.stops;
      for (let i = 0; i <= 256; i++) {
        const t = i / 256; let j = 0; while (j < st.length - 2 && t > st[j + 1][0]) j++;
        const e = st[Math.min(j + 1, st.length - 1)], p = colour(st[j][1]), q = colour(e[1]), u = Math.max(0, Math.min(1, (t - st[j][0]) / ((e[0] - st[j][0]) || 1)));
        for (let n = 0; n < 4; n++) ramp[i * 4 + n] = p[n] + (q[n] - p[n]) * u;
      }
      if ('from' in paint) { const p = this.px(paint.from), q = this.px(paint.to), dx = q[0] - p[0], dy = q[1] - p[1], l = dx * dx + dy * dy || 1; lx = dx / l; ly = dy / l; lc = -(p[0] * lx + p[1] * ly); }
      else { [cx, cy] = this.px(paint.at); far = 1 / (paint.r * z); }
    }
    const gr = o.grain ?? 0, gs = 1 / ((o.patch ?? 14) * k), sh = Math.round((o.dx ?? 0) * k), sv = Math.round((o.dy ?? 0) * k), seed = Math.abs(M[4] * 0.37 + M[5] * 0.73);
    const s = (v: number): number => (v < 0 ? 0 : v > 1 ? 1 : v);
    for (let y = 0; y < m.h; y++) {
      const py = m.y + y + sv; if (py < 0 || py >= this.h) continue;
      for (let x = 0; x < m.w; x++) {
        let c = m.v[y * m.w + x]; if (c < 0.003) continue;
        const px = m.x + x + sh; if (px < 0 || px >= W) continue;
        if (only) { const ox = px - only.x, oy = py - only.y; if (ox < 0 || oy < 0 || ox >= only.w || oy >= only.h) continue; c *= only.v[oy * only.w + ox]; }
        let r = c0[0], g = c0[1], b = c0[2], al = c0[3];
        if (ramp) { const dx = px - cx, dy = py - cy, t = far ? Math.sqrt(dx * dx + dy * dy) * far : px * lx + py * ly + lc, i = Math.max(0, Math.min(256, Math.round(t * 256))) * 4; r = ramp[i]; g = ramp[i + 1]; b = ramp[i + 2]; al = ramp[i + 3]; }
        c *= al * a;
        if (gr) { const n = (cloud(px * gs + seed, py * gs) - 0.5) * gr * 1.6; r += n; g += n; b += n; }
        if (inside) { const q = 1 - Math.min(0.9, Math.max(0, 1 - inside.v[y * m.w + x]) * 1.7 * (o.rim ?? 0)); r *= q; g *= q; b *= q; }
        const i = (py * W + px) * 4;
        if (o.on) c *= d[i + 3];
        const u = 1 - c;
        if (o.rub) { d[i] *= u; d[i + 1] *= u; d[i + 2] *= u; d[i + 3] *= u; continue; }
        d[i] = d[i] * u + s(r) * c; d[i + 1] = d[i + 1] * u + s(g) * c; d[i + 2] = d[i + 2] * u + s(b) * c; d[i + 3] = d[i + 3] * u + c;
      }
    }
  }
  fill(path: string, paint: Paint, o: Wash = {}): this { this.lay(this.cover(trace(path).map((r) => r.pts), o.blur ?? 0), paint, o); return this; }
  /** A line along the path; `thin` makes its ends pointed (0 to 1: how much of the length runs out). */
  line(path: string, paint: Paint, width: number, o: Wash & { thin?: number } = {}): this {
    const parts: Pt[][] = [];
    for (const r of trace(path)) {
      const p = r.closed ? [...r.pts, r.pts[0]] : r.pts, len = [0];
      for (let i = 1; i < p.length; i++) len.push(len[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
      const all = len[len.length - 1] || 1, th = o.thin ?? 0, at = (i: number): number => { const t = len[i] / all; return (width / 2) * (th && !r.closed ? Math.max(0.12, Math.min(1, t / th, (1 - t) / th)) : 1); };
      for (let i = 0; i < p.length; i++) {
        const w = at(i), n = w * this.zoom > 3 ? 14 : 8, disc: Pt[] = [];
        for (let j = 0; j < n; j++) disc.push([p[i][0] + Math.cos((j / n) * 6.2832) * w, p[i][1] + Math.sin((j / n) * 6.2832) * w]);
        parts.push(disc);
        if (!i) continue;
        const a = p[i - 1], b = p[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l, v = at(i - 1);
        parts.push([[a[0] + nx * v, a[1] + ny * v], [b[0] + nx * w, b[1] + ny * w], [b[0] - nx * w, b[1] - ny * w], [a[0] - nx * v, a[1] - ny * v]]);
      }
    }
    this.lay(this.cover(parts, o.blur ?? 0, true), paint, o); return this;
  }
  /** Ordinary bytes, colours not multiplied by alpha. */
  bytes(): { width: number; height: number; data: Uint8ClampedArray } {
    const { d, w, h } = this, out = new Uint8ClampedArray(w * h * 4);
    for (let i = 0; i < d.length; i += 4) { const a = d[i + 3]; if (a > 0.002) { out[i] = (d[i] / a) * 255; out[i + 1] = (d[i + 1] / a) * 255; out[i + 2] = (d[i + 2] / a) * 255; out[i + 3] = a * 255; } }
    return { width: w, height: h, data: out };
  }
}

/** Blurs a mask: three passes of a sliding middle, each way. */
function smear(m: Mask, r: number): void {
  const n = Math.max(1, Math.round(r)), { w, h, v } = m, t = new Float32Array(Math.max(w, h)), win = 2 * n + 1;
  const run = (o: number, step: number, len: number): void => {
    let s = 0;
    for (let i = 0; i <= n && i < len; i++) s += v[o + i * step];
    for (let i = 0; i < len; i++) { t[i] = s / win; if (i + n + 1 < len) s += v[o + (i + n + 1) * step]; if (i - n >= 0) s -= v[o + (i - n) * step]; }
    for (let i = 0; i < len; i++) v[o + i * step] = t[i];
  };
  for (let p = 0; p < 3; p++) { for (let y = 0; y < h; y++) run(y * w, 1, w); for (let x = 0; x < w; x++) run(x, w, h); }
}
