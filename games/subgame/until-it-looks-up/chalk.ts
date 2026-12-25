// Chalk on a school blackboard: broken strokes, dust, wide side-of-the-chalk shading, wiped places.
export interface Soft { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Soft; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createRadialGradient(x: number, y: number, r: number, X: number, Y: number, R: number): Soft;
}
export type Path = number[];
export const TAU = Math.PI * 2, SLATE = '#1d3831', NIGHT = '#132721', PALE = '#2b4d43', CHALK = '#eff0e3', DUST = '#8fa79a', YOLK = '#f3d984', ROSE = '#ec8273', SKY = '#a5cbd6';
export const rnd = (s: number): number => { const v = Math.sin(s * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); };
export function smooth(p: Path, steps = 6, closed = true): Path {
  const n = p.length / 2, at = (i: number, k: number): number => p[(closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i))) * 2 + k], out: number[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) for (let s = 0; s < steps; s++) { const t = s / steps; for (let k = 0; k < 2; k++) { const a = at(i - 1, k), b = at(i, k), c = at(i + 1, k), d = at(i + 2, k); out.push(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); } }
  if (!closed) out.push(p[p.length - 2], p[p.length - 1]); return out;
}
export const ring = (x: number, y: number, rx: number, ry = rx, n = 22, a0 = 0, a1 = TAU): Path => { const o: number[] = [], full = Math.abs(a1 - a0 - TAU) < 1e-6; for (let i = 0; i <= n - (full ? 1 : 0); i++) { const a = a0 + ((a1 - a0) * i) / n; o.push(x + Math.cos(a) * rx, y + Math.sin(a) * ry); } return o; };
export const box = (x: number, y: number, w: number, h: number): Path => [x, y, x + w, y, x + w, y + h, x, y + h];
export function trace(c: Pen, p: Path): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
export function fill(c: Pen, p: Path, color: string | Soft, alpha = 1): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; trace(c, p); c.fillStyle = color; c.fill(); c.globalAlpha = g; }
/** One stroke of chalk: it skips over the grain of the board. */
export function line(c: Pen, p: Path, w = 3, color = CHALK, closed = false, soft = 1): void {
  const n = p.length / 2, g = c.globalAlpha; c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = color;
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const k = (i + 1) % n, x = p[i * 2], y = p[i * 2 + 1], X = p[k * 2], Y = p[k * 2 + 1], d = Math.hypot(X - x, Y - y), m = Math.max(1, Math.round(d / 7));
    for (let j = 0; j < m; j++) { const s = x * 0.31 + y * 0.17 + j * 1.9 + i, a = j / m, b = (j + 1) / m, o = (rnd(s) - 0.5) * w * 0.35, press = 0.5 + 0.5 * rnd(s + 7); c.globalAlpha = g * soft * press; c.lineWidth = w * (0.72 + 0.4 * rnd(s + 3)); c.beginPath(); c.moveTo(x + (X - x) * a + o, y + (Y - y) * a + o); c.lineTo(x + (X - x) * b + o, y + (Y - y) * b + o); c.stroke(); if (rnd(s + 11) > 0.72) { c.globalAlpha = g * soft * 0.35; c.lineWidth = w * 0.4; c.beginPath(); c.moveTo(x + (X - x) * a + w * 0.7, y + (Y - y) * a - w * 0.5); c.lineTo(x + (X - x) * b + w * 0.7, y + (Y - y) * b - w * 0.5); c.stroke(); } }
  } c.globalAlpha = g;
}
const reach = (p: Path): number[] => { let a = 1e9, b = 1e9, d = -1e9, e = -1e9; for (let i = 0; i < p.length; i += 2) { a = Math.min(a, p[i]); d = Math.max(d, p[i]); b = Math.min(b, p[i + 1]); e = Math.max(e, p[i + 1]); } return [a, b, d, e]; };
/** The side of the chalk drawn over an area. tone: how white it gets. */
export function shade(c: Pen, p: Path, tone: number, turn = 0.6, color = CHALK, w = 7, seed = 1): void {
  if (tone <= 0) return; const [a, b, d, e] = reach(p), mx = (a + d) / 2, my = (b + e) / 2, ux = Math.cos(turn), uy = Math.sin(turn), half = (Math.abs(ux) * (d - a) + Math.abs(uy) * (e - b)) / 2, wide = (Math.abs(uy) * (d - a) + Math.abs(ux) * (e - b)) / 2, g = c.globalAlpha; c.save(); trace(c, p); c.clip(); c.lineCap = 'round'; c.strokeStyle = color;
  const seg = 34, gap = Math.max(2.4, w * 0.62); c.lineCap = 'butt';
  for (let v = -wide; v <= wide; v += gap) { let f = -half - rnd(v * 1.7 + seed) * seg; const press = 0.55 + 0.45 * rnd(v * 0.9 + seed), bend = (rnd(v * 2.1 + seed) - 0.5) * w * 0.4; while (f < half) { const s = f * 0.37 + v * 1.3 + seed, long = seg * (0.5 + rnd(s)), t = f + long; if (rnd(s + 4) < 0.62 + tone * 0.45) { c.globalAlpha = g * Math.min(1, tone * 1.25) * press * (0.62 + 0.38 * rnd(s + 9)); c.lineWidth = gap * (0.7 + 0.5 * rnd(s + 2)); c.beginPath(); c.moveTo(mx + ux * f - uy * (v + bend), my + uy * f + ux * (v + bend)); c.lineTo(mx + ux * t - uy * (v + bend), my + uy * t + ux * (v + bend)); c.stroke(); } f = t; } } c.restore(); c.globalAlpha = g;
}
export interface Look { /** tone */ t?: number; /** direction */ a?: number; c?: string; /** outline */ o?: number; w?: number; /** outline colour */ oc?: string; bg?: string; s?: number }
/** A thing drawn on the board: wiped behind, shaded, outlined. */
export function thing(c: Pen, p: Path, l: Look = {}): void { fill(c, p, l.bg ?? SLATE); if (l.t !== 0) shade(c, p, l.t ?? 0.25, l.a ?? 0.6, l.c ?? CHALK, l.w ?? 7, l.s ?? p[0]); if (l.o !== 0) line(c, p, l.o ?? 3, l.oc ?? l.c ?? CHALK, true); }
/** A few loose lines that look like writing from far away. */
export function scribble(c: Pen, x: number, y: number, w: number, rows: number, gap = 14, color = DUST): void { for (let r = 0; r < rows; r++) { const p: Path = [], end = w * (0.7 + 0.3 * rnd(r + x)); for (let i = 0; i * 7 < end; i++) p.push(x + i * 7, y + r * gap + (rnd(i * 3 + r * 7 + x) - 0.5) * 7); line(c, p, 2, color); } }
/** The board itself: wiped in wide arcs, dust at the rim. */
export function board(c: Pen, w: number, h: number, base = SLATE, seed = 1): void { fill(c, box(0, 0, w, h), base); const g = c.globalAlpha; for (let i = 0; i < 34; i++) { const x = rnd(i + seed) * w, y = rnd(i * 3 + seed) * h, r = 120 + rnd(i * 5) * 260, a = rnd(i * 7 + seed) * 6; c.strokeStyle = i % 3 ? PALE : NIGHT; c.globalAlpha = 0.1; c.lineCap = 'round'; c.lineWidth = 40 + rnd(i * 11) * 70; const q = ring(x, y, r, r * 0.6, 12, a, a + 1.3); c.beginPath(); c.moveTo(q[0], q[1]); for (let k = 2; k < q.length; k += 2) c.lineTo(q[k], q[k + 1]); c.stroke(); } for (let i = 0; i < (w * h) / 1500; i++) { c.globalAlpha = 0.05 + 0.09 * rnd(i * 2.3 + seed); c.fillStyle = CHALK; c.fillRect(rnd(i * 1.7 + seed) * w, rnd(i * 2.9 + seed) * h, 1.6, 1.6); } c.globalAlpha = g; }
