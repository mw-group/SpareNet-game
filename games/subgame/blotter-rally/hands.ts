// What a person at the keyboard, the gamepad or the touch screen does with the steering wheel.

import type { Ctx } from '../../../engine/api/core';
import type { Hands, Race } from './rules';

/** Who holds the controls: one person with all keys, or the left and the right one of two. */
export type Seat = 'one' | 'left' | 'right';
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Player {
  private steer = 0;
  constructor(private ctx: Ctx, readonly seat: Seat) {}

  /** Once a frame, before the steps. `use` is true in the frame in which the button goes down. */
  read(dt: number, race: Race): Hands {
    const i = this.ctx.input, a = this.seat !== 'right', b = this.seat !== 'left', s = { x: 0, y: 0 };
    if (a) { const v = i.stick('driveA'); s.x += v.x; s.y += v.y; }
    if (b) { const v = i.stick('driveB'); s.x += v.x; s.y += v.y; }
    const down = (n: string): boolean => (a && i.down(n + 'A')) || (b && i.down(n + 'B')), pressed = (n: string): boolean => (a && i.pressed(n + 'A')) || (b && i.pressed(n + 'B'));
    const x = clamp(s.x, -1, 1), slide = down('slide'), back = s.y < -0.6, gas = s.y > 0.35;
    // Keys are all or nothing, a wheel is not: over quickly, and back a little quicker still.
    const rate = x === 0 || x * this.steer < 0 ? 10 : 6;
    this.steer += clamp(x - this.steer, -rate * dt, rate * dt);
    // The kart drives by itself. While the count runs the driver has to press: that is the quick start.
    const open = race.time < -0.02 ? gas || slide : !back;
    return { steer: this.steer, gas: open ? 1 : 0, brake: back ? 1 : 0, slide: slide && race.time > 0, use: pressed('use'), back };
  }
}
