// Gravewake, the world: one place, not levels, about 560 by 860 metres and 120 metres from its lowest floor to its
// highest. The graveyard lies in the middle. Round it on the ground: the market to the north, the manor to the
// west, the grafted wood and the garden to the east. Above: the tower in the north-west and the temple in the
// south-west, joined by a broken bridge. Below: the drains under the market, the catacombs under the graveyard, the
// archive under the tower, and deepest the city in the ice. Ways double back: a door that opens from one side only,
// ladders let down from above, lifts that somebody has to send down first.
//
// North is +z, east is +x, y is height. The world is built from four things: rooms (a slab with walls), paths (a
// line of slabs and ramps through given points), quarters (a block of cells on several storeys whose walls, doors
// and stairs are laid out from a number, the same every time) and openings. check-world.mjs walks all of it.

import { top, type Floor, type Grave, type Land, type Spot, type Wall, type Yard } from './rules';

export interface WFloor extends Floor { look: string; region: number }
export interface WWall extends Wall { look: string; region: number; unseen?: boolean }
/** A way that is not walked: a lift, a ladder, the last gate. `from` says at which end it is first set going. */
export interface Link { key: string; kind: 'lift' | 'ladder' | 'gate'; a: Spot; b: Spot; from: 'a' | 'b' | 'both' }
/** A door that opens for good, from the side where `side` lies. */
export interface Door { key: string; at: Spot; side: Spot; along: 'x' | 'z'; wide: number }
/** `what` is a thing of gear.ts, or 'soil': a heap of grave soil. */
export interface Item extends Spot { key: string; what: string }
export interface Npc extends Spot { key: string; face: number }
export interface Region { key: string; x0: number; z0: number; x1: number; z1: number; y0: number; y1: number }
export interface Prop extends Spot { model: string; ry: number; region: number }

const box = (key: string, x0: number, z0: number, x1: number, z1: number, y0: number, y1: number): Region => ({ key, x0, z0, x1, z1, y0, y1 });
/** The first box that holds a point names its region. */
export const REGIONS: Region[] = [
  box('hall', -999, -999, 999, 999, 70, 999),
  box('ice', -999, -999, 999, 999, -99, -28),
  box('catacombs', -35, -62, 60, 35, -30, -4),
  box('sewer', -55, 20, 35, 152, -14, -4),
  box('archive', -270, 100, -195, 215, -14, -2),
  box('bridge', -250, -86, -244, 131, 30, 58),
  box('tower', -270, 100, -195, 240, -2, 50),
  box('temple', -270, -165, 0, -21, -1, 70),
  box('manor', -255, -40, -21, 30, -2, 20),
  box('manor', -255, 30, -205, 90, -2, 14),
  box('garden', 150, -100, 300, 35, -10, 14),
  box('forest', 21, -36, 150, 70, -2, 8),
  box('forest', 60, -70, 150, -36, -2, 8),
  box('market', -195, 21, 70, 360, -2, 30),
  box('yard', -999, -999, 999, 999, -99, 999),
];
export const regionAt = (x: number, y: number, z: number): number => REGIONS.findIndex((r) => x >= r.x0 && x <= r.x1 && z >= r.z0 && z <= r.z1 && y >= r.y0 && y <= r.y1);

const floors: WFloor[] = [], raw: WWall[] = [], cuts: Wall[] = [];
const yards: Yard[] = [], graves: Grave[] = [], foes: Land['foes'] = [];
export const LINKS: Link[] = [], DOORS: Door[] = [], ITEMS: Item[] = [], NPCS: Npc[] = [], PROPS: Prop[] = [];

const T = 0.4, HIGH = 3.6;
const mid = (a: number, b: number): number => (a + b) / 2;
/** A point of a path: x, z, y. */
type P = [number, number, number];

function slab(x0: number, z0: number, x1: number, z1: number, y: number, look: string): void {
  floors.push({ x0, z0, x1, z1, y, look, region: regionAt(mid(x0, x1), y, mid(z0, z1)) });
}
function fence(x0: number, z0: number, x1: number, z1: number, y0: number, y1: number, look: string, unseen = false): void {
  raw.push({ x0, z0, x1, z1, y0, y1, look, unseen, region: regionAt(mid(x0, x1), y0, mid(z0, z1)) });
}
/** A ramp: `y` at the end with the lower coordinate, `to` at the other. With rails its long sides are closed. */
function ramp(x0: number, z0: number, x1: number, z1: number, along: 'x' | 'z', y: number, to: number, look: string, rails = true): void {
  floors.push({ x0, z0, x1, z1, y, to, along, look, region: regionAt(mid(x0, x1), mid(y, to), mid(z0, z1)) });
  if (!rails) return;
  const lo = Math.min(y, to), hi = Math.max(y, to) + 3;
  if (along === 'x') { fence(x0, z0 - 0.3, x1, z0, lo, hi, look, true); fence(x0, z1, x1, z1 + 0.3, lo, hi, look, true); }
  else { fence(x0 - 0.3, z0, x0, z1, lo, hi, look, true); fence(x1, z0, x1 + 0.3, z1, lo, hi, look, true); }
}
/** A slab with a wall on every side. Openings are cut afterwards. */
function room(x0: number, z0: number, x1: number, z1: number, y: number, look: string, wall = 'wall'): void {
  slab(x0, z0, x1, z1, y, look);
  fence(x0 - T, z0 - T, x1 + T, z0 + T, y, y + HIGH, wall); fence(x0 - T, z1 - T, x1 + T, z1 + T, y, y + HIGH, wall);
  fence(x0 - T, z0 + T, x0 + T, z1 - T, y, y + HIGH, wall); fence(x1 - T, z0 + T, x1 + T, z1 - T, y, y + HIGH, wall);
}
/** An opening in walls that run along x (north or south walls), `wide` across, centred. Returns it as a gate. */
function gapX(x: number, z: number, wide: number, y: number): Wall {
  cuts.push({ x0: x - wide / 2, z0: z - 1, x1: x + wide / 2, z1: z + 1, y0: y - 0.5, y1: y + HIGH + 0.5 });
  return { x0: x - wide / 2, x1: x + wide / 2, z0: z - T, z1: z + T, y0: y, y1: y + HIGH };
}
/** The same in walls that run along z (west or east walls). */
function gapZ(x: number, z: number, wide: number, y: number): Wall {
  cuts.push({ x0: x - 1, z0: z - wide / 2, x1: x + 1, z1: z + wide / 2, y0: y - 0.5, y1: y + HIGH + 0.5 });
  return { x0: x - T, x1: x + T, z0: z - wide / 2, z1: z + wide / 2, y0: y, y1: y + HIGH };
}
function yard(x0: number, z0: number, x1: number, z1: number, y: number, gates: Wall[]): number {
  yards.push({ x0, x1, z0, z1, y, gates });
  return yards.length - 1;
}
function door(key: string, gate: Wall, side: Spot): void {
  const along = gate.x1 - gate.x0 > gate.z1 - gate.z0 ? 'x' : 'z';
  raw.push({ ...gate, door: key, look: 'door', region: regionAt(mid(gate.x0, gate.x1), gate.y0, mid(gate.z0, gate.z1)) });
  DOORS.push({ key, at: { x: mid(gate.x0, gate.x1), y: gate.y0, z: mid(gate.z0, gate.z1) }, side, along, wide: along === 'x' ? gate.x1 - gate.x0 : gate.z1 - gate.z0 });
}
const grave = (x: number, y: number, z: number, face: number): void => { graves.push({ x, y, z, face }); };
const foe = (kind: string, x: number, z: number, y = 0, face = 180, key = '', inYard = -1): void => { foes.push({ kind, x, y, z, face, key: key || undefined, yard: inYard }); };
const item = (what: string, x: number, y: number, z: number): void => { ITEMS.push({ key: what === 'soil' ? `soil@${Math.round(x)},${Math.round(y)},${Math.round(z)}` : what, what, x, y, z }); };
const prop = (model: string, x: number, y: number, z: number, ry = 0): void => { PROPS.push({ model, x, y, z, ry, region: regionAt(x, y, z) }); };
const many = (kind: string, n: number): string[] => Array.from({ length: n }, () => kind);

/**
 * A way through the given points: a square pad at each, flat stretches or ramps between them. Only one of x and z
 * changes from a point to the next. Flat stretches and pads have a low wall; whoever stands on the way are spread
 * along it. Where a way ends at a room, the room's wall is opened by a gap of its own.
 */
function path(points: P[], look: string, wide = 4, kinds: string[] = []): void {
  const h = wide / 2, low = 1.2;
  for (const [x, z, y] of points) {
    slab(x - h, z - h, x + h, z + h, y, look);
    fence(x - h, z - h - 0.15, x + h, z - h + 0.15, y, y + low, 'rock'); fence(x - h, z + h - 0.15, x + h, z + h + 0.15, y, y + low, 'rock');
    fence(x - h - 0.15, z - h, x - h + 0.15, z + h, y, y + low, 'rock'); fence(x + h - 0.15, z - h, x + h + 0.15, z + h, y, y + low, 'rock');
  }
  for (let i = 0; i + 1 < points.length; i++) {
    const [a, b] = points[i][0] + points[i][2] * 0 < points[i + 1][0] || points[i][1] < points[i + 1][1] ? [points[i], points[i + 1]] : [points[i + 1], points[i]];
    if (a[1] === b[1]) {
      const x0 = a[0] + h, x1 = b[0] - h, z = a[1];
      if (a[2] === b[2]) { slab(x0, z - h, x1, z + h, a[2], look); fence(x0, z - h - 0.15, x1, z - h + 0.15, a[2], a[2] + low, 'rock'); fence(x0, z + h - 0.15, x1, z + h + 0.15, a[2], a[2] + low, 'rock'); }
      else ramp(x0, z - h, x1, z + h, 'x', a[2], b[2], look);
      gapZ(x0, z, wide, a[2]); gapZ(x1, z, wide, b[2]);
    } else {
      const z0 = a[1] + h, z1 = b[1] - h, x = a[0];
      if (a[2] === b[2]) { slab(x - h, z0, x + h, z1, a[2], look); fence(x - h - 0.15, z0, x - h + 0.15, z1, a[2], a[2] + low, 'rock'); fence(x + h - 0.15, z0, x + h + 0.15, z1, a[2], a[2] + low, 'rock'); }
      else ramp(x - h, z0, x + h, z1, 'z', a[2], b[2], look);
      gapX(x, z0, wide, a[2]); gapX(x, z1, wide, b[2]);
    }
  }
  kinds.forEach((kind, i) => {
    const at = (i + 0.5) / kinds.length * (points.length - 1), n = Math.min(points.length - 2, Math.floor(at)), t = 0.25 + 0.5 * (at - n), a = points[n], b = points[n + 1];
    foe(kind, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t + 0.6, (i * 97) % 360);
  });
}

const CELL = 12, RISE = 6;
interface Quarter {
  /** Open the outer wall of a cell on one side and give the point where a path of that width begins outside. */
  out(c: number, r: number, f: number, side: 'n' | 's' | 'e' | 'w', wide?: number): P;
  at(c: number, r: number, f: number): Spot;
}
/**
 * A block of cells, `cols` by `rows`, on `levels` storeys 6 m apart. Which cells are joined by an open side, by a
 * doorway or not at all, and where the stairs between storeys stand, follows from `seed`: every cell can be reached,
 * there are some rings and some dead ends. `keep` names cells that stay free of stairs and foes (ways in, graves).
 * `kinds` stand in it one or two to a cell; `loot` and heaps of soil lie in its dead ends.
 */
function quarter(x0: number, z0: number, y0: number, cols: number, rows: number, levels: number, look: string, wall: string, seed: number, keep: [number, number, number][], kinds: string[], loot: string[] = [], decor = ''): Quarter {
  let s = seed;
  const rnd = (): number => (s = (s * 48271) % 2147483647) / 2147483647;
  const id = (c: number, r: number, f: number): number => (f * rows + r) * cols + c;
  const kept = new Set(keep.map(([c, r, f]) => id(c, r, f)));
  const well = new Set<number>(), arrivals = new Set<number>(), stairs = new Map<number, [number, number]>(), openTop = new Set<string>();
  const parent = Array.from({ length: cols * rows * levels }, (_, i) => i), ways = parent.map(() => 0);
  const find = (a: number): number => { while (parent[a] !== a) { parent[a] = parent[parent[a]]; a = parent[a]; } return a; };
  const join = (a: number, b: number): boolean => { a = find(a); b = find(b); if (a === b) return false; parent[a] = b; return true; };
  // Stairs first: a ramp fills its cell, the cell above it is left open, and it lands on a neighbour one storey up.
  for (let f = 0; f + 1 < levels; f++) {
    let want = Math.max(1, Math.round(cols * rows / 7));
    for (let tries = 0; want > 0 && tries < 400; tries++) {
      const c = Math.floor(rnd() * cols), r = Math.floor(rnd() * rows), [dx, dz] = [[1, 0], [-1, 0], [0, 1], [0, -1]][Math.floor(rnd() * 4)];
      if (c + dx < 0 || c + dx >= cols || r + dz < 0 || r + dz >= rows) continue;
      const here = id(c, r, f), up = id(c, r, f + 1), land = id(c + dx, r + dz, f + 1);
      if (well.has(here) || stairs.has(here) || kept.has(here) || kept.has(up) || well.has(up) || well.has(land) || arrivals.has(up)) continue;
      well.add(up); arrivals.add(land); stairs.set(here, [dx, dz]); openTop.add(up + ':' + land); openTop.add(land + ':' + up);
      join(here, land); ways[here]++; ways[land]++; want--;
    }
  }
  // Then the sides between neighbours, in a shuffled order: what joins two parts is open or a doorway.
  const sides: { a: number; b: number; c: number; r: number; f: number; east: boolean }[] = [];
  for (let f = 0; f < levels; f++) for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    if (c + 1 < cols) sides.push({ a: id(c, r, f), b: id(c + 1, r, f), c, r, f, east: true });
    if (r + 1 < rows) sides.push({ a: id(c, r, f), b: id(c, r + 1, f), c, r, f, east: false });
  }
  for (let i = sides.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [sides[i], sides[j]] = [sides[j], sides[i]]; }
  for (const e of sides) {
    const y = y0 + e.f * RISE, cx = x0 + e.c * CELL, cz = z0 + e.r * CELL;
    let kind: 'open' | 'door' | 'wall';
    if (openTop.has(e.a + ':' + e.b)) kind = 'open';
    else if (well.has(e.a) || well.has(e.b)) kind = 'wall';
    else if (join(e.a, e.b)) kind = rnd() < 0.5 ? 'open' : 'door';
    else kind = rnd() < 0.16 ? 'door' : 'wall';
    if (kind !== 'wall' && !well.has(e.a) && !well.has(e.b)) { ways[e.a]++; ways[e.b]++; }
    if (kind === 'open') continue;
    if (e.east) { fence(cx + CELL - T, cz - T, cx + CELL + T, cz + CELL + T, y, y + HIGH, wall); if (kind === 'door') gapZ(cx + CELL, cz + CELL / 2, 4, y); }
    else { fence(cx - T, cz + CELL - T, cx + CELL + T, cz + CELL + T, y, y + HIGH, wall); if (kind === 'door') gapX(cx + CELL / 2, cz + CELL, 4, y); }
  }
  const free: number[] = [], ends: number[] = [];
  for (let f = 0; f < levels; f++) {
    const y = y0 + f * RISE;
    // The outer wall of the storey.
    for (let c = 0; c < cols; c++) { fence(x0 + c * CELL - T, z0 - T, x0 + (c + 1) * CELL + T, z0 + T, y, y + HIGH, wall); fence(x0 + c * CELL - T, z0 + rows * CELL - T, x0 + (c + 1) * CELL + T, z0 + rows * CELL + T, y, y + HIGH, wall); }
    for (let r = 0; r < rows; r++) { fence(x0 - T, z0 + r * CELL - T, x0 + T, z0 + (r + 1) * CELL + T, y, y + HIGH, wall); fence(x0 + cols * CELL - T, z0 + r * CELL - T, x0 + cols * CELL + T, z0 + (r + 1) * CELL + T, y, y + HIGH, wall); }
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const here = id(c, r, f), cx = x0 + c * CELL, cz = z0 + r * CELL, mx = cx + CELL / 2, mz = cz + CELL / 2;
      if (well.has(here)) continue;
      slab(cx, cz, cx + CELL, cz + CELL, y, look);
      const up = stairs.get(here);
      if (up) {
        const [dx, dz] = up;
        if (dx > 0) ramp(cx + 1.5, mz - 2, cx + CELL, mz + 2, 'x', y, y + RISE, look, false);
        else if (dx < 0) ramp(cx, mz - 2, cx + CELL - 1.5, mz + 2, 'x', y + RISE, y, look, false);
        else if (dz > 0) ramp(mx - 2, cz + 1.5, mx + 2, cz + CELL, 'z', y, y + RISE, look, false);
        else ramp(mx - 2, cz, mx + 2, cz + CELL - 1.5, 'z', y + RISE, y, look, false);
        continue;
      }
      if (kept.has(here)) continue;
      (ways[here] <= 1 ? ends : free).push(here);
      if (decor && rnd() < 0.55) prop(decor, cx + 1.6 + rnd() * 2, y, cz + 1.6 + rnd() * 2, Math.floor(rnd() * 4) * 90);
    }
  }
  const spot = (cell: number): Spot => ({ x: x0 + (cell % cols + 0.5) * CELL, y: y0 + Math.floor(cell / (cols * rows)) * RISE, z: z0 + (Math.floor(cell / cols) % rows + 0.5) * CELL });
  const all = [...free, ...ends];
  kinds.forEach((kind, i) => {
    const p = spot(all[Math.floor(rnd() * all.length * 0.999 + i * 7) % all.length]);
    foe(kind, p.x + (rnd() - 0.5) * 6, p.z + (rnd() - 0.5) * 6, p.y, Math.floor(rnd() * 360));
  });
  // What is worth finding lies where a way ends.
  const hidden = [...ends, ...free.filter((_, i) => i % 3 === 0)];
  loot.forEach((what, i) => { const p = spot(hidden[i % hidden.length]); item(what, p.x + 3.6, p.y, p.z + 3.6); });
  ends.slice(loot.length).forEach((cell) => { const p = spot(cell); item('soil', p.x - 3.6, p.y, p.z + 3.2); });
  return {
    at: (c, r, f) => spot(id(c, r, f)),
    out(c, r, f, side, wide = 4) {
      const y = y0 + f * RISE, mx = x0 + (c + 0.5) * CELL, mz = z0 + (r + 0.5) * CELL, h = wide / 2;
      if (side === 'n') { gapX(mx, z0 + (r + 1) * CELL, wide, y); return [mx, z0 + (r + 1) * CELL + h, y]; }
      if (side === 's') { gapX(mx, z0 + r * CELL, wide, y); return [mx, z0 + r * CELL - h, y]; }
      if (side === 'e') { gapZ(x0 + (c + 1) * CELL, mz, wide, y); return [x0 + (c + 1) * CELL + h, mz, y]; }
      gapZ(x0 + c * CELL, mz, wide, y); return [x0 + c * CELL - h, mz, y];
    },
  };
}

// ───────── The graveyard (the middle of everything) ─────────
room(-20, -20, 20, 20, 0, 'grass', 'low');
gapX(0, 20, 6, 0); gapZ(-20, 0, 4, 0); gapZ(20, 0, 4, 0); gapX(-12, -20, 4, 0); gapX(12, -20, 4, 0);
grave(0, 0, 0, 0);
NPCS.push({ key: 'keeper', x: 5, y: 0, z: 6, face: 215 }, { key: 'mason', x: -8, y: 0, z: -7, face: 60 }, { key: 'numbers', x: 10, y: 0, z: -10, face: 315 });
LINKS.push({ key: 'well', kind: 'lift', a: { x: 14, y: 0, z: 11 }, b: { x: 12, y: -40, z: -126 }, from: 'both' });
LINKS.push({ key: 'gate', kind: 'gate', a: { x: 0, y: 0, z: -16 }, b: { x: 0, y: 80, z: 600 }, from: 'a' });
for (let i = 0; i < 30; i++) prop('stone', (i % 2 ? 1 : -1) * (7 + (i * 7 % 6) * 2), 0, -17 + (i * 13 % 35), (i * 37 % 30) - 15);

// ───────── The market that never sleeps (north): the lower streets, the yard of the scales, the inner houses ─────────
path([[0, 23, 0], [0, 60, 0]], 'road', 6, ['husk', 'husk', 'collector']);
NPCS.push({ key: 'child', x: 2.2, y: 0, z: 31, face: 250 });
const streets = quarter(-30, 63, 0, 5, 4, 2, 'paving', 'wall', 11, [[2, 0, 0], [2, 3, 1], [0, 2, 0], [4, 1, 0]],
  [...many('husk', 12), ...many('collector', 5), ...many('elder', 3), 'broker', 'creditor'], ['ring-breath', 'coat'], 'stall');
streets.out(2, 0, 0, 's', 6);
path([streets.out(2, 3, 1, 'n'), [0, 151, 12]], 'paving', 4, ['collector', 'elder']);
room(-12, 153, 12, 177, 12, 'paving', 'dark');
foe('scale', 0, 168, 12, 180, 'scale', yard(-12, 153, 12, 177, 12, [gapX(0, 153, 4, 12), gapX(0, 177, 4, 12)]));
path([[0, 179, 12], [0, 200, 12], [36, 200, 12], [36, 231, 18]], 'paving', 4, ['husk', 'collector', 'broker']);
room(-14, 194, -2, 206, 12, 'wood'); gapZ(-2, 200, 4, 12); grave(-9, 12, 200, 90);
const houses = quarter(6, 233, 18, 4, 3, 2, 'wood', 'wall', 23, [[2, 0, 0], [1, 2, 1]], [...many('husk', 6), ...many('collector', 4), ...many('elder', 2), 'broker', 'creditor', 'creditor'], [], 'lamp');
houses.out(2, 0, 0, 's');
path([houses.out(1, 2, 1, 'n'), [24, 300, 24], [0, 300, 24], [0, 321, 18]], 'paving', 4, ['collector', 'creditor']);
room(-14, 294, -2, 306, 24, 'wood'); gapZ(-2, 300, 4, 24); grave(-9, 24, 300, 90);
room(-18, 323, 18, 355, 18, 'paving', 'dark');
foe('infant', 0, 344, 18, 180, 'infant', yard(-18, 323, 18, 355, 18, [gapX(0, 323, 4, 18)]));
// Sent down once from the upper houses, the lift stands on the road by the graveyard.
LINKS.push({ key: 'marketlift', kind: 'lift', a: { x: 2, y: 0, z: 45 }, b: { x: 24, y: 24, z: 286 }, from: 'b' });
// East of the streets: a drain mouth, and the way down into the drains.
path([streets.out(4, 1, 0, 'e'), [45, 81, 0], [45, 105, -8], [32, 105, -8]], 'road', 4, ['husk']);
room(47, 75, 59, 87, 0, 'dirt'); gapZ(47, 81, 4, 0); grave(54, 0, 81, 270);
// West of the streets: the pawn yard, where years were first weighed on people who had nothing else to sell.
path([streets.out(0, 2, 0, 'w'), [-61, 93, 0]], 'road', 4, ['husk']);
room(-90, 81, -63, 105, 0, 'dirt'); gapZ(-63, 93, 4, 0); grave(-67, 0, 85, 270);
foe('husk', -80, 98, 0, 90); foe('husk', -84, 88, 0, 90); foe('collector', -74, 100, 0, 90);
item('tag-debt', -87, 0, 102); NPCS.push({ key: 'seeker', x: -65.5, y: 0, z: 102.5, face: 250 });
gapX(-76, 105, 4, 0);
path([[-76, 107, 0], [-76, 150, 0], [-200, 150, 0]], 'road', 4, ['husk', 'husk', 'shell', 'shell', 'noise', 'shell', 'stitched', 'noise']);
gapX(-76, 81, 4, 0);
path([[-76, 79, 0], [-76, 20, 0]], 'road', 4, ['husk', 'servant', 'draft']);

// ───────── The drains (under the market) ─────────
const drains = quarter(-30, 63, -8, 5, 4, 1, 'dirt', 'wall', 31, [[4, 3, 0], [0, 0, 0], [2, 3, 0]], [...many('husk', 5), ...many('sprout', 4), ...many('spore', 3), 'elder', 'stitched']);
drains.out(4, 3, 0, 'e');
path([drains.out(2, 3, 0, 'n'), [0, 126, -8]], 'dirt');
room(-12, 128, 12, 150, -8, 'dirt', 'dark'); gapX(0, 128, 4, -8);
foe('wellfish', 0, 142, -8, 180, 'wellfish');
path([drains.out(0, 0, 0, 'w'), [-50, 69, -8], [-50, 24, -12], [-32, 24, -12]], 'dirt', 4, ['sprout', 'husk']);

// ───────── The catacombs (under the graveyard): where the keepers put what the houses threw away ─────────
const tombs = quarter(-30, -30, -18, 5, 5, 2, 'stone', 'dark', 41, [[0, 4, 1], [4, 0, 1], [2, 0, 0]],
  [...many('husk', 4), ...many('draft', 4), ...many('walker', 4), ...many('kneeler', 3), ...many('shell', 3), ...many('sprout', 3), 'mirror', 'halfidol'], ['ring-moth'], 'stone');
tombs.out(0, 4, 1, 'w');
path([[12, -22, 0], [12, -45, 0], [40, -45, -6], [40, -24, -12], tombs.out(4, 0, 1, 'e')], 'stone');
room(42, -51, 54, -39, -6, 'stone'); gapZ(42, -45, 4, -6); grave(49, -6, -45, 270);
// Deeper still: the long stair into the ice.
path([tombs.out(2, 0, 0, 's'), [0, -60, -18], [-30, -60, -30], [-30, -94, -40]], 'ice', 4, ['walker', 'walker', 'iced']);

// ───────── The city asleep in the ice (deepest) ─────────
const city = quarter(-72, -144, -40, 6, 4, 2, 'ice', 'icewall', 53, [[3, 3, 0], [5, 1, 0], [0, 2, 0], [1, 0, 0]],
  [...many('walker', 12), ...many('iced', 6), ...many('giant', 3), 'watch', 'watch', 'early', 'early'], ['fur', 'ring-stone'], 'pod');
city.out(3, 3, 0, 'n');
room(0, -138, 24, -114, -40, 'ice', 'icewall'); city.out(5, 1, 0, 'e'); grave(5, -40, -118, 90);
NPCS.push({ key: 'watchman', x: 20.5, y: -40, z: -134.5, face: 315 });
room(-104, -130, -72, -98, -40, 'ice', 'dark'); city.out(0, 2, 0, 'w');
foe('dreamgiant', -90, -114, -40, 90, 'dreamgiant', yard(-104, -130, -72, -98, -40, [gapZ(-72, -114, 4, -40), gapX(-88, -130, 4, -40)]));
path([[-88, -132, -40], [-88, -150, -40], [-88, -171, -46]], 'ice');
room(-102, -156, -90, -144, -40, 'ice', 'icewall'); gapZ(-90, -150, 4, -40); grave(-97, -40, -150, 90);
room(-112, -213, -64, -173, -46, 'lake', 'dark');
foe('under', -88, -196, -46, 0, 'under', yard(-112, -213, -64, -173, -46, [gapX(-88, -173, 4, -46)]));
path([city.out(1, 0, 0, 's'), [-54, -156, -40]], 'ice');
room(-64, -172, -44, -158, -40, 'ice', 'icewall'); gapX(-54, -158, 4, -40);
foe('walker', -60, -165, -40, 0); foe('watch', -50, -168, -40, 0); item('tag-sleep', -61, -40, -170);

// ───────── The manor of one face (west): the court, the house on three storeys, the heir's yard, the hall ─────────
path([[-22, 0, 0], [-71, 0, 0]], 'road', 4, ['servant', 'servant']);
room(-100, -18, -73, 18, 0, 'paving'); gapZ(-73, 0, 4, 0); grave(-77, 0, -14, 270);
NPCS.push({ key: 'heir38', x: -96, y: 0, z: 14, face: 135 });
foe('servant', -88, 8, 0, 90); foe('mirror', -92, -4, 0, 90);
// The alley from the pawn yard: its door opens from the manor's side.
door('alley', gapX(-76, 18, 4, 0), { x: -76, y: 0, z: 16.4 });
gapX(-86, -18, 4, 0); room(-96, -34, -76, -18, 0, 'wood');
foe('draft', -92, -24, 0, 0); foe('draft', -80, -26, 0, 0); foe('draft', -86, -22, 0, 0); foe('tutor', -86, -30, 0, 0); item('tag-name', -93.5, 0, -31.5);
const house = quarter(-148, -18, 0, 4, 3, 3, 'wood', 'wall', 67, [[3, 1, 0], [0, 1, 2]],
  [...many('servant', 9), ...many('draft', 6), ...many('mirror', 4), 'tutor', 'tutor', 'heir36'], [], 'portrait');
house.out(3, 1, 0, 'e');
path([house.out(0, 1, 2, 'w'), [-176, 0, 12]], 'paving', 4, ['mirror']);
room(-205, -14, -178, 14, 12, 'paving', 'dark');
foe('heir39', -192, 0, 12, 90, 'heir39', yard(-205, -14, -178, 14, 12, [gapZ(-178, 0, 4, 12), gapZ(-205, 0, 4, 12), gapX(-191, 14, 4, 12)]));
room(-199, 14, -183, 28, 12, 'wood'); grave(-191, 12, 24, 180); item('livery', -185.5, 12, 26);
path([[-207, 0, 12], [-230, 0, 12], [-230, 41, 6]], 'paving', 4, ['heir36', 'mirror']);
room(-244, -6, -232, 6, 12, 'wood'); gapZ(-232, 0, 4, 12); grave(-239, 12, 0, 90);
room(-250, 43, -210, 83, 6, 'wood', 'dark');
foe('first', -230, 68, 6, 180, 'first', yard(-250, 43, -210, 83, 6, [gapX(-230, 43, 4, 6)]));

// ───────── The grafted wood and the garden that overgrew (east) ─────────
path([[22, 0, 0], [51, 0, 0]], 'road', 4, ['sprout', 'sprout']);
NPCS.push({ key: 'tender', x: 36, y: 0, z: 1.5, face: 200 });
const wood = quarter(53, -30, 0, 6, 5, 1, 'moss', 'hedge', 71, [[0, 2, 0], [5, 2, 0], [2, 0, 0], [3, 4, 0]],
  [...many('sprout', 10), ...many('spore', 5), ...many('gardener', 4), 'sample'], [], 'plant');
wood.out(0, 2, 0, 'w');
path([wood.out(5, 2, 0, 'e'), [151, 0, 0]], 'road', 4, ['gardener']);
room(133, 2, 147, 14, 0, 'dirt', 'hedge'); gapX(140, 2, 4, 0); grave(140, 0, 10, 180);
path([wood.out(2, 0, 0, 's'), [83, -51, 0]], 'dirt');
room(75, -68, 91, -53, 0, 'dirt', 'hedge'); gapX(83, -53, 4, 0); foe('spore', 78, -57, 0, 0); item('bark', 88, 0, -65.5);
// Roots one can climb: from the pit in the wood down into the ice. First climbed from below.
LINKS.push({ key: 'roots', kind: 'ladder', a: { x: 83, y: 0, z: -63 }, b: { x: 20.5, y: -40, z: -117.5 }, from: 'b' });
path([wood.out(3, 4, 0, 'n'), [95, 46, 0]], 'dirt');
room(85, 48, 105, 66, 0, 'dirt', 'hedge'); gapX(95, 48, 4, 0);
foe('sprout', 90, 54); foe('sprout', 100, 54); foe('sample', 95, 60); item('tag-graft', 88, 0, 63.5);
const glass = quarter(153, -18, 0, 4, 3, 2, 'moss', 'glass', 83, [[0, 1, 0], [3, 1, 1]], [...many('sprout', 6), ...many('gardener', 4), ...many('spore', 3), 'sample', 'pollinator', 'pollinator'], [], 'plant');
glass.out(0, 1, 0, 'w');
path([glass.out(3, 1, 1, 'e'), [226, 0, 6]], 'moss', 4, ['gardener']);
room(228, -15, 258, 15, 6, 'moss', 'dark');
foe('rider', 244, 0, 6, 270, 'rider', yard(228, -15, 258, 15, 6, [gapZ(228, 0, 4, 6), gapZ(258, 0, 4, 6), gapX(243, 15, 4, 6)]));
room(235, 15, 251, 29, 6, 'wood', 'glass'); grave(243, 6, 25, 180);
path([[260, 0, 6], [280, 0, 6], [280, -30, 0], [280, -61, -8]], 'dirt', 4, ['pollinator', 'gardener']);
room(282, -36, 294, -24, 0, 'dirt', 'hedge'); gapZ(282, -30, 4, 0); grave(289, 0, -30, 270);
room(262, -98, 298, -63, -8, 'dirt', 'dark');
foe('rootmother', 280, -84, -8, 0, 'rootmother', yard(262, -98, 298, -63, -8, [gapX(280, -63, 4, -8)]));

// ───────── The temple above the clouds (south-west, up the mountain) ─────────
path([[-12, -22, 0], [-12, -60, 8], [-50, -60, 16], [-50, -100, 24], [-90, -100, 32], [-90, -140, 40], [-130, -140, 48]], 'rock', 4,
  ['kneeler', 'kneeler', 'floater', 'kneeler', 'kneeler', 'floater', 'halfidol', 'kneeler', 'floater', 'kneeler', 'halfidol', 'warden']);
room(-160, -152, -132, -128, 48, 'stone', 'pale'); gapZ(-132, -140, 4, 48); grave(-136, 48, -148, 270);
NPCS.push({ key: 'monk', x: -136, y: 48, z: -131, face: 200 });
const cells = quarter(-208, -158, 48, 4, 3, 2, 'stone', 'pale', 97, [[3, 1, 0], [0, 1, 1]], [...many('kneeler', 8), ...many('floater', 4), ...many('halfidol', 3), 'warden', 'fallen'], [], 'idol');
cells.out(3, 1, 0, 'e');
path([cells.out(0, 1, 1, 'w'), [-231, -140, 54]], 'stone');
room(-262, -156, -233, -124, 54, 'stone', 'dark');
foe('hands', -248, -140, 54, 90, 'hands', yard(-262, -156, -233, -124, 54, [gapZ(-233, -140, 4, 54), gapX(-247, -124, 4, 54)]));
path([[-247, -122, 54], [-247, -90, 54], [-214, -90, 60]], 'stone', 4, ['kneeler', 'warden', 'fallen']);
room(-262, -96, -249, -84, 54, 'stone', 'pale'); gapZ(-249, -90, 4, 54); grave(-257, 54, -90, 90); item('tag-ascend', -260, 54, -86);
room(-212, -104, -180, -76, 60, 'stone', 'dark');
foe('seat', -194, -90, 60, 270, 'seat', yard(-212, -104, -180, -76, 60, [gapZ(-212, -90, 4, 60)]));

// ───────── The broken bridge (from the temple's cloister north to the top of the tower) ─────────
path([[-247, -90, 54], [-247, -20, 54]], 'bridge', 4, ['floater', 'kneeler']);
foe('tollman', -247, -30, 54, 180, 'tollman'); item('robe', -247, 54, -20.5);
path([[-247, -10, 50], [-247, 130, 36]], 'bridge', 4, ['noise', 'shell', 'noise', 'shell']);
// Let down from the tower's half of the bridge, it reaches the small room before the hall of the First.
LINKS.push({ key: 'bridge', kind: 'ladder', a: { x: -247, y: 50, z: -9.5 }, b: { x: -242, y: 12, z: -4 }, from: 'a' });

// ───────── The tower in the clouds (north-west): seven storeys, the tracker at its foot, Echo above its top ─────────
room(-229, 136, -202, 164, 0, 'metal', 'dark');
gapX(-215, 136, 4, 0);
foe('tracker', -216, 150, 0, 90, 'tracker', yard(-229, 136, -202, 164, 0, [gapZ(-202, 150, 4, 0), gapZ(-229, 150, 4, 0), { x0: -217, x1: -213, z0: 136 - T, z1: 136 + T, y0: 0, y1: HIGH }]));
const tower = quarter(-265, 132, 0, 3, 3, 7, 'metal', 'frame', 101, [[2, 1, 0], [1, 0, 6], [1, 2, 6]],
  [...many('shell', 14), ...many('noise', 8), ...many('stitched', 5), 'proofreader', 'proofreader', 'admin', 'admin'], ['tag-upload'], 'rack');
tower.out(2, 1, 0, 'e');
tower.out(1, 0, 6, 's');
grave(-247, 36, 137, 0);
path([tower.out(1, 2, 6, 'n'), [-247, 201, 42]], 'metal');
room(-265, 203, -229, 235, 42, 'metal', 'dark');
foe('echo', -247, 224, 42, 180, 'echo', yard(-265, 203, -229, 235, 42, [gapX(-247, 203, 4, 42)]));
LINKS.push({ key: 'towerlift', kind: 'lift', a: { x: -206, y: 0, z: 160 }, b: { x: -244, y: 36, z: 135.5 }, from: 'b' });

// ───────── The archive (under the tower): the originals nobody was allowed to destroy ─────────
path([[-215, 134, 0], [-215, 110, -6], [-247, 110, -6], [-247, 130, -6]], 'wood', 4, ['noise']);
room(-213, 104, -201, 116, -6, 'wood'); gapZ(-213, 110, 4, -6); grave(-206, -6, 110, 270);
const archive = quarter(-265, 132, -12, 3, 3, 2, 'wood', 'wall', 113, [[1, 0, 1], [1, 2, 0]], [...many('noise', 4), ...many('shell', 4), 'stitched', 'proofreader'], ['casing'], 'rack');
archive.out(1, 0, 1, 's');
path([archive.out(1, 2, 0, 'n'), [-247, 186, -12]], 'wood');
room(-259, 188, -235, 210, -12, 'wood', 'dark'); gapX(-247, 188, 4, -12);
foe('crowking', -247, 202, -12, 180, 'crowking');

// ───────── Behind the last gate ─────────
room(-14, 596, 14, 650, 80, 'marble', 'pale');
foe('king', 0, 638, 80, 180, 'king', yard(-14, 596, 14, 650, 80, []));
for (let i = 0; i < 14; i++) prop('column', i % 2 ? -10 : 10, 80, 602 + Math.floor(i / 2) * 7);

// ───────── Cut the openings out of the walls ─────────
function cutAll(): WWall[] {
  const out: WWall[] = [];
  for (const w of raw) {
    if (w.door) { out.push(w); continue; }
    const alongX = w.x1 - w.x0 >= w.z1 - w.z0;
    let pieces: [number, number][] = [alongX ? [w.x0, w.x1] : [w.z0, w.z1]];
    for (const c of cuts) {
      // Only walls that begin at the height of the opening are cut: the storeys above and below stay whole.
      if (w.unseen || Math.abs(c.y0 + 0.5 - w.y0) > 0.3) continue;
      if (c.x1 <= w.x0 || c.x0 >= w.x1 || c.z1 <= w.z0 || c.z0 >= w.z1) continue;
      const [a, b] = alongX ? [c.x0, c.x1] : [c.z0, c.z1];
      pieces = pieces.flatMap(([p, q]): [number, number][] => (b <= p || a >= q ? [[p, q]] : [[p, Math.min(a, q)], [Math.max(b, p), q]]));
    }
    for (const [p, q] of pieces) if (q - p > 0.05) out.push(alongX ? { ...w, x0: p, x1: q } : { ...w, z0: p, z1: q });
  }
  return out;
}

// Foes, graves and things were given by eye: put each on the slab it stands on.
function settle(s: Spot): void {
  let best = -999;
  for (const f of floors) { if (s.x < f.x0 || s.x > f.x1 || s.z < f.z0 || s.z > f.z1) continue; const h = top(f, s.x, s.z); if (h <= s.y + 1.2 && h > best) best = h; }
  if (best > -999) s.y = best;
}
foes.forEach(settle); ITEMS.forEach(settle); graves.forEach(settle); LINKS.forEach((l) => { settle(l.a); settle(l.b); });

export const WALLS: WWall[] = cutAll();
export const FLOORS: WFloor[] = floors;
export const WORLD: Land = { floors, walls: WALLS, graves, foes, yards };
