// Thick oil paint: dabs of the palette knife with a light ridge on one side and a dark one on the other.
export interface Soft { addColorStop(at: number, color: string): void }
export interface Pen {
  fillStyle: string | Soft; strokeStyle: string; lineWidth: number; lineCap: string; lineJoin: string; globalAlpha: number;
  save(): void; restore(): void; translate(x: number, y: number): void; rotate(a: number): void; scale(x: number, y: number): void;
  beginPath(): void; closePath(): void; moveTo(x: number, y: number): void; lineTo(x: number, y: number): void; quadraticCurveTo(a: number, b: number, x: number, y: number): void; fill(): void; stroke(): void; clip(): void; fillRect(x: number, y: number, w: number, h: number): void;
  createRadialGradient(a: number, b: number, r: number, x: number, y: number, s: number): Soft; createLinearGradient(a: number, b: number, x: number, y: number): Soft;
}
export type Path = number[];
export const TAU = Math.PI * 2, PITCH = '#131c1f', DEEP = '#20353a', SEA = '#35565a', LEAD = '#76888a', FOAM = '#e6e8da', SULPHUR = '#dcb944', EMBER = '#ee8430', BRICK = '#a83f2a', HEMP = '#e2c98a', BONE = '#efe6cf', WOOD = '#6b4a30';
export const wave = (s: number): number => { const v = Math.sin(s * 12.9898) * 43758.5453; return v - Math.floor(v); };
const hex = (s: string): number[] => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16));
export const mix = (a: string, b: string, k: number): string => { const p = hex(a), q = hex(b); return '#' + p.map((v, i) => Math.round(v + (q[i] - v) * Math.max(0, Math.min(1, k))).toString(16).padStart(2, '0')).join(''); };
export function smooth(p: Path, steps = 7, closed = false): Path {
  const n = p.length / 2, at = (i: number, k: number): number => p[(closed ? (i + n) % n : Math.max(0, Math.min(n - 1, i))) * 2 + k], out: number[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++) for (let s = 0; s < steps; s++) { const t = s / steps; for (let k = 0; k < 2; k++) { const a = at(i - 1, k), b = at(i, k), c = at(i + 1, k), d = at(i + 2, k); out.push(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t)); } }
  if (!closed) out.push(p[p.length - 2], p[p.length - 1]); return out;
}
function trace(c: Pen, p: Path): void { c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.closePath(); }
export function fill(c: Pen, p: Path, color: string | Soft, alpha = 1): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; trace(c, p); c.fillStyle = color; c.fill(); c.globalAlpha = g; }
export function line(c: Pen, p: Path, w: number, color: string, alpha = 1): void { const g = c.globalAlpha; c.globalAlpha = g * alpha; c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 2; i < p.length; i += 2) c.lineTo(p[i], p[i + 1]); c.strokeStyle = color; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(); c.globalAlpha = g; }
export const ring = (x: number, y: number, rx: number, ry = rx, n = 20, a0 = 0, a1 = TAU): Path => { const o: number[] = [], full = Math.abs(a1 - a0 - TAU) < 1e-6; for (let i = 0; i <= n - (full ? 1 : 0); i++) { const a = a0 + ((a1 - a0) * i) / n; o.push(x + Math.cos(a) * rx, y + Math.sin(a) * ry); } return o; };
export const box = (x: number, y: number, w: number, h: number): Path => [x, y, x + w, y, x + w, y + h, x, y + h];
export function glow(c: Pen, x: number, y: number, r: number, color: string, alpha = 0.6): void { const g = c.createRadialGradient(x, y, 0, x, y, r), [a, b, d] = hex(color), at = (k: number): string => `rgba(${a},${b},${d},${(alpha * k).toFixed(3)})`; g.addColorStop(0, at(1)); g.addColorStop(0.35, at(0.55)); g.addColorStop(0.7, at(0.16)); g.addColorStop(1, at(0)); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); }

/** One dab of the knife: long l, wide w, turned by a. */
export function dab(c: Pen, x: number, y: number, l: number, w: number, a: number, color: string, seed: number, alpha = 1): void {
  const s = Math.sin(a), k = Math.cos(a), at = (u: number, v: number): [number, number] => [x + u * k - v * s, y + u * s + v * k], r = (i: number): number => wave(seed + i) - 0.5, h = w / 2, m = l / 2;
  const top = [...at(-m, -h * (0.5 + r(1) * 0.5)), ...at(-m * 0.3, -h * (1 + r(2) * 0.3)), ...at(m * 0.5, -h * (0.95 + r(3) * 0.3)), ...at(m, -h * (0.4 + r(4) * 0.6))], low = [...at(m * (0.95 + r(5) * 0.1), h * 0.5), ...at(m * 0.3, h * (1 + r(6) * 0.3)), ...at(-m * 0.5, h * (0.95 + r(7) * 0.3)), ...at(-m, h * 0.45)];
  fill(c, [...top, ...low], color, alpha); line(c, top, Math.max(0.6, w * 0.07), mix(color, '#ffffff', 0.32), alpha * 0.75); line(c, low, Math.max(0.6, w * 0.09), mix(color, '#050a0c', 0.42), alpha * 0.55);
  if (w > 7) for (let i = 0; i < 2; i++) { const v = h * (r(i + 9) * 1.3); line(c, [...at(-m * 0.8, v), ...at(m * (0.4 + r(i + 12)), v * 0.9)], w * 0.05, mix(color, i ? '#ffffff' : '#071013', 0.24), alpha * 0.55); }
}
/** An area worked over with the knife. tone(u, v) gives the colour at a place, both 0 to 1; a is the direction, w how wide the dabs are. */
export function field(c: Pen, x: number, y: number, w: number, h: number, tone: (u: number, v: number, r: number) => string, size: number, a = 0, more: { long?: number; dense?: number; seed?: number; turn?: number } = {}): void {
  const long = more.long ?? 3.2, dense = more.dense ?? 1.6, seed = more.seed ?? 1, n = Math.ceil(((w * h) / (size * size * long)) * dense);
  for (let i = 0; i < n; i++) { const u = wave(seed + i * 1.31), v = more.dense && more.dense < 0.6 ? wave(seed + i * 2.17) : (Math.floor(i / 1) % n) / n * 0.85 + wave(seed + i * 2.17) * 0.15, q = wave(seed + i * 3.7), s = size * (0.6 + q * 0.8); dab(c, x + u * w, y + v * h, s * long, s, a + (wave(seed + i * 5.3) - 0.5) * (more.turn ?? 0.3), tone(u, v, q), seed + i * 7.7); }
}
/** A body of paint: filled, worked with dabs inside its outline, light from the upper left. */
export function solid(c: Pen, p: Path, color: string, o: { round?: boolean; a?: number; size?: number; rim?: number; vary?: number } = {}): void {
  const q = o.round === false ? p : smooth(p, 7, true); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (let i = 0; i < q.length; i += 2) { x0 = Math.min(x0, q[i]); x1 = Math.max(x1, q[i]); y0 = Math.min(y0, q[i + 1]); y1 = Math.max(y1, q[i + 1]); }
  const w = x1 - x0, h = y1 - y0, size = o.size ?? Math.max(3, Math.min(w, h) / 5), vary = o.vary ?? 0.2; fill(c, q, color); c.save(); trace(c, q); c.clip();
  field(c, x0, y0, w, h, (u, v, r) => mix(color, r > 0.5 ? '#ffffff' : '#061014', (r > 0.5 ? (1 - u * 0.5 - v * 0.5) * vary * 1.3 : (u * 0.4 + v * 0.6) * vary * 1.6) * Math.abs(r - 0.5) * 2), size, o.a ?? 0.5, { seed: x0 * 0.7 + y0 * 1.3 + w, dense: 1.3 });
  c.restore(); line(c, [...q, q[0], q[1]], o.rim ?? 1.8, mix(color, '#050b0d', 0.55), 0.6);
}
/** A stroke of paint along a line. */
export function stroke(c: Pen, p: Path, w: number, color: string, curved = true): void { const q = curved ? smooth(p, 7) : p; line(c, q, w, mix(color, '#050b0d', 0.35)); line(c, q.map((v, i) => v - (i % 2 ? w * 0.12 : w * 0.1)), w * 0.72, color); line(c, q.map((v, i) => v - (i % 2 ? w * 0.24 : w * 0.2)), w * 0.2, mix(color, '#ffffff', 0.4), 0.8); }
