// Puts the painted parts of 03 (art/KIT.md) over the plain blocks of an area. The map stays as 06 wrote it: what one bumps into are still
// its floors and walls, the parts only take their place for the eye. What no part fits stays a block.
// Part axes in the game: y up, the front looks to +z; x is turned over against the file.

import type { Part } from '../../../engine/api/stage3d';
import { MODELS } from './models';
import { DEG, type Area, type Floor, type Wall } from './types';

export interface Kit {
  /** Names in assets.models. A part that is not made yet is left out, and its blocks stay. */
  road?: string; steps?: string; pier?: string; pillar?: string; rail?: string; counter?: string; pan?: string; ladder?: string;
  /** Looks of floors that the road stands for. */
  roads: string[];
  /** The walls by their look: storeys of 4 m that take turns, the uppermost with its cap, `high` metres; `front`: it has no back, and its face lies so far before its middle line, its hollows `back` behind that; `deep` else its thickness. `tall`: may be stretched so far upwards. */
  walls: Record<string, { mid: string[]; top: string; high: number; front?: number; back?: number; deep: number; pier?: boolean; tall?: number }>;
  /** What stands for a heap of crates (look `crate`): 2.6 wide, 1.5 high, 1.6 deep. */
  crates?: string;
  /** Rock walls with their middle here are a third lighter in the shade: one walks close along them, dark clothes before dark rock. */
  pale?: [x: number, z: number][];
  /** Names in the map (Area.props) that stand for a part. */
  props?: Record<string, string>;
  /** Only inside this piece of the land, x0 z0 x1 z1. Default everywhere. */
  only?: [number, number, number, number];
}
const made = (name: string | undefined): name is string => !!name && !!MODELS[name];

export interface Dressed { parts: { x: number; z: number; part: Part }[]; /** These need no block. */ gone: Set<Floor | Wall>; /** These keep it, so much lower, as the body under the part. */ lower: Map<Floor, number> }

/** Parts are stretched by no more than this, so that the brush strokes keep their size. */
const LEAST = 0.48, MOST = 1.5;
/** Metres from which the relief of a rock is still seen as more than its picture. */
const SEES = 6;
/** How often a part of `size` goes into `long`, or 0 if it would be stretched too far. */
const times = (long: number, size: number): number => { const n = Math.max(1, Math.round(long / size)), k = long / n / size; return k >= LEAST && k <= MOST ? n : 0; };

/** High up nobody sees more than the simple form. */
const plain = (name: string): string => (MODELS[name + '-far'] ? name + '-far' : name);

/** Whether x, z lies on a floor (an outline without dents). */
function over(f: Floor, x: number, z: number): boolean {
  let side = 0; for (let i = 0; i < f.p.length; i++) { const a = f.p[i], b = f.p[(i + 1) % f.p.length], s = (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]); if (s && side && s > 0 !== side > 0) return false; if (s) side = s; } return true;
}

/** The rectangle of a floor along the axes, or null. */
function box(f: Floor): { x0: number; z0: number; x1: number; z1: number } | null {
  if (f.p.length !== 4) return null; const xs = f.p.map((p) => p[0]), zs = f.p.map((p) => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs);
  return f.p.every(([x, z]) => (x === x0 || x === x1) && (z === z0 || z === z1)) ? { x0, z0, x1, z1 } : null;
}

/** How high a sloping rectangle lies at x, z. */
function level(f: Floor, x: number, z: number): number {
  const b = box(f)!, at = (px: number, pz: number): number => f.p.find((p) => p[0] === px && p[1] === pz)![2], y = at(b.x0, b.z0); return y + (at(b.x1, b.z0) - y) * (x - b.x0) / (b.x1 - b.x0) + (at(b.x0, b.z1) - y) * (z - b.z0) / (b.z1 - b.z0);
}

/** How far x, z is from the middle line of a wall. */
function apart(w: Wall, x: number, z: number): number {
  const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], k = Math.max(0, Math.min(1, ((x - w.a[0]) * dx + (z - w.a[1]) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(w.a[0] + dx * k - x, w.a[1] + dz * k - z);
}

/** Where the light comes from, and how strong the sun and the shade are: the stage lights everything with the same numbers. */
export const LIGHT = { dir: [0.8, -0.55, 0.3] as [number, number, number], sun: 0.8, ambient: 0.46 }, ROCK = 0.36, UNDER = '#a6a39e', DIM = '#4d4b48';
/** Rock and earth are lit as one face, by the way they look: their many small planes would else shine like cut glass. */
export function shadeOf(nx: number, nz: number, more = 1): string {
  const [x, y, z] = LIGHT.dir, k = ROCK * more + LIGHT.sun * Math.max(0, -(nx * x + nz * z) / Math.hypot(x, y, z)), v = Math.round(255 * Math.min(1, k)).toString(16).padStart(2, '0'); return `#${v}${v}${v}`;
}

export function dress(a: Area, kit: Kit): Dressed {
  const out: Dressed = { parts: [], gone: new Set(), lower: new Map() }, o = kit.only, inside = (x: number, z: number): boolean => !o || (x >= o[0] && x <= o[2] && z >= o[1] && z <= o[3]);
  /** Under a roof or an upper floor it is dark. */
  const under = (x: number, y: number, z: number): boolean => a.floors.some((f) => { const h = f.p.reduce((n, c) => n + c[2], 0) / f.p.length; return h > y + 2.5 && h < y + 14 && over(f, x, z); });
  const put = (name: string, x: number, y: number, z: number, turn: number, scale: [number, number, number], shade?: string, lean = 0, below = under(x, y, z)): void => { out.parts.push({ x, z, part: { kind: 'glb', name, at: [x, y, z], turn: [0, turn, lean], scale, ...(shade ? { bright: true, color: shade } : below ? { color: UNDER } : {}) } }); };

  for (const f of a.floors) {
    const b = f.bears === undefined ? box(f) : null; if (!b || !inside((b.x0 + b.x1) / 2, (b.z0 + b.z1) / 2)) continue;
    const at = (x: number, z: number): number => f.p.find((p) => p[0] === x && p[1] === z)![2], y = at(b.x0, b.z0), ex = at(b.x1, b.z0) - y, ez = at(b.x0, b.z1) - y;
    if (kit.road && kit.roads.includes(f.look) && !ex && !ez) {
      const nx = times(b.x1 - b.x0, 4), nz = times(b.z1 - b.z0, 4); if (!nx || !nz) continue; const wx = (b.x1 - b.x0) / nx, wz = (b.z1 - b.z0) / nz;
      // Turned by halves only: a quarter turn would swap the two stretches.
      for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) put(kit.road, b.x0 + (i + 0.5) * wx, y, b.z0 + (k + 0.5) * wz, ((i * 7 + k * 5) % 3) % 2 * 180, [wx / 4, 1, wz / 4]);
      out.lower.set(f, 0.06);
    } else if (kit.steps && f.look === 'steps' && !!ex !== !!ez) {
      const along = ex ? b.x1 - b.x0 : b.z1 - b.z0, across = ex ? b.z1 - b.z0 : b.x1 - b.x0, up = ex || ez, n = times(along, 4), m = times(across, 4); if (!n || !m) continue;
      const rise = Math.abs(up) / n; if (rise / 2 < LEAST || rise / 2 > MOST) continue;
      const turn = ex ? (up > 0 ? -90 : 90) : up > 0 ? 180 : 0, low = Math.min(y, y + up);
      for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) {
        const u = (i + 0.5) * along / n, v = (k + 0.5) * across / m, step = up > 0 ? i : n - 1 - i;
        put(kit.steps, b.x0 + (ex ? u : v), low + step * rise, b.z0 + (ex ? v : u), turn, [across / m / 4, rise / 2, along / n / 4]);
      }
      out.lower.set(f, 0.3);
    }
  }

  // The painted plate is walked on 0.32 m above its origin.
  if (made(kit.pan)) for (const f of a.floors) { const b = f.look === 'pan' ? box(f) : null; if (b) { put(kit.pan, (b.x0 + b.x1) / 2, f.p[0][2] - 0.32, (b.z0 + b.z1) / 2, 0, [(b.x1 - b.x0) / 8, 1, (b.z1 - b.z0) / 8]); out.gone.add(f); } }
  // Ladders go on a little above the edge.
  if (made(kit.ladder)) for (const l of a.links) if (l.kind === 'ladder' && !l.look) {
    const high = l.high[1] - l.low[1] + 0.9, n = Math.max(1, Math.round(high / 1.8)), y = l.yaw / DEG;
    for (let i = 0; i < n; i++) put(kit.ladder, l.low[0] + Math.sin(y) * 0.2, l.low[1] + i * high / n, l.low[2] + Math.cos(y) * 0.2, l.yaw, [1, high / n / 1.8, 1]);
  }
  for (const w of a.walls) {
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], long = Math.hypot(dx, dz), turn = Math.atan2(-dz, dx) * DEG, x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2;
    if (w.look === 'counter' && made(kit.counter)) { put(kit.counter, x, w.y0, z, turn, [long / 4.2, (w.y1 - w.y0) / 1.1, w.t]); out.gone.add(w); }
    if (w.look !== 'rail' || !made(kit.rail)) continue;
    // It stands on the floor, 0.2 above the foot of the wall. Beside stairs the wall is as high as its lower end and its upper end together (from a up to b): there the rail leans.
    const n = Math.max(1, Math.round(long / 4)), foot = w.y0 + 0.2, up = Math.max(0, w.y1 - 1 - foot), rise = up > 0.3 ? up : 0, lean = Math.atan2(rise, long) * DEG, l = Math.hypot(long, rise) / n;
    for (let i = 0; i < n; i++) { const u = (i + 0.5) / n; put(kit.rail, w.a[0] + dx * u, foot + rise * u, w.a[1] + dz * u, turn, [l / 4, 1.02, 1], undefined, lean); }
    out.gone.add(w);
  }

  // Low walls beside stairs stand in the map as pieces, each a step higher than the last. What is seen is one wall that goes along the slope.
  const lows = a.walls.filter((w) => w.look === 'low' && w.y1 - w.y0 > 1.25 && !w.door), next = (w: Wall): Wall | undefined => lows.find((o) => o !== w && o.a[0] === w.b[0] && o.a[1] === w.b[1] && Math.abs(Math.abs(o.y0 - w.y0) - (w.y1 - w.y0 - 1.2)) < 0.05);
  const top0 = kit.walls.low; if (top0 && made(top0.top)) for (const first of lows) {
    if (lows.some((o) => next(o) === first)) continue; const row = [first]; for (let w = next(first); w && !row.includes(w); w = next(w)) row.push(w); if (row.length < 2) continue;
    const last = row[row.length - 1], up = last.y0 > first.y0, h0 = up ? first.y0 + 0.2 : first.y1 - 1, h1 = up ? last.y1 - 1 : last.y0 + 0.2, x = (first.a[0] + last.b[0]) / 2, z = (first.a[1] + last.b[1]) / 2; if (!inside(x, z)) continue;
    // Its foot stands in the steps, and both its ends in the walls it meets.
    const dx = last.b[0] - first.a[0], dz = last.b[1] - first.a[1], long = Math.hypot(dx, dz), l = Math.hypot(long, h1 - h0) + 0.3, n = Math.max(1, Math.round(l / 4)), turn = Math.atan2(-dz, dx) * DEG, lean = Math.atan2(h1 - h0, long) * DEG, k = l / Math.hypot(long, h1 - h0);
    for (let i = 0; i < n; i++) { const u = 0.5 + ((i + 0.5) / n - 0.5) * k; put(top0.top, first.a[0] + dx * u, h0 + (h1 - h0) * u - 0.45, first.a[1] + dz * u, turn, [l / n / 4 + 0.005, 1.36, Math.max(0.8, first.t / top0.deep) + (i % 2) * 0.012], undefined, lean); }
    for (const w of row) out.gone.add(w);
  }

  // Where a wall ends there is a pier, one for all walls that meet there.
  const piers = new Map<string, { x: number; z: number; y0: number; y1: number; turn: number; t: number }>();
  const pier = (x: number, z: number, w: Wall, turn: number): void => {
    const k = `${Math.round(x * 2)},${Math.round(z * 2)}`, p = piers.get(k);
    if (p) { p.y0 = Math.min(p.y0, w.y0); p.y1 = Math.max(p.y1, w.y1); p.t = Math.max(p.t, w.t); } else piers.set(k, { x, z, y0: w.y0, y1: w.y1, turn, t: w.t });
  };
  /** Whether a roof or a floor lies on it: then its upper edge has to be straight. */
  const roofed = (w: Wall): boolean => {
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz) || 1;
    return [-1, 0, 1].some((q) => { const x = (w.a[0] + w.b[0]) / 2 - dz / l * (w.t / 2 + 0.5) * q, z = (w.a[1] + w.b[1]) / 2 + dx / l * (w.t / 2 + 0.5) * q; return a.floors.some((f) => over(f, x, z) && f.p.every((c) => c[2] > w.y1 - 0.8 && c[2] < w.y1 + 1.6)); });
  };
  /** Low walls have no piers: where one meets another round a corner, both go on a little, so that no gap is left between them. */
  const round = (w: Wall): [number, number] => {
    const along = Math.atan2(w.b[1] - w.a[1], w.b[0] - w.a[0]), meets = (p: [number, number]): number => (a.walls.some((o) => o !== w && o.look === 'low' && Math.abs(o.y0 - w.y0) < 1 && [o.a, o.b].some((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < 0.3) && Math.abs(Math.sin(Math.atan2(o.b[1] - o.a[1], o.b[0] - o.a[0]) - along)) > 0.2) ? 0.2 : 0);
    return [meets(w.a), meets(w.b)];
  };
  /** Whether a wall is seen from this side: there is ground at its foot (above 0), nothing at all (0), or it holds up the ground there (below 0). */
  const beside = (w: Wall, side: number): number => {
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz), off = (w.t / 2 + 0.8) * side; let sum = 0;
    for (const u of [0.25, 0.5, 0.75]) {
      const x = w.a[0] + dx * u - dz / l * off, z = w.a[1] + dz * u + dx / l * off; let y = -Infinity; for (const f of a.floors) if (over(f, x, z)) { const q = f.p.reduce((n, c) => n + c[2], 0) / f.p.length; if (q < w.y1 + 0.8) y = Math.max(y, q); }
      if (y > w.y0 - 3) sum += w.y1 - y < (w.y1 - w.y0) * 0.4 ? -1 : 1;
    }
    return sum;
  };
  /** Whether somebody can stand so near before this piece of rock, `nx`, `nz` its face (0, 0: from any side), that he sees more than its simple form. */
  const seen = a.floors.filter((f) => f.look !== 'unseen').map((f) => ({ p: f.p, x0: Math.min(...f.p.map((c) => c[0])), x1: Math.max(...f.p.map((c) => c[0])), z0: Math.min(...f.p.map((c) => c[1])), z1: Math.max(...f.p.map((c) => c[1])), y0: Math.min(...f.p.map((c) => c[2])), y1: Math.max(...f.p.map((c) => c[2])) }));
  const close = (x: number, y: number, z: number, nx: number, nz: number): boolean => seen.some((f) => f.y1 > y - 7 && f.y0 < y + 7 && Math.hypot(Math.max(f.x0 - x, 0, x - f.x1), Math.max(f.z0 - z, 0, z - f.z1)) < SEES && (!(nx || nz) || f.p.some((c) => (c[0] - x) * nx + (c[1] - z) * nz > 1.6)));
  for (const w of a.walls) {
    if (out.gone.has(w)) continue;
    const s = kit.walls[w.look], [e0, e1] = w.look === 'low' ? round(w) : [0, 0], l0 = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, ux = (w.b[0] - w.a[0]) / l0, uz = (w.b[1] - w.a[1]) / l0, ax = w.a[0] - ux * e0, az = w.a[1] - uz * e0, long = l0 + e0 + e1, dx = ux * long, dz = uz * long, all = w.y1 - w.y0; if (!s || w.door || !made(s.top) || !s.mid.every(made) || !inside((w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2)) continue;
    const n = times(long, 4); if (!n) continue; const turn = Math.atan2(-dz, dx) * DEG, wide = long / n;
    const pale = kit.pale?.some((p) => Math.hypot(p[0] - (w.a[0] + w.b[0]) / 2, p[1] - (w.a[1] + w.b[1]) / 2) < 2) ? 1.35 : 1;
    // What has only a front looks to where there is ground at its foot; its back, seen from afar at most, is the simple form. Holding up the ground there, it needs none.
    let ways = [0], cap = s.mid.length === 0 || !roofed(w), open = false, holds = false; const nx = -dz / long, nz = dx / long;
    if (s.front) { const p = beside(w, 1), q = beside(w, -1), first = p >= q ? 0 : 180; open = Math.abs(p - q) < 1 || Math.max(p, q) <= 0; holds = Math.min(p, q) < 0; ways = holds && !open ? [first] : [first, 180 - first]; if (holds) cap = false; }
    const stairs = s.front && w.look === 'cliff' ? a.floors.find((f) => f.look === 'steps' && !!box(f) && over(f, w.a[0] + dx / 2, w.a[1] + dz / 2) && Math.abs(Math.min(...f.p.map((c) => c[2])) - w.y1) < 0.6) : undefined;
    if (stairs) { const b = box(stairs)!, first = ((b.x0 + b.x1) / 2 - w.a[0] - dx / 2) * nx + ((b.z0 + b.z1) / 2 - w.a[1] - dz / 2) * nz < 0 ? 0 : 180; ways = [first, 180 - first]; holds = true; open = cap = false; }
    // Before a slab of ground the relief is pressed flat and laid wholly in front of it, else the slab would look out of the hollows.
    const press = holds && !open, fold = press ? (s.back ? 0.17 : 0.3) : s.back ? 0.5 : 1, fore = press ? w.t / 2 + 0.03 + (s.back ?? 0) * fold : w.t / 2 - (s.front ?? 0) * fold;
    // The back lies close behind the middle line, where the slab below it ends: farther out one would look up between the two.
    const behind = (f: number): boolean => !!s.front && !open && f !== ways[0];
    // From below: whole storeys with a straight upper edge, and the cap, which keeps its height, only where the sky is above it.
    const rest = all - s.high, alone = !s.mid.length || rest < 4 * LEAST; let m = 0, k = 1, ck = 1;
    if (cap && alone) ck = all / s.high; else { const h = cap ? rest : all; m = Math.max(1, Math.round(h / 4)); k = h / m / 4; }
    if (k < 0.3 || k > MOST || ck < LEAST || ck > (s.tall ?? MOST)) continue;
    for (let i = 0; i < n; i++) for (const f of ways) {
      const u = (i + 0.5) / n, px = ax + dx * u, pz = az + dz * u, off = s.front ? (behind(f) ? 0.1 : fore) * (f ? -1 : 1) : 0, fx = nx * (f ? -1 : 1), fz = nz * (f ? -1 : 1);
      // Far down, or where nobody comes near, nobody sees more than the simple form.
      const simple = (q: number): boolean => behind(f) || m - q > 3 || (!!s.front && !close(px, w.y0 + (q + 0.5) * 4 * k, pz, fx, fz));
      for (let q = 0; q < m + (cap ? 1 : 0);) {
        // One simple piece of rock stands for three.
        const deep = s.front && q + 3 <= m && simple(q) && simple(q + 1) && simple(q + 2) ? 3 : 1, name = q === m ? s.top : s.mid[(i + q) % s.mid.length];
        // Pieces side by side reach a finger into each other, one a little thicker, or the sky would shine through as a thin line.
        put(simple(q) ? plain(q === m ? name : s.mid[0] ?? name) : name, px + nx * off, w.y0 + q * 4 * k, pz + nz * off, turn + (s.front ? f : ((i + q) % 2) * 180), [wide / 4 + (s.front || n < 2 ? 0 : 0.005), q === m ? ck : k * deep, s.front ? (behind(f) ? 0.17 : fold) : Math.max(0.8, w.t / s.deep) + ((i + q) % 2) * 0.012], s.front ? shadeOf(fx, fz, pale) : undefined); q += deep;
      }
    }
    // The low wall is open at its ends: where it meets nothing, a thin piece across shuts it.
    if (w.look === 'low') for (const i of [0, 1]) {
      const [px, pz] = i ? w.b : w.a, side = i ? 1 : -1;
      if (a.walls.some((q) => q !== w && !q.door && q.look !== 'rail' && q.look !== 'unseen' && q.y0 < w.y0 + 0.3 && q.y1 > w.y1 - 0.3 && apart(q, px, pz) < q.t / 2 + 0.15)) continue;
      const thick = Math.max(0.8, w.t / s.deep); put(s.top, px - ux * side * 0.012, w.y0, pz - uz * side * 0.012, turn + 90, [thick * 0.5 * 1.03 / 4, ck, 0.03]);
    }
    // The rock under stairs goes up with them, in steps that the slab hides, or one would look in from the side.
    if (stairs) for (let c = Math.round(long / 2), i = 0; i < c; i++) {
      const u = (i + 0.5) / c, x = ax + dx * u, z = az + dz * u, more = level(stairs, x, z) - 0.6 - w.y1; if (more < 0.25) continue; const o = Math.max(1, Math.round(more / 4));
      for (let q = 0; q < o; q++) for (const f of ways) { const off = fore * (f ? -1 : 1); put(behind(f) ? plain(s.mid[0]) : s.mid[(i + q) % s.mid.length], x + nx * off, w.y1 + q * more / o, z + nz * off, turn + f, [long / c / 4, more / o / 4, behind(f) ? 0.17 : fold], shadeOf(nx * (f ? -1 : 1), nz * (f ? -1 : 1), pale)); }
    }
    // Two faces back to back are open at their ends: a pier closes them there.
    const ends = open || !!s.back; if (s.pier || ends) for (const i of [0, 1]) pier(ax + dx * i, az + dz * i, ends ? { ...w, y1: w.y1 - (cap ? 0.9 : 0.1), t: w.t * 0.7 } : w, turn);
    out.gone.add(w);
  }
  if (made(kit.pillar)) for (const w of a.walls) {
    const long = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); if (w.look !== 'pillar' || Math.abs(long - w.t) > 0.3) continue; const m = Math.max(1, Math.round((w.y1 - w.y0) / 4)), k = (w.y1 - w.y0) / m;
    for (let q = 0; q < m; q++) put(kit.pillar, (w.a[0] + w.b[0]) / 2, w.y0 + q * k, (w.a[1] + w.b[1]) / 2, 0, [w.t / 0.9, k / 4, w.t / 0.9]); out.gone.add(w);
  }
  // A little higher and thicker than its walls, so that no two faces lie in one plane.
  if (made(kit.pier)) for (const p of piers.values()) {
    const high = p.y1 - p.y0 + 0.05, m = Math.max(1, Math.round(high / 4)), wide = Math.max(1, p.t / 0.6);
    // Close under a roof the sun does not reach it: one bright side would look like a slit in the wall.
    const dim = a.floors.some((f) => { const h = f.p.reduce((q, c) => q + c[2], 0) / f.p.length; return h > p.y0 + 2.5 && h < p.y0 + 5 && over(f, p.x, p.z); }) ? DIM : undefined;
    // In the shade or not, but the whole of it: a pier that is dark below and bright above looks patched.
    const shaded = under(p.x, p.y0, p.z) && (m < 2 || under(p.x, p.y1 - 4, p.z));
    for (let k = 0; k < m;) {
      const simple = (q: number): boolean => m - q > 3 || !close(p.x, p.y0 + (q + 0.5) * high / m, p.z, 0, 0), deep = k + 3 <= m && simple(k) && simple(k + 1) && simple(k + 2) ? 3 : 1; put(simple(k) ? plain(kit.pier) : kit.pier, p.x, p.y0 + k * high / m, p.z, p.turn + (k % 2) * 180, [wide, high / m / 4 * deep, wide], dim, 0, shaded); k += deep;
    }
  }
  // Heaps of crates: as many as fit side by side, behind and on each other.
  if (made(kit.crates)) for (const w of a.walls) {
    if (w.look !== 'crate' || w.door) continue; const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], long = Math.hypot(dx, dz), n = times(long, 2.6), m = times(w.y1 - w.y0, 1.5), r = times(w.t, 1.6); if (!n || !m || !r) continue;
    const turn = Math.atan2(-dz, dx) * DEG, nx = -dz / long, nz = dx / long;
    for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) for (let q = 0; q < r; q++) {
      const u = (i + 0.5) / n, v = ((q + 0.5) / r - 0.5) * w.t; put(kit.crates, w.a[0] + dx * u + nx * v, w.y0 + k * (w.y1 - w.y0) / m, w.a[1] + dz * u + nz * v, turn + ((i + k + q) % 2) * 180, [long / n / 2.6, (w.y1 - w.y0) / m / 1.5, w.t / r / 1.64]);
    }
    out.gone.add(w);
  }
  for (const q of a.props) { const p = { ...q, model: kit.props?.[q.model] ?? q.model }; if (MODELS[p.model]) put(p.model, p.at[0], p.at[1], p.at[2], p.yaw ?? 0, [1, 1, 1]); }
  return out;
}
