// The way of a blade through the air, drawn from the very numbers the blow is judged by: where the stroke goes, there it touches.
// It follows the edge and is gone at once; nothing flickers.

import type { Stage3D, Thing } from '../../../../engine/api/stage3d';
import type { Body } from '../types';
import { DEG } from '../types';
import { length, turned } from './reach';
import type { Edge, Move } from './types';

/** Degrees of one slice; seconds one is seen; in how many steps it pales, like ink that runs out of the brush. */
const STEP = 24, LASTS = 0.18, STEPS = 8;
/** Across the stroke: from where to where, against its length, and how dark. It thins out towards the hand and has a soft rim. */
const BANDS = [[0.64, 0.8, 0.35], [0.8, 0.96, 1], [0.96, 1, 0.5]];
/** A foe's thrust wider than this comes down from above, and whatever says so itself (Move.stroke): its stroke stands upright, over so many degrees, and ends as the blow lands. */
const CHOP = 0.42, HIGH = 115, LOW = -28, FALLS = 0.16;
/** Strokes that go to the left and to the right: the half of a slice the edge came by first is the paler one. */
type Kind = 'left' | 'right' | 'point';
interface Piece { root: Thing; it: Thing; b: Body; side: number; ahead: number; high: number; t: number; kind: Kind; pale: number }
interface Seen { move: string; t: number }

export class Swish {
  private stage: Stage3D; private free: Record<string, [Thing, Thing][]> = { left: [], right: [], point: [] }; private on: Piece[] = []; private seen = new Map<number, Seen>();
  constructor(stage: Stage3D) {
    this.stage = stage;
    // One slice of a ring, as long as a metre: points of a plate lie in x and minus z when it is laid flat.
    const a = STEP * 0.5 / DEG, at = (r: number, q: number): [number, number] => [Math.sin(q) * r, -Math.cos(q) * r], ink = (dark: number): string => '#23211f' + Math.round(dark).toString(16).padStart(2, '0');
    for (let i = 0; i < STEPS; i++) {
      const dark = 190 * (1 - i / STEPS) ** 1.6, older = 190 * (1 - Math.min(STEPS, i + 0.7) / STEPS) ** 1.6, flat = { depth: 0.001, at: [0, 0, 0] as [number, number, number], turn: [-90, 0, 0] as [number, number, number], bright: true };
      for (const way of [-1, 1]) stage.model((way < 0 ? 'swish-left' : 'swish-right') + i, BANDS.flatMap(([from, to, k]) => [-a, 0].map((q) => ({ kind: 'plate' as const, points: [at(from, q), at(to, q), at(to, q + a), at(from, q + a)], color: ink(((q < 0) === (way < 0) ? dark : older) * k), ...flat }))), 'clear');
      const tail = -0.35 - i * 0.05; stage.model('swish-point' + i, [{ kind: 'plate', points: [[-0.05, tail], [0, -1], [0.05, tail]], color: ink(dark), ...flat }], 'clear');
    }
  }
  /** `age`: how long ago the edge came past here. */
  private put(kind: Piece['kind'], b: Body, e: Edge, angle: number, long: number, age = 0, upright = false, lean = 0): void {
    if (age >= LASTS) return;
    let two = this.free[kind].pop(); if (!two) { const root = this.stage.add(null); two = [root, this.stage.add('swish-' + kind + '0', { parent: root })]; }
    const [root, it] = two, pale = Math.floor(age / LASTS * STEPS); it.ry = angle; root.rz = upright ? 90 + lean : 0; it.scale(kind === 'point' ? Math.max(1, (e.wide ?? 0.2) * 5) : long, 1, long);
    const p: Piece = { root, it, b, side: e.at?.[0] ?? 0, ahead: e.at?.[1] ?? 0, high: upright ? b.tall * 0.72 : e.band ? (e.band[0] + e.band[1]) / 2 : Math.min(1.5, b.tall * 0.62), t: LASTS - age, kind, pale };
    it.model(`swish-${kind}${pale}`); this.go(p); root.visible = true; this.on.push(p);
  }
  /** A stroke stays with the one who makes it, so that it is one stroke also while he steps forward. */
  private go(p: Piece): void { const b = p.b, s = Math.sin(b.face / DEG), c = Math.cos(b.face / DEG), q = p.root; q.x = b.x + c * p.side + s * p.ahead; q.z = b.z - s * p.side + c * p.ahead; q.y = b.y + b.lift + p.high; q.ry = b.face; }
  /** Every frame, for everybody who may strike. `cut` gives the blow a body is in. */
  update(dt: number, bodies: readonly Body[], cut: (b: Body) => unknown): void {
    this.on = this.on.filter((p) => {
      p.t -= dt; if (p.t <= 0) { p.root.visible = false; this.free[p.kind].push([p.root, p.it]); return false; }
      const pale = Math.min(STEPS - 1, Math.floor((1 - p.t / LASTS) * STEPS)); if (pale !== p.pale) { p.pale = pale; p.it.model(`swish-${p.kind}${pale}`); }
      this.go(p); return true;
    });
    for (const b of bodies) {
      const m = b.stance === 'act' ? (cut(b) as Move | null) : null, was = this.seen.get(b.id);
      if (!m || !(m.reach > 0)) { if (was) this.seen.delete(b.id); continue; }
      const old = was && was.move === m.id && was.t <= b.t ? was.t : 0;
      if (b.stop <= 0 && m.stroke !== 'none') for (const e of typeof m.stroke === 'number' ? [m] : [m, ...(m.more ?? [])]) this.trace(b, e, old, m.stroke);
      this.seen.set(b.id, { move: m.id, t: b.t });
    }
  }
  private trace(b: Body, e: Edge & { hit: number; miss: number }, old: number, stroke?: number): void {
    const chop = stroke !== undefined || (b.sort !== 'hero' && e.shape === 'thrust' && (e.wide ?? 0) > CHOP), from = chop ? e.hit - FALLS : e.hit, to = chop ? e.hit + 0.02 : e.miss; if (b.t < from || old > to) return;
    const long = Math.max(0.01, to - from), k0 = Math.max(0, Math.min(1, (old - from) / long)), k1 = Math.min(1, (b.t - from) / long); if (k1 <= k0 && k1 > 0) return;
    // A blow along a line on the ground does not go from side to side: the line itself shows where it falls.
    if (e.shape === 'sweep' && e.path && e.path[0] === e.path[1]) return;
    // The very big ones fall, spit and swallow; only what they swing with a hand leaves a stroke.
    if (e.shape === 'burst' || (b.tall > 3 && e.shape !== 'sweep' && !b.move.startsWith('slap'))) return;
    if (e.shape === 'thrust' && !chop) { if (e.reach > 5) return; this.put('point', b, e, 0, length(e, k1)); return; }
    // Whoever strikes everything in front at once is drawn as if he swept over it.
    const at = (k: number): number => (chop ? HIGH + (LOW - HIGH) * k * k : e.shape === 'sweep' ? turned(e, k) : (e.arc ?? 60) * (1 - 2 * k)), a0 = at(k0), a1 = at(k1), way = Math.sign(a1 - a0) || 1;
    // Every slice is laid once, when the edge enters it, and is as old as the moment the edge was there.
    const slice = (a: number): number => Math.floor(a * way / STEP), since = b.t - Math.max(old, from), reach = chop ? Math.min(e.reach, stroke === undefined ? 2.4 : 3) : e.reach;
    for (let n = slice(a0) + (k0 > 0 ? 1 : 0); n <= slice(a1); n++) { const mid = (n + 0.5) * STEP, share = Math.max(0, Math.min(1, (mid - a0 * way) / Math.max(0.01, (a1 - a0) * way))); this.put(way < 0 ? 'left' : 'right', b, e, mid * way, reach, (1 - share) * since, chop, stroke); }
  }
}
