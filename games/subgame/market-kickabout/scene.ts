// Market Kickabout, what stands on the stage: the yard, eight figures, the ball, their shadows, the marks, the viewer.

import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { MINE, TINT, type Stall } from './look';
import { BALL, BAR, CHEER, DEEP, DIVE, DOWN, GOAL, GOALED, HOLD, KICK, LONG, OVER, PLAY, SLIDE, WIDE, way, type Match } from './rules';

const TURN = 180 / Math.PI;
/** The ball is drawn larger than it counts, so that it is never lost from sight. */
const BIG = 1.72;
const soft = (now: number, to: number, rate: number, dt: number): number => now + (to - now) * (1 - Math.exp(-rate * dt));

interface Figure { it: Thing; shadow: Thing; last: string; face: number }

export class Yard {
  readonly stage: Stage3D;
  figures: Figure[] = [];
  private ball: Thing; private roll: Thing; private ballShadow: Thing;
  private rings: Thing[] = []; private arrows: Thing[] = []; private target: Thing; private spot: Thing; private corner: Thing; private holder: Thing;
  private eye = { x: 0, y: 9, z: -14, tx: 0, ty: 0.5, tz: 0, fov: 40 };
  private spin = { x: 0, z: 0 };
  /** Last kind of kick of every figure, told by the match's news. */
  kicks: string[] = [];
  private nets: Thing[] = []; private bulge = [0, 0];

  constructor(ctx: Ctx, stalls: [Stall, Stall]) {
    const g = this.stage = stage3d(ctx, { sky: { top: '#1a1626', horizon: '#241a24', bottom: '#1a1420' } });
    g.add('yard');
    g.card('shade', { image: 'shadow', height: 1, width: 1, origin: 'middle', paint: 'clear' });
    // Nets: the goals' and the one that hangs above the stalls.
    const net = (name: string, w: number, h: number, alpha: string): void => g.model(name, [{ kind: 'plate', points: [[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]], depth: 0.001, color: '#ffffff' + alpha, bright: true }], { paint: 'clear', image: 'net', tile: 0.62 });
    net('net-back', 2 * GOAL + 0.1, 1.76, 'cc'); net('net-side', DEEP, BAR, 'a0'); net('net-top', 2 * GOAL + 0.1, 0.52, 'b0'); net('net-high', 2 * LONG, 2.2, '30');
    for (const s of [-1, 1]) {
      this.nets.push(g.add('net-back', { x: s * (LONG + DEEP), y: 0, z: 0, ry: 90, rx: 0, rz: 0 }));
      g.add('net-top', { x: s * LONG, y: BAR, z: 0, ry: s > 0 ? 90 : -90, rx: 90 });
      for (const z of [-1, 1]) g.add('net-side', { x: s * (LONG + DEEP / 2), z: z * (GOAL + 0.06) });
    }
    g.add('net-high', { x: 0, y: 1.05, z: WIDE + 0.04 });
    // Marks: a ring under the figure of every person with a pointer where he looks, an arrow above him.
    MINE.forEach((color, i) => {
      g.model('ring' + i, [{ kind: 'ring', radius: 0.5, thick: 0.05, sides: 28, color: color, bright: true }, { kind: 'plate', points: [[-0.15, 0.6], [0.15, 0.6], [0, 0.88]], depth: 0.02, turn: [90, 0, 0], color: color, bright: true }], 'shine');
      g.model('arrow' + i, [{ kind: 'cylinder', radius: 0.02, top: 0.17, height: 0.26, sides: 4, color: color, bright: true }], 'shine');
      this.rings.push(g.add('ring' + i, { visible: false })); this.arrows.push(g.add('arrow' + i, { visible: false }));
    });
    g.model('target', [{ kind: 'ring', radius: 0.42, thick: 0.03, sides: 24, color: '#ffffff', bright: true }], 'shine');
    g.model('spot', [{ kind: 'ring', radius: 0.3, thick: 0.035, sides: 20, color: '#ffffff', bright: true }], 'shine');
    g.model('corner', [{ kind: 'ring', radius: 0.24, thick: 0.045, sides: 20, turn: [0, 0, 90], color: '#ff5a3c', bright: true }], 'shine');
    g.model('holder', [{ kind: 'ring', radius: 0.56, thick: 0.07, sides: 28, color: '#ff4a2e', bright: true }], 'shine');
    this.holder = g.add('holder', { visible: false });
    this.target = g.add('target', { visible: false }); this.spot = g.add('spot', { visible: false }); this.corner = g.add('corner', { visible: false });
    for (let i = 0; i < 8; i++) this.figures.push({ it: g.add(stalls[i >> 2] + (i & 3)), shadow: g.add('shade', { y: 0.015, rx: 90, scale: 1.4 }), last: '', face: 0 });
    for (const f of this.figures) f.it.scale(1.14);
    g.card('dot', { image: 'shadow-ball', height: 1, width: 1, origin: 'middle', paint: 'clear' });
    this.ballShadow = g.add('dot', { y: 0.03, rx: 90, scale: 0.6 });
    this.ball = g.add(null); this.roll = g.add('ball', { parent: this.ball });
    this.roll.scale(BIG);
  }

  /** What the figure does right now. */
  private act(m: Match, i: number, v: number): void {
    const a = m.men[i], f = this.figures[i], b = m.ball, keeper = !a.post, over = m.phase === OVER;
    let clip = 'idle', loop = true, speed = 1, fade = 0.14, again = false;
    if (over || m.phase === GOALED) {
      const won = over ? m.winner : m.starts ^ 1;
      if (a.act === DIVE) { clip = f.last; loop = false; } else if (won < 0) clip = 'idle'; else { clip = a.team === won ? 'cheer' : v > 0.6 ? 'run' : 'sad'; fade = 0.3; if (clip === 'cheer') speed = 0.92 + i * 0.03; }
    } else if (a.act === KICK) { clip = keeper ? 'throw' : this.kicks[i] ?? 'pass'; loop = false; fade = 0.04; again = f.last !== clip; }
    else if (a.act === SLIDE) { clip = 'slide'; loop = false; fade = 0.05; }
    else if (a.act === DOWN) { clip = 'fall'; loop = false; fade = 0.06; }
    else if (a.act === DIVE) { clip = -a.dz * way(a.team) > 0 ? 'diveR' : 'diveL'; loop = false; fade = 0.05; }
    else if (a.act === HOLD) { clip = a.t < 0.3 ? 'catch' : 'hold'; loop = a.t >= 0.3; fade = 0.08; }
    else if (a.act === CHEER) clip = 'cheer';
    else if (a.charge > 0.04 && v < 1.6 && !keeper) { clip = 'draw'; loop = false; }
    else if (v > 4.7) { clip = 'sprint'; speed = v / 5.6; }
    else if (v > 0.5) {
      const aside = Math.abs(Math.sin(a.face) * a.vx - Math.cos(a.face) * a.vz);
      if (keeper && v < 3.4 && aside > v * 0.7) { clip = 'step'; speed = 0.6 + v / 3; } else { clip = 'run'; speed = Math.max(0.55, v / 4.1); }
    } else if (keeper && Math.hypot(b.x - a.x, b.z - a.z) < 9) clip = 'ready';
    if (clip !== f.last || again) { f.it.play(clip, { loop: loop, fade: fade, speed: speed, restart: !loop }); f.last = clip; } else if (loop) f.it.speed = speed;
  }

  /** Shows the match. `at` gives the place of a figure (0 to 7) or the ball (8), a little apart from the match while the net catches up. */
  show(m: Match, dt: number, at: (i: number) => [number, number, number]): void {
    for (let i = 0; i < 8; i++) {
      const a = m.men[i], f = this.figures[i], [x, , z] = at(i), v = Math.hypot(a.vx, a.vz);
      let d = (a.face - f.face) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI;
      f.face += d * (1 - Math.exp(-22 * dt));
      f.it.x = x; f.it.z = z; f.it.ry = 90 - f.face * TURN;
      f.shadow.x = x; f.shadow.z = z;
      this.act(m, i, m.phase === 1 ? 0 : v);
    }
    // The ball rolls the way it goes.
    const [x, y, z] = at(8), b = this.ball, dx = x - b.x, dz = z - b.z, l = Math.hypot(dx, dz);
    if (l < 2 && l > 1e-4) { this.spin.x += (dz / BALL / BIG) * TURN; this.spin.z -= (dx / BALL / BIG) * TURN; }
    b.x = x; b.y = y + BALL * (BIG - 1); b.z = z; this.roll.rx = this.spin.x % 360; this.roll.rz = this.spin.z % 360;
    this.ballShadow.x = x; this.ballShadow.z = z; this.ballShadow.scale(0.74 + Math.min(0.5, y * 0.12));
    // A net that caught the ball swings back softly.
    for (let i = 0; i < 2; i++) { this.bulge[i] = soft(this.bulge[i], 0, 3, dt); this.nets[i].x = (i ? 1 : -1) * (LONG + DEEP + this.bulge[i] * 0.22); }
  }
  /** Everyone stands still while the match is paused. */
  freeze(on: boolean): void { if (on !== this.still) { this.still = on; for (const f of this.figures) if (on) f.it.speed = 0; else { f.it.speed = 1; f.last = ''; } } }
  private still = false;
  hitNet(x: number): void { this.bulge[x > 0 ? 1 : 0] = 1; }

  /** The rings of the people: person p moves figure i. */
  marks(who: { p: number; i: number }[], at: (i: number) => [number, number, number], now: number, m: Match): void {
    // Whoever has the ball and is moved by nobody stands on a red ring: the ball itself may be out of sight behind the figure.
    const o = m.owner, held = o >= 0 && m.phase === PLAY && !who.some((q) => q.i === o), h = this.holder;
    h.visible = held;
    if (held) { const [x, , z] = at(o); h.x = x; h.z = z; h.y = 0.035; }
    for (let p = 0; p < 4; p++) {
      const w = who.find((q) => q.p === p), on = !!w && w.i >= 0 && m.phase !== OVER, ring = this.rings[p], arrow = this.arrows[p];
      ring.visible = arrow.visible = on;
      if (!on) continue;
      const [x, , z] = at(w.i);
      ring.x = x; ring.z = z; ring.y = 0.04; ring.ry = 90 - this.figures[w.i].face * TURN;
      arrow.x = x; arrow.z = z; arrow.y = 2.22 + Math.sin(now * 2.2) * 0.04; arrow.ry = 45;
    }
  }
  /** Where a pass would go, where a high ball comes down, which corner a shot goes for. */
  hints(pass: [number, number] | null, land: [number, number] | null, shot: { x: number; y: number; z: number } | null): void {
    const put = (t: Thing, q: [number, number] | null, y: number): void => { t.visible = !!q; if (q) { t.x = q[0]; t.z = q[1]; t.y = y; } };
    put(this.target, pass, 0.045); put(this.spot, land, 0.05);
    this.corner.visible = !!shot;
    if (shot) { this.corner.x = shot.x; this.corner.y = shot.y; this.corner.z = shot.z; }
  }

  /** The viewer glides beside the play; after a goal it goes nearer to the one who shot. */
  look(dt: number, x: number, z: number, near: { x: number; z: number } | null, own: number[] = [], first = false): void {
    const e = this.eye, k = first ? 1e3 : near ? 1.7 : 2.6;
    // Those who are moved from here stay in the picture together with the ball; if they are too far apart the viewer steps back.
    const lo = Math.min(x, ...own), hi = Math.max(x, ...own), half = 6.2, wide = hi - lo > 2 * half, back = wide ? Math.min(1.32, (hi - lo) / (2 * half)) : 1;
    const mid = wide ? (lo + hi) / 2 : Math.max(hi - half, Math.min(lo + half, Math.max(-7.2, Math.min(7.2, x * 0.92))));
    const to = near ? { x: near.x * 0.86, y: 3.6, z: near.z - 6.4, tx: near.x, ty: 0.95, tz: near.z, fov: 40 }
      : { x: mid * 0.97, y: 7.3 * back, z: -11.4 * back + z * 0.52, tx: mid, ty: 0.3, tz: 0.25 + z * 0.62, fov: 36 };
    for (const n of ['x', 'y', 'z', 'tx', 'ty', 'tz', 'fov'] as const) e[n] = soft(e[n], to[n], k, dt);
    this.stage.view.fov = e.fov;
    this.stage.view.look({ x: e.x, y: e.y, z: e.z }, { x: e.tx, y: e.ty, z: e.tz });
  }
}
export const tint = (s: Stall): string => TINT[s];
