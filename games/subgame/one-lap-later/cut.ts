// Scissors and paper: every picture of the game is cut from sheets with a slightly uneven edge, a grain, a light rim and a shadow under it.
export interface Grad { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Grad; strokeStyle: string | Grad; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; arc(x: number, y: number, r: number, a: number, b: number, back?: boolean): void;
  fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createLinearGradient(a: number, b: number, c: number, d: number): Grad; createRadialGradient(a: number, b: number, c: number, d: number, e: number, f: number): Grad;
}
export type Pts = [number, number][];
export const TAU = Math.PI * 2;

let seed = 7;
export const sow = (n: number): void => { seed = n * 7919 + 13; };
export const rnd = (): number => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return (seed >>> 8) / 2 ** 24; };
/** A colour towards cream (k > 0) or towards the night (k < 0). */
export function mix(color: string, k: number): string { const n = parseInt(color.slice(1, 7), 16), to = k > 0 ? [255, 244, 220] : [20, 24, 58], m = Math.abs(k); return '#' + [n >> 16, (n >> 8) & 255, n & 255].map((v, i) => Math.round(v + (to[i] - v) * m).toString(16).padStart(2, '0')).join(''); }

// ───────── Shapes: closed lines of points ─────────

export function oval(x: number, y: number, rx: number, ry = rx, turn = 0, from = 0, to = TAU): Pts {
  const n = Math.max(10, Math.ceil((Math.max(rx, ry) * (to - from)) / 5)), out: Pts = [], c = Math.cos(turn), s = Math.sin(turn);
  for (let i = 0; i < n + (to - from < TAU ? 1 : 0); i++) { const a = from + ((to - from) * i) / n, u = Math.cos(a) * rx, v = Math.sin(a) * ry; out.push([x + u * c - v * s, y + u * s + v * c]); }
  return out;
}
/** Straight cuts from corner to corner. */
export function poly(...p: number[]): Pts {
  const out: Pts = []; for (let i = 0; i < p.length; i += 2) { const x = p[i], y = p[i + 1], X = p[(i + 2) % p.length], Y = p[(i + 3) % p.length], n = Math.max(1, Math.round(Math.hypot(X - x, Y - y) / 6)); for (let k = 0; k < n; k++) out.push([x + ((X - x) * k) / n, y + ((Y - y) * k) / n]); }
  return out;
}
/** A soft closed curve through the points. */
export function soft(...p: number[]): Pts {
  const n = p.length / 2, at = (i: number): [number, number] => [p[((i + n) % n) * 2], p[((i + n) % n) * 2 + 1]], out: Pts = [];
  for (let i = 0; i < n; i++) { const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)], m = Math.max(3, Math.round(Math.hypot(c[0] - b[0], c[1] - b[1]) / 5)); for (let k = 0; k < m; k++) { const t = k / m, f = (q: number): number => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3); out.push([f(0), f(1)]); } }
  return out;
}
export function slab(x: number, y: number, w: number, h: number, r: number): Pts { const q = (cx: number, cy: number, a: number): Pts => oval(cx, cy, r, r, 0, a, a + Math.PI / 2); return [...poly(x + r, y, x + w - r, y).slice(0, -1), ...q(x + w - r, y + r, -Math.PI / 2), ...q(x + w - r, y + h - r, 0), ...q(x + r, y + h - r, Math.PI / 2), ...q(x + r, y + r, Math.PI)]; }
/** A long strip, thick at the start and thin at the end. */
export function strip(a: number, b: number, ...p: number[]): Pts { const n = p.length / 2, l: number[] = [], r: number[] = []; for (let i = 0; i < n; i++) { const j = Math.min(n - 1, i + 1), k = Math.max(0, i - 1), dx = p[j * 2] - p[k * 2], dy = p[j * 2 + 1] - p[k * 2 + 1], d = Math.hypot(dx, dy) || 1, w = (a + ((b - a) * i) / (n - 1)) / 2; l.push(p[i * 2] - (dy / d) * w, p[i * 2 + 1] + (dx / d) * w); r.unshift(p[i * 2 + 1] - (dx / d) * w); r.unshift(p[i * 2] + (dy / d) * w); } return soft(...l, ...r); }

function trace(c: Pen, p: Pts): void { c.beginPath(); p.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); }

export interface Cut { lift?: number; rim?: number; grain?: number; tone?: number; rough?: number }
/** Cuts the shape out of a sheet and lays it down. `lift` is how far it stands off what is under it. */
export function cut(c: Pen, shape: Pts, color: string, o: Cut = {}): void {
  const { lift = 4, rim = 0.3, grain = 1, tone = 0.14, rough = 0.7 } = o, p: Pts = shape.map(([x, y]) => [x + (rnd() - 0.5) * rough * 2, y + (rnd() - 0.5) * rough * 2]);
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const [x, y] of p) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  c.lineJoin = 'round'; c.lineCap = 'round';
  if (lift) { c.save(); c.translate(0, lift * 0.75); c.fillStyle = c.strokeStyle = '#0a0d2a'; for (const [w, a] of [[lift * 1.7, 0.1], [lift * 0.9, 0.14], [0.01, 0.22]]) { c.globalAlpha = a; trace(c, p); c.fill(); if (w > 0.1) { c.lineWidth = w; c.stroke(); } } c.restore(); }
  const g = c.createLinearGradient(x0, y0, x0 + (x1 - x0) * 0.35, y1); g.addColorStop(0, mix(color, tone)); g.addColorStop(0.6, color); g.addColorStop(1, mix(color, -tone));
  trace(c, p); c.fillStyle = g; c.fill();
  c.save(); trace(c, p); c.clip();
  // Fibres in the paper.
  const n = Math.min(5200, ((x1 - x0) * (y1 - y0) * grain) / 46); c.lineWidth = 0.9;
  for (let k = 0; k < 2; k++) { c.strokeStyle = k ? '#fff6e0' : '#141a3c'; c.globalAlpha = k ? 0.13 : 0.1; c.beginPath(); for (let i = 0; i < n / 2; i++) { const x = x0 + rnd() * (x1 - x0), y = y0 + rnd() * (y1 - y0), a = rnd() * TAU, l = 1 + rnd() * 3.4; c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); } c.stroke(); }
  // The cut edge catches the light from above and is dark below.
  if (rim) { c.lineWidth = 2.6; c.globalAlpha = rim; c.strokeStyle = '#fff6e0'; c.translate(0, 1.2); trace(c, p); c.stroke(); c.globalAlpha = rim * 0.5; c.strokeStyle = '#141a3c'; c.translate(0, -2.6); trace(c, p); c.stroke(); }
  c.restore();
}
/** A thin line of ink on paper. */
export function line(c: Pen, w: number, color: string, ...p: number[]): void { c.lineWidth = w; c.strokeStyle = color; c.lineCap = 'round'; c.lineJoin = 'round'; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.stroke(); }
export function dot(c: Pen, x: number, y: number, r: number, color: string): void { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fillStyle = color; c.fill(); }
export function glow(c: Pen, x: number, y: number, r: number, color: string, a = 'aa'): void { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, color + a); g.addColorStop(0.5, color + '44'); g.addColorStop(1, color + '00'); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); }
export function star(x: number, y: number, r: number, inner = 0.45, n = 5, turn = -Math.PI / 2): Pts { const p: number[] = []; for (let i = 0; i < n * 2; i++) { const a = turn + (i * Math.PI) / n, q = i % 2 ? r * inner : r; p.push(x + Math.cos(a) * q, y + Math.sin(a) * q); } return poly(...p); }
