// The keeper's child: which motion it shows and what it carries. The figure and its motions come from blender/kid.py.
import type { Stage3D, Thing } from '../../../engine/api/stage3d';

export type Pose = 'run' | 'cheer' | 'stumble' | 'jump' | 'slide' | 'fly' | 'caught' | 'stand';

/** Seconds from the pose before into each motion. */
const BLEND: Record<Pose, number> = { run: 0.14, cheer: 0.16, stumble: 0.08, jump: 0.1, slide: 0.1, fly: 0.25, caught: 0.2, stand: 0.2 };
/** Two steps of the run take this long in the file. */
const STRIDE = 0.6;

export class Runner {
  readonly root: Thing;
  private body: Thing;
  private light: Thing;
  private glow: Thing;
  private bubble: Thing;
  private kite: Thing;
  private shadow: Thing;
  private time = 0;
  /** Seconds left of bending the knees after a landing, and of the little hop to another lane. */
  private bend = 0;
  private hop = 0;
  private step = 0;
  /** Set for the one frame in which a foot comes down. */
  stepped = false;

  constructor(s: Stage3D) {
    this.root = s.add(null);
    this.body = s.add('kid', { parent: this.root });
    const pack = this.body.joint('pack');
    this.light = s.add('packLight', { y: 0.22, parent: pack });
    this.glow = s.add('packGlow', { y: 0.22, parent: pack });
    this.bubble = s.add('bubble', { y: 0.95, parent: this.root, visible: false });
    this.bubble.scale(2.3);
    this.kite = s.add('kiteBig', { y: 4.1, z: 0.6, rx: -35, parent: this.root, visible: false });
    for (const d of [-1, 1]) s.add('strings', { x: d * -0.45, y: -2.6, z: -0.5, rx: 28, rz: d * -8, parent: this.kite }).scale(1, 0.76, 1);
    this.shadow = s.add('shadow');
  }

  landed(): void { this.bend = 0.2; }
  sidestep(): void { this.hop = 0.24; }

  /** `lamp` is 0 to 1, `ground` the height of what is below. */
  pose(dt: number, p: { x: number; y: number; z: number; pose: Pose; speed: number; lean: number; lamp: number; ground: number | null; bubble: boolean; blink: boolean }): void {
    const { pose } = p, r = this.root;
    this.time += dt;
    r.x = p.x; r.y = p.y; r.z = p.z;
    r.rz = -p.lean * 14; r.ry = p.lean * 20;
    // Steps get quicker with the speed, but less than it: the child also takes longer ones.
    this.body.play(pose, { fade: BLEND[pose], loop: pose !== 'stumble' });
    const steps = pose === 'run' || pose === 'cheer';
    this.body.speed = steps ? ((5 + p.speed * 0.62) / (Math.PI * 2)) * STRIDE : 1;
    this.bend = Math.max(0, this.bend - dt); this.hop = Math.max(0, this.hop - dt);
    const bend = Math.sin((this.bend / 0.2) * Math.PI) * 0.13, hop = Math.sin((this.hop / 0.24) * Math.PI);
    this.body.scale(1 + bend * 0.5, 1 - bend, 1 + bend * 0.5);
    this.body.y = steps ? hop * 0.2 : 0;
    this.stepped = false;
    if (steps && hop === 0 && (this.step += dt * this.body.speed) > STRIDE / 2) { this.step %= STRIDE / 2; this.stepped = true; }
    this.light.scale(0.45 + p.lamp * 0.5);
    this.glow.scale(0.3 + p.lamp * 1.25 + Math.sin(this.time * 4) * 0.04);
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
