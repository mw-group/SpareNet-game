// The whole game without pictures: rooms, walls, the one inside, light, nights, boards.
export interface Plan { /** Paces on the plan, one or two rows; the first lies north of the corridor. */ rows: number[][]; /** Paces it takes away. */ take: 1 | 2; /** Walls it goes in a night. */ move: number; many: number; light: number; boards: number; days: number }
const H = (rows: number[][], take: 1 | 2, many: number, move: number, light: number, boards: number, days: number): Plan => ({ rows, take, many, move, light, boards, days });
export const HOUSES: Plan[] = [
  H([[6, 5, 7]], 2, 1, 1, 18, 2, 4),
  H([[5, 7, 4, 6, 5]], 2, 1, 1, 22, 3, 5),
  H([[6, 5, 7], [8, 4, 6]], 2, 1, 1, 24, 3, 5),
  H([[5, 6, 4, 7], [7, 8, 7]], 2, 1, 1, 24, 3, 4),
  H([[5, 5, 5, 5, 5], [5, 5, 5, 5, 5]], 2, 1, 1, 25, 3, 5),
  H([[4, 5, 4, 5, 3, 5], [6, 6, 7, 7]], 1, 1, 1, 26, 4, 4),
  H([[4, 6, 5, 4, 5, 6], [6, 8, 4, 6, 6]], 2, 1, 2, 26, 4, 4),
  H([[6, 5, 7, 4], [5, 6, 5, 6]], 2, 2, 1, 30, 5, 5),
  H([[3, 8, 4, 3, 6, 4], [7, 7, 7, 7]], 1, 1, 2, 22, 4, 3),
  H([[5, 4, 6, 5, 6, 4], [6, 5, 4, 6, 5, 4]], 2, 2, 1, 30, 6, 6),
  H([[4, 5, 3, 6, 4, 5], [5, 5, 4, 5, 8]], 1, 2, 1, 30, 6, 5),
  H([[5, 6, 5, 4, 6, 4], [7, 5, 6, 8, 4]], 2, 2, 2, 30, 6, 5),
];
/** What wages buy. */
export interface Kit { boards: number; lamp: number; ear: boolean; candle: boolean; tape: boolean }
export const BARE: Kit = { boards: 0, lamp: 0, ear: false, candle: false, tape: false };
export const KNOCK = 15, KNOCK_EAR = 11, NAIL = 4, OPEN = 2, CROSS = 2, PER = 0.7;

export interface Room { id: number; row: number; i: number; wide: number; /** Its walls. */ l: number; r: number; /** Middle, in paces from the left end. */ mid: number; from: number }
/** The house as numbers: rooms, walls, and the ring the walls make. */
export interface Shape { rooms: Room[]; walls: number; /** Walls in order round the house. */ ring: number[]; round: boolean; /** Rooms left and right of each wall, -1 outside. */ side: [number, number][]; rowOf: number[] }
export function shape(p: Plan): Shape {
  const rooms: Room[] = [], side: [number, number][] = [], rowOf: number[] = []; let w = 0;
  p.rows.forEach((row, r) => { let x = 0; row.forEach((wide, i) => { rooms.push({ id: rooms.length, row: r, i, wide, l: w + i, r: w + i + 1, mid: x + wide / 2, from: x }); x += wide; }); const first = rooms.length - row.length; for (let i = 0; i <= row.length; i++) { side.push([i ? first + i - 1 : -1, i < row.length ? first + i : -1]); rowOf.push(r); } w += row.length + 1; });
  const n = p.rows[0].length + 1, ring: number[] = []; for (let i = 0; i < n; i++) ring.push(i); for (let i = w - 1; i >= n; i--) ring.push(i);
  return { rooms, walls: w, ring, round: p.rows.length === 2, side, rowOf };
}
/** Boards on a wall: bit 1 from the room at its left, bit 2 from the room at its right. */
export type Boards = number[];
export const shutBits = (s: Shape, w: number): number => (s.side[w][0] >= 0 ? 1 : 0) | (s.side[w][1] >= 0 ? 2 : 0);
export const sealed = (s: Shape, b: Boards, w: number): boolean => b[w] === shutBits(s, w);

/** Where the one inside goes in one night: towards the room, by the nearer side, round the other way when boards are in the way. */
export function goes(s: Shape, b: Boards, at: number, room: number, far: number, others: number[] = []): number {
  if (sealed(s, b, at) || room < 0) return at; const r = s.rooms[room], n = s.ring.length, here = s.ring.indexOf(at), goal = (w: number): boolean => w === r.l || w === r.r; if (goal(at)) return at;
  const way = (d: number): number[] | null => { const out: number[] = []; for (let k = 1; k < n; k++) { let i = here + d * k; if (s.round) i = (i + n) % n; else if (i < 0 || i >= n) return null; const w = s.ring[i]; if (b[w]) return null; out.push(w); if (goal(w)) return out; } return null; };
  // Left in its own row: down the ring in the north row, up the ring in the south row.
  const left = s.rowOf[at] === 0 ? -1 : 1, a = way(left), c = way(-left), go = a && (!c || a.length <= c.length) ? a : c; if (!go) return at;
  let to = at; for (let k = 0; k < Math.min(far, go.length); k++) if (!others.includes(go[k])) to = go[k]; return to;
}
export const lost = (s: Shape, at: number, room: number): boolean => room >= 0 && (at === s.rooms[room].l || at === s.rooms[room].r);
/** Paces of daylight for the way from one room to another; -1 is the front door at the left. */
export function path(s: Shape, from: number, to: number): number { if (from === to) return 0; const b = s.rooms[to], a = from < 0 ? null : s.rooms[from]; return Math.abs((a ? a.mid : 0) - b.mid) * PER + (a && a.row !== b.row ? CROSS : 0); }
export const measureCost = (s: Shape, from: number, room: number, k: Kit): number => Math.ceil(path(s, from, room) + OPEN + s.rooms[room].wide * (k.tape ? 0.8 : 1));
/** The room beside a wall from which one works: the nearer one. */
export const beside = (s: Shape, from: number, wall: number): number => { const [a, b] = s.side[wall]; return a < 0 ? b : b < 0 ? a : path(s, from, a) <= path(s, from, b) ? a : b; };
export const knockCost = (s: Shape, from: number, wall: number, k: Kit): number => Math.ceil(path(s, from, beside(s, from, wall)) + (k.ear ? KNOCK_EAR : KNOCK));
export const nailCost = (s: Shape, from: number, room: number): number => Math.ceil(path(s, from, room) + NAIL);
export const lightOf = (p: Plan, k: Kit): number => p.light + 5 * k.lamp;
export const boardsOf = (p: Plan, k: Kit): number => p.boards + k.boards;
export const pay = (done: number, p: Plan, day: number): number => 30 + 3 * done + 10 * Math.max(0, p.days - day);
/** How much of what it takes falls into the room at the left of its wall. */
export function splits(s: Shape, p: Plan, wall: number): number[] { const [a, b] = s.side[wall]; return a < 0 ? [0] : b < 0 ? [p.take] : p.take === 2 ? [0, 1, 2] : [0, 1]; }
/** Paces that are really there. */
export function real(s: Shape, p: Plan, at: number[], sp: number[], room: number): number { const r = s.rooms[room]; let v = r.wide; at.forEach((w, i) => { if (w === r.r) v -= sp[i]; if (w === r.l) v -= p.take - sp[i]; }); return v; }
/** What one hears lying in a room: from which side, and whether it is close (within two walls). */
export interface Heard { side: 'left' | 'right' | 'across'; near: boolean }
export function hears(s: Shape, at: number, room: number): Heard { const r = s.rooms[room], row = s.rowOf[at]; if (row !== r.row) return { side: 'across', near: Math.abs(wallX(s, at) - r.mid) < 6 }; return at <= r.l ? { side: 'left', near: r.l - at <= 1 } : { side: 'right', near: at - r.r <= 1 }; }
export function wallX(s: Shape, w: number): number { const [a, b] = s.side[w]; return b >= 0 ? s.rooms[b].from : s.rooms[a].from + s.rooms[a].wide; }
export type Rand = () => number;
/** Shares the missing paces out for one day, never leaving a room under one pace. */
export function share(s: Shape, p: Plan, at: number[], rand: Rand): number[] { for (let k = 0; k < 40; k++) { const sp = at.map((w) => { const o = splits(s, p, w); return o[Math.floor(rand() * o.length)]; }); if (s.rooms.every((r) => real(s, p, at, sp, r.id) >= 1)) return sp; } return at.map((w) => splits(s, p, w)[0]); }
export function hide(s: Shape, p: Plan, rand: Rand, not: number[] = []): number[] { const out: number[] = []; while (out.length < p.many) { const w = Math.floor(rand() * s.walls); if (!out.includes(w) && !(not.includes(w) && s.walls > 4)) out.push(w); } return out; }
export function seeded(n: number): Rand { let a = (n * 2654435761 + 12345) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
