// The keeper's child: its pieces and how they move.
import type { Stage3D, Thing } from '../../../engine/api/stage3d';

export type Pose = 'run' | 'jump' | 'slide' | 'fly' | 'caught' | 'stand';

export class Runner {
  readonly root: Thing;
  private body: Thing;
  private head: Thing;
  private arms: Thing[];
  private legs: Thing[];
  private light: Thing;
  private glow: Thing;
  private bubble: Thing;
  private kite: Thing;
  private shadow: Thing;
  private step = 0;
  private crouch = 0;

  constructor(s: Stage3D) {
    this.root = s.add(null);
    this.body = s.add('kidBody', { y: 0.5, parent: this.root });
    this.head = s.add('kidHead', { y: 0.82, parent: this.body });
    this.arms = [-1, 1].map((d) => s.add('kidArm', { x: d * 0.44, y: 0.68, parent: this.body }));
    this.legs = [-1, 1].map((d) => s.add('kidLeg', { x: d * 0.19, y: 0.55, parent: this.root }));
    const pack = s.add('pack', { y: 0.12, z: -0.42, parent: this.body });
    this.light = s.add('packLight', { y: 0.3, parent: pack });
    this.glow = s.add('packGlow', { y: 0.3, parent: pack });
    this.bubble = s.add('bubble', { y: 0.85, parent: this.root, visible: false });
    this.bubble.scale(2);
    this.kite = s.add('kiteBig', { y: 3.6, z: 0.4, rx: -35, parent: this.root, visible: false });
    for (const d of [-1, 1]) s.add('strings', { x: d * -0.45, y: -2.6, z: -0.5, rx: 28, rz: d * -8, parent: this.kite }).scale(1, 0.76, 1);
    this.shadow = s.add('shadow');
  }

  /** `lamp` is 0 to 1, `ground` the height of what is below. */
  pose(dt: number, p: { x: number; y: number; z: number; pose: Pose; speed: number; lean: number; lamp: number; ground: number | null; bubble: boolean; blink: boolean }): void {
    const { pose } = p, r = this.root;
    this.step += dt * (pose === 'run' ? 5 + p.speed * 0.62 : pose === 'fly' ? 3 : 0);
    const swing = Math.sin(this.step), bounce = Math.cos(this.step) ** 2; // a soft wave without a kink at every step
    r.x = p.x; r.y = p.y; r.z = p.z;
    r.rz = -p.lean * 14; r.ry = p.lean * 20;
    this.crouch += ((pose === 'slide' ? 1 : 0) - this.crouch) * Math.min(1, dt * 18);
    const c = this.crouch;
    this.body.y = 0.5 - c * 0.3 + (pose === 'run' ? bounce * 0.05 : 0);
    this.body.rx = (pose === 'run' ? 10 : pose === 'jump' ? 6 : pose === 'fly' ? 24 : 0) * (1 - c) - c * 62;
    this.head.rx = -this.body.rx * 0.8;
    const limb = (t: Thing, to: number): void => { t.rx += (to - t.rx) * Math.min(1, dt * 22); };
    this.legs.forEach((leg, i) => {
      const d = i ? 1 : -1;
      limb(leg, pose === 'run' ? swing * d * 52 : pose === 'jump' ? (i ? -48 : 34) : pose === 'fly' ? 34 + swing * d * 12 : pose === 'slide' ? -78 - i * 8 : 0);
      leg.y = 0.55 - c * 0.28;
    });
    this.arms.forEach((arm, i) => {
      const d = i ? 1 : -1;
      limb(arm, pose === 'run' ? -swing * d * 58 : pose === 'jump' ? -120 : pose === 'fly' ? -168 : pose === 'slide' ? 40 : 0);
      arm.rz = pose === 'jump' ? d * 24 : d * 8;
    });
    this.light.scale(0.45 + p.lamp * 0.65);
    this.glow.scale(0.3 + p.lamp * 1.25 + Math.sin(this.step * 1.3) * 0.04);
    this.kite.visible = pose === 'fly';
    this.bubble.visible = p.bubble;
    r.visible = !p.blink;
    this.shadow.visible = p.ground !== null && !p.blink;
    if (p.ground !== null) {
      this.shadow.x = p.x; this.shadow.z = p.z; this.shadow.y = p.ground + 0.07;
      this.shadow.scale(Math.max(0.45, 1.1 - (p.y - p.ground) * 0.16));
    }
  }
}
