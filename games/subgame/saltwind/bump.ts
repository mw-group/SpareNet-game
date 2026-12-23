// What an aeroplane can fly into: houses, trees, boulders, towers and needles, each in the shape that is seen.
// No pictures here. solids.ts holds the places (written by blender/isles.py together with the models).

import type { PlaneId, V3 } from './flight';
import { HOUSES, ROCKS, TREES } from './solids';
import { ground, POSTS, type Post } from './world';

export type SolidKind = 'house' | 'tree' | 'rock' | Post['kind'];
/** `in` tells whether a point is inside: metres from the middle to the east and north, and the height above the foot. */
export interface Solid { kind: SolidKind; x: number; z: number; foot: number; reach: number; tall: number; in(dx: number, y: number, dz: number): boolean }

const RAD = Math.PI / 180, ROOM = 64;
const round = (kind: SolidKind, x: number, z: number, foot: number, reach: number, tall: number, wide: (y: number) => number): Solid => ({ kind, x, z, foot, reach, tall, in: (dx, y, dz) => Math.hypot(dx, dz) < wide(y) });

function post(p: Post): Solid[] {
  const { x, z, r, top, kind } = p, low = Math.max(ground(x, z).y, 0) - 1, tall = top - low;
  if (kind === 'needle') return [round(kind, x, z, 0, r * 1.2, top, (y) => r * (1.02 - 0.55 * (y / top) ** 1.6))];
  if (kind === 'tower') return [round(kind, x, z, low, 6, 27, (y) => (y < 18 ? 3 : 5.6))];
  if (kind === 'lighthouse') {
    // One stands on a rock in the sea.
    const out = [round(kind, x, z, low, 5.4, tall, (y) => 5.4 - 2 * Math.min(1, y / (tall * 0.78)))];
    if (ground(x, z).on === 'sea') out.push(round('rock', x, z, 0, 15, 5, (y) => 15 - y * 0.8));
    return out;
  }
  // The mill, and its sails in front.
  return [round(kind, x, z, low, 5, 19, (y) => 5 - y * 0.08), { kind, x, z, foot: low, reach: 12.5, tall: 27, in: (dx, y, dz) => Math.abs(dz + 5.4) < 0.7 && Math.hypot(dx, y - 14) < 11.5 }];
}

const rooms = new Map<number, Solid[]>();
const room = (x: number, z: number): number => Math.floor(x / ROOM) * 4096 + Math.floor(z / ROOM);
function keep(s: Solid): void {
  for (let i = Math.floor((s.x - s.reach) / ROOM); i <= Math.floor((s.x + s.reach) / ROOM); i++) {
    for (let j = Math.floor((s.z - s.reach) / ROOM); j <= Math.floor((s.z + s.reach) / ROOM); j++) {
      const k = i * 4096 + j, list = rooms.get(k);
      if (list) list.push(s); else rooms.set(k, [s]);
    }
  }
}
for (const [x, foot, z, w, h, d, turn, roof] of HOUSES) {
  const c = Math.cos(turn * RAD), s = Math.sin(turn * RAD), a = w / 2, b = d / 2;
  keep({ kind: 'house', x, z, foot, reach: Math.hypot(a, b), tall: h + (roof ? a * 0.75 : 0), in: (dx, y, dz) => { const u = Math.abs(dx * c - dz * s); return u < a && Math.abs(dx * s + dz * c) < b && y < h + (roof ? (a - u) * 0.75 : 0); } });
}
// The leaves give a little: only the thick of a tree counts.
for (const [x, foot, z, r, h, shape] of TREES) {
  keep(shape === 1 ? round('tree', x, z, foot, r, h * 1.3, (y) => (y < h * 0.12 ? 0 : r * (1 - y / (h * 1.35))))
    : shape === 2 ? round('tree', x, z, foot, r, h * 1.12, (y) => (y < h * 0.95 ? 0.7 : r * 0.7))
      : round('tree', x, z, foot, r, h, (y) => (y < h * 0.12 ? 0 : r * 0.9 * Math.sqrt(Math.max(0, 1 - ((y / h - 0.52) / 0.5) ** 2)))));
}
for (const [x, foot, z, r, h] of ROCKS) keep(round('rock', x, z, foot, r, h, (y) => r * 0.9 * (1 - y / h)));
for (const p of POSTS) for (const s of post(p)) keep(s);

/** The solid thing a point lies in. */
export function solidAt(x: number, y: number, z: number): Solid | null {
  const list = rooms.get(room(x, z));
  if (list) for (const s of list) { const up = y - s.foot; if (up >= 0 && up < s.tall && Math.abs(x - s.x) < s.reach && Math.abs(z - s.z) < s.reach && s.in(x - s.x, up, z - s.z)) return s; }
  return null;
}

/** A wing as points a little more than a metre apart, from the tip inwards, so that not even a trunk slips between them. */
function wings(half: number, up: number, tip: number, ahead: number): V3[] {
  const out: V3[] = [], n = Math.ceil(half / 1.3);
  for (let i = n; i > 0; i--) { const k = i / n; for (const s of [1, -1]) out.push([s * half * k, up + (tip - up) * k, ahead]); }
  return out;
}
/** Points on the skin of each aeroplane, metres from its middle: right, up, ahead. The first four also meet the hillside. */
export const SKIN: Record<PlaneId, V3[]> = {
  clover: [[0, -0.2, 2.6], [0, 0.3, -4], ...wings(5.2, 0.86, 1.04, 0.3), [0, 1.5, -3.8], [0, -0.7, 0.2], [1.1, -0.95, 0], [-1.1, -0.95, 0]],
  walnut: [[0, -0.3, 4.9], [0, 1, -6.5], ...wings(9, 1.32, 1.78, 0.2), [2.7, 1.2, 2], [-2.7, 1.2, 2], [3, 2.6, -6.2], [-3, 2.6, -6.2], [0, -1.3, 0.5], [1.8, -1.7, 0.1], [-1.8, -1.7, 0.1]],
  pepper: [[0, -0.1, 3], [0, 0.2, -3.4], ...wings(4.2, -0.28, 0.02, 0.1), [0, 1.3, -3.3], [0, -0.5, 0.2], [1.1, -0.85, 0.3], [-1.1, -0.85, 0.3]],
};
