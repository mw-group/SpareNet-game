// Bramblepost, the roses that open in every land once a letter has been read aloud: on the high brambles that still stand, in a
// ring round the hearts that were healed, and in the last land over the hall and the oldest bramble.

import type { Part, Thing } from '../../../engine/api/stage3d';
import { hash } from './land';
import { DESK, HALL, OLDEST } from './land5';
import { show, type Scene } from './scene';
import { region, SPOTS } from './things';
import { briarOf, type World } from './world';

const DEG = 180 / Math.PI;
interface Bush { it: Thing; x: number; z: number; r: number; size: number; after: number; full: boolean }
export class Roses {
  private bushes: Bush[] = []; private t: number; private s: Scene;
  /** `open`: they have been in bloom for a long time. */
  constructor(s: Scene, w: World, open: boolean) {
    this.s = s; this.t = open ? 99 : 0;
    const rose = (at: number[], tilt: number, yaw: number, scale: number): Part => ({ kind: 'glb', name: 'm5-rose', at, turn: [tilt, yaw, 0], scale, bright: true }) as Part;
    const bush = (name: string, parts: Part[], x: number, y: number, z: number, ry: number, size: number, r: number, after: number): void => { s.stage.model('roses-' + name, parts, s.sheet); this.bushes.push({ it: s.stage.add('roses-' + name, { x, y, z, ry, visible: false }), x, z, r, size, after, full: false }); };
    for (const q of SPOTS) {
      if (q.kind !== 'heart') continue;
      const parts: Part[] = [];
      if (w.did(q.id)) { for (let i = 0; i < 9; i++) { const a = i * 2.4, d = 1.7 + (i % 3) * 0.6; parts.push(rose([Math.sin(a) * d, w.ground.at(q.x + Math.sin(a) * d, q.z + Math.cos(a) * d) - w.yOf(q), Math.cos(a) * d], 0, i * 70, 1.2 + (i % 3) * 0.25)); } bush(q.id, parts, q.x, w.yOf(q), q.z, 0, 1, 4, 3); continue; }
      // Along the hoops, as they stand in the model of the bramble.
      const [x, y, z, ry, size] = briarOf(q, w.ground);
      [[0, 0, 7.5, 17, 0.2], [3, 2, 5.5, 12, 1.3], [-4, -1, 6, 14, 2.3], [6, -2, 4, 8, 0.7], [-7, 2, 3.5, 7, 2.8]].forEach(([u, v, r, h, a], i) => { for (let k = 0; k < 4; k++) { const f = (0.45 + k * 0.75 + (i % 2) * 0.2), c = Math.cos(f) * r; parts.push(rose([-(u + c * Math.cos(a)), Math.sin(f) * h - 0.2, v + c * Math.sin(a)], 20 * Math.cos(f), k * 80 + i * 40, 2.3)); } });
      bush(q.id, parts, x, y, z, ry, size, 9, 3);
    }
    if (region().id !== 5) return;
    // The first one opens over the desk, then the hall, then the crown above it.
    bush('first', [rose([0, 0, 0], 0, 20, 1.5)], DESK.x - 0.3, HALL.y + 0.98, DESK.z - 0.9, 0, 1, 1, 0);
    for (let k = 0; k < 4; k++) { const parts: Part[] = []; for (let i = 0; i < 12; i++) { const side = i % 2 ? 1 : -1, high = i % 3 === 0; parts.push(rose([side * (HALL.half - (high ? 0 : 1.6)), high ? 6.6 : 4.24, (i - 5.5) * 1.05], high ? 0 : 8 * side, i * 50, 1.1 + hash(i, k, 7) * 0.7)); } bush('hall' + k, parts, 0, HALL.y, 69 + k * 13.5, 0, 1, 16, 2 + k * 0.6); }
    const crown: Part[] = []; for (let i = 0; i < 34; i++) { const a = i * 2.4, up = 12 + (i / 34) * 34, d = 17 * Math.sqrt(Math.max(0.05, 1 - ((up - 26) / 21) ** 2)); crown.push(rose([Math.sin(a) * d, up, Math.cos(a) * d * 0.8], 40 * Math.cos(a), a * DEG, 9)); }
    bush('crown', crown, OLDEST.x, OLDEST.y - 1, OLDEST.z, 0, 1, 22, 5);
  }
  update(dt: number): void {
    this.t += dt; const h = this.s.world.hero;
    for (const b of this.bushes) { const k = Math.min(1, Math.max(0, (this.t - b.after) / 2.2)), on = k > 0 && Math.hypot(b.x - h.x, b.z - h.z) < 300 && this.s.seen(b.x, b.z, b.r); show(b.it, on); if (on && !b.full) b.full = k === 1; else continue; b.it.scale(b.size * (0.2 + 0.8 * (1 - (1 - k) ** 3))); }
  }
}
