// The twelve evenings, the prices, and the shapes for the empty rink.
import { H, W, type Evening, type Zone } from './rink';

const blue = (from: number, to: number, x0: number, x1: number): Zone => ({ call: 'blue', from, to, box: [x0, 0, x1, H] }), red = (from: number, to: number, x0: number, y0: number, x1: number, y1: number): Zone => ({ call: 'red', from, to, box: [x0, y0, x1, y1] });
const middle = (from: number, to: number): Zone => ({ call: 'red', from, to, ring: [W / 2, H / 2, 3] });
export const EVENINGS: Evening[] = [
  { time: 60, need: 54, people: { guest: 4 }, zones: [] },
  { time: 70, need: 54, people: { guest: 5 }, zones: [] },
  { time: 75, need: 55, people: { guest: 3, kid: 3 }, zones: [blue(6, 75, 0, 7)] },
  { time: 80, need: 52, people: { guest: 3, chain: 5 }, zones: [red(6, 80, 13, 0, W, H)] },
  { time: 85, need: 48, people: { guest: 7, spin: 2 }, zones: [red(6, 85, 0, 0, W, 4)] },
  { time: 90, need: 52, people: { guest: 6, puck: 4 }, zones: [blue(6, 90, 0, 8)] },
  { time: 95, need: 53, people: { guest: 11, pair: 2 }, zones: [red(6, 95, 14, 0, W, H)] },
  { time: 100, need: 55, people: { guest: 11, kid: 3 }, zones: [blue(8, 50, 0, 10), blue(50, 100, 10, W)], lamps: true },
  { time: 105, need: 41, people: { guest: 11, kid: 2, spin: 1, pair: 2 }, zones: [red(6, 105, 0, 0, 7, H)], sun: true },
  { time: 110, need: 42, people: { guest: 11, kid: 4, spin: 3 }, zones: [{ call: 'blue', from: 6, to: 110, ring: [W / 2, H / 2, 5] }], cake: true },
  { time: 115, need: 43, people: { guest: 12, chain: 4, puck: 0, spin: 2, pair: 2 }, zones: [blue(6, 86, 12, W), middle(86, 115)] },
  { time: 120, need: 35, people: { guest: 11, kid: 3, chain: 4, spin: 2, puck: 2, pair: 2 }, zones: [blue(6, 50, 0, 8), blue(50, 96, 12, W), middle(96, 120)] },
];
export const PRICE = { motor: [20, 30, 42, 56, 72], brush: [34, 52, 72, 96], tank: [18, 26, 36, 48, 62], bell: [40, 64, 92] } as const;
export type Tool = keyof typeof PRICE;
export const TOOLS: Tool[] = ['motor', 'brush', 'tank', 'bell'];
export const crowd = (e: Evening): number => Object.values(e.people).reduce((a, b) => a + (b ?? 0), 0);
/** Tickets: five coins a guest for an evening that was enough, three if not or if it was enough before. */
export const coins = (e: Evening, enough: boolean, before: boolean): number => crowd(e) * (enough && !before ? 5 : 3);
/** Shapes to draw on an empty rink: is this place part of it? */
const ring = (x: number, y: number, r: number, w: number): boolean => Math.abs(Math.hypot(x, y) - r) < w, seg = (x: number, y: number, ax: number, ay: number, bx: number, by: number, w = 1.05): boolean => { const dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); return Math.hypot(x - ax - dx * t, y - ay - dy * t) < w; };
const walk = (...p: number[]) => (x: number, y: number): boolean => { for (let i = 0; i + 3 < p.length; i += 2) if (seg(x, y, p[i], p[i + 1], p[i + 2], p[i + 3])) return true; return false; };
export const SHAPES: ((x: number, y: number) => boolean)[] = [
  (_, y) => Math.abs(y) < 1.05, (x, y) => Math.abs(y) < 1.05 || Math.abs(x) < 1.05, (x, y) => ring(x, y, 3.9, 1.05), walk(-8, -4, 0, 4, 8, -4), walk(-8, 4, -4, -4, 0, 4, 4, -4, 8, 4), (x, y) => Math.abs(x - 3) < 1.05 || Math.abs(x + 3) < 1.05 || (Math.abs(y) < 1.05 && Math.abs(x) < 3), walk(-6, -4, 6, -4, 6, 4, -6, 4, -6, -4),
  (x, y) => ring(x - 4, y, 3.4, 1) || ring(x + 4, y, 3.4, 1), walk(0, 4.6, -5, -0.4, -4.4, -3.4, -2, -4.2, 0, -2, 2, -4.2, 4.4, -3.4, 5, -0.4, 0, 4.6), walk(0, -4.8, 5, 4.4, -6, -1.2, 6, -1.2, -5, 4.4, 0, -4.8), (x, y) => ring(x, y, 4.4, 0.95) || Math.hypot(x, y) < 1.1, walk(-8, 4.4, -8, -4.4, 8, -4.4, 8, 3, -4.6, 3, -4.6, -1, 4.6, -1),
];
