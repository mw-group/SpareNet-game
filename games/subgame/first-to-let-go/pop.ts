// A thick brush and a few flat inks, like a cheap comic: every shape is one colour with a dark line round it and a corner of printed dots.
export interface Grad { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Grad; strokeStyle: string | Grad; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; quadraticCurveTo(a: number, b: number, x: number, y: number): void; arc(x: number, y: number, r: number, a: number, b: number, back?: boolean): void; ellipse(x: number, y: number, a: number, b: number, turn: number, from: number, to: number): void;
  fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
}
export const INK = '#1d2150', TAU = Math.PI * 2;
/** A shape: how to trace it, and the box it lies in. */
export interface Shape { path: (c: Pen) => void; box: [number, number, number, number] }

export const circ = (x: number, y: number, r: number, ry = r, turn = 0): Shape => ({ path: (c) => { c.beginPath(); c.ellipse(x, y, r, ry, turn, 0, TAU); c.closePath(); }, box: [x - Math.max(r, ry), y - Math.max(r, ry), x + Math.max(r, ry), y + Math.max(r, ry)] });
export const slab = (x: number, y: number, w: number, h: number, r: number): Shape => ({ path: (c) => { const q = Math.min(r, w / 2, h / 2); c.beginPath(); c.moveTo(x + q, y); c.lineTo(x + w - q, y); c.quadraticCurveTo(x + w, y, x + w, y + q); c.lineTo(x + w, y + h - q); c.quadraticCurveTo(x + w, y + h, x + w - q, y + h); c.lineTo(x + q, y + h); c.quadraticCurveTo(x, y + h, x, y + h - q); c.lineTo(x, y + q); c.quadraticCurveTo(x, y, x + q, y); c.closePath(); }, box: [x, y, x + w, y + h] });
const boxOf = (p: number[]): [number, number, number, number] => { const x = p.filter((_, i) => i % 2 === 0), y = p.filter((_, i) => i % 2); return [Math.min(...x), Math.min(...y), Math.max(...x), Math.max(...y)]; };
export const poly = (...p: number[]): Shape => ({ path: (c) => { c.beginPath(); for (let i = 0; i < p.length; i += 2) if (i) c.lineTo(p[i], p[i + 1]); else c.moveTo(p[0], p[1]); c.closePath(); }, box: boxOf(p) });
/** A soft closed shape: the points pull, the line goes through the middles between them. */
export const blob = (...p: number[]): Shape => ({ path: (c) => { const n = p.length / 2, x = (i: number): number => p[(i % n) * 2], y = (i: number): number => p[(i % n) * 2 + 1]; c.beginPath(); c.moveTo((x(n - 1) + x(0)) / 2, (y(n - 1) + y(0)) / 2); for (let i = 0; i < n; i++) c.quadraticCurveTo(x(i), y(i), (x(i) + x(i + 1)) / 2, (y(i) + y(i + 1)) / 2); c.closePath(); }, box: boxOf(p) });

export interface Ink { w?: number; dots?: string; from?: number; light?: string; line?: string }
/** Fills, prints dots into the lower right, draws the line. */
export function ink(c: Pen, s: Shape, color: string, o: Ink = {}): void {
  const { w = 5, dots, from = 0.55, light, line = INK } = o, [x0, y0, x1, y1] = s.box; c.lineJoin = 'round'; c.lineCap = 'round'; s.path(c); c.fillStyle = color; c.fill();
  if (dots || light) {
    c.save(); s.path(c); c.clip(); const step = 9, bw = x1 - x0, bh = y1 - y0;
    if (light) { c.fillStyle = light; c.beginPath(); c.ellipse(x0 + bw * 0.3, y0 + bh * 0.16, bw * 0.24, bh * 0.07, -0.25, 0, TAU); c.closePath(); c.fill(); }
    if (dots) { c.fillStyle = dots; for (let j = 0; y0 + j * step < y1 + step; j++) for (let i = 0; x0 + i * step < x1 + step; i++) { const x = x0 + (i + (j % 2) * 0.5) * step, y = y0 + j * step, k = ((x - x0) / bw) * 0.45 + ((y - y0) / bh) * 0.65 - from; if (k > 0.02) { c.beginPath(); c.arc(x, y, Math.min(5.4, 1.2 + k * 9), 0, TAU); c.closePath(); c.fill(); } } }
    c.restore();
  }
  if (w) { s.path(c); c.strokeStyle = line; c.lineWidth = w; c.stroke(); }
}
/** A free line. */
export function line(c: Pen, w: number, color: string, ...p: number[]): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.strokeStyle = color; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(); }
export function bow(c: Pen, w: number, color: string, x: number, y: number, a: number, b: number, X: number, Y: number): void { c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(a, b, X, Y); c.strokeStyle = color; c.lineWidth = w; c.lineCap = 'round'; c.stroke(); }
export const flat = (c: Pen, s: Shape, color: string): void => { s.path(c); c.fillStyle = color; c.fill(); };
