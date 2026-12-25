// What the computer draws (content/doodles.ts), read into strokes as a slightly shaky hand would make them.

import type { Ctx } from '../../../engine/api/core';
import type { Stroke } from '../../../engine/api/sketch';
import { dice, read, type Entry } from './deck';

const INK: Record<string, string> = { k: '#2b2b3a', r: '#e8483a', o: '#f58a2c', y: '#f7c531', g: '#3fa85a', b: '#2f6fd0', v: '#8a5cc4', n: '#8a5a34', p: '#f08cae', s: '#6cc4e8', w: '#9aa0ae' };
/** An entry of content/doodles.ts: a word as in the word list, and its lines. */
export interface Picture { word: string; lines: string }
/** `n` is its place in the content. */
export interface Drawing { n: number; entry: Entry; lines: string }
/** The numbers of these words lie beyond those of the word list. */
const FIRST = 3000;
export const drawing = (p: Picture, n: number): Drawing => ({ n, entry: read(p.word, FIRST + n), lines: p.lines });
export const drawings = (ctx: Ctx, which: number[]): Promise<Drawing[]> => Promise.all(which.map(async (n) => drawing(await ctx.content.get<Picture>('doodles', n), n)));
/** Points a hand would leave, about 5 apart, and a little off. */
function hand(kind: string, v: number[], shaky: () => number): number[] {
  const pts: [number, number][] = [];
  if (kind === 'e') { const [x, y, a, b, from = 80, to = 445] = v, n = Math.max(7, Math.round((Math.abs(to - from) / 360) * (a + b) * 0.62)); for (let i = 0; i <= n; i++) { const w = ((from + ((to - from) * i) / n) * Math.PI) / 180; pts.push([x + Math.cos(w) * a, y + Math.sin(w) * b]); } }
  else {
    const q: [number, number][] = []; for (let i = 0; i + 1 < v.length; i += 2) q.push([v[i], v[i + 1]]);
    for (let i = 0; i + 1 < q.length; i++) {
      const a = q[Math.max(0, i - 1)], b = q[i], c = q[i + 1], d = q[Math.min(q.length - 1, i + 2)], n = Math.max(1, Math.round(Math.hypot(c[0] - b[0], c[1] - b[1]) / 6));
      for (let k = 0; k < n; k++) { const t = k / n, f = (n1: 0 | 1): number => kind === 'l' ? b[n1] + (c[n1] - b[n1]) * t : 0.5 * (2 * b[n1] + (c[n1] - a[n1]) * t + (2 * a[n1] - 5 * b[n1] + 4 * c[n1] - d[n1]) * t * t + (3 * b[n1] - a[n1] - 3 * c[n1] + d[n1]) * t ** 3); pts.push([f(0), f(1)]); }
    }
    pts.push(q[q.length - 1]);
  }
  let dx = 0, dy = 0;
  return pts.flatMap(([x, y]) => { dx = dx * 0.75 + (shaky() - 0.5) * 0.9; dy = dy * 0.75 + (shaky() - 0.5) * 0.9; return [x + dx, y + dy]; });
}
/** Its strokes, for a sheet of this width. */
export function strokes(d: Drawing, width: number): Stroke[] {
  const k = width / 210, shaky = dice(d.n + 7);
  return d.lines.split(';').map((q) => { const [c, kind, ...v] = q.trim().split(' '); return { c: INK[c], w: 6, p: hand(kind, v.map(Number), shaky).map((x) => Math.round(x * k)) }; });
}
