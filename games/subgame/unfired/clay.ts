// The rules of "Unfired" without a picture: water in the clay, hands that change, foes, rooms. All lengths in metres.
export type Shape = 'mallet' | 'hook' | 'plate';
export const SHAPES: Shape[] = ['mallet', 'hook', 'plate'];
export type Part = 'rfist' | 'rarm' | 'lfist' | 'larm' | 'chest' | 'back' | 'belly' | 'head' | 'neck' | 'rleg' | 'lleg' | 'heart';
export const PARTS: Part[] = ['rfist', 'rarm', 'lfist', 'larm', 'chest', 'back', 'belly', 'head', 'neck', 'rleg', 'lleg'];
export const ARMS: Part[] = ['rfist', 'rarm', 'lfist', 'larm'];
export type Small = 'frog' | 'flame' | 'rat' | 'bellows' | 'moss' | 'soldier' | 'bee' | 'mill';
export type Big = 'vat' | 'wheel' | 'kiln';
export type Kind = Small | Big;
export type Glaze = '' | 'green' | 'white' | 'gold';
/** What a new knight has set out to do. */
export type Goal = '' | 'wet' | 'left' | 'legs' | 'bare' | 'whole' | 'fists';
export interface Gear { knead: number; add: number; glaze: number }

export const KIND: Record<Kind, { hp: number; hit: number; rest: number; clay: number; r: number; v: number }> = {
  frog: { hp: 50, hit: 7, rest: 2.6, clay: 5, r: 0.55, v: 1.5 }, flame: { hp: 40, hit: 8, rest: 2.4, clay: 5, r: 0.5, v: 2 },
  rat: { hp: 36, hit: 10, rest: 2, clay: 6, r: 0.55, v: 2.2 }, bellows: { hp: 60, hit: 5, rest: 1.5, clay: 8, r: 0.65, v: 1.1 },
  moss: { hp: 75, hit: 9, rest: 3, clay: 8, r: 0.65, v: 1.3 }, soldier: { hp: 90, hit: 13, rest: 3, clay: 10, r: 0.6, v: 1.3 },
  bee: { hp: 30, hit: 9, rest: 1.8, clay: 6, r: 0.5, v: 2.6 }, mill: { hp: 140, hit: 18, rest: 3.6, clay: 15, r: 0.95, v: 0.8 },
  vat: { hp: 520, hit: 16, rest: 2.6, clay: 60, r: 1.5, v: 0.9 }, wheel: { hp: 900, hit: 18, rest: 2.4, clay: 110, r: 1.5, v: 1.4 }, kiln: { hp: 1400, hit: 15, rest: 2.4, clay: 0, r: 1.8, v: 0 },
};
/** What a foe may do to be pulled by the hook. */
const LIGHT: Kind[] = ['frog', 'flame', 'rat', 'bee', 'moss', 'bellows'];

export interface Floor { foes: Partial<Record<Small, number>>; boss?: Big; k: number; fee: number; pools: number; hots: number; gear: number; at: number; mirror?: boolean; swap?: boolean; turn?: boolean }
export const FLOORS: Floor[] = [
  { foes: { frog: 10 }, k: 1.25, fee: 70, pools: 2, hots: 2, gear: 0, at: 0 },
  { foes: { flame: 10, frog: 6 }, k: 1.3, fee: 100, pools: 2, hots: 2, gear: 1, at: 1, swap: true },
  { foes: { rat: 14, frog: 6 }, k: 1.15, fee: 144, pools: 2, hots: 2, gear: 2, at: 1 },
  { foes: { flame: 8, rat: 8 }, boss: 'vat', k: 1.35, fee: 198, pools: 2, hots: 2, gear: 1, at: 1, mirror: true },
  { foes: { bellows: 12, frog: 8 }, k: 1.6, fee: 176, pools: 1, hots: 1, gear: 4, at: 1 },
  { foes: { moss: 12, rat: 12 }, k: 1.45, fee: 208, pools: 2, hots: 1, gear: 5, at: 2, swap: true },
  { foes: { soldier: 13, flame: 12 }, k: 1.35, fee: 240, pools: 1, hots: 2, gear: 3, at: 1 },
  { foes: { bellows: 8, frog: 10 }, boss: 'wheel', k: 1.5, fee: 304, pools: 1, hots: 1, gear: 4, at: 0, mirror: true, turn: true },
  { foes: { bee: 22, moss: 12 }, k: 1.75, fee: 288, pools: 2, hots: 1, gear: 2, at: 1, mirror: true },
  { foes: { mill: 9, rat: 16 }, k: 1.5, fee: 291, pools: 1, hots: 1, gear: 5, at: 1, mirror: true, swap: true },
  { foes: { soldier: 12, bellows: 12, bee: 12 }, k: 1.6, fee: 358, pools: 1, hots: 1, gear: 3, at: 2, mirror: true, swap: true },
  { foes: { mill: 4, flame: 14 }, boss: 'kiln', k: 1.6, fee: 330, pools: 1, hots: 1, gear: 5, at: 0 },
];
/** Floors after which one part goes into the kiln. */
export const FIRES = [0, 2, 4, 6, 8, 10];
export const COST: Record<keyof Gear, number[]> = { knead: [60, 100, 150, 210, 280, 360, 450, 550], add: [60, 100, 150, 210, 280, 360, 450, 550], glaze: [90, 170, 270, 390, 530] };
/** From which floor on something exists. */
export const RULE = { glaze: 3, shard: 6, colour: 8, toss: 10 };
/** What a blow and a life cost on top of the tables, found with the stand-ins. */
export const TUNE = { hit: 2.2, hp: 1.5, alive: 6 };

export const W = 22, H = 10;
export interface Body {
  fired: Part[]; right: Shape; left: Shape; glaze: Glaze; goal: Goal;
}
export const power = (g: Gear, b: Body): number => (12 + 2.5 * g.knead) * (1 + 0.15 * b.fired.filter((p) => ARMS.includes(p)).length) * (b.fired.includes('heart') ? 1.1 : 1);
export const life = (g: Gear, b: Body): number => Math.round((120 + 15 * g.add) * (1 + 0.08 * (b.goal === 'bare' ? 0 : g.glaze)) * (1 + 0.1 * b.fired.filter((p) => !ARMS.includes(p) && p !== 'heart').length));

export interface Foe { id: number; kind: Kind; x: number; y: number; hp: number; max: number; r: number; state: 'come' | 'walk' | 'wind' | 'act' | 'rest' | 'stun'; t: number; lx: number; ly: number; dx: number; dy: number; tx: number; ty: number; act: string; struck: number[]; big: boolean; grown: number; drink: number; hot: number; flip: number; count: number; shove: number; sx: number; sy: number }
export interface Shot { x: number; y: number; tx: number; ty: number; dx: number; dy: number; t: number; T: number; r: number; hit: number; kind: 'spit' | 'ember' | 'drip'; id: number }
export interface Pool { x: number; y: number; r: number; full: number; t: number }
export interface Hot { x: number; y: number; w: number; h: number; on: boolean }
/** Bars across the way: only wet clay gets through. */
export interface Fence { x: number; y: number; len: number; up: boolean }
export interface Press { x: number; y: number; down: boolean; t: number }
export interface Pot { x: number; y: number; hp: number }
export interface Lump { x: number; y: number; n: number; kind: 'clay' | 'print' | 'shard' }
export interface Fan { x: number; y: number; dx: number; len: number }
export interface Fist { side: 0 | 1; x: number; y: number; dx: number; dy: number; t: number; struck: number[] }
export interface Hand { x: number; y: number; right: boolean; left: boolean; roll: boolean }
export type News =
  | { k: 'swing'; side: 0 | 1; shape: Shape } | { k: 'hit'; x: number; y: number; n: number; how: 'soft' | 'firm' | 'crisp' | 'weak' } | { k: 'ouch'; x: number; y: number; wet: number; chip: boolean } | { k: 'block' } | { k: 'shape'; side: 0 | 1 } | { k: 'cannot'; why: 'dry' | 'fired' | 'fence' }
  | { k: 'fall'; x: number; y: number; kind: Kind } | { k: 'roll' } | { k: 'spit' } | { k: 'splash'; x: number; y: number } | { k: 'ember'; x: number; y: number } | { k: 'clear' } | { k: 'room' } | { k: 'press' } | { k: 'pot'; x: number; y: number; n: number } | { k: 'got'; kind: Lump['kind']; n: number } | { k: 'squeeze' } | { k: 'flip' } | { k: 'spike' } | { k: 'crack'; n: number } | { k: 'stick' } | { k: 'drink' } | { k: 'fizz' } | { k: 'toss' } | { k: 'catch' } | { k: 'wind'; kind: Kind } | { k: 'swap' } | { k: 'mill' } | { k: 'sweet' };
const hyp = Math.hypot, clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Knight {
  x = 1.6; y = 5; lx = 1; ly = 0; wet = 60; hp = 100; max = 100; top = 100; roll = 0; wait = 0; rx = 0; ry = 0; hurt = 0; stuck = 0; fast = 0; guard = [0, 0]; cool = [0, 0]; lock = 0; swing = [0, 0]; hold = [0, 0]; was = [false, false]; away = [0, 0]; shape: Shape[] = ['mallet', 'plate']; through = 0; still = 0;
}
/** One room of a floor, with everything that stands in it. */
interface Room { gear: boolean; last: boolean; list: Small[]; boss?: Big }

export class Clay {
  me = new Knight(); foes: Foe[] = []; shots: Shot[] = []; pools: Pool[] = []; hots: Hot[] = []; fences: Fence[] = []; presses: Press[] = []; pots: Pot[] = []; lumps: Lump[] = []; fans: Fan[] = []; fists: Fist[] = [];
  news: News[] = []; rooms: Room[] = []; room = 0; clear = false; over: '' | 'won' | 'down' = ''; clay = 0; time = 0; turn = false; angle = 0; leak = 0;
  /** What the shelf wants to know: chips, whether the right hand struck, the print, shards. */
  chips = 0; rightUsed = false; print = false; shards = 0; sweets = 0; broken = false; deep = 0;
  private wait: Small[] = []; private id = 1; private swapT = 6; private feed = 0;
  readonly floor: Floor; readonly n: number; readonly body: Body; readonly gear: Gear; readonly rnd: () => number; readonly mode: 'floor' | 'deep'; readonly depth: number;
  constructor(n: number, body: Body, gear: Gear, rnd: () => number, mode: 'floor' | 'deep' = 'floor', depth = 0) {
    this.n = n; this.body = body; this.gear = gear; this.rnd = rnd; this.mode = mode; this.depth = depth;
    this.floor = mode === 'deep' ? this.dream() : FLOORS[n];
    const m = this.me; m.top = m.max = m.hp = life(gear, body); m.shape = [body.right, body.left]; m.wet = n === 0 && mode === 'floor' ? 100 : 60;
    this.plan(); this.enter();
  }
  /** A floor of the bottomless kiln: one room, foes of every kind. */
  private dream(): Floor {
    const all: Small[] = ['frog', 'flame', 'rat', 'bellows', 'moss', 'soldier', 'bee', 'mill'], foes: Partial<Record<Small, number>> = {}, d = this.depth, price: Record<Small, number> = { frog: 2, flame: 2, rat: 2, bellows: 2, moss: 3, soldier: 3, bee: 2, mill: 5 }; let left = 16 + Math.min(10, d);
    const some = [0, 1, 2].map(() => all[Math.floor(this.rnd() * all.length)]); while (left > 0) { const k = some[Math.floor(this.rnd() * 3)]; foes[k] = (foes[k] ?? 0) + 1; left -= price[k]; }
    return { foes, boss: d % 5 === 4 ? (['vat', 'wheel', 'kiln'] as const)[Math.floor(d / 5) % 3] : undefined, k: 1.35 * 1.055 ** d, fee: 40 + 6 * d, pools: 1 + (d % 2), hots: 1 + ((d + 1) % 2), gear: 0, at: 9, swap: d % 3 === 1, turn: d % 5 === 3 };
  }
  private plan(): void {
    const f = this.floor, all: Small[] = []; for (const [k, c] of Object.entries(f.foes) as [Small, number][]) for (let i = 0; i < c; i++) all.push(k);
    for (let i = all.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [all[i], all[j]] = [all[j], all[i]]; }
    if (this.mode === 'deep') { this.rooms = [{ gear: false, last: true, list: f.boss ? all.slice(0, 5) : all, boss: f.boss }]; return; }
    const share = f.boss ? [0.4, 0.45, 0.15] : [0.27, 0.32, 0.41]; let from = 0, q = 0;
    for (let i = 0; i < 4; i++) { if (i === f.at) { this.rooms.push({ gear: true, last: false, list: [] }); continue; } const to = q === 2 ? all.length : from + Math.round(all.length * share[q]); this.rooms.push({ gear: false, last: i === 3, list: all.slice(from, to), boss: i === 3 ? f.boss : undefined }); from = to; q++; }
  }
  say(n: News): void { this.news.push(n); }
  has(p: Part): boolean { return this.body.fired.includes(p); }
  firm(side: 0 | 1): boolean { return this.has(side ? 'lfist' : 'rfist'); }
  get state(): 'wet' | 'firm' | 'dry' { return this.me.wet >= 70 ? 'wet' : this.me.wet >= 35 ? 'firm' : 'dry'; }

  // ───────── Rooms ─────────
  private enter(): void {
    const r = this.rooms[this.room], m = this.me, f = this.floor; m.x = 1.6; m.y = 5; m.lx = 1; m.ly = 0; this.foes = []; this.shots = []; this.fences = []; this.presses = []; this.pots = []; this.lumps = []; this.fans = []; this.pools = []; this.hots = []; this.clear = false; this.swapT = 6; this.turn = false; this.leak = 0; this.wait = [...r.list];
    if (r.gear) this.puzzle(f.gear); else if (r.boss) this.lair(r.boss); else this.yard();
    if (f.mirror && r.gear) for (const l of [this.pools, this.hots, this.presses, this.lumps, this.fans] as { x: number; y: number }[][]) for (const o of l) if (o.x < 12) o.y = H - o.y;
    if (!r.gear) for (let i = 0; i < Math.min(3, r.list.length) - (r.boss ? 3 : 0); i++) this.call(); else m.wet = Math.max(m.wet, this.room === 0 ? m.wet : 50);
    if (this.room) { m.hp = Math.min(m.max, m.hp + m.max * 0.25); }
  }
  private yard(): void {
    const f = this.floor, r = (a: number, b: number): number => a + this.rnd() * (b - a), side = this.rnd() < 0.5;
    if (f.pools > 0) this.pools.push({ x: r(5.5, 8), y: side ? r(2.2, 3.4) : r(6.6, 7.8), r: 1.35, full: 1, t: 1e9 }); if (f.pools > 1) this.pools.push({ x: r(13, 15.5), y: side ? r(6.4, 7.4) : r(2.4, 3.6), r: 1.25, full: 1, t: 1e9 });
    this.hots.push({ x: r(9.5, 11.5), y: side ? r(6.6, 7.4) : r(2.6, 3.4), w: 4, h: 2.8, on: true }); if (f.hots > 1) this.hots.push({ x: r(15.5, 17), y: side ? r(2.4, 3.2) : r(6.4, 7), w: 3.6, h: 2.6, on: true });
    if (f.swap) { if (this.hots.length < 2) this.hots.push({ x: r(16, 17.5), y: side ? 2.8 : 7, w: 4, h: 2.8, on: false }); else this.hots[1].on = false; }
    this.turn = !!f.turn; if (this.turn) this.hots = [{ x: 11, y: 5, w: 4.4, h: 3.4, on: true }];
    // A corner behind bars, with clay in it; on one room of every floor a print of a small hand.
    if (this.n >= 2 && this.mode === 'floor' && !this.turn) { const y = H - 1.2; if (this.pools.every((p) => p.x < 17.4)) { this.fences.push({ x: 18.4, y, len: 2.6, up: true }, { x: 20.2, y: H - 2.5, len: 3.6, up: false }); this.lumps.push({ x: 20.4, y, n: Math.round(6 + this.n * 1.6), kind: 'clay' }); this.hots = this.hots.filter((h) => h.x + h.w / 2 < 18.2 || Math.abs(h.y - y) > 2.6 || ((h.x = 16), true)); if (this.printRoom() === this.room && !this.print) this.lumps.push({ x: 21.2, y, n: 1, kind: 'print' }); } }
    else if (this.n < 2 && this.printRoom() === this.room && this.mode === 'floor') this.lumps.push({ x: 20.8, y: H - 0.8, n: 1, kind: 'print' });
    if (this.mode === 'floor') for (let i = 0; i < 2; i++) this.pots.push({ x: r(4, 17), y: this.rnd() < 0.5 ? 0.9 : H - 0.9, hp: 24 });
    if (this.n === 8 && this.mode === 'floor' && this.room === 0) this.lumps.push({ x: 4, y: 5, n: 1, kind: 'shard' });
  }
  printRoom(): number { for (let i = 0; i < 4; i++) { const r = (this.n * 2 + 1 + i) % 4; if (r !== this.floor.at && !(this.floor.boss && r === 3)) return r; } return 0; }
  private puzzle(no: number): void {
    const fence = (x: number): void => { this.fences.push({ x, y: H / 2, len: H, up: true }); }, pool = (x: number, y: number, r = 1.3): void => { this.pools.push({ x, y, r, full: 1, t: 1e9 }); }, hot = (x: number, y: number, w = 4, h = 3): void => { this.hots.push({ x, y, w, h, on: true }); }, press = (x: number, y: number): void => { this.presses.push({ x, y, down: false, t: 0 }); }, clay = (x: number, y: number): void => { this.lumps.push({ x, y, n: Math.round(5 + this.n * 1.5), kind: 'clay' }); };
    if (no === 0) { fence(5); hot(15, 5, 5, 4); this.pots.push({ x: 9.5, y: 5, hp: 30 }, { x: 18.6, y: 5, hp: 26 }); }
    else if (no === 1) { pool(4.6, 2.6, 1.4); fence(9); hot(14, 2.8); press(18.4, 7.4); clay(13, 8); }
    else if (no === 2) { hot(4.6, 7.4, 4, 3); press(8, 2.6); pool(10.6, 7, 1.3); fence(13); hot(16.6, 3, 3.6, 3); press(19.4, 7); clay(4, 2); }
    else if (no === 3) { pool(4, 7.2); fence(7.4); hot(10.6, 2.8, 3.6, 3); press(10.8, 7.4); pool(13, 5, 1.1); fence(15); hot(17.4, 2.8, 3.6, 3); press(18.6, 7.6); clay(13, 1.4); }
    else if (no === 4) { pool(3.8, 2.4, 1.4); this.fans.push({ x: 6.6, y: 4.6, dx: 1, len: 3.4 }, { x: 6.6, y: 7.2, dx: 1, len: 3.4 }); fence(11.4); hot(15, 2.6, 4, 3); pool(17.6, 6.6, 1.2); press(20, 7.4); clay(9, 9); }
    else { pool(4, 5, 1.4); fence(7.6); hot(11, 5, 4, 3.4); for (const [x, y] of [[16.2, 8], [16.2, 5.5], [18.6, 4.1]] as const) pool(x, y, 1.15); press(19.4, 7.4); press(10.8, 9); clay(9.4, 1.2); }
  }
  private lair(b: Big): void {
    this.make(b, b === 'kiln' ? 14.6 : 15, 5);
    if (b === 'vat') { this.pools.push({ x: 11, y: 2.6, r: 1.6, full: 1, t: 1e9 }, { x: 11, y: 7.6, r: 1.6, full: 1, t: 1e9 }, { x: 18, y: 8, r: 1.4, full: 1, t: 1e9 }); }
    else if (b === 'wheel') { this.turn = true; this.hots.push({ x: 11, y: 5, w: 5.4, h: 3.8, on: true }); for (let i = 0; i < 8; i++) this.pools.push({ x: 11 + Math.cos((i * Math.PI) / 4) * 7.6, y: 5 + Math.sin((i * Math.PI) / 4) * 3.8, r: 1.1, full: 1, t: 1e9 }); }
    else { this.pools.push({ x: 10.6, y: 1.5, r: 1.25, full: 1, t: 1e9 }, { x: 10.6, y: 8.5, r: 1.25, full: 1, t: 1e9 }); }
  }
  private make(kind: Kind, x: number, y: number): Foe {
    const k = KIND[kind], big = kind === 'vat' || kind === 'wheel' || kind === 'kiln', hp = k.hp * this.floor.k * TUNE.hp, f: Foe = { id: this.id++, kind, x, y, hp, max: hp, r: k.r, state: 'come', t: big ? 1.2 : 0.7, lx: -1, ly: 0, dx: -1, dy: 0, tx: x, ty: y, act: '', struck: [], big, grown: 0, drink: 0, hot: 0, flip: 0, count: 0, shove: 0, sx: 0, sy: 0 };
    this.foes.push(f); return f;
  }
  private call(): void { const k = this.wait.shift(); if (!k) return; let x = 0, y = 0, n = 0; do { x = 7 + this.rnd() * 12; y = 1.2 + this.rnd() * 7.6; } while (++n < 20 && (hyp(x - this.me.x, y - this.me.y) < 4 || (x > 17 && this.fences.length > 0))); const f = this.make(k, x, y); f.t += this.rnd() * 0.5; }

  // ───────── The world for one moment ─────────
  step(dt: number, h: Hand): void {
    this.news = []; if (this.over) return; this.time += dt; const m = this.me;
    this.water(dt); this.walk(dt, h); this.hands(dt, h); this.throwing(dt); this.flying(dt);
    for (const f of [...this.foes]) this.foe(f, dt);
    this.foes = this.foes.filter((f) => f.hp > 0); this.apart(dt); this.pick(dt);
    if (this.floor.swap && !this.rooms[this.room].boss && this.hots.length > 1 && !this.rooms[this.room].gear) { this.swapT -= dt; if (this.swapT <= 0) { this.swapT = 6; for (const o of this.hots) o.on = !o.on; this.say({ k: 'swap' }); } }
    if (this.turn) { this.angle += (40 * Math.PI) / 180 * dt; const spin = (o: { x: number; y: number }): void => { const x = o.x - 11, y = (o.y - 5) * 1.5, d = hyp(x, y); if (d > 6.6) return; const a = 0.7 * dt * 0.55, u = x * Math.cos(a) - y * Math.sin(a), v = x * Math.sin(a) + y * Math.cos(a); o.x = 11 + u; o.y = 5 + v / 1.5; }; if (m.roll <= 0) spin(m); for (const f of this.foes) if (f.kind !== 'bee') spin(f); }
    // More of them come while the room still has some.
    this.feed -= dt; const small = this.foes.filter((f) => !f.big).length, room = this.rooms[this.room], most = room.boss ? 2 : TUNE.alive; if (this.wait.length && small < most && this.feed <= 0 && (!room.boss || this.foes.some((f) => f.big && f.hp < f.max * 0.75))) { this.call(); this.feed = room.boss ? 5 : 1.1; }
    if (!this.clear) { if (room.gear ? (this.presses.length ? this.presses.every((p) => p.down) : this.pots.length === 0) : !this.foes.length && !this.wait.length) { this.clear = true; this.shots = []; this.say({ k: 'clear' }); if (room.last) { this.clay += this.floor.fee; this.over = 'won'; } } }
    else if (m.x > W - 1.1 && Math.abs(m.y - 5) < 3) { this.room++; this.enter(); this.say({ k: 'room' }); }
    if (m.hp <= 0) this.over = 'down';
  }
  /** They do not stand inside each other. */
  private apart(dt: number): void { for (const a of this.foes) for (const b of this.foes) if (a.id < b.id && !a.big && !b.big) { const dx = b.x - a.x, dy = b.y - a.y, d = hyp(dx, dy) || 0.1, by = (a.r + b.r) * 1.15 - d; if (by > 0) { const k = (Math.min(by, 1) * 3 * dt) / d; this.shift(a, -dx * k, -dy * k); this.shift(b, dx * k, dy * k); } } }
  private dryness(by: number): void { if (this.has('heart') && by > 0) return; if (this.body.goal === 'wet' && by < 0) by *= 0.4; this.me.wet = clamp(this.me.wet + by, 0, 100); }
  private water(dt: number): void {
    const m = this.me; if (m.roll > 0) return; const p = this.pools.find((q) => q.full > 0.15 && hyp(q.x - m.x, (q.y - m.y) * 1.15) < q.r * (0.4 + 0.6 * q.full)); if (p) { this.dryness(30 * dt); if (m.wet >= 70) m.hp = Math.min(m.max, m.hp + 2 * dt); }
    else if (this.hots.some((o) => o.on && Math.abs(o.x - m.x) < o.w / 2 && Math.abs(o.y - m.y) < o.h / 2)) this.dryness(-8 * dt); else this.dryness(-1 * dt);
    for (const f of this.fans) if (Math.abs(m.y - f.y) < 0.95 && (m.x - f.x) * f.dx > 0 && Math.abs(m.x - f.x) < f.len) this.dryness(-14 * dt);
    const k = this.foes.find((f) => f.kind === 'kiln'); if (k && hyp(k.x - m.x, k.y - m.y) < 4) this.dryness(-3 * dt * (1 - this.body.fired.length / 16));
    for (const q of this.pools) { q.t -= dt; if (q.t > 1e6) q.full = Math.min(1, q.full + dt * 0.05); } this.pools = this.pools.filter((q) => q.t > 0);
  }
  inWater(x: number, y: number): Pool | undefined { return this.pools.find((q) => q.full > 0.15 && hyp(q.x - x, (q.y - y) * 1.15) < q.r * (0.4 + 0.6 * q.full)); }
  onHot(x: number, y: number): boolean { return this.hots.some((o) => o.on && Math.abs(o.x - x) < o.w / 2 && Math.abs(o.y - y) < o.h / 2); }
  private cross(x0: number, y0: number, x1: number, y1: number): Fence | undefined { return this.fences.find((f) => (f.up ? (x0 - f.x) * (x1 - f.x) <= 0 && x0 !== x1 && Math.abs(y1 - f.y) < f.len / 2 + 0.3 : (y0 - f.y) * (y1 - f.y) <= 0 && y0 !== y1 && Math.abs(x1 - f.x) < f.len / 2 + 0.3)); }
  private walk(dt: number, h: Hand): void {
    const m = this.me; m.hurt -= dt; m.wait -= dt; m.stuck -= dt; m.fast -= dt; m.through -= dt; let vx = 0, vy = 0; const l = hyp(h.x, h.y);
    if (h.roll && m.roll <= 0 && m.wait <= 0) { m.roll = 0.3; m.wait = 0.75; m.rx = l > 0.2 ? h.x / l : m.lx; m.ry = l > 0.2 ? h.y / l : m.ly; if (this.state !== 'firm') this.dryness(-5); m.stuck = 0; this.say({ k: 'roll' }); }
    if (m.roll > 0) { m.roll -= dt; vx = m.rx * 10; vy = m.ry * 10; } else if (l > 0.12) { const pool = this.inWater(m.x, m.y), legs = this.has('rleg') && this.has('lleg') ? 1 : this.has('rleg') || this.has('lleg') ? 0.9 : 0.75, v = 4.1 * Math.min(1, l) * (pool ? legs : 1) * (m.stuck > 0 ? 0.35 : 1) * (m.fast > 0 ? 1.4 : 1) * (m.through > 0 ? 0.4 : 1) * (Math.max(...m.guard) > 0 ? 0.6 : 1); vx = (h.x / l) * v; vy = (h.y / l) * v; m.lx = h.x / l; m.ly = h.y / l; }
    let x = clamp(m.x + vx * dt, 0.5, W - 0.5), y = clamp(m.y + vy * dt, 0.4, H - 0.4); const c = this.cross(m.x, m.y, x, m.y), d = this.cross(m.x, m.y, m.x, y);
    for (const [f, on] of [[c, 0], [d, 1]] as const) if (f) { if (m.wet >= 70 && m.roll <= 0) { if (m.through <= -0.4) this.say({ k: 'squeeze' }); m.through = 0.45; if (this.body.glaze === 'gold') m.fast = 3; } else { if (on) y = m.y; else x = m.x; if (m.still <= 0) { m.still = 2.2; this.say({ k: 'cannot', why: 'fence' }); } } }
    m.still -= dt; for (const p of this.pots) { const q = hyp(x - p.x, y - p.y); if (q < 0.95) { x = p.x + ((x - p.x) / (q || 1)) * 0.95; y = p.y + ((y - p.y) / (q || 1)) * 0.95; } }
    for (const f of this.foes) if (f.big) { const q = hyp(x - f.x, y - f.y); if (q < f.r + 0.35) { x = f.x + ((x - f.x) / (q || 1)) * (f.r + 0.35); y = f.y + ((y - f.y) / (q || 1)) * (f.r + 0.35); } }
    m.x = clamp(x, 0.5, W - 0.5); m.y = clamp(y, 0.4, H - 0.4);
  }
  // ───────── Hands ─────────
  private hands(dt: number, h: Hand): void {
    const m = this.me; m.lock -= dt; for (const s of [0, 1] as const) {
      const on = (s ? h.left : h.right) && !(s === 0 && this.body.goal === 'left' && !this.clear), was = m.was[s], firm = this.firm(s), soft = !firm && m.wet >= 60, far = firm && this.n >= RULE.toss && this.mode === 'floor' || (firm && this.mode === 'deep'), slow = soft || (far && m.shape[s] !== 'plate'); m.was[s] = on; m.cool[s] -= dt; m.guard[s] -= dt; m.swing[s] -= dt;
      if (m.away[s] > 0) { m.hold[s] = 0; continue; }
      if (on && !was) { m.hold[s] = 0; if (!slow) this.strike(s); }
      if (on) { m.hold[s] += dt; if (slow && m.hold[s] >= 0.4) { if (soft) { m.shape[s] = SHAPES[(SHAPES.indexOf(m.shape[s]) + 1) % 3]; m.hold[s] = -0.25; this.say({ k: 'shape', side: s }); } else if (m.hold[s] < 50) { m.hold[s] = 99; this.toss(s); } } else if (!slow && m.shape[s] === 'plate') m.guard[s] = Math.max(m.guard[s], 0.08); else if (!slow && m.hold[s] > 0.9 && m.hold[s] < 50 && !firm) { m.hold[s] = 99; this.say({ k: 'cannot', why: 'dry' }); } }
      else { if (was && slow && m.hold[s] >= 0 && m.hold[s] < 0.4) this.strike(s); m.hold[s] = 0; }
    }
  }
  /** How hard the clay is just now. */
  force(side: 0 | 1): number { const s = this.state; return this.firm(side) ? (s === 'dry' ? 1.4 : 1.2) : s === 'wet' ? 0.8 : s === 'firm' ? 1 : 1.6; }
  /** The nearest foe a hand could reach, those in front first. */
  aim(shape: Shape): Foe | null {
    const m = this.me, far = shape === 'hook' ? 3.7 : shape === 'plate' ? 2.4 : 2.1; let best: Foe | null = null, d = 1e9;
    for (const f of this.foes) { if (f.state === 'come' && !f.big) continue; const q = hyp(f.x - m.x, f.y - m.y) - f.r; if (q > far - 0.3) continue; if (f.kind === 'bee' && shape !== 'hook' && f.state !== 'act' && f.state !== 'stun') continue; const c = q + (((f.x - m.x) * m.lx + (f.y - m.y) * m.ly) / (hyp(f.x - m.x, f.y - m.y) || 1) < 0 ? 0.9 : 0); if (c < d) { d = c; best = f; } }
    return best;
  }
  private strike(s: 0 | 1): void {
    const m = this.me, shape = m.shape[s]; if (m.cool[s] > 0 || m.lock > 0 || m.roll > 0) return; const t = this.aim(shape), pot = this.pots.find((p) => hyp(p.x - m.x, p.y - m.y) < 2.4); if (t) { const d = hyp(t.x - m.x, t.y - m.y) || 1; m.lx = (t.x - m.x) / d; m.ly = (t.y - m.y) / d; } else if (pot) { const d = hyp(pot.x - m.x, pot.y - m.y) || 1; m.lx = (pot.x - m.x) / d; m.ly = (pot.y - m.y) / d; }
    m.cool[s] = shape === 'hook' ? 0.75 : 0.67; m.lock = 0.33; m.swing[s] = 0.24; if (s === 0) this.rightUsed = true; this.say({ k: 'swing', side: s, shape }); const p = power(this.gear, this.body) * this.force(s);
    if (shape === 'mallet') { for (const f of [...this.foes]) { if (f.kind === 'bee' && f.state !== 'act' && f.state !== 'stun') continue; if (this.front(f, 1.75, 0.15)) { this.damage(f, p, shape); if (f.kind === 'rat' && f.flip <= 0 && f.hp > 0) { m.hp -= 3 * TUNE.hit; this.say({ k: 'spike' }); } this.push(f, m.lx, m.ly, 0.45); } } }
    else if (shape === 'hook') { if (t) { this.damage(t, p * 0.8, shape); if (t.hp > 0 && LIGHT.includes(t.kind)) { const d = hyp(t.x - m.x, t.y - m.y), k = Math.max(0, d - 1.3); this.push(t, -m.lx, -m.ly, k); if (t.kind === 'rat' && t.flip <= 0) { t.flip = 2.6; t.state = 'stun'; t.t = 2.6; this.say({ k: 'flip' }); } else if (t.kind === 'bee') { t.state = 'stun'; t.t = 1; } else if (t.state === 'wind') { t.state = 'rest'; t.t = 0.7; } } } }
    else { m.guard[s] = Math.max(m.guard[s], 0.55); for (const f of [...this.foes]) if (this.front(f, 1.7, 0.1)) { this.damage(f, p * 0.6, shape); if (f.kind === 'mill' && f.state === 'act') this.turnMill(f); else this.push(f, m.lx, m.ly, f.big ? 0 : 2); } }
    for (const o of [...this.pots]) if (hyp(o.x - m.x, o.y - m.y) < (shape === 'hook' ? 3.4 : 2.1) && (o.x - m.x) * m.lx + (o.y - m.y) * m.ly > 0) { o.hp -= p; this.say({ k: 'hit', x: o.x, y: o.y, n: Math.round(p), how: this.how(s) }); if (o.hp <= 0) this.smash(o); }
  }
  private smash(o: Pot): void { this.pots = this.pots.filter((q) => q !== o); const n = Math.round(2 + this.n * 0.6); this.clay += n; this.say({ k: 'pot', x: o.x, y: o.y, n }); }
  private how(s: 0 | 1): 'soft' | 'firm' | 'crisp' { const f = this.force(s); return f >= 1.4 ? 'crisp' : f < 1 ? 'soft' : 'firm'; }
  private front(f: Foe, far: number, side: number): boolean { const m = this.me, dx = f.x - m.x, dy = f.y - m.y, d = hyp(dx, dy); return d - f.r < far && (d < f.r + 0.3 || (dx * m.lx + dy * m.ly) / d > side); }
  private push(f: Foe, dx: number, dy: number, by: number): void { if (f.big || (f.kind === 'mill' && f.state === 'act') || by <= 0) return; f.shove = 0.18; f.sx = (dx * by) / 0.18; f.sy = (dy * by) / 0.18; }
  private damage(f: Foe, n: number, by: Shape | 'fist' | 'mill' | 'heat'): void {
    if (f.hp <= 0 || (f.state === 'come' && !f.big)) return; const m = this.me; let k = 1, weak = false;
    // The knight who stays wet does no harm with a drier hand.
    if (this.body.goal === 'wet' && m.wet < 60 && (by === 'fist' || by === 'mallet' || by === 'hook' || by === 'plate')) { this.say({ k: 'hit', x: f.x, y: f.y, n: 0, how: 'weak' }); return; }
    if (f.kind === 'soldier' && by !== 'mallet' && by !== 'fist' && by !== 'mill') { k = 0.2; weak = true; } if (f.kind === 'mill' && by !== 'mill') k = 0.75;
    if (f.kind === 'rat' && f.flip > 0) k = 1.5; if (f.kind === 'bellows' && by !== 'heat' && by !== 'mill' && (m.x - f.x) * f.lx + (m.y - f.y) * f.ly < 0) k = 2; if (f.kind === 'vat' && f.count >= 3) k = 1.3; if (f.kind === 'flame' && this.state === 'wet' && by !== 'mill') k = 1.4;
    const dry = this.state === 'dry' && m.wet >= 1 && by !== 'mill' && by !== 'heat' && k > 1; if (dry) { this.sweets++; this.say({ k: 'sweet' }); } const v = n * k; f.hp -= v; if (by !== 'heat') this.say({ k: 'hit', x: f.x, y: f.y, n: Math.round(v), how: weak ? 'weak' : by === 'mill' ? 'firm' : n / power(this.gear, this.body) >= 1.05 ? 'crisp' : this.state === 'wet' ? 'soft' : 'firm' });
    if (f.kind === 'vat') { const c = f.hp < f.max * 0.25 ? 3 : f.hp < f.max * 0.5 ? 2 : f.hp < f.max * 0.75 ? 1 : 0; if (c > f.count) { f.count = c; this.say({ k: 'crack', n: c }); if (c === 3) { this.pools = []; this.hots = [{ x: 7, y: 3, w: 4.4, h: 3, on: true }, { x: 14, y: 7, w: 4.4, h: 3, on: true }]; } } }
    if (f.hp <= 0) { this.clay += KIND[f.kind].clay; this.say({ k: 'fall', x: f.x, y: f.y, kind: f.kind }); if (f.kind === 'soldier' && this.shards === 0 && this.n >= RULE.shard && this.rnd() < 0.2) this.lumps.push({ x: f.x, y: f.y, n: 1, kind: 'shard' }); if (f.big) { for (const o of this.foes) if (!o.big) { o.hp = 0; this.say({ k: 'fall', x: o.x, y: o.y, kind: o.kind }); } this.wait = []; } }
  }
  private toss(s: 0 | 1): void { const m = this.me, t = [...this.foes].filter((f) => f.state !== 'come').sort((a, b) => hyp(a.x - m.x, a.y - m.y) - hyp(b.x - m.x, b.y - m.y))[0]; let dx = m.lx, dy = m.ly; if (t && hyp(t.x - m.x, t.y - m.y) < 7) { const d = hyp(t.x - m.x, t.y - m.y) || 1; dx = (t.x - m.x) / d; dy = (t.y - m.y) / d; m.lx = dx; m.ly = dy; } m.away[s] = 2; if (s === 0) this.rightUsed = true; this.fists.push({ side: s, x: m.x, y: m.y, dx, dy, t: 0, struck: [] }); this.say({ k: 'toss' }); }
  private throwing(dt: number): void {
    const m = this.me; for (const o of this.fists) { o.t += dt; m.away[o.side] = Math.max(0.01, 2 - o.t); if (o.t < 0.55) { o.x += o.dx * 11 * dt; o.y += o.dy * 11 * dt; } else { const u = clamp((o.t - 0.55) / 1.4, 0, 1), k = 1 - Math.pow(1 - Math.min(1, dt * (1 + u * 9)), 1); o.x += (m.x - o.x) * k; o.y += (m.y - o.y) * k; if (o.struck[0] !== -1) o.struck = [-1]; } for (const f of [...this.foes]) if (!o.struck.includes(f.id) && hyp(f.x - o.x, f.y - o.y) < f.r + 0.5) { o.struck.push(f.id); this.damage(f, power(this.gear, this.body) * this.force(o.side) * 1.5, 'fist'); } if (o.t >= 2) { m.away[o.side] = 0; this.say({ k: 'catch' }); } }
    this.fists = this.fists.filter((o) => o.t < 2);
  }
  // ───────── Blows against the knight ─────────
  /** Returns true when it struck; `wet` is what it does to the water in the clay. */
  private blow(f: Foe | null, hit: number, dx: number, dy: number, wet = 0): boolean {
    const m = this.me; if (m.roll > 0 || m.hurt > 0 || this.over) return false; const d = hyp(dx, dy) || 1, face = -((dx / d) * m.lx + (dy / d) * m.ly);
    if (Math.max(...m.guard) > 0 && face > 0.2) { m.hurt = 0.15; this.say({ k: 'block' }); if (f && !f.big) { this.push(f, m.lx, m.ly, 2); if (f.kind !== 'mill') { f.state = 'stun'; f.t = 1.1; } } if (wet > 0) this.dryness(wet * 0.5); if (!f?.big) return false; hit *= 0.4; }
    const s = this.state, chip = s === 'dry'; m.hp -= hit * this.floor.k * TUNE.hit * (s === 'wet' ? 0.7 : s === 'firm' ? 0.8 : 1); m.hurt = 0.6; if (chip) { this.chips++; m.max = Math.max(m.top * 0.5, m.max - (this.body.glaze === 'white' ? 2 : 4)); m.hp = Math.min(m.hp, m.max); if (this.body.goal === 'whole') this.broken = true; } if (wet && !(wet < 0 && this.body.glaze === 'green')) this.dryness(wet); this.say({ k: 'ouch', x: m.x, y: m.y, wet, chip }); return true;
  }
  private flying(dt: number): void {
    const m = this.me; for (const o of this.shots) { o.t += dt; if (o.t < o.T) continue; const d = hyp(m.x - o.tx, m.y - o.ty); if (o.kind === 'ember') { this.say({ k: 'ember', x: o.tx, y: o.ty }); if (d < o.r) this.blow(null, o.hit, m.x - o.tx, m.y - o.ty, -12); } else { this.say({ k: 'splash', x: o.tx, y: o.ty }); if (d < o.r) this.blow(null, o.hit, m.x - o.tx, m.y - o.ty, 15); if (o.kind === 'drip' && this.pools.length < 7) this.pools.push({ x: o.tx, y: o.ty, r: 1.1, full: 1, t: 9 }); } }
    this.shots = this.shots.filter((o) => o.t < o.T);
  }
  private pick(dt: number): void {
    const m = this.me; for (const l of [...this.lumps]) if (hyp(l.x - m.x, l.y - m.y) < 1) { this.lumps = this.lumps.filter((q) => q !== l); if (l.kind === 'clay') this.clay += l.n; else if (l.kind === 'print') this.print = true; else this.shards++; this.say({ k: 'got', kind: l.kind, n: l.n }); }
    for (const p of this.presses) if (!p.down) { if (hyp(p.x - m.x, p.y - m.y) < 0.95) { if (m.wet < 35) { p.t += dt; if (p.t > 0.5) { p.down = true; this.say({ k: 'press' }); } } else if (m.still <= 0) { m.still = 2.4; this.say({ k: 'cannot', why: 'dry' }); } } else p.t = 0; }
  }
  // ───────── Foes ─────────
  private go(f: Foe, tx: number, ty: number, v: number, dt: number): void {
    const dx = tx - f.x, dy = ty - f.y, d = hyp(dx, dy); if (d < 0.05) return; f.lx = dx / d; f.ly = dy / d; const s = Math.min(d, v * dt); this.shift(f, (dx / d) * s, (dy / d) * s);
  }
  private shift(f: Foe, dx: number, dy: number): boolean { const x = clamp(f.x + dx, f.r, W - f.r), y = clamp(f.y + dy, f.r * 0.7, H - f.r * 0.7), stop = f.kind !== 'bee' && !!this.cross(f.x, f.y, x, y); if (!stop) { f.x = x; f.y = y; } return stop || x !== f.x || Math.abs(x - (f.x)) > 1e-6 || x === f.r || x === W - f.r || y === f.r * 0.7 || y === H - f.r * 0.7; }
  private turnMill(f: Foe): void { const m = this.me; f.dx = m.lx; f.dy = m.ly; f.lx = m.lx; f.t = Math.max(f.t, 1.4); f.count = 1; f.struck = []; this.say({ k: 'block' }); }
  private foe(f: Foe, dt: number): void {
    const m = this.me, k = KIND[f.kind], dx = m.x - f.x, dy = m.y - f.y, d = hyp(dx, dy) || 1; f.t -= dt; f.flip -= dt;
    if (f.shove > 0) { f.shove -= dt; this.shift(f, f.sx * dt, f.sy * dt); if (f.kind === 'flame' && this.inWater(f.x, f.y) && f.shove <= 0) { this.say({ k: 'fizz' }); this.damage(f, f.hp + 1, 'heat'); return; } }
    if (f.kind === 'moss' && this.onHot(f.x, f.y)) { this.damage(f, 9 * this.floor.k * dt, 'heat'); f.grown = Math.max(0, f.grown - dt * 0.4); if (f.hp <= 0) return; }
    if (f.state === 'come') { if (f.t <= 0) { f.state = 'rest'; f.t = 0.4 + this.rnd() * 1; } return; }
    if (f.state === 'stun') { if (f.t <= 0) { f.state = 'walk'; f.t = 0.5; } return; }
    if (f.big) { this.boss(f, dt, dx, dy, d); return; }
    if (f.state === 'rest') { if (f.kind !== 'mill' && f.kind !== 'bee') { const a = f.id * 2.4 + this.time * 0.4; this.go(f, m.x + Math.cos(a) * 4, m.y + Math.sin(a) * 3, k.v * 0.5, dt); } else if (f.kind === 'bee') { const a = f.id + this.time * 1.1; this.go(f, m.x + Math.cos(a) * 3.2, m.y + Math.sin(a) * 2.4, k.v, dt); } f.lx = dx / d; f.ly = dy / d; if (f.t <= 0) { f.state = 'walk'; f.t = 3; } return; }
    if (f.state === 'walk') this.approach(f, dt, dx, dy, d);
    else if (f.state === 'wind') { f.lx = f.dx; f.ly = f.dy; if (f.t <= 0) this.start(f, dx, dy, d); }
    else this.act(f, dt, dx, dy, d);
  }
  private wind(f: Foe, t: number, dx: number, dy: number): void { const d = hyp(dx, dy) || 1; f.state = 'wind'; f.t = t; f.dx = dx / d; f.dy = dy / d; f.struck = []; this.say({ k: 'wind', kind: f.kind }); }
  private rest(f: Foe, more = 1): void { f.state = 'rest'; f.t = Math.max(0.3, KIND[f.kind].rest * more - 0.9) * (0.85 + this.rnd() * 0.3); }
  private approach(f: Foe, dt: number, dx: number, dy: number, d: number): void {
    const m = this.me, k = KIND[f.kind];
    if (f.kind === 'moss' && f.grown < 3) { const p = this.pools.filter((q) => q.full > 0.4).sort((a, b) => hyp(a.x - f.x, a.y - f.y) - hyp(b.x - f.x, b.y - f.y))[0]; if (p && hyp(p.x - f.x, p.y - f.y) < d + 2 && this.onHot(f.x, f.y) === false) { this.go(f, p.x, p.y, k.v * 1.3, dt); if (hyp(p.x - f.x, p.y - f.y) < 0.6) { f.drink += dt; p.full -= dt * 0.55; if (f.drink > 0.9) { f.drink = 0; f.grown++; f.hp += 20 * this.floor.k; f.max += 20 * this.floor.k; this.say({ k: 'drink' }); } } return; } }
    if (f.kind === 'frog') { if (d > 6) this.go(f, m.x, m.y, k.v, dt); if (d < 6.5 || f.t <= 0) { f.tx = m.x; f.ty = m.y; this.wind(f, 0.55, dx, dy); } return; }
    if (f.kind === 'bellows') { this.go(f, m.x, m.y, k.v, dt); if (d < 4.2) this.wind(f, 0.5, dx, dy); return; }
    if (f.kind === 'mill') { this.go(f, m.x, m.y, k.v, dt); if (f.t < 2.2) this.wind(f, 0.8, dx, dy); return; }
    this.go(f, m.x, m.y, k.v, dt); const near = f.kind === 'rat' ? 4.2 : f.kind === 'bee' ? 4 : f.kind === 'flame' ? 3 : f.kind === 'moss' ? 2 : 2.2; if (d < near) this.wind(f, f.kind === 'soldier' ? 0.75 : 0.5, dx, dy);
  }
  private start(f: Foe, dx: number, dy: number, d: number): void {
    f.state = 'act'; f.struck = []; if (f.kind === 'frog') { const m = this.me; this.shots.push({ x: f.x, y: f.y, tx: f.tx + (m.x - f.tx) * 0.35, ty: f.ty + (m.y - f.ty) * 0.35, dx: 0, dy: 0, t: 0, T: 0.7, r: 1, hit: KIND.frog.hit, kind: 'spit', id: this.id++ }); this.say({ k: 'spit' }); f.t = 0.2; } else if (f.kind === 'flame') f.t = 0.45; else if (f.kind === 'rat') f.t = 0.7; else if (f.kind === 'bellows') f.t = 1.3; else if (f.kind === 'moss') f.t = 0.3; else if (f.kind === 'soldier') f.t = 0.25; else if (f.kind === 'bee') f.t = 0.7; else { f.t = 2.2; f.count = 0; } void dx; void dy; void d;
  }
  private act(f: Foe, dt: number, dx: number, dy: number, d: number): void {
    const m = this.me, k = KIND[f.kind], touch = (wet = 0): void => { if (!f.struck.includes(0) && d < f.r + 0.55) { if (m.roll > 0) return; f.struck.push(0); this.blow(f, k.hit, dx, dy, wet); } };
    if (f.kind === 'flame') { this.shift(f, f.dx * 7 * dt, f.dy * 7 * dt); touch(-12); if (this.inWater(f.x, f.y) && f.t < 0.1 && this.rnd() < 0.5) { this.say({ k: 'fizz' }); this.damage(f, f.hp + 1, 'heat'); return; } }
    else if (f.kind === 'rat') { this.shift(f, f.dx * 7.4 * dt, f.dy * 7.4 * dt); touch(); }
    else if (f.kind === 'bee') { this.shift(f, f.dx * 6.6 * dt, f.dy * 6.6 * dt); if (!f.struck.includes(0) && d < f.r + 0.5 && m.roll <= 0) { f.struck.push(0); if (this.blow(f, k.hit, dx, dy) && this.state === 'wet' && !this.has('head')) { m.stuck = 2; this.say({ k: 'stick' }); f.state = 'stun'; f.t = 1.6; return; } } }
    else if (f.kind === 'bellows') { if (d < 5 && (dx * f.dx + dy * f.dy) / d > 0.86) { this.dryness(-10 * dt); if (m.roll <= 0 && Math.max(...m.guard) <= 0) { m.x = clamp(m.x + f.dx * 1.3 * dt, 0.5, W - 0.5); m.y = clamp(m.y + f.dy * 1.3 * dt, 0.4, H - 0.4); } if (!f.struck.includes(0) && d < 2.6) { f.struck.push(0); this.blow(f, k.hit, dx, dy, -5); } } }
    else if (f.kind === 'moss' || f.kind === 'soldier') { this.shift(f, f.dx * 3 * dt, f.dy * 3 * dt); if (!f.struck.includes(0) && d < f.r + (f.kind === 'soldier' ? 1.5 : 1.1) + f.grown * 0.15 && (dx * f.dx + dy * f.dy) / d > 0.2 && m.roll <= 0) { f.struck.push(0); this.blow(f, k.hit * (1 + f.grown * 0.12), dx, dy); } }
    else if (f.kind === 'mill') { const wall = this.shift(f, f.dx * 5.6 * dt, f.dy * 5.6 * dt); void wall; touch(); for (const o of this.foes) if (o !== f && !o.big && !f.struck.includes(o.id) && hyp(o.x - f.x, o.y - f.y) < f.r + o.r) { f.struck.push(o.id); this.say({ k: 'mill' }); this.damage(o, 60 * this.floor.k * (f.count ? 1.5 : 1), 'mill'); this.push(o, f.dx, f.dy, 1.5); } if (f.x <= f.r + 0.01 || f.x >= W - f.r - 0.01 || f.y <= f.r * 0.7 + 0.01 || f.y >= H - f.r * 0.7 - 0.01) { f.state = 'stun'; f.t = f.count ? 2.4 : 1.4; if (f.count) this.damage(f, 40 * this.floor.k, 'mill'); f.count = 0; return; } }
    if (f.t <= 0) this.rest(f);
  }
  /** The three large ones. */
  private boss(f: Foe, dt: number, dx: number, dy: number, d: number): void {
    const m = this.me, k = KIND[f.kind], hit = k.hit, hard = f.hp < f.max * 0.5;
    if (f.state === 'rest') { f.lx = dx / d; f.ly = dy / d; if (k.v && d > f.r + 1.2) this.go(f, m.x, m.y, k.v, dt); if (f.t <= 0) { f.drink = (f.drink + 1) % 6; const near = d < f.r + 2, list = f.kind === 'vat' ? ['wave', 'rain', 'wave', 'jump', 'rain', 'wave'] : f.kind === 'wheel' ? ['sweep', 'dash', 'sweep', 'dash', 'dash', 'sweep'] : ['breath', 'ember', 'breath', 'ember', 'ring', 'ember']; f.act = list[f.drink]; if (f.act === 'wave' && !near) f.act = 'jump'; if (f.act === 'sweep' && !near) f.act = 'dash'; if (f.act === 'breath' && d > 6.5) f.act = 'ember'; f.tx = m.x; f.ty = m.y; this.wind(f, f.act === 'ember' || f.act === 'rain' ? 0.6 : 0.85, dx, dy); } return; }
    if (f.state === 'walk') { f.state = 'rest'; return; }
    if (f.state === 'wind') { f.lx = f.dx; f.ly = f.dy; if (f.act === 'jump' && f.t > 0.4) { f.tx = m.x; f.ty = m.y; } if (f.t <= 0) { f.state = 'act'; f.struck = []; f.t = f.act === 'jump' ? 0.6 : f.act === 'dash' ? 0.9 : f.act === 'breath' ? 1 : f.act === 'ring' ? 1 : 0.35; const kind = f.kind === 'kiln' ? 'ember' : 'drip'; if (f.act === 'rain' || f.act === 'ember') for (let i = 0; i < (hard ? 5 : 3); i++) { const a = this.rnd() * 6.3, q = i ? 1.4 + this.rnd() * 2 : 0; this.shots.push({ x: f.x, y: f.y, tx: clamp(m.x + Math.cos(a) * q, 1, W - 1), ty: clamp(m.y + Math.sin(a) * q, 0.8, H - 0.8), dx: 0, dy: 0, t: 0, T: 0.9 + i * 0.14, r: 1.15, hit: hit * 0.7, kind, id: this.id++ }); } if (f.act === 'rain') this.say({ k: 'spit' }); } return; }
    if (f.act === 'jump') { const v = dt / Math.max(dt, f.t + dt); f.x += (clamp(f.tx, 2, W - 2) - f.x) * v; f.y += (clamp(f.ty, 1.4, H - 1.4) - f.y) * v; if (f.t <= 0) { this.say({ k: 'splash', x: f.x, y: f.y }); if (hyp(m.x - f.x, m.y - f.y) < f.r + 0.9) this.blow(f, hit, m.x - f.x, m.y - f.y, 15); } }
    else if (f.act === 'dash') { this.shift(f, f.dx * 9 * dt, f.dy * 9 * dt); if (!f.struck.length && d < f.r + 0.6 && m.roll <= 0) { f.struck.push(0); this.blow(f, hit, dx, dy); } }
    else if (f.act === 'wave' || f.act === 'sweep') { if (!f.struck.length && d < f.r + (f.act === 'wave' ? 1.9 : 2.1) && m.roll <= 0) { f.struck.push(0); this.blow(f, hit, dx, dy, f.act === 'wave' ? 15 : 0); } }
    else if (f.act === 'breath') { if (!f.struck.length && d < 6 && (dx * f.dx + dy * f.dy) / d > 0.88 && m.roll <= 0) { f.struck.push(0); this.blow(f, hit, dx, dy, -10); } }
    else if (f.act === 'ring') { const r = f.r + (1 - f.t) * 6; if (!f.struck.length && Math.abs(d - r) < 0.5 && m.roll <= 0) { f.struck.push(0); this.blow(f, hit * 0.8, dx, dy, -10); } }
    if (f.t <= 0) { f.state = 'rest'; f.t = Math.max(0.5, (k.rest - 1.2) * (hard ? 0.8 : 1)); if (f.kind === 'wheel' && f.act === 'dash') { f.state = 'stun'; f.t = 1.3; } }
  }
}
