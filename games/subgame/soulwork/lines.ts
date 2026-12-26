// The lines some foes draw on the ground before they strike along them. They belong to the rules, not to a figure: the same ones
// lie there whether the foe is made of blocks or has its real shape. Where and how long they are stands in foes/boxes.ts.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { BOXES, putAt } from './foes/boxes';
import type { Body, Ground } from './types';
import { DEG } from './types';

/** Metres between two looks at the ground, how far a line stays above it, and the largest step it still lies over. */
const STEP = 0.4, OVER = 0.04, STAIR = 0.7;

/** How a line from here, in this direction (degrees) and so long, lies on the ground: its height at the start and metres it rises for every metre. */
export function lay(ground: Pick<Ground, 'floorAt'>, x: number, y: number, z: number, way: number, long: number, wide: number): { y: number; rise: number } {
  const dx = Math.sin(way / DEG), dz = Math.cos(way / DEG), seen: [number, number][] = []; let last = y;
  for (let k = 0; ; k = Math.min(long, k + STEP)) {
    let top = -Infinity; for (const s of [-wide / 2, 0, wide / 2]) { const f = ground.floorAt(x + dx * k + dz * s, z + dz * k - dx * s, last + 0.2); if (f !== null && Math.abs(f - last) <= STAIR) top = Math.max(top, f); }
    // Over an edge it goes on as before.
    if (top === -Infinity) break; seen.push([k, last = top]); if (k >= long) break;
  }
  if (seen.length < 2) return { y: y + OVER, rise: 0 };
  const n = seen.length, mk = seen.reduce((q, s) => q + s[0], 0) / n, my = seen.reduce((q, s) => q + s[1], 0) / n, rise = seen.reduce((q, s) => q + (s[0] - mk) * (s[1] - my), 0) / seen.reduce((q, s) => q + (s[0] - mk) ** 2, 0);
  return { y: Math.max(...seen.map(([k, f]) => f - rise * k)) + OVER, rise };
}

export class Lines {
  private stage: Stage3D; private all: Thing[] = [];
  constructor(stage: Stage3D) { this.stage = stage; stage.model('drawn-line', [{ kind: 'box', size: [1, 0.02, 1], color: '#3f3d3c' }]); }
  /** Every step, with the foes that are near. */
  update(foes: readonly Body[], ground: Pick<Ground, 'floorAt'>): void {
    let used = 0;
    for (const b of foes) {
      const f = b.stance === 'act' ? BOXES[b.sort] : undefined; if (!f?.poses[b.move]) continue;
      const lines = f.parts.filter((p) => p.id.startsWith('line')); if (!lines.length) continue;
      const put = putAt(f, b.move, b.t);
      for (const p of lines) {
        const { r, s } = put[p.id], long = p.size![2] * s[2], wide = p.size![0] * s[0]; if (long < 0.15 || wide < 0.02) continue;
        const c = Math.cos(b.face / DEG), q = Math.sin(b.face / DEG), x = b.x + p.at[0] * c, z = b.z - p.at[0] * q, way = b.face + r[1], on = lay(ground, x, b.y, z, way, long, wide);
        const it = this.all[used] ??= this.stage.add('drawn-line'); used++; const flat = Math.hypot(1, on.rise);
        it.x = x + Math.sin(way / DEG) * long / 2; it.z = z + Math.cos(way / DEG) * long / 2; it.y = on.y + on.rise * long / 2; it.ry = way; it.rx = -Math.atan(on.rise) * DEG; it.scale(wide, 1, long * flat); if (!it.visible) it.visible = true;
      }
    }
    for (let i = used; i < this.all.length; i++) if (this.all[i].visible) this.all[i].visible = false;
  }
}
