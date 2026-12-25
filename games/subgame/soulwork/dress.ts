// Puts the painted parts of 03 (art/KIT.md) over the plain blocks of an area. The map stays as 06 wrote it: what one bumps into are still
// its floors and walls, the parts only take their place for the eye. What no part fits stays a block.
// Part axes in the game: y up, the front looks to +z; x is turned over against the file.

import type { Part } from '../../../engine/api/stage3d';
import { MODELS } from './models';
import { DEG, type Area, type Floor, type Wall } from './types';

export interface Kit {
  /** Names in assets.models. A part that is not made yet is left out, and its blocks stay. */
  road?: string; steps?: string; wall?: string; pier?: string;
  /** Looks (Floor.look, Wall.look) that the parts stand for. */
  roads: string[]; walls: string[];
  /** Things that stand there only for the eye, until the map names them itself. */
  also?: { model: string; at: [number, number, number]; yaw?: number }[];
  /** Only inside this piece of the land, x0 z0 x1 z1. Default everywhere. */
  only?: [number, number, number, number];
}
export interface Dressed { parts: { x: number; z: number; part: Part }[]; /** These need no block. */ gone: Set<Floor | Wall>; /** These keep it, so much lower, as the body under the part. */ lower: Map<Floor, number> }

/** Parts are stretched by no more than this, so that the brush strokes keep their size. */
const LEAST = 0.48, MOST = 1.5;
/** How often a part of `size` goes into `long`, or 0 if it would be stretched too far. */
const times = (long: number, size: number): number => { const n = Math.max(1, Math.round(long / size)), k = long / n / size; return k >= LEAST && k <= MOST ? n : 0; };

/** High up nobody sees more than the simple form. */
const plain = (name: string): string => (MODELS[name + '-far'] ? name + '-far' : name);

/** The rectangle of a floor along the axes, or null. */
function box(f: Floor): { x0: number; z0: number; x1: number; z1: number } | null {
  if (f.p.length !== 4) return null; const xs = f.p.map((p) => p[0]), zs = f.p.map((p) => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs);
  return f.p.every(([x, z]) => (x === x0 || x === x1) && (z === z0 || z === z1)) ? { x0, z0, x1, z1 } : null;
}

export function dress(a: Area, kit: Kit): Dressed {
  const out: Dressed = { parts: [], gone: new Set(), lower: new Map() }, o = kit.only, inside = (x: number, z: number): boolean => !o || (x >= o[0] && x <= o[2] && z >= o[1] && z <= o[3]);
  const put = (name: string, x: number, y: number, z: number, turn: number, scale: [number, number, number]): void => { out.parts.push({ x, z, part: { kind: 'glb', name, at: [x, y, z], turn: [0, turn, 0], scale, bright: true } }); };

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

  // Where a wall ends there is a pier, one for all walls that meet there, as high as the highest of them.
  const piers = new Map<string, { x: number; z: number; y0: number; y1: number; turn: number; t: number }>();
  const pier = (x: number, z: number, w: Wall, turn: number): void => {
    const k = `${Math.round(x * 2)},${Math.round(z * 2)}`, p = piers.get(k);
    if (p) { p.y0 = Math.min(p.y0, w.y0); p.y1 = Math.max(p.y1, w.y1); p.t = Math.max(p.t, w.t); } else piers.set(k, { x, z, y0: w.y0, y1: w.y1, turn, t: w.t });
  };
  if (kit.wall && kit.pier) for (const w of a.walls) {
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], long = Math.hypot(dx, dz); if (w.door || !kit.walls.includes(w.look) || !inside((w.a[0] + w.b[0]) / 2, (w.a[1] + w.b[1]) / 2)) continue;
    const n = times(long, 4), m = times(w.y1 - w.y0, 4); if (!n || !m) continue; const turn = Math.atan2(-dz, dx) * DEG, wide = long / n, high = (w.y1 - w.y0) / m;
    for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) {
      const u = (i + 0.5) / n; put(k > 1 ? plain(kit.wall) : kit.wall, w.a[0] + dx * u, w.y0 + k * high, w.a[1] + dz * u, turn + ((i + k) % 2) * 180, [wide / 4, high / 4, Math.max(0.8, w.t / 0.6)]);
    }
    for (let i = 0; i <= n; i += i + 2 > n && i < n ? n - i : 2) pier(w.a[0] + dx * i / n, w.a[1] + dz * i / n, w, turn);
    out.gone.add(w);
  }
  if (kit.pier) for (const p of piers.values()) {
    // A tall one is built up storey by storey, each a little slimmer: the caps go round it like courses of stone.
    const high = p.y1 - p.y0 + 0.4, m = Math.max(1, Math.round(high / 4.4)), wide = Math.max(1, p.t / 0.6);
    for (let k = 0; k < m; k++) { const w = wide * (1 + 0.05 * (m - 1 - k)); put(k > 1 ? plain(kit.pier) : kit.pier, p.x, p.y0 + k * high / m, p.z, p.turn + (k % 2) * 180, [w, high / m / 4.4, w]); }
  }
  for (const p of [...(kit.also ?? []), ...a.props]) if (MODELS[p.model]) put(p.model, p.at[0], p.at[1], p.at[2], p.yaw ?? 0, [1, 1, 1]);
  return out;
}
