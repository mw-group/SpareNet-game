// The ropes that stand up from a ring in the ground, somebody floating at the other end (types.ts, `ropes`). Whole, they stand straight.
// Cut, what is left above goes up and away, and a hand's length lies beside the ring. Once he who drew them all in has fallen, those of his room hang down.
// Chains have their links in the area's own parts and are not drawn here.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { MODELS, sheetOf } from './models';
import type { Area } from './types';
import type { World } from './world';

/** At what height a blow parts it, metres a second what is above goes up, and how far. */
const AT = 1.1, UP = 3.2, AWAY = 14;
/** How far off they are still seen, sideways and in height, and how near to each other some make one group: whole, it is drawn at once. */
const SEEN = 44, FLOORS = 40, GROUP = 24;
/** Whose fall lets go of which ropes. */
const LETS: [done: string, ropes: string][] = [['high-gatherer', 'high-other-']];
/** Degrees and seconds of one swing of a rope that hangs. */
const SWING = 2.2, BEAT = 5.3;
const PAINT = '#4b453d', THICK = 0.035;
/** Metres from the end of the rope to the middle of the robe, for either kind; and how much of itself it has lost when it is out of sight. */
const BELT = [0.24, 0.29], LESS = 0.7;
const TINT = '#8a8074';
/** The inside of the ring's upper edge: there a rope begins that is pulled. */
const FOOT = 0.46;

interface One { id: string; x: number; y: number; z: number; high: number; up: Thing | null; rest: Thing | null; gone: number; lies: number; /** Seconds it is left out yet, because it stood between the eye and him. */ off: number; out?: [number, number]; lid?: true }
/** What the files give to one rope: the robe that floats, the knot at the ring, and the knot when nobody pulls any more. */
interface Worn { robe: Thing; y: number; knot: Thing; loose: Thing }
interface Group { area: string; all: One[]; whole: Thing }

/** Which of them stand together. */
const grouped = <T extends { at: [number, number, number] }>(all: T[]): T[][] => { const out: T[][] = []; for (const r of all) { const [x, y, z] = r.at, g = out.find((q) => Math.abs(q[0].at[1] - y) < 6 && q.every((o) => Math.hypot(o.at[0] - x, o.at[2] - z) < GROUP)); if (g) g.push(r); else out.push([r]); } return out; };
export class Cords {
  private stage: Stage3D; private groups: Group[] = []; private known = new Set<string>(); private time = 0;
  constructor(stage: Stage3D) {
    this.stage = stage;
    // A few turns, let fall: what is too much of it when nothing holds it up any more.
    const point = (i: number): [number, number, number] => { const a = i * 0.4, r = 0.17 + i * 0.0085 + 0.035 * Math.sin(i * 0.31 + 1); return [Math.cos(a) * r + 0.07 * Math.sin(i * 0.17), THICK * 0.7 + 0.05 * Math.max(0, Math.sin(i * 0.45)) ** 2, Math.sin(a) * r * 0.86]; };
    const turns = Array.from({ length: 42 }, (_, i) => { const a = point(i), b = point(i + 1), long = Math.hypot(b[0] - a[0], b[2] - a[2]); return { kind: 'box' as const, size: [long + THICK * 0.6, THICK * 1.3, THICK * 1.3] as [number, number, number], at: a.map((v, k) => (v + b[k]) / 2) as [number, number, number], turn: [0, -Math.atan2(b[2] - a[2], b[0] - a[0]) * 180 / Math.PI, 0] as [number, number, number], color: PAINT }; });
    stage.model('cord-heap', turns); stage.model('cord-end', [{ kind: 'cylinder', radius: THICK, height: AT, at: [AT / 2, THICK, 0], turn: [0, 0, 90], color: PAINT }]);
  }
  /** The robes and knots of an area, made with its other things, once its files are there. */
  private worn = new Map<string, Worn>(); private sets = new Map<string, Thing>();
  dress(s: Pick<Stage3D, 'add' | 'model'>, a: Area): void {
    const all = (a.ropes ?? []).filter((r) => !r.iron); if (!all.length || !MODELS['p-robe-a'] || !MODELS['p-knot-taut']) return;
    const own = { image: sheetOf(a.id, 'p-robe-a'), fit: 'file' as const, twoSided: true }, name = (n: string): string => `${a.id}-${n}`;
    for (const n of ['robe-a', 'robe-b', 'knot-taut', 'knot-slack']) s.model(name(n), [{ kind: 'glb', name: 'p-' + n, ...(n.startsWith('knot') ? { color: TINT } : {}) }], own);
    const lies = (id: string): { kind: number; ry: number } => { const i = all.findIndex((r) => r.id === id); return { kind: i % 2, ry: (i * 137 + 40) % 360 }; };
    for (const r of all) { const [x, y, z] = r.at, { kind, ry } = lies(r.id), hid = { x, z, visible: false }; this.worn.set(r.id, { y: y + r.high + BELT[kind], robe: s.add(name(kind ? 'robe-b' : 'robe-a'), { ...hid, y: y + r.high + BELT[kind], ry }), knot: s.add(name('knot-taut'), { ...hid, y, ry }), loose: s.add(name('knot-slack'), { ...hid, y, ry }) }); }
    // Whole, those that stand together are one draw.
    for (const g of grouped(all)) { const n = `robes-${g[0].id}`; s.model(n, g.flatMap((r) => { const [x, y, z] = r.at, { kind, ry } = lies(r.id); return [{ kind: 'glb' as const, name: kind ? 'p-robe-b' : 'p-robe-a', at: [x, y + r.high + BELT[kind], z] as [number, number, number], turn: [0, ry, 0] as [number, number, number] }, { kind: 'glb' as const, name: 'p-knot-taut', at: [x, y, z] as [number, number, number], turn: [0, ry, 0] as [number, number, number], color: TINT }]; }), own); this.sets.set(g[0].id, s.add(n, { visible: false })); }
  }
  /** An area goes, and its things with it. */
  forget(gone: (t: Thing) => boolean): void { for (const [id, q] of this.worn) if (gone(q.robe)) this.worn.delete(id); for (const [id, q] of this.sets) if (gone(q)) this.sets.delete(id); }
  private meet(w: World): void {
    for (const a of w.areas) {
      if (this.known.has(a.id)) continue; this.known.add(a.id);
      const mine: Group[] = grouped((a.ropes ?? []).filter((r) => !r.iron)).map((g) => ({ area: a.id, whole: null!, all: g.map((r): One => ({ id: r.id, x: r.at[0], y: r.at[1], z: r.at[2], high: r.high, up: null, rest: null, gone: Infinity, lies: 0, off: 0, out: r.out, lid: r.lid })) }));
      for (const g of mine) { const name = `cords-${g.all[0].id}`; this.stage.model(name, g.all.map((o) => ({ kind: 'cylinder' as const, radius: THICK, height: o.high - FOOT, at: [o.x, o.y + (o.high + FOOT) / 2, o.z] as [number, number, number], color: PAINT }))); g.whole = this.stage.add(name, { visible: false }); this.groups.push(g); }
    }
  }
  /** It hangs from its upper end, and swings a little. */
  private swings(up: Thing, q: One, i: number): void { const k = this.time / BEAT * Math.PI * 2 + i * 1.7; up.y = q.y + q.high; up.rx = 180 + Math.sin(k) * SWING; up.rz = Math.sin(k * 0.71 + i) * SWING * 0.7; }
  /** Whether it stands between the eye and him: then it is not drawn, however near to him it is. */
  private hides(q: One, w: World, e: { x: number; y: number; z: number }): boolean {
    const h = w.hero, dx = h.x - e.x, dz = h.z - e.z, long = Math.hypot(dx, dz) || 1, u = ((q.x - e.x) * dx + (q.z - e.z) * dz) / long, y = e.y + (h.y + 1 - e.y) * u / long;
    return u > -0.2 && u < long - 0.15 && Math.abs((q.x - e.x) * dz - (q.z - e.z) * dx) / long < 0.32 && y > q.y && y < q.y + q.high;
  }
  /** Every step, with the place of the eye. */
  update(dt: number, w: World, eye: { x: number; y: number; z: number }): void {
    this.meet(w); if (!this.groups.length) return; this.time += dt; const h = w.hero, on = (t: Thing | null, v: boolean): void => { if (t && t.visible !== v) t.visible = v; };
    for (const g of this.groups) {
      const o = g.all[0], here = w.areas.some((a) => a.id === g.area) && Math.hypot(o.x - h.x, o.z - h.z) < SEEN && Math.abs(o.y - h.y) < FLOORS;
      const state = g.all.map((q) => { if (LETS.some(([d, ids]) => q.id.startsWith(ids) && w.deeds.done.includes(d))) return 2; const c = w.cords.find((k) => k.id === q.id); return (c ? c.cut : w.deeds.done.includes(q.id)) ? 1 : 0; });
      if (here) g.all.forEach((q, i) => { if (state[i] !== 1 && this.hides(q, w, eye)) q.off = 0.3; else q.off -= dt; });
      const whole = state.every((s) => !s) && !(here && g.all.some((q) => q.off > 0)); on(g.whole, here && whole); on(this.sets.get(g.all[0].id) ?? null, here && whole);
      if (whole) { for (const q of g.all) { q.gone = 0; on(q.up, false); on(q.rest, false); const k = this.worn.get(q.id); if (k) { on(k.robe, false); on(k.knot, false); on(k.loose, false); } } continue; }
      g.all.forEach((q, i) => {
        const s = state[i], k = this.worn.get(q.id), side = q.out ? Math.hypot(q.out[0] - q.x, q.out[1] - q.z) : 0, end = side + AWAY, up = q.up ??= this.stage.add('rope', { x: q.x, z: q.z, visible: false });
        if (s === 1) {
          // One that was cut before he came is long gone: only one that has been seen whole starts from the ground.
          if (!here) q.gone = Infinity; q.gone = Math.min(end, q.gone + dt * UP); const seen = here && (q.lid || q.gone < end), over = side ? Math.min(1, q.gone / side) : 1, rise = q.lid ? 0 : Math.max(0, q.gone - side), x = q.x + (q.out ? (q.out[0] - q.x) * over : 0), z = q.z + (q.out ? (q.out[1] - q.z) * over : 0);
          on(up, seen); up.x = x; up.z = z;
          if (q.lid) { this.swings(up, q, i); up.scale(1, q.high - AT, 1); } else { up.y = q.y + AT + rise; up.rx = up.rz = 0; up.scale(1, q.high - AT, 1); }
          if (k) { on(k.robe, seen); k.robe.x = x; k.robe.z = z; k.robe.y = k.y + rise; k.robe.scale(1 - LESS * (rise / AWAY) ** 2); }
        } else {
          q.gone = 0; on(up, here && q.off <= 0); up.x = q.x; up.z = q.z; if (k) { on(k.robe, here); k.robe.x = q.x; k.robe.y = k.y; k.robe.z = q.z; k.robe.scale(1); }
          if (s === 0) { up.y = q.y + FOOT; up.rx = up.rz = 0; up.scale(1, q.high - FOOT, 1); } else { this.swings(up, q, i); up.scale(1, q.high - 0.04, 1); }
        }
        if (s && !q.rest) q.rest = this.stage.add('cord-end', { x: q.x, y: q.y, z: q.z, ry: i * 77 });
        if (s && q.rest && q.lies !== s) { q.lies = s; q.rest.model(s === 2 ? 'cord-heap' : 'cord-end'); }
        on(q.rest, here && s > 0 && !(k && s === 1)); if (k) { on(k.knot, here && !s && q.off <= 0); on(k.loose, here && s === 1); }
      });
    }
  }
}
