// The rules without any picture: water that runs downhill through ditches, gates that hold it back, insects that climb
// up the same ditches to the rice, and the devices beside them that live on running water.
//
// A map is a net of places (springs, forks, ponds, fields, mouths) joined by ditches. Each ditch is cut into cells that
// hold water; water moves on by itself, faster the deeper it is, and is never made or lost except where the ledger says.
//
// Two machines that play together compute the same game from the same orders. So everything here moves in steps of one
// length, takes chance from its own numbers, and uses no function that browsers round differently (no sin, no pow).

export const STEP = 1 / 20;
/** Length of a cell of a ditch. */
export const CELL = 0.5;

export type Kind = 'spring' | 'fork' | 'pond' | 'field' | 'mouth';
export interface Place { id: string; kind: Kind; x: number; y: number; /** Spring: water a second. Pond: how much it holds. */ size?: number }
/** A ditch from a higher place to a lower one, over the points `via`. With `gate` a board can close its upper end. */
export interface Ditch { from: string; to: string; via?: [number, number][]; gate?: 'open' | 'shut' }
export type Bug = 'hopper' | 'locust' | 'snail' | 'beetle' | 'moth' | 'mole' | 'bigsnail' | 'biglocust' | 'bigmole';
/** `n` insects one after another, the first `at` seconds after the wave begins. */
export interface Group { bug: Bug; n: number; gap: number; at: number; mouth?: string }
export interface Wave { groups: Group[]; /** The springs give this much of their water during the wave. */ sky?: number }
export interface MapDef {
  places: Place[]; ditches: Ditch[]; pads: [number, number][]; money: number; waves: Wave[]; devices: Device[];
  /** Front edges of the terraces from the valley up, for the picture only. */
  steps: number[]; seed: number;
}

export type Device = 'wheel' | 'knocker' | 'ducks' | 'lamp' | 'pump';
export interface DeviceDef { cost: number; range: number; hit: number; /** Water it can take from its ditch in a second, and how much it keeps. */ sip: number; tank: number }
export const DEVICES: Record<Device, DeviceDef> = {
  wheel: { cost: 40, range: 2.7, hit: 1, sip: 0, tank: 0 },
  knocker: { cost: 60, range: 2.4, hit: 2.2, sip: 0.3, tank: 1.2 },
  ducks: { cost: 70, range: 3, hit: 2.2, sip: 0, tank: 0 },
  lamp: { cost: 50, range: 5.4, hit: 3, sip: 0.12, tank: 1 },
  pump: { cost: 90, range: 4.2, hit: 7, sip: 0.4, tank: 3 },
};
export const LEVELS = 3;
const MORE = [1, 1.6, 2.5], WIDER = [1, 1.12, 1.25];
export const reach = (d: Device, level: number): number => DEVICES[d].range * WIDER[level];
export const price = (d: Device, level: number): number => Math.round(DEVICES[d].cost * [1, 1, 1.5][level]);

export interface BugDef { speed: number; grip: number; /** Water below this strength does nothing to it. */ stand: number; /** How strongly water carries it. */ light: number; eat: number; /** So much rice, of the 100 of a field, and it is full and leaves. */ belly: number; pay: number; flies?: boolean; big?: boolean }
export const BUGS: Record<Bug, BugDef> = {
  hopper: { speed: 0.75, grip: 4.6, stand: 0.25, light: 0.45, eat: 2.4, belly: 19, pay: 3 },
  locust: { speed: 0.85, grip: 7.6, stand: 0.6, light: 0.3, eat: 3.8, belly: 26, pay: 4 },
  snail: { speed: 0.42, grip: 14, stand: 99, light: 0, eat: 3, belly: 26, pay: 5 },
  beetle: { speed: 0.5, grip: 18, stand: 2, light: 0.16, eat: 3.5, belly: 30, pay: 6 },
  moth: { speed: 0.9, grip: 5, stand: 99, light: 0, eat: 2, belly: 16, pay: 3, flies: true },
  mole: { speed: 0.6, grip: 14, stand: 1.4, light: 0.15, eat: 3, belly: 26, pay: 6 },
  bigsnail: { speed: 0.3, grip: 90, stand: 99, light: 0, eat: 8, belly: 150, pay: 30, big: true },
  biglocust: { speed: 0.55, grip: 90, stand: 1.6, light: 0.1, eat: 8, belly: 150, pay: 30, big: true },
  bigmole: { speed: 0.42, grip: 130, stand: 2.4, light: 0.06, eat: 9, belly: 200, pay: 40, big: true },
};

export const HARDNESS = [
  { many: 0.62, grip: 0.55, money: 1.4, dry: 0.45 },
  { many: 1, grip: 0.85, money: 1.1, dry: 0.85 },
  { many: 1, grip: 0.97, money: 1.06, dry: 1 },
];
/** Below this share of all rice the harvest is lost. */
export const LOST = 1 / 3;
export const PAUSE = 14;
const FIELD_CAP = 6, FORK_CAP = 1.6, FULL = 2; // FULL: water a unit of ditch can hold

export interface Node { def: Place; i: number; water: number; cap: number; outs: Run[]; ins: Run[]; /** Fields only: how much rice stands, 0 to 100. */ rice: number; eaters: number }
export interface Run {
  def: Ditch; i: number; from: Node; to: Node; length: number; points: { x: number; y: number; at: number }[];
  cells: Float64Array; /** Water that left each cell in the last step, in units a second. */ flow: Float64Array;
  open: boolean; gate: boolean; /** How far from the upper end the board is seen; for the water it is always at the very top. */ board: number; /** Seconds a mole has jammed the board. */ stuck: number;
}
export interface Walker {
  id: number; bug: Bug; def: BugDef; grip: number; full: number; x: number; y: number; px: number; py: number;
  /** On a ditch at `at` from its upper end, or in a field, or in the air. `up` is the direction it wants to go. */
  run: Run | null; at: number; up: boolean; node: Node | null; goal: Node | null; stun: number; slow: number; hop: number; angle: number;
  /** Washed away: slides down until this many seconds are over. */ gone: number; why: '' | 'water' | 'device';
  swept: number; dug: number; eaten: number;
}
export interface Built { pad: number; x: number; y: number; device: Device; level: number; run: Run; cell: number; tank: number; wait: number; turn: number; spent: number; ducks: Duck[]; busy: number; /** Turns of the wheel, for the picture. */ spin: number; /** What it aimed at last. */ tx: number; ty: number }
export interface Duck { x: number; y: number; px: number; py: number; out: boolean; left: boolean }
export type Order =
  | { do: 'gate'; run: number } | { do: 'build'; pad: number; device: Device } | { do: 'better'; pad: number }
  | { do: 'sell'; pad: number } | { do: 'call' };
export interface News { what: 'splash' | 'knock' | 'shot' | 'bite' | 'gate' | 'build' | 'better' | 'sell' | 'washed' | 'beaten' | 'eat' | 'wave' | 'clear' | 'hop' | 'jam' | 'nibble' | 'wither' | 'won' | 'lost' | 'catch' | 'poor'; x: number; y: number; n?: number; tx?: number; ty?: number }

/** Half the width and depth of a field and of a pond. */
export const FIELD = [1.75, 0.82], POND = [1.25, 0.72];
function within(p: Place, x: number, y: number): boolean {
  const half = p.kind === 'field' ? FIELD : p.kind === 'pond' ? POND : null;
  return !!half && ((x - p.x) * (x - p.x)) / (half[0] * half[0]) + ((y - p.y) * (y - p.y)) / (half[1] * half[1]) < 1;
}
/** Leads a soft curve through the points. */
function bend(p: [number, number][]): [number, number][] {
  const out: [number, number][] = [p[0]], many = 8;
  for (let i = 0; i + 1 < p.length; i++) {
    const a = p[i], b = p[i + 1], u = p[i - 1] ?? a, v = p[i + 2] ?? b;
    for (let k = 1; k <= many; k++) {
      const t = k / many, on = (n: 0 | 1): number => 0.5 * (2 * a[n] + (b[n] - u[n]) * t + (2 * u[n] - 5 * a[n] + 4 * b[n] - v[n]) * t * t + (3 * a[n] - u[n] - 3 * b[n] + v[n]) * t * t * t);
      out.push([on(0), on(1)]);
    }
  }
  return out;
}

export class Game {
  readonly map: MapDef;
  readonly nodes: Node[]; readonly runs: Run[]; readonly fields: Node[];
  readonly built: (Built | null)[];
  bugs: Walker[] = [];
  money: number; time = 0; wave = -1; /** Seconds until the next wave, or -1 while one is on. The first one waits until it is called. */ rest = PAUSE; result: '' | 'won' | 'lost' = '';
  sky = 1; washed = 0; beaten = 0;
  readonly ledger = { in: 0, out: 0, drunk: 0, used: 0, start: 0 };
  private hard: (typeof HARDNESS)[number];
  private crowd: number;
  private queue: { bug: Bug; at: number; mouth: Node | null }[] = [];
  private since = 0; private ids = 0; private q: number;
  private news: News[] = [];

  constructor(map: MapDef, hardness = 1, crowd = 1, seed = 1) {
    this.map = map; this.hard = HARDNESS[hardness]; this.crowd = crowd; this.q = (seed * 48271 + 11) % 2147483647 || 1;
    this.nodes = map.places.map((def, i) => ({ def, i, water: 0, cap: def.kind === 'field' ? FIELD_CAP : def.kind === 'pond' ? def.size ?? 14 : FORK_CAP, outs: [], ins: [], rice: def.kind === 'field' ? 100 : 0, eaters: 0 }));
    const find = (id: string): Node => { const n = this.nodes.find((o) => o.def.id === id); if (!n) throw new Error('no place ' + id); return n; };
    this.runs = map.ditches.map((def, i) => {
      const from = find(def.from), to = find(def.to), points: Run['points'] = [];
      let at = 0;
      for (const [x, y] of bend([[from.def.x, from.def.y], ...(def.via ?? []), [to.def.x, to.def.y]])) {
        // A ditch ends at the rim of a field or a pond, not in its middle.
        if (within(from.def, x, y) || within(to.def, x, y)) continue;
        const last = points[points.length - 1];
        if (last) at += Math.sqrt((x - last.x) * (x - last.x) + (y - last.y) * (y - last.y));
        points.push({ x, y, at });
      }
      const n = Math.max(2, Math.round(at / CELL)), run: Run = { def, i, from, to, length: at, points, cells: new Float64Array(n), flow: new Float64Array(n), open: def.gate !== 'shut', gate: !!def.gate, board: 0, stuck: 0 };
      from.outs.push(run); to.ins.push(run);
      return run;
    });
    this.spread();
    this.fields = this.nodes.filter((n) => n.def.kind === 'field');
    for (const f of this.fields) f.water = f.cap * 0.6;
    this.built = map.pads.map(() => null);
    this.money = Math.round(map.money * this.hard.money);
    this.ledger.start = this.held();
    // The water is already running when the player arrives.
    for (let i = 0; i < 160; i++) this.flow();
  }

  /** All the water on the hill, for the check that none is made or lost. */
  held(): number { let s = 0; for (const n of this.nodes) s += n.water; for (const r of this.runs) for (const c of r.cells) s += c; for (const b of this.built) if (b) s += b.tank; return s; }
  get rice(): number { let s = 0; for (const f of this.fields) s += f.rice; return s / (this.fields.length * 100); }
  get stars(): number { return this.result !== 'won' ? 0 : this.rice >= 0.85 ? 3 : this.rice >= 0.6 ? 2 : 1; }
  private chance(): number { this.q = (this.q * 48271) % 2147483647; return this.q / 2147483647; }
  private tell(what: News['what'], x: number, y: number, more: Partial<News> = {}): void { this.news.push({ what, x, y, ...more }); }
  take(): News[] { return this.news.splice(0); }

  /** Where a point of a ditch lies. */
  spot(run: Run, at: number): { x: number; y: number } {
    const p = run.points;
    let i = 1;
    while (i < p.length - 1 && p[i].at < at) i++;
    const a = p[i - 1], b = p[i], t = Math.max(0, Math.min(1, (at - a.at) / (b.at - a.at)));
    return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t };
  }
  /** Boards that would stand too close together for a finger move further down their ditches. */
  private spread(): void {
    const near = 1.3, gated = this.runs.filter((r) => r.gate), far = (a: { x: number; y: number }, x: number, y: number): number => Math.sqrt((a.x - x) * (a.x - x) + (a.y - y) * (a.y - y));
    for (const r of gated) r.board = Math.min(r.length * 0.4, r.from.def.kind === 'fork' ? 0.85 : 0.4);
    for (let round = 0; round < 60; round++) for (const r of gated) {
      const p = this.spot(r, r.board), crowded = (at: { x: number; y: number }): number => Math.min(9, ...gated.map((o) => { if (o === r) return 9; const q = this.spot(o, o.board); return far(at, q.x, q.y); }), ...this.map.pads.map(([x, y]) => far(at, x, y) - 0.1));
      if (crowded(p) >= near) continue;
      const next = Math.min(r.length * 0.72, r.board + 0.06);
      if (crowded(this.spot(r, next)) > crowded(p)) r.board = next;
    }
  }
  /** Strength of the water at a point of a ditch: 1 is a spring's ordinary stream. */
  strength(run: Run, at: number): number { return run.flow[Math.max(0, Math.min(run.flow.length - 1, Math.floor((at / run.length) * run.flow.length)))]; }
  /** The ditch cell next to a pad: that is where a device gets its water. */
  beside(pad: number): { run: Run; cell: number } {
    const [x, y] = this.map.pads[pad];
    let best = 1e9, run = this.runs[0], cell = 0;
    for (const r of this.runs) for (let i = 0; i < r.cells.length; i++) {
      const p = this.spot(r, ((i + 0.5) / r.cells.length) * r.length), d = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y);
      if (d < best) { best = d; run = r; cell = i; }
    }
    return { run, cell };
  }

  // ───────── Orders ─────────

  /** Returns whether the order could be carried out. */
  order(o: Order): boolean {
    if (this.result) return false;
    if (o.do === 'gate') {
      const r = this.runs[o.run];
      if (!r?.gate || r.stuck > 0) return false;
      r.open = !r.open; this.tell('gate', r.from.def.x, r.from.def.y, { n: o.run });
      return true;
    }
    if (o.do === 'call') {
      if (this.rest <= 0 || this.wave + 1 >= this.map.waves.length) return false;
      // Who does not wait is paid for the time.
      if (this.wave >= 0) this.money += Math.round(this.rest);
      this.rest = 0;
      return true;
    }
    const at = this.map.pads[o.pad];
    if (!at) return false;
    const [x, y] = at, b = this.built[o.pad];
    if (o.do === 'build') {
      if (b || !this.map.devices.includes(o.device)) return false;
      const cost = price(o.device, 0);
      if (this.money < cost) { this.tell('poor', x, y); return false; }
      this.money -= cost;
      const ducks = o.device === 'ducks' ? [-0.25, 0.25].map((d) => ({ x: x + d, y, px: x + d, py: y, out: false, left: d < 0 })) : [];
      this.built[o.pad] = { pad: o.pad, x, y, device: o.device, level: 0, ...this.beside(o.pad), tank: 0, wait: 0, turn: 0, spent: cost, ducks, busy: 0, spin: 0, tx: x, ty: y };
      this.tell('build', x, y);
      return true;
    }
    if (!b) return false;
    if (o.do === 'better') {
      if (b.level + 1 >= LEVELS) return false;
      const cost = price(b.device, b.level + 1);
      if (this.money < cost) { this.tell('poor', x, y); return false; }
      this.money -= cost; b.spent += cost; b.level++;
      this.tell('better', x, y);
      return true;
    }
    this.money += this.worth(b); this.ledger.used += b.tank; this.built[o.pad] = null;
    this.tell('sell', x, y);
    return true;
  }
  worth(b: Built): number { return Math.round(b.spent * 0.7); }

  // ───────── One step ─────────

  step(): void {
    if (this.result) return;
    this.time += STEP;
    this.waves();
    this.flow();
    this.grow();
    for (const b of this.built) if (b) this.work(b);
    for (const w of this.bugs) this.walk(w);
    this.bugs = this.bugs.filter((w) => w.gone < 1.6);
    if (this.rice <= LOST) { this.result = 'lost'; this.tell('lost', 0, 0); }
  }

  /** How many of a group really come, for the hardness and the number of players. */
  howMany(g: Group): number { return BUGS[g.bug].big ? g.n : Math.max(1, Math.round(g.n * this.crowd * this.hard.many)); }
  private waves(): void {
    const { waves } = this.map;
    if (this.rest >= 0) {
      if (this.wave < 0 && this.rest > 0) return;
      this.rest -= STEP;
      if (this.rest > 0) return;
      this.rest = -1; this.wave++; this.since = 0;
      const w = waves[this.wave];
      this.sky = w.sky ?? 1;
      for (const g of w.groups) {
        const n = this.howMany(g), gap = (g.gap * g.n) / n, mouths = this.nodes.filter((o) => (g.mouth ? o.def.id === g.mouth : o.def.kind === 'mouth'));
        for (let i = 0; i < n; i++) this.queue.push({ bug: g.bug, at: g.at + i * gap, mouth: mouths[i % mouths.length] ?? null });
      }
      this.queue.sort((a, b) => a.at - b.at);
      this.tell('wave', 0, 0, { n: this.wave });
      return;
    }
    this.since += STEP;
    while (this.queue.length && this.queue[0].at <= this.since) { const e = this.queue.shift()!; this.enter(e.bug, e.mouth!); }
    if (this.queue.length || this.bugs.some((b) => !b.gone)) return;
    // The wave is over: the fields pay.
    let pay = 0;
    for (const f of this.fields) if (f.rice > 0) { const n = Math.round(2 + (f.rice / 100) * 8); pay += n; this.tell('clear', f.def.x, f.def.y, { n }); }
    this.money += pay; this.sky = 1;
    if (this.wave + 1 >= waves.length) { this.result = 'won'; this.tell('won', 0, 0); } else this.rest = PAUSE;
  }

  private flow(): void {
    const { ledger } = this;
    for (const r of this.runs) {
      const { cells, flow } = r, n = cells.length, size = r.length / n, most = FULL * size;
      // From the lower end up, so that water moves into the room that has just become free.
      for (let i = n - 1; i >= 0; i--) {
        const deep = cells[i] / size;
        let out = Math.min(cells[i], 2.83 * deep * Math.sqrt(deep) * STEP);
        if (i === n - 1) {
          const to = r.to;
          if (to.def.kind === 'mouth') ledger.out += out;
          else { out = Math.min(out, Math.max(0, to.cap * 1.15 - to.water)); to.water += out; }
        } else { out = Math.min(out, Math.max(0, most - cells[i + 1])); cells[i + 1] += out; }
        cells[i] -= out; flow[i] += (out / STEP - flow[i]) * 0.5;
      }
      if (r.stuck > 0) r.stuck = Math.max(0, r.stuck - STEP);
    }
    for (const n of this.nodes) {
      const { kind } = n.def;
      if (kind === 'mouth') continue;
      if (kind === 'spring') { const d = (n.def.size ?? 1) * this.sky * STEP; n.water += d; ledger.in += d; }
      if (!n.outs.length) continue;
      const pour = (amount: number, to: Run[]): void => {
        for (const r of to) { const d = Math.min(amount / to.length, Math.max(0, FULL * (r.length / r.cells.length) - r.cells[0])); r.cells[0] += d; n.water -= d; }
      };
      const open = n.outs.filter((r) => r.open), sill = kind === 'field' ? n.cap * 0.75 : 0, free = Math.max(0, n.water - sill);
      if (open.length) pour(Math.min(free, Math.min(kind === 'pond' ? 6 : 5, free * (kind === 'pond' ? 1.2 : 4)) * STEP), open);
      // Too much water seeps away beside the ditch, so that behind a shut board the ditch is truly dry.
      if (n.water > n.cap) { const d = Math.min(n.water - n.cap, 5 * STEP); n.water -= d; ledger.out += d; }
    }
  }

  private grow(): void {
    // Nobody is hurried before the first wave.
    if (this.wave < 0) return;
    for (const f of this.fields) {
      if (f.rice <= 0) continue;
      const drink = Math.min(f.water, (f.cap / 40) * this.hard.dry * STEP), was = f.rice;
      f.water -= drink; this.ledger.drunk += drink;
      if (f.water < f.cap * 0.02) f.rice = Math.max(0, f.rice - 1.1 * this.hard.dry * STEP);
      else if (!f.eaters && f.water > f.cap * 0.3) f.rice = Math.min(100, f.rice + 0.5 * STEP);
      if (f.rice <= 0 && was > 0) this.tell('wither', f.def.x, f.def.y);
      f.eaters = 0;
    }
  }

  // ───────── Insects ─────────

  private enter(bug: Bug, mouth: Node, x?: number, y?: number): Walker {
    const def = BUGS[bug], grip = def.grip * this.hard.grip * (def.big ? 0.6 + 0.4 * this.crowd : 1);
    const w: Walker = { id: this.ids++, bug, def, grip, full: grip, x: x ?? mouth.def.x, y: y ?? mouth.def.y, px: mouth.def.x, py: mouth.def.y, run: null, at: 0, up: true, node: mouth, goal: null, stun: 0, slow: 0, hop: 2 + this.chance() * 2, angle: 90, gone: 0, why: '', swept: 0, dug: 0, eaten: 0 };
    w.px = w.x; w.py = w.y;
    if (def.flies) { w.x = w.px = this.chance() < 0.5 ? -10.5 : 10.5; w.y = w.py = 1 + this.chance() * 4; w.node = null; const alive = this.fields.filter((f) => f.rice > 0); w.goal = alive[Math.floor(this.chance() * alive.length)] ?? null; }
    this.bugs.push(w);
    return w;
  }
  /** How hard a ditch looks to an insect: long and wet is bad. Snails like it wet. */
  private toll(r: Run, bug: Bug): number {
    let wet = 0;
    for (const f of r.flow) wet += Math.min(3, f);
    wet /= r.flow.length;
    const snail = bug === 'snail' || bug === 'bigsnail';
    return r.length * (snail ? 1.8 - Math.min(0.8, wet) : 1 + 0.7 * wet);
  }
  /** Chooses the next ditch on the easiest way to living rice. */
  private choose(w: Walker, from: Node): void {
    const cost = this.nodes.map(() => 1e9), first: (Run | null)[] = this.nodes.map(() => null), done = this.nodes.map(() => false);
    cost[from.i] = 0;
    for (;;) {
      let at = -1;
      for (let i = 0; i < cost.length; i++) if (!done[i] && cost[i] < 1e9 && (at < 0 || cost[i] < cost[at])) at = i;
      if (at < 0) { w.run = null; w.goal = null; return; }
      done[at] = true;
      const n = this.nodes[at];
      if (n.def.kind === 'field' && n.rice > 0) { w.goal = n; const r = first[at]; if (!r) { w.node = n; w.run = null; return; } w.run = r; w.node = null; w.up = r.to === from; w.at = w.up ? r.length : 0; return; }
      const look = (r: Run, to: Node, extra: number): void => { const c = cost[at] + this.toll(r, w.bug) * extra; if (c < cost[to.i]) { cost[to.i] = c; first[to.i] = at === from.i ? r : first[at]; } };
      for (const r of n.ins) look(r, r.from, 1);
      for (const r of n.outs) if (r.to.def.kind !== 'mouth') look(r, r.to, 1);
    }
  }

  hurt(w: Walker, amount: number, why: 'water' | 'device'): void {
    if (w.gone) return;
    w.grip -= amount;
    if (w.grip > 0) return;
    w.gone = 0.001; w.why = why; this.money += w.def.pay;
    if (why === 'water') this.washed++; else this.beaten++;
    this.tell(why === 'water' ? 'washed' : 'beaten', w.x, w.y, { n: w.def.pay });
  }

  private walk(w: Walker): void {
    const { def } = w;
    w.px = w.x; w.py = w.y;
    if (w.gone) {
      // Carried down by the water, or simply off.
      w.gone += STEP;
      if (w.run) { w.at = Math.min(w.run.length, w.at + 2.6 * STEP); const p = this.spot(w.run, w.at); w.x = p.x; w.y = p.y; }
      return;
    }
    if (w.stun > 0) { w.stun -= STEP; w.swept = 0; if (!w.run) return; }
    if (def.flies && !w.node) {
      if (!w.goal || w.goal.rice <= 0) { const alive = this.fields.filter((f) => f.rice > 0); w.goal = alive[Math.floor(this.chance() * alive.length)] ?? null; }
      if (!w.goal || w.stun > 0) return;
      const dx = w.goal.def.x - w.x, dy = w.goal.def.y - w.y, d = Math.sqrt(dx * dx + dy * dy), v = def.speed * (w.slow > 0 ? 0.4 : 1) * STEP;
      w.slow -= STEP;
      if (d <= v + 0.05) { w.node = w.goal; return; }
      w.x += (dx / d) * v; w.y += (dy / d) * v;
      return;
    }
    if (w.node && !w.run) {
      const n = w.node;
      if (n.def.kind === 'field' && n.rice > 0) {
        // Eating. Deep water in the field makes it hold on worse.
        const was = n.rice;
        n.rice = Math.max(0, n.rice - def.eat * STEP); n.eaters++;
        w.eaten += was - n.rice;
        if (w.eaten >= def.belly) { w.gone = 0.8; return; }
        w.dug += STEP;
        if (w.dug > 1.2) { w.dug = 0; this.tell('eat', w.x, w.y); }
        if (n.rice <= 0 && was > 0) this.tell('wither', n.def.x, n.def.y);
        const side = ((w.id * 7) % 9) - 4, tx = n.def.x + side * 0.24, ty = n.def.y + (((w.id * 5) % 5) - 2) * 0.16;
        w.x += (tx - w.x) * 0.08; w.y += (ty - w.y) * 0.08;
        if (def.stand < 50 && n.water > n.cap * 0.7) this.hurt(w, 0.35 * STEP, 'water');
        return;
      }
      if (def.flies) { w.node = null; w.goal = null; return; }
      this.choose(w, n);
      if (!w.run) return;
    }
    const r = w.run!, strong = this.strength(r, w.at), over = Math.max(0, strong - def.stand), wet = strong > 0.05, snail = w.bug === 'snail' || w.bug === 'bigsnail';
    let v = w.stun > 0 ? 0 : def.speed * (w.slow > 0 ? 0.5 : 1);
    if (w.slow > 0) w.slow -= STEP;
    // A snail crawls well in water and hardly at all on dry stones.
    if (snail && !wet) v *= 0.42;
    if (over > 0) this.hurt(w, over * (0.55 + 0.25 * over) * STEP, 'water');
    if (w.gone) return;
    if (w.bug === 'locust' || w.bug === 'biglocust') {
      w.hop -= STEP;
      // It jumps over the water every few seconds.
      if (w.hop <= 0.45 && w.stun <= 0) v = def.speed * 4;
      if (w.hop <= 0) { w.hop = 2.6 + this.chance() * 1.6; this.tell('hop', w.x, w.y); if (w.bug === 'biglocust' && this.bugs.length < 60) { const m = this.enter('hopper', r.to); m.run = r; m.node = null; m.at = w.at; m.up = w.up; m.goal = w.goal; m.x = m.px = w.x; m.y = m.py = w.y; } }
    }
    const carry = over * def.light, step = ((w.up ? -v : v) + carry) * STEP;
    w.swept = carry > v ? 1 : 0;
    w.at += step;
    if (w.at <= 0) { this.arrive(w, r, r.from); if (w.run) w.at = Math.max(0, w.at); }
    else if (w.at >= r.length) {
      if (r.to.def.kind === 'mouth') { w.at = r.length; } else if (w.up) { w.at = r.length; if (carry > v) this.fall(w, r.to); } else this.arrive(w, r, r.to);
    }
    if (w.run) {
      const p = this.spot(w.run, w.at);
      // Each keeps to its own side of the ditch a little.
      w.x = p.x + (((w.id * 3) % 5) - 2) * 0.05; w.y = p.y;
    } else if (w.node) { w.x = w.node.def.x; w.y = w.node.def.y; }
  }
  private arrive(w: Walker, r: Run, n: Node): void {
    if ((w.bug === 'mole' || w.bug === 'bigmole') && r.from === n && r.gate && r.stuck <= 0) { r.stuck = w.bug === 'mole' ? 6 : 10; r.open = !r.open; this.tell('jam', n.def.x, n.def.y, { n: r.i }); }
    w.run = null; w.node = n;
    if (n.def.kind === 'field' && n.rice > 0) { w.goal = n; const p = this.spot(r, r.from === n ? 0 : r.length); w.x = p.x; w.y = p.y; return; }
    this.choose(w, n);
  }
  /** Carried past a fork: on down the ditch with the most water. */
  private fall(w: Walker, n: Node): void {
    let best: Run | null = null;
    for (const r of n.outs) if (!best || r.flow[0] > best.flow[0]) best = r;
    if (!best || best.flow[0] < 0.1) return;
    w.run = best; w.at = 0.01; w.up = true;
  }

  // ───────── Devices ─────────

  private near(b: Built, fits: (w: Walker) => boolean = () => true): Walker | null {
    const far = reach(b.device, b.level);
    let best: Walker | null = null, least = 1e9;
    for (const w of this.bugs) {
      if (w.gone || !fits(w)) continue;
      const dx = w.x - b.x, dy = w.y - b.y;
      if (dx * dx + dy * dy > far * far) continue;
      // Whoever eats comes first, then the one nearest to the rice.
      const n = w.node ? -1 : w.goal ? Math.abs(w.goal.def.x - w.x) + Math.abs(w.goal.def.y - w.y) : 50;
      if (n < least) { least = n; best = w; }
    }
    return best;
  }
  private work(b: Built): void {
    const def = DEVICES[b.device], hit = def.hit * MORE[b.level], { run, cell } = b, flow = run.flow[cell];
    if (def.sip) { const d = Math.min(run.cells[cell], def.sip * (1 + b.level * 0.25) * STEP, def.tank - b.tank); if (d > 0) { run.cells[cell] -= d; b.tank += d; } }
    b.wait = Math.max(0, b.wait - STEP); b.busy = Math.max(0, b.busy - STEP);
    if (b.device === 'wheel') {
      const speed = flow < 0.12 ? 0 : Math.min(2.6, 0.12 + flow * 0.62);
      b.turn += speed * STEP; b.spin += speed * 0.9 * STEP;
      if (!speed || b.turn < b.wait) return;
      if (b.turn >= 1) {
        const w = this.near(b, (o) => !this.under(o));
        if (!w) { b.turn = 1; return; }
        b.turn = 0; b.busy = 0.3; b.tx = w.x; b.ty = w.y;
        this.tell('splash', b.x, b.y, { tx: w.x, ty: w.y });
        this.hurt(w, hit, 'device'); w.slow = Math.max(w.slow, 0.5);
      }
    } else if (b.device === 'knocker') {
      if (b.tank < def.tank - 1e-6 || b.wait > 0) return;
      const far = reach(b.device, b.level), list = this.bugs.filter((w) => !w.gone && (w.x - b.x) * (w.x - b.x) + (w.y - b.y) * (w.y - b.y) <= far * far);
      if (!list.length) return;
      this.ledger.used += b.tank; b.tank = 0; b.wait = 1; b.busy = 0.5;
      this.tell('knock', b.x, b.y, { n: far });
      for (const w of list) { w.stun = Math.max(w.stun, w.def.big ? 0.5 : 1.3); this.hurt(w, hit, 'device'); }
    } else if (b.device === 'pump') {
      if (b.tank < 1 || b.wait > 0) return;
      const w = this.near(b, (o) => !this.under(o));
      if (!w) return;
      b.tank -= 1; this.ledger.used += 1; b.wait = 1.1; b.busy = 0.35; b.tx = w.x; b.ty = w.y;
      this.tell('shot', b.x, b.y, { tx: w.x, ty: w.y });
      this.hurt(w, hit, 'device');
      if (!w.gone && w.run && !w.def.big) w.at = Math.min(w.run.length, w.at + 0.5);
    } else if (b.device === 'lamp') {
      if (b.tank < 0.05) return;
      const drink = 0.02 * STEP; b.tank -= drink; this.ledger.used += drink;
      const far = reach(b.device, b.level);
      for (const w of this.bugs) {
        if (w.gone || !w.def.flies) continue;
        const dx = b.x - w.x, dy = b.y - w.y, d2 = dx * dx + dy * dy;
        if (d2 > far * far) continue;
        // Moths forget the rice and circle down to the water under the light.
        const d = Math.sqrt(d2);
        w.node = null; w.slow = 0.3;
        if (d > 0.3) { const v = 1.5 * STEP; w.x += (dx / d) * v; w.y += (dy / d) * v; }
        if (d < 0.5) { b.busy = 0.3; this.hurt(w, hit * STEP, 'device'); if (w.gone) this.tell('catch', b.x, b.y); }
      }
    } else {
      const far = reach(b.device, b.level), wet = flow > 0.08 || run.cells[cell] > 0.05;
      b.ducks.forEach((d, i) => {
        d.px = d.x; d.py = d.y;
        let best: Walker | null = null, least = far * far;
        if (wet) for (const w of this.bugs) {
          if (w.gone || (w.def.flies && !w.node)) continue;
          // They only swim where there is water.
          if (w.run ? this.strength(w.run, w.at) < 0.06 : !w.node || w.node.water < w.node.cap * 0.15) continue;
          if ((w.x - b.x) * (w.x - b.x) + (w.y - b.y) * (w.y - b.y) > far * far) continue;
          const e = (w.x - d.x) * (w.x - d.x) + (w.y - d.y) * (w.y - d.y) + (w.id % 2 === i ? 0 : 1);
          if (e < least) { least = e; best = w; }
        }
        const tx = best ? best.x : b.x + (i ? 0.25 : -0.25), ty = best ? best.y : b.y, dx = tx - d.x, dy = ty - d.y, e = Math.sqrt(dx * dx + dy * dy), v = 1.9 * STEP;
        d.out = !!best || e > 0.2;
        if (Math.abs(dx) > 0.1) d.left = dx < 0;
        if (e > v) { d.x += (dx / e) * v; d.y += (dy / e) * v; }
        if (best && e < 0.45) {
          const snail = best.bug === 'snail' || best.bug === 'bigsnail';
          this.hurt(best, hit * (snail ? 2 : 0.8) * STEP, 'device'); best.slow = Math.max(best.slow, 0.2);
          b.busy = 0.2; b.wait -= STEP;
          if (b.wait <= 0) { b.wait = 0.8; this.tell('bite', d.x, d.y); }
        }
      });
    }
  }
  /** Moles walk under the ground of a ditch: splashes do not find them there. */
  private under(w: Walker): boolean { return (w.bug === 'mole' || w.bug === 'bigmole') && !w.node && w.stun <= 0 && w.slow <= 0; }

  /** One number for the whole state, to see whether two machines still agree. */
  sum(): number {
    let h = Math.floor(this.money) + this.bugs.length * 131;
    const add = (v: number): void => { h = (h * 31 + Math.round(v * 1000)) % 1000000007; };
    for (const n of this.nodes) { add(n.water); add(n.rice); }
    for (const b of this.bugs) { add(b.x + 20); add(b.y + 20); add(b.grip + 200); }
    return h;
  }
}
