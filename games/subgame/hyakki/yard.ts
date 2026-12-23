// The things that stand in the temple yard: where they are, where their feet touch the ground, and how
// the hero and the yokai get around them. Rules only, no pictures.
//
// A thing is solid at its foot, not at its picture, so a figure can walk behind a tall lantern.

export type PropKind = 'stoneLantern' | 'torii' | 'well' | 'jizo' | 'mossrock' | 'stump';
interface PropDef {
  count: number;
  /** Shown size, and how far below the middle of the picture the foot lies. */
  w: number; h: number; foot: number;
  /** Solid circles for the hero: place from the middle and radius. */
  posts: [number, number][];
  /** The same for yokai, when they differ: a yokai cannot pass through a shrine gate. */
  foePosts?: [number, number][];
  /** Yokai walk around this radius. */
  round: number;
}
export const PROPS: Record<PropKind, PropDef> = {
  stoneLantern: { count: 3, w: 108, h: 120, foot: 46, posts: [[0, 25]], round: 28 },
  torii: { count: 1, w: 156, h: 146, foot: 62, posts: [[-47, 12], [46, 12]], foePosts: [[-47, 13], [-24, 13], [0, 13], [24, 13], [46, 13]], round: 64 },
  well: { count: 1, w: 88, h: 84, foot: 18, posts: [[0, 34]], round: 36 },
  jizo: { count: 1, w: 56, h: 72, foot: 24, posts: [[0, 17]], round: 20 },
  mossrock: { count: 3, w: 76, h: 56, foot: 8, posts: [[0, 26]], round: 29 },
  stump: { count: 2, w: 70, h: 60, foot: 10, posts: [[0, 25]], round: 28 },
};

export interface Prop {
  kind: PropKind; def: PropDef;
  /** Middle of the picture, and the height of its foot. */
  x: number; y: number; ground: number;
  /** Seconds it goes on working, seconds until it can be used again, and how many yokai the well has taken. */
  on: number; rest: number; taken: number; tick: number;
  /** Which hero lit it. */
  by: number;
}
/**
 * Things stand in cells of 320 × 300, one to a cell at most, so there is always a way through. The field repeats after
 * COLS × ROWS cells. Two heroes may walk apart, so theirs is larger and holds more of everything.
 */
export interface Field { cols: number; rows: number; first: number; more: Partial<Record<PropKind, number>> }
export const ONE: Field = { cols: 3, rows: 4, first: 7, more: {} };
export const TWO: Field = { cols: 4, rows: 8, first: 17, more: { stoneLantern: 8, torii: 2, well: 2, jizo: 2, mossrock: 8, stump: 6 } };
const CELL_W = 320, CELL_H = 300;

export function layYard(random: { range(a: number, b: number): number; shuffle<T>(list: T[]): T[] }, field = ONE): Prop[] {
  const { cols, rows, first, more } = field;
  const kinds: PropKind[] = [];
  for (const k of Object.keys(PROPS) as PropKind[]) for (let i = 0; i < (more[k] ?? PROPS[k].count); i++) kinds.push(k);
  // The first cell lies just above the start: the first thing the player meets is a lantern.
  const rest = random.shuffle(kinds.slice(1));
  const list: Prop[] = [];
  for (let cell = 0; cell < cols * rows; cell++) {
    const kind = cell === first ? kinds[0] : rest.pop();
    if (!kind) continue;
    const col = cell % cols, row = Math.floor(cell / cols);
    const def = PROPS[kind];
    const x = (col - 1 + (row % 2 ? 0.5 : 0)) * CELL_W + random.range(-46, 46), ground = (row - (rows - 1) / 2) * CELL_H + random.range(-30, 30);
    list.push({ kind, def, x, y: ground + def.foot, ground, on: 0, rest: 0, taken: 0, tick: 0, by: 0 });
  }
  return list;
}

const wrap = (v: number, mid: number, span: number): number => v - Math.round((v - mid) / span) * span;
/** Keeps every thing within half a field of the camera. */
export function placeYard(list: Prop[], cx: number, cy: number, field = ONE): void {
  for (const p of list) { p.x = wrap(p.x, cx, field.cols * CELL_W); p.y = wrap(p.y, cy, field.rows * CELL_H); p.ground = p.y - p.def.foot; }
}

const spot = { x: 0, y: 0 };
/**
 * Moves a foot point out of everything solid. `ux`, `uy` is where it wants to go: whoever walks straight
 * against a thing slides off to the side, so nobody gets stuck. The result is reused by the next call.
 */
export function slide(list: Prop[], x: number, y: number, r: number, ux: number, uy: number, step: number, foe: boolean, skip?: Prop): { x: number; y: number } {
  for (const p of list) {
    if (p === skip || Math.abs(x - p.x) > 110 + r || Math.abs(y - p.ground) > 60 + r) continue;
    for (const [px, pr] of (foe && p.def.foePosts) || p.def.posts) {
      const dx = x - p.x - px, dy = y - p.ground, d = Math.hypot(dx, dy) || 0.01, gap = pr + r;
      if (d >= gap) continue;
      const nx = dx / d, ny = dy / d;
      x += nx * (gap - d); y += ny * (gap - d);
      const into = -(ux * nx + uy * ny);
      if (into > 0.55) {
        // At a gate the yokai go for the nearer end, elsewhere for the side they already lean to.
        const wide = foe && p.def.foePosts;
        const side = wide ? (x < p.x ? -1 : 1) * (-ny > 0 ? 1 : -1) : (ux * -ny + uy * nx >= 0 ? 1 : -1);
        x += -ny * side * step * into; y += nx * side * step * into;
      }
    }
  }
  spot.x = x; spot.y = y;
  return spot;
}

const way = { x: 0, y: 0 };
/** Turns a direction aside in time, so that a yokai walks around a thing instead of against it. */
export function around(list: Prop[], x: number, y: number, r: number, ux: number, uy: number, id: number, skip?: Prop): { x: number; y: number } {
  way.x = ux; way.y = uy;
  for (const p of list) {
    if (p === skip) continue;
    const dx = p.x - x, dy = p.ground - y, clear = p.def.round + r + 4, ahead = dx * ux + dy * uy;
    if (ahead <= 0 || ahead > clear + 60) continue;
    const off = dx * -uy + dy * ux;
    if (Math.abs(off) >= clear) continue;
    const side = Math.abs(off) < 3 ? (id % 2 ? 1 : -1) : off > 0 ? -1 : 1, k = 1.5 * (1 - Math.abs(off) / clear) + 0.25;
    const wx = ux - uy * side * k, wy = uy + ux * side * k, l = Math.hypot(wx, wy);
    way.x = wx / l; way.y = wy / l;
    break;
  }
  return way;
}

/** True where a shot at this place would be stopped. */
export function blocks(p: Prop, x: number, y: number, r: number): boolean {
  if (p.kind === 'jizo') return false;
  for (const [px, pr] of p.def.posts) if (Math.hypot(x - p.x - px, (y - p.ground - 12) * 0.8) < pr + r) return true;
  return false;
}
/** True when something standing at foot height `ground` is hidden behind the thing. */
export const behind = (p: Prop, x: number, ground: number, half: number): boolean => ground > p.ground && Math.abs(x - p.x) < p.def.w / 2 + half && ground - p.ground < p.def.h + 20;
