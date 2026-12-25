// The players of the computer, in three strengths. They hold the same controls as a person and see the ball a little late.
import { LONG, spot, WIDE } from './ball';
import { REST, type Match, type Wish } from './match';

export type Level = 0 | 1 | 2;
/** Everybody meets the same rivals, and the computer's players beside people are as strong. Only the title shows weaker ones. */
export const STRENGTH: Level = 2;
interface Skill { see: number; run: number; force: number; /** Spread of the moment of pressing, seconds. */ time: number; attack: number; block: number; clever: number; serve: [number, number]; miss: number }
const SKILL: Skill[] = [
  { see: 0.32, run: 0.84, force: 0.78, time: 0.15, attack: 0.6, block: 0, clever: 0.2, serve: [0.3, 0.6], miss: 0.06 },
  { see: 0.22, run: 0.93, force: 0.88, time: 0.1, attack: 0.8, block: 0.3, clever: 0.45, serve: [0.4, 0.72], miss: 0.03 },
  { see: 0.12, run: 1.04, force: 1.02, time: 0.055, attack: 0.95, block: 0.6, clever: 0.85, serve: [0.55, 0.82], miss: 0 },
];
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Bot {
  private n = -1; private when = 0; private soft = false; private aim = { x: 0, z: 0 }; private blocks = false; private blind = false; private off = { x: 0, z: 0 }; private power = 0; private pressed = false; private wait = 0;
  private game: Match; readonly me: number; private level: Level; private next: () => number; private kind: boolean;
  /** `kind`: the partner of a person, who sets well for him. */
  constructor(game: Match, me: number, level: Level, next: () => number, kind = false) {
    this.game = game; this.me = me; this.level = level; this.next = next; this.kind = kind;
    const m = game.men[me], k = SKILL[level]; m.run *= kind ? Math.max(k.run, 0.93) : k.run; m.force *= k.force; m.help = false;
  }
  private rnd(): number { return (this.next() + this.next() + this.next() - 1.5) * 1.33; }

  /** Once for every flight: what to do with it. */
  private think(): void {
    const g = this.game, k = SKILL[this.level], s = g.side(this.me);
    this.n = g.n; this.pressed = false; this.when = this.rnd() * (this.kind ? Math.min(k.time, 0.09) : k.time); this.soft = false; this.blind = !this.kind && this.next() < k.miss;
    this.off = { x: this.rnd() * 0.25, z: this.rnd() * 0.25 };
    this.blocks = this.next() < k.block;
    // Where the others are not.
    const foes = g.men.filter((m) => m.team !== g.men[this.me].team);
    let best = -9, at = { x: 0, z: 0 };
    for (const x of [1, 0, -1]) for (const z of [-1, -0.5, 0, 0.5, 1]) {
      const px = -s * (x > 0 ? LONG - 0.75 : x < 0 ? 3 : 4.8), pz = z * (WIDE - 0.55), d = Math.min(...foes.map((m) => Math.hypot(m.x - px, m.z - pz))) * k.clever + this.next() * 3 * (1.15 - k.clever);
      if (d > best) { best = d; at = { x, z }; }
    }
    this.aim = at;
    if (this.next() > k.attack) this.soft = true;
    else if (k.clever > 0.4 && this.next() < 0.14) { this.soft = true; this.aim.x = foes.every((m) => Math.abs(m.x) > 2.8) ? 0 : 1; }
  }

  hands(dt: number): Wish {
    const g = this.game, i = this.me, m = g.men[i], s = g.side(i), k = SKILL[this.level], w: Wish = { ...REST };
    if (g.phase === 'serve') {
      if (g.server !== i) { this.wait = 0; this.power = 0; return w; }
      this.wait += dt;
      if (!this.power) { this.power = k.serve[0] + this.next() * (k.serve[1] - k.serve[0]); this.aim = { x: 0, z: this.next() * 1.6 - 0.8 }; }
      if (this.wait > 1.3) { w.hold = g.power < this.power; w.hit = g.power === 0; if (w.hit) w.hold = true; }
      w.z = 0; return w;
    }
    this.power = 0;
    if (g.phase === 'toss') { w.z = this.aim.z; return w; }
    if (g.phase !== 'play') return w;
    if (this.n !== g.n) this.think();
    const go = (x: number, z: number, near = 0.12): void => { const dx = x - m.x, dz = z - m.z, d = Math.hypot(dx, dz); if (d > near) { const v = Math.min(1, d * 2.2); w.x = (dx / d) * v * -s; w.z = (dz / d) * v; } };
    const seen = g.t > (this.game.touches > 0 ? k.see * 0.5 : k.see);
    if (g.to === i && g.plan) {
      const p = g.plan, end = spot(g.path!, g.path!.end), out = Math.abs(end.x) > LONG + 0.35 || Math.abs(end.z) > WIDE + 0.35;
      if (!seen) return w;
      // A ball that flies out is left alone.
      if (g.touches === 0 && out && k.clever > 0.3) return w;
      if (this.blind && g.touches === 0) { go(p.x + s * 1.6, p.z, 0.3); return w; }
      const spike = p.kind === 'spike';
      if (spike && g.t < p.press - 0.45) go(p.x + s * 1.5, p.z); else go(p.x + s * (spike ? 0.6 : 0.2) + this.off.x, p.z + this.off.z);
      if (!this.pressed && g.t > p.press + clamp(this.when, -0.38, 0.12)) { this.pressed = true; if (this.soft && g.touches === 2) w.soft = true; else w.hit = true; }
      if (this.pressed) { w.x = g.touches === 2 ? this.aim.x : 0; w.z = g.touches === 2 ? this.aim.z : 0; }
      return w;
    }
    const ours = g.to >= 0 && g.men[g.to].team === m.team, h = g.home(i);
    if (ours) {
      // The partner plays the ball: be where the next one will be.
      if (g.touches === 0) go(s * 1.7, h.z * 0.45, 0.3); else if (g.touches === 1) go(s * 3.0, h.z * 1.05, 0.3); else go(s * 3.3, h.z, 0.3);
      return w;
    }
    // The others have it. The one nearer to their hitter may go up to the net.
    const them = g.to, plan = g.plan;
    if (them >= 0 && g.touches === 2 && plan?.kind === 'spike' && this.blocks && !this.kind) {
      const mate = g.men[g.partner(i)], mine = Math.abs(m.z - plan.z) <= Math.abs(mate.z - plan.z);
      if (mine) { go(s * 0.55, plan.z, 0.06); if (g.t > plan.t - 0.2 + this.when * 0.5 && m.air < 0 && Math.abs(m.x) < 1.3) w.hit = true; return w; }
      go(s * 4.1, plan.z * -0.35, 0.2); return w;
    }
    go(h.x + s * (g.touches === 2 ? 0.5 : 0), h.z, 0.25);
    return w;
  }
}
