// The Last Night of Tallow Hollow, the rules without any drawing: walking, shooting, the wax dead, doors, keys.
// Everything that changes is plain data in one object, so a checkpoint is a copy of it.
// check-areas.mjs plays all areas with these rules alone.
//
// Two can play together over the net (together.ts). Then every machine moves and arms its own player, one of them, the
// lead, moves the dead, and whatever changes the place for both (a door, a candle, a key) is asked for and done by
// `done` on both machines in the same order. `pact` is null in the game for one.
//
// Metres; x is right (east), z is forward (north). A yaw of 0 looks north and grows to the right, a pitch grows upwards.

import type { Line } from './words';

export const CELL = 2;
export const EYE = 1.6;
export const WALL = 3.4;
export const RADIUS = 0.36;

export type Gun = 'pistol' | 'coach' | 'arc';
export type Kind = 'walker' | 'drip' | 'wick' | 'crust' | 'chandler';
export type Level = 0 | 1 | 2;

/** What a cell is: solid up to `high` metres (0 is free) on a floor of some stuff. */
export interface Cell { floor: string; high: number; prop?: string }
export interface Door { x: number; z: number; /** The way through it runs north and south. */ along: boolean; look: 'wood' | 'iron' | 'gate' | 'wax'; key?: string; flags?: string[]; goal?: string; say?: string; wake?: string }
/** An item on a cell with a crate lies inside it, until somebody breaks the crate. */
export interface Item { x: number; z: number; what: string; amount?: number; goal?: string; say?: string; wake?: string; /** Only works once this flag is set. */ need?: string }
export interface FoeDef { x: number; z: number; kind: Kind; yaw?: number; /** Lies as a puddle of wax until something wakes this group. */ group?: string }
export interface Zone { x: number; z: number; w: number; h: number; say?: string; goal?: string; wake?: string; exit?: boolean; need?: string }
export interface Lamp { x: number; y: number; z: number; color: [number, number, number]; radius: number }
export interface Prop { x: number; z: number; what: string; yaw?: number }
export interface Area {
  id: string; w: number; h: number; cells: Cell[]; doors: Door[]; items: Item[]; foes: FoeDef[]; zones: Zone[]; lamps: Lamp[]; props: Prop[];
  start: { x: number; z: number; yaw: number };
  /** Where each goal is, for the pointer on the screen. Several places: the nearest that is still open. */
  goals: Record<string, [number, number][]>;
  first: string;
  /** What Ada says on the radio, what there is to do by the name of the goal, and the papers that lie about. */
  radio: Record<string, Line[]>; tasks: Record<string, Line>; notes: Record<string, Line>;
  /**
   * What two together have to face. Weighed with check-together.mjs: two players of ordinary skill go down two or three
   * times in a level of normal darkness and help each other up. `more` is how many of the dead come to each of the plan,
   * `drips` how many of those are quick ones, `tough` their health, `sting` their blows, `haste` their steps.
   */
  pair: { more: number; drips: number; tough: number; sting: number; haste: number };
}
/** An area as it comes from the platform: a letter of `floors` for every cell, blank for rock, in rows from south to north. */
export interface Plan extends Omit<Area, 'cells'> { floors: Record<string, string>; rows: string[] }

export interface GunDef { damage: number; pellets: number; spread: number; clip: number; wait: number; reload: number; range: number; most: number }
/** Empty until the numbers have come from the platform: content/numbers.ts. */
export const GUNS = {} as Record<Gun, GunDef>;
export const ORDER: Gun[] = ['pistol', 'coach', 'arc'];
const DRINK = 12;

export interface FoeKind { hp: number; speed: number; hurt: number; reach: number; radius: number; height: number; wind: number; rest: number; wax: number }
export const FOES = {} as Record<Kind, FoeKind>;
export interface Numbers { guns: Record<Gun, GunDef>; foes: Record<Kind, FoeKind> }
export function arm(n: Numbers): void { Object.assign(GUNS, n.guns); Object.assign(FOES, n.foes); }
export const BURST = 3.2;

/** What breaks, and how much it takes. A barrel is full of tallow and bursts; a crate falls apart and leaves the way free. */
export const TOUGH: Record<string, number> = { barrel: 40, crate: 55 };
/** How much of its cell a thing fills, as x0, x1, z0, z1 from the middle. What is not named fills all of it. */
const SPAN: Record<string, [number, number, number, number]> = {
  crate: [-0.67, 0.67, -0.67, 0.67], barrel: [-0.53, 0.53, -0.53, 0.53], counter: [-1, 1, -0.65, 0.65], bench: [-0.92, 0.92, -0.69, 0.15], table: [-0.81, 0.81, -0.55, 0.55], shelf: [-1, 1, -0.4, 0.4],
  pillar: [-0.65, 0.65, -0.65, 0.65], tomb: [-0.75, 0.75, -1, 1], stone: [-0.76, 0.76, -0.36, 0.44], pew: [-0.98, 0.98, -0.4, 0.3], altar: [-1, 1, -0.69, 0.69], cart: [-0.87, 0.87, -0.95, 1], press: [-0.9, 1, -0.75, 0.75], tree: [-0.4, 0.4, -0.4, 0.3], bed: [-0.78, 0.78, -1, 1], stove: [-0.86, 0.86, -0.8, 0.8],
};
/** Slim round things beside the way: off the middle of the cell, radius, from and up to which height, and who walks round them. */
const POSTS: Record<string, { off: [number, number]; r: number; y0: number; y1: number; stops: 'all' | 'player' | '' }> = {
  lamppost: { off: [0.8, 0.8], r: 0.18, y0: 0, y1: 3.5, stops: 'all' }, candles: { off: [0.68, 0.66], r: 0.27, y0: 0, y1: 0.45, stops: 'player' },
  lantern: { off: [0, 0], r: 0.2, y0: 2.42, y1: 2.98, stops: '' }, bell: { off: [0, 0], r: 0.48, y0: 2.2, y1: 3.05, stops: '' },
};
/** Things to reach out for that stand on the floor: radius and height. Only the player walks round them. */
const STANDS: [RegExp, r: number, high: number][] = [[/^great/, 1.15, 2.4], [/^candle/, 0.36, 1.1], [/^seal/, 0.42, 1.25], [/^valve/, 0.33, 1.2]];

export interface Foe {
  id: number; kind: Kind; x: number; z: number; yaw: number; hp: number; wax: number; group?: string;
  /** puddle: not risen yet. */
  state: 'puddle' | 'rise' | 'idle' | 'chase' | 'wind' | 'rest' | 'stun' | 'dead' | 'throw' | 'charge';
  t: number; walked: number; vx: number; vz: number; next: number; phase: number;
  /** With two players: whom it goes for, 0 the one at this machine, 1 the other. */
  goes?: number;
}
export interface Ball { x: number; y: number; z: number; vx: number; vy: number; vz: number; to: [number, number]; t: number; id?: number }
export interface Player {
  x: number; z: number; yaw: number; pitch: number; hp: number;
  guns: Gun[]; gun: Gun; clip: Record<Gun, number>; ammo: Record<Gun, number>; keys: string[]; wait: number; reload: number;
}
export interface State {
  area: string; level: Level; time: number; player: Player; foes: Foe[]; balls: Ball[]; taken: number[]; opened: number[]; swing: number[]; zones: number[]; flags: string[]; goal: string; said: string[]; notes: string[];
  /** Damage done to barrels and crates, by their number in area.props. */
  worn?: Record<number, number>;
  /** With two players: items whose words and consequences have come already, whoever took them. */
  told?: number[];
  kills: number; shots: number; hits: number; deaths: number; over: '' | 'dead' | 'exit' | 'won';
}

export type Event =
  | { t: 'shot'; gun: Gun } | { t: 'strike' } | { t: 'reload'; gun: Gun } | { t: 'loaded' } | { t: 'swap'; gun: Gun }
  | { t: 'wall'; x: number; y: number; z: number; nx: number; nz: number; /** What was hit: a prop, 'door-wood' and so on, 'floor', 'ceiling' or 'wall'. */ what: string; prop: number }
  | { t: 'broke'; prop: number; what: string; x: number; z: number }
  | { t: 'hit'; foe: number; x: number; y: number; z: number; head: boolean; wax: boolean; damage: number }
  | { t: 'dead'; foe: number } | { t: 'burst'; x: number; z: number } | { t: 'crack'; foe: number }
  | { t: 'wake'; foe: number } | { t: 'rise'; foe: number } | { t: 'swing'; foe: number }
  | { t: 'hurt'; amount: number; x: number; z: number } | { t: 'take'; what: string; amount: number; item: number } | { t: 'full'; what: string }
  | { t: 'door'; door: number } | { t: 'locked'; door: number } | { t: 'flag'; what: string; item: number } | { t: 'say'; line: string } | { t: 'note'; id: string } | { t: 'goal'; goal: string }
  | { t: 'candle'; item: number } | { t: 'throw'; x: number; z: number } | { t: 'splash'; x: number; z: number } | { t: 'phase'; phase: number }
  /** With two players: this one falls or is helped up, and the friend hits someone. */
  | { t: 'down' } | { t: 'up' } | { t: 'sore'; foe: number };

/** What changes the place for both players. */
export type Deed = { k: 'door' | 'item' | 'zone'; i: number } | { k: 'flag'; w: string };
/** What a player did to the dead and to things, for the lead: [0, x, z, far] a noise, [1, foe, damage, hard, push, x, z] a hit, [2, prop, damage] wear, [3, foe, wax] wax that came off. */
export type Act = number[];
export interface Pact { readonly lead: boolean; ask(deed: Deed): void; act(a: Act): void }

export interface Wish { x: number; z: number; run: boolean; fire: boolean; /** The button went down now. */ pull: boolean; reload: boolean; use: boolean; gun?: Gun; /** Degrees to turn. */ yaw: number; pitch: number }
export const still = (): Wish => ({ x: 0, z: 0, run: false, fire: false, pull: false, reload: false, use: false, yaw: 0, pitch: 0 });

/** What a level does: harm to the player, strength of the dead, ammunition found. Everybody plays `LEVEL`; the others are for check-areas.mjs. */
export const LEVELS: { harm: number; foe: number; ammo: number }[] = [{ harm: 0.5, foe: 0.75, ammo: 1.5 }, { harm: 1, foe: 1, ammo: 1 }, { harm: 1.4, foe: 1.15, ammo: 1 }];
export const LEVEL: Level = 1;
/** A night kept from the time when one could choose goes on at the one level there is, the dead as hurt as they were. */
export function settled(s: State): State {
  if (s.level === LEVEL) return s;
  const k = LEVELS[LEVEL].foe / LEVELS[s.level].foe;
  for (const f of s.foes) { f.hp *= k; f.wax *= k; }
  s.level = LEVEL;
  return s;
}

const RAD = Math.PI / 180;
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
export const mid = (cell: number): number => (cell + 0.5) * CELL;
export const cellOf = (v: number): number => Math.floor(v / CELL);
const turnTo = (from: number, to: number, most: number): number => { const d = ((to - from + 540) % 360 + 360) % 360 - 180; return from + clamp(d, -most, most); };
/** What one player takes for both. */
export const forBoth = (what: string): boolean => /^(valve|seal|candle|great|key)/.test(what);
/** Things the player has to reach out for; the rest is taken by walking over it. */
export const byHand = (what: string): boolean => /^(note|valve|seal|candle|great)/.test(what);

export function fresh(area: Area, level: Level, from?: Player): State {
  const start: Player = from ? { ...from, guns: [...from.guns], clip: { ...from.clip }, ammo: { ...from.ammo }, keys: [], hp: Math.max(60, from.hp), wait: 0, reload: 0 }
    : { x: 0, z: 0, yaw: 0, pitch: 0, hp: 100, guns: [], gun: 'pistol', clip: { pistol: 0, coach: 0, arc: 0 }, ammo: { pistol: 0, coach: 0, arc: 0 }, keys: [], wait: 0, reload: 0 };
  Object.assign(start, { x: mid(area.start.x), z: mid(area.start.z), yaw: area.start.yaw, pitch: 0 });
  const foes = area.foes.map((f, i): Foe => ({
    id: i, kind: f.kind, x: mid(f.x), z: mid(f.z), yaw: f.yaw ?? (i * 77) % 360, hp: FOES[f.kind].hp * LEVELS[level].foe, wax: FOES[f.kind].wax * LEVELS[level].foe, group: f.group,
    state: f.group ? 'puddle' : 'idle', t: 0, walked: 0, vx: 0, vz: 0, next: 2, phase: 0,
  }));
  return { area: area.id, level: level, time: 0, player: start, foes: foes, balls: [], taken: [], opened: [], swing: area.doors.map(() => 0), zones: [], flags: [], goal: area.first, said: [], notes: [], kills: 0, shots: 0, hits: 0, deaths: 0, over: '' };
}

export class World {
  events: Event[] = [];
  /** The friend, as far as this machine knows; null in the game for one and while he is away. */
  mate: Player | null = null;
  pact: Pact | null = null;
  /** The Chandler has this many times the strength. */
  big = 1;
  /**
   * With two: how much harder every blow is, because somebody can help, how much faster the dead walk,
   * and how much good the honey does, of which there is a glass for each. */
  sting = 1; haste = 1; honey = 1;
  /** This player stands where the area ends. */
  leaving = false;
  /** What was asked for a moment ago, and when. */
  private asked = new Map<string, number>();
  /** Steps to each player from every cell, for the dead to follow; 9999 where there is no way. */
  private ways: { map: Int16Array<ArrayBufferLike>; from: number; doors: number }[];

  /** Which prop stands on a cell, -1 for none. */
  private propAt: Int16Array<ArrayBufferLike>;
  /** x0, x1, z0, z1 of what is smaller than its cell. */
  private boxes: Record<number, [number, number, number, number]> = {};
  private posts: { x: number; z: number; r: number; y0: number; y1: number; stops: string; prop: number; what: string }[] = [];
  /** Barrels about to burst, and in how many seconds. */
  private fuses = new Map<number, number>();

  readonly area: Area;
  s: State;
  private random: () => number;

  constructor(area: Area, s: State, random: () => number) {
    this.area = area; this.s = s; this.random = random;
    this.ways = [0, 1].map(() => ({ map: new Int16Array(area.w * area.h).fill(9999), from: -1, doors: -1 }));
    this.propAt = new Int16Array(area.w * area.h).fill(-1);
    s.worn ??= {};
    area.props.forEach((p, i) => {
      const post = POSTS[p.what], span = SPAN[p.what];
      if (post) { this.posts.push({ ...post, x: mid(p.x) + post.off[0], z: mid(p.z) + post.off[1], prop: i, what: p.what }); return; }
      const at = p.z * area.w + p.x;
      this.propAt[at] = i;
      // Towards a wall or the next piece of furniture it fills the gap, so that nobody gets caught in between.
      const full = (dx: number, dz: number): boolean => { const c = this.cell(p.x + dx, p.z + dz); return !c || c.high > 0; };
      if (span) this.boxes[at] = [mid(p.x) + (full(-1, 0) ? -1 : span[0]), mid(p.x) + (full(1, 0) ? 1 : span[1]), mid(p.z) + (full(0, -1) ? -1 : span[2]), mid(p.z) + (full(0, 1) ? 1 : span[3])];
    });
    for (const it of area.items) for (const [what, r, high] of STANDS) if (what.test(it.what)) this.posts.push({ x: mid(it.x), z: mid(it.z), r: r, y0: 0, y1: high, stops: 'player', prop: -1, what: it.what });
  }

  copy(): State { return JSON.parse(JSON.stringify(this.s)) as State; }

  // ── the place ──
  cell(cx: number, cz: number): Cell | null { return cx < 0 || cz < 0 || cx >= this.area.w || cz >= this.area.h ? null : this.area.cells[cz * this.area.w + cx]; }
  doorAt(cx: number, cz: number): number { return this.area.doors.findIndex((d) => d.x === cx && d.z === cz); }
  /** How high something solid stands in a cell. */
  high(cx: number, cz: number): number {
    const c = this.cell(cx, cz);
    if (!c) return WALL;
    if (c.high) return c.prop && c.prop in TOUGH && this.broken(this.propAt[cz * this.area.w + cx]) ? 0 : c.high;
    const d = this.doorAt(cx, cz);
    return d >= 0 && this.s.swing[d] < 0.6 ? WALL : 0;
  }

  broken(prop: number): boolean { return (this.s.worn![prop] ?? 0) >= TOUGH[this.area.props[prop].what]; }
  /** Still inside a crate. */
  inside(it: Item): boolean { return this.high(it.x, it.z) > 0; }
  /** The solid part of a cell. */
  private box(cx: number, cz: number): [number, number, number, number] { return this.boxes[cz * this.area.w + cx] ?? [cx * CELL, (cx + 1) * CELL, cz * CELL, (cz + 1) * CELL]; }

  /** Move a circle and slide it along whatever is solid. */
  private slide(o: { x: number; z: number }, dx: number, dz: number, r: number): void {
    const player = o === this.s.player;
    const steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 0.3));
    for (let i = 0; i < steps; i++) {
      o.x += dx / steps; o.z += dz / steps;
      const a = cellOf(o.x), b = cellOf(o.z);
      for (let cz = b - 1; cz <= b + 1; cz++) for (let cx = a - 1; cx <= a + 1; cx++) {
        if (!this.high(cx, cz)) continue;
        const [x0, x1, z0, z1] = this.box(cx, cz), nx = clamp(o.x, x0, x1), nz = clamp(o.z, z0, z1);
        const ex = o.x - nx, ez = o.z - nz, d = Math.hypot(ex, ez);
        if (d >= r) continue;
        if (d > 1e-6) { o.x += (ex / d) * (r - d); o.z += (ez / d) * (r - d); continue; }
        // The middle is inside: out by the nearest side.
        const w = o.x - x0, e = x1 - o.x, s = o.z - z0, n = z1 - o.z, m = Math.min(w, e, s, n);
        if (m === w) o.x = x0 - r; else if (m === e) o.x = x1 + r; else if (m === s) o.z = z0 - r; else o.z = z1 + r;
      }
      for (const q of this.posts) {
        if (q.stops !== 'all' && !(player && q.stops)) continue;
        const ex = o.x - q.x, ez = o.z - q.z, d = Math.hypot(ex, ez), need = r + q.r;
        if (d < need && d > 1e-6) { o.x += (ex / d) * (need - d); o.z += (ez / d) * (need - d); }
      }
    }
  }

  /** How far a straight line gets before something solid, the side it meets and the cell that was in the way. */
  ray(x: number, y: number, z: number, dx: number, dy: number, dz: number, far: number): { d: number; nx: number; nz: number; hit: boolean; cx: number; cz: number } {
    let cx = cellOf(x), cz = cellOf(z), t = 0, byX = true;
    const sx = Math.sign(dx), sz = Math.sign(dz);
    const ax = sx ? CELL / Math.abs(dx) : Infinity, az = sz ? CELL / Math.abs(dz) : Infinity;
    let tx = sx ? ((sx > 0 ? (cx + 1) * CELL - x : x - cx * CELL) / Math.abs(dx)) : Infinity;
    let tz = sz ? ((sz > 0 ? (cz + 1) * CELL - z : z - cz * CELL) / Math.abs(dz)) : Infinity;
    if (dy < 0) far = Math.min(far, y / -dy);
    for (;;) {
      const h = this.high(cx, cz), out = Math.min(tx, tz, far), small = h > 0 && this.boxes[cz * this.area.w + cx];
      if (small) {
        // Something smaller than its cell: the line may still pass beside it.
        const u0 = sx ? (small[sx > 0 ? 0 : 1] - x) / dx : x > small[0] && x < small[1] ? -Infinity : Infinity, u1 = sx ? (small[sx > 0 ? 1 : 0] - x) / dx : Infinity;
        const v0 = sz ? (small[sz > 0 ? 2 : 3] - z) / dz : z > small[2] && z < small[3] ? -Infinity : Infinity, v1 = sz ? (small[sz > 0 ? 3 : 2] - z) / dz : Infinity;
        const from = Math.max(u0, v0), to = Math.min(u1, v1, far);
        if (from >= 0 && from < to) {
          if (y + dy * from < h) return { d: from, nx: u0 > v0 ? -sx : 0, nz: u0 > v0 ? 0 : -sz, hit: true, cx: cx, cz: cz };
          if (y + dy * to < h) return { d: (h - y) / dy, nx: 0, nz: 0, hit: true, cx: cx, cz: cz };
        }
      } else if (h && t > 0) {
        if (y + dy * t < h) return { d: t, nx: byX ? -sx : 0, nz: byX ? 0 : -sz, hit: true, cx: cx, cz: cz };
        // Flying over something low: it may still come down on its top.
        if (y + dy * out < h) return { d: (h - y) / dy, nx: 0, nz: 0, hit: true, cx: cx, cz: cz };
      }
      byX = tx < tz; t = Math.min(tx, tz);
      if (t >= far) return { d: far, nx: 0, nz: 0, hit: dy < 0 && far < 60, cx: -1, cz: -1 };
      if (byX) { cx += sx; tx += ax; } else { cz += sz; tz += az; }
    }
  }

  sees(ax: number, az: number, bx: number, bz: number, y = 1.5): boolean {
    const d = Math.hypot(bx - ax, bz - az);
    return d < 0.01 || this.ray(ax, y, az, (bx - ax) / d, 0, (bz - az) / d, d).d >= d - 0.01;
  }
  /** A body of this width can walk straight from one point to the other. */
  private straight(ax: number, az: number, bx: number, bz: number, r: number): boolean {
    const d = Math.hypot(bx - ax, bz - az) || 1, px = (-(bz - az) / d) * r, pz = ((bx - ax) / d) * r;
    return this.sees(ax + px, az + pz, bx + px, bz + pz, 0.3) && this.sees(ax - px, az - pz, bx - px, bz - pz, 0.3);
  }

  /** Steps from one cell to all others. */
  steps(fx: number, fz: number, out: Int16Array<ArrayBufferLike> = new Int16Array(this.area.w * this.area.h), through?: (door: number) => boolean): Int16Array<ArrayBufferLike> {
    const { w, h } = this.area;
    out.fill(9999);
    const queue = [fz * w + fx];
    out[queue[0]] = 0;
    for (let i = 0; i < queue.length; i++) {
      const at = queue[i], cx = at % w, cz = (at - cx) / w;
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const x = cx + dx, z = cz + dz;
        if (x < 0 || z < 0 || x >= w || z >= h || out[z * w + x] !== 9999) continue;
        if (this.high(x, z)) { const d = this.doorAt(x, z); if (d < 0 || !through?.(d)) continue; }
        out[z * w + x] = out[at] + 1;
        queue.push(z * w + x);
      }
    }
    return out;
  }
  private findWay(): void {
    let doors = this.s.swing.filter((v) => v >= 0.6).length;
    for (const i in this.s.worn) if (this.broken(+i)) doors += 100;
    [this.s.player, this.mate].forEach((p, i) => {
      const way = this.ways[i], at = p ? cellOf(p.z) * this.area.w + cellOf(p.x) : -1;
      if (!p || (at === way.from && doors === way.doors)) return;
      way.from = at; way.doors = doors;
      this.steps(cellOf(p.x), cellOf(p.z), way.map);
    });
  }
  private isUp(p: Player | null): p is Player { return !!p && (!this.pact || p.hp > 0); }
  /** Whom one of the dead goes for: the nearest who stands, and not another one at every step. */
  private prey(f: Foe): Player | null {
    const { player: p } = this.s;
    if (!this.pact) return p;
    const far = [p, this.mate].map((q, i) => (this.isUp(q) ? Math.min(this.ways[i].map[cellOf(f.z) * this.area.w + cellOf(f.x)] * CELL, 900) + Math.hypot(q.x - f.x, q.z - f.z) : Infinity));
    const now = f.goes ?? 0;
    f.goes = far[now] === Infinity || far[1 - now] < far[now] * 0.7 - 1 ? 1 - now : now;
    return far[f.goes] === Infinity ? null : f.goes ? this.mate : p;
  }
  /** The next point on the way from here to the player, or null when there is none. */
  private toward(x: number, z: number, r: number, p: Player): [number, number] | null {
    const w = this.area.w, way = this.ways[p === this.mate ? 1 : 0].map;
    if (this.straight(x, z, p.x, p.z, r)) return [p.x, p.z];
    let cx = cellOf(x), cz = cellOf(z), at = way[cz * w + cx];
    if (at >= 9999) {
      // Pushed into the gap beside some furniture: back to a cell on the way.
      let out: [number, number] | null = null;
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const v = way[(cz + dz) * w + cx + dx]; if (v !== undefined && v < at) { at = v; out = [mid(cx + dx), mid(cz + dz)]; } }
      return out;
    }
    // Look some cells ahead, so that nobody walks in stairs.
    let best: [number, number] | null = null;
    for (let i = 0; i < 6 && at > 0; i++) {
      let found = false;
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const v = way[(cz + dz) * w + cx + dx];
        if (v === undefined || v >= at) continue;
        cx += dx; cz += dz; at = v; found = true;
        break;
      }
      if (!found) break;
      if (best && !this.straight(x, z, mid(cx), mid(cz), r)) break;
      best = [mid(cx), mid(cz)];
    }
    return best;
  }

  // ── what the player does ──
  /** What the use button would do now: a door or an item by hand. */
  reach(): { door?: number; item?: number } | null {
    const { player: p } = this.s, fx = Math.sin(p.yaw * RAD), fz = Math.cos(p.yaw * RAD);
    let best: { door?: number; item?: number } | null = null, near = 2.6;
    const look = (x: number, z: number, what: { door?: number; item?: number }): void => {
      const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz);
      if (d < near && (d < 0.8 || (dx * fx + dz * fz) / d > 0.55)) { near = d; best = what; }
    };
    this.area.items.forEach((it, i) => { if (byHand(it.what) && (!it.need || this.s.flags.includes(it.need)) && !this.s.taken.includes(i) && this.sees(p.x, p.z, mid(it.x), mid(it.z), 2.4)) look(mid(it.x), mid(it.z), { item: i }); });
    this.area.doors.forEach((d, i) => { if (!this.s.opened.includes(i)) look(mid(d.x), mid(d.z), { door: i }); });
    return best;
  }

  private tell(o: { say?: string; goal?: string; wake?: string }): void {
    if (o.say && !this.s.said.includes(o.say)) { this.s.said.push(o.say); this.events.push({ t: 'say', line: o.say }); }
    if (o.goal && o.goal !== this.s.goal) { this.s.goal = o.goal; this.events.push({ t: 'goal', goal: o.goal }); }
    if (o.wake && (!this.pact || this.pact.lead)) this.wakeGroup(o.wake);
  }
  wakeGroup(group: string): void {
    for (const f of this.s.foes) if (f.group === group && f.state === 'puddle') { f.state = 'rise'; f.t = 1.3 + (f.id % 4) * 0.35; this.events.push({ t: 'rise', foe: f.id }); }
  }
  /** Asks for something that happens to both, and not again at every step. */
  private ask(d: Deed): void {
    const key = d.k + ('i' in d ? d.i : d.w), last = this.asked.get(key);
    if (last !== undefined && this.s.time - last < 1.5) return;
    this.asked.set(key, this.s.time);
    this.pact!.ask(d);
  }
  /** It happens, on both machines in the same order. */
  done(d: Deed): void {
    const { s } = this, p = s.player;
    if (d.k === 'door') { if (!s.opened.includes(d.i)) this.open(d.i); }
    else if (d.k === 'zone') { if (!s.zones.includes(d.i)) { s.zones.push(d.i); this.tell(this.area.zones[d.i]); } }
    else if (d.k === 'flag') { if (!s.flags.includes(d.w)) { this.flag(d.w, -1); this.tell({ goal: 'great', say: 'fallen' }); } }
    else {
      const it = this.area.items[d.i], told = (s.told ??= []);
      if (told.includes(d.i)) return;
      told.push(d.i);
      if (forBoth(it.what)) {
        s.taken.push(d.i);
        if (it.what.startsWith('key')) { p.keys.push(it.what); this.events.push({ t: 'take', what: it.what, amount: 1, item: d.i }); }
        else if (it.what === 'candle') { if (p.hp <= 0) this.events.push({ t: 'up' }); p.hp = Math.max(p.hp, 70); this.events.push({ t: 'candle', item: d.i }); }
        else this.flag(it.what, d.i);
      }
      this.tell(it);
      if (it.what === 'great') s.over = 'won';
    }
  }
  /** Back to an earlier state, in the same objects, because the picture holds on to them. */
  back(to: State): void {
    const s = JSON.parse(JSON.stringify(to)) as State, { foes, player } = this.s;
    s.foes.forEach((f, i) => { delete foes[i].goes; Object.assign(foes[i], f); });
    Object.assign(this.s, s, { foes: foes, player: Object.assign(player, s.player) });
    this.fuses.clear(); this.asked.clear(); this.leaving = false;
    for (const w of this.ways) w.from = -1;
  }

  /** Doors held by flags open by themselves when the last flag is set. */
  private flag(what: string, item: number): void {
    this.s.flags.push(what);
    this.events.push({ t: 'flag', what: what, item: item });
    this.area.doors.forEach((d, i) => { if (d.flags && !this.s.opened.includes(i) && d.flags.every((f) => this.s.flags.includes(f))) this.open(i); });
  }
  /** Whether a door asks for something the player does not have. A gun can be the key too. */
  shut(d: Door): boolean { const p = this.s.player; return !!d.flags || (!!d.key && !p.keys.includes(d.key) && !p.guns.some((g) => 'gun-' + g === d.key)); }

  private open(i: number): void { this.s.opened.push(i); this.events.push({ t: 'door', door: i }); this.tell(this.area.doors[i]); }

  private use(): void {
    const at = this.reach(), { player: p } = this.s;
    if (!at) return;
    if (at.door !== undefined) {
      const d = this.area.doors[at.door];
      if (this.shut(d)) this.events.push({ t: 'locked', door: at.door });
      else if (this.pact) this.ask({ k: 'door', i: at.door });
      else this.open(at.door);
      return;
    }
    const i = at.item!, it = this.area.items[i];
    if (this.pact && forBoth(it.what)) { this.ask({ k: 'item', i: i }); return; }
    this.s.taken.push(i);
    if (it.what.startsWith('note')) { this.s.notes.push(it.what); this.events.push({ t: 'note', id: it.what }); }
    else if (it.what === 'candle') { p.hp = Math.max(p.hp, 70); this.events.push({ t: 'candle', item: i }); }
    else this.flag(it.what, i);
    this.story(it, i);
    if (it.what === 'great') this.s.over = 'won';
  }

  /** The words and consequences of an item; with two players they come once, whoever takes it first. */
  private story(it: Item, i: number): void { if (!this.pact) this.tell(it); else if ((it.say || it.goal || it.wake) && !this.s.told?.includes(i)) this.ask({ k: 'item', i: i }); }

  private pick(): void {
    const { player: p, taken } = this.s, more = LEVELS[this.s.level].ammo;
    this.area.items.forEach((it, i) => {
      if (byHand(it.what) || taken.includes(i) || this.inside(it) || Math.hypot(mid(it.x) - p.x, mid(it.z) - p.z) > 1.05) return;
      if (this.pact && forBoth(it.what)) { this.ask({ k: 'item', i: i }); return; }
      let amount = it.amount ?? 1;
      if (it.what === 'heal') {
        if (p.hp >= 100) return;
        amount = Math.round(amount * this.honey);
        p.hp = Math.min(100, p.hp + amount);
      } else if (it.what.startsWith('ammo-')) {
        const g = it.what.slice(5) as Gun;
        if (p.ammo[g] >= GUNS[g].most) return;
        amount = Math.round(amount * more);
        p.ammo[g] = Math.min(GUNS[g].most, p.ammo[g] + amount);
      } else if (it.what.startsWith('gun-')) {
        const g = it.what.slice(4) as Gun;
        if (!p.guns.includes(g)) p.guns.push(g);
        p.clip[g] = GUNS[g].clip;
        p.ammo[g] = Math.min(GUNS[g].most, p.ammo[g] + Math.round(amount * more));
        p.gun = g; p.reload = 0; p.wait = 0.5;
      } else p.keys.push(it.what);
      taken.push(i);
      this.events.push({ t: 'take', what: it.what, amount: amount, item: i });
      this.story(it, i);
    });
  }

  private shoot(dt: number, w: Wish): void {
    const { player: p } = this.s;
    p.wait = Math.max(0, p.wait - dt);
    if (!p.guns.length) return;
    if (w.gun && w.gun !== p.gun && p.guns.includes(w.gun)) { p.gun = w.gun; p.reload = 0; p.wait = 0.3; this.events.push({ t: 'swap', gun: w.gun }); }
    const g = GUNS[p.gun];
    if (p.reload > 0) {
      p.reload -= dt;
      if (p.reload > 0) return;
      const n = Math.min(g.clip - p.clip[p.gun], p.ammo[p.gun]);
      p.clip[p.gun] += n; p.ammo[p.gun] -= n; p.reload = 0;
      this.events.push({ t: 'loaded' });
    }
    if (p.gun === 'arc') {
      if (!w.fire || p.wait > 0) return;
      if (p.ammo.arc <= 0) { if (w.pull) this.strike(); return; }
      p.ammo.arc = Math.max(0, p.ammo.arc - DRINK * dt);
      this.beam(dt);
      return;
    }
    const load = (): void => { if (p.clip[p.gun] < g.clip && p.ammo[p.gun] > 0) { p.reload = g.reload; this.events.push({ t: 'reload', gun: p.gun }); } };
    if (w.reload) { load(); return; }
    if (!w.fire || p.wait > 0) return;
    if (p.clip[p.gun] <= 0) { if (p.ammo[p.gun] > 0) load(); else if (w.pull) this.strike(); return; }
    p.clip[p.gun]--; p.wait = g.wait; this.s.shots++;
    this.events.push({ t: 'shot', gun: p.gun });
    this.noise(p.x, p.z, 18);
    let any = false;
    const sum = new Map<Foe, { damage: number; head: boolean; wax: boolean; x: number; y: number; z: number }>();
    for (let i = 0; i < g.pellets; i++) {
      const a = this.random() * Math.PI * 2, r = Math.sqrt(this.random()) * g.spread;
      const dir = this.aim(Math.cos(a) * r, Math.sin(a) * r), hit = this.meet(dir, g.range);
      if (!hit.foe) { this.knock(hit, g.damage); continue; }
      any = true;
      const v = this.strength(hit.foe, g.damage * (hit.head ? 2.2 : 1) * (p.gun === 'coach' ? clamp(1.25 - hit.d / 18, 0.3, 1) : 1), hit.head);
      const old = sum.get(hit.foe);
      if (old) { old.damage += v.damage; old.head ||= hit.head; } else sum.set(hit.foe, { damage: v.damage, head: hit.head, wax: v.wax, x: hit.x, y: hit.y, z: hit.z });
    }
    if (any) this.s.hits++;
    for (const [f, v] of sum) this.harm(f, v.damage, v, p.gun === 'coach' ? 5 : 1.6);
    if (p.clip[p.gun] <= 0 && p.ammo[p.gun] > 0) p.wait = Math.max(p.wait, 0.3);
  }

  /** With nothing left to shoot, the gun itself has to do. */
  private strike(): void {
    const { player: p } = this.s, dir = this.aim(), at = this.meet(dir, 1.9);
    p.wait = 0.55;
    this.events.push({ t: 'strike' });
    if (at.foe) this.harm(at.foe, this.strength(at.foe, 24, false).damage, { damage: 24, head: false, wax: at.foe.wax > 0, x: at.x, y: at.y, z: at.z }, 4);
    else this.knock(at, 24);
  }

  /** A shot or a blow lands on the place itself. */
  private knock(at: { wall: boolean; what: string; prop: number; x: number; y: number; z: number; nx: number; nz: number }, damage: number): void {
    if (!at.wall) return;
    this.events.push({ t: 'wall', x: at.x, y: at.y, z: at.z, nx: at.nx, nz: at.nz, what: at.what, prop: at.prop });
    this.wear(at.prop, damage);
  }
  wear(prop: number, damage: number): void {
    const what = this.area.props[prop]?.what, tough = TOUGH[what ?? ''];
    if (!tough || this.broken(prop) || this.fuses.has(prop)) return;
    if (this.pact && !this.pact.lead) { this.pact.act([2, prop, damage]); return; }
    const all = (this.s.worn![prop] ?? 0) + damage;
    if (all < tough) this.s.worn![prop] = all;
    else if (what === 'barrel') this.fuses.set(prop, 0.06);
    else this.break(prop);
  }
  /** It breaks; with two players the lead says so. */
  break(prop: number): void {
    const p = this.area.props[prop];
    this.s.worn![prop] = TOUGH[p.what];
    this.events.push({ t: 'broke', prop: prop, what: p.what, x: mid(p.x), z: mid(p.z) });
  }

  /** The direction of view, moved by two small angles in radians. */
  aim(ax = 0, ay = 0): [number, number, number] {
    const { player: p } = this.s, yaw = p.yaw * RAD + ax, pitch = p.pitch * RAD + ay;
    return [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
  }

  /** What a line from the eye meets first. */
  meet([dx, dy, dz]: [number, number, number], range: number): { foe: Foe | null; head: boolean; wall: boolean; d: number; x: number; y: number; z: number; nx: number; nz: number; what: string; prop: number } {
    const { player: p } = this.s, wall = this.ray(p.x, EYE, p.z, dx, dy, dz, range);
    let d = wall.d, foe: Foe | null = null, head = false, solid = wall.hit, { nx, nz } = wall, what = 'floor', prop = -1;
    if (wall.cx >= 0) {
      const door = this.doorAt(wall.cx, wall.cz), c = this.cell(wall.cx, wall.cz);
      what = door >= 0 ? 'door-' + this.area.doors[door].look : c?.prop ?? 'wall';
      if (c?.prop) prop = this.propAt[wall.cz * this.area.w + wall.cx];
    }
    if (dy > 0) {
      // Under a roof the line ends at the ceiling.
      const t = (WALL - EYE) / dy, c = this.cell(cellOf(p.x + dx * t), cellOf(p.z + dz * t));
      if (t < d && c?.floor && !c.floor.startsWith('out-')) { d = t; solid = true; nx = nz = 0; what = 'ceiling'; prop = -1; }
    }
    for (const q of this.posts) {
      const ox = p.x - q.x, oz = p.z - q.z, a = dx * dx + dz * dz, b = ox * dx + oz * dz, k = b * b - a * (ox * ox + oz * oz - q.r * q.r);
      if (k <= 0 || a < 1e-6) continue;
      const t = (-b - Math.sqrt(k)) / a, y = EYE + dy * t;
      if (t > 0 && t < d && y > q.y0 && y < q.y1) { d = t; solid = true; nx = nz = 0; what = q.what; prop = q.prop; }
    }
    for (const f of this.s.foes) {
      if (!alive(f)) continue;
      const k = FOES[f.kind], ox = p.x - f.x, oz = p.z - f.z;
      // The head is a ball, a little generous; the body an upright cylinder.
      const hr = k.radius * (f.kind === 'chandler' ? 0.55 : 0.62), hy = k.height - hr, oy = EYE - hy;
      const b = ox * dx + oy * dy + oz * dz, q = b * b - (ox * ox + oy * oy + oz * oz - hr * hr);
      if (q > 0) { const t = -b - Math.sqrt(q); if (t > 0 && t < d) { d = t; foe = f; head = true; } }
      const a = dx * dx + dz * dz, bb = ox * dx + oz * dz, qq = bb * bb - a * (ox * ox + oz * oz - k.radius * k.radius);
      if (qq > 0 && a > 1e-6) { const t = Math.max(0.01, (-bb - Math.sqrt(qq)) / a), y = EYE + dy * t; if (t < d && y > 0 && y < k.height - hr * 1.7) { d = t; foe = f; head = false; } }
    }
    return { foe: foe, head: head, wall: !foe && solid, d: d, x: p.x + dx * d, y: EYE + dy * d, z: p.z + dz * d, nx: nx, nz: nz, what: what, prop: prop };
  }

  /** What a hit is worth on this one: hard wax in front keeps most of it off. */
  private strength(f: Foe, damage: number, head: boolean): { damage: number; wax: boolean } {
    if (f.wax <= 0) return { damage: f.kind === 'chandler' && f.state === 'stun' ? damage * 1.6 : damage, wax: false };
    const { player: p } = this.s, to = Math.atan2(p.x - f.x, p.z - f.z) / RAD, off = Math.abs(((to - f.yaw + 540) % 360 + 360) % 360 - 180);
    if (f.kind === 'crust' && off > 100) return { damage: damage, wax: false };
    this.melt(f, damage * 0.5);
    return { damage: damage * (head ? 0.5 : 0.25), wax: true };
  }
  /** So much of its wax comes off. */
  melt(f: Foe, wax: number): void {
    if (f.wax <= 0) return;
    if (this.pact && !this.pact.lead) this.pact.act([3, f.id, wax]);
    f.wax -= wax;
    if (f.wax <= 0) this.crack(f);
  }
  private crack(f: Foe): void {
    f.wax = 0;
    this.events.push({ t: 'crack', foe: f.id });
    if (this.pact && !this.pact.lead) return;
    if (f.kind === 'chandler') { f.state = 'stun'; f.t = 4.5; }
  }

  private beam(dt: number): void {
    const { player: p } = this.s, dir = this.aim(), wall = this.ray(p.x, EYE, p.z, dir[0], dir[1], dir[2], GUNS.arc.range).d, at = this.meet(dir, GUNS.arc.range);
    if (at.wall) this.wear(at.prop, GUNS.arc.damage * dt);
    this.noise(p.x, p.z, 8);
    for (const f of this.s.foes) {
      if (!alive(f)) continue;
      const k = FOES[f.kind], dx = f.x - p.x, dz = f.z - p.z, d = Math.hypot(dx, dz);
      if (d > GUNS.arc.range || d - k.radius > wall) continue;
      const along = (dx * dir[0] + dz * dir[2]) / (Math.hypot(dir[0], dir[2]) || 1), side = Math.sqrt(Math.max(0, d * d - along * along));
      if (along < 0 || side > k.radius + 0.12 + d * 0.05) continue;
      if (f.wax > 0) { this.melt(f, GUNS.arc.damage * 1.7 * dt); this.harm(f, GUNS.arc.damage * 0.15 * dt, null, 0); }
      else this.harm(f, GUNS.arc.damage * (f.kind === 'chandler' && f.state === 'stun' ? 1.4 : 1) * dt, null, 0);
    }
  }

  /** A sound brings the dead that can walk here. */
  noise(x: number, z: number, far: number): void {
    if (this.pact && !this.pact.lead) { this.pact.act([0, x, z, far]); return; }
    const steps = (f: Foe): number => { const at = cellOf(f.z) * this.area.w + cellOf(f.x); return Math.min(this.ways[0].map[at], this.ways[1].map[at]); };
    for (const f of this.s.foes) if (f.state === 'idle' && Math.hypot(f.x - x, f.z - z) < far && steps(f) * CELL < far * 1.4) this.wake(f);
  }
  private wake(f: Foe): void { f.state = 'chase'; f.t = 0; this.events.push({ t: 'wake', foe: f.id }); }

  /** `by` is who did it; `hard` hits can stagger. */
  harm(f: Foe, damage: number, at: { damage: number; head: boolean; wax: boolean; x: number; y: number; z: number } | null, push: number, by: { x: number; z: number } = this.s.player, hard = !!at): void {
    if (!alive(f)) return;
    const mine = by === this.s.player, follows = !!this.pact && !this.pact.lead;
    if (follows) this.pact!.act([1, f.id, damage, hard ? 1 : 0, push, by.x, by.z]);
    f.hp -= damage;
    if (at) this.events.push({ t: 'hit', foe: f.id, x: at.x, y: at.y, z: at.z, head: at.head, wax: at.wax, damage: damage });
    else if (!mine && hard) this.events.push({ t: 'sore', foe: f.id });
    if (f.state === 'idle' && !follows) this.wake(f);
    if (f.hp > 0) {
      if (follows) return;
      const k = FOES[f.kind], d = Math.hypot(f.x - by.x, f.z - by.z) || 1;
      if (push && f.kind !== 'chandler') { f.vx += ((f.x - by.x) / d) * push; f.vz += ((f.z - by.z) / d) * push; }
      if (hard && f.kind !== 'chandler' && f.state !== 'rise' && damage > k.hp * 0.3) { f.state = 'stun'; f.t = 0.35; }
      return;
    }
    if (mine) this.s.kills++;
    this.die(f);
  }
  /** One of the dead sinks down. */
  die(f: Foe): void {
    f.state = 'dead'; f.t = 0;
    this.events.push({ t: 'dead', foe: f.id });
    if (f.kind === 'wick') this.burst(f.x, f.z);
    if (f.kind !== 'chandler' || (this.pact && !this.pact.lead)) return;
    for (const o of this.s.foes) if (o !== f && alive(o)) this.harm(o, 9999, null, 0);
    if (this.pact) this.ask({ k: 'flag', w: 'chandler' }); else { this.flag('chandler', -1); this.tell({ goal: 'great', say: 'fallen' }); }
  }
  /** A burning head, or a barrel full of tallow, which is weaker. */
  burst(x: number, z: number, keg = false): void {
    this.events.push({ t: 'burst', x: x, z: z });
    const { player: p } = this.s, d = Math.hypot(p.x - x, p.z - z), far = keg ? 2.8 : BURST;
    if (d < far && this.sees(x, z, p.x, p.z)) this.wound((keg ? 20 : FOES.wick.hurt) * (1.1 - d / far), x, z);
    // The rest of it is up to the lead.
    if (this.pact && !this.pact.lead) return;
    for (const f of this.s.foes) {
      const k = Math.hypot(f.x - x, f.z - z);
      if (!alive(f) || k >= far || !this.sees(x, z, f.x, f.z)) continue;
      if (f.wax > 0) this.melt(f, keg ? 60 : 90); else this.harm(f, (keg ? 75 : 95) * (1.1 - k / far), null, 3);
    }
    // What stands near goes too, one after the other.
    this.area.props.forEach((o, i) => {
      if (!(o.what in TOUGH) || this.broken(i) || this.fuses.has(i)) return;
      const k = Math.hypot(mid(o.x) - x, mid(o.z) - z);
      if (k < 2.9 && this.sees(x, z, mid(o.x), mid(o.z))) { if (o.what === 'barrel') this.fuses.set(i, 0.3); else this.break(i); }
    });
  }
  private fuse(dt: number): void {
    for (const [i, t] of [...this.fuses]) {
      if (t > dt) { this.fuses.set(i, t - dt); continue; }
      const p = this.area.props[i];
      this.fuses.delete(i);
      this.break(i);
      this.noise(mid(p.x), mid(p.z), 16);
      this.burst(mid(p.x), mid(p.z), true);
    }
  }
  wound(amount: number, x: number, z: number): void {
    const { player: p } = this.s;
    if (this.s.over || !this.isUp(p)) return;
    amount *= LEVELS[this.s.level].harm * this.sting;
    p.hp -= amount;
    this.events.push({ t: 'hurt', amount: amount, x: x, z: z });
    if (p.hp > 0) return;
    p.hp = 0; p.reload = 0;
    if (this.pact) this.events.push({ t: 'down' }); else this.s.over = 'dead';
  }

  // ── the dead ──
  private walk(f: Foe, p: Player, speed: number, dt: number): void {
    const to = this.toward(f.x, f.z, Math.min(0.6, FOES[f.kind].radius), p);
    if (!to) return;
    const dx = to[0] - f.x, dz = to[1] - f.z, d = Math.hypot(dx, dz) || 1;
    f.yaw = turnTo(f.yaw, Math.atan2(dx, dz) / RAD, 260 * dt);
    this.slide(f, (dx / d) * speed * dt, (dz / d) * speed * dt, Math.min(0.8, FOES[f.kind].radius));
    f.walked += speed * dt;
  }

  private foe(f: Foe, dt: number): void {
    const k = FOES[f.kind];
    f.t -= dt;
    if (f.vx || f.vz) {
      this.slide(f, f.vx * dt, f.vz * dt, Math.min(0.8, k.radius));
      const keep = Math.exp(-7 * dt);
      f.vx = Math.abs(f.vx) < 0.05 ? 0 : f.vx * keep; f.vz = Math.abs(f.vz) < 0.05 ? 0 : f.vz * keep;
    }
    if (f.state === 'rise') { if (f.t <= 0) f.state = 'chase'; return; }
    if (f.state === 'idle') {
      for (const q of [this.s.player, this.mate]) {
        if (!this.isUp(q)) continue;
        const dx = q.x - f.x, dz = q.z - f.z, off = Math.abs(((Math.atan2(dx, dz) / RAD - f.yaw + 540) % 360 + 360) % 360 - 180);
        if (Math.hypot(dx, dz) < (off < 80 ? 15 : 5) && this.sees(f.x, f.z, q.x, q.z)) { this.wake(f); break; }
      }
      return;
    }
    if (f.state === 'stun') { if (f.t <= 0) f.state = 'chase'; return; }
    // Nobody stands any more: they wait.
    const p = this.prey(f);
    if (!p) { f.state = 'rest'; f.t = 0.5; return; }
    const dx = p.x - f.x, dz = p.z - f.z, d = Math.hypot(dx, dz);
    if (f.kind === 'chandler') { this.boss(f, p, dt, d); return; }
    if (f.state === 'wind') {
      f.yaw = turnTo(f.yaw, Math.atan2(dx, dz) / RAD, 120 * dt);
      if (f.t > 0) return;
      if (f.kind === 'wick') { this.harm(f, 9999, null, 0); return; }
      this.events.push({ t: 'swing', foe: f.id });
      if (d < k.reach + RADIUS + 0.25 && this.sees(f.x, f.z, p.x, p.z)) this.blow(p, k.hurt, f);
      f.state = 'rest'; f.t = k.rest;
      return;
    }
    if (f.state === 'rest') { if (f.t <= 0) f.state = 'chase'; else if (f.kind === 'drip' && d < 4) this.slide(f, (-dx / d) * 2 * dt, (-dz / d) * 2 * dt, k.radius); return; }
    if (d < k.reach + 0.2 && this.sees(f.x, f.z, p.x, p.z)) { f.state = 'wind'; f.t = k.wind; return; }
    this.walk(f, p, k.speed * this.haste * (f.kind === 'wick' && d < 7 ? 1.5 : 1), dt);
  }

  /** A blow that lands. Whether the friend was hit is up to his machine. */
  private blow(p: Player, hurt: number, f: Foe): void { if (p === this.s.player) this.wound(hurt, f.x, f.z); }

  /** The Chandler: throws hot wax from afar, charges, and calls the dead when his shell grows back. */
  private boss(f: Foe, p: Player, dt: number, d: number): void {
    const k = FOES.chandler, dx = p.x - f.x, dz = p.z - f.z;
    const full = k.hp * LEVELS[this.s.level].foe * this.big;
    if (f.phase < 2 && f.hp < full * (f.phase ? 0.33 : 0.67)) {
      f.phase++;
      f.wax = k.wax * LEVELS[this.s.level].foe * 0.8;
      f.state = 'rest'; f.t = 1.6;
      this.events.push({ t: 'phase', phase: f.phase });
      this.wakeGroup('boss' + f.phase);
      return;
    }
    const face = (speed: number): void => { f.yaw = turnTo(f.yaw, Math.atan2(dx, dz) / RAD, speed * dt); };
    if (f.state === 'wind') {
      face(70);
      if (f.t > 0) return;
      this.events.push({ t: 'swing', foe: f.id });
      if (d < k.reach + RADIUS + 0.4) this.blow(p, k.hurt, f);
      f.state = 'rest'; f.t = k.rest;
    } else if (f.state === 'throw') {
      face(140);
      if (f.t > 0) return;
      const n = 1 + f.phase;
      for (let i = 0; i < n; i++) {
        const a = (i - (n - 1) / 2) * 2.4, tx = p.x + (dz / d) * a, tz = p.z - (dx / d) * a, time = clamp(d / 11, 0.7, 1.4);
        this.s.balls.push({ x: f.x, y: 3, z: f.z, vx: (tx - f.x) / time, vy: (-3 + 0.5 * 14 * time * time) / time, vz: (tz - f.z) / time, to: [tx, tz], t: time, ...(this.pact ? { id: Math.round(this.s.time * 100) * 10 + i } : {}) });
      }
      this.events.push({ t: 'throw', x: f.x, z: f.z });
      f.state = 'rest'; f.t = 1.3 - f.phase * 0.25;
    } else if (f.state === 'charge') {
      if (f.t > 1.6) { face(200); return; }
      const a = f.yaw * RAD, ox = f.x, oz = f.z, speed = 9.5;
      this.slide(f, Math.sin(a) * speed * dt, Math.cos(a) * speed * dt, 0.8);
      f.walked += speed * dt;
      if (d < 1.9) { this.blow(p, k.hurt * 1.2, f); f.state = 'rest'; f.t = 1.4; }
      // Running into a wall leaves him dazed for a while.
      else if (Math.hypot(f.x - ox, f.z - oz) < speed * dt * 0.4) { f.state = 'stun'; f.t = 2.6; this.events.push({ t: 'burst', x: f.x + Math.sin(a), z: f.z + Math.cos(a) }); }
      else if (f.t <= 0) { f.state = 'rest'; f.t = 0.8; }
    } else if (f.state === 'rest') { face(90); if (f.t <= 0) f.state = 'chase'; } else {
      f.next -= dt;
      if (d < k.reach) { f.state = 'wind'; f.t = k.wind; return; }
      if (f.next <= 0 && this.sees(f.x, f.z, p.x, p.z)) {
        f.next = 2.6 - f.phase * 0.4;
        if (d > 5 && this.random() < 0.4) { f.state = 'charge'; f.t = 2.5; } else { f.state = 'throw'; f.t = 0.7; }
        return;
      }
      this.walk(f, p, k.speed + f.phase * 0.35, dt);
    }
  }

  private balls(dt: number): void {
    const { player: p } = this.s;
    this.s.balls = this.s.balls.filter((b) => {
      b.t -= dt; b.vy -= 14 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt;
      if (b.y > 0.15 && !(this.high(cellOf(b.x), cellOf(b.z)) > b.y)) return true;
      this.events.push({ t: 'splash', x: b.x, z: b.z });
      const d = Math.hypot(p.x - b.x, p.z - b.z);
      if (d < 1.7) this.wound(18 * (1.2 - d / 1.7), b.x, b.z);
      return false;
    });
  }

  // ── one step of time ──
  step(dt: number, w: Wish): void {
    const { s } = this, p = s.player;
    if (s.over) return;
    s.time += dt;
    p.yaw = (p.yaw + w.yaw + 360) % 360;
    p.pitch = clamp(p.pitch + w.pitch, -80, 80);
    const up = this.isUp(p), lead = !this.pact || this.pact.lead;
    const len = up ? Math.hypot(w.x, w.z) : 0, sin = Math.sin(p.yaw * RAD), cos = Math.cos(p.yaw * RAD);
    if (len > 0.01) {
      const v = ((w.run && w.z > 0.3 ? 5.8 : 4.1) * Math.min(1, len) * dt) / len;
      this.slide(p, (w.x * cos + w.z * sin) * v, (w.z * cos - w.x * sin) * v, RADIUS);
    }
    if (lead) this.findWay();
    s.opened.forEach((d) => { s.swing[d] = Math.min(1, s.swing[d] + dt * 1.6); });
    if (up) {
      if (w.use) this.use();
      this.pick();
      this.shoot(dt, w);
    }
    if (lead) {
      this.fuse(dt);
      for (const f of s.foes) if (f.state !== 'puddle' && f.state !== 'dead') this.foe(f, dt);
      this.apart();
    }
    this.balls(dt);
    if (!up) { this.leaving = false; return; }
    const cx = cellOf(p.x), cz = cellOf(p.z);
    this.leaving = false;
    this.area.zones.forEach((z, i) => {
      if (s.zones.includes(i) || cx < z.x || cz < z.z || cx >= z.x + z.w || cz >= z.z + z.h || (z.need && !s.flags.includes(z.need))) return;
      if (this.pact) { if (z.exit) this.leaving = true; else this.ask({ k: 'zone', i: i }); return; }
      s.zones.push(i);
      this.tell(z);
      if (z.exit && !s.over) s.over = 'exit';
    });
  }

  /** Nobody stands inside another. */
  private apart(): void {
    const list = this.s.foes.filter((f) => alive(f)), crew = [this.s.player, this.mate].filter((p) => this.isUp(p));
    list.forEach((a, i) => {
      for (let j = i + 1; j < list.length; j++) {
        const b = list[j], dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz), need = (FOES[a.kind].radius + FOES[b.kind].radius) * 1.15;
        if (d >= need || d < 1e-4) continue;
        const k = (need - d) / d / 2;
        this.slide(a, -dx * k, -dz * k, 0.3); this.slide(b, dx * k, dz * k, 0.3);
      }
      for (const p of crew) {
        const dx = a.x - p.x, dz = a.z - p.z, d = Math.hypot(dx, dz), need = FOES[a.kind].radius + RADIUS;
        if (d < need && d > 1e-4) this.slide(a, (dx / d) * (need - d), (dz / d) * (need - d), 0.3);
      }
    });
  }
}

/** Up and able to be hit. */
export function alive(f: Foe): boolean { return f.state !== 'dead' && f.state !== 'puddle'; }
