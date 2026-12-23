// The Last Night of Tallow Hollow, building the place itself out of the plan in maps.ts: floors, walls, ceilings,
// house fronts, furniture and the light of all lamps, which is worked out once when the area begins.
// The plan is cut into squares; everything in one square with the same picture is one model.

import type { Lamp as Light, Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import { CELL, TOUGH, WALL, type Area, type Cell } from './rules';

const SQUARE = 10;
/** How high the houses stand along the streets. */
const FRONT = 6.4;
const DOOR = 3.1;

/** Surroundings of each area. */
export const MOODS: Record<string, { tint: string; sky: { top: string; horizon: string; bottom: string }; fog: { color: string; near: number; far: number }; ambient: number }> = {
  town: { tint: '#b9c6ff', sky: { top: '#0b1230', horizon: '#33476f', bottom: '#1a2440' }, fog: { color: '#25345a', near: 7, far: 46 }, ambient: 0.33 },
  works: { tint: '#bfe0e8', sky: { top: '#0d1626', horizon: '#33505a', bottom: '#17262c' }, fog: { color: '#1c2f36', near: 7, far: 40 }, ambient: 0.33 },
  tower: { tint: '#cfc2ff', sky: { top: '#120e2c', horizon: '#4a3f70', bottom: '#201a3a' }, fog: { color: '#2a2449', near: 7, far: 42 }, ambient: 0.34 },
};

const TILE: Record<string, number> = { 't-cobble': 3, 't-planks': 2.4, 't-stone': 4, 't-tile': 3.2, 't-dirt': 3, 't-iron': 3, 't-concrete': 4, 'w-brick': 2.4, 'w-plaster': 2, 'w-stone': 3, 'w-metal': 2.6, 'w-timber': 2.6, 't-roof': 2.6 };
const GROUND: Record<string, string> = { cobble: 't-cobble', planks: 't-planks', wood: 't-planks', tile: 't-tile', stone: 't-stone', crypt: 't-stone', dirt: 't-dirt', iron: 't-iron', concrete: 't-concrete' };

const under = (c: Cell): boolean => !c.floor.startsWith('out-');
const kind = (c: Cell): string => c.floor.replace('out-', '');

function wallOf(area: Area, c: Cell, x: number, z: number): { image: string; color: string } {
  const k = kind(c);
  if (area.id === 'tower' || k === 'stone' || k === 'crypt') return { image: 'w-stone', color: k === 'crypt' ? '#c4bcd8' : '#ffffff' };
  if (!under(c)) return area.id === 'works' ? { image: 'w-brick', color: '#c9d2d8' } : (Math.floor(x / 7) + Math.floor(z / 9)) % 2 ? { image: 'w-timber', color: '#ffffff' } : { image: 'w-brick', color: '#ffffff' };
  if (k === 'iron' || k === 'concrete') return { image: 'w-metal', color: '#ffffff' };
  return { image: 'w-plaster', color: k === 'tile' ? '#e8f4ff' : '#ffffff' };
}

const PINE = ['#a87848', '#8a5f38', '#b98a58'];
/** The boards of a crate on the ground, flat enough to walk over. */
const WRECK = (r: number): Part[] => ([[0.1, 0.05, 0.95, 12], [-0.3, 0.36, 0.8, 71], [0.38, -0.35, 0.9, -38], [-0.36, -0.3, 1, 28], [0.02, -0.52, 0.6, -8], [0.52, 0.3, 0.55, 84]] as const)
  .map(([x, z, long, turn], i): Part => ({ kind: 'box', at: [x, 0.03 + (i % 3) * 0.035, z], size: [long, 0.04, 0.2], turn: [0, turn + r, (i % 3) * 2 - 2], color: PINE[i % 3] }));
/** A burst barrel: two hoops and some staves in a pool of cold tallow. */
const STAVES = (r: number): Part[] => [
  { kind: 'sphere', at: [0, 0.015, 0], radius: 0.85, scale: [1, 0.04, 0.8], turn: [0, r * 3.6, 0], color: '#b89a62', detail: 8 },
  { kind: 'ring', at: [0.2, 0.05, 0.1], radius: 0.5, thick: 0.03, turn: [4, 0, 3], color: '#59606b', sides: 18 }, { kind: 'ring', at: [-0.35, 0.05, -0.3], radius: 0.46, thick: 0.03, turn: [-3, 0, 4], color: '#4b515c', sides: 18 },
  ...([[0.4, -0.3, 40], [-0.2, 0.45, 105], [-0.5, 0.05, 10], [0.15, -0.55, 150], [0.55, 0.35, 80]] as const).map(([x, z, turn], i): Part => ({ kind: 'box', at: [x, 0.05, z], size: [0.7, 0.04, 0.15], turn: [0, turn + r * 3.6, 0], color: ['#7c4e2c', '#5b3a24', '#4a2f20'][i % 3] })),
];

/** What scene.ts can move or change afterwards. */
export interface Place {
  /** Windows on the walls: the middle of the foot, half the width and the height. */
  windows: { x: number; y: number; z: number; nx: number; nz: number; half: number; high: number }[];
  /** Barrels and crates by their number in area.props, with what is left of them. */
  loose: Map<number, { whole: Thing; rest: Thing }>;
  /** What stands still, with the cells it belongs to (the first and how many each way); a flat picture also with the way it looks. */
  still: { thing: Thing; x: number; z: number; size: number; face?: { x: number; z: number; nx: number; nz: number } }[];
  /** Lanterns and the bell, by the same number. */
  hung: Map<number, Thing>;
}

export function buildPlace(stage: Stage3D, area: Area): Place {
  const place: Place = { windows: [], loose: new Map(), still: [], hung: new Map() };
  const { w, h } = area, at = (x: number, z: number): Cell | null => (x < 0 || z < 0 || x >= w || z >= h ? null : area.cells[z * w + x]);
  /** Not rock: a floor, furniture or a door. */
  const open = (x: number, z: number): boolean => !!at(x, z)?.floor;
  const door = (x: number, z: number): boolean => area.doors.some((d) => d.x === x && d.z === z);
  const heaps = new Map<string, { image: string; cx: number; cz: number; parts: Part[] }>();
  const put = (image: string, x: number, z: number, part: Part): void => {
    const cx = Math.floor(x / SQUARE), cz = Math.floor(z / SQUARE), key = `${image}|${cx}|${cz}`;
    const heap = heaps.get(key) ?? { image: image, cx: cx, cz: cz, parts: [] };
    heap.parts.push(part); heaps.set(key, heap);
  };
  /** Pictures hung on walls: name, middle of the foot, and the direction the wall looks. */
  const hang = (name: string, x: number, y: number, z: number, nx: number, nz: number): void => {
    const thing = stage.add(name, { x: x + nx * 0.07, y: y, z: z + nz * 0.07, ry: nx ? 90 : 0 });
    place.still.push({ thing: thing, x: Math.floor((x + nx) / CELL), z: Math.floor((z + nz) / CELL), size: 1, face: { x: x, z: z, nx: nx, nz: nz } });
    if (name.startsWith('window')) place.windows.push({ x: x, y: y, z: z, nx: nx, nz: nz, half: name === 'window-church' ? 0.4 : 0.55, high: name === 'window-church' ? 2.4 : 1.8 });
  };
  /** The lamps whose light reaches a stretch of ground, seen from a point. */
  const lampsAt = (x0: number, z0: number, x1: number, z1: number, ox = 0, oz = 0): Light[] => area.lamps.filter((l) => l.x > x0 - l.radius && l.x < x1 + l.radius && l.z > z0 - l.radius && l.z < z1 + l.radius)
    .map((l) => ({ at: [l.x - ox, l.y, l.z - oz], color: '#' + l.color.map((v) => Math.round(v * 255).toString(16).padStart(2, '0')).join(''), radius: l.radius, power: 1.35 }));

  // Floors and ceilings in strips from west to east.
  for (let z = 0; z < h; z++) for (let x = 0; x < w; x++) {
    const c = at(x, z)!;
    if (!c.floor) continue;
    let n = 1;
    while (x + n < w && at(x + n, z)!.floor === c.floor && Math.floor((x + n) / SQUARE) === Math.floor(x / SQUARE)) n++;
    const mx = (x + n / 2) * CELL, mz = (z + 0.5) * CELL;
    put(GROUND[kind(c)], x, z, { kind: 'box', at: [mx, -0.1, mz], size: [n * CELL, 0.2, CELL], color: '#ffffff' });
    if (under(c)) put('t-roof', x, z, { kind: 'box', at: [mx, WALL + 0.1, mz], size: [n * CELL, 0.2, CELL], color: '#b8b0b8' });
    x += n - 1;
  }

  // Walls: one thin slab for every stretch of rock that looks into the same kind of room.
  const sides: [number, number][] = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  for (const [dx, dz] of sides) {
    const alongX = dz !== 0, outer = alongX ? h : w, inner = alongX ? w : h;
    for (let a = 0; a < outer; a++) for (let b = 0; b < inner; b++) {
      const cell = (k: number): [number, number] => (alongX ? [k, a] : [a, k]);
      const faces = (k: number): Cell | null => { const [x, z] = cell(k); return k < inner && open(x, z) && !open(x + dx, z + dz) ? at(x, z) : null; };
      const c = faces(b);
      if (!c) continue;
      const [x, z] = cell(b), look = wallOf(area, c, x, z), square = (k: number): number => { const [p, q] = cell(k); return Math.floor(p / SQUARE) * 100 + Math.floor(q / SQUARE); };
      let n = 1;
      for (let f = faces(b + n); f && f.floor === c.floor && square(b + n) === square(b) && wallOf(area, f, ...cell(b + n)).image === look.image; f = faces(b + n)) n++;
      const high = under(c) ? WALL : FRONT, mid = (b + n / 2) * CELL;
      // The sides of a doorway stand out a little, or they would lie in one plane with the ends of the walls.
      const back = CELL / 2 + (door(x, z) ? 0.02 : 0.05), px = alongX ? mid : (x + 0.5) * CELL + dx * back, pz = alongX ? (z + 0.5) * CELL + dz * back : mid, long = n * CELL;
      put(look.image, x, z, { kind: 'box', at: [px, high / 2, pz], size: alongX ? [long, high, 0.1] : [0.1, high, long], color: look.color });
      put('', x, z, { kind: 'box', at: [px - dx * 0.08, 0.13, pz - dz * 0.08], size: alongX ? [long, 0.26, 0.12] : [0.12, 0.26, long], color: under(c) ? '#4a3626' : '#5b6370' });
      if (!under(c)) put('', x, z, { kind: 'box', at: [px - dx * 0.2, FRONT + 0.1, pz - dz * 0.2], size: alongX ? [long, 0.34, 0.7] : [0.7, 0.34, long], color: '#3a3448' });
      else put('', x, z, { kind: 'box', at: [px - dx * 0.07, WALL - 0.1, pz - dz * 0.07], size: alongX ? [long, 0.2, 0.12] : [0.12, 0.2, long], color: '#3c2c22' });
      // Windows and pictures in the middle of a cell, never beside a door.
      for (let i = 0; i < n; i++) {
        const [qx, qz] = cell(b + i), r = (qx * 73 + qz * 151 + dx * 31 + dz * 17) % 100, wx = (qx + 0.5) * CELL + dx * (CELL / 2), wz = (qz + 0.5) * CELL + dz * (CELL / 2);
        if (door(qx, qz) || at(qx, qz)!.high > 1.5) continue;
        const lit = r % 3 === 0 ? 'window-lit' : 'window-dark';
        if (!under(c) && area.id !== 'tower') { if ((qx + qz) % 2 === 0) { hang(lit, wx, 1.05, wz, -dx, -dz); hang(r % 5 === 0 ? 'window-lit' : 'window-dark', wx, 3.9, wz, -dx, -dz); } else if (r % 7 === 0) hang('poster-candle', wx, 1.2, wz, -dx, -dz); }
        else if (area.id === 'tower' && kind(c) === 'stone' && (qx + qz) % 3 === 0) hang('window-church', wx, 0.8, wz, -dx, -dz);
        else if (under(c) && ['w-plaster'].includes(look.image) && r % 6 === 0) hang('poster-candle', wx, 1.2, wz, -dx, -dz);
      }
      b += n - 1;
    }
  }

  // Over a door the wall goes on; on the street side up to the roof.
  for (const d of area.doors) {
    const front = d.along ? [at(d.x, d.z - 1)!, at(d.x, d.z + 1)!] : [at(d.x - 1, d.z)!, at(d.x + 1, d.z)!];
    const wx = (d.x + 0.5) * CELL, wz = (d.z + 0.5) * CELL;
    front.forEach((c, i) => {
      const look = wallOf(area, c, d.x, d.z), high = under(c) ? WALL : FRONT, off = (i ? 1 : -1) * (CELL / 2 - 0.05);
      put(look.image, d.x, d.z, { kind: 'box', at: [wx + (d.along ? 0 : off), (high + DOOR) / 2, wz + (d.along ? off : 0)], size: d.along ? [CELL, high - DOOR, 0.1] : [0.1, high - DOOR, CELL], color: look.color });
      if (!under(c)) put('', d.x, d.z, { kind: 'box', at: [wx + (d.along ? 0 : off + Math.sign(off) * 0.25), FRONT + 0.1, wz + (d.along ? off + Math.sign(off) * 0.25 : 0)], size: d.along ? [CELL, 0.34, 0.7] : [0.7, 0.34, CELL], color: '#3a3448' });
    });
  }

  // Furniture comes from Blender and stands in the light like the walls.
  const same = (x: number, z: number, what: string): boolean => at(x, z)?.prop === what;
  area.props.forEach((p, i) => {
    let ox = (p.x + 0.5) * CELL, oz = (p.z + 0.5) * CELL, turn = p.yaw ?? 0, size: [number, number, number] = [1, 1, 1];
    const r = (p.x * 73 + p.z * 151) % 100;
    if (p.what === 'well' || p.what === 'vat') {
      // Four cells in a square are one large basin.
      const [w, e, s, n] = [same(p.x - 1, p.z, p.what), same(p.x + 1, p.z, p.what), same(p.x, p.z - 1, p.what), same(p.x, p.z + 1, p.what)];
      if (w || s) return;
      if (e && n) { ox += CELL / 2; oz += CELL / 2; size = [1.96, 1, 1.96]; }
    }
    // Nothing that somebody put down stands quite straight.
    if (p.what === 'barrel' || p.what === 'tree') turn += r * 3.6;
    if (p.what === 'crate') { turn += (r % 7) - 3; size = [0.94, 1, 0.94]; }
    if (p.what === 'stone' || p.what === 'cart') turn += (r % 15) - 7;
    // The bell and the lanterns hang under the roof, above every head.
    if (p.what === 'bell' || p.what === 'lantern') { place.hung.set(i, stage.add('hang-' + p.what, { x: ox, y: WALL, z: oz })); return; }
    if (p.what in TOUGH) {
      // What breaks stands by itself, in the same light, together with what will be left of it.
      const lamps = lampsAt(ox - 1, oz - 1, ox + 1, oz + 1, ox, oz), add = (name: string, parts: Part[], seen: boolean): Thing => { stage.model(name, parts, { lamps: lamps, cut: 2 }); return stage.add(name, { x: ox, z: oz, visible: seen }); };
      place.loose.set(i, { whole: add('loose' + i, [{ kind: 'glb', name: 'p-' + p.what, turn: [0, turn, 0], scale: size }], true), rest: add('rest' + i, p.what === 'crate' ? WRECK(r) : STAVES(r), false) });
      return;
    }
    put('', p.x, p.z, { kind: 'glb', name: 'p-' + p.what, at: [ox, 0, oz], turn: [0, turn, 0], scale: size });
  });

  let n = 0;
  for (const heap of heaps.values()) {
    const x0 = heap.cx * SQUARE * CELL, z0 = heap.cz * SQUARE * CELL, x1 = x0 + SQUARE * CELL, z1 = z0 + SQUARE * CELL;
    const lamps = lampsAt(x0, z0, x1, z1);
    const name = 'place' + n++;
    stage.model(name, heap.parts, heap.image ? { image: heap.image, tile: TILE[heap.image], lamps: lamps, cut: 1 } : { lamps: lamps, cut: 2 });
    place.still.push({ thing: stage.add(name), x: heap.cx * SQUARE, z: heap.cz * SQUARE, size: SQUARE });
  }
  return place;
}
