// A body from a file (assets.models): it plays the clips of 07 to the clock of the rules. The rules decide when a blow bites; the clip is
// stretched between its own marks so that the edge passes exactly then. It is used like Puppet and BoxFoe.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { TOOLS, inked, type Cut } from './puppet';
import { DEG, type Body } from './types';

/** When the blow of a clip begins and ends to bite. docs/FIGURES.md; the lengths stand in the files. */
export const MARKS: Record<string, [hit: number, miss: number]> = {
  light: [0.33, 0.45], light1: [0.28, 0.38], light2: [0.24, 0.34], light3: [0.4, 0.5], heavy: [0.6, 0.72], 'run-hit': [0.3, 0.42], 'roll-hit': [0.2, 0.3], 'fall-hit': [0.02, 0.1], kill: [0.6, 0.6], backstab: [0.55, 0.55],
};
/** Metres a second at which the feet of a clip do not slide. */
const PACE: Record<string, number> = { walk: 1.6, jog: 4.4, run: 6.6, strafeL: 2.2, strafeR: 2.2, back: 2, 'guard-walk': 2.2 };
/** What to show instead while a clip is not made yet. */
const ELSE: Record<string, string> = {
  light1: 'light', light2: 'light', light3: 'light', 'run-hit': 'light', 'roll-hit': 'light', poke: 'light', 'fall-hit': 'heavy', kill: 'heavy', backstab: 'heavy', 'roll-light': 'roll', 'roll-heavy': 'roll', backstep: 'hurt',
  'hurt-big': 'hurt', killed: 'hurt-big', stabbed: 'hurt-big', down: 'hurt', rise: 'hurt', die: 'down', 'guard-hit': 'guard', 'guard-broken': 'hurt', bounce: 'hurt', parry: 'guard', drink: 'ready', fall: 'ready', land: 'ready', rest: 'ready', climb: 'fall',
  idle: 'ready', walk: 'jog', jog: 'run', strafeL: 'walk', strafeR: 'walk', back: 'walk', guard: 'ready', 'guard-walk': 'walk',
};
/** Hands that hold something the file has itself: the item and the name of its mesh. */
const OWN: Record<string, string> = { sword: 'sword', lid: 'shield' };

const way = (from: number, to: number): number => ((((to - from) % 360) + 540) % 360) - 180;

export class Figure {
  root: Thing; body: Body | null = null; readonly sort: string; readonly high = 0;
  private stage: Stage3D; private man: Thing; private shadow: Thing; private size: number; private known = new Map<string, string>(); private parts: Set<string>;
  private face = 0; private y = 0; private lift = 0; private sink = 0; private nod = 0; private nodTo = 0; private last = ''; private lastT = 0; private calm = 9; private once = ''; private onceT = 0;
  private tool: Record<string, Thing | null> = { right: null, left: null }; private held: Record<string, string> = { right: '-', left: '-' };

  /** `model`: a name in assets.models. `parts`: its meshes that can be shown and hidden. */
  constructor(stage: Stage3D, sort: string, model: string, tall: number, parts: string[] = []) {
    this.stage = stage; this.sort = sort; this.size = tall / 1.8; this.parts = new Set(parts);
    this.root = stage.add(null); this.root.scale(this.size); this.man = stage.add(model, { parent: this.root });
    stage.model('shadow', [{ kind: 'cylinder', radius: 1, height: 0.01, sides: 20, color: '#24211e58', bright: true }], 'clear'); this.shadow = stage.add('shadow');
  }
  set visible(v: boolean) { if (this.root.visible !== v) { this.root.visible = v; this.shadow.visible = v; } }
  get visible(): boolean { return this.root.visible; }
  wear(b: Body): void { this.body = b; this.face = b.face; this.y = b.y; this.lift = b.lift; this.sink = 0; this.last = ''; this.once = ''; this.nod = 0; }
  nudge(to: number, by: number): void { this.nod = by; this.nodTo = to; }
  /** A clip that is seen through once as long as it does nothing else: coming down from a height. */
  show(clip: string): void { this.once = this.clip(clip); this.onceT = 0; }
  remove(): void { this.root.remove(); this.shadow.remove(); }

  hold(right: string, left: string): void {
    for (const [side, name] of [['right', right], ['left', left]] as const) {
      if (this.held[side] === name) continue; this.held[side] = name; this.tool[side]?.remove(); this.tool[side] = null;
      const mesh = side === 'right' ? 'sword' : 'shield', own = OWN[name] === mesh && this.parts.has(mesh); if (this.parts.has(mesh)) this.man.show(mesh, own);
      const blocks = TOOLS[name]; if (own || !blocks?.length) continue;
      // Blocks point along z; in the hand the blade runs along the bone's y.
      this.stage.model('tool-' + name, inked(blocks)); this.tool[side] = this.stage.add('tool-' + name, { parent: this.man.joint(side === 'right' ? 'gripR' : 'gripL'), rx: -90 });
    }
  }

  private clip(name: string): string {
    let c = this.known.get(name); if (c !== undefined) return c;
    c = name; for (let i = 0; i < 6 && !this.man.clips.includes(c); i++) c = ELSE[c] ?? 'ready';
    if (!this.man.clips.includes(c)) c = this.man.clips[0]; this.known.set(name, c); return c;
  }
  /** Which clip, and at which of its moments; without one it runs by itself at `speed`. */
  private which(b: Body, cut: Cut | null, busy: string, v: number): { name: string; at?: number; speed?: number } {
    if (b.stance === 'dead') return { name: 'die', at: b.t };
    if (b.way === 'fall') return { name: 'fall', speed: 1 };
    if (b.way === 'climb') return { name: 'climb', speed: v / 1.6 };
    if (b.way === 'still') return { name: 'rest', speed: 1 };
    if (b.stance === 'act') {
      if (busy === 'roll') return { name: b.move === 'backstep' ? 'backstep' : b.load >= 2 ? 'roll-heavy' : b.load ? 'roll' : 'roll-light', at: b.t };
      return { name: b.move, at: this.along(b.move, b.t, cut) };
    }
    if (b.stance === 'open') return { name: 'guard-broken', at: b.t };
    if (b.stance === 'down') return { name: b.move === 'rise' ? 'rise' : 'down', at: b.t };
    if (b.stance === 'hurt') return { name: ELSE[b.move] ? b.move : 'hurt', at: b.t };
    if (v < 0.3) return { name: b.guard ? 'guard' : this.calm > 5 && b.sort === 'hero' ? 'idle' : 'ready', speed: 1 };
    const a = way(b.face, Math.atan2(b.vx, b.vz) * DEG), side = Math.abs(a);
    const name = side > 130 ? 'back' : side > 50 ? (a > 0 ? 'strafeR' : 'strafeL') : b.guard ? 'guard-walk' : v < 2.8 ? 'walk' : v < 5.6 ? 'jog' : 'run';
    return { name, speed: v / this.size / (PACE[this.clip(name)] ?? PACE[name] ?? 4.4) };
  }
  /** The moment of the clip that belongs to second t of the rules: hit to hit, miss to miss, the rest at its own pace. */
  private along(move: string, t: number, cut: Cut | null): number {
    const m = MARKS[this.clip(move)]; if (!cut || !m || !(cut.reach > 0)) return t;
    if (t < cut.hit) return t / cut.hit * m[0];
    if (t < cut.miss) return m[0] + (t - cut.hit) / Math.max(0.01, cut.miss - cut.hit) * (m[1] - m[0]);
    return m[1] + (t - cut.miss);
  }

  update(dt: number, cut: Cut | null, busy = ''): void {
    const b = this.body; if (!b) return; const v = Math.hypot(b.vx, b.vz), go = b.stop <= 0, rolls = busy === 'roll' && b.stance === 'act';
    if (b.stance === 'idle' && !b.target) this.calm += dt; else this.calm = 0;
    if (go) {
      const face = rolls && v > 0.5 && b.move !== 'backstep' ? Math.atan2(b.vx, b.vz) * DEG : b.face;
      this.face += way(this.face, face) * (rolls ? 1 : 1 - Math.exp(-22 * dt)); this.lift += (b.lift - this.lift) * (1 - Math.exp(-5 * dt));
      const dy = b.y - this.y; this.y += b.way !== 'ground' || Math.abs(dy) > 0.8 ? dy : dy * (1 - Math.exp(-18 * dt));
    }
    let w = this.which(b, cut, busy, v);
    if (this.once && (b.stance !== 'idle' || b.way !== 'ground' || v > 1 || (this.onceT += dt) > 0.65)) this.once = '';
    if (this.once) w = { name: this.once, at: this.onceT };
    const clip = this.clip(w.name), timed = w.at !== undefined, anew = timed && (w.name !== this.last || (w.at as number) < this.lastT - 0.05);
    this.man.play(clip, { loop: !timed, fade: timed ? (b.stance === 'act' && !rolls ? 0.09 : 0.05) : 0.16, restart: anew, flow: !timed });
    this.man.speed = timed || !go ? 0 : Math.max(0.4, Math.min(1.7, w.speed ?? 1));
    if (timed) this.man.time = w.at as number; this.last = w.name; this.lastT = w.at ?? 0;
    if (b.stance === 'dead' && b.sort !== 'hero' && b.t > 2.6) this.sink = Math.min(1, this.sink + dt * 0.5);
    const r = this.root; r.x = b.x; r.z = b.z; r.y = this.y + this.lift - this.sink * 1.2 * this.size; r.ry = this.face;
    this.nod *= Math.exp(-14 * dt); const push = (this.nodTo - this.face) / DEG; r.rx = this.nod * Math.cos(push); r.rz = -this.nod * Math.sin(push);
    const q = this.shadow, wide = b.r * 1.35; q.x = b.x; q.z = b.z; q.y = this.y + 0.03; q.scale(wide, 1, wide);
    const show = this.root.visible && this.sink < 1 && b.way !== 'climb' && b.way !== 'fall'; if (q.visible !== show) q.visible = show;
    if (this.sink >= 1) this.visible = false;
  }
}
