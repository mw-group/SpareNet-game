// The land as something to stand on, bump into and look past. Made from the areas that are loaded; knows no pictures.
// Everything solid is a convex block, kept as planes: slabs (floors) with their thickness, and upright walls.
import type { Area, Floor, Ground, Spot, Wall } from '../types';

/** What one walks up without climbing. */
export const STEP_UP = 0.5;
const CELL = 8, SPAN = 4096;

/** Outward normals n and distances d: a point is inside where n·p <= d for all of them. */
interface Block { planes: [number, number, number, number][]; x0: number; x1: number; z0: number; z1: number; y0: number; y1: number; seen: number }
interface Slab extends Block { of: Floor; /** Height of the top: a·x + b·z + c. */ a: number; b: number; c: number; thick: number; /** Lies there only once its door is open. */ gone: boolean }
interface Upright extends Block { /** Middle, direction along, half length, half thickness. */ mx: number; mz: number; ux: number; uz: number; half: number; deep: number; door: string; room: string; gone: boolean; /** So narrow that one looks past it: the eye does not come nearer for it. */ slim: boolean }
interface Cell { slabs: Slab[]; walls: Upright[]; seen: number }

const bounds = (p: readonly (readonly number[])[]) => ({
  x0: Math.min(...p.map((q) => q[0])), x1: Math.max(...p.map((q) => q[0])), z0: Math.min(...p.map((q) => q[1])), z1: Math.max(...p.map((q) => q[1])),
});

function slab(f: Floor): Slab {
  // The plane by Newell's sum over all corners, so that no choice of three corners matters.
  let nx = 0, ny = 0, nz = 0, mx = 0, mz = 0, my = 0;
  const n = f.p.length, thick = f.thick ?? 0.4;
  for (let i = 0; i < n; i++) {
    const [x, z, y] = f.p[i], [X, Z, Y] = f.p[(i + 1) % n];
    nx += (y - Y) * (z + Z); ny += (z - Z) * (x + X); nz += (x - X) * (y + Y);
    mx += x / n; mz += z / n; my += y / n;
  }
  const a = -nx / ny, b = -nz / ny, c = my - a * mx - b * mz, long = Math.hypot(a, 1, b);
  const planes: Block['planes'] = [[-a / long, 1 / long, -b / long, c / long], [a / long, -1 / long, b / long, (thick - c) / long]];
  for (let i = 0; i < n; i++) {
    const [x, z] = f.p[i], [X, Z] = f.p[(i + 1) % n], l = Math.hypot(X - x, Z - z);
    let ex = (Z - z) / l, ez = -(X - x) / l;
    if (ex * (mx - x) + ez * (mz - z) > 0) { ex = -ex; ez = -ez; }
    planes.push([ex, 0, ez, ex * x + ez * z]);
  }
  const ys = f.p.map((q) => q[2]);
  return { of: f, a, b, c, thick, planes, ...bounds(f.p), y0: Math.min(...ys) - thick, y1: Math.max(...ys), seen: 0, gone: false };
}

/** Chairs, posts, struts, cupboards, single door leaves, what hangs on a rope. A railing is open. */
export const slim = (w: Pick<Wall, 'a' | 'b' | 't' | 'door' | 'look'>): boolean => !w.door && w.look !== 'unseen' && (w.look === 'rail' || (w.t <= 1.7 && Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) <= 1.7 && SLIM.has(w.look)) || (w.t <= 0.7 && Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) <= 0.7 && (w.look === 'beam' || w.look === 'brace')));
const SLIM = new Set(['chair', 'chairs', 'wardrobe', 'clock', 'mirror', 'leaf', 'pillar', 'rope', 'lead', 'needle', 'wood', 'crate']);

function upright(w: Omit<Wall, 'look'>, room = '', thin = false): Upright {
  const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], long = Math.hypot(dx, dz), ux = dx / long, uz = dz / long;
  const mx = (w.a[0] + w.b[0]) / 2, mz = (w.a[1] + w.b[1]) / 2, half = long / 2, deep = w.t / 2;
  const along = ux * mx + uz * mz, across = -uz * mx + ux * mz;
  const px = Math.abs(ux) * half + Math.abs(uz) * deep, pz = Math.abs(uz) * half + Math.abs(ux) * deep;
  return {
    mx, mz, ux, uz, half, deep, door: w.door ?? '', room, gone: room !== '', slim: thin,
    planes: [[ux, 0, uz, along + half], [-ux, 0, -uz, half - along], [-uz, 0, ux, across + deep], [uz, 0, -ux, deep - across], [0, 1, 0, w.y1], [0, -1, 0, -w.y0]],
    x0: mx - px, x1: mx + px, z0: mz - pz, z1: mz + pz, y0: w.y0, y1: w.y1, seen: 0,
  };
}

export class Land implements Ground {
  private cells = new Map<number, Cell>();
  private uprights: Upright[] = [];
  private round = 0;
  /** The cell that was asked for last: feet and the ink under them ask for the same one again and again. */
  private lastKey = NaN; private last: Cell | undefined;
  /** What closed the last line that was only asked whether it is free: most likely it does so again. */
  private shut: Slab | Upright | null = null;
  private opened: Set<string>;

  /** `opened`: the doors that stand open already. The set is kept and written to by open(). */
  constructor(areas: readonly Area[], opened: Iterable<string> = []) {
    this.opened = new Set(opened);
    this.load(areas);
  }

  /** Put other areas in place of those that were there. Open doors stay open, mists are gone. */
  load(areas: readonly Area[]): void {
    this.cells.clear(); this.uprights = []; this.lastKey = NaN; this.last = undefined; this.shut = null;
    const put = (b: Block, to: (c: Cell) => void): void => {
      for (let i = Math.floor(b.x0 / CELL); i <= Math.floor(b.x1 / CELL); i++) for (let j = Math.floor(b.z0 / CELL); j <= Math.floor(b.z1 / CELL); j++) {
        const key = (i + SPAN) * SPAN * 2 + j + SPAN;
        let cell = this.cells.get(key);
        if (!cell) this.cells.set(key, cell = { slabs: [], walls: [], seen: 0 });
        to(cell);
      }
    };
    const stand = (u: Upright): void => { this.uprights.push(u); put(u, (c) => c.walls.push(u)); };
    for (const area of areas) {
      for (const f of area.floors) { const s = slab(f); s.gone = f.door !== undefined && !this.opened.has(f.door); put(s, (c) => c.slabs.push(s)); }
      for (const w of area.walls) { const u = upright(w, '', slim(w)); u.gone = u.door !== '' && this.opened.has(u.door); stand(u); }
      for (const s of area.seams ?? []) if (!areas.some((o) => o.id === s.to)) stand(upright({ ...s, t: 0.4 }));
      for (const r of area.rooms) for (const m of r.mist) stand(upright({ ...m, t: 0.4 }, r.id));
    }
  }

  open(door: string): void {
    this.opened.add(door);
    for (const u of this.uprights) if (u.door === door) u.gone = true;
    for (const c of this.cells.values()) for (const s of c.slabs) if (s.of.door === door) s.gone = false;
  }

  mist(room: string, closed: boolean): void {
    for (const u of this.uprights) if (u.room === room) u.gone = !closed;
  }

  /** Takes a floor out of the ground: a bridge that broke. It is there again after load(). */
  fall(floor: Floor): void {
    this.shut = null;
    for (const c of this.cells.values()) if (c.slabs.some((s) => s.of === floor)) c.slabs = c.slabs.filter((s) => s.of !== floor);
  }

  /** The slab one stands on with the feet at y: what floorAt measures, with its look and what it bears. */
  under(x: number, z: number, y: number): { floor: Floor; y: number } | null { const s = this.top(x, z, y); return s && { floor: s.of, y: s.a * x + s.b * z + s.c }; }

  floorAt(x: number, z: number, y: number): number | null { const s = this.top(x, z, y); return s && s.a * x + s.b * z + s.c; }

  /** Asked a hundred times a frame for everybody in sight. The height is compared first: that is cheaper than the outline. */
  private top(x: number, z: number, y: number): Slab | null {
    const cell = this.at(x, z); if (!cell) return null;
    const { slabs } = cell, most = y + STEP_UP; let best: Slab | null = null, high = -Infinity;
    for (let i = 0; i < slabs.length; i++) { const s = slabs[i], h = s.a * x + s.b * z + s.c; if (h <= most && h > high && !s.gone && over(s, x, z)) { high = h; best = s; } }
    return best;
  }

  blocked(x: number, z: number, y: number, r: number, tall = 1.8): boolean {
    // Walls: the round body against the upright block. A rim no higher than a finger does not count.
    for (let i = Math.floor((x - r) / CELL); i <= Math.floor((x + r) / CELL); i++) for (let j = Math.floor((z - r) / CELL); j <= Math.floor((z + r) / CELL); j++) {
      const cell = this.cells.get((i + SPAN) * SPAN * 2 + j + SPAN);
      if (cell) for (let n = 0; n < cell.walls.length; n++) {
        const w = cell.walls[n]; if (w.gone || w.y1 <= y + 0.1 || w.y0 >= y + tall) continue;
        const dx = x - w.mx, dz = z - w.mz;
        const u = Math.max(0, Math.abs(dx * w.ux + dz * w.uz) - w.half), v = Math.max(0, Math.abs(dz * w.ux - dx * w.uz) - w.deep);
        if (u * u + v * v < r * r) return true;
      }
    }
    // Slabs: ledges too high to step on, and ceilings too low, at the middle and on the rim.
    if (this.ledge(x, z, y, tall)) return true;
    for (let k = 0; k < 8; k++) if (this.ledge(x + RIM[k][0] * r, z + RIM[k][1] * r, y, tall)) return true;
    return false;
  }

  move(x: number, z: number, y: number, dx: number, dz: number, r: number, drop = Infinity): { x: number; z: number } {
    const long = Math.hypot(dx, dz), parts = Math.ceil(long / (r * 0.8));
    for (let i = 0; i < parts; i++) {
      const next = this.slide(x, z, y, dx / parts, dz / parts, r, drop);
      if (next.x === x && next.z === z) break;
      ({ x, z } = next);
      y = this.floorAt(x, z, y) ?? y;
    }
    return { x, z };
  }

  /** One short step. When the straight way is closed, the smallest turn to either side that is free. */
  private slide(x: number, z: number, y: number, dx: number, dz: number, r: number, drop: number): { x: number; z: number } {
    const free = (nx: number, nz: number): boolean => {
      const g = this.floorAt(nx, nz, y);
      if (drop !== Infinity && (g === null || g < y - drop)) return false;
      return !this.blocked(nx, nz, g !== null && g > y - STEP_UP ? g : y, r);
    };
    if (free(x + dx, z + dz)) return { x: x + dx, z: z + dz };
    if (this.blocked(x, z, y, r)) return this.freed(x, z, y, r);
    const go = (turn: number): { x: number; z: number } => {
      const c = Math.cos(turn), s = Math.sin(turn);
      return { x: x + (dx * c - dz * s) * c, z: z + (dx * s + dz * c) * c };
    };
    for (let deg = 12; deg < 90; deg += 12) for (const side of [1, -1]) {
      let to = side * deg / 57.29578, from = side * (deg - 12) / 57.29578;
      const far = go(to);
      if (!free(far.x, far.z)) continue;
      for (let i = 0; i < 4; i++) { const mid = (to + from) / 2, p = go(mid); if (free(p.x, p.z)) to = mid; else from = mid; }
      return go(to);
    }
    return { x, z };
  }

  /** Out of whatever closed over the body (a door, a mist, the rim one fell from): a little towards the nearest free place, best one with ground. */
  private freed(x: number, z: number, y: number, r: number): { x: number; z: number } {
    for (const firm of [true, false]) for (let far = 0.05; far < 1.5; far += 0.05) for (const [u, v] of RIM) {
      const g = this.floorAt(x + u * far, z + v * far, y), stands = g !== null && g > y - STEP_UP;
      if (firm && !stands) continue;
      if (!this.blocked(x + u * far, z + v * far, stands ? g : y, r)) return { x: x + u * Math.min(far, 0.1), z: z + v * Math.min(far, 0.1) };
    }
    return { x, z };
  }

  ray(a: Spot, b: Spot, r = 0, past = false, any = false): number {
    const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, parts = Math.max(1, Math.ceil(Math.hypot(dx, dz) / (CELL / 2)));
    const y0 = Math.min(a.y, b.y) - r, y1 = Math.max(a.y, b.y) + r;
    const x0 = r ? -Infinity : Math.min(a.x, b.x), x1 = r ? Infinity : Math.max(a.x, b.x), z0 = r ? -Infinity : Math.min(a.z, b.z), z1 = r ? Infinity : Math.max(a.z, b.z);
    let best = 1;
    this.round++;
    const test = (s: Slab | Upright): void => {
      if (s.seen === this.round) return;
      s.seen = this.round;
      if (s.y0 > y1 || s.y1 < y0 || s.x0 > x1 || s.x1 < x0 || s.z0 > z1 || s.z1 < z0) return;
      let t0 = 0, t1 = best, inside = true;
      const { planes } = s;
      for (let i = 0; i < planes.length; i++) {
        const q = planes[i], nx = q[0], ny = q[1], nz = q[2], d = q[3];
        const from = nx * a.x + ny * a.y + nz * a.z - d - r, along = nx * dx + ny * dy + nz * dz;
        if (from > 0) inside = false;
        if (Math.abs(along) < 1e-9) { if (from > 0) return; continue; }
        const t = -from / along;
        if (along < 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t);
        if (t0 > t1) return;
      }
      // What one already stands in or leans on does not hide the rest.
      if (!inside && t0 < best) { best = t0; if (any) this.shut = s; }
    };
    if (any && this.shut) { const s = this.shut; if (s.gone || (past && 'slim' in s && s.slim)) this.shut = null; else { test(s); if (best < 1) return best; } }
    let li = NaN, lj = NaN;
    for (let k = 0; k <= parts; k++) {
      const x = a.x + dx * k / parts, z = a.z + dz * k / parts, i = Math.floor(x / CELL), j = Math.floor(z / CELL);
      if (i === li && j === lj) continue;
      li = i; lj = j;
      // The neighbours too: the line may cut a corner between two looks, and r reaches over.
      for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) {
        const cell = this.cells.get((i + u + SPAN) * SPAN * 2 + j + v + SPAN);
        // Half a cell on, most neighbours are the same ones again.
        if (!cell || cell.seen === this.round) continue;
        cell.seen = this.round; const { slabs, walls } = cell;
        for (let n = 0; n < slabs.length; n++) if (!slabs[n].gone) test(slabs[n]);
        for (let n = 0; n < walls.length; n++) { const w = walls[n]; if (!w.gone && !(past && w.slim)) test(w); }
        if (any && best < 1) return best;
      }
    }
    return best;
  }

  private at(x: number, z: number): Cell | undefined {
    const key = (Math.floor(x / CELL) + SPAN) * SPAN * 2 + Math.floor(z / CELL) + SPAN;
    if (key !== this.lastKey) { this.lastKey = key; this.last = this.cells.get(key); }
    return this.last;
  }

  private ledge(x: number, z: number, y: number, tall: number): boolean {
    const cell = this.at(x, z);
    if (cell) for (let i = 0; i < cell.slabs.length; i++) {
      const s = cell.slabs[i]; if (s.gone || s.y1 <= y + STEP_UP || s.y0 >= y + tall || !over(s, x, z)) continue;
      const h = s.a * x + s.b * z + s.c;
      if (h > y + STEP_UP && h - s.thick < y + tall) return true;
    }
    return false;
  }
}

const RIM = Array.from({ length: 8 }, (_, k) => [Math.cos(k * Math.PI / 4), Math.sin(k * Math.PI / 4)]);
function over(s: Slab, x: number, z: number): boolean {
  if (x < s.x0 || x > s.x1 || z < s.z0 || z > s.z1) return false;
  for (let i = 2; i < s.planes.length; i++) { const p = s.planes[i]; if (p[0] * x + p[2] * z > p[3] + 1e-6) return false; }
  return true;
}
