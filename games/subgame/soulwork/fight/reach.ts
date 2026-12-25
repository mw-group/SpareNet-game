// What a blow touches: edges that sweep, points that shoot forward, rings that grow. Seen from the one who strikes.

import type { Body } from '../types';
import { DEG } from '../types';
import type { Edge } from './types';

export const angle = (a: number): number => (((a % 360) + 540) % 360) - 180;
export const bearing = (a: { x: number; z: number }, b: { x: number; z: number }): number => Math.atan2(b.x - a.x, b.z - a.z) * DEG;
export const flat = (a: { x: number; z: number }, b: { x: number; z: number }): number => Math.hypot(b.x - a.x, b.z - a.z);
/** How far a and b stand apart, from skin to skin. */
export const gap = (a: Body, b: Body): number => flat(a, b) - a.r - b.r;

/** How long a thrust is at that share of its time: out fast, then held. */
export const length = (e: Edge, k: number): number => e.reach * Math.min(1, 0.45 + k * 0.9);
/** The angle of a sweeping edge at that share of its time: slow, fast, slow. */
export const turned = (e: Edge, k: number): number => { const p = e.path ?? [60, -60]; return p[0] + (p[1] - p[0]) * k * k * (3 - 2 * k); };

/** Whether the edge touches o while its time runs from k0 to k1 (0 at the beginning, 1 at the end). */
export function touches(b: Body, e: Edge, o: Body, k0: number, k1: number): boolean {
  const s = Math.sin(b.face / DEG), c = Math.cos(b.face / DEG), side = e.at?.[0] ?? 0, ahead = e.at?.[1] ?? 0;
  const px = b.x + c * side + s * ahead, pz = b.z - s * side + c * ahead;
  const [low, high] = e.band ?? [0, 2.2], y = b.y;
  if (o.y > y + high + 0.3 || o.y + o.tall < y + low) return false;
  const dx = o.x - px, dz = o.z - pz, d = Math.hypot(dx, dz), inner = e.inner ?? 0;
  if (d + o.r < inner) return false;
  if (e.shape === 'burst') return d - o.r <= e.reach * Math.min(1, 0.35 + k1 * 0.8);
  if (e.shape === 'thrust') {
    const right = dx * c - dz * s, on = dx * s + dz * c;
    return Math.abs(right) <= (e.wide ?? 0.25) + o.r && on > 0 && on - o.r <= length(e, k1) && on + o.r >= inner;
  }
  if (d - o.r > e.reach) return false;
  // Standing on one's feet it is met from everywhere.
  if (d < o.r * 0.6) return true;
  const a = angle(Math.atan2(dx, dz) * DEG - b.face), half = Math.asin(Math.min(1, o.r / d)) * DEG;
  if (e.shape !== 'sweep') return Math.abs(a) <= (e.arc ?? 60) + half;
  const from = turned(e, k0), to = turned(e, k1), lo = Math.min(from, to) - half, hi = Math.max(from, to) + half;
  // A sweep may go further round than half a circle.
  return [a - 360, a, a + 360].some((q) => q >= lo && q <= hi);
}

/** Where the blade meets the other one, for sparks and sounds. */
export function meet(b: Body, o: Body): { x: number; y: number; z: number } {
  const d = Math.max(0.01, flat(b, o)), k = Math.max(0, d - o.r * 0.8) / d;
  return { x: b.x + (o.x - b.x) * k, y: o.y + Math.min(o.tall * 0.65, 1.7), z: b.z + (o.z - b.z) * k };
}
