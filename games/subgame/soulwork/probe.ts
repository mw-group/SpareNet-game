// The place where the panel for trying things out hangs on. In the game there is none: this file stays as it is, nobody imports the panel (debug.test.ts; a build leaves *.test.ts out), and nothing of it goes out.
// Only a pack to be played on this machine puts the panel's in place of the last line (art-tool/build/p10/first.sh does it with DEBUG=1).
// check-probe.mjs looks that a built game has nothing of it.

import type { Ctx } from '../../../engine/api/core';
import type { Hud } from './hud';
import type { Screen } from './kit';
import type { Known, Play } from './play';
import type { Scene } from './scene';
import type { World } from './world';

/** What the panel may take hold of. */
export interface Hold {
  play: Play; ctx: Ctx; world: World; scene: Scene; hud: Hud; s: Screen; known: Known[];
  /** The world stands still and the mouse is free; and on again, which also keeps the game. */
  halt(): void; go(): void;
  /** Something was put on, taken off or changed. */
  changed(): void;
  /** To a lamp, as from another lamp. */
  travel(rest: string): void;
  /** A sheet lies open that is not the panel's, or he is dead or on his way. */
  busy(): boolean;
}
export interface Probe {
  /** Once a frame, also while the world stands still. */
  tick(dt: number): void;
  stop(): void;
}
export interface Probing {
  /** Once, before the game has any picture. */
  watch(): void;
  /** Before anything is read from the save, in every scene: here the names under which things are kept can be changed (`ctx.save.get` and `set` may be replaced in place). */
  save(ctx: Ctx): void;
  on(hold: Hold): Probe;
}
export const probe: Probing | null = null as Probing | null;
