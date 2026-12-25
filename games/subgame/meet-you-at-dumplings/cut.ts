// Window flowers: red paper, sharp scissors, and the holes tell the story.
export interface Soft { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Soft; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createLinearGradient(x: number, y: number, X: number, Y: number): Soft;
}
export type Path = number[];
export const TAU = Math.PI * 2;
export const RED = '#c9252c', WINE = '#8c1420', RICE = '#fbf1dc', SNOW = '#c3dbe8', NIGHT = '#254462', GOLD = '#efb94a', INK = '#4a1117';
export const rnd = (s: number): number => { const v = Math.sin(s * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); };
export function smooth(p: Path, steps = 6, closed = true): Path {
  const n = p.length / 2, at = (i: number, k: number): number => p[(closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i))) * 2 + k], out: number[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) for (let s = 0; s < steps; s++) { const t = s / steps; for (let k = 0; k < 2; k++) { const a = at(i - 1, k), b = at(i, k), c = at(i + 1, k), d = at(i + 2, k); out.push(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); } }
  if (!closed) out.push(p[p.length - 2], p[p.length - 1]); return out;
}
export const ring = (x: number, y: number, rx: number, ry = rx, n = 24, a0 = 0, a1 = TAU): Path => { const o: number[] = [], full = Math.abs(a1 - a0 - TAU) < 1e-6; for (let i = 0; i <= n - (full ? 1 : 0); i++) { const a = a0 + ((a1 - a0) * i) / n; o.push(x + Math.cos(a) * rx, y + Math.sin(a) * ry); } return o; };
export const box = (x: number, y: number, w: number, h: number): Path => [x, y, x + w, y, x + w, y + h, x, y + h];
export const soft = (x: number, y: number, w: number, h: number, r: number): Path => { const o: number[] = [], c = [[x + w - r, y + r, -1], [x + w - r, y + h - r, 0], [x + r, y + h - r, 1], [x + r, y + r, 2]]; for (const [cx, cy, q] of c) for (let i = 0; i <= 5; i++) { const a = ((q + i / 5) * Math.PI) / 2; o.push(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } return o; };
export function limb(p: Path, w: number, w2 = w): Path {
  const n = p.length / 2, a: number[] = [], b: number[] = []; for (let i = 0; i < n; i++) { const i0 = Math.max(0, i - 1), i1 = Math.min(n - 1, i + 1), dx = p[i1 * 2] - p[i0 * 2], dy = p[i1 * 2 + 1] - p[i0 * 2 + 1], l = Math.hypot(dx, dy) || 1, r = (w + ((w2 - w) * i) / (n - 1)) / 2; a.push(p[i * 2] - (dy / l) * r, p[i * 2 + 1] + (dx / l) * r); b.unshift(p[i * 2] + (dy / l) * r, p[i * 2 + 1] - (dx / l) * r); }
  return [...a, ...b];
}
export function trace(c: Pen, p: Path): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
export function fill(c: Pen, p: Path, color: string | Soft, alpha = 1): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; trace(c, p); c.fillStyle = color; c.fill(); c.globalAlpha = g; }
export function line(c: Pen, p: Path, w: number, color: string, alpha = 1, closed = false): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; c.strokeStyle = color; c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = w; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); if (closed) c.closePath(); c.stroke(); c.globalAlpha = g; }

/** A sheet of paper that lies on another one: a soft shadow, then the paper. */
export function sheet(c: Pen, p: Path, color: string, up = 4): void { const s = p.map((v, i) => v + (i % 2 ? up : up * 0.5)); fill(c, s, INK, 0.16); line(c, s, 3, INK, 0.08, true); fill(c, p, color); }
/** The crescent, the first cut every child learns. turn: where its back points. */
export const moon = (x: number, y: number, r: number, turn = 0, fat = 0.55): Path => { const o: number[] = [], a0 = turn - 1.25, a1 = turn + 1.25, n = 8; for (let i = 0; i <= n; i++) { const a = a0 + ((a1 - a0) * i) / n; o.push(x + Math.cos(a) * r, y + Math.sin(a) * r); } for (let i = n; i >= 0; i--) { const u = i / n, a = a0 + (a1 - a0) * u, k = r * (1 - fat * Math.sin(u * Math.PI)); o.push(x + Math.cos(a) * k, y + Math.sin(a) * k); } return o; };
/** A drop, pointed at the start and round at the end. */
export const drop = (x: number, y: number, l: number, w: number, turn: number): Path => { const c = Math.cos(turn), s = Math.sin(turn), q = [0, 0, l * 0.45, w * 0.42, l * 0.8, w * 0.42, l, 0, l * 0.8, -w * 0.42, l * 0.45, -w * 0.42], p = smooth(q, 4), o: number[] = []; for (let i = 0; i < p.length; i += 2) o.push(x + p[i] * c - p[i + 1] * s, y + p[i] * s + p[i + 1] * c); return o; };
/** A row of saw teeth between two points; h > 0 points to the left of the way. */
export function teeth(c: Pen, x: number, y: number, X: number, Y: number, n: number, h: number, color: string): void { const dx = (X - x) / n, dy = (Y - y) / n, l = Math.hypot(dx, dy), nx = (dy / l) * h, ny = (-dx / l) * h; for (let i = 0; i < n; i++) fill(c, [x + dx * (i + 0.12), y + dy * (i + 0.12), x + dx * (i + 0.5) + nx, y + dy * (i + 0.5) + ny, x + dx * (i + 0.88), y + dy * (i + 0.88)], color); }
export function bloom(c: Pen, x: number, y: number, r: number, n: number, color: string, turn = 0, inner = 0.28): void { for (let i = 0; i < n; i++) { const a = turn + (i / n) * TAU; fill(c, drop(x + Math.cos(a) * r * inner, y + Math.sin(a) * r * inner, r * (1 - inner), (r * 4.4) / n, a), color); } fill(c, ring(x, y, r * inner * 0.55, r * inner * 0.55, 12), color); }
/** A disc with a wavy rim. */
export const wavy = (x: number, y: number, r: number, n: number, d: number, turn = 0): Path => { const o: number[] = [], m = n * 8; for (let i = 0; i < m; i++) { const a = (i / m) * TAU, k = r + d * Math.abs(Math.sin((a * n) / 2 + turn)); o.push(x + Math.cos(a) * k, y + Math.sin(a) * k); } return o; };
/** A snow flake cut out of folded paper. */
export function flake(c: Pen, x: number, y: number, r: number, color: string, alpha = 1, turn = 0): void { for (let i = 0; i < 6; i++) { const a = turn + (i / 6) * TAU, u = Math.cos(a), v = Math.sin(a); line(c, [x, y, x + u * r, y + v * r], r * 0.1, color, alpha); for (const k of [0.45, 0.72]) for (const s of [-1, 1]) { const b = a + s * 0.95; line(c, [x + u * r * k, y + v * r * k, x + u * r * k + Math.cos(b) * r * 0.26, y + v * r * k + Math.sin(b) * r * 0.26], r * 0.085, color, alpha); } } fill(c, ring(x, y, r * 0.14, r * 0.14, 6, turn), color, alpha); }
/** Clouds as lucky curls. */
export function curl(c: Pen, x: number, y: number, r: number, color: string, w: number, flip = 1): void { const o: number[] = []; for (let i = 0; i <= 22; i++) { const a = (i / 22) * TAU * 1.25, k = r * (1 - i / 28); o.push(x + Math.cos(a) * k * flip, y - Math.sin(a) * k); } line(c, o, w, color); }
export const inside = (c: Pen, p: Path, fn: () => void): void => { c.save(); trace(c, p); c.clip(); fn(); c.restore(); };
