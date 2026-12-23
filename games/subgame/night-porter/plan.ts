// Seven Keys Till Dawn, the hotel: three storeys drawn with letters, one letter for a square metre, north on top.
// Where two different letters touch there is a wall, unless a way through is listed in WAYS. The storeys lie side by
// side in one world, STOREY metres apart; the lift takes one from one to the next.

export const STOREY = 40;
export const EYE = 1.62;
export const HIGH = 2.9;
export const THICK = 0.2;

const GROUND = [
  '........KKK....OOO........',
  '........KKK.AA.OOO........',
  '........KKK.AA.OOO........',
  '........CCCCCCCCCC........',
  '........CCCCCCCCCC........',
  ...Array<string>(8).fill('SSSSSSSSLLLLLLLLLLDDDDDDDD'),
];
const upper = (hall: string, lift: string, a: string, b: string, n: string, c: string, d: string): string[] => [
  '..........................',
  `............${lift}${lift}............`,
  `............${lift}${lift}............`,
  `..${hall.repeat(22)}..`,
  `..${hall.repeat(22)}..`,
  ...Array<string>(5).fill(`..${a.repeat(5)}${b.repeat(5)}${n}${n}${c.repeat(5)}${d.repeat(5)}..`),
  ...Array<string>(3).fill('..........................'),
];
export const MAPS = [GROUND, upper('E', 'a', '1', '2', 'N', '3', '4'), upper('F', 'b', '5', '6', 'M', '7', 'W')];

/** What the letters are, with their wallpaper and floor. */
export interface Room { name: string; storey: number; wall: string; floor: string; tint?: string }
const room = (name: string, storey: number, wall: string, floor: string, tint?: string): Room => ({ name: name, storey: storey, wall: wall, floor: floor, tint: tint });
export const ROOMS: Record<string, Room> = {
  L: room('lobby', 0, 'w-lobby', 't-tile'), S: room('lounge', 0, 'w-lobby', 't-parquet'), D: room('dining', 0, 'w-dining', 't-parquet'), C: room('hall0', 0, 'w-lobby', 't-carpet'),
  K: room('cloak', 0, 'w-dining', 't-boards'), O: room('office', 0, 'w-room', 't-boards', '#d9e0c8'), A: room('lift', 0, 'w-panel', 't-boards'),
  E: room('hall1', 1, 'w-hall1', 't-red'), a: room('lift', 1, 'w-panel', 't-boards'), N: room('alcove1', 1, 'w-hall1', 't-red'),
  F: room('hall2', 2, 'w-hall2', 't-carpet'), b: room('lift', 2, 'w-panel', 't-boards'), M: room('alcove2', 2, 'w-hall2', 't-carpet'), W: room('linen', 2, 'w-room', 't-boards', '#e2dccb'),
  1: room('room1', 1, 'w-room', 't-boards', '#c9d6ee'), 2: room('room2', 1, 'w-room', 't-boards', '#eec9cd'), 3: room('room3', 1, 'w-room', 't-boards', '#f0dcb8'), 4: room('room4', 1, 'w-room', 't-boards', '#c6e2cc'),
  5: room('room5', 2, 'w-room', 't-boards', '#d3d3d3'), 6: room('room6', 2, 'w-room', 't-boards', '#d6c9ea'), 7: room('room7', 2, 'w-room', 't-boards', '#bfdcdc'),
};
export const GUESTS = ['1', '2', '3', '4', '5', '6', '7'];

export interface Box { x0: number; x1: number; z0: number; z1: number }
/** A way through a wall; the wall runs along x if `along`. x, z is the west or south end of the opening, `a` the room behind it, `b` the one in front. */
export interface Way { storey: number; along: boolean; x: number; z: number; wide: number; kind: 'arch' | 'door' | 'double' | 'gate'; a: string; b: string; id: string }
const way = (storey: number, along: boolean, x: number, z: number, wide: number, kind: Way['kind'], a: string, b: string): Way => ({ storey: storey, along: along, x: storey * STOREY + x, z: z, wide: wide, kind: kind, a: a, b: b, id: kind === 'gate' ? 'gate' + storey : 'door-' + a });
export const WAYS: Way[] = [
  way(0, true, 12, 8, 2, 'arch', 'L', 'C'), way(0, false, 8, 3, 2, 'arch', 'S', 'L'), way(0, false, 18, 3, 2, 'double', 'D', 'L'),
  way(0, true, 9, 10, 1, 'door', 'K', 'C'), way(0, true, 16, 10, 1, 'door', 'O', 'C'), way(0, true, 12, 10, 2, 'gate', 'A', 'C'),
  ...[1, 2].flatMap((s) => {
    const [h, l, a, b, n, c, d] = s === 1 ? ['E', 'a', '1', '2', 'N', '3', '4'] : ['F', 'b', '5', '6', 'M', '7', 'W'];
    return [way(s, true, 4, 8, 1, 'door', a, h), way(s, true, 9, 8, 1, 'door', b, h), way(s, true, 16, 8, 1, 'door', c, h), way(s, true, 21, 8, 1, 'door', d, h), way(s, true, 12, 8, 2, 'arch', n, h), way(s, true, 12, 10, 2, 'gate', l, h)];
  }),
];

/** The letter at a place, '.' outside. */
export function roomAt(x: number, z: number): string {
  const s = Math.floor(x / STOREY), m = MAPS[s];
  if (!m) return '.';
  return m[m.length - 1 - Math.floor(z)]?.[Math.floor(x - s * STOREY)] ?? '.';
}

/** A straight piece of wall between two rooms (or a room and the outside), with the holes cut out. `low` is the room on its south or west side, `high` the one on the north or east. */
export interface Wall { storey: number; along: boolean; x: number; z: number; long: number; low: string; high: string }
export const WALLS: Wall[] = [];
MAPS.forEach((m, s) => {
  const w = m[0].length, h = m.length, at = (x: number, z: number): string => (x < 0 || z < 0 || x >= w || z >= h ? '.' : m[h - 1 - z][x]);
  const hole = (along: boolean, x: number, z: number): boolean => WAYS.some((o) => {
    const ox = o.x - s * STOREY;
    return o.storey === s && o.along === along && (along ? o.z === z && x >= ox && x < ox + o.wide : ox === x && z >= o.z && z < o.z + o.wide);
  });
  for (const along of [true, false]) for (let line = 0; line <= (along ? h : w); line++) {
    let run: Wall | null = null;
    for (let k = 0; k <= (along ? w : h); k++) {
      const [low, high] = along ? [at(k, line - 1), at(k, line)] : [at(line - 1, k), at(line, k)];
      const is = low !== high && !hole(along, along ? k : line, along ? line : k);
      if (run && (!is || run.low !== low || run.high !== high)) { WALLS.push(run); run = null; }
      if (!is) continue;
      if (run) run.long++;
      else run = { storey: s, along: along, x: s * STOREY + (along ? k : line), z: along ? line : k, long: 1, low: low, high: high };
    }
    if (run) WALLS.push(run);
  }
});

/** Furniture that stands still: model, place, turn, and the ground it takes (width along its own x, depth) if one can bump into it. */
export interface Prop { what: string; room: string; x: number; z: number; y: number; ry: number; size?: [number, number] }
export const PROPS: Prop[] = [];
const prop = (r: string, what: string, x: number, z: number, ry = 0, size?: [number, number], y = 0): void => { PROPS.push({ what: what, room: r, x: ROOMS[r].storey * STOREY + x, z: z, ry: ry, size: size, y: y }); };

// ── ground floor ──
prop('L', 'np-desk', 10.2, 5.7, 180, [3, 0.8]); prop('L', 'np-keys', 10.2, 7.88, 180, undefined, 1.72); prop('L', 'np-plant', 8.8, 0.85, 0, [0.6, 0.6]);
prop('L', 'np-sofa', 17.45, 1.7, -90, [1.7, 0.85]); prop('L', 'np-entrance', 13, 0.1);
prop('S', 'np-fire', 0.4, 4, 90, [1.9, 0.55]); prop('S', 'np-table', 2.5, 4, 0, [0.8, 0.8]); prop('S', 'np-sofa', 4.4, 7.4, 180, [1.7, 0.85]); prop('S', 'np-plant', 7.2, 7.2, 40, [0.6, 0.6]); prop('S', 'np-rail', 4.1, 0.3, 0, [0.9, 0.34]);
for (const [x, z] of [[20.5, 2.1], [23.4, 2.1], [20.5, 5], [23.4, 5]]) { prop('D', 'np-dine', x, z, 0, [1.1, 1.1]); prop('D', 'np-diner', x - 0.86, z, 90, [0.46, 0.5]); prop('D', 'np-diner', x + 0.86, z, -90, [0.46, 0.5]); }
prop('D', 'np-side', 25.65, 3.5, -90, [1.8, 0.5]); prop('D', 'np-stool', 22, 6.85, 0, [0.38, 0.38]); prop('D', 'np-easel', 18.7, 6.4, 90, [0.5, 0.5]);
prop('K', 'np-linen', 10.7, 11.6, -90, [1.2, 0.45]); prop('K', 'np-rail', 9.4, 12.75, 180, [0.9, 0.34]);
prop('O', 'np-bed', 15.65, 11.8, 180, [1, 2.05]); prop('O', 'np-rail', 17.75, 11.9, -90, [0.9, 0.34]);
// ── the floors above ──
for (const [hall, nook] of [['E', 'N'], ['F', 'M']]) {
  prop(hall, 'np-rail', 6.6, 9.73, 180, [0.9, 0.34]); prop(hall, 'np-vase', 6.6, 9.73, 180, undefined, 0.8); prop(hall, 'np-rail', 19.4, 9.73, 180, [0.9, 0.34]);
  prop(nook, 'np-plant', 12.5, 7.3, 70, [0.4, 0.4]); prop(nook, 'np-table', 13.5, 4.9, 0, [0.6, 0.6]);
}
for (const x of [20, 21.6]) prop('W', 'np-linen', x, 3.35, 0, [1.2, 0.45]);
prop('W', 'np-linen', 23.6, 5.4, -90, [1.2, 0.45]); prop('W', 'np-cart', 19.6, 6.3, 0, [0.6, 1]);

/** West corner of a guest room and whether it is built the other way round. */
const CORNER: Record<string, [x: number, mirror: boolean]> = { 1: [2, false], 2: [7, true], 3: [14, false], 4: [19, true], 5: [2, false], 6: [7, true], 7: [14, false] };
/** A place in a guest room, counted from the corner by the bed. */
export function inRoom(r: string, x: number, z: number, ry = 0): { x: number; z: number; ry: number } {
  const [x0, m] = CORNER[r], s = ROOMS[r].storey * STOREY;
  return { x: s + x0 + (m ? 5 - x : x), z: 3 + z, ry: m ? -ry : ry };
}
for (const r of GUESTS) {
  const put = (what: string, x: number, z: number, ry: number, size: [number, number]): void => { PROPS.push({ what: what, room: r, ...inRoom(r, x, z, ry), size: size, y: 0 }); };
  put('np-night', 0.36, 2.5, 90, [0.46, 0.4]); put('np-basin', 0.6, 4.62, 180, [0.6, 0.48]);
}

/** The ground a turned thing takes; quarter turns only. */
export function boxOf(x: number, z: number, ry: number, size: [number, number]): Box {
  const q = Math.round(ry / 90) % 2 !== 0, w = (q ? size[1] : size[0]) / 2, d = (q ? size[0] : size[1]) / 2;
  return { x0: x - w, x1: x + w, z0: z - d, z1: z + d };
}
export const WALL_BOXES: Box[] = WALLS.map((w) => (w.along ? { x0: w.x, x1: w.x + w.long, z0: w.z - THICK / 2, z1: w.z + THICK / 2 } : { x0: w.x - THICK / 2, x1: w.x + THICK / 2, z0: w.z, z1: w.z + w.long }));
/** The posts beside the gate of the lift. */
const POSTS: Box[] = WAYS.filter((w) => w.kind === 'gate').flatMap((w) => [0, 1.75].map((x) => ({ x0: w.x + x, x1: w.x + x + 0.25, z0: w.z - 0.1, z1: w.z + 0.1 })));
export const SOLID: Box[] = [...WALL_BOXES, ...POSTS, ...PROPS.filter((p) => p.size).map((p) => boxOf(p.x, p.z, p.ry, p.size!))];
