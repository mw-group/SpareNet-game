// Market Kickabout, the picture behind the menus: the stalls play among themselves, seen from a little further away.

import * as E from './effects';
import { H, STALLS, W } from './look';
import { Local } from './link';
import type { Screen } from './kit';
import { OVER } from './rules';
import { Yard } from './scene';

export class Attract {
  private yard: Yard; private play: Local; private s: Screen;
  constructor(s: Screen) {
    this.s = s;
    const [a, b] = s.ctx.random.shuffle([...STALLS]);
    this.yard = new Yard(s.ctx, [a, b]);
    this.play = new Local({ mode: 'solo', stalls: [a, b], people: [], skill: [1, 1], seed: s.ctx.random.int(1, 1e9) });
    this.yard.look(1, 0, 0, null, [], true);
    s.box(0, 0, W, H, '#140a1066', 1);
    s.fx.emitter(E.motes, { x: 0, y: 0, rate: 3 });
  }
  update(dt: number): void {
    const { play, yard } = this;
    for (const n of play.update(dt, [])) { if (n.k === 'kick' || n.k === 'pass' || n.k === 'lob') yard.kicks[n.who] = n.k === 'kick' ? 'kick' : 'pass'; if (n.k === 'net') yard.hitNet(n.x); }
    if (play.match.phase === OVER && play.match.men[0].t > 5) this.play = new Local({ mode: 'solo', stalls: ['fish', 'greens'], people: [], skill: [1, 1], seed: this.s.ctx.random.int(1, 1e9) });
    const at = (i: number): [number, number, number] => this.play.at(i), [x, , z] = at(8);
    yard.show(this.play.match, dt, at); yard.look(dt * 0.4, x * 0.6, z, null);
  }
}
