// Seven Keys Till Dawn, the hotel: three storeys drawn with letters, one letter for a square metre, north on top.
// Where two different letters touch there is a wall, unless a way through is listed in WAYS. The storeys lie side by
// side in one world, STOREY metres apart; the lift takes one from one to the next.

export const STOREY = 40;
export const EYE = 1.62;
export const HIGH = 2.9;
export const THICK = 0.2;

/** Empty until the house has come from the platform: content/house.ts. */
export const MAPS: string[][] = [];

/** What the letters are, with their wallpaper and floor. */
export interface Room { name: string; storey: number; wall: string; floor: string; tint?: string }
export const ROOMS: Record<string, Room> = {};
export const GUESTS = ['1', '2', '3', '4', '5', '6', '7'];

export interface Box { x0: number; x1: number; z0: number; z1: number }
/** A way through a wall; the wall runs along x if `along`. x, z is the west or south end of the opening, `a` the room behind it, `b` the one in front. */
export interface Way { storey: number; along: boolean; x: number; z: number; wide: number; kind: 'arch' | 'door' | 'double' | 'gate'; a: string; b: string; id: string }
export const WAYS: Way[] = [];

/** The letter at a place, '.' outside. */
export function roomAt(x: number, z: number): string {
  const s = Math.floor(x / STOREY), m = MAPS[s];
  if (!m) return '.';
  return m[m.length - 1 - Math.floor(z)]?.[Math.floor(x - s * STOREY)] ?? '.';
}

/** A straight piece of wall between two rooms (or a room and the outside), with the holes cut out. `low` is the room on its south or west side, `high` the one on the north or east. */
export interface Wall { storey: number; along: boolean; x: number; z: number; long: number; low: string; high: string }
export const WALLS: Wall[] = [];
/** Furniture that stands still: model, place, turn, and the ground it takes (width along its own x, depth) if one can bump into it. */
export interface Prop { what: string; room: string; x: number; z: number; y: number; ry: number; size?: [number, number] }

/** The ground a turned thing takes; quarter turns only. */
export function boxOf(x: number, z: number, ry: number, size: [number, number]): Box {
  const q = Math.round(ry / 90) % 2 !== 0, w = (q ? size[1] : size[0]) / 2, d = (q ? size[0] : size[1]) / 2;
  return { x0: x - w, x1: x + w, z0: z - d, z1: z + d };
}
export const WALL_BOXES: Box[] = [];
export const SOLID: Box[] = [];

/** Lays the plan out: finds the walls, and everything one can bump into. */
export function build(maps: string[][], rooms: Record<string, Room>, ways: Way[], props: Prop[]): void {
  MAPS.push(...maps); Object.assign(ROOMS, rooms); WAYS.push(...ways);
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
  WALL_BOXES.push(...WALLS.map((w) => (w.along ? { x0: w.x, x1: w.x + w.long, z0: w.z - THICK / 2, z1: w.z + THICK / 2 } : { x0: w.x - THICK / 2, x1: w.x + THICK / 2, z0: w.z, z1: w.z + w.long })));
  /** The posts beside the gate of the lift. */
  const posts = WAYS.filter((w) => w.kind === 'gate').flatMap((w) => [0, 1.75].map((x) => ({ x0: w.x + x, x1: w.x + x + 0.25, z0: w.z - 0.1, z1: w.z + 0.1 })));
  SOLID.push(...WALL_BOXES, ...posts, ...props.filter((q) => q.size).map((q) => boxOf(q.x, q.z, q.ry, q.size!)));
}
