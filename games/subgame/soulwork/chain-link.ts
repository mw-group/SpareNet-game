// The little chain between the last two links, the one with `iron` in types.ts `ropes`. Rules: world.ts. While somebody heavy bends the iron
// it hangs on, it comes down by a hand; let go, it goes up again. Cut, what is above the blow is drawn up and what is below it falls;
// slipped off, all of it falls. Whoever comes later finds nothing there.

import type { Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import { MODELS } from './models';
import type { World } from './world';

/** How far it goes on under the ground beside it and, up to the roof, above what one can reach, and at what height a blow parts it. */
const BELOW = 6, OVER = 5.5, AT = 1.1;
/** One link: from one to the next, how wide it is, how thick its iron. */
const PITCH = 0.24, WIDE = 0.17, THICK = 0.04;
/** Iron, and here and there a link that has rusted. The pictures of the area have been let go by the time this is made. */
const PAINT = ['#383532', '#322f2d', '#43372f', '#363330', '#3c3936', '#483428', '#33302d'];
/** How far it gives before it slips. Upward: metres a second, reached little by little, and after how many it is out of sight; downward it falls. */
const GIVES = 0.5, UP = 5, GONE = 9, WEIGHT = 9, DEEP = 45;
/** The two on its ends (models/pair.glb): the light one's cuff is so high over the ground beside it, the heavy one's so far under it; which way they look. */
const LIGHT = 3.66, HEAVY = -1.75, LOOK = 90;
/** Their clip `held`: up to here it goes with the iron as it bends, the rest once the chain has slipped. Its cuffs from then on, light and heavy: seconds, across, up, towards him. */
const BENT = 2, LANDS: [t: number, light: V, heavy: V][] = [[2, [0, 3.16, 0], [0, -1.25, 0]], [2.25, [-0.02, 3.12, 0.22], [0.01, -1.22, 0.29]], [2.5, [-0.08, 3.07, 0.76], [0.02, -1.17, 0.84]], [2.75, [-0.14, 3.01, 1.46], [0.01, -1.08, 1.54]], [3, [-0.18, 2.77, 1.99], [-0.05, -0.57, 1.85]], [3.25, [-0.17, 2.34, 2.17], [-0.08, 0.19, 1.92]], [3.5, [-0.12, 1.67, 1.79], [-0.08, 1, 1.74]], [3.75, [-0.11, 1.16, 1.36], [-0.08, 0.9, 1.39]], [4, [-0.11, 0.92, 1.09], [-0.09, 0.81, 1.14]]];
/** Their cuffs as they stand in the street, and how far the chain between them hangs down. */
const STAND: [V, V] = [[-0.03, 1.04, 0.23], [0.06, 1.07, 0.16]], SAG = 0.42;
/** The same while they walk: farther apart, so it hangs less deep. */
const WALK: [V, V] = [[-0.17, 1, 0.29], [0.165, 0.96, 0.005]], LESS = 0.34;
/** Metres at which the two first look at him. */
const NOTICE = 7;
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

type V = [number, number, number];
/** A short piece that hangs down between two hands. */
function loop(a: V, b: V, sag: number): Part[] {
  const n = 9, at = (k: number): V => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - sag * 4 * k * (1 - k), a[2] + (b[2] - a[2]) * k];
  return Array.from({ length: n }, (_, i): Part => { const p = at(i / n), q = at((i + 1) / n), x = q[0] - p[0], y = q[1] - p[1], z = q[2] - p[2], long = Math.hypot(x, y, z); return { kind: 'box', size: i % 2 ? [WIDE * 0.55, long * 1.1, THICK * 0.8] : [THICK * 0.8, long * 1.1, WIDE * 0.55], at: [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2], turn: [Math.asin(z / long) * 180 / Math.PI, 0, Math.atan2(-x, y) * 180 / Math.PI], color: PAINT[i % PAINT.length] }; });
}

interface One { id: string; slips: string; area: string; x: number; y: number; z: number; up: Thing; down: Thing; /** What became of it, since when, and whether he has seen it whole. */ end: '' | 'cut' | 'slipped'; t: number; whole: boolean }

export class ChainLink {
  private stage: Stage3D; private all: One[] = []; private known = new Set<string>();
  constructor(stage: Stage3D) { this.stage = stage; }
  /** The two on it: the same file twice, each time one of them, for the light one goes up and the heavy one down. `it`: where they are spoken to. */
  private two: { light: Thing; heavy: Thing } | null = null; private stands: { talks: boolean; seen: boolean; near: boolean; looks: number; it: Thing } | null = null;
  men(it: Thing, seen: boolean, talks: boolean, dt: number): void { const s = this.stands ??= { talks, seen, near: false, looks: 9, it }; s.talks = talks; s.it = it; s.looks += dt; }
  /** Their file goes. */
  strip(): void { this.two?.light.remove(); this.two?.heavy.remove(); this.two = null; this.stands = null; }
  /** What hangs between them where they are on the ground; it goes with `man`. The answer sets which of the two it is. */
  short(man: Thing): (walks: boolean) => void {
    this.stage.model('chain-short', loop(...STAND, SAG)); this.stage.model('chain-walks', loop(...WALK, LESS)); const a = this.stage.add('chain-short', { parent: man }), b = this.stage.add('chain-walks', { parent: man, visible: false });
    return (walks) => { if (b.visible !== walks) { b.visible = walks; a.visible = !walks; } };
  }
  private pose(q: One, h: World['hero'], k: number, fall: number, rise: number, up: boolean, down: boolean): void {
    const s = this.stands; if (!s) return; const make = (own: string, other: string): Thing => { const t = this.stage.add('pair', { x: q.x, z: q.z, ry: LOOK }); t.show(other, false); t.show(own, true); return t; }, { light, heavy } = this.two ??= { light: make('light', 'heavy'), heavy: make('heavy', 'light') };
    const near = Math.hypot(h.x - q.x, h.z - q.z) < NOTICE && Math.abs(h.y - q.y) < 2; if (near && !s.near && !q.end) s.looks = 0; s.near = near;
    const slipped = q.end === 'slipped', held = slipped ? Math.min(LANDS[LANDS.length - 1][0], BENT + q.t) : k * BENT, clip = slipped || (held > 0 && !q.end) ? 'held' : s.talks ? 'hangs-talk' : s.looks < 3 ? 'looks' : 'hangs';
    for (const [t, on, y] of [[light, slipped || up, rise], [heavy, slipped || down, q.end === 'cut' ? -fall : 0]] as const) {
      const see = s.it.visible && on; if (t.visible !== see) t.visible = see; t.y = q.y + y; if (clip === 'held') { t.play('held', { loop: false, fade: 0.2, flow: false }); t.speed = 0; t.time = held; } else { t.speed = 1; t.play(clip, { loop: clip !== 'looks', fade: 0.3 }); }
    }
  }
  /** The chain between the two cuffs, wherever they are. */
  private between(q: One, a: V, b: V): void {
    const f = LOOK * Math.PI / 180, x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2], long = Math.hypot(x, y, z), k = long / (LIGHT - HEAVY), [n, m] = [a[0] * Math.cos(f) + a[2] * Math.sin(f), -a[0] * Math.sin(f) + a[2] * Math.cos(f)];
    const rx = Math.asin(long ? z / long : 0) * 180 / Math.PI, rz = Math.atan2(-x, y) * 180 / Math.PI;
    for (const t of [q.up, q.down]) { t.scale(1, k, 1); t.ry = LOOK; t.rx = rx; t.rz = rz; const o = -HEAVY * k; t.x = q.x + n + (o * (x * Math.cos(f) + z * Math.sin(f))) / (long || 1); t.y = q.y + a[1] + (o * y) / (long || 1); t.z = q.z + m + (o * (-x * Math.sin(f) + z * Math.cos(f))) / (long || 1); }
  }
  private meet(w: World): void {
    for (const a of w.areas) {
      if (this.known.has(a.id)) continue; this.known.add(a.id);
      for (const r of a.ropes ?? []) if (r.iron) {
        const [x, y, z] = r.at, n = 'chain-link-' + r.id, men = !!MODELS.pair; this.stage.model(n + '-up', links(AT, men ? LIGHT : r.high + OVER)); this.stage.model(n + '-down', links(men ? HEAVY : -BELOW, AT));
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
      if (MODELS.pair) {
        this.pose(q, h, end ? 0 : k, fall, rise, up, down);
        if (end === 'slipped') {
          // It stays between them, and they come down on this side of the gap.
          const t = Math.min(4, BENT + q.t), i = Math.max(1, LANDS.findIndex((o) => o[0] >= t)), [t0, a0, b0] = LANDS[i - 1], [t1, a1, b1] = LANDS[i], u = (t - t0) / (t1 - t0), mix = (a: V, b: V): V => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u], on = here && q.t < 90 && !!this.stands?.it.visible;
          this.between(q, mix(b0, b1), mix(a0, a1)); if (q.up.visible !== on) q.up.visible = on; if (q.down.visible !== on) q.down.visible = on; continue;
        }
        if (!end) { this.between(q, [0, HEAVY + GIVES * k, 0], [0, LIGHT - GIVES * k, 0]); continue; }
        this.between(q, [0, HEAVY, 0], [0, LIGHT, 0]);
      }
      q.up.y = q.y + (end === 'cut' ? rise : low - (end ? fall : 0)); q.down.y = q.y + (end === 'cut' ? 0 : low) - (end ? fall : 0);
    }
  }
}
