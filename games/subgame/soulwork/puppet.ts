// Bodies made of blocks, for the time before the real figures: jointed like a person, posed by what the rules say, so that every blow
// can be read on the screen exactly as it is judged. The real figures take the place of this file; nothing else needs to change.

import type { Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import type { Body } from './types';
import { wash } from './tone';
import { DEG } from './types';

/** What the picture has to know of a blow: the times and the shape of its edge. */
export interface Cut { hit: number; miss: number; free: number; reach: number; arc?: number; shape?: string; path?: readonly [number, number]; force?: number; grab?: boolean; dir?: number }

type Turn = [rx: number, ry: number, rz: number];
interface Pose { up: number; tip: number; lean: number; twist: number; tilt: number; head: number; armR: Turn; foreR: number; handR: number; armL: Turn; foreL: number; handL: number; legR: number; shinR: number; legL: number; shinL: number }
const REST: Pose = { up: 0, tip: 0, lean: 4, twist: 0, tilt: 0, head: 0, armR: [-14, 8, 6], foreR: -38, handR: 20, armL: [-8, -8, -6], foreL: -30, handL: 0, legR: 0, shinR: 4, legL: 0, shinL: 4 };

/** How a body is built. Lengths are shares of its height. */
export interface Build { cloth: string; dark: string; skin: string; wide: number; belly?: number; arm?: number; head?: number; tool?: Part[]; left?: Part[]; back?: Part[]; hang?: Part[] }

const box = (size: [number, number, number], at: [number, number, number], color: string, bevel = 0.03): Part => ({ kind: 'box', size, at, color, bevel });
export const TOOLS: Record<string, Part[]> = {
  sword: [box([0.04, 0.04, 0.22], [0, 0, 0], '#3a2f28'), box([0.2, 0.05, 0.05], [0, 0, 0.13], '#6d6a62'), box([0.025, 0.07, 0.86], [0, 0, 0.58], '#c3c8cc', 0.01)],
  maul: [box([0.05, 0.05, 1.35], [0, 0, 0.42], '#4a3a2c'), box([0.3, 0.42, 0.3], [0, 0, 1.15], '#6b6e74', 0.06)],
  pole: [box([0.045, 0.045, 2.3], [0, 0, 0.55], '#8a7a58'), box([0.05, 0.09, 0.4], [0, 0, 1.8], '#c3c8cc', 0.01), box([0.3, 0.04, 0.04], [0, 0, 1.55], '#8a7a58')],
  hook: [box([0.04, 0.04, 0.5], [0, 0, 0.18], '#4a3a2c'), box([0.04, 0.2, 0.05], [0, 0.06, 0.45], '#aab0b4', 0.01)],
  shears: [box([0.03, 0.06, 0.6], [0, 0, 0.3], '#c3c8cc', 0.01)],
  lid: [box([0.6, 0.75, 0.05], [0, 0, 0.1], '#7a5f40'), box([0.6, 0.06, 0.07], [0, 0.2, 0.1], '#55585c'), box([0.6, 0.06, 0.07], [0, -0.2, 0.1], '#55585c')],
  door: [box([0.8, 1.35, 0.08], [0, 0, 0.12], '#62666c')],
  pendulum: [box([0.05, 0.03, 1.2], [0, 0, 0.42], '#8a7a58'), box([0.38, 0.06, 0.38], [0, 0, 1.08], '#9a8450', 0.05)],
  'coat-stand': [box([0.05, 0.05, 2], [0, 0, 0.5], '#4a3a2c'), box([0.44, 0.04, 0.05], [0, 0, 1.36], '#4a3a2c'), box([0.04, 0.04, 0.24], [0.2, 0, 1.46], '#4a3a2c'), box([0.04, 0.04, 0.24], [-0.2, 0, 1.46], '#4a3a2c')],
  umbrella: [box([0.03, 0.03, 0.7], [0, 0, 0.1], '#4a3a2c'), box([1, 1, 0.06], [0, 0, 0.42], '#6f706b', 0.03)],
  casement: [box([0.06, 0.95, 0.05], [0.3, 0, 0.1], '#7a5f40'), box([0.06, 0.95, 0.05], [-0.3, 0, 0.1], '#7a5f40'), box([0.66, 0.06, 0.05], [0, 0.45, 0.1], '#7a5f40'), box([0.66, 0.06, 0.05], [0, -0.45, 0.1], '#7a5f40'), box([0.6, 0.04, 0.04], [0, 0, 0.1], '#7a5f40')],
  'minute-hand': [box([0.12, 0.03, 1.7], [0, 0, 0.7], '#4b4b4e')],
  rule: [box([0.09, 0.02, 2.5], [0, 0, 0.85], '#8a7a58'), box([0.1, 0.03, 0.04], [0, 0, 2.08], '#55585c')],
  plumb: [box([0.05, 0.05, 0.3], [0, 0, 0], '#4a3a2c'), box([0.012, 0.012, 1.05], [0, 0, 0.62], '#3a2f28'), box([0.16, 0.16, 0.26], [0, 0, 1.26], '#55585c', 0.05)],
  dial: [box([0.62, 0.62, 0.04], [0, 0, 0.1], '#9a8450', 0.02), box([0.04, 0.3, 0.05], [0, 0.12, 0.13], '#3a2f28')],
  ladle: [box([0.045, 0.045, 1.5], [0, 0, 0.45], '#4a3a2c'), box([0.3, 0.2, 0.3], [0, 0, 1.3], '#55585c', 0.05), box([0.22, 0.02, 0.22], [0, 0.1, 1.3], '#c3c8cc')],
  'casting-spike': [box([0.045, 0.045, 0.34], [0, 0, 0.12], '#55585c'), box([0.12, 0.12, 0.05], [0, 0, -0.05], '#8d8981')],
  'hand-scale': [box([0.03, 0.03, 0.95], [0, 0, 0.36], '#8a7a58'), box([0.1, 0.12, 0.1], [0, -0.1, 0.66], '#55585c', 0.02), box([0.03, 0.16, 0.03], [0, -0.08, 0.82], '#aab0b4')],
  'smoothing-iron': [box([0.05, 0.05, 0.42], [0, 0, 0.12], '#4a3a2c'), box([0.2, 0.12, 0.34], [0, 0, 0.44], '#55585c', 0.03)],
  'prop-post': [box([0.17, 0.17, 2.1], [0, 0, 0.62], '#5a4836'), box([0.21, 0.21, 0.16], [0, 0, 1.62], '#55585c')],
  'half-mold': [box([0.56, 0.7, 0.1], [0, 0, 0.12], '#62666c', 0.04), box([0.3, 0.42, 0.04], [0, 0, 0.18], '#33312f')],
  'paving-shield': [box([0.78, 1.05, 0.12], [0, 0, 0.14], '#8d8981', 0.03)],
  none: [],
};
/** The colours above tell things apart while one works on them; on the stage they are ink. */
export const inked = (parts: Part[]): Part[] => parts.map((p) => ({ ...p, color: wash(p.color ?? '#888888', 0.3) }) as Part);
export const BUILDS: Record<string, Build> = {
  hero: { cloth: '#4b4a49', dark: '#33312f', skin: '#d2bda6', wide: 1 },
  tethered: { cloth: '#9a9a92', dark: '#6f706b', skin: '#c4c2b4', wide: 0.78, hang: [{ kind: 'sphere', radius: 0.2, at: [0, 0.2, 0.05], color: '#5a5e62' }, box([0.02, 0.7, 0.02], [0, 0.6, 0.05], '#8a7a58', 0)] },
  leadback: { cloth: '#6a5a4a', dark: '#4a4038', skin: '#a08a74', wide: 1.45, belly: 1.1, back: [box([0.95, 0.85, 0.22], [0, 0.32, -0.3], '#565c66', 0.06), box([0.7, 0.4, 0.18], [0, 0.62, -0.34], '#666c76', 0.06)] },
  hookarm: { cloth: '#7a6a42', dark: '#4e4630', skin: '#b8a68a', wide: 0.85, arm: 1.55, tool: [box([0.05, 0.05, 0.5], [0, 0, 0.2], '#7a7f84'), box([0.05, 0.3, 0.06], [0, 0.12, 0.46], '#c3c8cc', 0.01)] },
  swallower: { cloth: '#8a7468', dark: '#5c4e48', skin: '#c49a84', wide: 1.5, belly: 2.1, arm: 1.15, head: 0.8 },
};
const OTHER: Build = { cloth: '#80766a', dark: '#575048', skin: '#b09a84', wide: 1 };

const mix = (a: number, b: number, k: number): number => a + (b - a) * k;
const smooth = (k: number): number => { const q = Math.min(1, Math.max(0, k)); return q * q * (3 - 2 * q); };
function blend(a: Pose, b: Pose, k: number): Pose {
  const out = {} as Record<string, unknown>;
  for (const n of Object.keys(a) as (keyof Pose)[]) { const p = a[n], q = b[n]; out[n] = Array.isArray(p) ? p.map((v, i) => mix(v, (q as Turn)[i], k)) : mix(p, q as number, k); }
  return out as unknown as Pose;
}

export class Puppet {
  root: Thing; body: Body | null = null; readonly sort: string;
  private j: Record<string, Thing> = {}; private pose: Pose = REST; private stride = 0; private face = 0; private size = 1; private tool: Thing | null = null; private left: Thing | null = null; private shadow: Thing; private y = 0; private toolName = ''; private leftName = ''; private stage: Stage3D; private lift = 0; private sink = 0;

  constructor(stage: Stage3D, sort: string, tall: number) {
    this.stage = stage; this.sort = sort;
    const b = BUILDS[sort] ?? OTHER, w = b.wide, m = (name: string, parts: Part[]): string => { stage.model(`p-${sort}-${name}`, inked(parts)); return `p-${sort}-${name}`; };
    this.size = tall / 1.8;
    this.root = stage.add(null); this.root.scale(this.size);
    const j = (name: string, parent: Thing, x: number, y: number, z: number, model: string | null): Thing => { const t = stage.add(model, { parent, x, y, z }); this.j[name] = t; return t; };
    const arm = b.arm ?? 1, belly = b.belly ?? 1;
    // The middle of the body turns when it rolls; everything hangs on it.
    const mid = j('mid', this.root, 0, 0.94, 0, null), hips = j('hips', mid, 0, 0, 0, m('hips', [box([0.34 * w, 0.2, 0.24 * belly], [0, 0, 0], b.dark)]));
    const chest = j('chest', hips, 0, 0.08, 0, m('chest', [box([0.4 * w, 0.5, 0.25 * belly], [0, 0.27, belly > 1.5 ? 0.12 : 0], b.cloth, 0.06), box([0.46 * w, 0.12, 0.22], [0, 0.46, 0], b.dark, 0.05), ...(b.back ?? [])]));
    j('head', chest, 0, 0.56, 0.02, m('head', [box([0.17 * (b.head ?? 1), 0.24 * (b.head ?? 1), 0.2 * (b.head ?? 1)], [0, 0.16, 0.02], b.skin, 0.05), box([0.1, 0.08, 0.1], [0, 0.02, 0], b.skin), box([0.2 * (b.head ?? 1), 0.1, 0.22 * (b.head ?? 1)], [0, 0.25 * (b.head ?? 1), -0.01], b.dark, 0.04)]));
    const upper = m('arm', [box([0.12, 0.32 * arm, 0.13], [0, -0.15 * arm, 0], b.cloth, 0.04)]), fore = m('fore', [box([0.1, 0.28 * arm, 0.1], [0, -0.13 * arm, 0], b.dark, 0.03), box([0.09, 0.1, 0.1], [0, -0.3 * arm, 0], b.skin, 0.03)]);
    for (const [s, k] of [['R', 1], ['L', -1]] as const) { const a = j('arm' + s, chest, 0.27 * w * k, 0.45, 0, upper), f = j('fore' + s, a, 0, -0.3 * arm, 0, fore); j('hand' + s, f, 0, -0.3 * arm, 0, null); }
    const thigh = m('leg', [box([0.16, 0.46, 0.17], [0, -0.21, 0], b.dark, 0.04)]), shin = m('shin', [box([0.13, 0.46, 0.13], [0, -0.21, 0], b.dark, 0.03), box([0.12, 0.09, 0.27], [0, -0.44, 0.06], '#2e2a28', 0.03)]);
    for (const [s, k] of [['R', 1], ['L', -1]] as const) { const a = j('leg' + s, mid, 0.1 * w * k, -0.06, 0, thigh); j('shin' + s, a, 0, -0.43, 0, shin); }
    if (b.tool) stage.add(m('tool', b.tool), { parent: this.j.handR });
    if (b.hang) stage.add(m('hang', b.hang), { parent: this.root, z: 0.35 });
    stage.model('shadow', [{ kind: 'cylinder', radius: 1, height: 0.01, sides: 20, color: '#24211e58', bright: true }], 'clear');
    this.shadow = stage.add('shadow');
  }

  /** What it holds, by item id. */
  hold(right: string, left: string): void {
    const put = (name: string, joint: string): Thing | null => { const p = TOOLS[name] ?? []; if (!p.length) return null; this.stage.model('tool-' + name, inked(p)); return this.stage.add('tool-' + name, { parent: this.j[joint] }); };
    if (right !== this.toolName) { this.tool?.remove(); this.tool = put(right, 'handR'); this.toolName = right; }
    if (left !== this.leftName) { this.left?.remove(); this.left = put(left, 'handL'); this.leftName = left; }
  }
  set visible(v: boolean) { if (this.root.visible !== v) { this.root.visible = v; this.shadow.visible = v; } }
  /** Takes the shape of another body at once. */
  wear(b: Body): void { this.body = b; this.pose = REST; this.face = b.face; this.y = b.y; this.lift = b.lift; this.sink = 0; }
  private nod = 0; private nodTo = 0;
  /** Struck without being stopped: leans away from the blow for a moment. `to`: which way it is pushed. */
  nudge(to: number, by: number): void { this.nod = by; this.nodTo = to; }
  remove(): void { this.root.remove(); this.shadow.remove(); }

  private target(b: Body, cut: Cut | null, busy: string): Pose {
    const P = (p: Partial<Pose>): Pose => ({ ...REST, ...p });
    if (b.stance === 'dead') return P({ up: -0.74, tip: -86, lean: 0, armR: [-20, 0, 60], armL: [-20, 0, -60], foreR: -10, foreL: -10, legR: 8, legL: -4 });
    if (b.way === 'climb') { const k = Math.sin(this.stride * 1.6); return P({ lean: -4, armR: [-150 + k * 25, 0, 0], armL: [-150 - k * 25, 0, 0], foreR: -30 + k * 20, foreL: -30 - k * 20, legR: -50 - k * 28, legL: -50 + k * 28, shinR: 70, shinL: 70 }); }
    if (b.way === 'fall') return P({ lean: 14, armR: [-30, 0, 55], armL: [-30, 0, -55], legR: -26, shinR: 40, legL: 8, shinL: 30 });
    if (b.way === 'still') return P({ up: -0.5, lean: 16, armR: [-34, 0, 4], armL: [-34, 0, -4], foreR: -50, foreL: -50, legR: -96, shinR: 120, legL: -30, shinL: 96 });
    if (b.stance === 'act' && busy !== 'roll' && busy !== 'drink' && busy !== 'parry' && cut) return this.strike(b, cut);
    if (busy === 'roll') { const k = Math.min(1, b.t / 0.55); return P({ up: -0.42, tip: 360 * smooth(k), lean: 40, head: 30, armR: [-70, 0, 0], armL: [-70, 0, 0], foreR: -80, foreL: -80, legR: -100, legL: -100, shinR: 110, shinL: 110 }); }
    if (busy === 'drink') return P({ lean: -4, armL: [-120, 20, 0], foreL: -110, head: -16 });
    if (busy === 'parry') { const k = smooth(b.t / 0.12); return P({ twist: mix(-20, 34, k), armL: [-86, mix(40, -40, k), 0], foreL: -20 }); }
    if (b.stance === 'hurt') return P({ up: -0.06, lean: -18, twist: 14, armR: [10, 0, 30], armL: [10, 0, -30], legR: 14, legL: -20, shinL: 26 });
    if (b.stance === 'open') return P({ up: -0.44, lean: 30, head: 24, armR: [6, 0, 10], armL: [6, 0, -10], foreR: -6, foreL: -6, legR: -90, shinR: 100, legL: 0, shinL: 96 });
    if (b.stance === 'down') return P({ up: -0.72, tip: -80, lean: 0, armR: [-10, 0, 50], armL: [-10, 0, -50] });
    // On its legs: the stride follows the ground covered, so the feet do not slide.
    const v = Math.hypot(b.vx, b.vz), run = Math.min(1, v / 5), s = Math.sin(this.stride), c = Math.cos(this.stride), swing = v < 0.3 ? 0 : mix(20, 42, run);
    const guard = b.guard, a = Math.sin(b.t * 1.7) * 1.5, foe = b.sort !== 'hero';
    const p = P({
      up: -0.03 - Math.abs(c) * 0.045 * (swing ? 1 : 0) - (guard ? 0.05 : 0), lean: mix(4, 15, run) + (guard ? 6 : 0) + (v < 0.3 ? a : 0), twist: s * swing * 0.2,
      armR: [-14 + s * swing * 0.8 - run * 14, 8, 6], armL: [-8 - s * swing * 0.8 - run * 14, -8, -6], foreR: mix(-38, -70, run), foreL: mix(-30, -64, run),
      legR: -s * swing, legL: s * swing, shinR: 6 + Math.max(0, c) * swing * 1.1, shinL: 6 + Math.max(0, -c) * swing * 1.1,
    });
    if (guard) { p.armL = [-72, 26, 0]; p.foreL = -34; p.twist = 12; }
    if (foe && b.lift > 0.2) { p.legR = 12; p.legL = -8; p.shinR = 20; p.shinL = 24; p.lean = 12; }
    return p;
  }

  /** A blow: drawn back early and held, so that it is seen coming; the edge then runs exactly from `hit` to `miss`; the way back is slow. */
  private strike(b: Body, c: Cut): Pose {
    const P = (p: Partial<Pose>): Pose => ({ ...REST, legR: 14, legL: -22, shinL: 24, ...p });
    let from: Pose, to: Pose;
    if (c.grab) { from = P({ lean: -16, armR: [-60, 60, 0], armL: [-60, -60, 0], foreR: -10, foreL: -10 }); to = P({ lean: 26, armR: [-88, -14, 0], armL: [-88, 14, 0], foreR: -16, foreL: -16 }); }
    else if (c.shape === 'thrust' && (c.force ?? 1) >= 3) { from = P({ up: 0.02, lean: -20, twist: 30, armR: [-158, 10, 34], armL: [-140, 50, 0], foreR: -46, foreL: -50, handR: 30 }); to = P({ up: -0.16, lean: 40, armR: [-66, -8, 0], armL: [-66, 14, 0], foreR: -4, foreL: -10, handR: 72, legL: -44, shinL: 44 }); }
    else if (c.shape === 'thrust') { from = P({ lean: -6, twist: 44, armR: [34, -30, 8], foreR: -118, handR: 84, armL: [-50, 10, 0], foreL: -50 }); to = P({ up: -0.08, lean: 22, twist: -24, armR: [-88, 18, 0], foreR: 0, handR: 88, armL: [10, -10, 0], legL: -40, shinL: 36 }); }
    else if (c.shape === 'burst' || (c.arc ?? 0) >= 170) { from = P({ up: 0.03, lean: -18, armR: [-160, 30, 0], armL: [-160, -30, 0], foreR: -20, foreL: -20 }); to = P({ up: -0.2, lean: 34, armR: [-50, 40, 0], armL: [-50, -40, 0], foreR: 0, foreL: 0, legR: -30, shinR: 50, legL: -30, shinL: 50 }); }
    else {
      const [p0, p1] = c.path ?? [c.arc ?? 60, -(c.arc ?? 60)], half = (v: number): number => Math.max(-62, Math.min(62, v * 0.55));
      const at = (v: number): Partial<Pose> => ({ twist: half(v), armR: [-80, v - half(v), 0], foreR: -6, handR: 84, armL: [-20, -20 - half(v) * 0.3, -10] });
      from = P({ lean: -4, ...at(p0) }); to = P({ up: -0.07, lean: 18, ...at(p1), legL: -36, shinL: 32 });
    }
    const t = b.t;
    if (t < c.hit) { const long = c.hit * 0.62; return t < long ? blend(REST, from, smooth(t / long)) : from; }
    if (t < c.miss) return blend(from, to, (t - c.hit) / Math.max(0.02, c.miss - c.hit));
    const rest = c.free - c.miss, k = (t - c.miss) / Math.max(0.05, rest);
    return k < 0.3 ? to : blend(to, REST, smooth((k - 0.3) / 0.7));
  }

  update(dt: number, cut: Cut | null, busy = ''): void {
    const b = this.body; if (!b) return;
    const v = Math.hypot(b.vx, b.vz), rolls = busy === 'roll' && b.stance === 'act';
    if (b.stop <= 0) {
      this.stride += b.way === 'climb' ? dt * 4 : (v / this.size) * dt * (v > 3 ? 2.35 : 3);
      const want = this.target(b, cut, busy), exact = b.stance === 'act' && !!cut && b.t > cut.hit - 0.02 && b.t < cut.miss + 0.05;
      if (rolls && this.pose.tip > 300 && want.tip < 60) this.pose = { ...this.pose, tip: this.pose.tip - 360 };
      if (!rolls && this.pose.tip > 180) this.pose = { ...this.pose, tip: this.pose.tip - 360 };
      this.pose = blend(this.pose, want, exact || rolls ? 1 : 1 - Math.exp(-(b.stance === 'act' ? 26 : 15) * dt));
      // A roll goes where it goes, whatever the hero looks at.
      const face = rolls && v > 0.5 ? Math.atan2(b.vx, b.vz) * 180 / Math.PI : b.face, d = ((((face - this.face) % 360) + 540) % 360) - 180;
      this.face += d * (rolls ? 1 : 1 - Math.exp(-22 * dt)); this.lift += (b.lift - this.lift) * (1 - Math.exp(-5 * dt));
      // Steps and slopes are gone up softly; a fall is not.
      const dy = b.y - this.y; this.y += b.way !== 'ground' || Math.abs(dy) > 0.8 ? dy : dy * (1 - Math.exp(-18 * dt));
    }
    if (b.stance === 'dead' && b.sort !== 'hero' && b.t > 2.2) this.sink = Math.min(1, this.sink + dt * 0.5);
    const p = this.pose, j = this.j, r = this.root;
    r.x = b.x; r.z = b.z; r.y = this.y + this.lift - this.sink * 1.2 * this.size; r.ry = this.face;
    this.nod *= Math.exp(-14 * dt); const push = (this.nodTo - this.face) / DEG; r.rx = this.nod * Math.cos(push); r.rz = -this.nod * Math.sin(push);
    j.mid.y = 0.94 + p.up; j.mid.rx = p.tip; j.chest.rx = p.lean; j.chest.ry = p.twist; j.chest.rz = p.tilt; j.head.rx = p.head - p.lean * 0.6; j.head.ry = -p.twist * 0.7;
    for (const s of ['R', 'L'] as const) {
      const a = j['arm' + s], t = p[`arm${s}`]; a.rx = t[0]; a.ry = t[1]; a.rz = t[2];
      j['fore' + s].rx = p[`fore${s}`]; j['hand' + s].rx = s === 'L' ? -p.armL[0] - p.foreL : p.handR; j['leg' + s].rx = p[`leg${s}`]; j['shin' + s].rx = p[`shin${s}`];
    }
    const q = this.shadow, wide = b.r * 1.35 * (1 - Math.min(0.5, this.lift * 0.12)); q.x = b.x; q.z = b.z; q.y = this.y + 0.03; q.scale(wide, 1, wide);
    const show = this.root.visible && this.sink < 1 && b.way !== 'climb' && b.way !== 'fall'; if (q.visible !== show) q.visible = show;
    if (this.sink >= 1) this.visible = false;
  }
}
