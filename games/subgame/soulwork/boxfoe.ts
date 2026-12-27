// The foes in blocks: foes/boxes.ts says how every part is put at every moment, this draws it. Same use as Puppet; both go
// when the real figures come.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { BOXES, putAt, type Figure, type Put } from './foes/boxes';
import type { Cut } from './puppet';
import type { Body } from './types';
import { DEG } from './types';

type V = [number, number, number];
const COLORS: Record<string, string> = { skin: '#a59f94', cloth: '#57524c', lead: '#3f3d3c', stone: '#6d6963', iron: '#85827c', face: '#d8d2c5' };
/** What of its state only the pack knows. */
export interface Mood { phase: number; awake: boolean; pose?: string; home?: number; roof?: number; hauls?: boolean; shed: number; now?: number }

/** boxes.ts turns round z first, then x, then y. */
const spin = (v: V, r: V): V => {
  let [x, y, z] = v; const [a, b, c] = [r[0] / DEG, r[1] / DEG, r[2] / DEG];
  [x, y] = [x * Math.cos(c) - y * Math.sin(c), x * Math.sin(c) + y * Math.cos(c)];
  [y, z] = [y * Math.cos(a) - z * Math.sin(a), y * Math.sin(a) + z * Math.cos(a)];
  [x, z] = [x * Math.cos(b) + z * Math.sin(b), z * Math.cos(b) - x * Math.sin(b)];
  return [x, y, z];
};
/** The same turn in the order of the stage: x, z, y. */
const staged = (r: V): V => {
  if (!r[0] || !r[2]) return r;
  const X = spin([1, 0, 0], r), Y = spin([0, 1, 0], r), Z = spin([0, 0, 1], r);
  return [Math.atan2(-Z[1], Y[1]) * DEG, Math.atan2(-X[2], X[0]) * DEG, Math.asin(Math.max(-1, Math.min(1, X[1]))) * DEG];
};

export class BoxFoe {
  root: Thing; body: Body | null = null; readonly sort: string;
  private f: Figure; private joint: Record<string, Thing> = {}; private block: Record<string, Thing> = {}; private now: Record<string, Required<Put>> = {}; private ropes: Thing[] = []; private shadow: Thing;
  private pose = ''; private clock = 0; private face = 0; private y = 0; private lift = 0; private sink = 0;

  constructor(stage: Stage3D, sort: string) {
    this.sort = sort; const f = this.f = BOXES[sort]; this.root = stage.add(null);
    for (const p of f.parts) {
      const t = this.joint[p.id] = stage.add(null, { parent: p.on ? this.joint[p.on] : this.root, x: p.at[0], y: p.at[1], z: p.at[2] });
      // Lines on the ground lie on the ground, whoever draws them: lines.ts.
      if (!p.size || p.id.startsWith('line')) continue;
      const name = `b-${sort}-${p.id}`; stage.model(name, [{ kind: 'box', size: p.size, color: COLORS[p.look], bevel: Math.min(0.05, Math.min(...p.size) * 0.2) }]); this.block[p.id] = stage.add(name, { parent: t });
    }
    stage.model('b-rope', [{ kind: 'box', size: [1, 1, 1], color: '#8c8474' }]); for (const _ of f.ropes ?? []) this.ropes.push(stage.add('b-rope', { parent: this.root }));
    stage.model('shadow', [{ kind: 'cylinder', radius: 1, height: 0.01, sides: 20, color: '#24211e58', bright: true }], 'clear'); this.shadow = stage.add('shadow');
  }
  set visible(v: boolean) { if (this.root.visible !== v) { this.root.visible = v; this.shadow.visible = v; } }
  wear(b: Body): void { this.body = b; this.pose = ''; this.clock = b.id * 0.7; this.now = {}; this.face = b.face; this.y = b.y; this.lift = b.lift; this.sink = 0; }
  /** How high the pose of the moment lifts it. */
  get high(): number { return this.now.all?.m[1] ?? 0; }
  private nod = 0; private nodTo = 0;
  /** Struck without being stopped: leans away from the blow for a moment. `to`: which way it is pushed. */
  nudge(to: number, by: number): void { this.nod = by; this.nodTo = to; }
  remove(): void { this.root.remove(); this.shadow.remove(); }

  private which(b: Body, m: Mood, v: number): [string, number] {
    const f = this.f, has = (n: string): boolean => !!f.poses[n], at = (l: string[]): string => l[Math.min(m.phase, l.length - 1)];
    if (b.stance === 'dead') return ['dead', b.t];
    if (b.stance === 'act') return [has(b.move) ? b.move : at(f.stand), b.t];
    if (b.stance === 'open' || b.stance === 'down') { const n = m.phase && has('open2') ? 'open2' : 'open'; return [has(n) ? n : at(f.stand), b.stance === 'down' ? Math.min(b.t, 1) : b.t]; }
    // Finished off it stays as low as it lay open.
    if (b.stance === 'hurt' && b.move === 'killed' && has('open')) return [m.phase && has('open2') ? 'open2' : 'open', 0.7];
    if (b.stance === 'hurt') return [has('hurt') ? 'hurt' : has('open') ? 'open' : at(f.stand), b.move === 'killed' || b.move === 'stabbed' ? Math.min(b.t, 0.05) : Math.min(b.t, 0.6)];
    if (!m.awake && m.pose && v <= 0.3 && has(m.pose)) return [m.pose, this.clock];
    return [at(v > 0.3 ? f.walk : f.stand), this.clock];
  }

  update(dt: number, cut: Cut | null, mood: Mood): void {
    const b = this.body; if (!b) return; const f = this.f, v = Math.hypot(b.vx, b.vz), go = b.stop <= 0;
    if (go) this.clock += dt * (v > 0.3 ? Math.max(0.6, v / 1.8) : 1);
    const [pose, t] = this.which(b, mood, v), want = putAt(f, pose, t), exact = b.stance === 'act' && !!cut && b.t > cut.hit - 0.03 && b.t < cut.miss + 0.05;
    if (pose !== this.pose) { this.pose = pose; for (const p of f.parts) { const n = this.now[p.id]; if (n) n.r = n.r.map((a, i) => a - Math.round((a - want[p.id].r[i]) / 360) * 360) as V; } }
    const k = exact ? 1 : 1 - Math.exp(-(b.stance === 'act' ? 24 : 12) * dt), to = (a: V, c: V): V => [0, 1, 2].map((i) => a[i] + (c[i] - a[i]) * k) as V;
    if (go) for (const p of f.parts) { const n = this.now[p.id], w = want[p.id]; this.now[p.id] = n ? { r: to(n.r, w.r), m: to(n.m, w.m), s: to(n.s, w.s) } : w; }
    for (const p of f.parts) {
      const n = this.now[p.id], j = this.joint[p.id], q = this.block[p.id], mid = p.mid ?? [0, 0, 0];
      j.x = p.at[0] + n.m[0]; j.y = p.at[1] + n.m[1]; j.z = p.at[2] + n.m[2]; const e = staged(n.r); j.rx = e[0]; j.ry = e[1]; j.rz = e[2];
      if (q && p.id.startsWith('lump')) { const v = +p.id.slice(4) > mood.shed; if (q.visible !== v) q.visible = v; }
      if (q) { q.x = mid[0] * n.s[0]; q.y = mid[1] * n.s[1]; q.z = mid[2] * n.s[2]; q.scale(Math.max(0.001, n.s[0]), Math.max(0.001, n.s[1]), Math.max(0.001, n.s[2])); }
    }
    (f.ropes ?? []).forEach((r, i) => {
      const a = this.point(r.from, r.a), c = this.point(r.to, r.b), d: V = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], l = Math.hypot(...d) || 0.01, q = this.ropes[i];
      q.x = (a[0] + c[0]) / 2; q.y = (a[1] + c[1]) / 2; q.z = (a[2] + c[2]) / 2; q.rx = Math.acos(Math.max(-1, Math.min(1, d[1] / l))) * DEG; q.ry = Math.atan2(d[0], d[2]) * DEG; q.scale(r.thick, l, r.thick);
    });
    if (go) { const d = ((((b.face - this.face) % 360) + 540) % 360) - 180; this.face += d * (1 - Math.exp(-22 * dt)); this.lift += (b.lift - this.lift) * (1 - Math.exp(-5 * dt)); const dy = b.y - this.y; this.y += Math.abs(dy) > 0.8 ? dy : dy * (1 - Math.exp(-18 * dt)); }
    if (b.stance === 'dead' && b.t > 2.6) this.sink = Math.min(1, this.sink + dt * 0.5);
    this.root.x = b.x; this.root.z = b.z; this.root.y = this.y + this.lift - this.sink * b.tall * 0.7; this.root.ry = this.face;
    this.nod *= Math.exp(-14 * dt); const push = (this.nodTo - this.face) / DEG; this.root.rx = this.nod * Math.cos(push); this.root.rz = -this.nod * Math.sin(push);
    // What comes down from above shows its place on the ground, larger and larger.
    const mv = cut as (Cut & { aloft?: readonly [number, number] }) | null, up = b.stance === 'act' && mv?.aloft && b.t < mv.hit + 0.05 ? Math.max(0, Math.min(1, b.t / mv.hit)) : -1;
    const wide = up >= 0 && mv ? b.r + (mv.reach - b.r) * up : b.r * 1.3, q = this.shadow; q.x = b.x; q.z = b.z; q.y = this.y + 0.03; q.scale(wide, 1, wide);
    const show = this.root.visible && this.sink < 1 && b.way !== 'fall'; if (q.visible !== show) q.visible = show; if (this.sink >= 1) this.visible = false;
  }
  /** Where a point of a part is, seen from the feet. */
  private point(id: string, at: V): V {
    let v = at, p = this.f.parts.find((q) => q.id === id);
    while (p) { const n = this.now[p.id], r = spin(v, n.r); v = [r[0] + p.at[0] + n.m[0], r[1] + p.at[1] + n.m[1], r[2] + p.at[2] + n.m[2]]; const on: string | undefined = p.on; p = on ? this.f.parts.find((q) => q.id === on) : undefined; }
    return v;
  }
}
