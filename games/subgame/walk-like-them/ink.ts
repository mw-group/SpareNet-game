// Ink on rough paper: strokes that swell and run dry, washes that dry darker at the edge, lamplight.
export interface Soft { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Soft; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; quadraticCurveTo(a: number, b: number, x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createRadialGradient(a: number, b: number, r: number, x: number, y: number, s: number): Soft; createLinearGradient(a: number, b: number, x: number, y: number): Soft;
}
export type Path = number[];
export const TAU = Math.PI * 2, INK = '#1f2226', PAPER = '#ece2cc', SLATE = '#66788a', OCHRE = '#a8713a', LAMP = '#f29a3c', PALE = '#f7f0df';
export const wave = (s: number): number => { const v = Math.sin(s * 12.9898) * 43758.5453; return v - Math.floor(v); };
const hex = (s: string): number[] => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16));
export const mix = (a: string, b: string, k: number): string => { const p = hex(a), q = hex(b); return '#' + p.map((v, i) => Math.round(v + (q[i] - v) * Math.max(0, Math.min(1, k))).toString(16).padStart(2, '0')).join(''); };

/** Points on a smooth line through the given ones. */
export function smooth(p: Path, steps = 8, closed = false): Path {
  const n = p.length / 2, at = (i: number, k: number): number => p[(closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i))) * 2 + k], out: number[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) for (let s = 0; s < steps; s++) { const t = s / steps; for (let k = 0; k < 2; k++) { const a = at(i - 1, k), b = at(i, k), c = at(i + 1, k), d = at(i + 2, k); out.push(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); } }
  if (!closed) out.push(p[p.length - 2], p[p.length - 1]); return out;
}
export function fill(c: Pen, p: Path, color: string | Soft, alpha = 1): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); c.fillStyle = color; c.fill(); c.globalAlpha = g; }
export interface Stroke { color?: string; alpha?: number; from?: number; to?: number; dry?: number; straight?: boolean }
/** One stroke of the brush, w wide where it presses most. from, to: share of the width at the ends. dry: how much the end breaks up. */
export function brush(c: Pen, pts: Path, w: number, o: Stroke = {}): void {
  const p = o.straight ? pts : smooth(pts, 9), n = p.length / 2, L: number[] = [], R: number[] = [], seed = pts[0] * 0.13 + pts[1] * 0.71, from = o.from ?? 0.45, to = o.to ?? 0.15, color = o.color ?? INK, alpha = o.alpha ?? 0.94;
  for (let i = 0; i < n; i++) {
    const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), dx = p[b * 2] - p[a * 2], dy = p[b * 2 + 1] - p[a * 2 + 1], l = Math.hypot(dx, dy) || 1, t = i / (n - 1 || 1), body = Math.min(1, t < 0.3 ? from + (1 - from) * (t / 0.3) : to + (1 - to) * ((1 - t) / 0.7)), r = Math.max(0.5, w * 0.5 * body * (0.9 + wave(seed + i * 0.37) * 0.2));
    L.push(p[i * 2] - (dy / l) * r, p[i * 2 + 1] + (dx / l) * r); R.unshift(p[i * 2] + (dy / l) * r, p[i * 2 + 1] - (dx / l) * r);
  }
  fill(c, [...L, ...R], color, alpha);
  if (o.dry) { const m = Math.round(o.dry * 5); for (let k = 0; k < m; k++) { const f = Math.floor(n * (0.45 + wave(seed + k) * 0.4)), g = Math.min(n - 1, f + 3 + Math.floor(wave(seed + k * 3) * n * 0.3)), off = (wave(seed + k * 7) - 0.5) * w * 0.7, q: number[] = []; for (let i = f; i <= g; i++) q.push(p[i * 2] + off * 0.3, p[i * 2 + 1] + off); if (q.length > 3) line(c, q, Math.max(0.7, w * 0.07), PAPER, 0.5); } }
}
export function line(c: Pen, p: Path, w: number, color = INK, alpha = 1): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.strokeStyle = color; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(); c.globalAlpha = g; }
/** Water colour: a few thin layers that do not quite cover each other, and the darker rim where it dried. */
export function wash(c: Pen, pts: Path, color: string, alpha = 0.5, loose = 5, round = true): void {
  for (let k = 0; k < 3; k++) { const q = pts.map((v, i) => v + (wave(i * 1.7 + k * 13 + pts[0]) - 0.5) * loose * (k + 0.4)); fill(c, round ? smooth(q, 7, true) : q, color, alpha * 0.42); }
  const e = round ? smooth(pts, 7, true) : [...pts, pts[0], pts[1]]; line(c, [...e, e[0], e[1]], 1.6, mix(color, INK, 0.35), alpha * 0.34);
}
/** Body colour that covers, with a wash over it: figures must not let the wall shine through. */
export function solid(c: Pen, pts: Path, color: string, round = true): void { fill(c, round ? smooth(pts, 7, true) : pts, color); wash(c, pts, mix(color, INK, 0.22), 0.3, 4, round); }
export const ring = (x: number, y: number, rx: number, ry = rx, n = 20, a0 = 0, a1 = TAU): Path => { const o: number[] = [], full = Math.abs(a1 - a0 - TAU) < 1e-6; for (let i = 0; i <= n - (full ? 1 : 0); i++) { const a = a0 + ((a1 - a0) * i) / n; o.push(x + Math.cos(a) * rx, y + Math.sin(a) * ry); } return o; };
export const box = (x: number, y: number, w: number, h: number): Path => [x, y, x + w, y, x + w, y + h, x, y + h];
/** Soft light. */
export function glow(c: Pen, x: number, y: number, r: number, color: string, alpha = 0.6): void { const g = c.createRadialGradient(x, y, 0, x, y, r); const [a, b, d] = hex(color), at = (k: number): string => `rgba(${a},${b},${d},${(alpha * k).toFixed(3)})`; g.addColorStop(0, at(1)); g.addColorStop(0.35, at(0.55)); g.addColorStop(0.7, at(0.16)); g.addColorStop(1, at(0)); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); }
/** Specks of the brush. */
export function specks(c: Pen, x: number, y: number, w: number, h: number, n: number, color = INK, alpha = 0.3, big = 2.4): void { for (let i = 0; i < n; i++) { const r = 0.5 + wave(i * 5.1 + x) * big; fill(c, ring(x + wave(i * 1.3 + y) * w, y + wave(i * 2.7 + x) * h, r, r, 6), color, alpha * wave(i * 3.3)); } }
