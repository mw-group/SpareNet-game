// Cut cloth instead of paint: every shape is a piece of felt, twill, herringbone, velvet or check with a raw light edge, a shadow under it and a running stitch round it.
export interface Grad { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Grad; strokeStyle: string | Grad; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; quadraticCurveTo(a: number, b: number, x: number, y: number): void; arc(x: number, y: number, r: number, a: number, b: number, back?: boolean): void; ellipse(x: number, y: number, a: number, b: number, turn: number, from: number, to: number): void;
  fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void; createLinearGradient(a: number, b: number, x: number, y: number): Grad;
}
export const TAU = Math.PI * 2;
/** A closed outline as x, y, x, y … */
export type Cut = number[];

/** Rounds the corners off a rough outline. */
export function soft(p: Cut, times = 2): Cut { for (let k = 0; k < times; k++) { const q: Cut = [], n = p.length / 2; for (let i = 0; i < n; i++) { const x = p[i * 2], y = p[i * 2 + 1], X = p[((i + 1) % n) * 2], Y = p[((i + 1) % n) * 2 + 1]; q.push(x * 0.78 + X * 0.22, y * 0.78 + Y * 0.22, x * 0.22 + X * 0.78, y * 0.22 + Y * 0.78); } p = q; } return p; }
export const oval = (x: number, y: number, r: number, ry = r, n = 28): Cut => Array.from({ length: n * 2 }, (_, i) => (i % 2 ? y + Math.sin((TAU * (i - 1)) / 2 / n) * ry : x + Math.cos((TAU * i) / 2 / n) * r));
export function patch(x: number, y: number, w: number, h: number, r: number): Cut { const o: Cut = [], q = Math.min(r, w / 2, h / 2); [[x + w - q, y + q, -0.25], [x + w - q, y + h - q, 0], [x + q, y + h - q, 0.25], [x + q, y + q, 0.5]].forEach(([a, b, s]) => { for (let i = 0; i <= 5; i++) { const t = (s + i / 20) * TAU; o.push(a + Math.cos(t) * q, b + Math.sin(t) * q); } }); return o; }
export const flip = (p: Cut, w: number): Cut => { const o: Cut = []; for (let i = p.length - 2; i >= 0; i -= 2) o.push(w - p[i], p[i + 1]); return o; };
export const move = (p: Cut, x: number, y: number, k = 1): Cut => p.map((v, i) => v * k + (i % 2 ? y : x));
export function box(p: Cut): [number, number, number, number] { let a = 1e9, b = 1e9, x = -1e9, y = -1e9; for (let i = 0; i < p.length; i += 2) { a = Math.min(a, p[i]); x = Math.max(x, p[i]); b = Math.min(b, p[i + 1]); y = Math.max(y, p[i + 1]); } return [a, b, x, y]; }
export function trace(c: Pen, p: Cut): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
export function thread(c: Pen, w: number, color: string, ...p: number[]): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.strokeStyle = color; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(); }
export function bend(c: Pen, w: number, color: string, x: number, y: number, a: number, b: number, X: number, Y: number): void { c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(a, b, X, Y); c.strokeStyle = color; c.lineWidth = w; c.lineCap = 'round'; c.stroke(); }
/** The same outline a little further in. */
export function inset(p: Cut, d: number): Cut { let area = 0; const n = p.length / 2, g = (i: number): [number, number] => [p[((i + n) % n) * 2], p[((i + n) % n) * 2 + 1]]; for (let i = 0; i < n; i++) { const [x, y] = g(i), [X, Y] = g(i + 1); area += x * Y - X * y; } const s = area > 0 ? 1 : -1, o: Cut = []; for (let i = 0; i < n; i++) { const [a, b] = g(i - 1), [x, y] = g(i), [X, Y] = g(i + 1), l = Math.hypot(X - a, Y - b) || 1; o.push(x - ((Y - b) / l) * d * s, y + ((X - a) / l) * d * s); } return o; }
/** A running stitch: thread goes under and over. */
export function stitch(c: Pen, p: Cut, color: string, w = 2, on = 7, off = 5, closed = true): void {
  const n = p.length / 2; let run = 0, down = true; c.strokeStyle = color; c.lineWidth = w; c.lineCap = 'round'; c.beginPath(); c.moveTo(p[0], p[1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) { let x = p[i * 2], y = p[i * 2 + 1]; const X = p[((i + 1) % n) * 2], Y = p[((i + 1) % n) * 2 + 1]; let l = Math.hypot(X - x, Y - y); while (l > 0.01) { const step = Math.min(l, (down ? on : off) - run), k = step / l; x += (X - x) * k; y += (Y - y) * k; if (down) c.lineTo(x, y); else c.moveTo(x, y); l -= step; run += step; if (run >= (down ? on : off) - 0.001) { run = 0; down = !down; } } } c.stroke();
}
const chance = (seed: number) => (): number => { seed = (seed * 16807 + 11) % 2147483647; return (seed & 0xffff) / 65536; };

export type Weave = 'felt' | 'twill' | 'herring' | 'velvet' | 'check' | 'cord' | 'linen';
/** Threads over the clipped area. `a` is the darker, `b` the lighter thread. */
function weave(c: Pen, kind: Weave, [x, y, X, Y]: [number, number, number, number], a: string, b: string, k = 1): void {
  const w = X - x, h = Y - y; c.lineCap = 'round';
  if (kind === 'felt') { const r = chance(Math.round(w * 7 + h * 3 + x + 5)), n = Math.min(2600, (w * h) / 60 / k); for (const col of [a, b]) { c.strokeStyle = col; c.lineWidth = 1; c.globalAlpha = 0.34; c.beginPath(); for (let i = 0; i < n / 2; i++) { const px = x + r() * w, py = y + r() * h, t = r() * TAU, l = 2 + r() * 5; c.moveTo(px, py); c.lineTo(px + Math.cos(t) * l, py + Math.sin(t) * l); } c.stroke(); } c.globalAlpha = 1; return; }
  if (kind === 'twill') { for (const [col, d, lw] of [[a, 0, 2.6], [b, 3.4, 1.4]] as const) { c.strokeStyle = col; c.lineWidth = lw * k; c.beginPath(); for (let i = -h; i < w; i += 8.5 * k) { c.moveTo(x + i + d, Y); c.lineTo(x + i + h + d, y); } c.stroke(); } return; }
  if (kind === 'herring') { const s = 12 * k; for (const [col, d, lw] of [[a, 0, 2.8], [b, 3.6, 1.5]] as const) { c.strokeStyle = col; c.lineWidth = lw * k; c.beginPath(); for (let j = -2; j * 8 * k < h + s; j++) for (let i = 0; i * s < w + s; i++) { const py = y + j * 8 * k + d; c.moveTo(x + i * s, py + (i % 2 ? s : 0)); c.lineTo(x + i * s + s, py + (i % 2 ? 0 : s)); } c.stroke(); } return; }
  if (kind === 'velvet') { for (let i = 0; i * 17 * k < w + 20; i++) { const g = c.createLinearGradient(x + i * 17 * k, 0, x + i * 17 * k + 17 * k, 0); g.addColorStop(0, a + '00'); g.addColorStop(0.35, a + 'b0'); g.addColorStop(0.7, b + 'd0'); g.addColorStop(1, b + '00'); c.fillStyle = g; c.fillRect(x + i * 17 * k, y, 17 * k, h); } return; }
  if (kind === 'check') { const s = 20 * k; c.fillStyle = a; c.globalAlpha = 0.55; for (let i = 0; i * s < w; i++) c.fillRect(x + i * s + 3, y, 9 * k, h); for (let j = 0; j * s < h; j++) c.fillRect(x, y + j * s + 3, w, 9 * k); c.globalAlpha = 0.9; c.fillStyle = b; for (let i = 0; i * s < w; i++) c.fillRect(x + i * s + 16 * k, y, 1.8 * k, h); for (let j = 0; j * s < h; j++) c.fillRect(x, y + j * s + 16 * k, w, 1.8 * k); c.globalAlpha = 1; return; }
  if (kind === 'cord') { for (let i = 0; i * 9 * k < w; i++) { c.fillStyle = a; c.fillRect(x + i * 9 * k, y, 3 * k, h); c.fillStyle = b; c.fillRect(x + i * 9 * k + 5 * k, y, 2 * k, h); } return; }
  c.globalAlpha = 0.4; for (const [col, d] of [[a, 0], [b, 2]] as const) { c.strokeStyle = col; c.lineWidth = 1; c.beginPath(); for (let i = d; i < w; i += 5) { c.moveTo(x + i, y); c.lineTo(x + i, Y); } for (let j = d; j < h; j += 5) { c.moveTo(x, y + j); c.lineTo(X, y + j); } c.stroke(); } c.globalAlpha = 1;
}
export interface Look { weave?: Weave; a?: string; b?: string; edge?: string | null; sew?: string | null; shadow?: number; k?: number; in?: number; ew?: number }
/** Lays a piece of cloth down. */
export function lay(c: Pen, p: Cut, color: string, o: Look = {}): void {
  const { weave: kind = 'felt', a = '#00000055', b = '#ffffff66', edge = '#fff3dc', sew = '#fff3dccc', shadow = 4, k = 1, ew = 2.6 } = o;
  if (shadow) { c.save(); c.translate(shadow * 0.6, shadow); trace(c, p); c.fillStyle = '#0b061466'; c.fill(); c.restore(); }
  trace(c, p); c.fillStyle = color; c.fill(); const q = box(p); c.save(); trace(c, p); c.clip(); weave(c, kind, q, a, b, k); const g = c.createLinearGradient(q[0], q[1], q[2], q[3]); g.addColorStop(0, '#ffffff2e'); g.addColorStop(0.45, '#ffffff00'); g.addColorStop(1, '#1a062844'); c.fillStyle = g; c.fillRect(q[0], q[1], q[2] - q[0], q[3] - q[1]); c.restore();
  if (edge) { trace(c, p); c.strokeStyle = edge; c.lineWidth = ew; c.lineJoin = 'round'; c.stroke(); } if (sew) stitch(c, inset(p, o.in ?? 7), sew, 1.9);
}
/** A round button with four holes, or a brass one. */
export function button(c: Pen, x: number, y: number, r: number, color: string, brass = false): void {
  c.beginPath(); c.ellipse(x + r * 0.12, y + r * 0.22, r, r, 0, 0, TAU); c.fillStyle = '#0b061470'; c.fill(); c.beginPath(); c.ellipse(x, y, r, r, 0, 0, TAU); c.fillStyle = color; c.fill(); c.strokeStyle = '#ffffff66'; c.lineWidth = r * 0.16; c.beginPath(); c.arc(x, y, r * 0.72, Math.PI * 0.95, Math.PI * 1.7); c.stroke(); c.strokeStyle = '#00000040'; c.beginPath(); c.arc(x, y, r * 0.72, 0, Math.PI * 0.8); c.stroke();
  if (brass) { c.beginPath(); c.ellipse(x - r * 0.25, y - r * 0.3, r * 0.26, r * 0.2, 0, 0, TAU); c.fillStyle = '#fffbe0'; c.fill(); return; } for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { c.beginPath(); c.ellipse(x + a * r * 0.24, y + b * r * 0.24, r * 0.11, r * 0.11, 0, 0, TAU); c.fillStyle = '#2a1830'; c.fill(); } thread(c, r * 0.1, '#fff3dc', x - r * 0.24, y - r * 0.24, x + r * 0.24, y + r * 0.24); thread(c, r * 0.1, '#fff3dc', x + r * 0.24, y - r * 0.24, x - r * 0.24, y + r * 0.24);
}
