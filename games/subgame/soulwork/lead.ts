// Lead that moves or lies about: what was poured on the ground and is cold, what sticks to his legs, the nails he throws, and the blocks that
// come down and stay. What counts is worked out in fight/; here it is only drawn.

import { solid } from './faint';
import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { DEG, type Body } from './types';
import type { Pool, Shot } from './fight/types';
import type { World } from './world';
import { MODELS } from './models';

/** Seconds in which a strip runs together before it is gone. */
const DRIES = 1.2;
/** Strips lie one over the other, each a hair higher than the last. */
const LAYER = 0.007;

type Spill = `${'cold-wide' | 'cold-long' | 'ink'}${number}`;
const SPILLS: Spill[] = (['cold-wide', 'cold-long', 'ink'] as const).flatMap((n) => [0, 1].map((i): Spill => `${n}${i}`));
/** Both are painted (art/pools.py), each outline also the other way round, so that two side by side are not the same. Lead has a broad one and a long one; which it is goes by how many times longer than wide it is. */
const LONG = 2.5;
const spillOf = (q: Pool): Spill => (q.what === 'ink' ? `ink${q.id % 2}` : `cold-${q.long > q.wide * LONG ? 'long' : 'wide'}${q.id % 2}`);
/** Lead shines when it falls and goes dull as it cools; ink stays wet: in so many steps, each too small to be seen, down to this share of its light. */
const COOLS = 24, DULL = 0.64;
/** How far above the ground it lies: over what the walls darken at their feet. */
const LIES = 0.03;
export class Lead {
  private stage: Stage3D; private strips = new Map<Spill, Thing[]>(); private lying: Thing[] = []; private flies: Thing[] = []; private stuck = new Map<number, Thing[]>(); private blocks: { it: Thing; dark: Thing }[] = []; private legs: Thing[] = []; private post: Thing | null = null; private made = new Set<string>();
  private shins: () => Thing[]; private there: (file: string) => boolean;
  /** `shins`: the bones of his lower legs. `there`: whether that file has been fetched. */
  constructor(stage: Stage3D, shins: () => Thing[], there: (file: string) => boolean) { this.stage = stage; this.shins = shins; this.there = there;
    // Made with the stage: the picture they share is let go once the first area stands.
    for (const name of SPILLS) for (let i = name.startsWith('ink') ? COOLS : 0; i <= COOLS; i++) { const v = Math.round(255 * (DULL + (1 - DULL) * i / COOLS)).toString(16).padStart(2, '0'); stage.model(`lead-${name}-${i}`, [{ kind: 'glb', name: name.startsWith('ink') ? 'pool-ink' : name.includes('long') ? 'pool-long' : 'pool-wide', scale: [name.endsWith('1') ? -1 : 1, 1, 1], color: `#${v}${v}${v}` }], { paint: 'clear', image: 'pools', fit: 'file', twoSided: true }); }
  }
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
      if (name === 'nail') s.model('lead-nail', [{ kind: 'box', size: [0.045, 0.045, 0.34], color: '#3a3733' }, { kind: 'box', size: [0.12, 0.12, 0.05], at: [0, 0, -0.17], color: '#8d8981' }]);
      if (name === 'block' && !MODELS['p-load']) s.model('lead-block', [{ kind: 'box', size: [1.5, 1.5, 1.5], at: [0, 0.75, 0], color: '#5b5852' }, { kind: 'box', size: [1.3, 0.1, 1.3], at: [0, 1.52, 0], color: '#a5a199' }]);
      if (name === 'post') s.model('lead-post', [{ kind: 'box', size: [0.17, 2.1, 0.17], at: [0, 1.05, 0], color: '#5a4836' }, { kind: 'box', size: [0.21, 0.16, 0.21], at: [0, 1.95, 0], color: '#55585c' }]);
    }
    return s.add(name === 'shade' ? 'shade' : 'lead-' + name + (/^(cold|ink)/.test(name) ? '-' + COOLS : ''), at ? { parent: at } : {});
  }
  private row<T>(l: readonly T[], things: Thing[], make: () => Thing, put: (it: Thing, q: T, i: number) => void): void {
    for (let i = 0; i < Math.max(l.length, things.length); i++) { const it = things[i] ??= make(), on = i < l.length; if (it.visible !== on) it.visible = on; if (on) put(it, l[i], i); }
  }
  /** `faint`: he is drawn faintly, or not at all; then what sticks to his legs is not drawn either. */
  update(w: World, dt: number, faint = false): void {
    const h = w.hero, p = w.parts;
    // The post he drove into the ground, standing or fallen over.
    const post = p.post(h); if (post || this.post?.visible) { const it = this.post ??= this.add('post'); if (it.visible !== !!post) it.visible = !!post; if (post) { it.x = post.x; it.z = post.z; it.y = post.y + (post.down ? 0.1 : -0.15); it.rx = post.down ? 90 : 0; it.ry = post.x * 50; } }
    for (const name of SPILLS) this.row(p.pools(h).filter((q) => spillOf(q) === name), this.strips.get(name) ?? this.strips.set(name, []).get(name)!, () => this.add(name), (it, q) => { const k = Math.min(1, q.left / DRIES); it.x = q.x; it.y = q.y + LIES + (q.id % 6) * LAYER; if (q.what !== 'ink') it.model(`lead-${name}-${Math.round(Math.max(0, Math.min(1, q.left / q.secs)) ** 0.8 * COOLS)}`); it.z = q.z; it.ry = q.face; it.scale(Math.max(0.05, q.wide * k), 1, q.long); });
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
