// What moves by itself where nobody walks, in the fourth to the tenth area: dust that hangs in the air, cloths and small signs that swing where
// they are fastened, and short cords with a strip of cloth under the ceilings. All of it slowly, nothing blinks, and nothing is ever in anybody's way.

import type { Part, Stage3D, Thing, ThingDef } from '../../../engine/api/stage3d';
import type { Area, Floor, Spot, Wall } from './types';
import { DEG } from './types';

/** What of the map's things swings: how high above its foot it is fastened, degrees to each side, seconds there and back. */
export const SWINGS: Record<string, { high: number; deg: number; beat: number }> = { 'p-sheet': { high: 8.8, deg: 1.1, beat: 8.4 }, 'p-sheet-short': { high: 2.1, deg: 3, beat: 5.6 }, 'p-lowsign': { high: 0.95, deg: 4.5, beat: 4.4 } };
/** The dust of an area: its colour and how much one sees of it, metres a second it drifts along x, up and along z, how large a speck is, how many times as long as wide. */
interface Air { color: string; drift: [number, number, number]; size: number; long?: number; cloth?: string; /** The most of the picture is taken there: so few specks, all in one, and two cords. */ tight?: number }
export const AIRS: Record<string, Air> = {
  // Threads from the washing; the white dust of the lead, which sinks; rust; and what the grass lets go. Over the high pan all that weighs little rises.
  street: { color: '#f6f1e6c8', drift: [0.16, -0.03, 0.09], size: 0.014, long: 2.6, cloth: '#a39b8d', tight: 4 }, foundry: { color: '#e6e2d8c0', drift: [0.03, -0.11, 0.02], size: 0.015, cloth: '#8f8a80', tight: 6 }, low: { color: '#e4ddd0c0', drift: [0.05, -0.07, 0.04], size: 0.015, cloth: '#777064', tight: 6 },
  high: { color: '#5f594fb8', drift: [0.08, 0.1, -0.05], size: 0.013, long: 2, cloth: '#d9d4c8' }, chain: { color: '#d9ab8bc0', drift: [0.02, -0.13, 0.03], size: 0.015, cloth: '#6b645a' }, mud: { color: '#f3ecd2c8', drift: [0.24, 0.02, 0.1], size: 0.015, long: 2.2 },
  // No wind goes up there: it only sinks.
  beam: { color: '#efe8d6b8', drift: [0, -0.05, 0], size: 0.014 },
};
/** The dust repeats after so many metres; how many specks lie in one such cube, and how far to each side the cubes reach. */
const CUBE = 8, SPECKS = 8, ROUND = 1;
/** From how far off the things that hang are seen, and how many cords at once. */
const SEEN = 90, CLOSE = 30, CORDS = 4, NEAR = 26, STOREY = 9;
/** A cord hangs so far down from its ceiling, and this much stays free above the ground below it. */
const CORD = 1.15, FREE = 2.5, APART = 11, WALL = 0.5;

const over = (f: Floor, x: number, z: number): boolean => { let side = 0; return f.p.every((a, i) => { const b = f.p[(i + 1) % f.p.length], s = (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]); if (Math.abs(s) < 1e-6) return true; if (side && side > 0 !== s > 0) return false; side = s; return true; }); };
const flat = (f: Floor): boolean => f.p.every((q) => Math.abs(q[2] - f.p[0][2]) < 0.02);
const apart = (w: Wall, x: number, z: number): number => { const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], t = Math.max(0, Math.min(1, ((x - w.a[0]) * dx + (z - w.a[1]) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(x - w.a[0] - dx * t, z - w.a[1] - dz * t) - w.t / 2; };

/** Where a cord can hang: under a level ceiling that one stands beneath, near a wall but not in it. */
export function hooks(a: Area): Spot[] {
  const out: Spot[] = []; if (!AIRS[a.id]?.cloth) return out;
  for (const c of a.floors) {
    if (!['roof', 'planks', 'beam', 'stone'].includes(c.look) || c.door || c.layer || c.when || !flat(c)) continue;
    const xs = c.p.map((q) => q[0]), zs = c.p.map((q) => q[1]), [x0, x1, z0, z1] = [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)], y = c.p[0][2] - (c.thick ?? 0.4); if (x1 - x0 < 3 || z1 - z0 < 3) continue;
    for (const [x, z] of [[x0 + 1.5, z0 + 1.5], [x1 - 1.5, z1 - 1.5], [x0 + 1.5, z1 - 1.5], [x1 - 1.5, z0 + 1.5]]) {
      if (!over(c, x, z) || out.some((q) => Math.hypot(q.x - x, q.z - z) < APART && Math.abs(q.y - y) < STOREY)) continue;
      let ground = -Infinity; for (const f of a.floors) if (f !== c && f.look !== 'unseen' && over(f, x, z)) { const h = Math.max(...f.p.map((q) => q[2])); if (h < y + 0.3 && h > ground) ground = h; }
      const room = y - ground; if (room < CORD + FREE || room > 9) continue;
      const beside = a.walls.map((w) => (w.y0 < y - 0.1 && w.y1 > y - CORD ? apart(w, x, z) : Infinity)); if (Math.min(...beside) < WALL || Math.min(...beside) > 3.2) continue;
      out.push({ x, y: y + 0.03, z });
    }
  }
  return out;
}

interface Hung { it: Thing; /** The simple one, drawn from afar. */ far?: Thing; x: number; y: number; z: number; yaw: number; deg: number; beat: number; late: number; area: string }

export class Breeze {
  private hung: Hung[] = []; private cords: Hung[] = []; private specks: Thing[] = []; private air = ''; private hooks = new Map<string, Spot[]>(); private time = 0; private wait = 0;
  constructor(private stage: Stage3D) {}
  /** `add`: puts a thing into the area, which goes with it. */
  hang(a: Area, all: { name: string; p: Part & { at?: [number, number, number] } }[], model: (name: string, part: string, parts: Part[]) => void, add: (name: string, def: ThingDef) => Thing): void {
    const rows: { name: string; x: number; y: number; z: number; yaw: number; high: number; of: { at: [number, number, number]; p: Part }[] }[] = [];
    for (const { name, p } of all) {
      const at = p.at!, scale = 'scale' in p ? p.scale : 1, high = SWINGS[name].high * (Array.isArray(scale) ? scale[1] : (scale as number) ?? 1), yaw = ('turn' in p && p.turn?.[1]) || 0;
      // What hangs on one line, side by side, swings as one.
      const row = rows.find((q) => q.name === name && q.yaw === yaw && Math.abs(q.y - at[1] - high) < 0.3 && Math.abs((at[0] - q.x) * Math.sin(yaw / DEG) + (at[2] - q.z) * Math.cos(yaw / DEG)) < 0.2 && Math.hypot(at[0] - q.x, at[2] - q.z) < 8);
      if (row) row.of.push({ at, p }); else rows.push({ name, x: at[0], y: at[1] + high, z: at[2], yaw, high, of: [{ at, p }] });
    }
    for (const q of rows) {
      const n = `hung-${a.id}-${Math.round(q.x * 10)}-${Math.round(q.y * 10)}-${Math.round(q.z * 10)}`, how = SWINGS[q.name];
      for (const far of ['', '-far']) model(n + far, q.name, q.of.map((o) => ({ ...o.p, name: q.name + far, at: [o.at[0] - q.x, o.at[1] - q.y, o.at[2] - q.z] }) as Part));
      this.hung.push({ it: add(n, { x: q.x, y: q.y, z: q.z }), far: add(n + '-far', { x: q.x, y: q.y, z: q.z, visible: false }), x: q.x, y: q.y, z: q.z, yaw: q.yaw, deg: how.deg, beat: how.beat, late: q.x * 0.7 + q.z * 0.4, area: a.id });
    }
  }
  stands(a: Area): void { if (AIRS[a.id]) this.hooks.set(a.id, hooks(a)); }
  forget(gone: (q: Thing) => boolean): void { this.hung = this.hung.filter((q) => !gone(q.it)); }
  /** The specks of one cube, again and again to all sides, so that one never sees where it ends. */
  private dust(id: string): void {
    const { color, size, long = 1 } = AIRS[id], die = (n: number): number => { const v = Math.sin(n * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); };
    const tight = AIRS[id].tight; for (const q of this.specks) q.remove(); this.specks = [];
    for (const layer of tight ? [0] : [0, 1]) {
      const parts: Part[] = [];
      for (let i = 0; i < (tight ?? SPECKS); i++) { const k = i * 7 + layer * 91, s = size * (0.7 + 0.8 * die(k + 3)); for (let x = -ROUND; x <= ROUND; x++) for (let y = -1; y < 1; y++) for (let z = -ROUND; z <= ROUND; z++) parts.push({ kind: 'glb', name: 'p-face-1111', at: [(x + die(k) - 0.5) * CUBE, (y + die(k + 1)) * CUBE, (z + die(k + 2) - 0.5) * CUBE], turn: [die(k + 4) * 70 - 35, die(k + 5) * 360, die(k + 6) * 360], scale: [s, s * long, 1], color, bright: true }); }
      this.stage.model('specks-' + layer, parts, { paint: 'clear', twoSided: true }); this.specks[layer] = this.stage.add('specks-' + layer);
    }
    const { cloth } = AIRS[id]; for (const q of this.cords) q.it.remove(); this.cords = []; if (!cloth) return;
    this.stage.model('hung-cord', [{ kind: 'box', size: [0.022, 0.72, 0.022], at: [0, -0.36, 0], color: '#5a5247' }, { kind: 'box', size: [0.05, 0.06, 0.05], at: [0, -0.72, 0], turn: [0, 30, 0], color: '#4a4339' }, { kind: 'plate', points: [[-0.05, 0], [0.05, 0], [0.085, -0.2], [0.06, -0.41], [0.012, -0.34], [-0.04, -0.4], [-0.075, -0.18]], depth: 0.012, at: [0, -0.72, 0], color: cloth }]);
    this.cords = Array.from({ length: tight ? 2 : CORDS }, () => ({ it: this.stage.add('hung-cord', { visible: false }), x: 0, y: 0, z: 0, yaw: 0, deg: 3.4, beat: 4.8, late: 0, area: id }));
  }
  update(dt: number, here: string, eye: Spot, still = false): void {
    this.time += dt; const id = !still && AIRS[here] ? here : ''; if (id !== this.air) { this.air = id; if (id) this.dust(id); for (const q of [...this.specks, ...this.cords.map((c) => c.it)]) q.visible = false; this.wait = 0; }
    if (id) {
      const [dx, dy, dz] = AIRS[id].drift, t = this.time;
      this.specks.forEach((it, i) => {
        // The two halves do not go quite the same way, or one would see a pane move.
        const k = i ? 0.72 : 1, off = [dx * k * t + 0.22 * Math.sin(t * 0.31 + i * 2), dy * (i ? 1.25 : 1) * t + 0.12 * Math.sin(t * 0.43 + i), dz * (i ? 1.3 : 1) * t + 0.22 * Math.cos(t * 0.27 + i * 3)], snap = (e: number, o: number): number => o + CUBE * Math.round((e - o) / CUBE);
        it.x = snap(eye.x, off[0]); it.y = snap(eye.y, off[1]); it.z = snap(eye.z, off[2]); if (!it.visible) it.visible = true;
      });
      // Four times a second it is looked which cords are nearest; one that is seen stays where it is.
      if (this.cords.length && (this.wait -= dt) <= 0) {
        this.wait = 0.25; const near = (this.hooks.get(id) ?? []).filter((q) => Math.abs(q.y - eye.y) < STOREY).map((q) => ({ q, d: Math.hypot(q.x - eye.x, q.z - eye.z) })).filter((q) => q.d < NEAR).sort((p, q) => p.d - q.d).slice(0, this.cords.length).map((q) => q.q);
        for (const c of this.cords) if (c.it.visible && !near.some((q) => q.x === c.x && q.z === c.z && q.y === c.y)) c.it.visible = false;
        for (const q of near) if (!this.cords.some((c) => c.it.visible && c.x === q.x && c.z === q.z && c.y === q.y)) { const c = this.cords.find((o) => !o.it.visible)!; Object.assign(c, { x: q.x, y: q.y, z: q.z, yaw: (q.x * 37 + q.z * 53) % 360, late: q.x + q.z * 0.6 }); c.it.x = q.x; c.it.y = q.y; c.it.z = q.z; c.it.ry = c.yaw; c.it.visible = true; }
      }
    }
    for (const q of this.cords) if (q.it.visible) this.swing(q);
    for (const q of this.hung) {
      const d = Math.hypot(q.x - eye.x, q.z - eye.z), near = d < CLOSE, far = !near && d < SEEN; if (q.it.visible !== near) q.it.visible = near; if (q.far!.visible !== far) q.far!.visible = far;
      if (d < SEEN) { this.swing(q); q.far!.rx = q.it.rx; q.far!.rz = q.it.rz; }
    }
  }
  /** To and fro across its own breadth, never twice quite the same. */
  private swing(q: Hung): void {
    const k = this.time / q.beat * Math.PI * 2 + q.late, a = (0.7 * Math.sin(k) + 0.3 * Math.sin(k * 0.57 + 1.3)) * q.deg, w = q.yaw / DEG; if (q.it.ry) { q.it.rx = a; q.it.rz = a * 0.4 * Math.sin(k * 0.71); } else { q.it.rx = a * Math.cos(w); q.it.rz = -a * Math.sin(w); }
  }
}
