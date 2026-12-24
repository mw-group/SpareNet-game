// A lino cutter: dark blocks with knife-straight, slightly nervous edges, light taken out with a gouge, and one flat colour that never sits quite right below the black.
export interface Pen {
  fillStyle: string; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
}
export const TAU = Math.PI * 2, KEY = '#1f2733', PAPER = '#f5e8cb', OCHRE = '#e0a238', LEAF = '#7a9a45', RED = '#d1492f', IRON = '#5d6f7c', SKIN = '#eec79a';
export type Path = number[];
const wave = (s: number): number => { const v = Math.sin(s * 12.9898) * 43758.5453; return v - Math.floor(v); };

export const oval = (x: number, y: number, r: number, ry = r, n = 18): Path => Array.from({ length: n * 2 }, (_, i) => (i % 2 ? y + Math.sin((TAU * (i - 1)) / 2 / n) * ry : x + Math.cos((TAU * i) / 2 / n) * r));
export const rect = (x: number, y: number, w: number, h: number, cut = 0): Path => (cut ? [x + cut, y, x + w - cut, y, x + w, y + cut, x + w, y + h - cut, x + w - cut, y + h, x + cut, y + h, x, y + h - cut, x, y + cut] : [x, y, x + w, y, x + w, y + h, x, y + h]);
export const move = (p: Path, x: number, y: number, k = 1, ky = k): Path => p.map((v, i) => (i % 2 ? v * ky + y : v * k + x));
export const flip = (p: Path, w: number): Path => { const o: Path = []; for (let i = p.length - 2; i >= 0; i -= 2) o.push(w - p[i], p[i + 1]); return o; };
/** The knife: long edges get a few tiny corners. */
export function jag(p: Path, r = 1.3): Path { const o: Path = [], n = p.length / 2; for (let i = 0; i < n; i++) { const x = p[i * 2], y = p[i * 2 + 1], X = p[((i + 1) % n) * 2], Y = p[((i + 1) % n) * 2 + 1], m = Math.max(1, Math.round(Math.hypot(X - x, Y - y) / 34)); for (let k = 0; k < m; k++) { const t = k / m, s = x * 1.7 + y * 3.1 + k * 5; o.push(x + (X - x) * t + (wave(s) - 0.5) * 2 * r, y + (Y - y) * t + (wave(s + 9) - 0.5) * 2 * r); } } return o; }
export function trace(c: Pen, p: Path): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
export const flat = (c: Pen, p: Path, color: string): void => { trace(c, p); c.fillStyle = color; c.fill(); };
const box = (p: Path): [number, number, number, number] => { let a = 1e9, b = 1e9, x = -1e9, y = -1e9; for (let i = 0; i < p.length; i += 2) { a = Math.min(a, p[i]); x = Math.max(x, p[i]); b = Math.min(b, p[i + 1]); y = Math.max(y, p[i + 1]); } return [a, b, x, y]; };

/** One push of the gouge: starts thin, opens, runs out. */
export function cut(c: Pen, x: number, y: number, X: number, Y: number, w: number, color = PAPER): void { const l = Math.hypot(X - x, Y - y) || 1, a = -(Y - y) / l, b = (X - x) / l, at = (t: number, s: number): number[] => [x + (X - x) * t + a * w * s, y + (Y - y) * t + b * w * s]; flat(c, [x, y, ...at(0.18, 0.42), ...at(0.45, 0.5), ...at(0.8, 0.26), X, Y, ...at(0.8, -0.22), ...at(0.45, -0.5), ...at(0.18, -0.38)], color); }
/** Rows of gouge marks inside a shape. angle in turns, step between rows, len of one push, w its width. */
export function rows(c: Pen, p: Path, angle: number, step: number, len: number, w: number, color = PAPER, thin = 0): void {
  const [x, y, X, Y] = box(p), mx = (x + X) / 2, my = (y + Y) / 2, r = Math.hypot(X - x, Y - y) / 2 + len, ca = Math.cos(angle * TAU), sa = Math.sin(angle * TAU); c.save(); trace(c, p); c.clip(); let n = 0;
  for (let v = -r; v < r; v += step) for (let u = -r + wave(v + 3) * len; u < r; u += len * 1.18) { n++; if (thin && wave(n * 3.7 + v) < thin) continue; const j = (wave(n) - 0.5) * step * 0.35, l = len * (0.72 + wave(n + 40) * 0.36), a = u, b = u + l, q = v + j; cut(c, mx + a * ca - q * sa, my + a * sa + q * ca, mx + b * ca - q * sa, my + b * sa + q * ca, w * (0.7 + wave(n + 7) * 0.6), color); }
  c.restore();
}
/** Rays from a point: the sun, a shine. */
export function rays(c: Pen, x: number, y: number, r: number, R: number, n: number, w: number, color = PAPER, from = 0, to = 1): void { for (let i = 0; i < n; i++) { const a = (from + ((to - from) * (i + 0.5)) / n) * TAU, d = r + wave(i + 5) * (R - r) * 0.16, e = R - wave(i + 11) * (R - r) * 0.3; cut(c, x + Math.cos(a) * d, y + Math.sin(a) * d, x + Math.cos(a) * e, y + Math.sin(a) * e, w, color); } }
/** The colour plate: flat, moved a little, with specks where the paper did not take. */
export function tint(c: Pen, p: Path, color: string, dx = 3, dy = 2): void { const q = move(p, dx, dy); flat(c, q, color); const [x, y, X, Y] = box(q), n = Math.min(50, Math.round(((X - x) * (Y - y)) / 1300)); c.save(); trace(c, q); c.clip(); c.globalAlpha = 0.35; for (let i = 0; i < n; i++) { c.fillStyle = PAPER; const s = 1 + wave(i * 3) * 1.8; c.fillRect(x + wave(i * 7 + x) * (X - x), y + wave(i * 5 + y) * (Y - y), s, s); } c.restore(); }
export function edge(c: Pen, w: number, p: Path, color = KEY, r = 1.1): void { trace(c, jag(p, r)); c.strokeStyle = color; c.lineWidth = w; c.lineJoin = 'miter'; c.stroke(); }
/** Colour and black line in one. */
export function print(c: Pen, p: Path, color: string, w = 5): void { tint(c, p, color); edge(c, w, p); }
export const black = (c: Pen, p: Path, r = 1.3): void => flat(c, jag(p, r), KEY);
/** An open line of the knife. */
export function stroke(c: Pen, w: number, p: Path, color = KEY): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.strokeStyle = color; c.lineWidth = w; c.lineJoin = 'miter'; c.lineCap = 'butt'; c.stroke(); }
