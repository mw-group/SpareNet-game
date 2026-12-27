// Lead that moves or lies about: what was poured on the ground and is cold, what sticks to his legs, the nails he throws, and the blocks that
// come down and stay. What counts is worked out in fight/; here it is only drawn. The shapes are plain until 03 has painted them.

import { solid } from './faint';
import type { Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import { DEG, type Body } from './types';
import type { Shot } from './fight/types';
import type { World } from './world';
import { MODELS } from './models';

/** Seconds in which a strip runs together before it is gone. */
const DRIES = 1.2;
/** Strips lie one over the other, each a hair higher than the last. */
const LAYER = 0.007;

/** How many outlines there are, so that two strips side by side are not the same. */
const KINDS = 3;
type Spill = `${'cold' | 'ink'}${number}`;
const SPILLS: Spill[] = (['cold', 'ink'] as const).flatMap((n) => Array.from({ length: KINDS }, (_, i): Spill => `${n}${i}`));
/** What was poured, one wide and one long, running from z 0 to z 1: an uneven dark edge, the skin on it, and the folds it threw as it came to a stand, bent the way it ran. */
function spill(kind: number, ink: boolean): Part[] {
  const wave = (t: number, side: number): number => 0.035 * Math.sin(t * 9 + kind * 2.1 + side) + 0.025 * Math.sin(t * 23 + kind * 4.7 + side * 3) + 0.012 * Math.sin(t * 51 + kind + side * 5);
  /** Half its width there: a blunt beginning, a tongue at the end. */
  const half = (t: number, side: number): number => Math.max(0.015, 0.43 * Math.min(1, (t / 0.07) ** 0.5, ((1 - t) / 0.2) ** 0.5) + wave(t, side) * Math.min(1, t * 8, (1 - t) * 8)), n = 22;
  const sheet = (color: string, inner: number, y: number): Part => { const side = (s: number): [number, number][] => Array.from({ length: n + 1 }, (_, i) => { const t = i / n; return [s * Math.max(0.005, half(t, s) - inner), inner / 3 + t * (1 - inner / 1.5)]; }); return { kind: 'plate', points: [...side(1), ...side(-1).reverse()], depth: 0.012, at: [0, y, 0], turn: [90, 0, 0], color }; };
  const fold = (t: number, k: number, y: number, color: string, thick: number): Part => { const u = 0.55 + 0.22 * Math.sin(kind * 3 + k * 2.3), off = 0.04 * Math.sin(k * 4.1 + kind), arc = (d: number): [number, number][] => Array.from({ length: 7 }, (_, i) => { const v = i / 6 * 2 - 1; return [off + v * half(t, 1) * u, t + 0.045 * (1 - v * v) + d * (1 - v * v)]; }); return { kind: 'plate', points: [...arc(0), ...arc(thick).slice(1, -1).reverse()], depth: 0.006, at: [0, y, 0], turn: [90, 0, 0], color }; };
  const [edge, skin, dark, light] = ink ? ['#141312', '#201e1c', '#141312', '#4a4642'] : ['#45433f', '#8b8882', '#64615c', '#b4b1a9'];
  return [sheet(edge, 0, 0), sheet(skin, 0.05, 0.012), ...[0.14, 0.27, 0.37, 0.52, 0.63, 0.77].flatMap((t, k) => { const z = t + 0.02 * Math.sin(k * 5 + kind * 2); return ink ? (k % 2 ? [fold(z, k, 0.024, light, 0.008)] : []) : [fold(z, k, 0.024, dark, 0.014), fold(z + 0.018, k, 0.024, light, 0.02)]; })];
}

export class Lead {
  private stage: Stage3D; private strips = new Map<Spill, Thing[]>(); private lying: Thing[] = []; private flies: Thing[] = []; private stuck = new Map<number, Thing[]>(); private blocks: { it: Thing; dark: Thing }[] = []; private legs: Thing[] = []; private post: Thing | null = null; private made = new Set<string>();
  private shins: () => Thing[]; private there: (file: string) => boolean;
  /** `shins`: the bones of his lower legs. `there`: whether that file has been fetched. */
  constructor(stage: Stage3D, shins: () => Thing[], there: (file: string) => boolean) { this.stage = stage; this.shins = shins; this.there = there; }
  /** The weapons that stand or lie about without him, whose files it takes. */
  needs(w: World): string[] { const p = w.parts, h = w.hero; return [p.nails(h).length || p.flying().some((s) => (s as Shot).what === 'casting-spike') || w.foes.some((f) => p.stuckIn(f) > 0) ? 'casting-spike' : '', p.post(h) ? 'prop-post' : ''].filter((n) => n); }
  /** That file goes: whatever is made of it is taken off, and made anew when it is wanted. */
  strip(file: string): void {
    if (file === 'held-prop-post') { this.post?.remove(); this.post = null; }
    if (file === 'held-casting-spike') { for (const it of [...this.lying, ...this.flies, ...[...this.stuck.values()].flat()]) it.remove(); this.lying = []; this.flies = []; this.stuck.clear(); }
  }

  /** The land with the blocks goes, and their picture with it. */
  clear(): void { for (const b of this.blocks) { b.it.remove(); b.dark.remove(); } this.blocks = []; }

  /** Shapes are made the first time that somebody needs them. */
  private add(name: Spill | 'nail' | 'block' | 'coat' | 'post' | 'shade', at?: Thing): Thing {
    const s = this.stage, own = name === 'nail' ? 'held-casting-spike' : name === 'post' ? 'held-prop-post' : '';
    // The weapon itself, which runs along its y from the hand.
    if (own && MODELS[own] && this.there(own)) { const it = s.add(null, at ? { parent: at } : {}); solid(s.add(own, name === 'nail' ? { parent: it, rx: 90, z: -0.11 } : { parent: it, y: 0.6 }), own); return it; }
    if (name !== 'shade' && !this.made.has(name)) {
      this.made.add(name);
      if (name.startsWith('cold') || name.startsWith('ink')) s.model('lead-' + name, spill(+name.slice(-1), name.startsWith('ink')));
      if (name === 'nail') s.model('lead-nail', [{ kind: 'box', size: [0.045, 0.045, 0.34], color: '#3a3733' }, { kind: 'box', size: [0.12, 0.12, 0.05], at: [0, 0, -0.17], color: '#8d8981' }]);
      if (name === 'block' && !MODELS['p-load']) s.model('lead-block', [{ kind: 'box', size: [1.5, 1.5, 1.5], at: [0, 0.75, 0], color: '#5b5852' }, { kind: 'box', size: [1.3, 0.1, 1.3], at: [0, 1.52, 0], color: '#a5a199' }]);
      if (name === 'post') s.model('lead-post', [{ kind: 'box', size: [0.17, 2.1, 0.17], at: [0, 1.05, 0], color: '#5a4836' }, { kind: 'box', size: [0.21, 0.16, 0.21], at: [0, 1.95, 0], color: '#55585c' }]);
      if (name === 'coat') s.model('lead-coat', [{ kind: 'cylinder', radius: 0.085, top: 0.07, height: 0.3, sides: 8, at: [0, 0.2, 0], color: '#c4c1ba' }]);
    }
    return s.add(name === 'shade' ? 'shade' : 'lead-' + name, at ? { parent: at } : {});
  }
  private row<T>(l: readonly T[], things: Thing[], make: () => Thing, put: (it: Thing, q: T, i: number) => void): void {
    for (let i = 0; i < Math.max(l.length, things.length); i++) { const it = things[i] ??= make(), on = i < l.length; if (it.visible !== on) it.visible = on; if (on) put(it, l[i], i); }
  }
  /** `faint`: he is drawn faintly, or not at all; then what sticks to his legs is not drawn either. */
  update(w: World, dt: number, faint = false): void {
    const h = w.hero, p = w.parts;
    // The post he drove into the ground, standing or fallen over.
    const post = p.post(h); if (post || this.post?.visible) { const it = this.post ??= this.add('post'); if (it.visible !== !!post) it.visible = !!post; if (post) { it.x = post.x; it.z = post.z; it.y = post.y + (post.down ? 0.1 : -0.15); it.rx = post.down ? 90 : 0; it.ry = post.x * 50; } }
    for (const name of SPILLS) this.row(p.pools(h).filter((q) => `${q.what === 'ink' ? 'ink' : 'cold'}${q.id % KINDS}` === name), this.strips.get(name) ?? this.strips.set(name, []).get(name)!, () => this.add(name), (it, q) => { const k = Math.min(1, q.left / DRIES); it.x = q.x; it.y = q.y + 0.01 + (q.id % 6) * LAYER; it.z = q.z; it.ry = q.face; it.scale(Math.max(0.05, q.wide * k), 1, q.long); });
    this.row(p.nails(h).flatMap((n) => Array.from({ length: Math.min(3, n.count) }, (_, i) => ({ ...n, i }))), this.lying, () => this.add('nail'), (it, q) => { it.x = q.x + (q.i - 1) * 0.13; it.y = q.y + 0.05; it.z = q.z + (q.i % 2) * 0.1; it.ry = q.x * 200 + q.i * 70; });
    this.row((p.flying() as readonly Shot[]).filter((s) => s.what === 'casting-spike'), this.flies, () => this.add('nail'), (it, s) => { it.x = s.x; it.y = s.y; it.z = s.z; it.ry = Math.atan2(s.vx, s.vz) * DEG; it.rx = -Math.atan2(s.vy, Math.hypot(s.vx, s.vz)) * DEG; });
    this.holds(w); const on = !!h.mired && h.stance !== 'dead' && !faint; if (on && !this.legs.length) this.legs = this.shins().map((j) => this.add('coat', j)); for (const it of this.legs) if (it.visible !== on) it.visible = on;
    const down = p.lumps?.(h) ?? [];
    for (let i = 0; i < Math.max(down.length, this.blocks.length); i++) {
      const b = this.blocks[i] ??= { it: this.add('block'), dark: this.add('shade') }, q = down[i], show = !!q; if (b.it.visible !== show) b.it.visible = show; if (b.dark.visible !== (show && !q!.down)) b.dark.visible = show && !q!.down; if (!q) continue;
      // Its shadow grows, and in the last half second it falls.
      const k = q.down ? 0 : Math.min(1, q.left / 0.5), size = q.r / 0.75; b.it.scale(size); b.it.x = b.dark.x = q.x; b.it.z = b.dark.z = q.z; b.it.y = q.y + k * k * 14; b.it.ry = q.id * 37; b.dark.y = q.y + 0.05; b.dark.scale(q.r * (0.25 + 0.75 * (1 - q.left / Math.max(0.01, q.secs))));
    }
  }
  /** Nails that hold in a foe stand out of its breast, one beside the other. */
  private holds(w: World): void {
    const seen = new Set<number>();
    for (const f of w.foes) {
      const n = f.stance === 'dead' || f.hidden ? 0 : Math.min(5, w.parts.stuckIn(f)); if (!n) continue; seen.add(f.id); const l = this.stuck.get(f.id) ?? []; this.stuck.set(f.id, l);
      while (l.length < n) l.push(this.add('nail')); l.forEach((it, i) => { const on = i < n; if (it.visible !== on) it.visible = on; if (on) this.stand(it, f, i); });
    }
    for (const [id, l] of this.stuck) if (!seen.has(id)) { for (const it of l) it.remove(); this.stuck.delete(id); }
  }
  private stand(it: Thing, f: Body, i: number): void { const a = f.face / DEG + (i - 2) * 0.35, r = f.r * 0.7; it.x = f.x + Math.sin(a) * r; it.y = f.y + f.lift + f.tall * (0.55 + (i % 2) * 0.12); it.z = f.z + Math.cos(a) * r; it.ry = a * DEG + 180; it.rx = 12; }
}
