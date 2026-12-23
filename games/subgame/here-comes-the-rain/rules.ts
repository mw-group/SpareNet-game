// The rules of the game, without anything that is drawn: water, tools, gates, money and rain.
// main.ts shows what happens here; check-levels.mjs plays all levels with this file alone.

export const CELL = 60;
export const COLS = 14;
export const ROWS = 7;
/** Centre of a cell in screen coordinates. */
export const cellX = (c: number): number => (c - (COLS - 1) / 2) * CELL;
export const cellY = (r: number): number => ((ROWS - 1) / 2 - r) * CELL;

// ───────── tables ─────────

export type ToolKind = 'umbrella' | 'sponge' | 'stove' | 'fan';
export interface ToolLevel { cost: number; range: number; hit: number; every: number; /** Sponge: share of the speed taken away. Fan: how far water is blown back. */ power: number }
export const TOOLS: Record<ToolKind, ToolLevel[]> = {
  // Catches one drop at a time, quickly.
  umbrella: [
    { cost: 50, range: 125, hit: 9, every: 0.5, power: 0 },
    { cost: 50, range: 135, hit: 16, every: 0.46, power: 0 },
    { cost: 100, range: 150, hit: 29, every: 0.42, power: 0 },
  ],
  // Slows everything around it and soaks a little of it up.
  sponge: [
    { cost: 70, range: 95, hit: 1.4, every: 0.25, power: 0.4 },
    { cost: 60, range: 105, hit: 2.6, every: 0.25, power: 0.5 },
    { cost: 110, range: 115, hit: 5, every: 0.25, power: 0.6 },
  ],
  // A burst of heat for all water around it. Ice cannot stand it.
  stove: [
    { cost: 120, range: 95, hit: 22, every: 1.5, power: 0 },
    { cost: 110, range: 102, hit: 40, every: 1.4, power: 0 },
    { cost: 200, range: 112, hit: 74, every: 1.3, power: 0 },
  ],
  // Blows the foremost water back up the gutter.
  fan: [
    { cost: 90, range: 165, hit: 8, every: 2.4, power: 75 },
    { cost: 80, range: 180, hit: 15, every: 2.1, power: 95 },
    { cost: 140, range: 200, hit: 28, every: 1.8, power: 120 },
  ],
};
export const TOOL_KINDS = Object.keys(TOOLS) as ToolKind[];
const SELL = 0.7;

/** Things that stand on the roof anyway. Tapped, each lends a hand once and then rests for `every` seconds. */
export type HelperKind = 'cat' | 'chimney' | 'skylight' | 'plant';
export const HELP = { range: 190, light: 7, arrive: 0.3 };
export const HELPERS: Record<HelperKind, { every: number; hit: number }> = {
  // Leaps at the foremost water and knocks it back.
  cat: { every: 18, hit: 25 },
  // One big breath of hot smoke over everything near it. Ice cannot stand it.
  chimney: { every: 24, hit: 24 },
  // Opens: in its light the tools around work twice as fast for a while.
  skylight: { every: 26, hit: 0 },
  // Drinks up the foremost water.
  plant: { every: 18, hit: 75 },
};

export type WaterKind = 'mist' | 'drop' | 'big' | 'hail' | 'mud' | 'storm';
export interface WaterDef { water: number; speed: number; pay: number; wet: number; radius: number; armour?: number; splits?: { into: WaterKind; n: number } }
export const WATER: Record<WaterKind, WaterDef> = {
  mist: { water: 18, speed: 82, pay: 3, wet: 1, radius: 9 },
  drop: { water: 42, speed: 58, pay: 5, wet: 1, radius: 13 },
  big: { water: 130, speed: 42, pay: 9, wet: 3, radius: 19, splits: { into: 'mist', n: 3 } },
  // Ice: shrugs off light hits and slides past the sponge.
  hail: { water: 70, speed: 64, pay: 8, wet: 2, radius: 13, armour: 6 },
  // Mud: runs off umbrellas, but sticks to the sponge.
  mud: { water: 95, speed: 50, pay: 8, wet: 2, radius: 15 },
  storm: { water: 1500, speed: 27, pay: 80, wet: 10, radius: 28, splits: { into: 'drop', n: 5 } },
};

// ───────── levels ─────────

/**
 * Gutters are named stretches. Each is a list of corners "column,row" and says where the water goes at its
 * end: to the town, into another stretch, or to a gate, which sends it into one of two.
 */
export interface Stretch { corners: string; to: string }
export interface GateDef { a: string; b: string }
export interface LevelDef {
  money: number;
  /** Names of the stretches where rain comes in. */
  sources: string[];
  gutters: Record<string, Stretch>;
  gates?: Record<string, GateDef>;
  /** A wheel turns when water runs over it and pays for that. */
  wheels?: string[];
  /** Things on the roof that take up a cell and help when tapped: "column,row kind". */
  blocked?: string[];
  tools: ToolKind[];
  /** One text per rain shower: "4 drop/1.1, 8 mist/0.5 #1" = number, kind, seconds between two, source (default 0). */
  rain: string[];
  /** Water per drop grows by this share with every shower. */
  growth: number;
}

export interface Point { x: number; y: number }
interface Road { points: Point[]; cells: [number, number][]; length: number; to: string }

export const cellOf = (text: string): [number, number] => text.split(',').map(Number) as [number, number];

function road(s: Stretch): Road {
  const corners = s.corners.trim().split(/\s+/).map(cellOf), cells: [number, number][] = [corners[0]];
  for (let i = 1; i < corners.length; i++) {
    const [c1, r1] = corners[i];
    let [c, r] = corners[i - 1];
    if (c !== c1 && r !== r1) throw new Error(`gutter is not straight: ${s.corners}`);
    while (c !== c1 || r !== r1) { c += Math.sign(c1 - c); r += Math.sign(r1 - r); cells.push([c, r]); }
  }
  return { points: corners.map(([c, r]) => ({ x: cellX(c), y: cellY(r) })), cells, length: (cells.length - 1) * CELL, to: s.to };
}

interface Batch { at: number; kind: WaterKind; source: string }
function shower(text: string, sources: string[]): Batch[] {
  const list: Batch[] = [], clock: Record<string, number> = {};
  for (const part of text.split(',')) {
    const m = /^\s*(\d+)\s+(\w+)\/([\d.]+)(?:\s+#(\d))?(?:\s+\+([\d.]+))?\s*$/.exec(part);
    if (!m || !(m[2] in WATER)) throw new Error(`cannot read the rain "${part}"`);
    const source = sources[Number(m[4] ?? 0)];
    let t = (clock[source] ?? 0) + Number(m[5] ?? 0);
    for (let i = 0; i < Number(m[1]); i++, t += Number(m[3])) list.push({ at: t, kind: m[2] as WaterKind, source });
    clock[source] = t;
  }
  return list.sort((a, b) => a.at - b.at);
}

// ───────── the game ─────────

export interface Water {
  id: number; kind: WaterKind; def: WaterDef; left: number; full: number;
  road: string; along: number; x: number; y: number;
  /** Seconds until it may be blown back again. */
  steady: number;
  slow: number; rush: number; wheels: string[]; gone: boolean;
}
export interface Tool { id: number; kind: ToolKind; level: number; c: number; r: number; x: number; y: number; wait: number; spent: number; aim: number }
export interface Helper { kind: HelperKind; c: number; r: number; x: number; y: number; /** Seconds until it can help again. */ wait: number; /** Seconds its light still shines. */ on: number; /** Seconds until paw, vine or smoke arrives, and whom it meets. */ due: number; met: Water[] }
export interface Gate { name: string; x: number; y: number; c: number; r: number; def: GateDef; open: 'a' | 'b'; wait: number }
export type Happening =
  | { what: 'hit'; tool: Tool; water: Water }
  | { what: 'heat' | 'blow' | 'soak'; tool: Tool }
  | { what: 'dry'; water: Water }
  | { what: 'help'; helper: Helper; met: Water[] }
  | { what: 'wheel'; x: number; y: number; pay: number }
  | { what: 'wet'; water: Water }
  | { what: 'shower'; n: number; storm: boolean }
  | { what: 'win' | 'lose' };

export const DRY = 20;
/** A wheel pays this many coins for each unit of water that runs over it, and the water leaves it this much faster. */
export const WHEEL = { pay: 0.15, rush: 1.8 };
/** Seconds from the last drop of a shower to the next shower. */
export const PAUSE = 14;

export class Game {
  readonly level: LevelDef;
  money: number;
  dry = DRY;
  time = 0;
  /** Number of showers that have begun. */
  shower = 0;
  /** Seconds to the next shower; null while one is coming down or before the first. */
  countdown: number | null = null;
  over: 'win' | 'lose' | null = null;
  readonly roads: Record<string, Road> = {};
  readonly gates: Gate[] = [];
  readonly water: Water[] = [];
  readonly tools: Tool[] = [];
  readonly helpers: Helper[] = [];
  readonly wet = new Set<string>();
  readonly closed = new Set<string>();
  readonly wheels: { key: string; x: number; y: number }[];
  /** The house at the end of the last gutter, and which way the water runs into it. */
  readonly town = { x: 0, y: 0 };
  /** What happened in the last step, for picture and sound. */
  events: Happening[] = [];
  private coming: Batch[] = [];
  private clock = 0;
  private ids = 0;

  constructor(level: LevelDef) {
    this.level = level;
    this.money = level.money;
    for (const [name, s] of Object.entries(level.gutters)) {
      const r = (this.roads[name] = road(s));
      for (const [c, y] of r.cells) this.wet.add(`${c},${y}`);
    }
    for (const [name, def] of Object.entries(level.gates ?? {})) {
      const [c, r] = this.roads[def.a].cells[0];
      this.gates.push({ name, def, c, r, x: cellX(c), y: cellY(r), open: 'a', wait: 0 });
    }
    for (const r of Object.values(this.roads)) if (r.to === 'town') {
      const [c, y] = r.cells[r.cells.length - 1], [c0, y0] = r.cells[r.cells.length - 2], tc = 2 * c - c0, tr = 2 * y - y0;
      this.town.x = cellX(tc); this.town.y = cellY(tr);
      this.closed.add(`${tc},${tr}`);
    }
    for (const b of level.blocked ?? []) {
      const [cell, kind] = b.split(' ') as [string, HelperKind], [c, r] = cellOf(cell);
      this.closed.add(cell);
      this.helpers.push({ kind, c, r, x: cellX(c), y: cellY(r), wait: 0, on: 0, due: 0, met: [] });
    }
    this.wheels = (level.wheels ?? []).map((key) => { const [c, r] = cellOf(key); return { key, x: cellX(c), y: cellY(r) }; });
    for (const text of level.rain) shower(text, level.sources);
  }

  // ───── what the player can do ─────

  free(c: number, r: number): boolean {
    const key = `${c},${r}`;
    return c >= 0 && r >= 0 && c < COLS && r < ROWS && !this.wet.has(key) && !this.closed.has(key) && !this.tools.some((t) => t.c === c && t.r === r);
  }
  build(kind: ToolKind, c: number, r: number): Tool | null {
    const cost = TOOLS[kind][0].cost;
    if (this.over || !this.level.tools.includes(kind) || !this.free(c, r) || this.money < cost) return null;
    this.money -= cost;
    const t: Tool = { id: ++this.ids, kind, level: 0, c, r, x: cellX(c), y: cellY(r), wait: 0.2, spent: cost, aim: 0 };
    this.tools.push(t);
    return t;
  }
  upgradeCost(t: Tool): number | null { return TOOLS[t.kind][t.level + 1]?.cost ?? null; }
  upgrade(t: Tool): boolean {
    const cost = this.upgradeCost(t);
    if (this.over || cost === null || this.money < cost) return false;
    this.money -= cost; t.spent += cost; t.level++;
    return true;
  }
  worth(t: Tool): number { return Math.floor(t.spent * SELL); }
  sell(t: Tool): void { this.money += this.worth(t); this.tools.splice(this.tools.indexOf(t), 1); }
  turn(g: Gate): boolean {
    if (this.over || g.wait > 0) return false;
    g.open = g.open === 'a' ? 'b' : 'a'; g.wait = 1;
    return true;
  }
  /** What a helper could reach now. */
  reach(h: Helper): Water[] { return this.water.filter((w) => !w.gone && Math.hypot(w.x - h.x, w.y - h.y) <= HELP.range); }
  /** Is `t` in the light of an open roof window? */
  lit(t: Tool): boolean { return this.helpers.some((h) => h.on > 0 && Math.hypot(t.x - h.x, t.y - h.y) <= HELP.range); }
  /** A helper lends a hand. False when it still rests or has nothing to do. */
  help(h: Helper): boolean {
    if (this.over || h.wait > 0) return false;
    let met = this.reach(h);
    if (h.kind === 'skylight' ? !this.tools.some((t) => Math.hypot(t.x - h.x, t.y - h.y) <= HELP.range) || !this.water.length : !met.length) return false;
    h.wait = HELPERS[h.kind].every;
    if (h.kind === 'skylight') { h.on = HELP.light; met = []; }
    else if (h.kind !== 'chimney') met = [met.reduce((best, w) => (this.distance(w) < this.distance(best) ? w : best))];
    h.met = met; h.due = HELP.arrive;
    this.events.push({ what: 'help', helper: h, met });
    return true;
  }
  private arrive(h: Helper): void {
    const full = HELPERS[h.kind].hit * (1 + this.level.growth * Math.max(0, this.shower - 1));
    for (const w of h.met) if (!w.gone) {
      if (h.kind === 'cat') { w.along = Math.max(0, w.along - (w.kind === 'storm' ? 40 : 150)); w.steady = 1.2; this.place(w); }
      this.hurt(w, h.kind === 'chimney' && w.kind === 'hail' ? full * 2 : full, true);
    }
    h.met = [];
  }
  /** Let the next shower come now. Pays a little for the seconds given up. */
  call(): number {
    if (this.over || this.shower >= this.level.rain.length || (this.shower > 0 && this.countdown === null)) return 0;
    const bonus = Math.ceil(this.countdown ?? 0);
    this.money += bonus;
    this.begin();
    return bonus;
  }
  private begin(): void {
    this.coming = shower(this.level.rain[this.shower], this.level.sources);
    this.shower++;
    this.clock = 0; this.countdown = null;
    this.events.push({ what: 'shower', n: this.shower, storm: this.coming.some((b) => b.kind === 'storm') });
  }

  /** One more chance after the town got wet: what is up there is wiped away and the rain goes on. */
  again(dry: number): void { this.water.length = 0; this.dry = dry; this.over = null; }
  /** What the next shower brings. */
  forecast(): { kind: WaterKind; n: number }[] {
    const list: { kind: WaterKind; n: number }[] = [], text = this.level.rain[this.shower];
    for (const b of text ? shower(text, this.level.sources) : []) { const e = list.find((q) => q.kind === b.kind); if (e) e.n++; else list.push({ kind: b.kind, n: 1 }); }
    return list;
  }

  // ───── one step ─────

  step(dt: number): void {
    this.events = this.events.filter((e) => e.what === 'shower' && this.clock === 0);
    if (this.over) return;
    this.time += dt; this.clock += dt;
    while (this.coming.length && this.coming[0].at <= this.clock) { const b = this.coming.shift()!; this.pour(b.kind, b.source, 0); }
    if (!this.coming.length && this.shower > 0 && this.shower < this.level.rain.length) {
      this.countdown = (this.countdown ?? PAUSE) - dt;
      if (this.countdown <= 0) this.begin();
    }
    for (const g of this.gates) g.wait -= dt;
    for (const h of this.helpers) { h.wait = Math.max(0, h.wait - dt); h.on = Math.max(0, h.on - dt); if (h.due > 0 && (h.due -= dt) <= 0) this.arrive(h); }
    for (const w of this.water) w.slow = 0;
    for (const t of this.tools) if (t.kind === 'sponge') for (const w of this.near(t)) if (w.kind !== 'hail') w.slow = Math.max(w.slow, TOOLS.sponge[t.level].power * (w.kind === 'storm' ? 0.5 : 1));
    for (const w of [...this.water]) { w.steady -= dt; this.flow(w, w.def.speed * w.rush * (1 - w.slow) * dt); }
    for (const t of this.tools) this.work(t, this.lit(t) ? dt * 2 : dt);
    for (let i = this.water.length - 1; i >= 0; i--) if (this.water[i].gone) this.water.splice(i, 1);
    if (this.dry <= 0) { this.dry = 0; this.over = 'lose'; this.events.push({ what: 'lose' }); }
    else if (this.shower >= this.level.rain.length && !this.coming.length && !this.water.length) { this.over = 'win'; this.events.push({ what: 'win' }); }
  }

  private pour(kind: WaterKind, roadName: string, along: number, rush = 1): void {
    const def = WATER[kind], full = def.water * (1 + this.level.growth * (this.shower - 1));
    const w: Water = { id: ++this.ids, kind, def, left: full, full, road: roadName, along, x: 0, y: 0, steady: 0, slow: 0, rush, wheels: [], gone: false };
    this.place(w);
    this.water.push(w);
  }

  private flow(w: Water, by: number): void {
    w.along += by;
    let r = this.roads[w.road];
    while (w.along >= r.length) {
      const rest = w.along - r.length, gate = this.gates.find((g) => g.name === r.to);
      if (r.to === 'town') { w.gone = true; this.dry -= w.def.wet; this.events.push({ what: 'wet', water: w }); return; }
      w.road = gate ? gate.def[gate.open] : r.to;
      w.along = rest;
      r = this.roads[w.road];
    }
    this.place(w);
    for (const m of this.wheels) if (!w.wheels.includes(m.key) && Math.hypot(m.x - w.x, m.y - w.y) < 16) {
      // The more water is left in it, the harder it turns the wheel.
      const pay = Math.max(1, Math.round((w.left / (1 + this.level.growth * (this.shower - 1))) * WHEEL.pay));
      w.wheels.push(m.key);
      w.rush = WHEEL.rush;
      this.money += pay;
      this.events.push({ what: 'wheel', x: m.x, y: m.y, pay });
    }
  }

  private place(w: Water): void {
    const { points } = this.roads[w.road];
    let left = Math.max(0, w.along);
    for (let i = 1; i < points.length; i++) {
      const a = points[i - 1], b = points[i], d = Math.abs(b.x - a.x) + Math.abs(b.y - a.y);
      if (left <= d || i === points.length - 1) { const k = d ? left / d : 0; w.x = a.x + (b.x - a.x) * k; w.y = a.y + (b.y - a.y) * k; return; }
      left -= d;
    }
  }

  /** How far it still is to the town, as the gates stand now. */
  distance(w: Water): number {
    let r = this.roads[w.road], sum = r.length - w.along;
    for (let i = 0; i < 20 && r.to !== 'town'; i++) { const g = this.gates.find((q) => q.name === r.to); r = this.roads[g ? g.def[g.open] : r.to]; sum += r.length; }
    return sum;
  }

  near(t: Tool): Water[] {
    const { range } = TOOLS[t.kind][t.level];
    return this.water.filter((w) => !w.gone && Math.hypot(w.x - t.x, w.y - t.y) <= range + w.def.radius * 0.5);
  }

  private work(t: Tool, dt: number): void {
    t.wait -= dt;
    if (t.wait > 0) return;
    const s = TOOLS[t.kind][t.level], all = this.near(t);
    if (!all.length) { t.wait = 0; return; }
    t.wait += s.every;
    if (t.kind === 'stove') { this.events.push({ what: 'heat', tool: t }); for (const w of all) this.hurt(w, w.kind === 'hail' ? s.hit * 2 : s.hit, true); return; }
    if (t.kind === 'sponge') { this.events.push({ what: 'soak', tool: t }); for (const w of all) this.hurt(w, w.kind === 'mud' ? s.hit * 3 : s.hit, true); return; }
    const pick = (list: Water[]): Water => list.reduce((best, w) => (this.distance(w) < this.distance(best) ? w : best));
    if (t.kind === 'fan') {
      const loose = all.filter((w) => w.steady <= 0);
      if (!loose.length) { t.wait = 0; return; }
      const first = pick(loose);
      t.aim = Math.atan2(first.y - t.y, first.x - t.x);
      this.events.push({ what: 'blow', tool: t });
      // The gust takes the first one and whatever is close to it.
      for (const w of loose) if (Math.hypot(w.x - first.x, w.y - first.y) < 48) {
        this.hurt(w, s.hit, false);
        w.along = Math.max(0, w.along - s.power * (w.kind === 'storm' ? 0.25 : w.kind === 'big' ? 0.6 : 1));
        w.steady = 1.2;
        this.place(w);
      }
      return;
    }
    const w = pick(all);
    t.aim = Math.atan2(w.y - t.y, w.x - t.x);
    this.events.push({ what: 'hit', tool: t, water: w });
    this.hurt(w, w.kind === 'mud' ? s.hit * 0.5 : s.hit, false);
  }

  private hurt(w: Water, hit: number, through: boolean): void {
    if (w.gone) return;
    w.left -= through ? hit : Math.max(1, hit - (w.def.armour ?? 0));
    if (w.left > 0) return;
    w.gone = true;
    this.money += w.def.pay;
    this.events.push({ what: 'dry', water: w });
    const s = w.def.splits;
    if (s) for (let i = 0; i < s.n; i++) this.pour(s.into, w.road, Math.max(0, w.along - i * 14), w.rush);
  }
}

/** Stars for a town that is still this dry. */
export const starsFor = (dry: number): number => (dry >= DRY - 1 ? 3 : dry >= DRY * 0.6 ? 2 : dry > 0 ? 1 : 0);
