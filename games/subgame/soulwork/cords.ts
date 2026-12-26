// The ropes that stand up from a ring in the ground, somebody floating at the other end (types.ts, `ropes`). Whole, they stand straight.
// Cut, what is left above goes up and away, and a hand's length lies beside the ring. Once he who drew them all in has fallen, those of his room hang down.
// Chains have their links in the area's own parts and are not drawn here.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import type { World } from './world';

/** At what height a blow parts it, metres a second what is above goes up, and how far. */
const AT = 1.1, UP = 3.2, AWAY = 14;
/** How far off they are still seen, sideways and in height, and how near to each other some make one group: whole, it is drawn at once. */
const SEEN = 44, FLOORS = 40, GROUP = 24;
/** Whose fall lets go of which ropes. */
const LETS: [done: string, ropes: string][] = [['high-gatherer', 'high-other-']];
/** Degrees and seconds of one swing of a rope that hangs, and how much of it lies on the ground. */
const SWING = 2.2, BEAT = 5.3, SPARE = 2;
const PAINT = '#4b453d', THICK = 0.035;

interface One { id: string; x: number; y: number; z: number; high: number; up: Thing | null; rest: Thing | null; gone: number; lies: number }
interface Group { area: string; all: One[]; whole: Thing }

export class Cords {
  private stage: Stage3D; private groups: Group[] = []; private known = new Set<string>(); private time = 0;
  constructor(stage: Stage3D) {
    this.stage = stage;
    // A few turns, let fall: what is too much of it when nothing holds it up any more.
    const turns = Array.from({ length: 9 }, (_, i) => { const a = i * 1.05, r = 0.16 + i * 0.028, b = a + 1.05, q = r + 0.028, x = Math.cos(a) * r, z = Math.sin(a) * r, u = Math.cos(b) * q, v = Math.sin(b) * q; return { kind: 'box' as const, size: [Math.hypot(u - x, v - z) + THICK, THICK * 1.6, THICK * 1.6] as [number, number, number], at: [(x + u) / 2, THICK * 0.8 + (i > 5 ? 0.03 : 0), (z + v) / 2] as [number, number, number], turn: [0, -Math.atan2(v - z, u - x) * 180 / Math.PI, 0] as [number, number, number], color: PAINT }; });
    stage.model('cord-heap', turns); stage.model('cord-end', [{ kind: 'cylinder', radius: THICK, height: AT, at: [AT / 2, THICK, 0], turn: [0, 0, 90], color: PAINT }]);
  }
  private meet(w: World): void {
    for (const a of w.areas) {
      if (this.known.has(a.id)) continue; this.known.add(a.id); const mine: Group[] = [];
      for (const r of a.ropes ?? []) {
        if (r.iron) continue; const [x, y, z] = r.at, one: One = { id: r.id, x, y, z, high: r.high, up: null, rest: null, gone: AWAY, lies: 0 };
        const g = mine.find((q) => Math.abs(q.all[0].y - y) < 6 && q.all.every((o) => Math.hypot(o.x - x, o.z - z) < GROUP)); if (g) g.all.push(one); else mine.push({ area: a.id, all: [one], whole: null! });
      }
      for (const g of mine) { const name = `cords-${g.all[0].id}`; this.stage.model(name, g.all.map((o) => ({ kind: 'cylinder' as const, radius: THICK, height: o.high, at: [o.x, o.y + o.high / 2, o.z] as [number, number, number], color: PAINT }))); g.whole = this.stage.add(name, { visible: false }); this.groups.push(g); }
    }
  }
  /** Every step. */
  update(dt: number, w: World): void {
    this.meet(w); if (!this.groups.length) return; this.time += dt; const h = w.hero, on = (t: Thing | null, v: boolean): void => { if (t && t.visible !== v) t.visible = v; };
    for (const g of this.groups) {
      const o = g.all[0], here = w.areas.some((a) => a.id === g.area) && Math.hypot(o.x - h.x, o.z - h.z) < SEEN && Math.abs(o.y - h.y) < FLOORS;
      const state = g.all.map((q) => { if (LETS.some(([d, ids]) => q.id.startsWith(ids) && w.deeds.done.includes(d))) return 2; const c = w.cords.find((k) => k.id === q.id); return (c ? c.cut : w.deeds.done.includes(q.id)) ? 1 : 0; });
      const whole = state.every((s) => !s); on(g.whole, here && whole); if (whole) { for (const q of g.all) { q.gone = 0; on(q.up, false); on(q.rest, false); } continue; }
      g.all.forEach((q, i) => {
        const s = state[i], up = q.up ??= this.stage.add('rope', { x: q.x, z: q.z, visible: false });
        if (s === 1) {
          // One that was cut before he came is long gone: only one that has been seen whole starts from the ground.
          if (!here) q.gone = AWAY; q.gone = Math.min(AWAY, q.gone + dt * UP); on(up, here && q.gone < AWAY); up.y = q.y + AT + q.gone; up.rx = up.rz = 0; up.scale(1, q.high - AT, 1);
        } else {
          q.gone = 0; on(up, here);
          if (s === 0) { up.y = q.y; up.rx = up.rz = 0; up.scale(1, q.high, 1); } else { const k = this.time / BEAT * Math.PI * 2 + i * 1.7; up.y = q.y + q.high; up.rx = 180 + Math.sin(k) * SWING; up.rz = Math.sin(k * 0.71 + i) * SWING * 0.7; up.scale(1, q.high - 0.04, 1); }
        }
        if (s && !q.rest) q.rest = this.stage.add('cord-end', { x: q.x, y: q.y, z: q.z, ry: i * 77 });
        if (s && q.rest && q.lies !== s) { q.lies = s; q.rest.model(s === 2 ? 'cord-heap' : 'cord-end'); q.rest.scale(s === 2 ? SPARE : 1); }
        on(q.rest, here && s > 0);
      });
    }
  }
}
