// Track Ahead Taken: where the lines and houses lie on the table.
import { NETS, type Line } from './line';
export type Pt = [number, number];
/** The points of a line, close together, from its end a to its end b. */
export function path(net: number, line: number): Pt[] { const n = NETS[net], l: Line = n.lines[line], p = [n.spots[l.a], ...(l.via ?? []), n.spots[l.b]].map((q): Pt => [q[0], q[1]]), out: Pt[] = [], at = (i: number): Pt => p[Math.max(0, Math.min(p.length - 1, i))]; for (let i = 0; i < p.length - 1; i++) for (let k = 0; k < 24; k++) { const t = k / 24, [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)], f = (j: 0 | 1): number => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t); out.push([f(0), f(1)]); } out.push(at(p.length - 1)); return out; }
const known = new Map<string, { p: Pt[]; s: number[]; long: number }>();
export function track(net: number, line: number): { p: Pt[]; s: number[]; long: number } { const key = net + '-' + line; let t = known.get(key); if (!t) { const p = path(net, line), s = [0]; for (let i = 1; i < p.length; i++) s.push(s[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); t = { p: p, s: s, long: s[s.length - 1] }; known.set(key, t); } return t; }
/** The place d units along a line from its end a, and the direction in degrees. */
export function along(net: number, line: number, d: number): [number, number, number] { const { p, s, long } = track(net, line), v = Math.max(0, Math.min(long, d)); let i = 1; while (i < s.length - 1 && s[i] < v) i++; const k = (v - s[i - 1]) / (s[i] - s[i - 1] || 1), a = p[i - 1], b = p[i]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, Math.atan2(b[1] - a[1], b[0] - a[0]) * 180 / Math.PI]; }
/** How far a point is from a line. */
export function off(net: number, line: number, x: number, y: number): number { let m = Infinity; for (const q of track(net, line).p) m = Math.min(m, Math.hypot(q[0] - x, q[1] - y)); return m; }
/** The houses beside the stops, from the stop. */
export const HOUSE: readonly (readonly Pt[])[] = [
  [[-88, 0], [-30, 74], [30, 74], [88, 0], [40, -74], [-40, -74]], [[-20, 76], [0, 76], [0, 76], [20, 76], [-20, -72], [0, -72], [0, -72], [20, -72]],
  [[-80, -10], [0, 72], [0, -72], [0, -72], [0, 72], [80, -10], [-36, 70], [36, 70], [0, 78]], [[0, 76], [0, -76], [0, -76], [-84, 20], [-84, -10], [0, 78], [0, -76], [84, 20], [84, -10], [0, 78]],
];
/** Which of the ten houses stands there. */
export const KIND: readonly (readonly number[])[] = [[0, 1, 2, 3, 4, 5], [6, 2, 7, 1, 0, 8, 3, 9], [5, 1, 8, 4, 6, 9, 0, 3, 7], [4, 7, 2, 5, 8, 1, 6, 0, 9, 3]];
