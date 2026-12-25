// The fifteen picnics, the prices, and new blankets made from a word of five letters.
import { BRIDGE, cell, CLOTH, H, JUICE, N, PLANK, STONE, W, WALL, WATER, type Ground } from './colony';

type Box = [number, number, number, number];
const make = (o: Partial<Ground> & { is?: [number, Box[]][] }): Ground => { const { is, ...rest } = o, g: Ground = { cells: Array(N).fill(CLOTH) as number[], nests: [], cakes: [], bowls: [], bridges: [], ants: [], time: 200, ...rest }; for (const [what, boxes] of is ?? []) for (const [x0, y0, x1, y1] of boxes) for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) g.cells[cell(x, y)] = what; return g; };
const span = (x: number, y0: number, y1: number): number[] => { const o: number[] = []; for (let y = y0; y <= y1; y++) o.push(cell(x, y), cell(x + 1, y)); return o; };
const min = (m: number): number => Math.round(m * 60);
export const PICNICS: Ground[] = [
  make({ nests: [[2, 7]], cakes: [[21, 7, 60]], ants: [7], time: min(2.6) }),
  make({ nests: [[3, 3]], cakes: [[21, 5, 60]], bowls: [[8, 12]], ants: [10, 1], time: min(3.3) }),
  make({ nests: [[2, 11]], cakes: [[21, 4, 60]], bowls: [[17, 12]], ants: [12, 3, 3], time: min(3.5), is: [[STONE, [[7, 6, 9, 7], [12, 9, 13, 11], [11, 3, 13, 4], [17, 7, 18, 8], [6, 10, 7, 11]]]] }),
  make({ nests: [[2, 7]], cakes: [[22, 7, 60]], bowls: [[6, 13]], ants: [12, 2, 4], time: min(3.6), is: [[WALL, [[12, 0, 13, 1], [12, 4, 13, 5], [12, 9, 13, 10], [12, 13, 13, 14]]]] }),
  make({ nests: [[1, 9], [24, 9]], cakes: [[13, 3, 60]], bowls: [[13, 12]], ants: [9, 1, 2], time: min(3.7) }),
  make({ nests: [[2, 2]], cakes: [[22, 10, 60]], bowls: [[5, 12], [20, 2]], ants: [11, 2, 3, 2], time: min(3.9), juice: cell(12, 5), is: [[JUICE, [[11, 4, 13, 6], [14, 6, 15, 7], [16, 7, 17, 8]]]] }),
  make({ nests: [[2, 7]], cakes: [[22, 7, 60]], bowls: [[7, 12]], ants: [11, 2, 3, 4], time: min(4), is: [[WATER, [[13, 0, 14, 14]]], [BRIDGE, [[13, 2, 14, 3], [13, 11, 14, 12]]]], bridges: [span(13, 2, 3), span(13, 11, 12)] }),
  make({ nests: [[2, 4]], cakes: [[22, 9, 60]], bowls: [[13, 13], [13, 1]], ants: [10, 3, 3, 3, 4], time: min(4.1), is: [[PLANK, [[7, 3, 11, 6], [14, 7, 18, 10]]]] }),
  make({ nests: [[2, 12]], cakes: [[21, 3, 60]], bowls: [[17, 11], [6, 3]], ants: [10, 2, 4, 2, 3], time: min(4.2), wind: true }),
  make({ nests: [[13, 13]], cakes: [[13, 2, 60]], bowls: [[4, 8], [22, 8], [18, 13]], ants: [11, 2, 3, 3, 0, 3], time: min(4.4) }),
  make({ nests: [[2, 7]], cakes: [[23, 7, 60]], bowls: [[9, 2], [16, 12]], ants: [10, 3, 5, 3, 3], time: min(4.5), rain: true }),
  make({ nests: [[13, 7]], cakes: [[3, 3, 20], [23, 3, 20], [22, 12, 20]], bowls: [[4, 11], [13, 1]], ants: [4, 1, 1, 1, 1, 1], time: min(4.6) }),
  make({ nests: [[2, 12]], cakes: [[22, 3, 60]], bowls: [[6, 3], [19, 12]], ants: [8, 2, 3, 2, 2, 2], time: min(4.8), dusk: true }),
  make({ nests: [[2, 12]], cakes: [[13, 5, 60]], bowls: [[12, 13], [4, 2]], ants: [3, 1, 2, 2, 2], time: min(4.9), move: [23, 2], is: [[STONE, [[8, 8, 8, 9], [17, 3, 17, 4], [18, 9, 19, 9], [7, 3, 7, 4]]]] }),
  make({ nests: [[2, 4], [23, 12]], cakes: [[13, 7, 60]], bowls: [[4, 12], [21, 2]], ants: [3, 1, 2, 2, 1, 1, 1], time: min(5), is: [[STONE, [[9, 3, 9, 4], [17, 10, 17, 11]]], [WALL, [[11, 1, 12, 2], [14, 12, 15, 13]]]] }),
];
export const PRICE = { cloth: [30, 60, 110, 180], cup: [25, 50, 95, 160], syrup: [35, 70, 120, 200, 240], mint: [40, 80, 140], bowl: [30, 65, 115, 190] } as const;
export type Tool = keyof typeof PRICE;
export const TOOLS: Tool[] = ['cloth', 'cup', 'syrup', 'mint', 'bowl'];
/** Bottle caps: for a cake that lasted, for one that did not, and for a picnic that went well before. */
export const caps = (n: number, won: boolean, before: boolean): number => (won ? Math.round((40 + 11 * n) * (before ? 0.6 : 1)) : 16 + 5 * n);
export const stars = (left: number): number => (left >= 40 ? 3 : left >= 20 ? 2 : left > 0 ? 1 : 0);
/** Which hand tools lie ready at a picnic. */
export const hasPen = (n: number): boolean => n >= 1, hasMint = (n: number): boolean => n >= 3;
const LETTERS = 'ACDEFHJKLMNPRTUVWXYZ';
export const word = (rnd: () => number): string => Array.from({ length: 5 }, () => LETTERS[Math.floor(rnd() * LETTERS.length)]).join('');
/** A new blanket from its word: every word always gives the same one. */
export function blanket(name: string): Ground {
  let s = 7; for (const c of name) s = (Math.imul(s, 31) + c.charCodeAt(0)) >>> 0; const r = (): number => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }, pick = (a: number, b: number): number => a + Math.floor(r() * (b - a + 1));
  const flip = r() < 0.5, side = (x: number): number => (flip ? W - 1 - x : x), nest: [number, number] = [side(pick(2, 4)), pick(2, H - 3)], cake: [number, number, number] = [side(pick(19, 22)), pick(3, H - 4), 60], bowls: [number, number][] = [], want = pick(1, 3); for (let i = 0; i < 60 && bowls.length < want; i++) { const b: [number, number] = [pick(3, W - 4), pick(1, H - 2)]; if ([nest, cake, ...bowls].every((q) => Math.hypot(q[0] - b[0], q[1] - b[1]) > 6)) bowls.push(b); }
  const g = make({ nests: [nest], cakes: [cake], bowls, ants: [8], time: 1e9 }), free = (x: number, y: number): boolean => [nest, cake, ...bowls].every((q) => Math.abs(q[0] - x) > 3 || Math.abs(q[1] - y) > 3), kind = pick(0, 4); if (kind === 1 || kind === 2) for (let i = 0; i < 6; i++) { const x = pick(5, W - 7), y = pick(1, H - 4); for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) if (free(x + a, y + b)) g.cells[cell(x + a, y + b)] = kind === 1 ? STONE : WALL; } if (kind === 3) g.wind = true; if (kind === 4) for (let y = 4; y < 11; y++) for (let x = 11; x < 15; x++) if (free(x, y)) g.cells[cell(x, y)] = PLANK; return g;
}
