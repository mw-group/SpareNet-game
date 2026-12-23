// Bramblepost, the measures of the high pass that ground, rules and pictures share: the cable, its cabins, the long slope.

import { mix, type Road } from './land';

/** The cable, from west to east along z = 30: where it is carried, how high it lies there, and how far each of its two ropes runs beside the middle. */
export const LINE_Z = 30;
export const ROPE: [x: number, y: number, off: number][] = [[-24, 64.6, 1.25], [8, 66, 2.7], [40, 67.4, 2.7], [122, 72, 2.7], [170, 75, 2.7], [262, 84, 2.7]];
/** The long slope for the sledge, from its top to its foot. */
export const SLOPE: Road = { wide: 6.5, points: [[-54, -84, 44.6], [-84, -108, 34], [-116, -130, 22.5], [-140, -145, 14]] };
/** The parts of the cable that a lever moves: where its cabins stand when they stand well, and by how much they are off, pull after pull. */
export interface Stretch { lever: string; at: number[]; off: number[] }
export const STRETCHES: Stretch[] = [
  { lever: 'lever-1', at: [-16, -10, -4, 2], off: [4.6, 0] },
  { lever: 'lever-2', at: [13, 19.7, 26.4, 33.1], off: [4.6, -4.6, 0] },
  { lever: 'lever-3', at: [45, 51.3, 57.6], off: [-4.4, 0] },
];
/** Where cabin four hangs. */
export const FOUR = 63.9;
/** Length of a cabin against its file, and the height of its roof and floor against the rope. */
export const CABIN = { long: 1.25, roof: -1.3, floor: -3.47 };
export function ropeAt(x: number): { y: number; off: number } { const i = Math.max(0, ROPE.findIndex((p, k) => k + 1 < ROPE.length && x <= ROPE[k + 1][0])), a = ROPE[i], b = ROPE[i + 1], t = Math.max(0, Math.min(1, (x - a[0]) / (b[0] - a[0]))); return { y: mix(a[1], b[1], t), off: mix(a[2], b[2], t) }; }
/** The crooked mast on the ridge that carries the line of the bells; `lean` in degrees. */
export const MAST = { x: 91, y: 77.6, z: 113, ry: 0, lean: 6 };
