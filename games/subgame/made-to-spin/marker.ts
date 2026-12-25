// Fashion markers on white paper: clear colours that lie over one another, quick ink lines, and a lot left empty.
export interface Soft { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Soft; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createLinearGradient(x: number, y: number, X: number, Y: number): Soft;
}
export type Path = number[];
export const TAU = Math.PI * 2;
export const PAPER = '#fdfcf8', INK = '#23252d', GREY = '#c4c7cd', CORAL = '#ef6f6c', MINT = '#7cc6b5', SEA = '#3f55a5', LEMON = '#f7d35a', SKIN = '#f6cdb2';
export const rnd = (s: number): number => { const v = Math.sin(s * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); };
export function smooth(p: Path, steps = 6, closed = true): Path {
  const n = p.length / 2, at = (i: number, k: number): number => p[(closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i))) * 2 + k], out: number[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) for (let s = 0; s < steps; s++) { const t = s / steps; for (let k = 0; k < 2; k++) { const a = at(i - 1, k), b = at(i, k), c = at(i + 1, k), d = at(i + 2, k); out.push(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); } }
  if (!closed) out.push(p[p.length - 2], p[p.length - 1]); return out;
}
export const ring = (x: number, y: number, rx: number, ry = rx, n = 24, a0 = 0, a1 = TAU): Path => { const o: number[] = [], full = Math.abs(a1 - a0 - TAU) < 1e-6; for (let i = 0; i <= n - (full ? 1 : 0); i++) { const a = a0 + ((a1 - a0) * i) / n; o.push(x + Math.cos(a) * rx, y + Math.sin(a) * ry); } return o; };
export const box = (x: number, y: number, w: number, h: number): Path => [x, y, x + w, y, x + w, y + h, x, y + h];
/** A thick line as a shape, w wide at the start and w2 at the end. */
export function limb(p: Path, w: number, w2 = w): Path {
  const n = p.length / 2, a: number[] = [], b: number[] = []; for (let i = 0; i < n; i++) { const i0 = Math.max(0, i - 1), i1 = Math.min(n - 1, i + 1), dx = p[i1 * 2] - p[i0 * 2], dy = p[i1 * 2 + 1] - p[i0 * 2 + 1], l = Math.hypot(dx, dy) || 1, r = (w + ((w2 - w) * i) / (n - 1)) / 2; a.push(p[i * 2] - (dy / l) * r, p[i * 2 + 1] + (dx / l) * r); b.unshift(p[i * 2] + (dy / l) * r, p[i * 2 + 1] - (dx / l) * r); }
  return [...a, ...b];
}
export function trace(c: Pen, p: Path): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
export function fill(c: Pen, p: Path, color: string | Soft, alpha = 1): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; trace(c, p); c.fillStyle = color; c.fill(); c.globalAlpha = g; }
export function line(c: Pen, p: Path, w: number, color: string, alpha = 1, closed = false): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; c.strokeStyle = color; c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = w; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); if (closed) c.closePath(); c.stroke(); c.globalAlpha = g; }
/** One stroke of a broad marker: square ends, streaks where the felt was dry. */
export function swipe(c: Pen, x: number, y: number, X: number, Y: number, w: number, color: string, alpha = 0.6, seed = 1): void {
  const dx = X - x, dy = Y - y, l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l, o: Path = [], b: Path = []; for (let i = 0; i <= 8; i++) { const t = i / 8, j = (rnd(seed + i * 1.7) - 0.5) * w * 0.07; o.push(x + dx * t + nx * (w / 2 + j), y + dy * t + ny * (w / 2 + j)); b.unshift(x + dx * t - nx * (w / 2 - j) + (dx / l) * w * 0.12, y + dy * t - ny * (w / 2 - j) + (dy / l) * w * 0.12); }
  fill(c, [...o, ...b], color, alpha); for (let i = 0; i < 3; i++) { const q = (rnd(seed * 3 + i) - 0.5) * w * 0.8, s = rnd(seed + i * 5) * 0.5; line(c, [x + dx * s + nx * q, y + dy * s + ny * q, X + nx * q, Y + ny * q], w * 0.035, color, alpha * 0.8); } for (const e of [[x, y], [X, Y]]) line(c, [e[0] + nx * w * 0.44, e[1] + ny * w * 0.44, e[0] - nx * w * 0.44, e[1] - ny * w * 0.44], w * 0.09, color, alpha * 0.5);
}
/** A field filled with strokes side by side that overlap a little. */
export function patch(c: Pen, x: number, y: number, w: number, h: number, color: string, alpha = 0.45, pen = 46, seed = 1, lean = 0): void { const n = Math.max(1, Math.round(h / (pen * 0.86))); for (let i = 0; i < n; i++) { const Y = y + (i + 0.5) * (h / n), a = (rnd(seed + i * 2.3) - 0.5) * pen * 0.7, b = (rnd(seed + i * 4.9) - 0.5) * pen * 0.9; swipe(c, x + a, Y, x + w + b, Y + lean, h / n * 1.14, color, alpha, seed + i); } }
/** A quick ink line that overshoots its corner. */
export const dash = (c: Pen, x: number, y: number, X: number, Y: number, w = 2.4, alpha = 0.85, color = INK): void => { const dx = X - x, dy = Y - y, l = Math.hypot(dx, dy) || 1, o = 7 / l; line(c, [x - dx * o, y - dy * o, (x + X) / 2 + dy * 0.004, (y + Y) / 2 - dx * 0.004, X + dx * o * 1.6, Y + dy * o * 1.6], w, color, alpha); };
