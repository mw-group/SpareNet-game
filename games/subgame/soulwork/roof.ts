// Roofs. The map gives a flat slab; what is drawn on it is a roof of stone slates with a ridge that has sunk a little, eaves that stand out over the
// walls and are dark below, the ends of the rafters, and beams under the ceiling inside. Where one can walk on it the slab stays as it is and only
// gets an edge. Nothing here is solid: what one stands on, runs into and what stops the eye is still the slab and the walls of the map alone.

import type { Area, Floor, Wall } from './types';
import type { Part } from '../../../engine/api/stage3d';

/** One piece: where it counts as lying, what it looks like. `far`: only for the picture from afar; `near`: only for the one from near by. */
export interface Piece { x: number; z: number; look: string; part?: Part; floor?: Floor; far?: true; near?: true; /** So much of its light is left. */ dim?: number }
/** Which slabs, by a place on them (docs/ROOFS.md). `flat`: only an edge. `high`: it leans with that side against something higher, else it has its ridge in the middle. `rise`: metres up for each metre in. */
interface Roof { at: [x: number, z: number, y: number]; flat?: true; high?: 'e' | 'w' | 'n' | 's'; rise?: number }
const ROOFS: Record<string, Roof[]> = {
  // The open shed beside the yard, seen from the first lamp.
  gate: [{ at: [16, -181, 6], high: 'e' }],
};

/** How far the eaves stand out, the depth of one row of slates, how much of it lies under the next, how thick it is, metres between two rafters and two beams. */
const OUT = 0.42, ROW = 1.15, LAP = 0.22, SLATE = 0.09, RAFTER = 1.5, BEAM = 2.7;

/** Where an area has no picture for it. */
const COLORS: Record<string, string> = { roof: '#8a8780', wall: '#8e8b85', wood: '#574b3e' };
/** A number from 0 to 1 that belongs to this place. */
const luck = (x: number, y: number, z: number): number => { const s = Math.sin(x * 12.9898 + y * 37.719 + z * 78.233) * 43758.5453; return s - Math.floor(s); };
const span = (f: Floor): { x0: number; x1: number; z0: number; z1: number; y: number } => { const xs = f.p.map((c) => c[0]), zs = f.p.map((c) => c[1]); return { x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs), y: f.p[0][2] }; };
/** Whether a wall stands there that goes on above the slab: no eaves into it. */
const against = (w: Wall, x: number, z: number, y: number): boolean => {
  if (w.look === 'unseen' || w.y1 < y + 0.4 || w.y0 > y + 0.6) return false; const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz) || 1, u = ((x - w.a[0]) * dx + (z - w.a[1]) * dz) / l, v = ((x - w.a[0]) * dz - (z - w.a[1]) * dx) / l; return u > -0.2 && u < l + 0.2 && Math.abs(v) < w.t / 2 + 0.2;
};

export function roofs(a: Area): Piece[] {
  const all: Piece[] = [];
  for (const r of ROOFS[a.id] ?? []) {
    const f = a.floors.find((q) => { if (q.look !== 'roof') return false; const s = span(q); return Math.abs(s.y - r.at[2]) < 0.3 && r.at[0] > s.x0 && r.at[0] < s.x1 && r.at[1] > s.z0 && r.at[1] < s.z1; }); if (!f) continue;
    const s = span(f), alongX = r.high ? r.high === 'n' || r.high === 's' : s.x1 - s.x0 > s.z1 - s.z0, long = alongX ? s.x1 - s.x0 : s.z1 - s.z0, wide = alongX ? s.z1 - s.z0 : s.x1 - s.x0, thick = f.thick ?? 0.4;
    /** u along the ridge from its middle, v away from it, to the world. */
    const at = (u: number, v: number): [number, number] => (alongX ? [(s.x0 + s.x1) / 2 + u, (s.z0 + s.z1) / 2 + v] : [(s.x0 + s.x1) / 2 + v, (s.z0 + s.z1) / 2 + u]);
    const quad = (look: string, u0: number, u1: number, v0: number, v1: number, y: (u: number, v: number) => number, deep: number, more: Partial<Piece> = {}): void => { const [x, z] = at((u0 + u1) / 2, (v0 + v1) / 2); all.push({ x, z, look, floor: { p: [[u0, v0], [u1, v0], [u1, v1], [u0, v1]].map(([u, v]) => [...at(u, v), y(u, v)] as [number, number, number]), look, thick: deep } as Floor, ...more }); };
    const box = (look: string, u: number, v: number, y: number, size: [along: number, high: number, across: number], more: Partial<Piece> = {}): void => { const [x, z] = at(u, v); all.push({ x, z, look, part: { kind: 'box', color: COLORS[look], size: alongX ? size : [size[2], size[1], size[0]], at: [x, y, z] }, ...more }); };
    const blocked = (u: number, v: number): boolean => { const [x, z] = at(u, v); return a.walls.some((w) => against(w, x, z, s.y)); };
    const free = (side: 1 | -1, end: boolean): boolean => { let n = 0; for (const q of [-0.35, 0, 0.35]) if (blocked(end ? side * (long / 2 + 0.3) : q * long, end ? q * wide : side * (wide / 2 + 0.3))) n++; return n < 2; };
    const half = wide / 2, lean = !r.high ? 0 : r.high === 'e' || r.high === 'n' ? 1 : -1, crest = lean * half, run = lean ? wide : half, rise = r.rise ?? (lean ? 0.27 : 0.36), sunk = Math.min(0.32, long * 0.022), e0 = free(-1, true) ? OUT * 0.8 : 0, e1 = free(1, true) ? OUT * 0.8 : 0;
    /** The ridge lies lower in its middle, and the slates with it. */
    const top = (u: number, v: number): number => { const d = Math.abs(v - crest), k = Math.max(0, 1 - d / run), q = Math.max(0, 1 - (2 * u / long) ** 2); return s.y + (run - d) * rise - sunk * q * k; };
    const from = -long / 2 - e0, to = long / 2 + e1;
    for (const side of [-1, 1] as const) {
      if (side === lean && !r.flat) continue;
      const out = free(side, false) ? OUT : 0, edge = run + out;
      if (!r.flat) {
        const rows = Math.max(2, Math.round(edge / ROW)), deep = edge / rows;
        for (let i = 0; i < rows; i++) {
          // From the eaves up; every slab is broken off a little differently, and one lies a little loose here and there.
          const n = Math.max(2, Math.round((to - from) / 2.1)), off = i % 2 ? 0.5 : 0; let u0 = from;
          for (let j = 0; j <= n; j++) {
            const u1 = j === n ? to : Math.min(to, from + (j + 1 - off + (luck(i, j, side + s.x0) - 0.5) * 0.36) * (to - from) / n); if (u1 - u0 < 0.12) continue;
            const c = luck(j, i, side * 3 + s.z0), low = edge - i * deep + (i ? 0.05 : 0) + (c - 0.5) * 0.16, high = Math.max(0, edge - (i + 1) * deep - LAP), loose = c > 0.93 ? 0.05 : 0;
            quad('roof', u0 + 0.012, u1 - 0.012, crest + side * high, crest + side * low, (u, v) => top(u, v) + (Math.abs(v - crest) > (low + high) / 2 ? SLATE * 1.75 + loose : SLATE * 0.8), SLATE + 0.02, { near: true }); u0 = u1;
          }
        }
        quad('roof', from, to, crest, crest + side * edge, (u, v) => top(0, v) + SLATE, 0.14, { far: true });
        // What closes it below the slates, where one looks up from the ground.
        quad('under', from + 0.03, to - 0.03, crest, crest + side * (edge - 0.06), (u, v) => top(0, v) - 0.03, 0.05, { near: true, dim: 0.5 });
      } else if (out) {
        const n = Math.max(1, Math.round((to - from) / 1.7)); for (let j = 0; j < n; j++) { const u0 = from + j * (to - from) / n, u1 = u0 + (to - from) / n, c = luck(j, side, s.z0); quad('roof', u0 + 0.012, u1 - 0.012, side * (half - 0.05), side * (half + out + (c - 0.5) * 0.14), (u, v) => s.y - 0.012 - Math.max(0, Math.abs(v) - half + 0.05) * 0.3, SLATE, { near: true }); }
        quad('under', from, to, side * half, side * (half + out - 0.08), () => s.y - 0.16 - OUT * 0.12, 0.05, { near: true, dim: 0.5 });
      }
      // The ends of the rafters.
      if (out) { const n = Math.max(2, Math.round(long / RAFTER)); for (let j = 0; j < n; j++) box('wood', -long / 2 + (j + 0.5) * long / n, side * (half + out / 2 - 0.08), s.y - (r.flat ? 0.32 : out * rise * 0.5 + 0.14), [0.13, 0.17, out + 0.1], { near: true, dim: 0.55 }); }
    }
    if (!r.flat) {
      // The ridge: heavy stones, one after another, down in the middle.
      const n = Math.max(3, Math.round((to - from) / 1.05)), k = (to - from) / n; for (let j = 0; j < n; j++) { const u = from + (j + 0.5) * k, c = luck(j, 7, s.x0); box('roof', u, crest - lean * 0.2 + (c - 0.5) * 0.05, top(u, crest) + SLATE + 0.1 + c * 0.03, [k - 0.03 - c * 0.05, 0.2, 0.42], { near: true }); }
      // The gables, a hand's breadth behind the edge of the wall.
      for (const e of [-1, 1] as const) { const [x, z] = at(e * (long / 2 - 0.16), 0), peak = run * rise + 0.03; all.push({ x, z, look: 'wall', part: { kind: 'plate', points: [[-half, -0.05], [half, -0.05], [alongX ? -crest : crest, peak]], depth: 0.28, color: COLORS.wall, at: [x, s.y, z], turn: [0, alongX ? 90 : 0, 0] } }); }
    }
    // Inside: beams from wall to wall and one along the middle that they carry, close below the slab.
    const below = a.floors.some((q) => { if (q === f || q.look === 'unseen' || q.look === 'roof') return false; const g = span(q), [x, z] = [(s.x0 + s.x1) / 2, (s.z0 + s.z1) / 2]; return x > g.x0 && x < g.x1 && z > g.z0 && z < g.z1 && g.y < s.y - 2.2 && g.y > s.y - 9; });
    if (below) { const n = Math.max(2, Math.round(long / BEAM)); for (let j = 0; j < n; j++) box('wood', -long / 2 + (j + 0.5) * long / n, 0, s.y - thick - 0.13, [0.24, 0.3, wide - 0.1], { near: true, dim: 0.68 }); box('wood', 0, 0, s.y - thick - 0.06, [long - 0.1, 0.14, 0.3], { near: true, dim: 0.5 }); }
  }
  return all;
}
