// Snow night: seven sheets of mist from indigo to milk, everything near is a dark cut-out, and one red rope.
export interface Soft { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Soft; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createRadialGradient(x: number, y: number, r: number, X: number, Y: number, R: number): Soft; createLinearGradient(x: number, y: number, X: number, Y: number): Soft;
}
export type Path = number[];
export const TAU = Math.PI * 2, MIST = ['#0f1730', '#1b2748', '#314267', '#506488', '#7d8fae', '#b1bed1', '#e6ebf0'], INK = MIST[0], DEEP = '#080c1b', MILK = '#f1f3f2', RED = '#cf3340', DARKRED = '#8c1f2e', LAMP = '#fff0cf';
export const rnd = (s: number): number => { const v = Math.sin(s * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); };
export function smooth(p: Path, steps = 6, closed = true): Path {
  const n = p.length / 2, at = (i: number, k: number): number => p[(closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i))) * 2 + k], out: number[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) for (let s = 0; s < steps; s++) { const t = s / steps; for (let k = 0; k < 2; k++) { const a = at(i - 1, k), b = at(i, k), c = at(i + 1, k), d = at(i + 2, k); out.push(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); } }
  if (!closed) out.push(p[p.length - 2], p[p.length - 1]); return out;
}
export const ring = (x: number, y: number, rx: number, ry = rx, n = 24, a0 = 0, a1 = TAU): Path => { const o: number[] = [], full = Math.abs(a1 - a0 - TAU) < 1e-6; for (let i = 0; i <= n - (full ? 1 : 0); i++) { const a = a0 + ((a1 - a0) * i) / n; o.push(x + Math.cos(a) * rx, y + Math.sin(a) * ry); } return o; };
export const box = (x: number, y: number, w: number, h: number): Path => [x, y, x + w, y, x + w, y + h, x, y + h];
export function trace(c: Pen, p: Path): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
export function fill(c: Pen, p: Path, color: string | Soft, alpha = 1): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; trace(c, p); c.fillStyle = color; c.fill(); c.globalAlpha = g; }
export function line(c: Pen, p: Path, w: number, color: string, soft = 1, closed = false): void { const g = c.globalAlpha; c.globalAlpha = g * soft; c.strokeStyle = color; c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = w; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); if (closed) c.closePath(); c.stroke(); c.globalAlpha = g; }
/** Colour that runs from the top to the bottom. */
export const fall = (c: Pen, y: number, Y: number, stops: [number, string][]): Soft => { const g = c.createLinearGradient(0, y, 0, Y); for (const [t, s] of stops) g.addColorStop(t, s); return g; };
export const glow = (c: Pen, x: number, y: number, r: number, color: string, alpha = 1): void => { const g = c.createRadialGradient(x, y, 0, x, y, r), hex = (a: number): string => color + Math.round(a * 255).toString(16).padStart(2, '0'); g.addColorStop(0, hex(alpha)); g.addColorStop(0.45, hex(alpha * 0.42)); g.addColorStop(1, hex(0)); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); };
/** A ridge of rock or hills from the left to the right edge, open towards the bottom (down) or the top. */
export function ridge(w: number, y: number, high: number, seed: number, edge: number, down = true, n = 16): Path { const p: number[] = []; for (let i = -1; i <= n + 1; i++) p.push((i / n) * w, y + (rnd(i * 1.7 + seed) - 0.5) * high); const s = smooth(p, 5, false); s.push(w + 200, edge, -200, edge); void down; return s; }
/** Straight-cut rock: like smooth, but with corners, as salt breaks. */
export const crag = (x: number, y: number, w: number, h: number, seed: number, n = 9): Path => { const p: number[] = [x - w / 2, y]; for (let i = 0; i <= n; i++) { const u = i / n, k = Math.sin(u * Math.PI) ** 0.6; p.push(x + (u - 0.5) * w * (1 - 0.12 * k) + (rnd(i + seed) - 0.5) * w * 0.12, y - h * k * (0.82 + rnd(i * 3 + seed) * 0.26)); } p.push(x + w / 2, y); return p; };
/** Small grains of salt on a surface. */
export function grains(c: Pen, x: number, y: number, w: number, h: number, n: number, color: string, alpha: number, seed: number, size = 3): void { const g = c.globalAlpha; c.fillStyle = color; for (let i = 0; i < n; i++) { c.globalAlpha = g * alpha * (0.3 + 0.7 * rnd(i * 5.1 + seed)); const s = size * (0.5 + rnd(i * 2.3 + seed)); c.fillRect(x + rnd(i * 1.31 + seed) * w, y + rnd(i * 2.17 + seed * 3) * h, s, s * 0.6); } c.globalAlpha = g; }
