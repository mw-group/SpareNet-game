// The old town as numbers: five streets going north, six going east, the houses between them as boxes, the twelve calls and
// what a year of errands asks for. Metres, y to the north, the first crossing at 0,0.
import type { Box } from './drive';

export type Node = [number, number];
/** Middles and widths of the streets: `V` run north, `H` run east. */
export const VX = [0, 110, 190, 290, 400], HY = [0, 90, 170, 260, 340, 440];
export const VW = [12.6, 8.6, 10, 7.8, 11], HW = [12.6, 8.4, 9.2, 8.8, 8.4, 10];
export const EDGE = 26, START = { x: 0, y: -30 };
/** `h1:2` is the part of the second eastward street between the third and the fourth northward street. */
export type Part = string;
export const partOf = (a: Node, b: Node): Part => (a[1] === b[1] ? `h${a[1]}:${Math.min(a[0], b[0])}` : `v${a[0]}:${Math.min(a[1], b[1])}`);
export const widthOf = (p: Part): number => (p[0] === 'h' ? HW : VW)[+p[1]];
export const isPart = (a: Node, b: Node): boolean => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) === 1;
/** A yard is a gap in the houses north (1) or south (-1) of an eastward street. */
export interface Yard { j: number; x: number; side: 1 | -1; w: number; deep: number }
export interface Call { to: Node; shut: Part[]; yard?: Yard; limit: number; fog?: boolean }
const yard = (j: number, x: number, side: 1 | -1 = 1): Yard => ({ j, x, side, w: 10.4, deep: 22 }), alley = (j: number, x: number, side: 1 | -1 = 1): Yard => ({ j, x, side, w: 9.6, deep: 24 });
export const CALLS: Call[] = [
  { to: [0, 3], shut: [], limit: 55 },
  { to: [4, 3], shut: ['h2:2', 'h2:0'], limit: 135 },
  { to: [2, 2], shut: [], limit: 85 },
  { to: [3, 1], shut: ['h0:2'], yard: yard(1, 326), limit: 120 },
  { to: [3, 4], shut: [], yard: alley(4, 330), limit: 165 },
  { to: [3, 4], shut: ['h2:2', 'v0:2', 'h0:2'], yard: alley(4, 330), limit: 185 },
  { to: [4, 5], shut: ['v0:2', 'h0:2'], yard: yard(5, 358, -1), limit: 220 },
  { to: [1, 4], shut: [], yard: alley(4, 148), limit: 130 },
  { to: [1, 2], shut: [], yard: yard(2, 148), limit: 100 },
  { to: [2, 4], shut: ['h0:0'], yard: yard(4, 236), limit: 145 },
  { to: [1, 5], shut: ['v2:2', 'v0:4'], yard: yard(5, 148, -1), limit: 165, fog: true },
  { to: [3, 3], shut: ['h0:1', 'v2:2', 'h3:2'], yard: yard(3, 334), limit: 160 },
];
/** Snow lies along the houses: every street is narrower, and the fourth northward street cannot be used at all. */
export const SNOW = 0.3, SNOWSHUT: Part[] = [0, 1, 2, 3, 4].map((j) => `v3:${j}`);
export const snowed = (c: Call): Call => { if (c.to[0] !== 3) return { ...c, shut: [...c.shut.filter((p) => p !== 'h0:2'), ...SNOWSHUT], limit: Math.round(c.limit * 1.25) }; const y = c.yard; return { ...c, to: [2, c.to[1]], shut: [...c.shut.filter((p) => p !== 'h0:2' && p !== 'v2:2' && p !== 'h3:2'), ...SNOWSHUT], yard: y && { ...y, x: 236 }, limit: Math.round(c.limit * 1.25) }; };

const rows = (n: number): number[] => Array.from({ length: n }, (_, i) => i);
export const gate = (y: Yard, snow = 0): { x: number; y: number } => ({ x: y.x, y: HY[y.j] + y.side * (HW[y.j] / 2 - snow / 2) });
export const yardBox = (y: Yard): Box => { const g = gate(y); return { x1: y.x - y.w / 2, x2: y.x + y.w / 2, y1: Math.min(g.y, g.y + y.side * y.deep), y2: Math.max(g.y, g.y + y.side * y.deep) }; };
/** The blocks of houses; the outermost ones close the town. Those with a yard are cut around it. */
export function blocks(call: { yard?: Yard }, snow = 0): Box[] {
  const l: Box[] = [], s = snow / 2, xs = [-VW[0] / 2 - EDGE, ...VX.flatMap((x, i) => [x - VW[i] / 2 + s, x + VW[i] / 2 - s]), VX[4] + VW[4] / 2 + EDGE], ys = [-HW[0] / 2 - EDGE - 18, ...HY.flatMap((y, j) => [y - HW[j] / 2 + s, y + HW[j] / 2 - s]), HY[5] + HW[5] / 2 + EDGE];
  for (const i of rows(6)) for (const j of rows(7)) { const b: Box = { x1: xs[i * 2], x2: xs[i * 2 + 1], y1: ys[j * 2], y2: ys[j * 2 + 1] }; const y = call.yard, q = y && yardBox(y); if (q && q.x1 > b.x1 && q.x2 < b.x2 && (y.side > 0 ? Math.abs(b.y1 - q.y1) < 1 : Math.abs(b.y2 - q.y2) < 1)) { l.push({ ...b, x2: q.x1 }, { ...b, x1: q.x2 }, y.side > 0 ? { x1: q.x1, x2: q.x2, y1: q.y2, y2: b.y2 } : { x1: q.x1, x2: q.x2, y1: b.y1, y2: q.y1 }); } else l.push(b); }
  // The ends of the streets at the edge of the town are closed, only the station's drive goes on to the south.
  VX.forEach((x, i) => { l.push({ x1: x - VW[i] / 2, x2: x + VW[i] / 2, y1: HY[5] + HW[5] / 2, y2: HY[5] + HW[5] / 2 + EDGE }); l.push(i ? { x1: x - VW[i] / 2, x2: x + VW[i] / 2, y1: ys[0], y2: -HW[0] / 2 } : { x1: x - VW[0] / 2, x2: x + VW[0] / 2, y1: ys[0] - 40, y2: ys[0] - 2 }); }); HY.forEach((y, j) => { l.push({ x1: xs[0], x2: -VW[0] / 2, y1: y - HW[j] / 2, y2: y + HW[j] / 2 }, { x1: VX[4] + VW[4] / 2, x2: xs[11], y1: y - HW[j] / 2, y2: y + HW[j] / 2 }); }); return l;
}
/** The fences at both ends of a closed part. */
export function fences(shut: Part[]): Box[] { return shut.flatMap((p) => { const k = +p[1], i = +p[3]; if (p[0] === 'h') { const a = VX[i] + VW[i] / 2 + 2, b = VX[i + 1] - VW[i + 1] / 2 - 2, y = HY[k], h = HW[k] / 2; return [{ x1: a, x2: a + 1.2, y1: y - h, y2: y + h }, { x1: b - 1.2, x2: b, y1: y - h, y2: y + h }]; } const a = HY[i] + HW[i] / 2 + 2, b = HY[i + 1] - HW[i + 1] / 2 - 2, x = VX[k], h = VW[k] / 2; return [{ x1: x - h, x2: x + h, y1: a, y2: a + 1.2 }, { x1: x - h, x2: x + h, y1: b - 1.2, y2: b }]; }); }
export interface Corner { at: Node; w: number; turn: 1 | -1 }
/** The corners of a route: where it bends, how narrow that is, to which side. */
export function corners(route: Node[], snow = 0): Corner[] { const l: Corner[] = []; for (let k = 1; k < route.length - 1; k++) { const [a, b, c] = [route[k - 1], route[k], route[k + 1]], d1 = [b[0] - a[0], b[1] - a[1]], d2 = [c[0] - b[0], c[1] - b[1]], cr = d1[0] * d2[1] - d1[1] * d2[0]; if (cr) l.push({ at: b, w: Math.min(widthOf(partOf(a, b)), widthOf(partOf(b, c))) - snow, turn: cr > 0 ? 1 : -1 }); } return l; }
/** What a corner needs: without the tail wheel, and with it at each level of training. */
export const ALONE = 9.4, NEED = [7.75, 7.6, 7.45, 7.3, 7.15];
export type Fit = 'wide' | 'swing' | 'tight';
export const fit = (w: number, level: number): Fit => (w >= ALONE ? 'wide' : w >= NEED[level] + 0.55 ? 'swing' : 'tight');
/** All parts of the town that are open. */
export function open(call: { shut: Part[] }): (a: Node, b: Node) => boolean { return (a, b) => isPart(a, b) && b[0] >= 0 && b[0] < 5 && b[1] >= 0 && b[1] < 6 && !call.shut.includes(partOf(a, b)); }
/** The quickest route by length and corners; narrow corners cost `fear` more. Starts on the first northward street. */
export function plan(call: Call, fear: number): Node[] {
  const ok = open(call), start: Node = [0, 0], best = new Map<string, { c: number; l: Node[] }>(), todo: { c: number; l: Node[] }[] = [{ c: 0, l: [start] }]; let end: { c: number; l: Node[] } | null = null;
  while (todo.length) { todo.sort((a, b) => b.c - a.c); const q = todo.pop()!, n = q.l[q.l.length - 1], p = q.l[q.l.length - 2] ?? [0, -1], key = `${n}|${n[0] - p[0]},${n[1] - p[1]}`; if (best.has(key)) continue; best.set(key, q); if (n[0] === call.to[0] && n[1] === call.to[1]) { end = q; break; } for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const m: Node = [n[0] + a, n[1] + b]; if (!ok(n, m) || (m[0] === p[0] && m[1] === p[1])) continue; const bend = a * (n[1] - p[1]) !== b * (n[0] - p[0]), before: Node = q.l.length > 1 ? (p as Node) : [0, 1], w = bend ? Math.min(q.l.length > 1 ? widthOf(partOf(before, n)) : VW[0], widthOf(partOf(n, m))) : 99, len = Math.abs(VX[m[0]] - VX[n[0]]) + Math.abs(HY[m[1]] - HY[n[1]]); todo.push({ c: q.c + len / 9 + (bend ? 5 + (w < 9.4 ? fear : 0) : 0), l: [...q.l, m] }); } } return end?.l ?? [start];
}
