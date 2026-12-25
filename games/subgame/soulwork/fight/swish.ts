// The way of a blade through the air, drawn from the very numbers the blow is judged by: where the stroke goes, there it touches.
// It follows the edge and is gone at once; nothing flickers.

import type { Stage3D, Thing } from '../../../../engine/api/stage3d';
import type { Body } from '../types';
import { DEG } from '../types';
import { length, turned } from './reach';
import type { Edge, Move } from './types';

/** Degrees of one slice; seconds one is seen; how it pales, like ink that runs out of the brush. */
const STEP = 6, LASTS = 0.15, PALE = ['b0', '70', '30'];
interface Piece { it: Thing; t: number; thrust: boolean; pale: number }
interface Seen { move: string; t: number; from: number }

export class Swish {
  private stage: Stage3D; private free: Record<string, Thing[]> = { blade: [], point: [] }; private on: Piece[] = []; private seen = new Map<number, Seen>();
  constructor(stage: Stage3D) {
    this.stage = stage;
    // One slice of a ring, as long as a metre: points of a plate lie in x and minus z when it is laid flat.
    const a = STEP * 0.5 / DEG, at = (r: number, q: number): [number, number] => [Math.sin(q) * r, -Math.cos(q) * r];
    PALE.forEach((alpha, i) => {
      const color = '#23211f' + alpha, inner = 0.66 + i * 0.09;
      stage.model('swish-blade' + i, [{ kind: 'plate', points: [at(inner, -a), at(1, -a), at(1, a), at(inner, a)], depth: 0.001, at: [0, 0, 0], turn: [-90, 0, 0], color, bright: true }], 'clear');
      stage.model('swish-point' + i, [{ kind: 'plate', points: [[-0.05, -0.35 - i * 0.12], [0, -1], [0.05, -0.35 - i * 0.12]], depth: 0.001, at: [0, 0, 0], turn: [-90, 0, 0], color, bright: true }], 'clear');
    });
  }
  private put(kind: 'blade' | 'point', b: Body, e: Edge, angle: number, long: number): void {
    const it = this.free[kind].pop() ?? this.stage.add('swish-' + kind + '0'), s = Math.sin(b.face / DEG), c = Math.cos(b.face / DEG), side = e.at?.[0] ?? 0, ahead = e.at?.[1] ?? 0;
    it.x = b.x + c * side + s * ahead; it.z = b.z - s * side + c * ahead; it.y = b.y + b.lift + (e.band ? (e.band[0] + e.band[1]) / 2 : Math.min(1.5, b.tall * 0.62)); it.ry = b.face + angle;
    it.scale(kind === 'point' ? Math.max(1, (e.wide ?? 0.2) * 5) : long, 1, long); it.model('swish-' + kind + '0'); it.visible = true; this.on.push({ it, t: LASTS, thrust: kind === 'point', pale: 0 });
  }
  /** Every frame, for everybody who may strike. `cut` gives the blow a body is in. */
  update(dt: number, bodies: readonly Body[], cut: (b: Body) => unknown): void {
    this.on = this.on.filter((p) => {
      p.t -= dt; const pale = Math.min(2, Math.floor((1 - p.t / LASTS) * 3)); if (p.t > 0) { if (pale !== p.pale) { p.pale = pale; p.it.model(`swish-${p.thrust ? 'point' : 'blade'}${pale}`); } return true; }
      p.it.visible = false; this.free[p.thrust ? 'point' : 'blade'].push(p.it); return false;
    });
    for (const b of bodies) {
      const m = b.stance === 'act' ? (cut(b) as Move | null) : null, was = this.seen.get(b.id);
      if (!m || !(m.reach > 0)) { if (was) this.seen.delete(b.id); continue; }
      const old = was && was.move === m.id && was.t <= b.t ? was.t : 0;
      if (b.stop <= 0) for (const e of [m, ...(m.more ?? [])]) this.trace(b, e, old);
      this.seen.set(b.id, { move: m.id, t: b.t, from: 0 });
    }
  }
  private trace(b: Body, e: Edge & { hit: number; miss: number }, old: number): void {
    if (b.t < e.hit || old > e.miss) return;
    const long = Math.max(0.01, e.miss - e.hit), k0 = Math.max(0, Math.min(1, (old - e.hit) / long)), k1 = Math.min(1, (b.t - e.hit) / long); if (k1 <= k0 && k1 > 0) return;
    // The very big ones fall, spit and swallow; only what they swing with a hand leaves a stroke.
    if (e.shape === 'burst' || (b.tall > 3 && e.shape !== 'sweep' && !b.move.startsWith('slap'))) return;
    if (e.shape === 'thrust') { if (e.reach > 5) return; this.put('point', b, e, 0, length(e, k1)); return; }
    // Whoever strikes everything in front at once is drawn as if he swept over it.
    const at = (k: number): number => (e.shape === 'sweep' ? turned(e, k) : (e.arc ?? 60) * (1 - 2 * k)), a0 = at(k0), a1 = at(k1), way = Math.sign(a1 - a0) || 1;
    for (let q = Math.round(a0 / STEP); q * STEP * way < a1 * way; q += way) this.put('blade', b, e, q * STEP, e.reach);
  }
}
