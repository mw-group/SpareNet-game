// The whole small world: ground, weather, light, plants, houses and animals. Rules only; view.ts shows it, play.ts lets people touch it.
import { BEASTS, HOMES, likes, PLANT, PLANTS, type Beast, type Offer } from './beings';
import { AIR, BUILT, EARTH, Ground, H, SAND, SNOW, SOLID, STONE, W, WATER } from './ground';

export interface Plant { k: number; x: number; y: number; /** 0 to 1. */ g: number; flip: boolean; size: number; id: number; /** Seconds it has been buried or without anything it can live on. */ bad: number }
export interface Home { k: number; x: number; y: number; id: number; /** Length of a bridge in cells. */ long: number }
export interface Guest { s: number; id: number; x: number; y: number; face: number; pose: number; /** 0 to 1: how much of it can be seen. */ here: number; going: boolean; t: number; wait: number; tx: number; ty: number; vy: number; mode: number; sat: number }
export interface Seed { x: number; y: number; v: number; tree: boolean }
export type News = { what: 'came'; guest: Guest; first: boolean } | { what: 'left'; s: number } | { what: 'sprout'; plant: Plant } | { what: 'lost'; tree: boolean; x: number; y: number };
export type Hour = 0 | 1 | 2 | 3;
export interface Kept { v: 1; ground: string; plants: number[][]; homes: number[][]; guests: number[]; hour: Hour; name: string }

export const MOST_PLANTS = 130, MOST_TREES = 14, MOST_HOMES = 24;

export class Box {
  readonly ground = new Ground();
  plants: Plant[] = []; homes: Home[] = []; guests: Guest[] = []; seeds: Seed[] = [];
  /** Morning, noon, evening, night. */
  hour: Hour = 1;
  sky: 'clear' | 'rain' | 'snow' = 'clear';
  offer: Offer = { pool: 0, wide: 0, deep: 0, grass: 0, damp: 0, earth: 0, dry: 0, shore: 0, snow: 0, flowers: 0, reeds: 0, shade: 0, lily: 0, weed: 0, hardy: 0, trees: 0, kinds: {}, houses: 0, things: {}, night: false };
  /** Species seen so far, in all boxes. */
  readonly known: Set<string>;
  constructor(known: Set<string> = new Set()) { this.known = known; }
  private ids = 1; private news: News[] = []; private clock = { soak: 0, plants: 0, offer: 0, come: 5 }; private ready = BEASTS.map(() => 0); private missed = BEASTS.map(() => 0);
  private seen = new Uint32Array(W * H); private mark = 0; private stack = new Int32Array(W * H);

  take(): News[] { const n = this.news; this.news = []; return n; }
  private rnd(): number { return this.ground.rnd(); }

  // ───────── Time passes ─────────

  update(dt: number): void {
    const { ground: g, clock: c } = this;
    if (this.sky !== 'clear') this.weather(dt);
    if ((c.soak -= dt) <= 0) { c.soak += 0.1; if (c.soak < 0) c.soak = 0; g.soak(this.hour === 3 ? 0.4 : 1); }
    for (let i = this.seeds.length - 1; i >= 0; i--) this.drop(this.seeds[i], i, dt);
    if ((c.plants -= dt) <= 0) { const step = 0.25; c.plants = step; this.grow(step); this.settle(); }
    if ((c.offer -= dt) <= 0) { c.offer = 2; this.look(); this.moods(2); }
    for (let i = this.guests.length - 1; i >= 0; i--) this.live(this.guests[i], dt);
  }
  private fallen = 0;
  private weather(dt: number): void {
    const { ground: g } = this; this.fallen += dt * (this.sky === 'rain' ? 60 : 46);
    while (this.fallen > 1) {
      this.fallen--;
      const x = (this.rnd() * W) | 0;
      if (this.sky === 'snow') { const y = g.top(x); if (y > 16 && !(g.at(x, y) === SNOW && g.at(x, y + 7) === SNOW)) g.set(x, 0, SNOW); continue; }
      // Rain is drawn by the view. Here it wets the ground where it lands and fills hollows.
      const y = g.top(x), i = y * W + x; let s = 0; while (s < H && g.mat[s * W + x] === AIR) s++;
      const flood = this.offer.pool > W * H * 0.2; // rain alone never drowns the box
      if (s < y) { if (!flood && this.rnd() < 0.3 && s > 0) g.set(x, s - 1, WATER); continue; }
      if (y < H && (g.mat[i] === EARTH || g.mat[i] === SAND)) { for (let k = 0; k < 4 && y + k < H; k++) { const j = i + k * W; if (g.mat[j] === EARTH || g.mat[j] === SAND) g.wet[j] = Math.min(20, g.wet[j] + 5); } g.dirty[(y >> 3) * Math.ceil(W / 8) + (x >> 3)] = 1; if (g.wet[i] < 18) continue; }
      if (!flood && y > 0 && this.rnd() < 0.3) g.set(x, y - 1, WATER);
    }
  }

  // ───────── Seeds and plants ─────────

  sow(x: number, y: number, tree: boolean): void { if (this.seeds.length < 60) this.seeds.push({ x, y, v: 0, tree }); }
  private drop(s: Seed, i: number, dt: number): void {
    const { ground: g } = this, x = Math.round(s.x);
    s.v = Math.min(g.at(x, Math.round(s.y)) === WATER ? 12 : 70, s.v + 120 * dt);
    s.y += s.v * dt;
    const y = Math.round(s.y), under = g.at(x, y + 1);
    if (under === AIR || under === WATER) return;
    this.seeds.splice(i, 1);
    if (under !== BUILT && under !== SOLID) this.plant(s.tree ? Math.max(15, Math.min(W - 16, x)) : x, Math.min(H - 1, y + 1), s.tree);
  }
  /** What comes up here is up to the ground. */
  suits(x: number, y: number, tree: boolean): number {
    const { ground: g } = this, m = g.at(x, y), r = this.rnd(); let deep = 0; while (y - 1 - deep >= 0 && g.at(x, y - 1 - deep) === WATER) deep++;
    if (deep >= 3) { if (tree) return -1; return deep <= 34 && r < 0.4 ? PLANT.lily : PLANT.weed; }
    const near = (what: number, far: number): boolean => { for (let d = 1; d <= far; d++) for (const s of [-1, 1]) for (let k = -2; k <= 3; k++) if (g.at(x + s * d, y + k) === what) return true; return false; };
    if (m === SNOW || near(SNOW, 8)) return tree ? PLANT.pine : PLANT.snowdrop;
    if (m === STONE) return tree ? PLANT.pine : PLANT.stonecrop;
    if (m === SAND) return tree ? PLANT.palm : near(WATER, 12) || r < 0.35 ? PLANT.dunegrass : PLANT.cactus;
    if (tree) return near(WATER, 16) ? PLANT.willow : y < H * 0.45 ? (r < 0.5 ? PLANT.pine : PLANT.birch) : [PLANT.apple, PLANT.oak, PLANT.cherry, PLANT.hazel, PLANT.birch][(r * 5) | 0];
    if (near(WATER, 6)) return r < 0.6 ? PLANT.cattail : PLANT.iris;
    let roof = false; for (let k = 4; k < 60 && y - k >= 0 && !roof; k++) { const o = g.at(x, y - k); roof = o !== AIR && o !== WATER; }
    if (!roof) roof = this.plants.some((q) => PLANTS[q.k].sheet === 'trees' && q.g > 0.7 && Math.abs(q.x - x) < 9);
    if (roof) return r < 0.5 ? PLANT.fern : PLANT.mushroom;
    if (g.wet[y * W + x] < 3) return PLANT.heather;
    return [PLANT.poppy, PLANT.daisy, PLANT.cornflower, PLANT.buttercup, PLANT.clover][(r * 5) | 0];
  }
  plant(x: number, y: number, tree: boolean, k = this.suits(x, y, tree)): Plant | null {
    if (k < 0) return null;
    const kind = PLANTS[k], big = kind.sheet === 'trees', all = this.plants.filter((q) => (PLANTS[q.k].sheet === 'trees') === big);
    if (all.length >= (big ? MOST_TREES : MOST_PLANTS) || all.some((q) => Math.abs(q.x - x) < (big ? 14 : k === PLANT.lily ? 12 : 3) && Math.abs(q.y - y) < 14)) return null;
    const q: Plant = { k, x, y, g: 0.02, flip: this.rnd() < 0.5, size: 0.85 + this.rnd() * 0.3, id: this.ids++, bad: 0 };
    this.plants.push(q); this.news.push({ what: 'sprout', plant: q });
    return q;
  }
  private grow(dt: number): void {
    const { ground: g } = this;
    for (let i = this.plants.length - 1; i >= 0; i--) {
      const q = this.plants[i], kind = PLANTS[q.k]; let m = g.at(q.x, q.y);
      if (m === AIR || m === WATER) { let n = 0; while (q.y < H - 1 && n < 3 && (g.at(q.x, q.y) === AIR || g.at(q.x, q.y) === WATER)) { q.y++; n++; } m = g.at(q.x, q.y); }
      // Covered: it works its way up through a thin layer, a thick one takes it.
      let over = 0; while (over < 14 && q.y - 1 - over >= 0) { const o = g.at(q.x, q.y - 1 - over); if (o === AIR || o === WATER) break; over++; }
      const high = kind.high * q.g;
      if (over && (over <= 2 || over < high * 0.45)) q.y -= Math.min(over, 1);
      let deep = 0; while (deep < 60 && g.at(q.x, q.y - 1 - deep) === WATER) deep++;
      const lost = q.y >= H - 1 && (m === AIR || m === WATER) || (over > 2 && over >= high * 0.45) || (kind.group === 'water' ? deep < 2 : deep > Math.max(4, high * 0.6));
      q.bad = lost ? q.bad + dt : Math.max(0, q.bad - dt);
      if (q.bad > 6) { q.g -= dt * 0.25; if (q.g <= 0) { this.plants.splice(i, 1); } continue; }
      const wet = this.damp(q.x, q.y), fits = kind.wet < 0 ? wet < -kind.wet : kind.group === 'water' || wet >= Math.min(3, kind.wet);
      if (q.g < 1 && fits && !lost) q.g = Math.min(1, q.g + (dt / kind.time) * (this.hour === 3 ? 0.6 : 1));
      // Full grown flowers seed themselves now and then, never more than a meadow full.
      if (q.g === 1 && kind.sheet === 'plants' && this.plants.length < 70 && this.rnd() < dt * 0.004) { const s = this.rnd() < 0.5 ? -1 : 1, x = q.x + s * (4 + ((this.rnd() * 8) | 0)); if (x > 1 && x < W - 2) { const y = g.top(x, Math.max(0, q.y - 12)); if (y < H && Math.abs(y - q.y) < 12) this.plant(x, y, false); } }
    }
  }
  /** Moisture the roots find in the first cells. */
  damp(x: number, y: number): number { let w = 0; for (let k = 0; k < 5; k++) for (const s of [-2, 0, 2]) { const j = (y + k) * W + x + s; if (x + s >= 0 && x + s < W && y + k < H) w = Math.max(w, this.ground.mat[j] === WATER || this.ground.mat[j] === SNOW ? 24 : this.ground.wet[j]); } return w; }

  // ───────── Houses, lamps, bridges ─────────

  build(k: number, x: number, y: number, long = 0): Home | null {
    if (this.homes.length >= MOST_HOMES) return null;
    const { ground: g } = this, kind = HOMES[k], h: Home = { k, x: Math.round(x), y: 0, id: this.ids++, long };
    if (kind.group === 'bridge') { h.y = Math.max(20, Math.round(y)); h.long = Math.max(16, Math.min(110, Math.round(long))); h.x = Math.max(h.long / 2 + 1, Math.min(W - h.long / 2 - 1, h.x)); this.body(h, true); this.homes.push(h); return h; }
    const half = kind.body ? kind.body[0] / 2 : 2; h.x = Math.round(Math.max(half + 1, Math.min(W - half - 1, x)));
    // It stands on the highest place under it; the gaps below are filled with pebbles.
    let from = Math.max(0, Math.round(y)); while (from > 0 && g.at(h.x, from) !== AIR && g.at(h.x, from) !== WATER) from--;
    let top = H; for (let q = h.x - half; q < h.x + half; q++) top = Math.min(top, g.top(q, from));
    h.y = top;
    if (top < 24) return null;
    if (kind.body && this.homes.some((o) => HOMES[o.k].body && Math.abs(o.x - h.x) < (HOMES[o.k].body![0] + kind.body![0]) / 2 && Math.abs(o.y - h.y) < 30)) return null;
    for (let q = h.x - half; q < h.x + half; q++) for (let j = top, n = 0; j < H && n < 14 && (g.at(q, j) === AIR || g.at(q, j) === WATER); j++, n++) g.set(q, j, STONE);
    this.body(h, true); this.homes.push(h);
    return h;
  }
  private cells(h: Home): [number, number, number, number] {
    const kind = HOMES[h.k];
    if (kind.group === 'bridge') return [Math.round(h.x - h.long / 2), h.y, Math.round(h.x + h.long / 2), h.y + 1];
    return kind.body ? [h.x - kind.body[0] / 2, h.y - kind.body[1], h.x + kind.body[0] / 2, h.y] : [0, 0, 0, 0];
  }
  private body(h: Home, on: boolean): void {
    const { ground: g } = this, [x0, y0, x1, y1] = this.cells(h);
    for (let y = Math.max(0, y0); y < y1; y++) for (let x = Math.max(0, x0); x < Math.min(W, x1); x++) { const m = g.at(x, y); if (on ? m !== BUILT : m === BUILT) g.set(x, y, on ? BUILT : AIR); }
  }
  /** Houses come down with the ground under them, one cell at a time. */
  private settle(): void {
    const { ground: g } = this;
    for (const h of this.homes) {
      const kind = HOMES[h.k]; if (kind.group === 'bridge' || h.y >= H) continue;
      const half = kind.body ? kind.body[0] / 2 : 2; let held = 0;
      for (let x = h.x - half; x < h.x + half; x++) { const m = g.at(x, h.y); if (m !== AIR && m !== WATER) held++; }
      if (held < half * 0.5) { this.body(h, false); h.y++; this.body(h, true); }
    }
  }
  /** What stands at a place, the nearest first; for the spade. */
  homeAt(x: number, y: number): Home | null {
    return this.homes.find((h) => { const k = HOMES[h.k]; return k.group === 'bridge' ? Math.abs(x - h.x) < h.long / 2 && Math.abs(y - h.y) < 6 : Math.abs(x - h.x) < k.size * 0.35 && y <= h.y && y > h.y - k.size * 0.9; }) ?? null;
  }
  tear(h: Home): void { this.body(h, false); this.homes.splice(this.homes.indexOf(h), 1); }
  /** The spade: ground, plants whose foot it meets, and a thing that was built if it is hit in the middle. */
  dig(x: number, y: number, r: number): number {
    const n = this.ground.dig(x, y, r);
    for (let i = this.plants.length - 1; i >= 0; i--) { const q = this.plants[i], tall = PLANTS[q.k].high * q.g * 0.6; if (Math.abs(q.x - x) <= r && y > q.y - tall - r && y < q.y + r) { this.news.push({ what: 'lost', tree: PLANTS[q.k].sheet === 'trees', x: q.x, y: q.y }); this.plants.splice(i, 1); } }
    return n;
  }

  // ───────── What the box offers ─────────

  look(): void {
    const { ground: g, seen, stack } = this, { mat, wet, grass } = g, mark = ++this.mark;
    const o: Offer = { pool: 0, wide: 0, deep: 0, grass: 0, damp: 0, earth: 0, dry: 0, shore: 0, snow: 0, flowers: 0, reeds: 0, shade: 0, lily: 0, weed: 0, hardy: 0, trees: 0, kinds: {}, houses: 0, things: {}, night: this.hour === 3 };
    for (let s = 0; s < W * H; s++) {
      if (mat[s] === EARTH && wet[s] > 4) o.damp++;
      if (mat[s] !== WATER || seen[s] === mark) continue;
      let n = 0, size = 0, x0 = W, x1 = 0, y0 = H, y1 = 0; stack[n++] = s; seen[s] = mark;
      while (n) {
        const i = stack[--n], x = i % W, y = (i / W) | 0; size++;
        if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
        for (const j of [x > 0 ? i - 1 : -1, x < W - 1 ? i + 1 : -1, y > 0 ? i - W : -1, y < H - 1 ? i + W : -1]) if (j >= 0 && mat[j] === WATER && seen[j] !== mark) { seen[j] = mark; stack[n++] = j; }
      }
      if (size > o.pool) { o.pool = size; o.wide = x1 - x0 + 1; o.deep = y1 - y0 + 1; }
    }
    for (let x = 0; x < W; x++) {
      const y = g.top(x); if (y >= H) continue; const i = y * W + x, wetTop = y > 0 && mat[i - W] === WATER;
      if (grass[i] > 2 && !wetTop) o.grass++;
      if (mat[i] === SNOW) o.snow++;
      if ((mat[i] === SAND && !wetTop) || (mat[i] === STONE && !wetTop)) o.dry++;
      if (mat[i] === SAND && !wetTop && ((x > 0 && mat[g.top(x - 1) * W + x - 1 - W] === WATER) || (x < W - 1 && mat[g.top(x + 1) * W + x + 1 - W] === WATER))) o.shore++;
      let deep = 0; while (y + deep < H && mat[i + deep * W] === EARTH) deep++; if (deep > o.earth) o.earth = deep;
    }
    for (const q of this.plants) {
      if (q.g < 0.6) continue; const k = PLANTS[q.k]; o.kinds[k.id] = (o.kinds[k.id] ?? 0) + 1;
      if (k.group === 'flower') o.flowers++; else if (k.group === 'reed') o.reeds++; else if (k.group === 'shade') o.shade++; else if (k.group === 'tree') o.trees++; else if (k.group === 'dry' && k.id !== 'heather') o.hardy++;
      if (k.id === 'lily') o.lily++; if (k.id === 'weed') o.weed++;
    }
    for (const h of this.homes) { const k = HOMES[h.k]; if (k.group === 'house') o.houses++; o.things[k.id] = (o.things[k.id] ?? 0) + 1; }
    this.offer = o;
  }
  /** Who likes it here comes after a while; who no longer does goes after a longer one. */
  private moods(dt: number): void {
    const { offer: o, ready, missed } = this; this.clock.come -= dt;
    const list: number[] = [];
    BEASTS.forEach((b, s) => {
      const fine = likes(b, o), n = this.guests.filter((a) => a.s === s && !a.going).length;
      ready[s] = fine ? ready[s] + dt : 0; missed[s] = fine ? 0 : missed[s] + dt;
      if (fine && n < b.most && ready[s] >= 4 + n * 22) list.push(s);
      if (n && missed[s] > (b.way === 'glow' ? 2 : 24)) { const a = this.guests.find((q) => q.s === s && !q.going)!; a.going = true; missed[s] = 14; if (n === 1 && b.way !== 'glow') this.news.push({ what: 'left', s }); }
    });
    if (this.clock.come > 0 || !list.length) return;
    // New faces first, so that every few seconds there is something to discover.
    const fresh = list.filter((s) => !this.guests.some((a) => a.s === s)), from = fresh.length ? fresh : list, s = from[(this.rnd() * from.length) | 0];
    if (this.guests.length < 34 && this.arrive(s)) this.clock.come = BEASTS[s].way === 'glow' ? 1 : fresh.length ? 7 : 12;
  }
  private arrive(s: number, quiet = false): boolean {
    const b = BEASTS[s], at = this.place(b); if (!at) return false;
    const a: Guest = { s, id: this.ids++, x: at.x, y: at.y, face: this.rnd() < 0.5 ? -1 : 1, pose: 0, here: 0, going: false, t: 0, wait: 1.5, tx: at.x, ty: at.y, vy: 0, mode: 0, sat: 0 };
    this.guests.push(a); const first = !this.known.has(b.id); this.known.add(b.id);
    if (!quiet) this.news.push({ what: 'came', guest: a, first });
    return true;
  }

  // ───────── Animals ─────────

  /** A place where this kind can be. */
  private place(b: Beast): { x: number; y: number } | null {
    const { ground: g } = this;
    for (let n = 0; n < 60; n++) {
      const x = 6 + ((this.rnd() * (W - 12)) | 0), y = g.top(x), m = g.at(x, y);
      if (b.way === 'swim') { const q = (this.rnd() * H) | 0; if (this.wet(x, q, 3)) return { x, y: q }; continue; }
      if (b.way === 'float') { const q = this.surface(x); if (q >= 0 && y - q > 5 && this.surface(x - 6) >= 0 && this.surface(x + 6) >= 0) return { x, y: q }; continue; }
      if (b.way === 'dig') { const q = y + 9 + ((this.rnd() * 30) | 0); if (this.earthy(x, q, 4)) return { x, y: q }; continue; }
      if (b.way === 'insect' || b.way === 'glow') return { x, y: Math.max(4, y - 14 - this.rnd() * 20) };
      if (b.way === 'bird') { const q = this.perch(); if (q) return q; return null; }
      if (y >= H || y < 14) continue;
      const deep = this.depth(x, y);
      if (b.id === 'penguin' || b.id === 'snowhare' || b.id === 'fox' ? m !== SNOW : b.id === 'lizard' || b.id === 'crab' ? m !== SAND && m !== STONE : m === SNOW) continue;
      if (b.way === 'wade' ? deep < 1 || deep > 6 : deep > 0) continue;
      return { x, y };
    }
    return null;
  }
  private depth(x: number, y: number): number { let d = 0; while (y - 1 - d >= 0 && this.ground.at(x, y - 1 - d) === WATER) d++; return d; }
  private wet(x: number, y: number, r: number): boolean { const { ground: g } = this; return g.at(x, y) === WATER && g.at(x - r, y) === WATER && g.at(x + r, y) === WATER && g.at(x, y - 2) === WATER && g.at(x, y + 2) === WATER; }
  private earthy(x: number, y: number, r: number): boolean { const { ground: g } = this; return [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]].every(([a, b]) => g.at(x + a, y + b) === EARTH); }
  /** The water line of a column, -1 without open water. */
  surface(x: number): number { const { ground: g } = this; if (x < 0 || x >= W) return -1; let y = 0; while (y < H && g.mat[y * W + x] === AIR) y++; return y < H && g.mat[y * W + x] === WATER ? y : -1; }
  private perch(): { x: number; y: number } | null {
    const spots: { x: number; y: number }[] = [];
    for (const q of this.plants) { const k = PLANTS[q.k]; if (k.sheet === 'trees' && q.g > 0.6) spots.push({ x: q.x + (this.rnd() - 0.5) * 8, y: q.y - k.high * q.g * q.size * (0.55 + this.rnd() * 0.3) }); }
    for (const h of this.homes) { const k = HOMES[h.k]; if (k.group !== 'bridge') spots.push({ x: h.x, y: h.y - k.size * (k.id === 'bench' ? 0.6 : 0.93) }); }
    return spots.length ? spots[(this.rnd() * spots.length) | 0] : null;
  }
  /** The surface a foot finds from height y: up out of what covers it, or down to what lies below. */
  private stand(x: number, y: number): number {
    const { ground: g } = this; let q = Math.max(0, Math.min(H - 1, Math.round(y)));
    const open = (r: number): boolean => { const m = g.at(x, r); return m === AIR || m === WATER; };
    if (open(q)) { while (q < H && open(q)) q++; return q; }
    while (q > 0 && !open(q - 1)) q--;
    return q;
  }

  private live(a: Guest, dt: number): void {
    const b = BEASTS[a.s], asleep = b.awake ? (this.hour === 3) !== (b.awake === 'night') : false;
    const hidden = asleep && (b.way === 'insect' || b.way === 'glow');
    a.here = Math.max(0, Math.min(1, a.here + (a.going || hidden ? -dt : dt) * 1.4));
    if (a.going && a.here <= 0) { this.guests.splice(this.guests.indexOf(a), 1); return; }
    a.t += dt; a.sat += dt;
    if (b.way === 'swim') this.swim(a, b, dt); else if (b.way === 'float') this.float(a, b, dt); else if (b.way === 'dig') this.burrow(a, b, dt);
    else if (b.way === 'bird') this.fly(a, b, dt, asleep); else if (b.way === 'insect' || b.way === 'glow') this.flutter(a, b, dt); else this.walk(a, b, dt, asleep);
  }
  private walk(a: Guest, b: Beast, dt: number, asleep: boolean): void {
    const { ground: g } = this, x = Math.round(a.x), ground = this.stand(x, a.y - 1);
    if (a.mode === 2) { // in the air: a hop, a fall
      a.vy += 150 * dt; a.y += a.vy * dt; const nx = a.x + a.face * b.pace * dt * 1.6, there = this.stand(Math.round(nx), a.y - 3);
      if (nx > 3 && nx < W - 3 && there >= a.y - 3) a.x = nx;
      a.pose = b.way === 'hop' ? 2 : 0; const floor = this.stand(Math.round(a.x), a.y - 3);
      if (a.vy > 0 && a.y >= floor) { a.y = floor; a.mode = 0; a.wait = b.way === 'hop' ? (this.rnd() < 0.5 ? 0.25 : 1.5 + this.rnd() * 4) : 0.3; a.pose = 0; }
      return;
    }
    if (ground - a.y > 3) { a.mode = 2; a.vy = 0; return; }
    a.y += Math.max(-26 * dt, Math.min(40 * dt, ground - a.y));
    // Deep water: it swims to the nearer shore. Under snow or earth that lies on the water it comes out on top.
    const deep = this.depth(x, ground); if (deep > 2 && ground - deep > 1 && g.at(x, ground - deep - 1) !== AIR) { a.y = this.stand(x, ground - deep - 1); return; }
    const most = b.way === 'wade' ? 7 : b.id === 'otter' || b.id === 'turtle' || b.id === 'penguin' || b.id === 'frog' || b.id === 'duck' ? 99 : 2;
    if (deep > most) { a.y = ground - deep + 2; let s = 0; for (let k = 1; k < W && !s; k++) { if (x + k < W && this.surface(x + k) < 0) s = 1; else if (x - k >= 0 && this.surface(x - k) < 0) s = -1; } a.face = s || a.face; a.x = Math.max(3, Math.min(W - 4, a.x + a.face * 9 * dt)); a.pose = 1 + (((a.t * 4) | 0) & 1); return; }
    if (deep > 5 && b.way !== 'wade') a.y = ground - deep + 3;
    if (asleep) { a.pose = 3; return; }
    if (a.wait > 0) { a.wait -= dt; if (a.wait <= 0) { a.tx = Math.max(5, Math.min(W - 6, a.x + (this.rnd() - 0.5) * 90)); a.face = a.tx < a.x ? -1 : 1; a.t = 0; } return; }
    if (Math.abs(a.tx - a.x) < 1.5) { a.wait = 2 + this.rnd() * 5; a.pose = this.rnd() < 0.45 ? 3 : 0; return; }
    const nx = a.x + a.face * b.pace * dt, front = Math.round(nx + a.face * 3), next = this.stand(front, a.y - 2), rise = ground - next, ahead = this.depth(front, next);
    if (front < 2 || front > W - 3 || rise > 5 || rise < -12 || ahead > most || (b.way === 'wade' && ahead < 1) || g.at(front, next) === undefined) { a.wait = 0.6 + this.rnd() * 2; a.tx = a.x; a.pose = 0; return; }
    if (b.way === 'hop') { a.mode = 2; a.vy = -34 - Math.max(0, rise) * 4; return; }
    a.x = nx; a.pose = 1 + (((a.t * Math.max(1.6, b.pace * 0.55)) | 0) & 1);
  }
  private swim(a: Guest, b: Beast, dt: number): void {
    const x = Math.round(a.x), y = Math.round(a.y);
    if (this.ground.at(x, y) !== WATER) {
      let best: [number, number] | null = null; for (let r = 1; r < 26 && !best; r++) for (const [i, j] of [[0, r], [r, 0], [-r, 0], [r, r], [-r, r], [0, -r]]) if (this.ground.at(x + i, y + j) === WATER) { best = [i, j]; break; }
      if (!best) { a.y = Math.min(this.stand(x, a.y), a.y + 60 * dt); a.going = true; } else { a.x += Math.sign(best[0]) * 30 * dt; a.y += Math.sign(best[1]) * 40 * dt; }
      return;
    }
    const d = Math.hypot(a.tx - a.x, a.ty - a.y);
    if (d < 2 || a.wait > 0) { a.wait -= dt; if (a.wait <= 0) { const nx = a.x + (this.rnd() - 0.5) * 70, ny = a.y + (this.rnd() - 0.5) * 24; if (this.wet(Math.round(nx), Math.round(ny), 3)) { a.tx = nx; a.ty = ny; a.wait = 0; } else a.wait = 0.1; if (d < 2) a.wait += this.rnd() * 1.5; } a.pose = [0, 1, 2, 1][((a.t * 2.4) | 0) & 3]; return; }
    const s = Math.min(1, d / 10) * b.pace * dt, nx = a.x + ((a.tx - a.x) / d) * s, ny = a.y + ((a.ty - a.y) / d) * s;
    if (!this.wet(Math.round(nx + Math.sign(a.tx - a.x) * 2), Math.round(ny), 1)) { a.tx = a.x; a.ty = a.y; return; }
    if (Math.abs(a.tx - a.x) > 1) a.face = a.tx < a.x ? -1 : 1;
    a.x = nx; a.y = ny; a.pose = [0, 1, 2, 1][((a.t * (2.5 + b.pace * 0.35)) | 0) & 3];
  }
  private float(a: Guest, b: Beast, dt: number): void {
    const line = this.surface(Math.round(a.x)); if (line < 0) { a.y = Math.min(this.stand(Math.round(a.x), a.y - 1), a.y + 40 * dt); a.sat += dt; if (a.sat > 6) a.going = true; return; }
    a.sat = 0;
    a.y += (line - a.y) * Math.min(1, dt * 4);
    if (a.wait > 0) { a.wait -= dt; if (a.wait <= 0) { a.face = this.rnd() < 0.5 ? -1 : 1; a.tx = a.x + a.face * (10 + this.rnd() * 50); a.pose = 0; } return; }
    const nx = a.x + a.face * b.pace * dt, front = this.surface(Math.round(nx + a.face * 7));
    if (front < 0 || Math.abs(front - line) > 3 || (a.tx - a.x) * a.face < 0) { a.wait = 1.5 + this.rnd() * 4; a.pose = this.rnd() < 0.6 ? 1 + ((this.rnd() * 3) | 0) : 0; return; }
    a.x = nx;
  }
  private burrow(a: Guest, b: Beast, dt: number): void {
    const x = Math.round(a.x), y = Math.round(a.y);
    if (!this.earthy(x, y, 2)) { const to = this.place(b); a.here -= dt * 3; if (a.here <= 0 && to) { a.x = a.tx = to.x; a.y = a.ty = to.y; } else if (!to) a.going = true; return; }
    const d = Math.hypot(a.tx - a.x, a.ty - a.y);
    if (d < 1 || a.wait > 0) { a.wait -= dt; if (a.wait <= 0) { const nx = a.x + (this.rnd() - 0.5) * 50, ny = a.y + (this.rnd() - 0.5) * 14; if (this.earthy(Math.round(nx), Math.round(ny), 5)) { a.tx = nx; a.ty = ny; } a.wait = this.rnd() * 2; a.pose = this.rnd() < 0.3 ? 3 : 0; } return; }
    const s = b.pace * dt, nx = a.x + ((a.tx - a.x) / d) * s, ny = a.y + ((a.ty - a.y) / d) * s;
    if (!this.earthy(Math.round(nx), Math.round(ny), 4)) { a.tx = a.x; a.ty = a.y; return; }
    if (Math.abs(a.tx - a.x) > 1) a.face = a.tx < a.x ? -1 : 1; a.x = nx; a.y = ny; a.pose = ((a.t * 1.6) | 0) % 3;
  }
  private fly(a: Guest, b: Beast, dt: number, asleep: boolean): void {
    if (a.mode === 0) {
      a.pose = asleep ? (b.id === 'owl' ? 3 : 0) : a.pose === 3 && a.wait > 1 ? 3 : 0;
      // The branch is gone.
      if (a.sat > 2) { a.sat = 0; if (!this.plants.some((q) => PLANTS[q.k].sheet === 'trees' && Math.abs(q.x - a.x) < 14 && a.y < q.y && a.y > q.y - PLANTS[q.k].high * 1.2) && !this.homes.some((h) => Math.abs(h.x - a.x) < 10) && Math.abs(this.stand(Math.round(a.x), a.y) - a.y) > 2) a.wait = 0; }
      if (asleep) return;
      if ((a.wait -= dt) > 0) return;
      const to = this.perch(); let gx = 0, gy = 0;
      if (!to || (b.id === 'robin' && this.rnd() < 0.3)) { gx = 10 + this.rnd() * (W - 20); gy = this.ground.top(Math.round(gx)); if (this.surface(Math.round(gx)) >= 0 || gy < 20) { a.wait = 1; if (to) { gx = to.x; gy = to.y; } else return; } } else { gx = to.x; gy = to.y; }
      a.tx = gx; a.ty = gy; a.mode = 1; a.t = 0; a.face = a.tx < a.x ? -1 : 1; return;
    }
    const d = Math.hypot(a.tx - a.x, a.ty - a.y);
    if (d < 1.5) { a.x = a.tx; a.y = a.ty; a.mode = 0; a.sat = 0; a.wait = 5 + this.rnd() * 14; a.pose = this.rnd() < 0.4 ? 3 : 0; return; }
    const s = Math.min(d, (8 + Math.min(1, d / 24, a.t) * b.pace) * dt); a.x += ((a.tx - a.x) / d) * s; a.y += ((a.ty - a.y) / d) * s - (d > 26 ? 9 * dt : 0); a.y = Math.max(8, a.y);
    a.pose = 1 + (((a.t * 7) | 0) & 1);
  }
  private flutter(a: Guest, b: Beast, dt: number): void {
    if (a.mode === 0) {
      a.pose = b.id === 'bee' ? 2 : b.id === 'ladybird' ? (((a.t * 2) | 0) & 1) : b.id === 'butterfly' ? [0, 0, 1, 2, 1][((a.t * 1.5) | 0) % 5] : 3;
      if ((a.wait -= dt) > 0) return;
      const list = this.plants.filter((q) => q.g > 0.5 && (b.id === 'dragonfly' ? PLANTS[q.k].group === 'reed' || PLANTS[q.k].id === 'lily' : PLANTS[q.k].group === 'flower')), q = list[(this.rnd() * list.length) | 0];
      if (q && b.way !== 'glow' && this.rnd() < 0.8) { const lily = PLANTS[q.k].id === 'lily'; a.tx = q.x; a.ty = lily ? this.surface(q.x) - 1 : q.y - PLANTS[q.k].high * q.size * q.g * 0.86; a.ty = Math.max(5, a.ty); }
      else { a.tx = Math.max(6, Math.min(W - 6, a.x + (this.rnd() - 0.5) * 80)); const y = this.ground.top(Math.round(a.tx)), w = this.surface(Math.round(a.tx)); a.ty = Math.max(6, (w >= 0 ? w : y) - 6 - this.rnd() * 26); }
      a.mode = 1; a.t = 0; return;
    }
    const d = Math.hypot(a.tx - a.x, a.ty - a.y);
    if (d < 1.2) { a.mode = 0; a.wait = b.way === 'glow' ? 0.2 : 2 + this.rnd() * 5; a.t = 0; return; }
    // A soft wave instead of a straight line.
    const s = Math.min(d, b.pace * dt * Math.min(1, 0.35 + d / 14)), wave = Math.sin(a.t * 2.3 + a.id) * Math.min(1, d / 10) * 5 * dt;
    a.x += ((a.tx - a.x) / d) * s; a.y += ((a.ty - a.y) / d) * s + wave; if (Math.abs(a.tx - a.x) > 1) a.face = a.tx < a.x ? -1 : 1;
    const y = this.stand(Math.round(a.x), a.y); if (a.y > y - 2) a.y = y - 2;
    a.pose = b.id === 'butterfly' ? [0, 1, 2, 1][((a.t * 7) | 0) & 3] : b.id === 'dragonfly' ? [0, 1, 2, 1][((a.t * 12) | 0) & 3] : b.id === 'ladybird' ? 2 + (((a.t * 10) | 0) & 1) : ((a.t * 12) | 0) & 1;
  }

  // ───────── Keeping ─────────

  keep(name: string): Kept {
    return { v: 1, ground: this.ground.pack(), plants: this.plants.map((q) => [q.k, q.x, q.y, Math.round(q.g * 100), q.flip ? 1 : 0, Math.round(q.size * 100)]), homes: this.homes.map((h) => [h.k, h.x, h.y, h.long]), guests: this.guests.filter((a) => !a.going).map((a) => a.s), hour: this.hour, name };
  }
  open(k: Kept): void {
    this.ground.unpack(k.ground); this.seeds = []; this.guests = []; this.sky = 'clear'; this.hour = k.hour;
    this.plants = k.plants.map(([kind, x, y, g, flip, size]) => ({ k: kind, x, y, g: g / 100, flip: !!flip, size: size / 100, id: this.ids++, bad: 0 }));
    this.homes = k.homes.map(([kind, x, y, long]) => ({ k: kind, x, y, long, id: this.ids++ }));
    for (const s of k.guests) if (BEASTS[s]) this.arrive(s, true);
    this.ready.fill(0); this.missed.fill(0); this.clock.come = 4; this.look();
  }
}
