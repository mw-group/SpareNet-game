// Two-colour stencil print: flat areas of one ink that sit a little beside their lines, dots for half tones, small specks where the paper shows through.
export interface Soft { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Soft; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
}
export type Path = number[];
export const TAU = Math.PI * 2, PAPER = '#f5ecd9', WHITE = '#fffaf0', BLUE = '#22357e', RED = '#ff4a55', BOTH = '#5b1c4d', PALE = '#aebbdc', PINK = '#ffb8ae', DEEP = '#17245a';
export const wave = (s: number): number => { const v = Math.sin(s * 12.9898) * 43758.5453; return v - Math.floor(v); };
export function smooth(p: Path, steps = 6, closed = true): Path {
  const n = p.length / 2, at = (i: number, k: number): number => p[(closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i))) * 2 + k], out: number[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) for (let s = 0; s < steps; s++) { const t = s / steps; for (let k = 0; k < 2; k++) { const a = at(i - 1, k), b = at(i, k), c = at(i + 1, k), d = at(i + 2, k); out.push(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); } }
  if (!closed) out.push(p[p.length - 2], p[p.length - 1]); return out;
}
export const ring = (x: number, y: number, rx: number, ry = rx, n = 24, a0 = 0, a1 = TAU): Path => { const o: number[] = [], full = Math.abs(a1 - a0 - TAU) < 1e-6; for (let i = 0; i <= n - (full ? 1 : 0); i++) { const a = a0 + ((a1 - a0) * i) / n; o.push(x + Math.cos(a) * rx, y + Math.sin(a) * ry); } return o; };
export const box = (x: number, y: number, w: number, h: number): Path => [x, y, x + w, y, x + w, y + h, x, y + h];
export const round = (x: number, y: number, w: number, h: number, r: number): Path => [...ring(x + w - r, y + r, r, r, 5, -Math.PI / 2, 0), ...ring(x + w - r, y + h - r, r, r, 5, 0, Math.PI / 2), ...ring(x + r, y + h - r, r, r, 5, Math.PI / 2, Math.PI), ...ring(x + r, y + r, r, r, 5, Math.PI, Math.PI * 1.5)];
function trace(c: Pen, p: Path, x = 0, y = 0): void { c.beginPath(); c.moveTo(p[0] + x, p[1] + y); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i] + x, p[i + 1] + y); c.closePath(); }
export function fill(c: Pen, p: Path, color: string, alpha = 1, x = 0, y = 0): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; trace(c, p, x, y); c.fillStyle = color; c.fill(); c.globalAlpha = g; }
export function line(c: Pen, p: Path, w: number, color = BLUE, closed = false): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); if (closed) c.closePath(); c.strokeStyle = color; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(); }
const reach = (p: Path): number[] => { let a = 1e9, b = 1e9, d = -1e9, e = -1e9; for (let i = 0; i < p.length; i += 2) { a = Math.min(a, p[i]); d = Math.max(d, p[i]); b = Math.min(b, p[i + 1]); e = Math.max(e, p[i + 1]); } return [a, b, d, e]; };
/** Half tone inside an area: dots that grow from r0 at the top to r1 at the bottom. */
export function dots(c: Pen, p: Path, color: string, step = 8, r0 = 1, r1 = 3.4, turn = 0.5, side = false): void {
  const [a, b, d, e] = reach(p), mx = (a + d) / 2, my = (b + e) / 2, R = Math.hypot(d - a, e - b) / 2 + step, k = Math.cos(turn), s = Math.sin(turn); c.save(); trace(c, p); c.clip(); c.fillStyle = color;
  for (let u = -R; u <= R; u += step) for (let v = -R; v <= R; v += step) { const x = mx + u * k - v * s, y = my + u * s + v * k; if (x < a - step || x > d + step || y < b - step || y > e + step) continue; const q = side ? (x - a) / (d - a || 1) : (y - b) / (e - b || 1), r = r0 + (r1 - r0) * Math.max(0, Math.min(1, q)); if (r < 0.5) continue; const o = ring(x, y, r, r, r > 5 ? 14 : 8); trace(c, o); c.fill(); } c.restore();
}
/** Specks where the ink did not take. */
export function specks(c: Pen, p: Path, color = PAPER, much = 1, seed = 1): void { const [a, b, d, e] = reach(p), n = Math.round((((d - a) * (e - b)) / 900) * much); c.save(); trace(c, p); c.clip(); for (let i = 0; i < n; i++) fill(c, ring(a + wave(seed + i * 1.7) * (d - a), b + wave(seed + i * 2.3) * (e - b), 0.5 + wave(i * 3.1) * 1.1, 0.5 + wave(i * 4.7) * 0.9, 5), color, 0.55); c.restore(); }
export interface Look { f?: string; d?: [string, number, number, number]; o?: number; ink?: string; off?: number; side?: boolean; grain?: number }
/** One printed thing: white below, the flat ink beside its line, dots, line. */
export function shape(c: Pen, p: Path, l: Look): void { const o = l.off ?? 3; if (l.f) { if (l.o) fill(c, p, WHITE); fill(c, p, l.f, 1, l.f === WHITE ? 0 : o, l.f === WHITE ? 0 : o * 0.6); if (l.grain !== 0 && l.f !== WHITE) specks(c, p, PAPER, l.grain ?? 1, p.length + p[0]); } if (l.d) dots(c, p, l.d[0], l.d[1], l.d[2], l.d[3], 0.5, l.side); if (l.o) line(c, p, l.o, l.ink ?? BLUE, true); }
