// Seven Keys Till Dawn, from keys, mouse, thumbs or a gamepad to a wish for the rules.

import type { Ctx } from '../../../engine/api/core';
import type { Prefs } from './kit';
import type { Wish } from './rules';

export class Hands {
  /** The use button has to be let go first, because it closed a panel or caught the mouse. */
  latch = true;
  touch = false;
  /** How far the stick is pushed. */
  walks = 0;
  wish: Wish = { x: 0, z: 0, yaw: 0, pitch: 0, run: false, use: false };
  set: Prefs;
  private ctx: Ctx;
  constructor(ctx: Ctx, set: Prefs) { this.ctx = ctx; this.set = set; }

  read(): void {
    const { input } = this.ctx, w = this.wish, move = input.stick('move'), len = (this.walks = Math.hypot(move.x, move.y));
    this.touch = input.device === 'touch';
    if (!input.down('use')) this.latch = false;
    w.x = move.x; w.z = move.y;
    w.run = input.down('run') || (this.touch && len > 0.96);
    w.use ||= input.pressed('use') && !this.latch;
    w.yaw += input.look.x * this.set.turn; w.pitch += input.look.y * this.set.turn;
  }
  /** After a step: what was pressed counts once, what is held goes on. */
  done(): void { Object.assign(this.wish, { yaw: 0, pitch: 0, use: false }); }
}
