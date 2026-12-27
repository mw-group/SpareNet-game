// Where walls meet the ground and each other (type module)
//
// A flat wall that ends in a straight line on a flat floor looks cut out of paper. For every wall that dress.ts draws as faces
// this puts there: ground that is darker towards the wall, earth blown against it, a few small stones; whole stones round the
// corners, long and short by turns, their joints at the height of the painted ones; and one stone across each doorway.
// Everything follows from the map: nothing here is placed by hand, nothing can be walked into.
// The pieces and the numbers of COURSES come from art/joints.py.

import type { Part } from '../../../engine/api/stage3d';
import type { Area, Floor, Wall } from './types';

/** One side of a wall as it was drawn. */
export interface Side { w: Wall; main: boolean; /** Its two ends, seen from above. */ ends: [[number, number], [number, number]]; n: [number, number]; yaw: number; y0: number; y1: number; pic: string; wild: boolean }
export interface Piece { x: number; z: number; pic: string; part: Part; side: 'near'; /** Drawn together with the floors of this look. */ look?: string; /** The picture is used as a sheet: the piece has its own place on it. */ sheet?: boolean }
export interface Tools { over(f: Floor, x: number, z: number): boolean; ground(f: Floor, x: number, z: number): number; apart(w: Wall, x: number, z: number): number; /** The colour that gives a face looking this way its light. */ lit(nx: number, nz: number, k: number): string; groundOf(area: string, look: string): string; /** How light a wall is at this height. */ deep(y: number): number; under(x: number, y: number, z: number): boolean }

/** Courses of masonry.jpg: from which height to which, in the four metres that repeat; where the upright joints are; how long the long and the short stone are. */
const COURSES: { y: [number, number]; cut: number[]; l: number; s: number }[] = [
  {y: [-0.2969, 0.3125], cut: [0.922, 1.75, 3.0, 3.984], l: 0.97, s: 0.66},
  {y: [0.3125, 0.9688], cut: [0.844, 1.797, 2.453, 3.422], l: 0.97, s: 0.66},
  {y: [0.9688, 1.375], cut: [0.578, 1.219, 1.422, 2.156, 3.625], l: 0.73, s: 0.64},
  {y: [1.375, 2.125], cut: [0.844, 1.422, 2.562, 3.281], l: 1.14, s: 0.58},
  {y: [2.125, 2.5625], cut: [0.578, 1.766, 2.453, 2.828, 3.812], l: 0.98, s: 0.69},
  {y: [2.5625, 2.9531], cut: [0.766, 1.25, 1.828, 2.062, 2.641, 3.281], l: 0.64, s: 0.58},
  {y: [2.9531, 3.7031], cut: [0.594, 1.625, 2.359, 3.594], l: 1.03, s: 0.73},
];
/** Stones are set round corners so far above the floor; higher up nobody sees the edge from near. */
const HIGH = 3.1;
/** On these floors no earth gathers and no shade is laid. */
const BARE = new Set(['unseen', 'rail', 'roof', 'steps', 'lead', 'slide', 'pan', 'beam', 'crate', 'junk']);
/** How thick a low wall is drawn at least. */
const LOW = 0.4;
const WOOD = new Set(['planks', 'wood', 'table']);
const DEG = 180 / Math.PI;
const dice = (...k: number[]): number => { const v = Math.sin(k.reduce((s, q, i) => s + q * [12.9898, 78.233, 37.719, 9.151][i], 0)) * 43758.5453; return v - Math.floor(v); };

/** All of it for one area. Whoever builds between two pictures may stop at every yield. */
export function* joints(a: Area, sides: Side[], t: Tools): Generator<void, Piece[]> {
  const out: Piece[] = [], sheet = sides.some((s) => s.pic === 'masonry') ? 'masonry' : sides.some((s) => s.pic === 'oldstone') ? 'oldstone' : a.id === 'high' ? 'white' : '';
  const solid = a.walls.filter((q) => !q.door && q.look !== 'rail' && q.look !== 'unseen');
  // It is asked thousands of times what lies at a spot: only what is near it is looked at closely.
  const rim = (w: Wall): readonly [number, number, number, number] => [Math.min(w.a[0], w.b[0]) - w.t, Math.min(w.a[1], w.b[1]) - w.t, Math.max(w.a[0], w.b[0]) + w.t, Math.max(w.a[1], w.b[1]) + w.t], rims = new Map(solid.map((q) => [q, rim(q)]));
  const grounds = a.floors.filter((f) => !f.door && !f.layer && f.bears === undefined).map((f) => { const xs = f.p.map((q) => q[0]), zs = f.p.map((q) => q[1]); return { f, x0: Math.min(...xs) - 0.01, x1: Math.max(...xs) + 0.01, z0: Math.min(...zs) - 0.01, z1: Math.max(...zs) + 0.01 }; });
  const inWall = (x: number, y: number, z: number): boolean => solid.some((q) => y > q.y0 && y < q.y1 && touches(rims.get(q)!, x, z) && t.apart(q, x, z) < q.t / 2 - 0.01 && inside(q, x, z));
  const stone = (name: string, x: number, y: number, z: number, yaw: number, scale: [number, number, number], color: string): void => { out.push({ x, z, pic: sheet, sheet: true, side: 'near', part: { kind: 'glb', name: 'p-' + name, at: [x, y, z], turn: [0, yaw, 0], scale, color } }); };
  /** The level floor on which one stands here beside a wall that goes from y0 to y1. */
  const floorAt = (x: number, z: number, y0: number, y1: number): { y: number; look: string } | null => {
    let best: { y: number; look: string } | null = null;
    for (const { f, x0, x1, z0, z1 } of grounds) if (x > x0 && x < x1 && z > z0 && z < z1 && t.over(f, x, z)) { const y = t.ground(f, x, z); if (y > y0 - 0.4 && y < y1 - 0.4 && (!best || y > best.y)) best = { y, look: f.p.every((q) => Math.abs(q[2] - y) < 0.02) ? f.look : 'unseen' }; }
    return best && !BARE.has(best.look) ? best : null;
  };
  /** A wall that goes up past several floors has a foot on each of them: those below the highest one, from the top down. Only where there is room for more triangles. */
  const storeys = ['foundry', 'high', 'chain', 'beam'].includes(a.id);
  const lower = (x: number, z: number, y0: number, top: number): { y: number; look: string }[] => {
    const all: { y: number; look: string }[] = []; for (let y = top; ;) { const f = floorAt(x, z, y0, y + 0.1); if (!f || f.y > y - 0.5) { if (!grounds.some((g) => x > g.x0 && x < g.x1 && z > g.z0 && z < g.z1 && t.over(g.f, x, z) && t.ground(g.f, x, z) > y0 - 0.4 && t.ground(g.f, x, z) < y - 0.3)) return all; y -= 1; if (y < y0) return all; continue; } all.push(f); y = f.y; }
  };
  const shade = (name: string, x: number, y: number, z: number, yaw: number, scale: [number, number, number], look: string): void => { out.push({ x, z, pic: t.groundOf(a.id, look), look, side: 'near', part: { kind: 'glb', name: 'p-' + name, at: [x, y, z], turn: [0, yaw, 0], scale } }); };

  /** Stones and earth at the foot of a wall, unless something stands there or the floor ends there. In the city of lead the foot of the walls is dark, and pale stones before it would seem to float. */
  const fall = (name: string, x: number, f: { y: number; look: string }, z: number, yaw: number, k: number, mid: [number, number]): boolean => {
    const g = floorAt(...mid, f.y - 0.3, f.y + 2), free = name === 'fall-c' ? 0.9 : 1.3; if (!g || Math.abs(g.y - f.y) > 0.02 || inWall(mid[0], f.y + 0.2, mid[1]) || a.props.some((q) => Math.abs(q.at[1] - f.y) < 1 && Math.hypot(q.at[0] - mid[0], q.at[2] - mid[1]) < free) || a.walls.some((q) => (q.door || q.look === 'crate' || q.look === 'rail') && q.y0 < f.y + 1 && q.y1 > f.y && t.apart(q, ...mid) < q.t / 2 + free - 0.6)) return false;
    stone(name, x, f.y, z, yaw, [k, k, k], a.id === 'low' ? '#9f9f9f' : a.id === 'high' ? '#d6d3cc' : '#bdbdbd'); return true;
  };
  /** Where two walls meet at a right angle inside a room, one piece lies in the corner that is dark towards both; what comes along the walls ends before it. Gives how much shorter that is. `along` and `n` look away from the two walls. */
  const nooks = new Set<string>();
  const nook = (c: [number, number], along: number[], n: [number, number], f: { y: number; look: string }): number => {
    const on = (u: number, v: number): [number, number] => [c[0] + along[0] * u + n[0] * v, c[1] + along[1] * u + n[1] * v], walled = (u: number, v: number): boolean => { const p = on(u, v); return inWall(p[0], f.y + 0.3, p[1]); };
    if (!storeys || !walled(-0.12, 0.1) || !walled(-0.12, 0.7) || walled(0.12, 0.7)) return 0;
    const key = [...on(0.4, 0.4), f.y].map((v) => Math.round(v * 4)).join(); if (nooks.has(key)) return 0.76; nooks.add(key);
    const [z, x] = along[0] * n[1] - along[1] * n[0] > 0 ? [n, along] : [along, n]; void x; shade('shade-i', c[0], f.y + 0.014, c[1], Math.atan2(z[0], z[1]) * DEG, [0.76, 1, 0.76], f.look); return 0.76;
  };
  // ───── The ground along the walls ─────
  /** The pillar has its triangles used up by what hangs in it, the street by its houses. */
  const few = a.id === 'pillar' || a.id === 'street';
  // In the white city and in the chain the low walls stand on bare floors too: they get the same dark ground on both sides.
  const kerbs: Side[] = !['high', 'chain', 'beam'].includes(a.id) ? [] : a.walls.filter((w) => w.look === 'low' && !w.door).flatMap((w) => {
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], l = Math.hypot(dx, dz), h = Math.max(LOW, w.t) / 2; if (l < 1) return [];
    return [1, -1].map((k): Side => { const n: [number, number] = [-dz / l * k, dx / l * k], at = (p: [number, number]): [number, number] => [p[0] + n[0] * h, p[1] + n[1] * h]; return { w, main: true, ends: [at(w.a), at(w.b)], n, yaw: Math.atan2(n[0], n[1]) * DEG, y0: w.y0, y1: w.y1, pic: '', wild: false }; });
  });
  const footed = new Set<string>();
  for (const s of [...sides, ...kerbs]) {
    const [[ax, az], [bx, bz]] = s.ends, long = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / long, uz = (bz - az) / long, [nx, nz] = s.n, n = Math.max(1, Math.round(long / (a.id === 'street' ? 7 : 4.2))), part = long / n, set: number[] = [];
    for (let i = 0; i < n; i++) { yield;
      const u = (i + 0.5) * part, x = ax + ux * u, z = az + uz * u, at = (q: number, v: number): [number, number] => [x + ux * q + nx * v, z + uz * q + nz * v], mid = at(0, 0.3), f = floorAt(...mid, s.y0 - 0.6, s.y1); if (!f || inWall(mid[0], f.y + 0.3, mid[1])) continue;
      const seed = dice(x, z, f.y), same = (q: number, v: number): boolean => { const p = at(q, v), g = floorAt(...p, s.y0 - 0.6, s.y1); return !!g && g.look === f.look && Math.abs(g.y - f.y) < 0.02; };
      const e = part / 2 - 0.05, wide = [-e, 0, e].every((q) => same(q, 1.16)) ? 0.76 : same(-e, 0.3) && same(e, 0.3) ? 0.24 : 0; if (!wide || a.id === 'street' && (wide < 0.7 || part < 1.6 || footed.has(`${x.toFixed(1)},${z.toFixed(1)},${f.y},${s.yaw.toFixed()}`))) continue; if (a.id === 'street') footed.add(`${x.toFixed(1)},${z.toFixed(1)},${f.y},${s.yaw.toFixed()}`);
      // A wall that stands on the edge of a slab hangs a little over the lower ground: the shade begins under it.
      const hangs = f.y < s.y0 - 0.4, u0 = hangs ? -s.w.t / 2 : 0, [sx, sz] = at(0, u0);
      const [l, r] = wide < 0.7 || hangs || part < 1.8 ? [0, 0] : [i ? 0 : nook(at(-part / 2, 0), [ux, uz], s.n, f), i < n - 1 ? 0 : nook(at(part / 2, 0), [-ux, -uz], s.n, f)];
      shade('shade-' + (few || part < 2 ? 'ab' : 'de')[seed < 0.5 ? 0 : 1], sx + ux * (l - r) / 2, f.y + 0.012 + 0.004 * (Math.abs(nx) > 0.5 ? 1 : 0), sz + uz * (l - r) / 2, s.yaw, [part - l - r + 0.004, 1, wide - u0], f.look); footed.add(`${x},${z},${f.y}`);
      // Every few metres something has come down from the wall: less of it out on the plain and where one walks on wood.
      if (!sheet || !s.pic || long < 1.2 || hangs || dice(x, z, 1) > (few ? 0.42 : a.id === 'field' ? 0.45 : a.id === 'high' ? 0.4 : WOOD.has(f.look) ? 0.35 : 0.92)) continue;
      const small = part < 2.2 || dice(x, z, 2) < 0.3 || WOOD.has(f.look), k = 0.85 + 0.4 * dice(x, z, 3), room = part / 2 - k * (small ? 0.65 : 1), at0 = room > 0 ? (dice(x, z, 4) - 0.5) * 2 * room : 0, p = at(at0, 0); if (room < -0.3) continue;
      if (fall(small ? 'fall-c' : dice(x, z, 5) < 0.5 ? 'fall-a' : 'fall-b', p[0], f, p[1], s.yaw, k, at(at0, 0.45 * k))) { set.push(u + at0); continue; }
      // Something stands there: a small heap beside it, so that no long stretch of wall stays bare.
      const slip = part / 2 - 0.6; if (slip > 0) for (const q of dice(x, z, 6) < 0.5 ? [-1, 1, 0] : [1, -1, 0]) { const o = at(q * slip, 0); if (fall('fall-c', o[0], f, o[1], s.yaw, 0.85, at(q * slip, 0.38))) { set.push(u + q * slip); break; } }
    }
    // Nowhere more than five metres without anything, where there is room for it; on the plain and in the pillar it may stay bare.
    if (sheet && s.pic && !few && a.id !== 'field' && a.id !== 'high' && long > 5) { const l = [0, ...set, long]; for (let i = 1; i < l.length; i++) if (l[i] - l[i - 1] > 5) for (let c = l[i - 1] + 2.5; c < l[i] - 1.5; c += 3.4) for (const q of [0, 0.8, -0.8]) {
      const u = c + q + 0.5 * dice(c, ax, az), x = ax + ux * u, z = az + uz * u, f = floorAt(x + nx * 0.3, z + nz * 0.3, s.y0 - 0.6, s.y1); if (u < 0.6 || u > long - 0.6 || !f || f.y < s.y0 - 0.4 || WOOD.has(f.look)) continue;
      if (fall('fall-c', x, f, z, s.yaw, 0.95 + 0.4 * dice(x, z, 7), [x + nx * 0.42, z + nz * 0.42])) break;
    } }
  }

  // The fronts of the street are painted houses (houses.ts): the dark ground is all they get.
  if (a.id === 'street') return out;
  if (storeys) for (const s of [...sides, ...kerbs]) {
    const [[ax, az], [bx, bz]] = s.ends, long = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / long, uz = (bz - az) / long, [nx, nz] = s.n, n = Math.max(1, Math.round(long / 4.2)), part = long / n; if (s.y1 - s.y0 < 2.5) continue;
    for (let i = 0; i < n; i++) { yield;
      const u0 = (i + 0.5) * part, on = (u: number, v: number): [number, number] => [ax + ux * u + nx * v, az + uz * u + nz * v], [px, pz] = on(u0, 0);
      // In whole lengths where the floor goes on, else in halves and quarters: beside a flight of stairs or a hole there is less of it.
      const lay = (f: { y: number; look: string }, c: number, s0: number, whole = false): void => {
        // The side of a wall runs on into the wall it meets: only as far as there is room before it.
        let lo = c - s0 / 2, hi = c + s0 / 2; const shut = (q: number): boolean => { const p = on(q, 0.3); return inWall(p[0], f.y + 0.3, p[1]); }; if (whole) { while (hi - lo > 0.3 && shut(lo + 0.02)) lo += 0.04; while (hi - lo > 0.3 && shut(hi - 0.02)) hi -= 0.04; } const u = (lo + hi) / 2, size = hi - lo;
        const same = (q: number, v: number): boolean => { const g = floorAt(...on(u + q, v), f.y - 0.2, f.y + 0.6); return !!g && g.look === f.look && Math.abs(g.y - f.y) < 0.02; }, e = size / 2 - 0.05, m = on(u, 0.3); if (inWall(m[0], f.y + 0.3, m[1])) return;
        const wide = [-e, 0, e].every((q) => same(q, 1.16)) ? 0.76 : same(-e, 0.3) && same(e, 0.3) ? 0.24 : 0; if (!wide) { if (size > 1.5) for (const k of [-1, 1]) lay(f, u + k * size / 4, size / 2); return; }
        const l = wide > 0.7 && size > 1 ? nook(on(lo, 0), [ux, uz], s.n, f) : 0, r = wide > 0.7 && size - l > 1 ? nook(on(hi, 0), [-ux, -uz], s.n, f) : 0, [x, z] = on(u + (l - r) / 2, 0), seed = dice(x, z, f.y); shade('shade-' + (seed < 0.5 ? 'a' : 'b'), x, f.y + 0.012 + 0.004 * (Math.abs(nx) > 0.5 ? 1 : 0), z, s.yaw, [size - l - r + 0.004, 1, wide], f.look);
        if (sheet && s.pic && a.id !== 'foundry' && size > 1.4 && !WOOD.has(f.look) && dice(x, z, 1) < (a.id === 'high' ? 0.4 : 0.7)) fall('fall-c', x, f, z, s.yaw, 0.85 + 0.35 * dice(x, z, 3), on(u, 0.4));
      };
      for (const q of [-0.375, -0.125, 0.125, 0.375].reduce<{ y: number; look: string }[]>((l, k) => { for (const f of lower(...on(u0 + k * part, 0.3), s.y0 - 0.2, s.y1)) if (!footed.has(`${px},${pz},${f.y}`) && !l.some((g) => Math.abs(g.y - f.y) < 0.02 && g.look === f.look)) l.push(f); return l; }, [])) lay(q, u0, part, true);
    }
  }

  const square = sides.filter((s) => s.pic === 'masonry' && Math.abs(s.n[0] * s.n[1]) < 1e-3);
  // ───── Doorways ─────
  // Nobody wants to see a square hole: a cracked stone carries the wall above, broken ones stick out under its ends and at the foot, and a piece is gone from the edge half way up.
  // The painted joints run on over all of them, so their stones are as large as those of the wall.
  const jambs: { x: number; z: number; r: number; y1: number }[] = [];
  const chip = (name: string, x: number, y: number, z: number, yaw: number, scale: [number, number, number], color: string): void => { out.push({ x, z, pic: sheet, side: 'near', part: { kind: 'glb', name: 'p-chip-' + name, at: [x, y, z], turn: [0, yaw, 0], scale, color } }); };
  for (const w of new Set(square.filter((s) => s.main).map((s) => s.w))) { yield;
    const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], long = Math.hypot(dx, dz), x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2; if (long < 0.9 || long > 5 || w.y1 - w.y0 < 0.3) continue;
    const hold = (c: [number, number], k: number): boolean => solid.some((q) => q !== w && t.apart(q, c[0] + dx / long * k, c[1] + dz / long * k) < q.t / 2 && q.y0 < w.y0 - 1);
    const feet = a.floors.filter((g) => t.over(g, x, z) && g.look !== 'unseen' && g.look !== 'roof').map((g) => t.ground(g, x, z)).filter((y) => y < w.y0 - 1.6 && y > w.y0 - 9); if (!feet.length || !hold(w.a, -0.15) || !hold(w.b, 0.15)) continue;
    const foot = Math.max(...feet), deep = (w.t + 0.24) / 1.32, leaf = a.walls.some((q) => !!q.door && t.apart(q, x, z) < 0.6 && q.y0 < w.y0 - 0.5 && q.y1 > foot + 0.5), n: [number, number] = [dz / long, -dx / long];
    if (w.y1 - w.y0 > 0.6) chip('lintel', x, w.y0, z, Math.atan2(-dz, dx) * DEG, [long / 3 * 0.8, 1, deep], t.lit(n[0], n[1], 0.94));
    for (const [c, k, q] of [[w.a, 1, 0], [w.b, -1, 1]] as const) {
      jambs.push({ x: c[0], z: c[1], r: w.t / 2 + 0.12, y1: w.y0 }); const d: [number, number] = [dx / long * k, dz / long * k], yaw = Math.atan2(d[1], -d[0]) * DEG, tone = t.lit(d[0], d[1], 0.94), big = dice(x + q, z, foot);
      if (!leaf && long > 1.5) { const e = 0.6 + 0.3 * big; chip('corbel', c[0] + d[0] * 0.02, w.y0 - 0.05, c[1] + d[1] * 0.02, yaw, [e, e * (0.9 + 0.2 * dice(x, z, q)), deep], tone); }
      if (!leaf && foot >= w.y0 - 5) { const e = 0.7 + 0.35 * (1 - big); chip('toe', c[0] + d[0] * 0.07, foot, c[1] + d[1] * 0.07, yaw, [e, e, deep], tone); }
      const v = dice(z, x, q) < 0.5 ? 1 : -1, o: [number, number] = [n[0] * v, n[1] * v], turnd = Math.abs(-o[1] - d[0]) + Math.abs(o[0] - d[1]) < 0.01 ? o : d, e = 1.1 + 0.6 * dice(x, q, z);
      chip('edge', c[0] + o[0] * w.t / 2, foot + 0.75 + (w.y0 - foot - 2.2) * dice(q, x, z), c[1] + o[1] * w.t / 2, Math.atan2(turnd[0], turnd[1]) * DEG, [e, e, e], t.lit(o[0], o[1], 0.97));
    }
  }

  // ───── Corners ─────
  const dot = (p: [number, number], q: [number, number]): number => p[0] * q[0] + p[1] * q[1];
  /** The way from the corner along a side, and how long the side is. */
  const away = (s: Side, x: number, z: number): { d: [number, number]; long: number } | null => { const [p, q] = s.ends, k = Math.hypot(p[0] - x, p[1] - z) < Math.hypot(q[0] - x, q[1] - z) ? [p, q] : [q, p], long = Math.hypot(k[1][0] - k[0][0], k[1][1] - k[0][1]); return { d: [(k[1][0] - k[0][0]) / long, (k[1][1] - k[0][1]) / long], long }; };
  const turned = (n: [number, number]): number => Math.atan2(n[0], n[1]) * DEG;
  /** Every course of the painted wall between two heights. */
  const courses = (y0: number, y1: number, each: (c: number, y0: number, y1: number, row: number) => void): void => { for (let k = Math.floor(y0 / 4) - 1; k * 4 < y1; k++) COURSES.forEach((c, i) => { const p = c.y[0] + k * 4, q = Math.min(c.y[1] + k * 4, y1); if (c.y[1] + k * 4 > y0 + 0.02 && q - p > 0.18) each(i, p, q, k * 7 + i); }); };
  /** One stone on a side, from the corner outwards; it ends where the painting has a joint, so that no stone beside it is cut. */
  const lay = (x: number, z: number, n: [number, number], d: [number, number], room: number, c: number, y0: number, y1: number, want: number, proud: number, inset: number, color: string): void => {
    const row = COURSES[c], along = Math.abs(d[0]) > 0.5, at = along ? x : z, way = along ? d[0] : d[1]; let long = want, best = 9;
    for (let j = Math.floor(at / 4) - 1; j <= Math.floor(at / 4) + 1; j++) for (const q of row.cut) { const k = (q + j * 4 - at) * way; if (k > want * 0.6 && k < want * 1.5 && Math.abs(k - want) < best) { best = Math.abs(k - want); long = k + 0.015; } }
    long = Math.min(long, room); if (long < inset + 0.12) return;
    const kind = Math.abs(long - row.l) < Math.abs(long - row.s) ? 'l' : 's', yaw = turned(n), right = d[0] * n[1] - d[1] * n[0] > 0;
    stone(`stone-${c}${kind}-${right ? 'r' : 'l'}`, x + n[0] * proud + d[0] * (inset - proud), y0 + 0.006, z + n[1] * proud + d[1] * (inset - proud), yaw, [long - inset + proud, y1 - y0 - 0.012, proud + 0.01], color);
  };
  const near = new Map<string, Side[]>(), key = (x: number, z: number): string => `${Math.round(x)},${Math.round(z)}`;
  for (const s of square) for (const [x, z] of s.ends) { const k = key(x, z); let g = near.get(k); if (!g) near.set(k, g = []); g.push(s); }
  const around = (x: number, z: number): Side[] => { const r = new Set<Side>(); for (const i of [-0.5, 0.5]) for (const j of [-0.5, 0.5]) for (const s of near.get(key(x + i, z + j)) ?? []) r.add(s); return [...r]; };
  const done = new Set<string>();
  for (const s of square) for (const [x, z] of s.ends) for (const o of around(x, z)) { yield;
    if (o === s || Math.abs(dot(s.n, o.n)) > 0.1 || !o.ends.some((e) => Math.hypot(e[0] - x, e[1] - z) < 0.06)) continue;
    const id = `${x.toFixed(1)},${z.toFixed(1)},${s.n},${o.n}`, twin = `${x.toFixed(1)},${z.toFixed(1)},${o.n},${s.n}`; if (done.has(id) || done.has(twin)) continue;
    const p = away(s, x, z)!, q = away(o, x, z)!; if (dot(p.d, o.n) > -0.9 || dot(q.d, s.n) > -0.9) continue; done.add(id);
    const f = floorAt(x + (s.n[0] + o.n[0]) * 0.35, z + (s.n[1] + o.n[1]) * 0.35, Math.min(s.y0, o.y0) - 1, Math.max(s.y1, o.y1)) ?? [s, o].map((v) => { const w = away(v, x, z)!.d; return floorAt(x + v.n[0] * 0.4 + w[0] * 0.3, z + v.n[1] * 0.4 + w[1] * 0.3, v.y0, v.y1); }).find((v) => v) ?? null; if (!f) continue;
    // The ground goes darker round the corner too.
    const yaw = turned(s.n), right = o.n[0] * s.n[1] - o.n[1] * s.n[0] > 0, c = floorAt(x + (s.n[0] + o.n[0]) * 0.5, z + (s.n[1] + o.n[1]) * 0.5, s.y0, s.y1); if (c && !inWall(x + (s.n[0] + o.n[0]) * 0.08, c.y + 0.2, z + (s.n[1] + o.n[1]) * 0.08) && [s, o].every((v) => !inWall(x + v.n[0] * 0.08 + away(v, x, z)!.d[0] * 0.15, c.y + 0.2, z + v.n[1] * 0.08 + away(v, x, z)!.d[1] * 0.15))) shade('shade-c', x, c.y + 0.014, z, right ? yaw : turned(o.n), [0.74, 1, 0.74], c.look);
    if (jambs.some((j) => Math.hypot(j.x - x, j.z - z) < j.r && f.y < j.y1 - 1)) continue;
    const top = Math.min(s.y1, o.y1, f.y + HIGH), place = s.main && !o.main ? o : !s.main && o.main ? s : null, seed = place ? place.ends[0][0] + place.ends[1][0] + (place.ends[0][1] + place.ends[1][1]) * 3 : x + z * 3;
    courses(Math.max(f.y, s.y0, o.y0), top, (n, y0, y1, row) => {
      const my = (y0 + y1) / 2, open = [s, o].every((v, i) => { const d = i ? q.d : p.d; return [y0 + 0.04, my, y1 - 0.04].every((y) => y < v.y1 && y > v.y0 - 0.3 && !inWall(x + v.n[0] * 0.08 + d[0] * 0.1, y, z + v.n[1] * 0.08 + d[1] * 0.1)); }) && !inWall(x + (s.n[0] + o.n[0]) * 0.08, my, z + (s.n[1] + o.n[1]) * 0.08); if (!open) return;
      const proud = 0.026 + 0.022 * dice(seed, row), inset = proud * 2, low = my - f.y < 0.25 ? 0.72 : my - f.y < 0.7 ? 0.88 : 1, dim = (t.under(x + s.n[0] * 0.8, my, z + s.n[1] * 0.8) ? 0.9 : 1) * low;
      for (const [v, d, room, turn] of [[s, p.d, p.long, 0], [o, q.d, q.long, 1]] as const) {
        const tone = t.lit(v.n[0], v.n[1], dim * (0.93 + 0.12 * dice(seed, row, turn)));
        // Across the end of a wall lies one stone, from edge to edge.
        if (!v.main && room < 1.3) { if (v.ends[0][0] === x && v.ends[0][1] === z || !both(v)) { const m = [(v.ends[0][0] + v.ends[1][0]) / 2, (v.ends[0][1] + v.ends[1][1]) / 2]; stone(`stone-${n}l-b`, m[0] + v.n[0] * proud, y0 + 0.006, m[1] + v.n[1] * proud, turned(v.n), [room + 2 * proud - 2 * inset, y1 - y0 - 0.012, proud + 0.01], tone); } }
        else lay(x, z, v.n, d, room < 1.9 ? room / 2 : room, n, y0, y1, ((row + turn) % 2 + 2) % 2 ? 0.95 : 0.46, proud, inset, tone);
      }
      stone('arris-' + 'abc'[Math.floor(dice(seed, row, 5) * 3)], x + (s.n[0] + o.n[0]) * proud, y0 + 0.006, z + (s.n[1] + o.n[1]) * proud, right ? yaw : turned(o.n), [proud, y1 - y0 - 0.012, proud], t.lit((s.n[0] + o.n[0]) * 0.7071, (s.n[1] + o.n[1]) * 0.7071, dim));
    });
  }
  function both(v: Side): boolean { return v.ends.every(([x, z]) => around(x, z).some((o) => o !== v && Math.abs(dot(v.n, o.n)) < 0.1 && o.ends.some((e) => Math.hypot(e[0] - x, e[1] - z) < 0.06))); }

  // In an inner corner the stones of the two walls reach over each other by turns.
  for (let i = 0; i < square.length; i++) { yield; for (let j = i + 1; j < square.length; j++) {
    const s = square[i], o = square[j]; if (!s.main || !o.main || Math.abs(dot(s.n, o.n)) > 0.1 || s.y0 > o.y1 || o.y0 > s.y1) continue;
    const [x, z] = Math.abs(s.n[0]) > 0.5 ? [s.ends[0][0], o.ends[0][1]] : [o.ends[0][0], s.ends[0][1]], reach = (v: Side, d: [number, number]): number => { const k = v.ends.map((e) => (e[0] - x) * d[0] + (e[1] - z) * d[1]); return Math.min(...k) < 0.05 ? Math.max(...k) : 0; }, p = reach(s, o.n), q = reach(o, s.n); if (p < 0.4 || q < 0.4) continue;
    const mx = x + (s.n[0] + o.n[0]) * 0.3, mz = z + (s.n[1] + o.n[1]) * 0.3, f = floorAt(mx, mz, Math.max(s.y0, o.y0) - 0.5, Math.min(s.y1, o.y1)); if (!f) continue;
    if (dice(x, z, 11) < (few || a.id === 'field' ? 0.5 : 0.85)) { const right = o.n[0] * s.n[1] - o.n[1] * s.n[0] > 0, k = 0.85 + 0.35 * dice(x, z, 12); fall('fall-k', x, f, z, right ? turned(s.n) : turned(o.n), k, [x + (s.n[0] + o.n[0]) * 0.4 * k, z + (s.n[1] + o.n[1]) * 0.4 * k]); }
    courses(Math.max(f.y, s.y0, o.y0), Math.min(s.y1, o.y1, f.y + HIGH), (n, y0, y1, row) => {
      const my = (y0 + y1) / 2; if (inWall(x + (s.n[0] + o.n[0]) * 0.1, my, z + (s.n[1] + o.n[1]) * 0.1)) return;
      const first = (row % 2 + 2) % 2 === 0, v = first ? s : o, d = first ? o.n : s.n, low = my - f.y < 0.25 ? 0.62 : 0.74;
      lay(x, z, v.n, d, (first ? p : q) / 2, n, y0, y1, 0.5 + 0.4 * dice(x, z, row), 0.02 + 0.014 * dice(x, z, row, 2), -0.02, t.lit(v.n[0], v.n[1], low));
    });
  } }


  // ───── High walls of the city of lead ─────
  // Street was built upon street. In a high wall lies a course of flat stones where a floor once was; between two of them are windows somebody has walled up, and here and there the line of a roof that leaned on it.
  if (a.id === 'low') for (const s of sides) { yield;
    const [[ax, az], [bx, bz]] = s.ends, long = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / long, uz = (bz - az) / long, [nx, nz] = s.n, yaw = turned(s.n); if (!s.main || long < 3) continue;
    const at = (u: number, v: number): [number, number] => [ax + ux * u + nx * v, az + uz * u + nz * v], free = (u: number, y: number, r: number): boolean => { const [x, z] = at(u, 0.3); return !inWall(x, y, z) && !a.props.some((q) => Math.abs(q.at[1] + 1.2 - y) < 2.2 && Math.hypot(q.at[0] - x, q.at[2] - z) < r + 0.7); };
    const feet = [0.2, 0.5, 0.8].flatMap((k) => { const [x, z] = at(long * k, 0.8); return a.floors.filter((f) => !f.door && f.look !== 'unseen' && f.look !== 'roof' && f.bears === undefined && t.over(f, x, z)).map((f) => t.ground(f, x, z)); }).filter((y) => y < s.y1 - 3.4 && y > s.y0 - 2); if (!feet.length) continue;
    const foot = Math.max(...feet), old = s.w.look === 'cliff', bar = (name: 'bar' | 'slab', u: number, y: number, size: [number, number, number], k: number, lean = 0): void => { const [x, z] = at(u, -0.01); out.push({ x, z, pic: s.pic, side: 'near', part: { kind: 'glb', name: 'p-' + name, at: [x, y, z], turn: [0, yaw, lean], scale: size, color: t.lit(nx, nz, k * t.deep(y)) } }); };
    for (let level = 0; level < (old ? 1 : 2); level++) {
      const y = foot + 3.7 + level * 4.4; if (y > s.y1 - 0.5) break;
      // The course: stones of three to five metres, one now and then a little lower, one missing. Beside a missing one they have ends.
      const n = Math.max(1, Math.round(long / (old ? 9 : 4.4))), w = long / n, there = Array.from({ length: n }, (_, i) => dice(ax + (i + 0.5) * w, az, level) > 0.1 && free((i + 0.5) * w, y, 0)); for (let i = 0; i < n; i++) { const u = (i + 0.5) * w; if (there[i]) bar(there[i - 1] && there[i + 1] ? 'bar' : 'slab', u, y + 0.05 * (dice(u, ax, level) - 0.5), [w - 0.02 - 0.05 * dice(az, u, level), 0.3, 0.17 + 0.05 * dice(u, az, 1)], 1); }
      if (y + 3 > s.y1 || old) continue;
      const m = Math.floor(long / 4.6); for (let i = 0; i < m; i++) {
        const u = (i + 0.5) * long / m + (dice(ax, az + i, level) - 0.5) * 1.4, d = dice(az, ax + i * 3, level); if (d > 0.72 || !free(u, y + 1.6, 1)) continue;
        if (d > 0.52) { for (const v of [1, -1]) bar('slab', u + v * 0.98, y + 2.2, [2.2, 0.13, 0.12], 0.62, (ux * nz > uz * nx ? -v : v) * 27); continue; }
        const wide = 0.85 + 0.35 * dice(u, az, 5), high = 1.25 + 0.4 * dice(u, ax, 6), y0 = y + 0.75, [x, z] = at(u, 0.014);
        out.push({ x, z, pic: sheet, side: 'near', part: { kind: 'glb', name: 'p-face-0011', at: [x, y0, z], turn: [0, yaw, 0], scale: [wide, high, 1], color: t.lit(nx, nz, 0.5 * t.deep(y)) } });
        bar('slab', u, y0 - 0.08, [wide + 0.5, 0.17, 0.2], 1); bar('slab', u, y0 + high + 0.13, [wide + 0.6, 0.27, 0.12], 0.96); for (const v of [1, -1]) bar('bar', u + v * (wide / 2 + 0.1), y0 + high / 2, [high, 0.2, 0.09], 0.9, 90);
      }
    }
  }

  // ───── Where a cliff ends ─────
  // Its end is a flat face with two straight edges, and where two cliffs meet there is a narrow one across the corner: rock sticks out there, one piece on the other, each as high as chance will have it.
  for (const s of sides) if (s.pic === 'crag' && !s.main) { yield;
    const [p, q] = s.ends, wide = Math.hypot(q[0] - p[0], q[1] - p[1]), wx = s.w.b[0] - s.w.a[0], wz = s.w.b[1] - s.w.a[1], end = Math.abs(s.n[0] * wx + s.n[1] * wz) / Math.hypot(wx, wz) > 0.99, m: [number, number] = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; if (wide < 0.3) continue;
    const f = [0.6, 1.4, 2.6].map((k) => floorAt(m[0] + s.n[0] * k, m[1] + s.n[1] * k, s.y0 - 0.5, s.y1)).find((v) => v); if (!f) continue;
    const [x, z] = m; let y = Math.max(s.y0, f.y - 0.3) - 0.4 * dice(x, z, 1);
    for (let k = 0; k < 3 && y < Math.min(s.y1 - 1.2, f.y + 8); k++) {
      const high = Math.min(s.y1 - y, 2 + 2.2 * dice(x, z, k, 2)), far = 0.8 + 0.45 * dice(x, z, k, 3); if (!inWall(x + s.n[0] * 0.15, y + high / 2, z + s.n[1] * 0.15)) out.push({ x, z, pic: s.pic, side: 'near', part: { kind: 'glb', name: 'p-knag-' + 'ab'[(k + (dice(x, z) < 0.5 ? 1 : 0)) % 2], at: [x, y, z], turn: [0, turned(s.n), 0], scale: [end ? wide * 0.495 : far, high, far], color: t.lit(s.n[0], s.n[1], 0.9) } });
      y += high * (0.7 + 0.28 * dice(x, z, k, 4));
    }
    if (Math.abs(f.y - Math.max(s.y0, f.y)) < 0.5) fall(dice(m[0], m[1], 6) < 0.5 ? 'fall-a' : 'fall-b', m[0], f, m[1], turned(s.n), 1.15, [m[0] + s.n[0] * 0.5, m[1] + s.n[1] * 0.5]);
  }
  return out;
}

/** Whether a point lies between the two ends of a wall. */
const touches = (r: readonly [number, number, number, number], x: number, z: number): boolean => x > r[0] && x < r[2] && z > r[1] && z < r[3];
function inside(q: Wall, x: number, z: number): boolean { const dx = q.b[0] - q.a[0], dz = q.b[1] - q.a[1], u = ((x - q.a[0]) * dx + (z - q.a[1]) * dz) / (dx * dx + dz * dz || 1); return u > -0.001 && u < 1.001; }
