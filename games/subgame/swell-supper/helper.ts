// The computer's cook. It looks at the guests, sees what is missing, and does the next useful step within its reach:
// what has to go to a room it cannot enter it lays where the others, or the lean of the ship, can take it on.
import { DISHES, CRATES, CUT, DT, Galley, type Item, type Pose, type World } from './rules';

export interface Aim { cell: number; key: string; work?: boolean; aside?: boolean }
/** Another cook; `person` is seat + 1 if a player moves it. */
export interface Other { pose: Pose; goal: string | null; person?: number }
interface Want { cells: number[]; rest?: boolean }
interface Need { crate: string; first: string }
interface Plan { food: Map<number, { c: string; plate: Item | null }>; plates: Map<number, number>; needs: Need[]; bare: number }

/** What the map says once and for all: rooms, what they touch, and which counters lead from one to another. */
export class Rooms {
  readonly of: number[];
  readonly touch: Set<number>[] = [];
  /** The rooms that can take a thing from this cell, now or after it slid along. */
  readonly near: Set<number>[];
  readonly reach: Set<number>[];
  /** Rooms to pass until the mats where plates are put together. */
  readonly docks: number[];
  constructor(readonly g: Galley) {
    const n = g.cells.length;
    this.of = Array(n).fill(-1);
    for (let i = 0; i < n; i++) if (g.floor(i) && this.of[i] < 0) {
      const room = this.touch.length, all = [i]; this.touch.push(new Set()); this.of[i] = room;
      for (const c of all) for (const d of this.around(c)) if (g.floor(d)) { if (this.of[d] < 0) { this.of[d] = room; all.push(d); } } else this.touch[room].add(d);
    }
    this.near = g.cells.map((_, i) => new Set(this.touch.flatMap((t, r) => (t.has(i) ? [r] : []))));
    this.reach = g.cells.map((_, i) => {
      const out = new Set(this.near[i]), { axis } = g.level.sway;
      if (g.sign(i) === '=') for (const by of [...(axis !== 'z' ? [1, -1] : []), ...(axis !== 'x' ? [g.w, -g.w] : [])]) for (let j = i + by; g.sign(j) === '='; j += by) this.near[j].forEach((r) => out.add(r));
      return out;
    });
    this.docks = this.far(g.cells.flatMap((c, i) => (c === 'd' ? [i] : [])));
  }
  around(i: number): number[] { const { w } = this.g, x = i % w; return [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, i - w, i + w].filter((j) => j >= 0 && j < this.g.cells.length); }
  /** Rooms to pass from each room until one touches `cells`. */
  far(cells: number[]): number[] {
    const out = this.touch.map((t): number => (cells.some((c) => t.has(c)) ? 0 : 99));
    for (let go = true; go; ) { go = false; this.reach.forEach((s, i) => { if (!'=md'.includes(this.g.sign(i))) return; const m = Math.min(...[...s].map((r) => out[r])); for (const r of s) if (out[r] > m + 1) { out[r] = m + 1; go = true; } }); }
    return out;
  }
}

export class Helper {
  dx = 0; dz = 1;
  x: number; z: number;
  moving = false;
  private aim: Aim | null = null;
  private wait = 0.6;
  /** Full plates are for the player to carry. */
  humble = false;
  /** Nobody else is doing anything: finish what is in hand and wait. */
  rest = false;
  private stuck = 0;
  private think = 0;
  constructor(readonly g: Galley, readonly rooms: Rooms, readonly who: number, readonly skill = 1, at?: { x: number; z: number }) {
    const s = at ?? g.at(g.starts[who]); this.x = s.x; this.z = s.z;
  }
  get pose(): Pose { return { x: this.x, z: this.z, at: this.g.aim(this.x, this.z, this.dx, this.dz), busy: !this.moving }; }
  get goal(): string | null { return this.aim?.key ?? null; }

  /** One step. `others` are the other cooks; `press` presses the button in front of a cell. */
  update(dt: number, w: World, others: Other[], press: (cell: number) => void): void {
    const { g } = this;
    this.moving = false;
    if ((this.wait -= dt) > 0) return;
    if ((this.think -= dt) <= 0) { this.aim = this.choose(w, others); this.think = 0.35 / this.skill; }
    const a = this.aim;
    if (!a) { this.idle(w, others, dt); return; }
    const step = this.way(w, a.cell);
    if (step === -2) { if ((this.stuck += dt) > 1.5) { this.stuck = 0; this.aim = null; this.think = 0; } return; }
    const me = g.cell(this.x, this.z), to = g.at(step === -1 ? me : step), sx = to.x - this.x, sz = to.z - this.z, d = Math.hypot(sx, sz);
    if (step !== -1 || d > 0.16) {
      const v = Math.min(1, d * 6) / Math.max(d, 0.001);
      g.walk(w, this, sx * v, -sz * v, dt, Galley.SPEED * (0.72 + 0.18 * this.skill));
      this.dx = sx / Math.max(d, 0.001); this.dz = sz / Math.max(d, 0.001); this.moving = true; return;
    }
    const c = g.at(a.cell), l = Math.hypot(c.x - this.x, c.z - this.z); this.dx = (c.x - this.x) / l; this.dz = (c.z - this.z) / l;
    if (a.work) return;
    press(a.cell);
    this.aim = null; this.think = 0; this.wait = 0.28 / this.skill;
  }
  /** Out of the way of the others while there is nothing to do. */
  private idle(w: World, others: { pose: Pose }[], dt: number): void {
    const o = others.find((p) => Math.hypot(p.pose.x - this.x, p.pose.z - this.z) < 0.8); if (!o) return;
    const s = Math.sign(this.x - o.pose.x) || 1; this.g.walk(w, this, s, 0, dt, 1.6); this.moving = true;
  }
  /** The next cell on the way to a place beside `cell`; -1 if there already, -2 if there is no way now. */
  private way(w: World, cell: number): number {
    const { g, rooms } = this, me = g.cell(this.x, this.z), from = new Map<number, number>([[me, -1]]), all = [me];
    for (const c of all) {
      if (rooms.around(c).includes(cell)) { let k = c; if (k === me) return -1; while (from.get(k) !== me) k = from.get(k)!; return k; }
      for (const d of rooms.around(c)) if (!from.has(d) && !g.blocked(w, d)) { from.set(d, c); all.push(d); }
    }
    return -2;
  }
  private steps(w: World, cell: number): number {
    const { g, rooms } = this, me = g.cell(this.x, this.z), far = new Map<number, number>([[me, 0]]), all = [me];
    for (const c of all) { if (rooms.around(c).includes(cell)) return far.get(c)!; for (const d of rooms.around(c)) if (!far.has(d) && !g.blocked(w, d)) { far.set(d, far.get(c)! + 1); all.push(d); } }
    return 99;
  }

  /** Which thing is for which guest, and what is missing altogether. */
  private plan(w: World): Plan {
    // What is nearest to being served comes first; of two alike the one in a hand, so that nobody lays it down again.
    const { g, rooms } = this, foods: Item[] = [], plates: Item[] = [], off = new Map<number, number>();
    const seen = (i: Item, far: number): void => {
      off.set(i.id, far);
      if (i.c === 'plate') plates.push(i); else if (i.c.includes('.') && !i.c.endsWith('burnt')) foods.push(i);
    };
    for (const k of Object.keys(w.spots).map(Number)) seen(w.spots[k].i, 2 * Math.min(9, ...[...rooms.reach[k]].map((r) => rooms.docks[r])) + ('OAB'.includes(g.sign(k)) ? 0.5 : 1));
    w.hands.forEach((h, k) => h && seen(h, k === this.who ? 2 * rooms.docks[rooms.of[g.cell(this.x, this.z)]] : 0.2));
    const p: Plan = { food: new Map(), plates: new Map(), needs: [], bare: 0 }, used = new Set<number>();
    for (const o of [...w.orders].sort((a, b) => a.left - b.left).slice(0, g.many + 1)) {
      const has = DISHES[o.dish].has, plate = plates.filter((q) => !used.has(q.id) && q.has!.every((c) => has.includes(c))).sort((a, b) => b.has!.length - a.has!.length || off.get(a.id)! - off.get(b.id)!)[0] ?? null;
      if (plate) { used.add(plate.id); p.plates.set(plate.id, o.dish); } else p.bare++;
      for (const c of has) {
        if (plate?.has!.includes(c)) continue;
        const f = foods.filter((q) => !used.has(q.id) && this.steps2(q.c, c) < 9).sort((a, b) => this.steps2(a.c, c) * 9 + off.get(a.id)! - this.steps2(b.c, c) * 9 - off.get(b.id)!)[0];
        if (f) { used.add(f.id); p.food.set(f.id, { c, plate }); } else { const food = c.split('.')[0], raw = food + '.raw'; p.needs.push({ crate: food, first: this.station(raw, c) }); }
      }
    }
    return p;
  }
  /** The station that brings `c` nearer to `to`. */
  private station(c: string, to: string): string {
    if (to.endsWith('.cut') || (CUT[c] && !to.endsWith('.cut'))) return 'B';
    return to.endsWith('.boiled') ? 'O' : 'A';
  }
  private steps2(c: string, to: string): number {
    if (c === to) return 0;
    if (c.split('.')[0] !== to.split('.')[0]) return 99;
    if (c.endsWith('.raw')) return CUT[c] ? (to.endsWith('.cut') ? 1 : 2) : 1;
    return c.endsWith('.cut') && !to.endsWith('.cut') ? 1 : 99;
  }
  private cellsOf(signs: string): number[] { return this.g.cells.flatMap((c, i) => (signs.includes(c) ? [i] : [])); }
  /** Where a thing should go; null if it may stay or nobody needs it. */
  private want(w: World, it: Item, p: Plan): Want | null {
    const { g } = this, open = (signs: string): number[] => this.cellsOf(signs).filter((i) => !w.spots[i]);
    if (it.c === 'dirty') return { cells: this.cellsOf('S') };
    if (it.c.endsWith('burnt')) return { cells: this.cellsOf('X') };
    if (it.c === 'plate') {
      const d = p.plates.get(it.id);
      if (d !== undefined && it.has!.length === DISHES[d].has.length) return { cells: this.cellsOf('H') };
      const at = Object.keys(w.spots).find((k) => w.spots[+k].i.id === it.id);
      return at && g.sign(+at) === 'd' ? null : { cells: open('d') };
    }
    const f = p.food.get(it.id); if (!f) return null;
    if (f.c !== it.c) return { cells: this.cellsOf(this.station(it.c, f.c)) };
    const at = f.plate && Object.keys(w.spots).find((k) => w.spots[+k].i.id === f.plate!.id);
    if (at && g.sign(+at) === 'd') return { cells: [+at] };
    return { cells: this.cellsOf('d'), rest: true };
  }

  /** What a cook who stands at `at` would best do next, for the arrow of the first dish. */
  advice(w: World, at: { x: number; z: number }, others: Other[]): Aim | null { this.teaches = true; this.x = at.x; this.z = at.z; return (this.aim = this.choose(w, others)); }
  /** A full plate is left to a player who is near and has a hand free, as long as the guest has time. */
  private leave(w: World, i: number, others: Other[]): boolean {
    const it = w.spots[i].i, p = w.orders.find((o) => DISHES[o.dish].has.length === it.has!.length && DISHES[o.dish].has.every((c) => it.has!.includes(c))), c = this.g.at(i);
    const near = !!p && p.left > 14 && others.some((o) => o.person && !w.hands[o.person - 1] && this.rooms.near[i].has(this.rooms.of[this.g.cell(o.pose.x, o.pose.z)]) && Math.hypot(o.pose.x - c.x, o.pose.z - c.z) < 5);
    if (!near) return false;
    if (this.ready.id !== it.id) this.ready = { id: it.id, at: w.tick };
    return w.tick - this.ready.at < 7 / DT;
  }
  private ready = { id: 0, at: 0 };
  /** A player learns it more easily with the plate standing there first. */
  private teaches = false;

  private choose(w: World, others: Other[]): Aim | null {
    const { g, rooms } = this, room = rooms.of[g.cell(this.x, this.z)], mine = [...rooms.touch[room]], it = w.hands[this.who], p = this.plan(w);
    const taken = new Set(others.map((o) => o.goal)), near = (cells: number[]): number | undefined => cells.map((c) => [this.steps(w, c), c]).filter(([d]) => d < 99).sort((a, b) => a[0] - b[0])[0]?.[1];
    const lay = (signs: string): Aim | null => { const c = near(mine.filter((i) => signs.includes(g.sign(i)) && !w.spots[i] && !taken.has('to' + i))); return c === undefined ? null : { cell: c, key: 'to' + c }; };
    if (it) {
      const q = this.want(w, it, p);
      if (!q || !q.cells.length) {
        if (it.c === 'plate' && !it.has!.length) { const r = near(mine.filter((i) => g.sign(i) === 'R')); if (r !== undefined) return { cell: r, key: 'back' }; }
        // Nobody asked for this one.
        const off = lay('m') ?? lay('=') ?? (it.c === 'plate' ? null : this.bin(near, mine));
        return off && { ...off, aside: true };
      }
      const far = rooms.far(q.cells);
      if (far[room] === 0) {
        if (q.rest) return lay('m') ?? lay('=') ?? lay('d');
        const c = near(q.cells.filter((i) => mine.includes(i) && g.can(w, this.who, i) && !taken.has('to' + i)));
        if (c !== undefined) return { cell: c, key: 'to' + c };
        // The place is taken: lay it down near it.
        return lay('m') ?? lay('=');
      }
      const over = mine.filter((i) => !w.spots[i] && '=md'.includes(g.sign(i)) && !taken.has('to' + i) && [...rooms.reach[i]].some((r) => far[r] < far[room]));
      const best = over.map((i) => [this.steps(w, i) + ([...rooms.near[i]].some((r) => far[r] < far[room]) ? 0 : 3) + (g.sign(i) === 'd' ? 4 : 0), i]).sort((a, b) => a[0] - b[0])[0];
      return best ? { cell: best[1], key: 'to' + best[1] } : null;
    }
    if (this.rest) return null;
    // Empty hands: everything useful within reach, the most pressing first.
    const jobs: [number, Aim][] = [], add = (worth: number, cell: number, key: string, work = false): void => { if (!taken.has(key)) { const d = this.steps(w, cell); if (d < 99) jobs.push([worth - d * 1.1, { cell, key, work }]); } };
    for (const i of mine) {
      const s = w.spots[i], sign = g.sign(i);
      if (!s) continue;
      const held = this.steps(w, i) === 0 && this.aim?.cell === i && this.aim.work;
      if (sign === 'B' && CUT[s.i.c]) { add(13 + (p.food.has(s.i.id) ? 4 : 0) + (held ? 6 : 0), i, 'do' + i, true); continue; }
      if (sign === 'S' && s.i.c === 'dirty') { add(w.rack ? 7 : 15 + (held ? 6 : 0), i, 'do' + i, true); continue; }
      if ('OA'.includes(sign) && s.p < g.time(sign)) continue;
      const q = this.want(w, s.i, p), station = 'BOAS'.includes(sign);
      if (!q) {
        // Nobody needs it now, but it must not block a station.
        if (station && (s.i.c !== 'plate' || p.bare)) add(6, i, 'get' + s.i.id);
        else if (sign !== 'd' && s.i.c === 'plate' && !s.i.has!.length && p.bare) add(9, i, 'get' + s.i.id);
        else if (s.i.c.includes('.') && this.crowded(w, mine)) add(5, i, 'get' + s.i.id);
        continue;
      }
      if (!q.cells.length || q.cells.includes(i)) continue;
      if (s.i.c === 'plate' && g.sign(q.cells[0]) === 'H' && (this.humble || this.leave(w, i, others))) continue;
      const far = rooms.far(q.cells), edge = Math.min(...[...rooms.reach[i]].map((r) => far[r]));
      if (far[room] > edge && !station) continue;
      if (q.rest) { if (far[room] === 0 && !station) continue; } else if (far[room] === 0 && !q.cells.some((c) => this.takes(w, s.i, c))) { if (!station) continue; }
      add(s.i.c === 'plate' ? (q.cells.some((c) => g.sign(c) === 'H') ? 24 : 12) : 'OA'.includes(sign) ? 18 : s.i.c === 'dirty' ? 8 : 15, i, 'get' + s.i.id);
    }
    const docks = this.cellsOf('d').filter((i) => !w.spots[i]);
    const loose = [...Object.values(w.spots).map((s) => s.i), ...w.hands].filter((q) => q && q.c === 'plate' && !q.has!.length && !p.plates.has(q.id)).length;
    for (const i of mine) {
      const sign = g.sign(i);
      if (sign === 'R' && w.rack && p.bare > loose && docks.length) add(this.teaches ? 40 : 11, i, 'plate');
      if (sign === 'D' && w.dirt) add(w.rack ? 6 : 14, i, 'dirt');
      const need = CRATES[sign] ? p.needs.findIndex((n) => n.crate === CRATES[sign]) : -1;
      if (need >= 0) {
        const free = this.cellsOf(p.needs[need].first).filter((c) => !w.spots[c]).length - others.filter((o) => o.goal?.startsWith('crate')).length;
        if (free > 0) add(10 - need, i, 'crate' + CRATES[sign]);
      }
    }
    return jobs.sort((a, b) => b[0] - a[0])[0]?.[1] ?? null;
  }
  private takes(w: World, it: Item, c: number): boolean { const s = w.spots[c]; return s ? s.i.c === 'plate' && it.c.includes('.') : true; }
  private crowded(w: World, mine: number[]): boolean { const c = mine.filter((i) => '=m'.includes(this.g.sign(i))); return c.filter((i) => !w.spots[i]).length < 2; }
  private bin(near: (c: number[]) => number | undefined, mine: number[]): Aim | null { const c = near(mine.filter((i) => this.g.sign(i) === 'X')); return c === undefined ? null : { cell: c, key: 'bin' }; }
}
