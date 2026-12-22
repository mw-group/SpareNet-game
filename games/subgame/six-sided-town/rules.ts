// Six-Sided Town, the rules: no pictures, no sound, so make-levels.mjs and check-levels.mjs can play by themselves.
//
// The town is a box of A x B x C blocks. A place is one side of one block at the surface: the block p and the
// normal n, which is "up" for whoever stands there. Walking over an edge keeps the block and changes the
// normal: the way that was ahead becomes "up", and the old "down" becomes the way ahead.

export type V = [number, number, number];
/** Ground: free, a tree, a pond, ice, a button, a gate that a pressed button opens. */
export type Ground = '.' | 't' | 'w' | 'i' | 'p' | 'g';

/**
 * One character per place, the six sides one after another, in the order of `Surface.at`:
 * the grounds above, '@' the postman, 'a' 'b' 'c' parcels, 'A' 'B' 'C' their doorsteps, 'o' a crate of planks.
 */
export interface Level { size: V; map: string }

export const NORMALS: V[] = [[0, 1, 0], [0, 0, -1], [1, 0, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0]];
export const add = (a: V, b: V, k = 1): V => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const minus = (a: V): V => [0 - a[0], 0 - a[1], 0 - a[2]];
const normalAt = (v: V): number => NORMALS.findIndex((n) => n[0] === v[0] && n[1] === v[1] && n[2] === v[2]);

/** All places of a box, and where each of the six ways leads from each place. */
export class Surface {
  readonly at: { p: V; n: V; side: number }[] = [];
  /** next[place * 6 + way] is [place, way] after one step, -1 where the way points out of the ground. */
  readonly to: Int16Array;
  readonly way: Int8Array;

  constructor(size: V) {
    const id = new Map<string, number>(), key = (p: V, n: V): string => p.join() + '/' + n.join();
    const inside = (p: V): boolean => p.every((v, i) => v >= 0 && v < size[i]);
    NORMALS.forEach((n, side) => {
      for (let x = 0; x < size[0]; x++) for (let y = 0; y < size[1]; y++) for (let z = 0; z < size[2]; z++) {
        const p: V = [x, y, z];
        if (inside(add(p, n))) continue;
        id.set(key(p, n), this.at.length);
        this.at.push({ p, n, side });
      }
    });
    this.to = new Int16Array(this.at.length * 6).fill(-1);
    this.way = new Int8Array(this.at.length * 6).fill(-1);
    this.at.forEach(({ p, n }, i) => NORMALS.forEach((d, w) => {
      if (d[0] * n[0] + d[1] * n[1] + d[2] * n[2] !== 0) return;
      const flat = add(p, d), over = !inside(flat);
      this.to[i * 6 + w] = id.get(over ? key(p, d) : key(flat, n))!;
      this.way[i * 6 + w] = over ? normalAt(minus(n)) : w;
    }));
  }
}

/** One thing that moved: the places it went through, one after another, and the way it left each of them. */
export interface Trip { thing: number; path: number[]; ways: number[]; sank: boolean }
export interface Move { from: number; way: number; to: number; pushed: Trip | null }

export interface Thing { kind: 'a' | 'b' | 'c' | 'o'; at: number; /** A crate that has become a bridge. */ sunk: boolean }

export class Town {
  readonly surface: Surface;
  readonly ground: Ground[] = [];
  readonly doors: { kind: 'a' | 'b' | 'c'; at: number }[] = [];
  things: Thing[] = [];
  man = 0;
  steps = 0;
  private past: { man: number; things: Thing[] }[] = [];

  constructor(level: Level) {
    this.surface = new Surface(level.size);
    [...level.map.replace(/ /g, '')].forEach((c, i) => {
      this.ground.push('twipg'.includes(c) ? (c as Ground) : '.');
      if (c === '@') this.man = i;
      if ('abco'.includes(c)) this.things.push({ kind: c as Thing['kind'], at: i, sunk: false });
      if ('ABC'.includes(c)) this.doors.push({ kind: c.toLowerCase() as 'a', at: i });
    });
  }

  thingAt(place: number): number { return this.things.findIndex((t) => t.at === place && !t.sunk); }
  bridged(place: number): boolean { return this.things.some((t) => t.sunk && t.at === place); }
  /** A gate is open while someone or something stands on any button. */
  get open(): boolean { return this.ground.some((g, i) => g === 'p' && (this.man === i || this.thingAt(i) >= 0)); }
  get done(): boolean { return this.doors.every((d) => this.things.some((t) => t.kind === d.kind && t.at === d.at)); }
  home(t: Thing): boolean { return this.doors.some((d) => d.kind === t.kind && d.at === t.at); }

  /** Null when the way is blocked. */
  step(way: number): Move | null {
    const { to, way: turn } = this.surface, from = this.man, next = to[from * 6 + way];
    if (next < 0) return null;
    const open = this.open, blocked = (g: Ground, i: number): boolean => g === 't' || (g === 'g' && !open) || (g === 'w' && !this.bridged(i));
    if (blocked(this.ground[next], next)) return null;
    const k = this.thingAt(next);
    let pushed: Trip | null = null;
    if (k >= 0) {
      const t = this.things[k], path = [next], ways: number[] = [];
      let at = next, w = turn[from * 6 + way], sank = false;
      for (;;) {
        const on = to[at * 6 + w], g = this.ground[on];
        // Only planks go into the water. Parcels stay dry.
        const wet = g === 'w' && !this.bridged(on);
        if (this.thingAt(on) >= 0 || (blocked(g, on) && !(wet && t.kind === 'o'))) break;
        ways.push(w);
        w = turn[at * 6 + w]; at = on;
        path.push(at);
        if (wet) { sank = true; break; }
        if (g !== 'i') break;
      }
      if (path.length === 1) return null;
      pushed = { thing: k, path, ways, sank };
    }
    this.past.push({ man: from, things: this.things.map((t) => ({ ...t })) });
    if (pushed) { const t = this.things[pushed.thing]; t.at = pushed.path[pushed.path.length - 1]; t.sunk = pushed.sank; }
    this.man = next;
    this.steps++;
    return { from, way, to: next, pushed };
  }

  undo(): boolean {
    const last = this.past.pop();
    if (!last) return false;
    this.man = last.man; this.things = last.things; this.steps--;
    return true;
  }
}

/**
 * The fewest steps, found by trying everything (breadth first). Returns the ways walked, or null when there is
 * no answer, or 'much' after `limit` positions.
 */
export function solve(level: Level, limit = 2e6): number[] | null | 'much' {
  const t = new Town(level), { to, way: turn } = t.surface, n = t.surface.at.length, { ground } = t, m = t.things.length;
  const kinds = t.things.map((q) => q.kind), plates = ground.flatMap((g, i) => (g === 'p' ? [i] : []));
  // A position in one number: the postman, then every thing. Things of the same kind are put in order.
  // A sunk crate counts as place + n.
  const base = n * 2, at = new Int16Array(m + 1);
  const pack = (): number => {
    for (let i = 2; i <= m; i++) for (let j = i; j > 1 && kinds[j - 1] === kinds[j - 2] && at[j] < at[j - 1]; j--) { const q = at[j]; at[j] = at[j - 1]; at[j - 1] = q; }
    let k = 0;
    for (let i = m; i >= 0; i--) k = k * base + at[i];
    return k;
  };
  const unpack = (k: number): void => { for (let i = 0; i <= m; i++) { at[i] = k % base; k = Math.floor(k / base); } };
  const thing = (p: number): number => { for (let i = 1; i <= m; i++) if (at[i] === p) return i; return 0; };
  const goal = (): boolean => t.doors.every((d) => { for (let i = 1; i <= m; i++) if (at[i] === d.at && kinds[i - 1] === d.kind) return true; return false; });
  at[0] = t.man;
  t.things.forEach((q, i) => { at[i + 1] = q.at; });
  const seen = new Map<number, number>(), list: number[] = [pack()], came: number[] = [-1], how: number[] = [-1];
  seen.set(list[0], 0);
  for (let head = 0; head < list.length; head++) {
    if (list.length > limit) return 'much';
    for (let way = 0; way < 6; way++) {
      unpack(list[head]);
      const next = to[at[0] * 6 + way];
      if (next < 0) continue;
      const open = plates.some((p) => at[0] === p || thing(p) > 0);
      const blocked = (p: number): boolean => ground[p] === 't' || (ground[p] === 'g' && !open) || (ground[p] === 'w' && !thing(p + n));
      if (blocked(next)) continue;
      const k = thing(next);
      if (k) {
        let a = next, w = turn[at[0] * 6 + way], far = 0, sank = false;
        for (;;) {
          const on = to[a * 6 + w], wet = ground[on] === 'w' && !thing(on + n);
          if (thing(on) || (blocked(on) && !(wet && kinds[k - 1] === 'o'))) break;
          w = turn[a * 6 + w]; a = on; far++;
          // The place itself is free again, but the postman stands there now.
          if (wet) { sank = true; break; }
          if (ground[on] !== 'i') break;
        }
        if (!far) continue;
        at[k] = sank ? a + n : a;
      }
      at[0] = next;
      const key = pack();
      if (seen.has(key)) continue;
      seen.set(key, list.length);
      list.push(key); came.push(head); how.push(way);
      if (k && goal()) {
        const ways: number[] = [];
        for (let i = list.length - 1; i > 0; i = came[i]) ways.push(how[i]);
        return ways.reverse();
      }
    }
  }
  return null;
}
