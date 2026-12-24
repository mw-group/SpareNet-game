// A dip pen and a box of water colours: uneven dark lines, washes that miss the line a little and dry darker at the edge, hatching for shade.
export interface Grad { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Grad; strokeStyle: string | Grad; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; quadraticCurveTo(a: number, b: number, x: number, y: number): void; arc(x: number, y: number, r: number, a: number, b: number, back?: boolean): void; ellipse(x: number, y: number, a: number, b: number, turn: number, from: number, to: number): void;
  fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void; createLinearGradient(a: number, b: number, x: number, y: number): Grad;
}
export const TAU = Math.PI * 2, INK = '#2a1c1a';
export type Path = number[];
const wave = (s: number): number => { const v = Math.sin(s * 12.9898) * 43758.5453; return v - Math.floor(v); };

export function soft(p: Path, times = 2): Path { for (let k = 0; k < times; k++) { const q: Path = [], n = p.length / 2; for (let i = 0; i < n; i++) { const x = p[i * 2], y = p[i * 2 + 1], X = p[((i + 1) % n) * 2], Y = p[((i + 1) % n) * 2 + 1]; q.push(x * 0.78 + X * 0.22, y * 0.78 + Y * 0.22, x * 0.22 + X * 0.78, y * 0.22 + Y * 0.78); } p = q; } return p; }
export const oval = (x: number, y: number, r: number, ry = r, n = 24): Path => Array.from({ length: n * 2 }, (_, i) => (i % 2 ? y + Math.sin((TAU * (i - 1)) / 2 / n) * ry : x + Math.cos((TAU * i) / 2 / n) * r));
export function tile(x: number, y: number, w: number, h: number, r: number): Path { const o: Path = [], q = Math.min(r, w / 2, h / 2); [[x + w - q, y + q, -0.25], [x + w - q, y + h - q, 0], [x + q, y + h - q, 0.25], [x + q, y + q, 0.5]].forEach(([a, b, s]) => { for (let i = 0; i <= 5; i++) { const t = (s + i / 20) * TAU; o.push(a + Math.cos(t) * q, b + Math.sin(t) * q); } }); return o; }
export const move = (p: Path, x: number, y: number, k = 1, ky = k): Path => p.map((v, i) => (i % 2 ? v * ky + y : v * k + x));
export const flip = (p: Path, w: number): Path => { const o: Path = []; for (let i = p.length - 2; i >= 0; i -= 2) o.push(w - p[i], p[i + 1]); return o; };
export function trace(c: Pen, p: Path): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
const box = (p: Path): [number, number, number, number] => { let a = 1e9, b = 1e9, x = -1e9, y = -1e9; for (let i = 0; i < p.length; i += 2) { a = Math.min(a, p[i]); x = Math.max(x, p[i]); b = Math.min(b, p[i + 1]); y = Math.max(y, p[i + 1]); } return [a, b, x, y]; };

/** A line of the pen: presses harder and softer, trembles a little. */
export function draw(c: Pen, w: number, p: Path, color = INK, closed = false, shake = 0.7): void {
  const q: Path = []; const n = p.length / 2; for (let i = 0; i < (closed ? n : n - 1); i++) { const x = p[i * 2], y = p[i * 2 + 1], X = p[((i + 1) % n) * 2], Y = p[((i + 1) % n) * 2 + 1], m = Math.max(1, Math.round(Math.hypot(X - x, Y - y) / 14)); for (let k = 0; k < m; k++) q.push(x + ((X - x) * k) / m, y + ((Y - y) * k) / m); } if (closed) q.push(q[0], q[1]); else q.push(p[p.length - 2], p[p.length - 1]);
  const s = Math.round(p[0] * 3 + p[1] * 7 + n); c.strokeStyle = color; c.lineCap = 'round'; c.lineJoin = 'round'; const m = q.length / 2; for (let i = 1; i < m; i++) { const j = (k: number): number => (closed && k === m - 1 ? 0 : k), d = (k: number, a: number): number => (wave(s + j(k) * 2 + a) - 0.5) * 2 * shake; c.lineWidth = w * (0.72 + 0.5 * wave(s + Math.floor(i / 3) * 5)); c.beginPath(); c.moveTo(q[i * 2 - 2] + d(i - 1, 0), q[i * 2 - 1] + d(i - 1, 1)); c.lineTo(q[i * 2] + d(i, 0), q[i * 2 + 1] + d(i, 1)); c.stroke(); }
}
export const bow = (c: Pen, w: number, x: number, y: number, a: number, b: number, X: number, Y: number, color = INK): void => { const p: Path = []; for (let i = 0; i <= 10; i++) { const t = i / 10, u = 1 - t; p.push(u * u * x + 2 * u * t * a + t * t * X, u * u * y + 2 * u * t * b + t * t * Y); } draw(c, w, p, color, false, 0.4); };
/** Water colour in a shape; `off` lets it miss the line. */
export function wash(c: Pen, p: Path, color: string, dark = '#00000030', off = 3): void {
  const q = off ? move(p, off * 0.8, off * 0.6) : p, [x, y, X, Y] = box(q); trace(c, q); c.fillStyle = color; c.fill(); c.save(); trace(c, q); c.clip(); const n = Math.min(60, Math.round(((X - x) * (Y - y)) / 2600) + 3);
  for (let i = 0; i < n; i++) { const r = 14 + wave(i * 3 + x) * 60, a = x + wave(i + y) * (X - x), b = y + wave(i * 7 + X) * (Y - y); c.beginPath(); c.ellipse(a, b, r, r * 0.6, wave(i) * 3, 0, TAU); c.closePath(); c.globalAlpha = color.startsWith('#fff') ? 0.025 : 0.05; c.fillStyle = i % 2 ? '#ffffff' : dark.slice(0, 7); c.fill(); } c.globalAlpha = 1; for (const [w, k] of [[14, '16'], [7, '26'], [3, '38']] as const) { trace(c, q); c.strokeStyle = dark.slice(0, 7) + k; c.lineWidth = w; c.stroke(); } c.restore();
}
/** Parallel strokes inside a shape. */
export function hatch(c: Pen, p: Path, from: number, color = INK + '66', step = 7, lean = 0.7): void { const [x, y, X, Y] = box(p); c.save(); trace(c, p); c.clip(); const h = Y - y; for (let i = x + (X - x) * from; i < X + h * lean; i += step) draw(c, 1.5, [i, y + (wave(i) * h) / 5, i - h * lean, Y], color, false, 0.5); c.restore(); }
/** Wash and line in one. */
export function paintIn(c: Pen, p: Path, color: string, w = 3, dark = '#5a2a2030', shade = 0): void { wash(c, p, color, dark); if (shade) hatch(c, p, shade); draw(c, w, p, INK, true); }
