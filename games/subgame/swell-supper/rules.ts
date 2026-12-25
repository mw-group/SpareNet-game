// The galley as numbers, without a picture: what stands where, what a press of the button does, what the ship's
// lean does to it. One page runs `step` (see link.ts), the others show what it says; `act` runs everywhere, so that
// one's own hands answer at once.

/** One kitchen. The fifteen of them are in content/levels.ts, with what the signs of the map mean. */
export interface Level {
  map: string[];
  /** Dishes (numbers into DISHES). The first guests order them in this order. */
  menu: number[];
  /** Seconds of the round, between two guests (for two cooks), and that a guest waits at least. */
  time: number; pace: number; patience: number;
  plates: number; wash?: boolean; burns?: boolean;
  /** The first dish is taught step by step, and clock and guests wait for it. 'calm': the sea waits too, and so does
   * the helper; later the helper leaves the serving to the player. 'sea': it moves, because the dish needs it. */
  lesson?: 'calm' | 'sea';
  /** Smooth counters have open ends: things fall off, unless somebody stands there with a free hand. */
  open?: boolean;
  /** When the ship leans: first time, how often, how long it stays, and along what. */
  sway: { first: number; every: number; hold: number; axis: 'x' | 'z' | 'both' };
  /** Points for one, two and three stars with two cooks. */
  goal: [number, number, number];
  /** Time of day, for the light. */
  sky: 'day' | 'gold' | 'night' | 'storm';
}

export const DT = 0.05;
export type Food = 'fish' | 'tomato' | 'potato' | 'leek' | 'rice' | 'egg' | 'prawn' | 'noodle';
/** A thing one can hold. `c` is 'fish.raw' and so on, 'plate' or 'dirty'; `has` is what lies on a plate. */
export interface Item { id: number; c: string; has?: string[] }
/** What is on a counter or station. `p` counts the seconds of work or heat it has had. */
export interface Spot { i: Item; p: number }
export interface Order { id: number; dish: number; left: number; full: number }
/** Something that happened, for sounds and sparks: what, at which cell (or cook), and a number or name. */
export interface Event { n: number; what: string; at: number; x?: number | string }
export interface World {
  /** Steps since the start, and seconds that are left. */
  tick: number; left: number;
  /** Seconds that the sea has moved; it waits while the first dish is being taught. */
  sea: number;
  spots: Record<number, Spot>;
  hands: (Item | null)[];
  /** Clean plates in the rack, dirty ones at the return, and the seconds until eaten-from plates come back. */
  rack: number; dirt: number; back: number[];
  orders: Order[]; next: number; count: number; last: number;
  slide: number; barrels: number[];
  score: number; combo: number; served: number; missed: number; lost: number;
  events: Event[]; n: number; ids: number; seed: number;
  /** Over the network: the last press of each cook that is in here. */
  ack: number[];
}
/** Where a cook stands and what is in front of them; `busy` = standing still with a hand free. */
export interface Pose { x: number; z: number; at: number; busy: boolean }

export const CUT: Record<string, string> = Object.fromEntries(['fish', 'tomato', 'potato', 'leek'].map((f) => [f + '.raw', f + '.cut']));
export const POT: Record<string, string> = { 'rice.raw': 'rice.boiled', 'noodle.raw': 'noodle.boiled', 'potato.cut': 'potato.boiled', 'fish.cut': 'fish.boiled', 'prawn.raw': 'prawn.boiled' };
export const PAN: Record<string, string> = { 'egg.raw': 'egg.fried', 'potato.cut': 'potato.fried', 'fish.cut': 'fish.fried', 'prawn.raw': 'prawn.fried' };
/** Seconds of work or heat, and how long a finished thing keeps on the fire. */
export const CHOP = 2.2, WASH = 2.4, BOIL = 9, FRY = 6, KEEP = 16;
/** The dishes of the ship. What lies on the plate is the whole recipe. */
export const DISHES: { name: string; has: string[] }[] = [
  { name: 'sashimi', has: ['fish.cut', 'leek.cut'] },
  { name: 'garden', has: ['leek.cut', 'tomato.cut'] },
  { name: 'bowl', has: ['fish.cut', 'rice.boiled'] },
  { name: 'morning', has: ['egg.fried', 'tomato.cut'] },
  { name: 'harbour', has: ['fish.fried', 'potato.fried'] },
  { name: 'stew', has: ['fish.boiled', 'leek.cut', 'potato.boiled'] },
  { name: 'omelette', has: ['egg.fried', 'rice.boiled', 'tomato.cut'] },
  { name: 'noodles', has: ['leek.cut', 'noodle.boiled', 'prawn.boiled'] },
  { name: 'crispy', has: ['potato.fried', 'prawn.fried', 'tomato.cut'] },
  { name: 'captain', has: ['egg.fried', 'leek.cut', 'noodle.boiled', 'prawn.fried'] },
];
/** Signs of the maps in content/levels.ts that hold a crate of something. */
export const CRATES: Record<string, Food> = { f: 'fish', t: 'tomato', p: 'potato', l: 'leek', r: 'rice', e: 'egg', w: 'prawn', n: 'noodle' };

/** The ship: -1 to 1 along each axis (x: the right side is low, z: the far side is low), and what comes next. */
export interface Lean { x: number; z: number; next: { x: number; z: number }; wait: number }
const TURN = { x: [[1, 0], [-1, 0]], z: [[0, 1], [0, -1]], both: [[1, 0], [0, 1], [-1, 0], [0, -1]] };
const UP = 2.6;
export function lean(l: Level, t: number): Lean {
  const s = l.sway, turn = TURN[s.axis], at = t - s.first, n = Math.max(0, Math.floor(at / s.every)), into = at < 0 ? -1 : at - n * s.every, all = UP * 2 + s.hold;
  const k = into < 0 || into > all ? 0 : Math.min(1, into / UP, (all - into) / UP), e = k * k * (3 - 2 * k), [x, z] = turn[n % turn.length];
  const over = into >= all - UP * 0.6, m = over ? n + 1 : n, [nx, nz] = turn[m % turn.length];
  return { x: x * e, z: z * e, next: { x: nx, z: nz }, wait: Math.max(0, s.first + m * s.every - t) };
}
/** How far it must lean before things begin to move. */
export const SLIP = 0.75;

export class Galley {
  readonly w: number; readonly h: number;
  readonly cells: string[];
  readonly starts: number[] = [];
  readonly recipes: string[][];
  constructor(readonly level: Level, readonly many: number) {
    this.h = level.map.length; this.w = level.map[0].length;
    this.cells = level.map.join('').split('');
    this.cells.forEach((c, i) => { if (c >= '1' && c <= '4') this.starts[+c - 1] = i; });
    this.recipes = level.menu.map((d) => DISHES[d].has);
  }
  sign(i: number): string { return this.cells[i] ?? '#'; }
  floor(i: number): boolean { const c = this.sign(i); return c === '.' || c === 'o' || (c >= '1' && c <= '4'); }
  cell(x: number, z: number): number { const cx = Math.round(x), cz = Math.round(z); return cx < 0 || cz < 0 || cx >= this.w || cz >= this.h ? -1 : cz * this.w + cx; }
  at(i: number): { x: number; z: number } { return { x: i % this.w, z: Math.floor(i / this.w) }; }

  fresh(seed: number): World {
    const w: World = {
      tick: 0, sea: 0, left: this.level.time, spots: {}, hands: [null, null, null, null], rack: this.level.plates, dirt: 0, back: [], orders: [], next: 0.5, count: 0, last: -1,
      slide: 0, barrels: this.cells.flatMap((c, i) => (c === 'o' ? [i] : [])), score: 0, combo: 0, served: 0, missed: 0, lost: 0, events: [], n: 0, ids: 1, ack: [0, 0, 0, 0], seed: (seed % 2147483646) + 1,
    };
    return w;
  }
  /** The first dish of the first kitchens: clock and guests wait until it is served. */
  lesson(w: World): boolean { return !!this.level.lesson && !w.served; }
  private roll(w: World): number { w.seed = (w.seed * 16807) % 2147483647; return w.seed / 2147483647; }
  private tell(w: World, what: string, at: number, x?: number | string): void { w.events.push({ n: ++w.n, what, at, x }); if (w.events.length > 14) w.events.shift(); }

  /** What heat or knife makes of `c` at the station `sign`; nothing if it does not belong there. */
  turns(sign: string, c: string): string | undefined { return sign === 'B' ? CUT[c] : sign === 'O' ? POT[c] : sign === 'A' ? PAN[c] : undefined; }
  time(sign: string): number { return sign === 'O' ? BOIL : sign === 'A' ? FRY : sign === 'B' ? CHOP : WASH; }
  /** Whether something of the menu can still come of a plate with these things. */
  fits(has: string[]): boolean { return new Set(has).size === has.length && this.recipes.some((r) => has.every((c) => r.includes(c))); }
  dish(has: string[]): number { const s = [...has].sort().join(); return this.level.menu.find((d) => DISHES[d].has.join() === s) ?? -1; }

  /** The hand `c` can go onto the free or taken counter `i`? The answer changes `w` when `go` is set. */
  private lay(w: World, i: number, it: Item, go: boolean): string | null {
    const sign = this.sign(i), s = w.spots[i], food = it.c.includes('.');
    if (sign === 'X') { if (go) this.tell(w, 'bin', i); return it.c === 'plate' && it.has!.length ? 'empty' : food ? 'gone' : null; }
    if (sign === 'H') return it.c === 'plate' && w.orders.some((o) => DISHES[o.dish].has.join() === [...it.has!].sort().join()) ? (go && this.serve(w, i, it), 'gone') : null;
    if (sign === 'R') return it.c === 'plate' && !it.has!.length ? (go && w.rack++, 'gone') : null;
    if (s) {
      if (food && s.i.c === 'plate' && this.fits([...s.i.has!, it.c])) { if (go) { s.i.has!.push(it.c); this.tell(w, 'onto', i); } return 'gone'; }
      return null;
    }
    if (sign === 'O' || sign === 'A') { if (!food || !this.turns(sign, it.c)) return null; if (go) { w.spots[i] = { i: it, p: 0 }; this.tell(w, sign === 'O' ? 'boil' : 'fry', i); } return 'put'; }
    if (sign === 'S') { if (it.c !== 'dirty') return null; if (go) { w.spots[i] = { i: it, p: 0 }; this.tell(w, 'dunk', i); } return 'put'; }
    if ('=mdB'.includes(sign)) { if (go) { w.spots[i] = { i: it, p: 0 }; this.tell(w, 'put', i); } return 'put'; }
    return null;
  }
  /** One press of the button by `who` in front of cell `i`. Returns whether anything came of it. */
  act(w: World, who: number, i: number): boolean {
    const it = w.hands[who], sign = this.sign(i), s = w.spots[i];
    const hold = (x: Item | null): true => { w.hands[who] = x; return true; };
    if (i < 0 || this.floor(i) || sign === '#') return false;
    if (it) {
      if (it.c === 'plate' && s && s.i.c.includes('.') && (!'OA'.includes(sign) || s.p >= this.time(sign)) && this.fits([...it.has!, s.i.c])) {
        it.has!.push(s.i.c); delete w.spots[i]; this.tell(w, 'onto', i); return true;
      }
      const r = this.lay(w, i, it, true);
      if (r === null) return false;
      return hold(r === 'empty' ? { ...it, has: [] } : null);
    }
    if (CRATES[sign]) { this.tell(w, 'take', i); return hold({ id: w.ids++, c: CRATES[sign] + '.raw' }); }
    if (sign === 'R') { if (!w.rack) return false; w.rack--; this.tell(w, 'plate', i); return hold({ id: w.ids++, c: 'plate', has: [] }); }
    if (sign === 'D') { if (!w.dirt) return false; w.dirt--; this.tell(w, 'plate', i); return hold({ id: w.ids++, c: 'dirty' }); }
    if (!s || ('OA'.includes(sign) && s.p < this.time(sign))) return false;
    delete w.spots[i];
    this.tell(w, 'take', i);
    return hold(s.i);
  }
  /** Would a press do anything here? */
  can(w: World, who: number, i: number): boolean {
    const it = w.hands[who], sign = this.sign(i), s = w.spots[i];
    if (i < 0 || this.floor(i) || sign === '#') return false;
    if (!it) return !!CRATES[sign] || (sign === 'R' && w.rack > 0) || (sign === 'D' && w.dirt > 0) || (!!s && !('OA'.includes(sign) && s.p < this.time(sign)));
    if (it.c === 'plate' && s && s.i.c.includes('.') && (!'OA'.includes(sign) || s.p >= this.time(sign)) && this.fits([...it.has!, s.i.c])) return true;
    return this.lay(w, i, it, false) !== null;
  }
  private serve(w: World, i: number, it: Item): void {
    const key = [...it.has!].sort().join(), o = w.orders.filter((q) => DISHES[q.dish].has.join() === key).sort((a, b) => a.left - b.left)[0];
    const pay = this.worth(o.dish) + Math.round((o.left / o.full) * 8) + Math.min(4, w.combo) * 3;
    w.combo++; w.served++; w.score += pay;
    w.orders.splice(w.orders.indexOf(o), 1);
    w.back.push(7);
    this.tell(w, 'serve', i, pay);
  }
  worth(dish: number): number { return DISHES[dish].has.reduce((a, c) => a + (c.endsWith('.cut') ? 7 : 11), 6); }

  /** One step of the world. `poses` are the cooks as they stand now (null: nobody there). */
  step(w: World, poses: (Pose | null)[]): void {
    const l = this.level;
    w.tick++;
    const calm = this.lesson(w);
    if (!calm) w.left = Math.max(0, w.left - DT);
    if (!calm || l.lesson === 'sea') w.sea += DT;
    if (w.left <= 0) return;
    // Guests.
    const crowd = [1, 1, 1, 0.74, 0.58][this.many] ?? 1;
    if (!calm || !w.count) w.next -= DT;
    if ((w.next <= 0 && w.orders.length < 5) || (!w.orders.length && w.next > 1.5)) {
      let k = Math.floor(this.roll(w) * l.menu.length);
      if (l.menu[k] === w.last && this.roll(w) < 0.6) k = (k + 1) % l.menu.length;
      // The first guests order the first dishes, so that a new one is met alone.
      if (w.count < l.menu.length && w.count < 3) k = w.count;
      const dish = l.menu[k], full = l.patience + DISHES[dish].has.length * 6;
      w.last = dish; w.count++;
      w.orders.push({ id: w.count, dish, left: full, full });
      w.next = l.pace * crowd * (0.85 + this.roll(w) * 0.3);
      this.tell(w, 'order', -1, dish);
    }
    for (const o of [...w.orders]) {
      if (!calm) o.left -= DT;
      if (o.left <= 0) { w.orders.splice(w.orders.indexOf(o), 1); w.missed++; w.combo = 0; w.score = Math.max(0, w.score - 10); this.tell(w, 'missed', -1, o.dish); }
    }
    w.back = w.back.map((t) => t - DT);
    while (w.back.length && w.back[0] <= 0) { w.back.shift(); if (l.wash) w.dirt++; else w.rack++; this.tell(w, 'back', this.cells.indexOf(l.wash ? 'D' : 'R')); }
    // Fire, knife and water.
    for (const key of Object.keys(w.spots)) {
      const i = +key, s = w.spots[i], sign = this.sign(i), to = this.turns(sign, s.i.c);
      if (sign === 'O' || sign === 'A') {
        const was = s.p; s.p += DT; const t = this.time(sign);
        if (to && s.p >= t) { s.i = { ...s.i, c: to }; s.p = t; this.tell(w, 'done', i); }
        else if (!to && l.burns && !s.i.c.endsWith('burnt')) {
          if (was < t + KEEP - 6 && s.p >= t + KEEP - 6) this.tell(w, 'smoke', i);
          if (s.p >= t + KEEP) { s.i = { ...s.i, c: s.i.c.split('.')[0] + '.burnt' }; w.lost++; this.tell(w, 'burnt', i); }
        }
      } else if ((sign === 'B' && to) || (sign === 'S' && s.i.c === 'dirty')) {
        const hands = poses.filter((p, k) => p && p.busy && p.at === i && !w.hands[k]).length;
        if (hands) {
          const was = s.p; s.p += DT * (hands > 1 ? 1.6 : 1);
          if (Math.floor(was / 0.32) !== Math.floor(s.p / 0.32)) this.tell(w, sign === 'B' ? 'chop' : 'scrub', i);
          if (s.p >= this.time(sign)) { s.p = 0; s.i = sign === 'B' ? { ...s.i, c: to! } : { id: s.i.id, c: 'plate', has: [] }; this.tell(w, sign === 'B' ? 'cut' : 'clean', i); }
        }
      }
    }
    // The sea.
    const now = lean(l, w.sea), sx = Math.abs(now.x) > SLIP ? Math.sign(now.x) : 0, sz = Math.abs(now.z) > SLIP ? Math.sign(now.z) : 0;
    if (!sx && !sz) { w.slide = 0.3; return; }
    w.slide -= DT;
    if (w.slide > 0) return;
    w.slide = 0.55;
    this.slip(w, sx, -sz, poses);
  }
  /** Everything loose goes one cell to the low side (`dx` right, `dz` towards the viewer). */
  private slip(w: World, dx: number, dz: number, poses: (Pose | null)[]): void {
    const by = dx + dz * this.w, order = Object.keys(w.spots).map(Number).sort((a, b) => (b - a) * Math.sign(by));
    for (const i of order) {
      if (this.sign(i) !== '=') continue;
      const s = w.spots[i], j = i + by, sign = this.sign(j);
      // Every other counter has a rim; a smooth one is open to the next in its line and at its ends.
      if (!this.floor(j)) {
        if (sign === '=' ? w.spots[j] : !this.slot(w, j, s.i)) { if (sign === '=' && this.joins(w, j, s.i)) { delete w.spots[i]; this.lay(w, j, s.i, true); } continue; }
        delete w.spots[i];
        if (sign === '=') { w.spots[j] = s; this.tell(w, 'slip', j); } else this.lay(w, j, s.i, true);
        continue;
      }
      if (!this.level.open) continue;
      delete w.spots[i];
      const k = poses.findIndex((p, n) => p && !w.hands[n] && this.cell(p.x, p.z) === j);
      if (k >= 0) { w.hands[k] = s.i; this.tell(w, 'catch', j, k); continue; }
      this.tell(w, 'fall', j, s.i.c);
      w.lost++;
      if (!s.i.c.includes('.')) w.back.push(5);
    }
    const ahead = [...w.barrels].sort((a, b) => (b - a) * Math.sign(by));
    for (const b of ahead) {
      const j = b + by;
      if (!this.floor(j) || w.barrels.includes(j) || poses.some((p) => p && Math.abs(p.x - this.at(j).x) < 0.75 && Math.abs(p.z - this.at(j).z) < 0.75)) continue;
      w.barrels[w.barrels.indexOf(b)] = j;
      this.tell(w, 'roll', j);
    }
  }
  /** A thing sliding against a station goes in where a hand could put it. */
  private slot(w: World, j: number, it: Item): boolean { return this.lay(w, j, it, false) !== null && this.sign(j) !== 'X'; }
  private joins(w: World, j: number, it: Item): boolean { return !!w.spots[j] && w.spots[j].i.c === 'plate' && this.lay(w, j, it, false) !== null; }

  /** Stars of a round. */
  stars(score: number): number { return [0, 1, 2].filter((n) => score >= this.goal(n)).length; }
  goal(n: number): number { const k = [1, 1, 1, 1.1, 1.3][this.many] ?? 1; return Math.round((this.level.goal[n] * k) / 5) * 5; }

  // ───────── Feet ─────────
  /** How fast a cook walks, in cells a second. */
  static readonly SPEED = 3.7;
  static readonly SIZE = 0.31;
  blocked(w: World, i: number): boolean { return i < 0 || !this.floor(i) || w.barrels.includes(i); }
  /** Walks `p` by the stick (z: positive is away from the viewer on the stick, towards row 0). Slides along edges and round corners. */
  walk(w: World, p: { x: number; z: number }, sx: number, sz: number, dt: number, speed = Galley.SPEED): void {
    const n = Math.hypot(sx, sz); if (n < 0.15) return;
    const k = Math.min(1, n) / n, sway = lean(this.level, w.sea), vx = sx * k, vz = -sz * k;
    const pull = 1 + 0.22 * (vx * sway.x - vz * sway.z), d = speed * pull * dt;
    this.shift(w, p, vx * d, 0); this.shift(w, p, 0, vz * d);
  }
  private free(w: World, x: number, z: number, own: number): boolean {
    const r = Galley.SIZE;
    for (const [dx, dz] of [[-r, -r], [r, -r], [-r, r], [r, r]]) { const c = this.cell(x + dx, z + dz); if (c !== own && this.blocked(w, c)) return false; }
    return true;
  }
  private shift(w: World, p: { x: number; z: number }, dx: number, dz: number): void {
    const own = this.cell(p.x, p.z);
    if (this.free(w, p.x + dx, p.z + dz, own)) { p.x += dx; p.z += dz; return; }
    // Blocked by a corner only: ease towards the middle of the way.
    const cx = Math.round(p.x), cz = Math.round(p.z), step = Math.abs(dx || dz) * 0.8;
    if (dx) { const c = this.cell(p.x + Math.sign(dx) * 0.7, cz); if (!this.blocked(w, c) && Math.abs(p.z - cz) > 0.02) p.z += Math.sign(cz - p.z) * Math.min(step, Math.abs(cz - p.z)); }
    else { const c = this.cell(cx, p.z + Math.sign(dz) * 0.7); if (!this.blocked(w, c) && Math.abs(p.x - cx) > 0.02) p.x += Math.sign(cx - p.x) * Math.min(step, Math.abs(cx - p.x)); }
  }
  /** The counter a cook at x, z looking towards (dx, dz in map directions) has in front, or -1. */
  aim(x: number, z: number, dx: number, dz: number): number {
    let best = -1, most = 0.35;
    const cx = Math.round(x), cz = Math.round(z);
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
      if (!i && !j) continue;
      const c = this.cell(cx + i, cz + j); if (c < 0 || this.floor(c) || this.sign(c) === '#') continue;
      const vx = cx + i - x, vz = cz + j - z, d = Math.hypot(vx, vz); if (d > 1.32) continue;
      const v = (vx * dx + vz * dz) / d - (d - 0.7) * 0.5 - (i && j ? 0.3 : 0);
      if (v > most) { most = v; best = c; }
    }
    return best;
  }
}
