// One Notch Round, where things lie: the ring in the middle and the eight roads, all of the same length.
import { ROAD } from './night';
export const CX = 0, CY = 90, RING = 170, CELL = 33;
/** The middle line of each road in small steps outward from the edge of the ring. Two roads have no room beside the ring and turn. */
const lines: [number, number, number][][] = [];
for (let i = 0; i < 8; i++) {
  const a = Math.PI / 2 - i * Math.PI / 4, bent = i === 2 || i === 6, out: [number, number, number][] = []; let x = CX + Math.cos(a) * (RING - 30), y = CY + Math.sin(a) * (RING - 30), h = a;
  for (let d = -30; d <= ROAD * CELL + (bent ? 10 : 120); d += 2) { out.push([x, y, h]); if (bent && d > 72 && h < a + Math.PI / 2) h = Math.min(a + Math.PI / 2, h + 2 / 82); x += Math.cos(h) * 2; y += Math.sin(h) * 2; }
  lines.push(out);
}
/** A place on a road, `d` cells away from the ring, and the direction outward there. */
export function way(road: number, d: number): [number, number, number] { const l = lines[(road + 8) % 8], q = Math.max(0, Math.min(l.length - 1.001, (d * CELL + 30) / 2)), i = Math.floor(q), f = q - i, a = l[i], b = l[i + 1]; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2]]; }
export const lineOf = (road: number): [number, number][] => lines[road].map(([x, y]) => [x, y]);
