// The houses of Morning Scale Street (docs/STREET.md): hangs the parts of sw-street-1 on the blocks and walls that the map calls `house`.
// The map says everything it needs: where a threshold is, which house has gone up (steps hang under its door: look `hangstep`), where one buys
// (look `window`) and behind which window somebody speaks (Area.windows). Everything else is chosen here, always the same way for the same house.
// The plaster itself is a picture on the block (models.ts); the parts have no back and stand on its face.

import type { Area, Floor, Wall } from './types';

/** Names in assets.models. */
export interface Houses { post: string; tie: string; lit: string; head: string; dark: string; door: string; fresh: string; steps: string; taut: string; slack: string; eave: string; window: string; under: string }
export const HOUSES: Houses = { post: 'p-post', tie: 'p-tie', lit: 'p-window-lit', head: 'p-window-head', dark: 'p-window-dark', door: 'p-housedoor', fresh: 'p-housedoor-new', steps: 'p-airsteps', taut: 'p-rope-taut', slack: 'p-rope-slack', eave: 'p-eave', window: 'p-shopwindow', under: 'p-under' };
export type Put = (name: string, x: number, y: number, z: number, turn: number, scale: [number, number, number]) => void;

/** Width and height between the beams, how much that may differ, half of what a door with its scales needs, and how deep the posts stand in the wall. */
const WIDE = 3, HIGH = 3, LEAST = 0.55, MOST = 1.35, DOOR = 1.5, DEEP = 0.06;
/** How far one sees a front in the mist, and up to which thickness a wall is only a wall. */
const SEEN = 46, THIN = 1.5;
/** So near somebody has to be able to stand for the beams between the storeys to be worth their place: beyond that the corners of the house and its windows say it all. */
const CLOSE = 13;

const mean = (f: Floor): number => f.p.reduce((n, c) => n + c[2], 0) / f.p.length;
function over(f: Floor, x: number, z: number): boolean {
  let side = 0; for (let i = 0; i < f.p.length; i++) { const a = f.p[i], b = f.p[(i + 1) % f.p.length], s = (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]); if (s && side && s > 0 !== side > 0) return false; if (s) side = s; } return true;
}
/** How high a floor lies at x, z: the plane through three of its corners. */
function level(f: Floor, x: number, z: number): number {
  const [a, b] = f.p, c = f.p[f.p.length - 1], ux = b[0] - a[0], uz = b[1] - a[1], vx = c[0] - a[0], vz = c[1] - a[1], d = ux * vz - uz * vx; if (!d) return mean(f);
  const p = ((x - a[0]) * vz - (z - a[1]) * vx) / d, q = (ux * (z - a[1]) - uz * (x - a[0])) / d; return a[2] + p * (b[2] - a[2]) + q * (c[2] - a[2]);
}
/** The outline of a wall, which runs along x or along z here. */
interface Block { w: Wall; x0: number; x1: number; z0: number; z1: number }
const outline = (w: Wall): Block | null => {
  const flat = w.a[1] === w.b[1], up = w.a[0] === w.b[0]; if (!flat && !up) return null; const h = w.t / 2;
  return flat ? { w, x0: Math.min(w.a[0], w.b[0]), x1: Math.max(w.a[0], w.b[0]), z0: w.a[1] - h, z1: w.a[1] + h } : { w, x0: w.a[0] - h, x1: w.a[0] + h, z0: Math.min(w.a[1], w.b[1]), z1: Math.max(w.a[1], w.b[1]) };
};
/** A number from 0 to 1 that belongs to this place. */
const luck = (x: number, y: number, z: number): number => { const s = Math.sin(x * 12.9898 + y * 37.719 + z * 78.233) * 43758.5453; return s - Math.floor(s); };

/** Cuts a length into pieces of about `size`. One of them has its middle at `at`, if that is given. */
function cut(long: number, size: number, at?: number): [from: number, to: number][] {
  const even = (from: number, to: number): [number, number][] => { const n = Math.max(1, Math.round((to - from) / size)), k = (to - from) / n; return to - from < 0.02 ? [] : Array.from({ length: n }, (_, i) => [from + i * k, from + (i + 1) * k]); };
  if (at === undefined) return even(0, long); let best: [number, number][] = [], worst = Infinity;
  for (let half = Math.min(DOOR, long / 2); half <= size * 0.68; half += 0.05) {
    const a = Math.max(0, at - half), b = Math.min(long, at + half), all = [...even(0, a), [a, b] as [number, number], ...even(b, long)], bad = Math.max(...all.map(([p, q]) => Math.abs(Math.log((q - p) / size)))); if (bad < worst - 1e-6) { worst = bad; best = all; }
  }
  return best;
}

/** `gone`: blocks a part stands for wholly. `more`: the flat tops of the houses, floors that are only drawn (look `roof`). */
export function* houses(a: Area, k: Houses, put: Put): Generator<void, { gone: Set<Wall>; more: Floor[] }> {
  const gone = new Set<Wall>(), more: Floor[] = [], posts = new Set<string>();
  const all = a.walls.filter((w) => !w.door && w.look !== 'unseen').map(outline).filter((b): b is Block => !!b), solid = all.filter((b) => ['house', 'shaft', 'cliff'].includes(b.w.look));
  const homes = all.filter((b) => b.w.look === 'house'), hangs = all.filter((b) => b.w.look === 'hangstep'), sills = all.filter((b) => b.w.look === 'window');
  const ground = a.floors.filter((f) => !['unseen', 'roof', 'house'].includes(f.look)), covers = a.floors.filter((f) => f.look !== 'unseen');
  /** What one walks on there, not above `top`. */
  const floorAt = (x: number, z: number, top: number): number => ground.reduce((n, f) => { if (!over(f, x, z)) return n; const y = level(f, x, z); return y <= top && y > n ? y : n; }, -Infinity);
  const filled = (x: number, y: number, z: number, but: Block): boolean => solid.some((b) => b !== but && x > b.x0 - 0.01 && x < b.x1 + 0.01 && z > b.z0 - 0.01 && z < b.z1 + 0.01 && y > b.w.y0 && y < b.w.y1);
  /** Whether something solid stands between two places. Only the large blocks count. */
  const hidden = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, but: Block): boolean => { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0, z1 - z0) / 0.9); for (let i = 1; i < n; i++) { const u = i / n; if (filled(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u, but)) return true; } return false; };
  // Where eyes can be: every three metres of ground.
  const eyes: [number, number, number][] = []; for (const f of ground) { const xs = f.p.map((c) => c[0]), zs = f.p.map((c) => c[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs), n = Math.max(1, Math.round((x1 - x0) / 3)), m = Math.max(1, Math.round((z1 - z0) / 3)); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const x = x0 + (i + 0.5) * (x1 - x0) / n, z = z0 + (j + 0.5) * (z1 - z0) / m; if (over(f, x, z)) eyes.push([x, level(f, x, z) + 2.2, z]); } }
  const seen = (x: number, y: number, z: number, nx: number, nz: number, but: Block, far = SEEN): boolean => eyes.some(([u, v, w]) => { const dx = u - x, dy = v - y, dz = w - z, out = dx * nx + dz * nz; return out > 0.3 && Math.hypot(dx, dy, dz) < far && !hidden(x + nx * 0.3, y, z + nz * 0.3, u, v, w, but); });
  const speaks = new Set<string>();

  for (const b of homes) { yield;
    const { w, x0, x1, z0, z1 } = b, thin = Math.min(x1 - x0, z1 - z0) < THIN, steps = hangs.filter((h) => h.x1 > x0 - 1.3 && h.x0 < x1 + 1.3 && h.z1 > z0 - 1.3 && h.z0 < z1 + 1.3 && h.w.y0 > w.y0 - 1 && h.w.y0 < w.y0 + 0.4), risen = steps.length > 0;
    let front = false; const lone = new Map<string, [number, number]>(), storeyed = new Set<string>();
    for (const [side, nx, nz, long] of [['e', 1, 0, z1 - z0], ['w', -1, 0, z1 - z0], ['n', 0, 1, x1 - x0], ['s', 0, -1, x1 - x0]] as const) {
      if (thin && long < THIN) continue;
      // Along the face, seen from outside, from left to right; `at` gives the place in the world.
      const turn = side === 'n' ? 0 : side === 'e' ? 90 : side === 's' ? 180 : 270, at = (u: number, out: number): [number, number] => (nx ? [(nx > 0 ? x1 : x0) + nx * out, z0 + u] : [x0 + u, (nz > 0 ? z1 : z0) + nz * out]);
      const mine = (h: Block): boolean => (nx ? Math.abs((h.x0 + h.x1) / 2 - (nx > 0 ? x1 : x0)) < 1.3 && (nx > 0 ? h.x0 >= x1 - 0.01 : h.x1 <= x0 + 0.01) && h.z0 >= z0 - 0.1 && h.z1 <= z1 + 0.1 : Math.abs((h.z0 + h.z1) / 2 - (nz > 0 ? z1 : z0)) < 1.3 && (nz > 0 ? h.z0 >= z1 - 0.01 : h.z1 <= z0 + 0.01) && h.x0 >= x0 - 0.1 && h.x1 <= x1 + 0.1);
      const middle = (h: Block): number => (nx ? (h.z0 + h.z1) / 2 - z0 : (h.x0 + h.x1) / 2 - x0), stair = steps.find(mine), sill = sills.find((s) => mine(s) && s.w.y0 > w.y0 && s.w.y1 < w.y1 && String(s.w.when) === String(w.when));
      // The threshold: of a house that has gone up its own foot, else what the map gives it, 0.8 above the lower end of the block; where the ground lies much lower or higher, the ground.
      const [mx, mz] = at(long / 2, 0.8), walk = floorAt(mx, mz, w.y1 - 1.8); let base = risen ? w.y0 : thin ? w.y0 : w.y0 + 0.8; if (!risen && walk > w.y0 - 1.6 && Math.abs(walk - base) > 1.7) base = walk;
      const door = stair ? middle(stair) : sill ? undefined : !thin && long >= 2.9 && walk > base - 0.3 && walk < base + 1.6 ? (long < 4.4 ? long / 2 : Math.max(DOOR, Math.min(long - DOOR, long * (luck(x0, w.y0, z1) < 0.5 ? 0.3 : 0.7)))) : undefined;
      const columns = cut(long, WIDE, door ?? (sill ? middle(sill) : undefined)), up = w.y1 - base, few = Math.max(1, Math.round(up / HIGH)), rows = few + +(up / few > HIGH * MOST), tall = up / rows, below = Math.round((base - w.y0) / HIGH) * +(base - w.y0 > HIGH * LEAST);
      if (tall / HIGH < LEAST * 0.6 || tall / HIGH > MOST) continue;
      let any = false; const nearby = [0.15, 0.5, 0.85].some((q) => { const [px, pz] = at(long * q, 0.25); for (let y = w.y0 + 1; y < w.y1; y += HIGH) if (seen(px, y, pz, nx, nz, b, CLOSE)) return true; return false; });
      for (const [from, to] of columns) for (let r = -below; r < rows; r++) {
        const high = r < 0 ? (base - w.y0) / below : tall, y = r < 0 ? w.y0 + (r + below) * high : base + r * high, u = (from + to) / 2, [x, z] = at(u, 0), [ox, oz] = at(u, 0.25), wide = to - from;
        // Against another house, or where nobody ever sees it, the block is enough.
        if ([0.15, 0.5, 0.85].every((q) => { const [px, pz] = at(from + wide * q, 0.25); return filled(px, y + high * 0.5, pz, b) && filled(px, y + high * 0.92, pz, b); }) || !seen(ox, y + high / 2, oz, nx, nz, b)) continue;
        any = true; const close = seen(ox, y + high / 2, oz, nx, nz, b, CLOSE), here = floorAt(...at(u, 0.8), y + 0.7), chance = luck(x, y, z), k1 = high / HIGH;
        const voice = a.windows?.find((q) => !speaks.has(q.id) && Math.abs(q.at[1] - y - 1.6) < 1.7 && Math.hypot(q.at[0] - x, q.at[2] - z) < wide / 2 + 0.6);
        const isDoor = door !== undefined && r === 0 && Math.abs(u - door) < 0.05, shop = !!sill && sill.w.y0 < y + high && sill.w.y1 > y && middle(sill) > from && middle(sill) < to;
        let name = ''; if (isDoor) name = risen ? k.fresh : k.door;
        else if (shop) name = ''; else if (voice) { speaks.add(voice.id); name = luck(z, y, x) < 0.5 ? k.head : k.lit; }
        // Behind the windows of a house that has gone up there is nobody. The walls of a yard have no windows where one stands beside them on both sides.
        else if (r >= 0 && wide > 1.95 && high > 1.95 && !(thin && here > y - 1)) name = risen ? (chance < 0.5 ? k.dark : '') : chance < 0.4 ? '' : chance < 0.72 ? k.dark : chance < 0.95 ? k.lit : k.head;
        // Where a floor lies so high before a window that only its head would look out of it, there is none.
        const head = y + (high - HIGH) / 2 + 2.4, lies = floorAt(ox, oz, head); if (!isDoor && !voice && lies > head - 0.5) name = '';
        // A window keeps its size, and stands in the middle between two beams.
        if (name) put(name, x, isDoor ? y : y + (high - HIGH) / 2, z, turn, [1, isDoor && high < 2.5 ? high / 2.5 : 1, 1]);
        if (!isDoor && close) put(k.tie, x, y, z, turn, [wide / WIDE, 1, 1]);
        // Over an opening there is only the beam.
        if (high > 1.4) for (const [e, end] of [[from, from < 0.01 ? 1 : 0], [to, to > long - 0.01 ? -1 : 0]]) {
          if (!close && !end) continue;
          // Far from everybody one long post stands for all its storeys.
          const [cx, cz] = at(e + end * DEEP, -DEEP), corner = [cx, cz].map((v) => Math.round(v * 50)).join(); if (!nearby) { if (end) lone.set(corner, [cx, cz]); continue; } if (end) storeyed.add(corner);
          // At a corner of the house one post serves both sides.
          const [px, pz] = at(e + end * DEEP, -DEEP), key = [px, y, pz].map((v) => Math.round(v * 50)).join(); if (posts.has(key)) continue; posts.add(key); put(k.post, px, y, pz, 0, [1, k1, 1]);
        }
      }
      if (!any) continue; front = true;
      if (stair) { const [x, z] = at(middle(stair), 0); put(k.steps, x, base, z, turn, [1, 1, 1]); for (const s of steps) if (mine(s)) gone.add(s.w); }
      if (sill) { const [x, z] = at(middle(sill), 0); put(k.window, x, sill.w.y0, z, turn, [1, 1, 1]); gone.add(sill.w); }
      const [ex, ez] = at(long / 2, 0.5), open = !filled(ex, w.y1 - 0.2, ez, b);
      // Two ropes carry it, before the front, near its corners: as long as nothing is in the way, up into the mist. Nothing pulls at those of an empty one.
      const stout = luck(z0, w.y1, x0) < 0.45 ? 1.5 : 0.9;
      if (!thin && open && walk > -Infinity && walk > base - 1.6 && walk < base + 2) for (const q of [0.22, long - 0.22]) {
        const [x, z] = at(q, 0.2), free = covers.reduce((n, f) => (over(f, x, z) && mean(f) > base + 2 ? Math.min(n, mean(f) - (f.thick ?? 0.4)) : n), w.y1 + 9), /* Its lower end is in the ground. */ from = Math.min(base, walk) - 0.1, n = Math.max(1, Math.round((free - from) / 4)), s = (free - from) / n / 4;
        for (let i = 0; i < n; i++) put(risen ? k.slack : k.taut, x, from + i * 4 * s, z, q < 1 ? turn : turn + 180, [risen ? 0.55 : stout, s, stout]);
        // Nothing above it to hang from: it goes on up, thinner and thinner, until the eye loses it.
        if (free > w.y1 + 8.99) { const lid = covers.reduce((n, f) => (over(f, x, z) && mean(f) > free ? Math.min(n, mean(f) - (f.thick ?? 0.4)) : n), free + 28); if (lid > free + 0.5) put('p-rope-up', x, free, z, turn, [stout, (lid - free) / 4, stout]); }
      }
      // The edge of the roof, where no floor lies on the house and no wall goes on above it.
      const [ox, oz] = at(0.3, -0.1), [qx, qz] = at(long - 0.3, -0.1), higher = solid.some((o) => Math.abs(o.w.y0 - w.y1) < 0.05 && [[ox, oz], [qx, qz]].some(([x, z]) => x > o.x0 && x < o.x1 && z > o.z0 && z < o.z1));
      if (open && !higher && !covers.some((f) => over(f, ex, ez) && mean(f) > w.y1 - 0.6 && mean(f) < w.y1 + 1)) for (const [from, to] of cut(long, WIDE)) { const [x, z] = at((from + to) / 2, 0); put(k.eave, x, w.y1 - 0.4, z, turn, [(to - from) / WIDE, 1, 1]); }
    }
    // A pier that is as short as it is thick has no front, only a post at each corner that stands free.
    if (thin && Math.max(x1 - x0, z1 - z0) < THIN) for (const [sx, sz] of [[-1, -1], [-1, 1], [1, -1], [1, 1]]) {
      const x = sx < 0 ? x0 : x1, z = sz < 0 ? z0 : z1, y = (w.y0 + w.y1) / 2, corner = [x - sx * DEEP, z - sz * DEEP].map((v) => Math.round(v * 50)).join();
      if (!filled(x + sx * 0.1, y, z + sz * 0.1, b) && !filled(x + sx * 0.1, y, z - sz * 0.1, b) && !filled(x - sx * 0.1, y, z + sz * 0.1, b) && seen(x + sx * 0.2, y, z + sz * 0.2, sx * 0.7, sz * 0.7, b, CLOSE)) lone.set(corner, [x - sx * DEEP, z - sz * DEEP]);
    }
    for (const [corner, [x, z]] of lone) if (!storeyed.has(corner)) put(k.post, x, w.y0, z, 0, [1, (w.y1 - w.y0) / HIGH, 1]);
    // Its flat top, for whoever walks over the roofs.
    if (front && !thin && !covers.some((f) => over(f, (x0 + x1) / 2, (z0 + z1) / 2) && mean(f) > w.y1 - 0.6 && mean(f) < w.y1 + 1.2)) more.push({ p: [[x0, z0, w.y1 + 0.05], [x1, z0, w.y1 + 0.05], [x1, z1, w.y1 + 0.05], [x0, z1, w.y1 + 0.05]], look: 'roof', thick: 0.09 });
  }
  // Under the houses: where one walks below a floor or a block of the look `house`.
  for (const q of [...a.floors.filter((f) => f.look === 'house').map((f) => { const xs = f.p.map((c) => c[0]), zs = f.p.map((c) => c[1]); return { x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs), y: mean(f) - (f.thick ?? 0.4) }; }), ...homes.filter((b) => Math.min(b.x1 - b.x0, b.z1 - b.z0) >= THIN).map((b) => ({ ...b, y: b.w.y0 }))]) {
    for (const [p, r] of cut(q.x1 - q.x0, 4)) for (const [s, t] of cut(q.z1 - q.z0, 4)) {
      const x = q.x0 + (p + r) / 2, z = q.z0 + (s + t) / 2; if (![[0, 0], [0.4, 0], [-0.4, 0], [0, 0.4], [0, -0.4]].some(([i, j]) => { const y = floorAt(x + i * (r - p), z + j * (t - s), q.y - 1.8); return y > q.y - 9; })) continue;
      put(k.under, x, q.y, z, 0, [(r - p) / 4, 1, (t - s) / 4]);
    }
  }
  return { gone, more };
}
