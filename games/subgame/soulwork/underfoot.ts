// The ink under the feet of him and of every foe: washed out, dark where the feet are and nothing at its rim. It lies on the
// slope that is there and draws in before an edge, so that none of it hangs in the air; it grows back softly. Under a foe that
// comes down from above lies the hard round one instead: that one shows what to get out of the way of.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { DEG } from './types';

export type FloorAt = (x: number, z: number, y: number) => number | null;
/** How far the washed ink reaches, as a share of the hard round one it stands for (art/blot.py makes it one metre wide to each side). */
const SPREAD = 1.32;
/** Metres above the ground, for the grass and the stones are drawn a little higher than what the feet stand on (the hard one lies lower); how far the ground may lie off the ink before that counts as an edge, and so much more for every
 * metre of ink: over the steps of a stair it goes on; how steep it may lie; the least it reaches to a side; directions looked at. */
const OVER = 0.08, HARD = 0.03, STEP = 0.16, WIDER = 0.08, STEEP = 0.9, LEAST = 0.2, WAYS = 16;
/** Shares a second at which it draws in, grows back, and turns; and the most metres a second that a side moves. */
const IN = 70, OUT = 9, TURN = 10, FAST = 7;

export class Underfoot {
  private it: Thing; private hard = false; private last: number[] = [];
  /** Slope along x and z, the turn in degrees, and how far the ink reaches ahead, back, right and left, as a share of the whole. */
  private gx = 0; private gz = 0; private way = 0; private reach = [1, 1, 1, 1]; private fresh = true;
  /** The ground it lies on; without one it lies flat. */
  floor: FloorAt | null = null;
  constructor(stage: Stage3D) {
    stage.model('shadow', [{ kind: 'glb', name: 'blot', color: '#2b2114', bright: true }], { paint: 'clear', twoSided: true });
    stage.model('shadow-hard', [{ kind: 'cylinder', radius: 1, height: 0.01, sides: 20, color: '#24211e58', bright: true }], 'clear');
    this.it = stage.add('shadow');
  }
  get visible(): boolean { return this.it.visible; }
  set visible(v: boolean) { if (this.it.visible !== v) { this.it.visible = v; if (v) this.fresh = true; } }
  remove(): void { this.it.remove(); }

  /** Every frame: where the body stands, how wide the hard round one is or would be, and which of the two. */
  put(dt: number, x: number, y: number, z: number, wide: number, hard = false): void {
    const q = this.it; if (hard !== this.hard) { this.hard = hard; q.model(hard ? 'shadow-hard' : 'shadow'); this.fresh = true; }
    const r = wide * SPREAD, base = hard || !this.floor || r < 0.05 ? null : this.floor(x, z, y + 0.1);
    // In the air, on a lift or hidden from the ground it lies flat where the body is.
    if (base === null || Math.abs(base - y) > 0.5) { q.x = x; q.y = y + (hard ? HARD : OVER); q.z = z; q.rx = q.rz = 0; q.scale(hard ? wide : r, 1, hard ? wide : r); this.fresh = true; return; }
    const now = [x, base, z, r], calm = !this.fresh && this.last.length > 0 && now.every((v, i) => Math.abs(v - this.last[i]) < 0.002) && this.rests; if (calm) return;
    this.last = now; this.lay(this.fresh ? 9 : dt, this.floor!, x, base, z, r); this.fresh = false;
  }
  private rests = false;

  private lay(dt: number, floor: FloorAt, x: number, y: number, z: number, r: number): void {
    // The slope right under the feet: a step is none.
    const rise = (dx: number, dz: number): number => { const a = floor(x + dx, z + dz, y + 0.1), b = floor(x - dx, z - dz, y + 0.1), up = a === null || Math.abs(a - y) > 0.09 ? null : (a - y) / 0.08, down = b === null || Math.abs(y - b) > 0.09 ? null : (y - b) / 0.08; const g = up === null ? down ?? 0 : down === null ? up : Math.abs(up) < Math.abs(down) ? up : down; return Math.max(-STEEP, Math.min(STEEP, g)); };
    const soft = 1 - Math.exp(-32 * dt); this.gx += (rise(0.08, 0) - this.gx) * soft; this.gz += (rise(0, 0.08) - this.gz) * soft;
    const { gx, gz } = this, off = STEP + WIDER * r, firm = (dx: number, dz: number, d: number): boolean => { const at = y + (gx * dx + gz * dz) * d, f = floor(x + dx * d, z + dz * d, at + 0.1); return f !== null && Math.abs(f - at) < off; };
    // How far the ground goes on in a direction, up to `far`.
    const free = (a: number, far: number): number => {
      const dx = Math.sin(a), dz = Math.cos(a); let lo = 0, hi = 0; for (let i = 1; i <= 3 && !hi; i++) { const d = far * i / 3; if (firm(dx, dz, d)) lo = d; else hi = d; }
      if (!hi) return far; for (let i = 0; i < 6; i++) { const m = (lo + hi) / 2; if (firm(dx, dz, m)) lo = m; else hi = m; } return lo;
    };
    const far = r * 1.1, step = Math.PI * 2 / WAYS, seen: number[] = []; let least = 0; for (let i = 0; i < WAYS; i++) { seen.push(free(i * step, far)); if (seen[i] < seen[least]) least = i; }
    let to = [1, 1, 1, 1];
    if (seen[least] < far) {
      // The nearest edge is a line across this direction; its neighbours tell how far beside the direction it really stands.
      const e = Math.max(0.01, seen[least]), side = (k: number): number | null => { const s = seen[(least + k + WAYS) % WAYS]; return s >= far ? null : Math.atan2((e / Math.max(0.01, s) - Math.cos(step)) / Math.sin(step), 1); };
      const a = side(1), b = side(-1), aside = a !== null && b !== null ? (a - b) / 2 : a ?? (b === null ? 0 : -b), want = (least * step + Math.max(-step / 2, Math.min(step / 2, aside))) * DEG;
      // The four sides are alike: it turns to the nearest of them, and what each side had goes along.
      const turn = ((want - this.way + 45) % 90 + 90) % 90 - 45; this.way += turn * (1 - Math.exp(-TURN * dt));
    }
    const w = this.way / DEG; if (seen[least] < far) to = [w, w + Math.PI, w + Math.PI / 2, w - Math.PI / 2].map((a) => Math.max(LEAST, Math.min(1, free(a, far) / r)));
    let moves = 0; this.reach = this.reach.map((v, i) => { const most = FAST * dt / r, n = v + Math.max(-most, Math.min(most, (to[i] - v) * (1 - Math.exp(-(to[i] < v ? IN : OUT) * dt)))); moves = Math.max(moves, Math.abs(to[i] - n)); return n; }); this.rests = moves < 0.004;
    const [ahead, back, right, left] = this.reach, along = r * (ahead - back) / 2, over = r * (right - left) / 2, s = Math.sin(w), c = Math.cos(w), ox = s * along + c * over, oz = c * along - s * over;
    const up = gx * s + gz * c, out = gx * c - gz * s, long = Math.sqrt(1 + gx * gx + gz * gz), q = this.it;
    q.x = x + ox; q.z = z + oz; q.y = y + gx * ox + gz * oz + OVER; q.ry = this.way; q.rx = -Math.asin(up / long) * DEG; q.rz = Math.atan(out) * DEG;
    q.scale(r * (right + left) / 2 * Math.hypot(1, out), 1, r * (ahead + back) / 2 * Math.hypot(1, up));
  }
}
