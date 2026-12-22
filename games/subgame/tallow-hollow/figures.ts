// The Last Night of Tallow Hollow, how the dead stand, walk, reach out, melt and rise again.
// Their motion is slow and heavy; arms and legs swing a little and nothing jitters.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { FIGURES, SHELLS } from './models';
import { FOES, type Foe } from './rules';

const mix = (a: number, b: number, k: number): number => a + (b - a) * k;

export class Figure3D {
  private root: Thing;
  private body: Thing;
  private head: Thing;
  private arms: Thing[];
  private legs: Thing[];
  private flame: Thing;
  private halo: Thing;
  private shell: Thing | null = null;
  private puddle: Thing;
  private reach = 0;
  private melt: number;
  private gone = 0;
  private size: number;

  constructor(stage: Stage3D, readonly foe: Foe) {
    const name = foe.kind === 'walker' ? 'walker' + (foe.id % 4) : foe.kind, f = FIGURES[name], j = f.joints;
    this.size = f.flameSize;
    const root = (this.root = stage.add(null, { x: foe.x, z: foe.z, ry: foe.yaw }));
    this.body = stage.add(name + '-body', { parent: root });
    this.head = stage.add(name + '-head', { parent: root, x: j.head[0], y: j.head[1], z: j.head[2] });
    this.arms = [-1, 1].map((s) => stage.add(name + '-arm', { parent: root, x: j.arm[0] * s, y: j.arm[1], z: j.arm[2] }));
    this.legs = [-1, 1].map((s) => stage.add(name + '-leg', { parent: root, x: j.leg[0] * s, y: j.leg[1], z: j.leg[2] }));
    this.flame = stage.add('flame', { parent: this.head, x: f.flame[0], y: f.flame[1] - 0.05, z: f.flame[2], scale: this.size, face: 'upright' });
    this.halo = stage.add('halo', { face: 'viewer', parent: this.head, x: f.flame[0], y: f.flame[1] + 0.05, z: f.flame[2], scale: this.size });
    if (SHELLS[foe.kind]) this.shell = stage.add(foe.kind + '-shell', { parent: root });
    this.puddle = stage.add('puddle', { x: foe.x, z: foe.z, ry: foe.yaw, scale: FOES[foe.kind].radius * 2.4 });
    this.melt = foe.state === 'puddle' ? 1 : foe.state === 'dead' ? 1 : 0;
    if (foe.state === 'dead') this.gone = 9;
  }

  update(dt: number, time: number, far: number): void {
    const f = this.foe, dead = f.state === 'dead', down = dead || f.state === 'puddle';
    // Sinking takes most of a second, rising as long as the rules say.
    this.melt = down ? Math.min(1, this.melt + dt / 0.8) : Math.max(0, this.melt - dt / 1.2);
    if (dead) this.gone += dt;
    const near = Math.hypot(f.x, f.z) >= 0 && far < 40, up = this.melt < 1 && near;
    this.root.visible = up;
    this.puddle.visible = near && this.melt > 0.05 && this.gone < 9;
    if (this.puddle.visible) {
      this.puddle.x = f.x; this.puddle.z = f.z;
      const r = FOES[f.kind].radius * 2.6 * Math.min(1, this.melt * 1.2) * (this.gone > 7 ? Math.max(0.01, (9 - this.gone) / 2) : 1);
      this.puddle.scale(r, 1, r);
    }
    if (!up) return;
    const { root } = this, m = this.melt * this.melt;
    root.x = f.x; root.z = f.z; root.ry = f.yaw;
    root.scale(1 + 0.35 * m, Math.max(0.03, 1 - m), 1 + 0.35 * m);
    const step = f.walked * (f.kind === 'drip' ? 2.6 : f.kind === 'chandler' ? 1.7 : 3.4), swing = Math.sin(step), calm = Math.sin(time * 0.9 + f.id);
    const legs = f.kind === 'drip' ? 34 : 22;
    this.legs[0].rx = swing * legs; this.legs[1].rx = -swing * legs;
    // 0: hanging, 1: stretched out, 1.7: raised to strike.
    const want = f.state === 'wind' || f.state === 'throw' ? 1.75 : f.state === 'rest' ? 0.45 : f.state === 'idle' || f.state === 'stun' ? 0.08 : f.state === 'charge' ? 1.1 : f.kind === 'drip' ? 0.55 : 0.92;
    this.reach = mix(this.reach, want, Math.min(1, dt * (f.state === 'rest' ? 14 : 6)));
    this.arms[0].rx = -80 * this.reach + swing * 7; this.arms[1].rx = -80 * this.reach * (f.kind === 'walker' && f.id % 2 ? 0.55 : 1) - swing * 7;
    this.arms[0].rz = 6; this.arms[1].rz = -6;
    const lean = f.state === 'stun' ? 16 : f.state === 'charge' ? 24 : f.state === 'idle' ? 4 : f.kind === 'drip' ? 15 : 7;
    this.body.rx = mix(this.body.rx, lean * 0.6, Math.min(1, dt * 6));
    this.head.rx = mix(this.head.rx, f.state === 'idle' || f.state === 'stun' ? 18 : -4, Math.min(1, dt * 5));
    this.head.rz = calm * 5;
    // Leaning moves the neck and the shoulders along.
    const push = Math.sin((this.body.rx * Math.PI) / 180) * this.headHeight();
    this.head.z = push; this.arms[0].z = this.arms[1].z = push * 0.95;
    if (this.shell) { this.shell.visible = f.wax > 0; this.shell.rx = this.body.rx; }
    // The head of a wick swells before it bursts.
    const k = this.size * (f.kind === 'wick' && f.state === 'wind' ? 1 + (0.95 - f.t) * 0.9 : 1) * (dead ? Math.max(0.01, 1 - this.melt * 3) : 1);
    this.flame.scale(k * (1 + calm * 0.04)); this.halo.scale(k);
  }
  private headHeight(): number { return this.head.y; }
}
