// What a new box can begin with. The shapes are in content/starts.ts and come from the platform.
import type { Box } from './box';
import { EARTH, H, SAND, STONE, W, WATER } from './ground';
import { HOME, PLANT } from './beings';

export type Start = 'bed' | 'meadow' | 'shore' | 'hills' | 'empty';
export const STARTS: Start[] = ['bed', 'meadow', 'shore', 'hills', 'empty'];
/** Plants by name, where they stand (cells from the left) and how far they are grown, 0 to 1. */
type Planted = [string, number][];
export interface Shape {
  /** Depth of the surface in cells from the top, waves on it [height, width, shift], hills [depth, middle, width]; negative hills rise. */
  base: number; waves?: [number, number, number][]; hills?: [number, number, number][];
  /** From here on the ground falls evenly: by how much a cell, and how far at most. */
  slope?: { from: number; fall: number; most: number };
  /** Depth at which water stands; from where on sand lies instead of earth, and how much further in with every cell of depth. */
  water?: number; sand?: { from: number; lean: number };
  /** Moisture of the earth; without it, wet at the top and drier below. */
  damp?: number; grass?: boolean; plants?: Planted; grown?: number;
}
export interface Shapes { starts: Record<Start, Shape>; /** What is added to the meadow behind the title. */ showpiece: { homes: Planted; plants: Planted; grown: number } }
let shapes: Shapes | null = null;
export const takeShapes = (s: Shapes): void => { shapes = s; };

const wave = (x: number, a: number, b: number): number => Math.sin(x / a + b);
const set = (box: Box, list: Planted, grown: number): void => { for (const [id, x] of list) { const k = PLANT[id], q = box.plant(x, box.ground.top(x), k >= PLANT.apple, k); if (q) q.g = grown; } };

export function begin(box: Box, start: Start): void {
  const g = box.ground, s = shapes!.starts[start], line = (x: number): number => {
    if (s.slope && x >= s.slope.from) return s.base + Math.min(s.slope.most, (x - s.slope.from) * s.slope.fall);
    let y = s.base;
    for (const [high, wide, shift] of s.waves ?? []) y += high * wave(x, wide, shift);
    for (const [deep, middle, wide] of s.hills ?? []) y += deep * Math.exp(-(((x - middle) / wide) ** 2));
    return Math.min(H, y);
  };
  for (let x = 0; x < W; x++) {
    const top = Math.round(line(x));
    for (let y = top; y < H; y++) g.set(x, y, y > H - 7 + wave(x, 11, 2) * 2 ? STONE : s.sand && x > s.sand.from + (y - top) * s.sand.lean ? SAND : EARTH);
    for (let y = top, n = 0; y < H && n < 40; y++, n++) if (g.mat[y * W + x] === EARTH) g.wet[y * W + x] = s.damp ?? Math.max(0, 16 - (n >> 1));
    if (s.grass) g.grass[top * W + x] = 1 + ((g.rnd() * 5) | 0);
    if (s.water && top > s.water) for (let y = s.water; y < top; y++) g.set(x, y, WATER);
  }
  set(box, s.plants ?? [], s.grown ?? 1);
  for (let i = 0; i < 300 && g.busy; i++) g.step();
  g.wakeAll(); box.take(); box.look();
}
/** The box behind the title: everything at once. */
export function showpiece(box: Box): void {
  begin(box, 'meadow'); const g = box.ground, more = shapes!.showpiece;
  for (const [id, x] of more.homes) box.build(HOME[id], x, 0);
  set(box, more.plants, more.grown);
  for (const q of box.plants) q.g = 1;
  for (let i = 0; i < W; i++) { const y = g.top(i); if (y < H && g.mat[y * W + i] === EARTH && !(y > 0 && g.mat[(y - 1) * W + i] === WATER)) g.grass[y * W + i] = 5 + (i % 4); }
  box.look();
}
