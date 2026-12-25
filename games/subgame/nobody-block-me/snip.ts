// Scissors and glue: flat printed paper with halftone dots, cut out with a white edge, as magazines did it around 1975.
export interface Soft { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Soft; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createRadialGradient(x: number, y: number, r: number, X: number, Y: number, R: number): Soft; createLinearGradient(x: number, y: number, X: number, Y: number): Soft;
}
export type Path = number[];
export const TAU = Math.PI * 2;
export const ORANGE = '#e0752c', MUSTARD = '#e5b53d', BROWN = '#6b4029', CREAM = '#f8ecd2', OLIVE = '#8a8c4a', BRICK = '#c4422b', DARK = '#33211a', EDGE = '#fffdf6', SKIN = '#f3d9b4';
export const rnd = (s: number): number => { const v = Math.sin(s * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); };
export function smooth(p: Path, steps = 6, closed = true): Path {
  const n = p.length / 2, at = (i: number, k: number): number => p[(closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i))) * 2 + k], out: number[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) for (let s = 0; s < steps; s++) { const t = s / steps; for (let k = 0; k < 2; k++) { const a = at(i - 1, k), b = at(i, k), c = at(i + 1, k), d = at(i + 2, k); out.push(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); } }
  if (!closed) out.push(p[p.length - 2], p[p.length - 1]); return out;
}
export const ring = (x: number, y: number, rx: number, ry = rx, n = 24, a0 = 0, a1 = TAU): Path => { const o: number[] = [], full = Math.abs(a1 - a0 - TAU) < 1e-6; for (let i = 0; i <= n - (full ? 1 : 0); i++) { const a = a0 + ((a1 - a0) * i) / n; o.push(x + Math.cos(a) * rx, y + Math.sin(a) * ry); } return o; };
export const box = (x: number, y: number, w: number, h: number): Path => [x, y, x + w, y, x + w, y + h, x, y + h];
/** A box with round corners. */
export const soft = (x: number, y: number, w: number, h: number, r: number): Path => { const o: number[] = [], c = [[x + w - r, y + r, -1], [x + w - r, y + h - r, 0], [x + r, y + h - r, 1], [x + r, y + r, 2]]; for (const [cx, cy, q] of c) for (let i = 0; i <= 5; i++) { const a = ((q + i / 5) * Math.PI) / 2; o.push(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } return o; };
/** A thick line as a shape, so that it can have an edge of paper too. */
export function limb(p: Path, w: number, w2 = w): Path {
  const n = p.length / 2, a: number[] = [], b: number[] = []; for (let i = 0; i < n; i++) { const i0 = Math.max(0, i - 1), i1 = Math.min(n - 1, i + 1), dx = p[i1 * 2] - p[i0 * 2], dy = p[i1 * 2 + 1] - p[i0 * 2 + 1], l = Math.hypot(dx, dy) || 1, r = (w + ((w2 - w) * i) / (n - 1)) / 2; a.push(p[i * 2] - (dy / l) * r, p[i * 2 + 1] + (dx / l) * r); b.unshift(p[i * 2] + (dy / l) * r, p[i * 2 + 1] - (dx / l) * r); }
  return [...a, ...b];
}
export function trace(c: Pen, p: Path): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
export function fill(c: Pen, p: Path, color: string | Soft, alpha = 1): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; trace(c, p); c.fillStyle = color; c.fill(); c.globalAlpha = g; }
export function line(c: Pen, p: Path, w: number, color: string, alpha = 1, closed = false): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; c.strokeStyle = color; c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = w; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); if (closed) c.closePath(); c.stroke(); c.globalAlpha = g; }
const spread = (p: Path): [number, number, number, number] => { let x = 1e9, y = 1e9, X = -1e9, Y = -1e9; for (let i = 0; i < p.length; i += 2) { x = Math.min(x, p[i]); X = Math.max(X, p[i]); y = Math.min(y, p[i + 1]); Y = Math.max(Y, p[i + 1]); } return [x, y, X, Y]; };
/** Halftone dots inside a shape. They grow towards the right and the bottom (way 0), the bottom (1), the top (2), the middle (3) or are all equal (4). */
export function dots(c: Pen, p: Path, color: string, gap = 7, most = 0.62, way = 0, alpha = 0.5): void {
  const [x, y, X, Y] = spread(p), w = X - x || 1, h = Y - y || 1, g = c.globalAlpha; c.save(); trace(c, p); c.clip(); c.globalAlpha = g * alpha; c.fillStyle = color; let row = 0;
  for (let b = y - gap; b < Y + gap; b += gap * 0.86, row++) for (let a = x - gap + (row % 2 ? gap / 2 : 0); a < X + gap; a += gap) { const u = (a - x) / w, v = (b - y) / h, k = way === 0 ? u * 0.75 + v * 0.35 - 0.12 : way === 1 ? v : way === 2 ? 1 - v : way === 3 ? 1 - Math.hypot(u - 0.5, v - 0.5) * 2 : 0.6, r = gap * most * Math.max(0, Math.min(1, k)); if (r > 0.6) { c.beginPath(); for (let i = 0; i < 8; i++) { const q = (i / 8) * TAU; if (i) c.lineTo(a + Math.cos(q) * r, b + Math.sin(q) * r); else c.moveTo(a + r, b); } c.closePath(); c.fill(); } }
  c.restore(); c.globalAlpha = g;
}
/** One piece of printed paper: shape, colour, colour of the dots, and how they run. */
export interface Bit { p: Path; c: string; d?: string; way?: number; gap?: number; a?: number; bare?: boolean }
/** Several pieces glued together and cut out along the outside: first the white edge around all, then the print. bare: no edge of its own. */
export function cut(c: Pen, bits: Bit[], edge = 9, white = EDGE): void {
  for (const b of bits) if (!b.bare) { line(c, b.p, edge * 2 + 4, DARK, 0.16, true); } for (const b of bits) if (!b.bare) { line(c, b.p, edge * 2, white, 1, true); fill(c, b.p, white); }
  for (const b of bits) { fill(c, b.p, b.c); if (b.d) dots(c, b.p, b.d, b.gap ?? 7, 0.62, b.way ?? 0, b.a ?? 0.5); }
}
/** Rays of a printed sun from one point. */
export function rays(c: Pen, x: number, y: number, r: number, n: number, color: string, alpha: number, a0 = 0, a1 = TAU): void { for (let i = 0; i < n; i++) { const a = a0 + ((a1 - a0) * i) / n, b = a + (a1 - a0) / n / 2; fill(c, [x, y, x + Math.cos(a) * r, y + Math.sin(a) * r, x + Math.cos(b) * r, y + Math.sin(b) * r], color, alpha); } }
/** A straight edge as scissors leave it: many small corners. */
export const snipped = (x: number, y: number, w: number, h: number, seed: number, k = 5): Path => { const o: number[] = [], n = Math.max(2, Math.round(w / 70)), m = Math.max(1, Math.round(h / 70)), j = (i: number): number => (rnd(i * 3.7 + seed) - 0.5) * k; for (let i = 0; i <= n; i++) o.push(x + (w * i) / n, y + j(i)); for (let i = 1; i <= m; i++) o.push(x + w + j(i + 30), y + (h * i) / m); for (let i = n - 1; i >= 0; i--) o.push(x + (w * i) / n, y + h + j(i + 60)); for (let i = m - 1; i > 0; i--) o.push(x + j(i + 90), y + (h * i) / m); return o; };
