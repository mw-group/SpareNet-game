// Bramblepost, what a land shows beyond what all lands have in common. One file per land (look2.ts is the example), listed here.

import type { Part, Thing } from '../../../engine/api/stage3d';
import type { Foe } from './foes';
import { view as valley } from './look1';
import { view as moor } from './look2';
import { view as coast } from './look3';
import { view as pass } from './look4';
import { view as hall } from './look5';
import type { Play } from './play';
import type { Scene } from './scene';
import type { Spot } from './things';
import type { Own, World } from './world';

/** Light behind a window: how far to the left of the middle of the house, how high, how far out, width, height, side it looks to. */
export type Pane = (left: number, y: number, z: number, w: number, h: number, to?: number) => Part[];
/** Everything here is optional. */
export interface View {
  /** The Thing for a spot of a kind of its own; the scene shows and hides it by distance. */
  spot?(s: Spot, y: number): Thing | null;
  /** Another clip for a foe or a person than the usual `clip`; it plays as a loop. Null: the usual one. */
  clip?(who: Foe | Spot, clip: string): string | null;
  /** A clip the courier takes instead of their own: on a sledge, in a boat. It plays as a loop, with empty hands. */
  pose?(): string | null;
  /** The model of what foes throw. */
  spark?: string;
  /** Lights that belong to a model of BUILT and burn at night. */
  lit?(pane: Pane): Record<string, Part[]>;
  /** What grows at a place: `r` is chance from 0 to 1 and seldom under 0.86, `long` and `bloom` come from lush and blooms, `roll` is chance for the size. */
  plant?(kind: string, r: number, long: number, bloom: number, roll: number, x: number, z: number): [model: string, size: number, color?: string] | null;
  /** Models of BUILT that are also drawn far away. A model `m3-boat` with a file `m3-far-boat` changes into that one by itself. */
  far?: RegExp;
  /** After the common things of a frame were moved. */
  update?(dt: number): void;
  /** Sounds, bursts and lines for the events of its own. */
  tell?(n: Own, play: Play): void;
}
export const VIEWS: Record<number, (s: Scene, w: World) => View> = { 1: valley, 2: moor, 3: coast, 4: pass, 5: hall };
