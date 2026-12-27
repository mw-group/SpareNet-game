// The ropes that hold somebody: the one the knotters throw over him, and the one he throws from the rope-spool. Whom they hold, how far
// and how long is worked out in fight/ (rope.ts, `binds` in index.ts); here they are only drawn. A rope that is not tight hangs through.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { DEG, type Body, type Spot } from './types';
import type { Shot } from './fight/types';
import type { World } from './world';

/** Seconds into his strong blow at which the noose leaves the hand, is at its farthest, begins to come back empty and is wound up again; metres it goes. */
export const LEAVES = 0.5; const THERE = 0.64, BACK = 0.95, WOUND = 1.45, FAR = 5;
/** How high it sits on whom it holds, as a part of his height. */
const WAIST = 0.55;
/** Where the spool is while he throws: seconds into the blow, metres before him, metres above the ground. It follows the clip he throws with; another clip wants other numbers. */
const SPOOL: [t: number, out: number, up: number][] = [[0.5, 1.04, 1.39], [0.7, 1.04, 1.39], [0.8, 0.91, 1.26], [0.95, 0.23, 0.94], [1.05, 0.23, 0.94], [1.2, 0.58, 0.99], [1.35, 0.61, 0.91], [1.5, 0.58, 0.83]];
/** Where the hand is that a foe holds its rope with: between which seconds of which move, metres before it, metres above the ground; '' at any other time. It follows the clips; one that is not here holds it before its body. */
const HOLDS: Record<string, Record<string, [from: number, to: number, out: number, up: number]>> = { gatherer: { noose: [1.27, 3.35, 4.5, 1.3], tether: [1.04, 1.45, 4.07, 0.57], '': [0, 0, 2.18, 1.5] }, knotter: { noose: [1.04, 1.8, 1.09, 0.65], '': [0, 0, 0.6, 0.65] } };
const PAINT = '#4b453d', THICK = 0.02, PIECES = 4;

/** How far from the hand the empty noose is, or -1 while it is in the hand. */
export const flown = (t: number): number => (t < LEAVES || t >= WOUND ? -1 : t < THERE ? (FAR * (t - LEAVES)) / (THERE - LEAVES) : t < BACK ? FAR : FAR * (1 - (t - BACK) / (WOUND - BACK)));

const spoolAt = (t: number): [out: number, up: number] => { const i = Math.max(1, SPOOL.findIndex((q) => q[0] >= t)), a = SPOOL[i - 1], b = SPOOL[i], k = Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))); return [a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; };

export class Nooses {
  private stage: Stage3D; private cords: Thing[] = []; private loops: Thing[] = []; private cord = 0; private loop = 0;
  constructor(stage: Stage3D) {
    this.stage = stage;
    stage.model('noose', [{ kind: 'ring', radius: 1, thick: 0.07, sides: 14, color: PAINT }]); stage.model('noose-cord', [{ kind: 'cylinder', radius: THICK, height: 1, sides: 6, at: [0, 0.5, 0], color: PAINT }]);
  }
  private piece(a: Spot, b: Spot): void {
    const it = this.cords[this.cord] ??= this.stage.add('noose-cord'); this.cord++; const x = b.x - a.x, y = b.y - a.y, z = b.z - a.z, long = Math.hypot(x, y, z); if (!it.visible) it.visible = true;
    it.x = a.x; it.y = a.y; it.z = a.z; it.ry = Math.atan2(x, z) * DEG; it.rx = Math.acos(long ? y / long : 1) * DEG; it.scale(1, Math.max(0.01, long), 1);
  }
  /** From one to the other; `slack`: how many metres of it are too much. */
  private span(a: Spot, b: Spot, slack: number, floor: number): void {
    if (slack < 0.1) { this.piece(a, b); return; }
    const deep = Math.min(1.2, slack * 0.5), at = (k: number): Spot => ({ x: a.x + (b.x - a.x) * k, y: Math.max(Math.min(a.y, b.y, floor + THICK), a.y + (b.y - a.y) * k - deep * 4 * k * (1 - k)), z: a.z + (b.z - a.z) * k });
    for (let i = 0; i < PIECES; i++) this.piece(at(i / PIECES), at((i + 1) / PIECES));
  }
  private ring(at: Spot, wide: number): void { const it = this.loops[this.loop] ??= this.stage.add('noose'); this.loop++; if (!it.visible) it.visible = true; it.x = at.x; it.y = at.y; it.z = at.z; it.scale(wide); }
  private waist(b: Body): Spot { return { x: b.x, y: b.y + b.lift + b.tall * WAIST, z: b.z }; }

  /** Where the rope leaves it towards somebody `far` metres away: who is nearer than the hand is drawn in along the arm. */
  private hand(b: Body, far: number): Spot {
    const q = HOLDS[b.sort], m = q?.[b.move], [, , out, up] = m && b.stance === 'act' && b.t >= m[0] && b.t < m[1] ? m : q?.[''] ?? [0, 0, 0, Math.min(b.tall * WAIST, 2.4)], o = Math.min(out, Math.max(0, far - 0.4)), a = b.face / DEG;
    return { x: b.x + Math.sin(a) * o, y: b.y + b.lift + up, z: b.z + Math.cos(a) * o };
  }

  /** Every step. `spool`: whether that is what he holds. */
  update(w: World, spool: boolean): void {
    this.cord = this.loop = 0; const h = w.hero, me = w.rope;
    if (me) {
      const to = this.waist(h), by = me.held, from = by ? this.hand(by, Math.hypot(to.x - by.x, to.z - by.z)) : { x: me.x, y: me.y + 0.06, z: me.z };
      this.ring(to, h.r + 0.08); this.span(from, to, me.taut ? 0 : me.long - Math.hypot(to.x - from.x, to.z - from.z), h.y);
    }
    // One on its way to him, and the rope behind it.
    for (const q of w.parts.flying() as readonly Shot[]) if (q.what === 'noose') { this.ring(q, 0.4); if (q.by) this.span(this.hand(q.by, Math.hypot(q.x - q.by.x, q.z - q.by.z)), q, 0.4, q.by.y); }
    const out = spool && h.stance === 'act' && h.move === 'heavy' && h.t >= LEAVES && h.t < WOUND, a = h.face / DEG, [before, up] = spoolAt(h.t), hand: Spot = { x: h.x + Math.sin(a) * before, y: h.y + up, z: h.z + Math.cos(a) * before }; let caught = false;
    for (const q of w.parts.ties()) {
      if (q.who.hidden) continue; const to = this.waist(q.who); this.ring(to, q.who.r + 0.08);
      if (out && !caught) { caught = true; this.span(hand, to, 0, h.y); }
      // A large one drags the rest of the rope behind it.
      const at = q.at ?? { x: q.who.x - Math.sin(q.who.face / DEG) * 2.2, y: q.who.y, z: q.who.z - Math.cos(q.who.face / DEG) * 2.2 }, from = { x: at.x, y: at.y + 0.05, z: at.z };
      this.span(from, to, q.at ? Math.max(0, 4 - Math.hypot(to.x - from.x, to.z - from.z)) : 1, q.who.y);
    }
    const far = out && !caught ? flown(h.t) : -1;
    if (far >= 0) {
      // Empty it drops where it is and is drawn in over the ground.
      const down = Math.min(1, Math.max(0, (h.t - THERE) / 0.22)), high = SPOOL[0][2] + (1 - SPOOL[0][2]) * Math.min(1, far / FAR), to: Spot = { x: h.x + Math.sin(a) * (before + far), y: h.y + high - (high - 0.06) * down ** 2, z: h.z + Math.cos(a) * (before + far) };
      this.ring(to, 0.34); this.span(hand, to, 0.5 * down, h.y);
    }
    for (let i = this.cord; i < this.cords.length; i++) if (this.cords[i].visible) this.cords[i].visible = false;
    for (let i = this.loop; i < this.loops.length; i++) if (this.loops[i].visible) this.loops[i].visible = false;
  }
}
