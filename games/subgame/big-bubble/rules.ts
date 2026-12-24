// Big Bubble, Little Bubble, the water: how bubbles rise, catch up and join, guests that wait, the frog that blows. No pictures here.

export const DEPTH = 12, COLS = 3, BREATH = 0.15, REST = 1;
/** Things for pearls, as bits. */
export const TUBE = 1, FEET = 2, LEAF = 4, BELLY = 8;
export const PRICE: [number, number][] = [[TUBE, 75], [FEET, 110], [LEAF, 170], [BELLY, 200]];

export interface Bubble { id: number; size: number; y: number; /** Seconds it still rests on the leaf; -1 it will not rest, -2 it will at the first cell. */ rest: number; want: number }
export interface Guest { id: number; kind: number; want: number; wait: number; left: number; blown: boolean }
export interface Place { guests: number; sizes: number[]; every: number; wait: number; need: number }
export type News =
  | { type: 'size'; size: number } | { type: 'blow'; col: number; bubble: Bubble } | { type: 'join'; col: number; bubble: Bubble; eaten: Bubble; }
  | { type: 'rest' | 'go'; col: number; bubble: Bubble } | { type: 'pop'; col: number; bubble: Bubble; guest: Guest | null } | { type: 'lift'; col: number; bubble: Bubble; guest: Guest; streak: number }
  | { type: 'come' | 'drift'; col: number; guest: Guest } | { type: 'over' };

export const speed = (size: number): number => 2 * Math.sqrt(size);
export const most = (things: number): number => things & BELLY ? 5 : 4;
/** Seconds after which a breath becomes two, and from then on one more. */
export const FIRST = 0.375;
export const step = (things: number): number => things & TUBE ? 0.32 : 0.25;
export const sizeAt = (t: number, things: number): number => Math.min(most(things), t < FIRST ? 1 : 2 + Math.floor((t - FIRST) / step(things)));
/** How long to hold for a size: the middle of its time. */
export const hold = (size: number, things: number): number => size === 1 ? 0.2 : FIRST + (size - 1.5) * step(things);

/** Who asks for which size: dragonfly, snail, duckling, hedgehog, cat, otter, penguin, racoons, little whale. */
export const WANTS: number[][] = [[1], [2], [3, 4], [4, 5], [5, 6], [6, 7], [7], [8], [8]];

export const PLACES: Place[] = [
  { guests: 8, sizes: [2, 3, 4], every: 7, wait: 16, need: 6 },
  { guests: 10, sizes: [1, 2, 3, 4], every: 5, wait: 14, need: 8 },
  { guests: 12, sizes: [2, 3, 4, 5], every: 4.5, wait: 14, need: 9 },
  { guests: 12, sizes: [4, 5], every: 3, wait: 11, need: 11 },
  { guests: 14, sizes: [3, 4, 5, 6], every: 2.8, wait: 11, need: 12 },
  { guests: 14, sizes: [4, 5, 6], every: 2.6, wait: 10.5, need: 12 },
  { guests: 16, sizes: [3, 5, 6], every: 2.45, wait: 10.5, need: 13 },
  { guests: 16, sizes: [4, 5, 6, 7], every: 2.45, wait: 10.5, need: 14 },
  { guests: 18, sizes: [5, 6, 7], every: 2.4, wait: 10.5, need: 15 },
  { guests: 18, sizes: [4, 6, 7], every: 2.3, wait: 10.5, need: 15 },
  { guests: 20, sizes: [5, 6, 7], every: 2.3, wait: 10.5, need: 17 },
  { guests: 20, sizes: [4, 5, 6, 7, 8], every: 2.6, wait: 11, need: 16 },
  { guests: 22, sizes: [6, 7, 8], every: 2.7, wait: 11.5, need: 18 },
  { guests: 24, sizes: [5, 6, 7, 8], every: 2.5, wait: 11.5, need: 19 },
];
export const reward = (n: number): number => 30 + 5 * n;

/** A row of numbers that is the same for the same seed. */
export function dice(seed: number): () => number { let s = seed >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), s | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/** One evening at one water. `place` null is the long night, seeded by the day. */
export class Water {
  readonly place: Place | null; readonly things: number;
  readonly cols: Bubble[][] = [[], [], []];
  readonly guests: (Guest | null)[] = [null, null, null];
  t = 0; came = 0; lifted = 0; drifted = 0; streak = 0; best = 0; largest = 0; over = false;
  /** The frog: where it sits or lands, seconds until it is there, seconds since it blows (-1 not), breath it still needs. */
  col = 1; from = 1; jump = 0; blow = -1; breath = 0;
  private free = [0, 0, 0]; private due = 0.6; private want = false; private ids = 1; private news: News[] = []; private rnd: () => number; private last = 0; private row: number[] = [];
  constructor(place: Place | null, things: number, seed: number) { this.place = place; this.things = things; this.rnd = dice(seed); }

  get leap(): number { return this.things & FEET ? 0.16 : 0.4; }
  get limit(): number { return this.place ? this.place.guests - this.place.need : 9; }
  /** The next guests, so that all sizes come about equally often and never three times running. */
  private next(): [number, number] {
    const sizes = this.place ? this.place.sizes : [1, 2, 3, 4, 5, 6, 7, 8].filter((q) => q <= 4 + this.came / 8);
    if (!this.row.length) { this.row = [...sizes]; for (let i = this.row.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [this.row[i], this.row[j]] = [this.row[j], this.row[i]]; } if (this.row[this.row.length - 1] === this.last && this.row.length > 1) this.row.unshift(this.row.pop()!); }
    // The very first one asks for three: long enough to feel the breath, no joining.
    const want = this.last = this.came === 0 && this.place === PLACES[0] ? 3 : this.row.pop()!, who = WANTS.map((w, i) => w.includes(want) ? i : -1).filter((i) => i >= 0);
    return [who[Math.floor(this.rnd() * who.length)], want];
  }
  private get every(): number { return this.place ? this.place.every : Math.max(0.9, 4 * 0.94 ** Math.floor(this.came / 8)); }
  private get patience(): number { return this.place ? this.place.wait : Math.max(8.5, 14 - this.came / 24); }

  /** The frog hops under another column. False while it blows. */
  go(col: number): boolean { if (this.blow >= 0 || col === this.col || col < 0 || col >= COLS) return false; this.from = this.col; this.col = col; this.jump = this.leap; return true; }
  /** Key or finger down or up; a press that comes too early waits for the breath. */
  press(on: boolean): void { this.want = on; if (!on && this.blow >= 0) this.release(); }
  /** The size of the breath now, 0 none. */
  get size(): number { return this.blow < 0 ? 0 : sizeAt(this.blow, this.things); }

  private release(): void {
    const size = this.size, g = this.guests[this.col], leaf = !!(this.things & LEAF) && !!g && !g.blown && !this.cols[this.col].length && size > 1 && size < g.want, b: Bubble = { id: this.ids++, size: size, y: 0, rest: leaf ? -2 : -1, want: g ? g.want : 0 };
    if (g) g.blown = true; this.largest = Math.max(this.largest, size);
    this.cols[this.col].push(b); this.news.push({ type: 'blow', col: this.col, bubble: b }); this.blow = -1; this.breath = BREATH;
  }

  step(dt: number): News[] {
    this.news = [];
    if (this.over) return this.news;
    this.t += dt;
    if (this.breath > 0) this.breath -= dt;
    if (this.jump > 0) this.jump -= dt;
    if (this.blow >= 0) { const was = this.size; this.blow += dt; if (this.size !== was) this.news.push({ type: 'size', size: this.size }); }
    else if (this.want && this.breath <= 0 && this.jump <= 0) { this.blow = 0; this.news.push({ type: 'size', size: 1 }); }
    for (let c = 0; c < COLS; c++) this.rise(c, dt);
    // Guests
    this.due -= dt;
    for (let c = 0; c < COLS; c++) { this.free[c] -= dt; const g = this.guests[c]; if (g) { g.left -= dt; if (g.left <= 0) { this.guests[c] = null; this.free[c] = 0.7; this.drifted++; this.streak = 0; this.news.push({ type: 'drift', col: c, guest: g }); } } }
    if (this.due <= 0 && (!this.place || this.came < this.place.guests)) {
      const open = [0, 1, 2].filter((c) => !this.guests[c] && this.free[c] <= 0);
      if (open.length) { const c = open[Math.floor(this.rnd() * open.length)], [kind, want] = this.next(), g: Guest = { id: this.came++, kind: kind, want: want, wait: this.patience, left: this.patience, blown: this.cols[c].length > 0 }; this.guests[c] = g; this.due = Math.max(0, this.due) + this.every; this.news.push({ type: 'come', col: c, guest: g }); }
    }
    if (this.drifted > this.limit || (this.place && this.came >= this.place.guests && this.guests.every((g) => !g))) { this.over = true; this.news.push({ type: 'over' }); }
    return this.news;
  }

  /** Moves one column by dt, from one event to the next, so that nothing jumps over anything whatever the length of a frame. */
  private rise(c: number, dt: number): void {
    const l = this.cols[c];
    for (let guard = 0; dt > 1e-9 && l.length && guard < 200; guard++) {
      let least = dt, what = -1, who = -1;
      const v = l.map((b) => b.rest > 0 ? 0 : speed(b.size));
      l.forEach((b, i) => {
        if (b.rest > 0) { if (b.rest < least) { least = b.rest; what = 1; who = i; } }
        else { const to = b.rest === -2 ? (1 - b.y) / v[i] : (DEPTH - b.y) / v[i]; if (to < least) { least = Math.max(0, to); what = b.rest === -2 ? 2 : 0; who = i; } }
        if (i && v[i] > v[i - 1]) { const to = (l[i - 1].y - b.y) / (v[i] - v[i - 1]); if (to < least) { least = Math.max(0, to); what = 3; who = i; } }
      });
      l.forEach((b, i) => { b.y += v[i] * least; if (b.rest > 0) b.rest -= least; }); dt -= least;
      if (what < 0) return;
      const b = l[who];
      if (what === 1) { b.rest = -1; this.news.push({ type: 'go', col: c, bubble: b }); }
      else if (what === 2) { b.y = 1; b.rest = REST; this.news.push({ type: 'rest', col: c, bubble: b }); }
      else if (what === 3) { const a = l[who - 1]; a.size += b.size; l.splice(who, 1); this.largest = Math.max(this.largest, a.size); this.news.push({ type: 'join', col: c, bubble: a, eaten: b }); if (a.rest > 0 && a.size >= a.want) { a.rest = -1; this.news.push({ type: 'go', col: c, bubble: a }); } if (a.rest === -2 && a.size >= a.want) a.rest = -1; }
      else {
        l.splice(who, 1); const g = this.guests[c];
        if (g && g.want === b.size) { this.guests[c] = null; this.free[c] = 0.7; this.lifted++; this.streak++; this.best = Math.max(this.best, this.streak); this.news.push({ type: 'lift', col: c, bubble: b, guest: g, streak: this.streak }); }
        else { if (g) { this.streak = 0; g.blown = l.length > 0; } this.news.push({ type: 'pop', col: c, bubble: b, guest: g }); }
      }
    }
  }
}

/** The shortest way to a size, first breath first; `safe`: only breaths that hardly go wrong, ones and the largest, though there are more of them. */
export function recipe(want: number, things: number, safe = false): number[] {
  if (safe && want > most(things)) return [...Array.from({ length: want - most(things) }, () => 1), most(things)];
  const leaf = things & LEAF, belly = things & BELLY;
  if (want <= most(things)) return [want];
  if (want === 5) return [1, 4];
  if (want === 6) return belly ? [1, 5] : leaf ? [2, 4] : [1, 1, 4];
  if (want === 7) return leaf ? (belly ? [2, 5] : [3, 4]) : belly ? [1, 1, 5] : [1, 1, 1, 4];
  return leaf && belly ? [3, 5] : belly ? [1, 1, 1, 5] : [1, 1, 1, 1, 4];
}
