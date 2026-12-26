// The little chain between the last two links, the one with `iron` in types.ts `ropes`. Rules: world.ts. While somebody heavy bends the iron
// it hangs on, it comes down by a hand; let go, it goes up again. Cut, what is above the blow is drawn up and what is below it falls;
// slipped off, all of it falls. Whoever comes later finds nothing there.

import type { Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import type { World } from './world';

/** How far it goes on under the ground beside it and, up to the roof, above what one can reach, and at what height a blow parts it. */
const BELOW = 6, OVER = 5.5, AT = 1.1;
/** One link: from one to the next, how wide it is, how thick its iron. */
const PITCH = 0.24, WIDE = 0.17, THICK = 0.04;
/** Iron, and here and there a link that has rusted. The pictures of the area have been let go by the time this is made. */
const PAINT = ['#5e5a56', '#565350', '#6b5a4e', '#5a5652', '#63605b', '#74533f', '#58544f'];
/** How far it gives before it slips. Upward: metres a second, reached little by little, and after how many it is out of sight; downward it falls. */
const GIVES = 0.5, UP = 5, GONE = 9, WEIGHT = 9, DEEP = 45;
/** How far off it is seen. */
const SEEN = 60;

/** Links from one height to another, every second one turned. */
function links(from: number, to: number): Part[] {
  const out: Part[] = [], n = Math.round((to - from) / PITCH), long = PITCH + THICK * 1.6;
  for (let i = 0; i < n; i++) {
    const y = from + (i + 0.5) * PITCH, side = i % 2 === 0, put = (u: number, v: number, w: number, h: number): void => { out.push({ kind: 'box', size: side ? [w, h, THICK] : [THICK, h, w], at: side ? [u, y + v, 0] : [0, y + v, u], color: PAINT[(i * 5) % PAINT.length] }); };
    for (const q of [-1, 1]) { put(q * (WIDE - THICK) / 2, 0, THICK, long); put(0, q * (long - THICK) / 2, WIDE - THICK * 2, THICK); }
  }
  return out;
}

interface One { id: string; slips: string; area: string; x: number; y: number; z: number; up: Thing; down: Thing; /** What became of it, since when, and whether he has seen it whole. */ end: '' | 'cut' | 'slipped'; t: number; whole: boolean }

export class ChainLink {
  private stage: Stage3D; private all: One[] = []; private known = new Set<string>();
  constructor(stage: Stage3D) { this.stage = stage; }
  private meet(w: World): void {
    for (const a of w.areas) {
      if (this.known.has(a.id)) continue; this.known.add(a.id);
      for (const r of a.ropes ?? []) if (r.iron) {
        const [x, y, z] = r.at, n = 'chain-link-' + r.id; this.stage.model(n + '-up', links(AT, r.high + OVER)); this.stage.model(n + '-down', links(-BELOW, AT));
        this.all.push({ id: r.id, slips: r.iron.slips, area: a.id, x, y, z, up: this.stage.add(n + '-up', { x, y, z, visible: false }), down: this.stage.add(n + '-down', { x, y, z, visible: false }), end: '', t: 0, whole: false });
      }
    }
  }
  /** Every step. */
  update(dt: number, w: World): void {
    this.meet(w); const h = w.hero;
    for (const q of this.all) {
      const here = w.areas.some((a) => a.id === q.area) && Math.hypot(q.x - h.x, q.z - h.z) < SEEN && Math.abs(q.y - h.y) < SEEN, end = w.did(q.id) ? 'cut' : w.did(q.slips) ? 'slipped' : '';
      if (end !== q.end) { q.end = end; q.t = q.whole && here ? 0 : 99; } if (!end) q.whole = here; else q.t += dt;
      const fall = WEIGHT * q.t * q.t / 2, k = end ? 1 : w.tips.get(q.id) ?? 0, low = -GIVES * k * k, rise = end === 'cut' ? UP * Math.max(0, q.t - 0.25 * (1 - Math.exp(-q.t * 4))) : 0;
      const up = here && (end === 'cut' ? rise < GONE : end ? fall < DEEP : true), down = here && (!end || fall < DEEP);
      if (q.up.visible !== up) q.up.visible = up; if (q.down.visible !== down) q.down.visible = down;
      q.up.y = q.y + (end === 'cut' ? rise : low - (end ? fall : 0)); q.down.y = q.y + (end === 'cut' ? 0 : low) - (end ? fall : 0);
    }
  }
}
