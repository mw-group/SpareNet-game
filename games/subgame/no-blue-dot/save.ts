// What stays: hills, thread, shoes, the notebook, and a race that was left half way.
import type { Ctx } from '../../../engine/api/core';
import type { P } from './world';
import { load, store } from './ui';

/** Where the thumb was put and where the feet were. */
export interface Thumb { x: number; y: number; tx: number; ty: number; t: number; leg: number; /** Place in the track. */ at: number; /** Pressed by itself at a flag. */ auto?: boolean }
export interface Run {
  kind: 'race' | 'week' | 'own' | 'blind'; hill: number; /** Which of the three sets of flags; -1 for others. */ set: number; flags: P[]; seed: number; week?: number; blind: boolean;
  leg: number; t: number; x: number; y: number; a: number; steps: number; /** How the map is held. */ turn: number; par: number; track: [x: number, y: number, t: number][]; thumbs: Thumb[]; plan: P[][];
}
export interface Save { begun: boolean; open: number; thread: number; lv: number; best: (number | null)[]; ran: number[]; medals: boolean[]; finds: number[]; notes: string[]; seen: string[]; thumbed: boolean; run: Run | null; own: { hill: number; flags: P[] }; weeks: Record<string, number>; blind: (number | null)[]; lines: P[][]; ended: boolean; dist: number; prints: number; ears: boolean; snap: boolean }
const ten = <V>(v: V): V[] => Array.from({ length: 10 }, () => v);
export const FRESH: Save = { begun: false, open: 1, thread: 0, lv: 0, best: ten(null), ran: ten(0), medals: ten(false), finds: [], notes: [], seen: [], thumbed: false, run: null, own: { hill: 0, flags: [] }, weeks: {}, blind: ten(null), lines: Array.from({ length: 10 }, () => []), ended: false, dist: 0, prints: 0, ears: false, snap: false };
export const open = (ctx: Ctx): Save => load(ctx, FRESH);
export const keep = (ctx: Ctx, k: Save): void => store(ctx, k);
/** Thread for the next stitching of the shoes. */
export const cost = (lv: number): number => 12 + 7 * lv;
/** Standard times of the first flags, seconds: net time over the hill's `ease`; check-hills.mjs prints them. */
export const PAR = [540, 695, 930, 1040, 1250, 1150, 1125, 1425, 1515, 1435];
