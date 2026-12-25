// Scraperboard: black card, everything visible is a pale line cut out of it. Lines begin at the lit edge and thin out.
export interface Soft { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Soft; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createRadialGradient(x: number, y: number, r: number, X: number, Y: number, R: number): Soft;
}
export type Path = number[];
export const TAU = Math.PI * 2, INK = '#14110f', CREAM = '#efe4cf', DIM = '#8d8475', FIRE = '#ff9b3d', EMBER = '#e2572b', SNOW = '#a9bac6', DEEP = '#241d19';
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
/** One cut of the knife: thick where it begins, nothing where it ends. */
export function cut(c: Pen, x: number, y: number, X: number, Y: number, w: number, color = CREAM): void { const d = Math.hypot(X - x, Y - y) || 1, nx = (-(Y - y) / d) * w * 0.5, ny = ((X - x) / d) * w * 0.5, mx = x + (X - x) * 0.3, my = y + (Y - y) * 0.3; fill(c, [x + nx * 0.6, y + ny * 0.6, mx + nx, my + ny, X, Y, mx - nx, my - ny, x - nx * 0.6, y - ny * 0.6], color); }
/** An outline that is a little uneven, as cut by hand. */
export function line(c: Pen, p: Path, w: number, color = CREAM, closed = false): void { const n = p.length / 2; c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = color; for (let i = 0; i < (closed ? n : n - 1); i++) { const k = ((i + 1) % n) * 2; c.lineWidth = w * (0.75 + 0.5 * rnd(i * 1.7 + p[0])); c.beginPath(); c.moveTo(p[i * 2], p[i * 2 + 1]); c.lineTo(p[k], p[k + 1]); c.stroke(); } }
const reach = (p: Path): number[] => { let a = 1e9, b = 1e9, d = -1e9, e = -1e9; for (let i = 0; i < p.length; i += 2) { a = Math.min(a, p[i]); d = Math.max(d, p[i]); b = Math.min(b, p[i + 1]); e = Math.max(e, p[i + 1]); } return [a, b, d, e]; };
/** Cuts inside an area. tone: how much of it is light, turn: direction in which the cuts run away from the light. */
export function hatch(c: Pen, p: Path, tone: number, turn = 0, color = CREAM, w = 1.5, seed = 1): void {
  const [a, b, d, e] = reach(p), mx = (a + d) / 2, my = (b + e) / 2, ux = Math.cos(turn), uy = Math.sin(turn), half = (Math.abs(ux) * (d - a) + Math.abs(uy) * (e - b)) / 2, wide = (Math.abs(uy) * (d - a) + Math.abs(ux) * (e - b)) / 2, gap = 2.6 + (1 - Math.min(1, tone)) * 6; c.save(); trace(c, p); c.clip();
  for (let v = -wide; v <= wide; v += gap * (0.75 + 0.5 * rnd(v + seed))) { const from = -half + rnd(v * 3 + seed) * half * 0.12, long = half * 2 * Math.min(1.05, tone * (0.65 + 0.75 * rnd(v * 7 + seed))), x = mx + ux * from - uy * v, y = my + uy * from + ux * v; cut(c, x, y, x + ux * long, y + uy * long, w * (0.8 + 0.5 * rnd(v * 5 + seed)), color); } c.restore();
}
export interface Look { t?: number; a?: number; c?: string; o?: number; w?: number; s?: number; oc?: string }
/** One thing on the board: black below, cuts for the light, an outline. */
export function etch(c: Pen, p: Path, l: Look = {}): void { fill(c, p, INK); if (l.t !== 0) hatch(c, p, l.t ?? 0.5, l.a ?? 0, l.c ?? CREAM, l.w ?? 1.5, l.s ?? p[0]); if (l.o !== 0) line(c, p, l.o ?? 1.8, l.oc ?? l.c ?? CREAM, true); }
