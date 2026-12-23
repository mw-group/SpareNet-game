// What a person at the keyboard, the gamepad or the touch screen does with the handlebars.

import type { Ctx } from '../../../engine/api/core';
import type { Hands, Race } from './rules';

/** Who holds the controls: one person with all keys, or the left and the right one of two. */
export type Seat = 'one' | 'left' | 'right';
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Player {
  private steer = 0;
  constructor(private ctx: Ctx, readonly seat: Seat, public aid: boolean) {}

  /** Once a frame, before the steps. */
  read(dt: number, race: Race): Hands {
    const i = this.ctx.input, a = this.seat !== 'right', b = this.seat !== 'left';
    const s = { x: 0, y: 0 };
    if (a) { const v = i.stick('rideA'); s.x += v.x; s.y += v.y; }
    if (b) { const v = i.stick('rideB'); s.x += v.x; s.y += v.y; }
    const down = (name: string): boolean => (a && i.down(name + 'A')) || (b && i.down(name + 'B'));
    const x = clamp(s.x, -1, 1), slide = down('slide'), brake = down('brake') || s.y < -0.6, gas = s.y > 0.35 || down('gas');
    // Keys are all or nothing, handlebars are not: over quickly, and back a little quicker still.
    const rate = x === 0 || x * this.steer < 0 ? 9 : 6;
    this.steer += clamp(x - this.steer, -rate * dt, rate * dt);
    // While the lights count down the throttle belongs to the rider alone: that is the quick start.
    const open = race.time < -0.02 ? gas || slide : gas || (this.aid && !brake);
    return { steer: this.steer, gas: open ? 1 : 0, brake: brake ? 1 : 0, slide };
  }
}
