// What stands on the horizon: the great scale with its two towns, the pillar that carries it, and hills in the mist, all painted
// (art/far). The haze would swallow them where they really are. So they are drawn smaller and nearer by the same share, seen from the
// eye: they appear exactly where they stand, and turn a little as one walks. art/far.py has taken the haze out of the pictures
// that will lie before them there.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { DEG } from './types';

type V = [x: number, y: number, z: number];
/** The bottoms of the two pans for the four states of the scale (docs/MAP.md): it comes back to level. Lower than the map has them, so that they stand in the picture and not above it. */
const PANS: [white: number, lead: number][] = [[40, -58], [34, -50], [16, -30], [-12, -12]];
const WHITE: V = [-400, 0, -172], LEAD: V = [190, 0, 170], TALL = 125, WIDE = 104;
/** The share, and how far off the hills stand. */
const SHARE = 0.42, HILLS = 138, ROUND = 6;
/** The pictures it needs, in assets/far. */
export const PICTURES = ['white', 'lead', 'beam', 'pillar', 'hills'].map((n) => 'far-' + n);

export class Far {
  private root: Thing; private hills: Thing; private pillar: Thing; private beam: Thing;
  /** `state`: 0 to 3, how far the scale has come back to level. */
  constructor(stage: Stage3D, state: number) {
    const s = stage, [white, lead] = PANS[state], paint = 'clear' as const; this.root = s.add(null); this.root.scale(SHARE); this.hills = s.add(null);
    s.card('far-white', { image: 'far-white', height: TALL, width: WIDE, paint }); s.card('far-lead', { image: 'far-lead', height: TALL, width: WIDE, paint });
    s.add('far-white', { parent: this.root, x: WHITE[0], y: white, z: WHITE[2], face: 'upright' }); s.add('far-lead', { parent: this.root, x: LEAD[0], y: lead, z: LEAD[2], face: 'upright' });
    // The beam from the top of one pan to the top of the other, and the pillar under its middle.
    const dx = LEAD[0] - WHITE[0], dy = lead - white, dz = LEAD[2] - WHITE[2], flat = Math.hypot(dx, dz), long = Math.hypot(flat, dy), mid: V = [(WHITE[0] + LEAD[0]) / 2, (white + lead) / 2 + TALL, (WHITE[2] + LEAD[2]) / 2];
    s.card('far-beam', { image: 'far-beam', height: long / 9, width: long, origin: 'middle', paint }); s.card('far-pillar', { image: 'far-pillar', height: 250, width: 104, paint });
    this.beam = s.add('far-beam', { parent: this.root, x: mid[0], y: mid[1], z: mid[2], ry: Math.atan2(-dz, dx) * DEG, rz: Math.atan2(dy, flat) * DEG }); this.pillar = s.add('far-pillar', { parent: this.root, x: mid[0], y: mid[1] - 242, z: mid[2], face: 'upright' });
    const wide = 2 * HILLS * Math.tan(Math.PI / ROUND) * 1.002; s.card('far-hills', { image: 'far-hills', height: wide / 4, width: wide, paint });
    for (let i = 0; i < ROUND; i++) { const a = (i + 0.35) * 2 * Math.PI / ROUND; s.add('far-hills', { parent: this.hills, x: Math.sin(a) * HILLS, y: -14, z: Math.cos(a) * HILLS, ry: a * DEG + 180 }); }
  }
  /** Only the hills: the scale itself hangs above. */
  alone(on: boolean): void { if (this.root.visible === on) this.root.visible = !on; }
  /** `there`: the real pillar stands before the eye, and the painted one is left out. `within`: the eye is inside it, and the beam would go right through its walls. */
  update(eye: { x: number; y: number; z: number }, there: boolean, within = false): void {
    if (this.pillar.visible === there) this.pillar.visible = !there; if (this.beam.visible === within) this.beam.visible = !within;
    const k = 1 - SHARE; this.root.x = eye.x * k; this.root.y = eye.y * k; this.root.z = eye.z * k; this.hills.x = eye.x; this.hills.y = eye.y * 0.8; this.hills.z = eye.z;
  }
}
