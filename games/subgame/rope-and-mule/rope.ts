// The rules without a picture: two ends of one rope, what the rope runs round, and the stone beasts of twenty valleys.
//
// The rope is no chain of links. It is the shortest line between its two ends round everything it has caught on, so it can
// never shiver or slip through a rock: a list of catches, each with the angle by which the rope lies round it. An angle of a
// full circle is one turn. Metres and seconds; x runs along the path, y into the picture. No constructor shorthand, for
// check.mjs runs this file in node as it stands.

export const W = 24, H = 10, TAU = Math.PI * 2;
export type Kind = 'hopper' | 'ram' | 'mole' | 'kite' | 'goat' | 'roller' | 'snake' | 'slab' | 'bigram' | 'kite3' | 'guard' | 'lord';
export interface Sort { hp: number; hit: number; wait: number; pay: number; r: number; speed: number; big?: boolean }
export const KIND: Record<Kind, Sort> = {
  hopper: { hp: 40, hit: 7, wait: 1.8, pay: 5, r: 0.45, speed: 2.4 }, ram: { hp: 90, hit: 14, wait: 3, pay: 8, r: 0.6, speed: 2.2 }, mole: { hp: 70, hit: 11, wait: 2.8, pay: 8, r: 0.5, speed: 3.6 }, kite: { hp: 60, hit: 9, wait: 2.2, pay: 8, r: 0.55, speed: 2.8 },
  goat: { hp: 110, hit: 12, wait: 2.6, pay: 10, r: 0.6, speed: 2.6 }, roller: { hp: 140, hit: 18, wait: 4, pay: 12, r: 0.7, speed: 4.4 }, snake: { hp: 80, hit: 13, wait: 2, pay: 11, r: 0.5, speed: 2.5 }, slab: { hp: 260, hit: 22, wait: 4.2, pay: 22, r: 0.8, speed: 1.3 },
  bigram: { hp: 900, hit: 22, wait: 3.2, pay: 120, r: 1.2, speed: 1.6, big: true }, kite3: { hp: 1500, hit: 20, wait: 5, pay: 70, r: 0.9, speed: 2.6, big: true }, guard: { hp: 2200, hit: 24, wait: 3.6, pay: 130, r: 1.1, speed: 1.2, big: true }, lord: { hp: 2500, hit: 21, wait: 3, pay: 150, r: 1.5, speed: 1.1, big: true },
};
export type GearName = 'plank' | 'drag' | 'gap' | 'posts' | 'wind' | 'fill' | 'dark' | 'zip' | 'ice' | 'hoist' | 'door' | 'climb' | 'snow' | 'mix';
export interface Valley { foes: Partial<Record<Kind, number>>; gear: GearName; boss?: Kind; k: number; fee: number; most: number; side?: boolean }
const v = (gear: GearName, k: number, fee: number, most: number, foes: Valley['foes'], boss?: Kind): Valley => ({ gear, k, fee, most, foes, boss });
/** Sixteen valleys of the road, then the four side roads, one for each mountain. */
export const VALLEYS: Valley[] = [
  v('plank', 0.8, 60, 2, { hopper: 12, ram: 4 }), v('drag', 0.8, 70, 3, { ram: 10, hopper: 8 }), v('gap', 0.9, 84, 3, { ram: 8, mole: 10 }), v('posts', 1.05, 120, 3, { hopper: 8, ram: 4 }, 'bigram'),
  v('wind', 1.35, 103, 4, { kite: 14, hopper: 10 }), v('fill', 1.15, 102, 4, { roller: 8, goat: 6 }), v('dark', 1.4, 134, 4, { mole: 14, snake: 6 }), v('zip', 1.2, 150, 4, { kite: 10, goat: 4 }, 'kite3'),
  v('ice', 1.3, 170, 4, { goat: 12, ram: 10 }), v('hoist', 1.5, 171, 5, { snake: 14, hopper: 16 }), v('door', 1.5, 171, 4, { slab: 7, mole: 10 }), v('posts', 1.2, 230, 4, { snake: 8, goat: 6 }, 'guard'),
  v('climb', 1.5, 211, 4, { kite: 16, goat: 10 }), v('snow', 1.6, 213, 4, { slab: 7, roller: 10 }), v('mix', 1.55, 250, 5, { slab: 6, snake: 12, kite: 12 }), v('climb', 1.2, 143, 4, { ram: 8, slab: 3 }, 'lord'),
  { ...v('posts', 1, 160, 4, { ram: 14, hopper: 8 }), side: true }, { ...v('fill', 1.45, 240, 4, { goat: 8, kite: 12 }), side: true }, { ...v('gap', 1.7, 330, 5, { mole: 12, slab: 5 }), side: true }, { ...v('snow', 1.9, 420, 5, { roller: 8, goat: 10, slab: 3 }), side: true },
];
export interface Bag { twist: number; splice: number; pad: number; feed: number }
export const COST: Record<keyof Bag, number[]> = { twist: [90, 140, 200, 270, 350, 440, 540, 650, 770, 900], splice: [120, 200, 300, 420, 560, 720], pad: [80, 130, 190, 260, 340, 430, 530, 640], feed: [100, 170, 260, 370, 500, 650] };
export type Knot = '' | 'loose' | 'pulley' | 'bell' | 'double';
export const force = (b: Bag, walked: number): number => (14 + 3.2 * b.twist) * (1 + 0.08 * b.splice) * (1 + 0.07 * b.feed) * (1 + 0.03 * walked);
export const life = (b: Bag): number => Math.round((130 + 16 * b.pad) * (1 + 0.05 * b.feed));
export const ropeOf = (b: Bag): number => 6 + b.splice;
/** Circles a beast needs before it gives in: the less life, the fewer. */
export const need = (f: { kind: Kind; hp: number; max: number }): number => Math.max(1, Math.ceil((KIND[f.kind].big ? 10 : KIND[f.kind].hp < 100 ? 3 : 6) * (f.hp / f.max) - 1e-6));
/** Money for one valley done, without the bells. */
export const worth = (n: number): number => VALLEYS[n].fee;

export type FoeState = 'come' | 'walk' | 'wind' | 'act' | 'rest' | 'down' | 'fly' | 'hang' | 'under' | 'hooked' | 'knot';
export interface Foe { id: number; kind: Kind; x: number; y: number; r: number; hp: number; max: number; state: FoeState; t: number; lx: number; ly: number; dx: number; dy: number; act: string; safe: number; tagged: number; turns: number; aim: End | null; tx: number; ty: number; hurt: number; along: boolean; big: boolean; twin: number; swept: number }
export interface End { who: 'child' | 'mule'; x: number; y: number; lx: number; ly: number; hp: number; max: number; dug: boolean; stay: boolean; down: number; tugs: number; safe: number; vx: number; vy: number; leap: { x: number; y: number; tx: number; ty: number; t: number } | null; pull: number; no: number; wear: number; kick: number; going: boolean; fly: number }
export interface Post { x: number; y: number; r: number; kind: 'post' | 'tree' | 'rock' | 'pillar'; mark?: boolean }
export interface Block { x: number; y: number; r: number; kind: 'boulder' | 'log'; tx?: number; ty?: number; done: boolean; pulls: number; roped?: boolean }
export interface Catch { o: { x: number; y: number; r: number }; foe: Foe | null; post: Post | null; block: Block | null; s: number; a: number; slack: number; from: number }
export interface Void { x0: number; x1: number; plank?: [number, number]; built?: number }
export interface Loose { x: number; y: number; kind: 'plain' | 'high' | 'under'; got: boolean; i: number }
export interface Hand { x: number; y: number; dig: boolean; call: boolean; pull: boolean; kick: boolean; help?: boolean }
export const still = (): Hand => ({ x: 0, y: 0, dig: false, call: false, pull: false, kick: false });
export type News =
  | { k: 'hit'; how: 'trip' | 'turn' | 'swing' | 'sling' | 'hang' | 'sweep' | 'jerk' | 'kick' | 'post'; n: number; x: number; y: number } | { k: 'yield' | 'fall'; x: number; y: number; kind: Kind; pay: number }
  | { k: 'ouch'; who: End['who']; x: number; y: number } | { k: 'taut' | 'slack' | 'pull' | 'miss' | 'clear' | 'open' | 'bridge' | 'dig' | 'loop' | 'lamp' | 'gust' | 'snow' | 'untied' | 'slam' | 'hop' | 'rumble' | 'bell' } | { k: 'down' | 'up' | 'no' | 'stay' | 'come' | 'leap' | 'slip'; who: End['who'] } | { k: 'end'; i: number; x: number; y: number } | { k: 'wind'; kind: Kind } | { k: 'tug'; n: number; x: number; y: number };
export interface Field { fight: [Kind, number][]; boss: Kind | null; gear: GearName | 'bridge' | null; ends: number[]; hut: boolean }

/** How many of a kind come at once, and how hard all of them strike. */
const CAP: Partial<Record<Kind, number>> = { roller: 2, kite: 3, slab: 2, snake: 3, mole: 3 }, BLOW = 0.72;
const SMALL = 1 / 60, ang = (a: number): number => { a %= TAU; return a > Math.PI ? a - TAU : a < -Math.PI ? a + TAU : a; };
export const far = (a: { x: number; y: number }, b: { x: number; y: number }): number => Math.hypot(a.x - b.x, a.y - b.y);
const dice = (seed: number): (() => number) => { let s = (seed * 2654435761) >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

export interface Way { valley: number; bag: Bag; walked: number; knot: Knot; length: number; got: boolean[]; friend: '' | 'ram' | 'kite' | 'slab'; mode: 'road' | 'night'; duo: boolean; asMule: boolean; hp?: [number, number] }

export class Rope {
  way: Way; val: Valley; fields: Field[]; field = 0; child: End; mule: End; foes: Foe[] = []; posts: Post[] = []; blocks: Block[] = []; voids: Void[] = []; loose: Loose[] = []; lamps: { x: number; y: number; lit: boolean }[] = []; catches: Catch[] = [];
  /** The rope as it lies, from the child to the mule, and its length. */
  line: { x: number; y: number }[] = []; used = 0; L: number; eff: number; taut = false; tautTime = 0; time = 0;
  queue: Kind[] = []; clear = false; over: '' | 'won' | 'lost' = ''; money = 0; bells: Kind[] = []; news: News[] = []; wind = { t: 0, on: false }; snow = { t: 0, x: -9 }; tugs = 0; wantTugs = 3; helped = false; friends: { kind: string; x: number; y: number; t: number }[] = [];
  knots = { on: false, a: 0, last: 0 }; falls = 0; shared: { hp: number; max: number } | null = null; power: number; private r: () => number; private ids = 0; private wasTaut = false; private spawnT = 0; /** Nothing comes while the first lesson is on. */ hush = false; private held = false;

  constructor(way: Way, r: () => number) {
    this.way = way; this.r = r; this.val = VALLEYS[way.valley]; this.power = force(way.bag, way.walked) * (way.knot === 'pulley' ? 1 : 1); this.L = Math.min(ropeOf(way.bag), way.length || 99) * (way.knot === 'double' ? 0.7 : 1); this.L = Math.max(5, this.L); this.eff = this.L; const top = life(way.bag);
    const end = (who: End['who'], x: number): End => ({ who, x, y: 5, lx: 1, ly: 0, hp: top, max: top, dug: false, stay: false, down: 0, tugs: 0, safe: 0, vx: 0, vy: 0, leap: null, pull: 0, no: 0, wear: 0, kick: 0, going: false, fly: 0 }); this.child = end('child', 3.1); this.mule = end('mule', 0.8); if (way.hp) { this.child.hp = way.hp[0]; this.mule.hp = way.hp[1]; }
    this.fields = plan(this.val, way.mode === 'night'); this.enter();
  }
  get now(): Field { return this.fields[this.field]; }
  get last(): boolean { return this.field === this.fields.length - 1; }
  private other(e: End): End { return e === this.child ? this.mule : this.child; }

  /** Lays out the next piece of the valley. The same valley always looks the same. */
  enter(): void {
    const f = this.now, d = dice(this.way.valley * 31 + this.field * 7 + 3); this.foes = []; this.posts = []; this.blocks = []; this.voids = []; this.loose = []; this.lamps = []; this.catches = []; this.clear = false; this.tugs = 0; this.wantTugs = 3; this.helped = false; this.friends = []; this.shared = null; this.queue = f.fight.flatMap(([k, n]) => Array.from({ length: n }, () => k)); for (let i = this.queue.length - 1; i > 0; i--) { const j = Math.floor(d() * (i + 1)); [this.queue[i], this.queue[j]] = [this.queue[j], this.queue[i]]; }
    for (const e of [this.child, this.mule]) { e.x = e.who === 'child' ? 2.6 : 1; e.y = 5; e.leap = null; e.vx = e.vy = 0; e.dug = false; if (f.hut) { e.hp = Math.min(e.max, e.hp + e.max * 0.3); if (e.down) { e.down = 0; } } } this.mule.stay = false; if (this.way.asMule) this.child.stay = false;
    const land = Math.min(3, Math.floor((this.way.valley < 16 ? this.way.valley : (this.way.valley - 16) * 4) / 4)), tree = land === 0 || land === 2; const g = f.gear;
    if (!g) { const spots: [number, number][] = [[7.5, 7.6], [13, 2.6], [17.5, 7.2], [10.8, 5.2]], n = f.boss ? 4 : 2 + (this.field % 2); for (let i = 0; i < n; i++) { const [x, y] = spots[(i + this.field) % 4]; this.posts.push({ x: x + (d() - 0.5) * 1.4, y: y + (d() - 0.5) * 0.8, r: 0.38, kind: f.boss === 'guard' ? 'pillar' : tree && i === 1 ? 'tree' : 'post' }); } if (f.boss) this.spawn(f.boss, 17, 5); if (f.boss === 'guard') this.spawn('guard', 17, 2.4); if (f.boss === 'kite3') { this.spawn('kite3', 15, 7.6); this.spawn('kite3', 15, 2.6); } }
    const V = (x0: number, x1: number, plank?: [number, number]): void => { this.voids.push({ x0, x1, plank }); };
    if (g === 'plank') V(9.5, 13.5, [4.1, 5.9]);
    if (g === 'drag') this.blocks.push({ x: 17.6, y: 5, r: 0.95, kind: 'boulder', done: false, pulls: 0 });
    if (g === 'fill') { V(17.6, 20); for (const [x, y] of [[12.2, 7.4], [12.6, 2.6], [14.6, 6.4]]) this.blocks.push({ x, y, r: 0.8, kind: 'boulder', done: false, pulls: 0, tx: 17.4, ty: 5 }); }
    if (g === 'gap') V(10, 14.6);
    if (g === 'mix') { V(14.2, 18.6); for (const [x, y] of [[8.2, 4.2], [8.2, 5.8]]) this.posts.push({ x, y, r: 0.38, kind: 'pillar', mark: true }); }
    if (g === 'posts') for (const [x, y] of this.way.valley === 11 ? [[8.8, 3.9], [10.3, 3.9], [10.3, 5.4], [8.8, 5.4]] : [[8.8, 4.2], [10.2, 4.2], [9.5, 5.5]]) this.posts.push({ x, y, r: 0.38, kind: 'pillar', mark: true });
    if (g === 'door') { for (const [x, y] of [[14.6, 4], [14.6, 6]]) this.posts.push({ x, y, r: 0.42, kind: 'pillar', mark: true }); this.wantTugs = 4; }
    if (g === 'dark') { for (const [x, y] of [[7, 8.2], [12.6, 1.8], [18, 7.8]]) this.lamps.push({ x, y, lit: false }); for (let i = 0; i < 5; i++) this.posts.push({ x: 5.4 + i * 3.2, y: i % 2 ? 6.4 : 3.8, r: 0.7, kind: 'rock' }); }
    if (g === 'zip') { V(8.6, 15.6); this.posts.push({ x: 7.4, y: 5, r: 0.3, kind: 'pillar' }, { x: 16.8, y: 5, r: 0.3, kind: 'pillar', mark: true }); }
    if (g === 'ice') { V(17, 17.01); this.voids = []; for (const [x, y] of [[9, 3], [12, 7.2], [15.4, 3.6]]) this.lamps.push({ x, y, lit: false }); }
    if (g === 'hoist') { V(14.2, 18); this.posts.push({ x: 10.4, y: 7.4, r: 0.45, kind: 'tree', mark: true }); this.blocks.push({ x: 11.6, y: 3.4, r: 0.6, kind: 'log', done: false, pulls: 0 }); }
    if (g === 'snow') for (const [x, y] of [[7.4, 6.4], [12, 4], [16.8, 6.6]]) this.posts.push({ x, y, r: 0.85, kind: 'rock' });
    if (g === 'bridge') { V(8.4, 16); this.posts.push({ x: 7.2, y: 6.4, r: 0.32, kind: 'pillar' }, { x: 7.2, y: 3.6, r: 0.32, kind: 'pillar' }); }
    this.wind = { t: 0, on: false }; this.snow = { t: 0, x: -9 };
    f.ends.forEach((i) => { if (this.way.got[i]) return; const kind = (['plain', 'high', 'under'] as const)[(i + this.way.valley) % 3]; let x = 4 + d() * 4, y = d() < 0.5 ? 1 : 9; if (kind === 'high') { const p = this.posts.find((q) => q.kind === 'tree') ?? { x: 5.6, y: 8.2, r: 0.42, kind: 'tree' as const }; if (!this.posts.includes(p)) this.posts.push(p); x = p.x; y = p.y; } if (kind === 'under') { x = 6; y = 1.9; this.blocks.push({ x, y, r: 0.7, kind: 'boulder', done: false, pulls: 0, tx: -1 }); } this.loose.push({ x, y, kind, got: false, i }); });
    this.spawnT = 0.3; this.measure();
  }
  private spawn(kind: Kind, x: number, y: number): Foe {
    const s = KIND[kind], hp = Math.round(s.hp * this.val.k * (s.big ? 0.8 : 1)), f: Foe = { id: ++this.ids, kind, x, y, r: s.r, hp, max: hp, state: 'come', t: 0.7, lx: -1, ly: 0, dx: 0, dy: 0, act: '', safe: 0, tagged: 0, turns: 0, aim: null, tx: x, ty: y, hurt: 0, along: false, big: !!s.big, twin: 0, swept: 0 };
    if (kind === 'kite3' || kind === 'guard') { this.shared ??= { hp, max: hp }; f.twin = this.foes.filter((q) => q.kind === kind).length; } this.foes.push(f); return f;
  }

  step(dt: number, a: Hand, b: Hand | null): void { this.news = []; if (this.over) return; const n = Math.max(1, Math.ceil(dt / SMALL - 0.01)); for (let i = 0; i < n && !this.over; i++) { this.tick(dt / n, a, b); a = { ...a, call: false, pull: false, kick: false, help: false }; if (b) b = { ...b, call: false, pull: false, kick: false }; } }
  private tick(dt: number, a: Hand, b: Hand | null): void {
    this.time += dt; const { child, mule } = this, solo = !this.way.duo; let ha = a, hb = b;
    // Who is led by a hand, who by his own head.
    if (solo) { if (this.way.asMule) { hb = a; ha = this.mind(child, mule, this.anchor(child, mule)); } else { if (a.call) { mule.stay = !mule.stay; this.news.push({ k: mule.stay ? 'stay' : 'come', who: 'mule' }); } hb = this.mind(mule, child, mule.stay); } }
    this.move(child, ha, dt); this.move(mule, hb ?? still(), dt); this.fields[this.field].gear && this.ground(dt); this.hold(dt); this.beasts(dt); if (a.help) this.help(); this.aid(dt); this.goals(dt);
    if (child.hp <= 0 && !child.down) this.drop(child); if (mule.hp <= 0 && !mule.down) this.drop(mule);
    for (const e of [child, mule]) if (e.down) { e.down += dt; if (solo && this.other(e).hp > 0 && !this.other(e).down && e.down > (e.tugs + 1) * 3 && (this.way.asMule ? e === mule : e === child)) this.tug(e); if (e.down > 12) this.over = 'lost'; } if (child.down && mule.down) this.over = 'lost';
  }
  private drop(e: End): void { e.hp = 0; e.down = 0.001; e.tugs = 0; e.dug = false; e.leap = null; this.falls++; this.news.push({ k: 'down', who: e.who }); }
  private tug(e: End): void { e.tugs++; this.news.push({ k: 'tug', n: e.tugs, x: e.x, y: e.y }); if (e.tugs >= 3) { e.down = 0; e.hp = e.max * 0.3; e.safe = 2; this.news.push({ k: 'up', who: e.who }); } }

  /** The head of the end that nobody leads: hold still, or come along the rope. */
  private mind(e: End, lead: End, stay: boolean): Hand {
    const h = still(); if (stay || e.down) { h.dig = !e.down; return h; } const line = e === this.child ? this.line : [...this.line].reverse(), to = line[1] ?? lead, d = far(e, to), feed = this.way.bag.feed, g = this.now.gear;
    if (this.used > this.L * 0.62 || (this.used > 2 && (this.clear || g) && this.used > Math.min(2.1, this.L * 0.5))) { h.x = (to.x - e.x) / (d || 1); h.y = (to.y - e.y) / (d || 1); }
    const balk = (): void => { if (h.x || h.y) { e.no = 0.6; h.x = h.y = 0; } };
    if (e.who === 'mule') { if (feed < 6 && this.foes.some((f) => f.kind === 'snake' && f.state !== 'down' && far(f, e) < 2.6) && this.used < this.L * 0.95) balk(); if (g === 'climb' && feed < 2 && e.x > 4 && e.x < 20 && !lead.dug && h.x > 0) balk(); }
    // Before a gap it waits until the other end stands firm; over a plank it wants to be led.
    for (const q of this.voids) if (!q.built && h.x && e.x < q.x0 && e.x + h.x > q.x0 - 0.5 && e.x < lead.x) { if (q.plank) { const mid = (q.plank[0] + q.plank[1]) / 2; if (Math.abs(e.y - mid) > 0.4) { h.x = 0; h.y = Math.sign(mid - e.y); } else if (lead.x < q.x1 || this.used < this.L * 0.7) balk(); else { h.x = 1; h.y = 0; } } else if (!lead.dug && !(feed >= 4 && e.who === 'mule') && !(this.way.asMule && lead.x > q.x1)) balk(); else { h.x = 1; h.y = 0; } } else if (q.plank && e.x >= q.x0 - 0.5 && e.x < q.x1 + 0.2 && lead.x > e.x) { h.x = 1; h.y = 0; }
    const l = Math.hypot(h.x, h.y); if (l > 1) { h.x /= l; h.y /= l; } return h;
  }
  /** A child led by the computer digs in while there is something in the rope or a beast near. */
  private anchor(e: End, lead: End): boolean { const g = this.now.gear; if (this.clear) return false; if (g) { if (lead.dug) return false; const q = this.voids[0]; if (g === 'gap' || g === 'zip' || (g === 'mix' && this.lit)) return e.x < q.x0 + 0.1 ? e.x > q.x0 - 3 : false; if (g === 'climb') return lead.x < 19.8 && e.x > 3.5; if (g === 'wind') return this.wind.on; return this.catches.some((c) => c.post?.mark); } if (lead.dug || this.knots.on) return false; return this.catches.some((c) => c.foe) || this.foes.some((f) => far(f, e) < 8); }

  private move(e: End, h: Hand, dt: number): void {
    e.safe -= dt; e.no -= dt; e.kick -= dt; if (e.pull > 0) e.pull -= dt; e.wear -= dt; if (e.fly > 0) e.fly -= dt; const g = this.now.gear, o = this.other(e);
    if (e.leap) { const l = e.leap; l.t += dt / 0.7; const u = Math.min(1, l.t); e.x = l.x + (l.tx - l.x) * u; e.y = l.y + (l.ty - l.y) * u; if (u >= 1) e.leap = null; return; } if (e.down) return;
    const was = e.dug; if (h.dig && !was) this.news.push({ k: 'dig' }); if (was && !h.dig) this.sling(e); e.dug = h.dig; if (h.pull && e.wear <= 0) this.pull(e); if (h.kick && e.kick <= 0 && e.who === 'mule') this.kick(e);
    let sp = (e.who === 'child' ? 4.7 : 4.6) * (e.dug ? 0 : 1); const slip = g === 'ice' && e.x > 5 && e.x < 19; if (g === 'climb' && e.x > 4 && e.x < 20) sp *= 0.8; const tx = h.x * sp, ty = h.y * sp, k = slip ? 1.6 : 18; e.vx += (tx - e.vx) * Math.min(1, dt * k); e.vy += (ty - e.vy) * Math.min(1, dt * k); if (e.dug) { e.vx *= slip ? 1 - dt * 6 : 0; e.vy *= slip ? 1 - dt * 6 : 0; } if (Math.hypot(h.x, h.y) > 0.2) { const l = Math.hypot(h.x, h.y); e.lx = h.x / l; e.ly = h.y / l; } e.going = Math.hypot(e.vx, e.vy) > 0.4;
    let nx = e.x + e.vx * dt, ny = e.y + e.vy * dt; if (!e.dug) { if (g === 'climb' && e.x > 4 && e.x < 20) nx -= (o.dug && this.used > this.L * 0.93 ? 0.4 : 1.7) * dt; if (g === 'wind' && this.wind.on && e.x > 4 && e.x < 20) nx -= 5.4 * dt; }
    for (const q of this.voids) { if (q.built || (q.plank && ny > q.plank[0] - 0.1 && ny < q.plank[1] + 0.1)) continue; if (nx > q.x0 && nx < q.x1) { const right = e.x <= q.x0 + 0.3, tx2 = right ? q.x1 + 0.5 : q.x0 - 0.5; if (!q.plank && g !== 'bridge' && g !== 'fill' && g !== 'hoist') { const zip = g === 'zip', firm = (o.dug || (e.who === 'mule' && this.way.bag.feed >= 4)) && (zip ? this.held : true); if (firm && (zip || (right ? o.x > q.x0 - 4.4 : o.x < q.x1 + 4.4))) { e.leap = { x: e.x, y: e.y, tx: tx2, ty: zip ? 5 : ny, t: 0 }; this.news.push({ k: 'leap', who: e.who }); return; } } if (e.safe < 0 && Math.abs(h.x) > 0.3 && q.plank && e.who === 'child') { e.hp = Math.max(1, e.hp - e.max * 0.05); e.safe = 0.8; e.x = right ? q.x0 - 1 : q.x1 + 1; this.news.push({ k: 'slip', who: e.who }); return; } if (h.x) e.no = Math.max(e.no, 0.3); nx = right ? q.x0 : q.x1; } }
    if (this.foes.some((f) => f.big && f.state === 'hooked') && !e.dug && e.who === 'child') { const f = this.foes.find((q) => q.state === 'hooked')!; nx += Math.sign(f.x - e.x) * 2.4 * dt; ny += Math.sign(f.y - e.y) * 1.6 * dt; }
    const wasX = e.x; e.x = Math.max(0.5, Math.min(this.clear && !this.last ? W + 1 : W - 0.6, nx)); e.y = Math.max(0.6, Math.min(H - 0.4, ny)); const wall = this.wall(); if (wall && e.x > wall - 0.6) e.x = wall - 0.6;
    for (const p of [...this.posts, ...this.blocks.filter((q) => !q.done), ...this.foes.filter((f) => f.kind !== 'mole' || f.state !== 'under').filter((f) => f.state !== 'fly' && f.kind !== 'kite' && f.state !== 'come')]) { const dx = e.x - p.x, dy = e.y - p.y, d = Math.hypot(dx, dy) || 0.01, m = p.r + 0.32; if (d < m) { e.x = p.x + (dx / d) * m; e.y = p.y + (dy / d) * m; } }
    for (const q of this.voids) if (!q.built && !(q.plank && e.y > q.plank[0] - 0.1 && e.y < q.plank[1] + 0.1) && e.x > q.x0 && e.x < q.x1) e.x = wasX <= q.x0 ? q.x0 : q.x1;
  }
  /** What still bars the way in a piece with a puzzle. */
  wall(): number { const g = this.now.gear; if (this.clear || !g || g === 'bridge' || g === 'gap' || g === 'zip' || g === 'plank' || g === 'fill' || g === 'hoist' || g === 'climb' || g === 'wind' || g === 'snow') return 0; if (g === 'mix') return this.posts.filter((p) => p.mark).every((p) => p.mark && this.lit) ? 0 : 13.2; return 20.4; }
  lit = false;

  // ───────── The rope ─────────
  private measure(): void {
    const n = this.catches.length, P: { x: number; y: number; r: number; s: number }[] = [{ x: this.child.x, y: this.child.y, r: 0, s: 1 }, ...this.catches.map((c) => ({ x: c.o.x, y: c.o.y, r: c.o.r, s: c.s })), { x: this.mule.x, y: this.mule.y, r: 0, s: 1 }], phi: number[] = [], line: { x: number; y: number }[] = [{ x: this.child.x, y: this.child.y }]; let len = 0;
    for (let i = 0; i <= n; i++) { const a = P[i], b = P[i + 1], D = Math.hypot(b.x - a.x, b.y - a.y) || 0.01, k = Math.max(-1, Math.min(1, (b.s * b.r - a.s * a.r) / D)), f = Math.atan2(b.y - a.y, b.x - a.x) - Math.asin(k), nx = -Math.sin(f), ny = Math.cos(f); phi.push(f); if (i > 0) line.push({ x: a.x - nx * a.s * a.r, y: a.y - ny * a.s * a.r }); if (i < n) line.push({ x: b.x - nx * b.s * b.r, y: b.y - ny * b.s * b.r }); len += Math.sqrt(Math.max(0, D * D - (b.s * b.r - a.s * a.r) ** 2)); }
    this.catches.forEach((c, i) => { c.a += ang(c.s * (phi[i + 1] - phi[i]) - c.a); len += c.o.r * Math.min(c.a > 0 ? c.a : 0, Math.PI); }); line.push({ x: this.mule.x, y: this.mule.y }); this.line = line; this.used = len;
  }
  /** Distance from a point to the rope, and where on it. */
  near(p: { x: number; y: number }): { d: number; i: number; u: number; x: number; y: number; side: number } { let best = { d: 99, i: 0, u: 0, x: 0, y: 0, side: 1 }; for (let i = 0; i + 1 < this.line.length; i += 2) { const a = this.line[i], b = this.line[i + 1], dx = b.x - a.x, dy = b.y - a.y, l = dx * dx + dy * dy || 1e-6, u = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / l)), x = a.x + dx * u, y = a.y + dy * u, d = Math.hypot(p.x - x, p.y - y); if (d < best.d) best = { d, i: i / 2, u, x, y, side: dx * (p.y - a.y) - dy * (p.x - a.x) > 0 ? 1 : -1 }; } return best; }
  private hold(dt: number): void {
    const { child, mule } = this, old = this.catches.length ? this.used : 0; void old; this.measure(); const foeIn = this.catches.some((c) => c.foe);
    // Old catches that came undone.
    for (const c of [...this.catches]) { const f = c.foe; if (f && (!this.foes.includes(f) || f.state === 'fly' || (f.state === 'under' && c.a < TAU))) { this.lose(c); continue; } if (c.a < -0.02) { this.lose(c); continue; } if (c.block?.done) { this.lose(c); continue; } if (f) { const slack = this.used < Math.min(this.L * 0.45, 2.6); c.slack = slack ? c.slack + dt : 0; if (c.a < Math.PI && c.slack > 0.8) { this.lose(c); continue; } if (this.way.knot !== 'loose' && c.slack > 3.5 && c.a > TAU) { c.a -= TAU; c.from = Math.min(c.from, Math.floor(c.a / TAU)); c.slack = 0; } f.turns = Math.max(0, c.a / TAU); const full = Math.floor(f.turns + 0.02); if (full > c.from) { c.from = full; this.turn(f, c); } } }
    this.measure();
    // New ones: whatever the line runs into. Beasts only while it is tight.
    const tight = this.used >= this.eff * 0.95 || foeIn, things: [{ x: number; y: number; r: number }, Foe | null, Post | null, Block | null][] = [...this.posts.map((p) => [p, null, p, null] as [Post, null, Post, null]), ...this.blocks.filter((q) => !q.done).map((q) => [q, null, null, q] as [Block, null, null, Block])]; if (tight) for (const f of this.foes) if (this.low(f)) things.push([f, f, null, null]);
    for (const [o, foe, post, block] of things) { if (this.catches.some((c) => c.o === o)) continue; const q = this.near(o); if (q.d >= o.r || q.u <= 0.02 || q.u >= 0.98) continue; if (foe && this.catches.filter((c) => c.foe).length >= (this.way.knot === 'double' ? 3 : 2)) continue; this.catches.splice(q.i, 0, { o, foe, post, block, s: q.side, a: 0, slack: 0, from: 0 }); this.measure(); }
    // How tight it is, and what a tight rope does to its ends. With something in it the child gathers the slack.
    const pulling = child.pull > 0 || mule.pull > 0; this.eff = pulling ? Math.max(2.4, this.used - 0.2) : foeIn ? Math.max(2.4, this.eff + (this.used - this.eff) * Math.min(1, dt * 6)) : this.eff + (Math.max(4, this.L * 0.68) - this.eff) * Math.min(1, dt * 5); this.taut = this.used >= this.eff * 0.95; if (this.taut) this.tautTime += dt; if (this.taut !== this.wasTaut) { this.wasTaut = this.taut; this.news.push({ k: this.taut ? 'taut' : 'slack' }); }
    const lim = pulling ? Math.max(2.2, this.used - 5.5 * dt) : this.L; let e = this.used - lim; if (e > 0) { const wa = child.dug || child.leap ? 0 : child.down ? 1.4 : 1, wb = mule.dug || mule.leap ? 0 : mule.down ? 1.4 : 0.4, sum = wa + wb; if (sum) for (const [p, w, to] of [[child, wa, this.line[1]], [mule, wb, this.line[this.line.length - 2]]] as const) { if (!w) continue; const d = far(p, to) || 1, m = Math.min((e * w) / sum, d * 0.9); let x = p.x + ((to.x - p.x) / d) * m; const y = p.y + ((to.y - p.y) / d) * m; for (const q of this.voids) if (!q.built && !(q.plank && y > q.plank[0] && y < q.plank[1]) && x > q.x0 && x < q.x1) x = p.x <= q.x0 ? q.x0 : q.x1; p.x = x; p.y = y; } else e = 0; }
    // Something small in a tight rope is drawn into it.
    for (const c of this.catches) if (c.foe && !c.foe.big && this.taut && c.a > 0.3 && c.foe.state !== 'act') { const i = this.catches.indexOf(c), a = this.line[i * 2], b = this.line[i * 2 + 3], f = c.foe, mx = (a.x + b.x) / 2 - f.x, my = (a.y + b.y) / 2 - f.y, d = Math.hypot(mx, my) || 1; if (pulling && f.turns < 1) { f.x += (mx / d) * 1.6 * dt; f.y += (my / d) * 1.6 * dt; } }
    // Over a branch and tight: off the ground it cannot strike.
    const tree = this.catches.some((c) => c.post?.kind === 'tree'); for (const c of this.catches) { const f = c.foe; if (!f || f.big) continue; if (tree && c.a > Math.PI * 0.9 && this.taut) { if (f.state !== 'hang') { f.state = 'hang'; f.t = 1; } } else if (f.state === 'hang') { f.state = 'down'; f.t = 0.8; } }
  }
  private lose(c: Catch): void { this.catches = this.catches.filter((q) => q !== c); if (c.foe) { c.foe.turns = 0; if (c.foe.state === 'hang') { c.foe.state = 'down'; c.foe.t = 0.6; } } }
  /** Beasts on the ground, within reach of the rope. */
  private low(f: Foe): boolean { if (f.safe > 0 || f.state === 'come' || f.state === 'fly' || f.state === 'knot') return false; if (f.kind === 'kite' || f.kind === 'kite3') return f.state === 'down' || f.state === 'hang'; if (f.kind === 'mole') return f.state !== 'under'; if (f.kind === 'hopper' && f.state === 'act') return f.t < 0.24; return true; }
  private turn(f: Foe, c: Catch): void {
    const n = this.way.knot === 'double' ? this.foes.filter((q) => q !== f && far(q, f) < 2.6 && this.low(q)).slice(0, 1) : []; this.hurt(f, 0.8 * (f.kind === 'guard' && this.catches.filter((q) => q.foe?.kind === 'guard').length > 1 ? 2.4 : 1), 'turn'); for (const q of n) this.hurt(q, 0.8, 'turn'); if (this.way.knot === 'bell') { let any = false; for (const q of this.foes) if (q !== f && !q.big && far(q, f) < 4.5 && q.state !== 'fly') { q.state = 'rest'; q.t = Math.max(q.t, 1); any = true; } if (any) this.news.push({ k: 'bell' }); }
    if (this.foes.includes(f) && c.from >= need(this.shared && f.big ? { kind: f.kind, ...this.shared } : f) && f.kind !== 'lord') this.gone(f, true);
  }

  private hurt(f: Foe, k: number, how: Extract<News, { k: 'hit' }>['how']): void {
    if (!this.foes.includes(f) || (f.kind === 'lord' && this.knots.on)) return; const n = Math.max(1, Math.round(this.power * k)); f.hurt = 0.2; this.news.push({ k: 'hit', how, n, x: f.x, y: f.y }); const pool = f.big && this.shared ? this.shared : f; pool.hp -= n; if (pool !== f) f.hp = pool.hp;
    if (f.kind === 'lord' && f.hp <= f.max * 0.1) { f.hp = f.max * 0.1; f.state = 'knot'; f.t = 0; this.catches = this.catches.filter((c) => c.foe !== f); this.foes = this.foes.filter((q) => q === f); this.queue = []; this.knots = { on: true, a: 0, last: Math.atan2(this.child.y - f.y, this.child.x - f.x) }; return; } if (pool.hp <= 0) this.gone(f, false);
  }
  private gone(f: Foe, bell: boolean): void {
    const all = f.big && this.shared ? this.foes.filter((q) => q.kind === f.kind) : [f], pay = Math.round(KIND[f.kind].pay * (bell ? 1.2 : 1)); for (const q of all) { const c = this.catches.find((x) => x.foe === q); if (c) this.lose(c); this.news.push({ k: bell ? 'yield' : 'fall', x: q.x, y: q.y, kind: q.kind, pay }); this.money += pay; } this.foes = this.foes.filter((q) => !all.includes(q)); if (bell) this.bells.push(f.kind);
  }
  private slam(e: End, n: number): void { if (e.safe > 0 || e.down || e.leap || e.fly > 0 || this.over) return; e.hp -= n; e.safe = 0.9; this.news.push({ k: 'ouch', who: e.who, x: e.x, y: e.y }); }

  // ───────── What hands do ─────────
  private pull(e: End): void {
    const o = this.other(e), g = this.now.gear, slow = this.way.knot === 'pulley' ? 1.6 : 1; e.wear = 0.55 * slow; if (o.down) { this.tug(o); this.news.push({ k: 'pull' }); return; }
    const held = this.catches.filter((c) => c.foe), big = this.way.knot === 'pulley' ? 1.5 : 1; for (const f of this.foes) if (f.kind === 'snake' && f.along) { f.along = false; f.state = 'down'; f.t = 2; f.safe = 0; this.hurt(f, 1 * big, 'jerk'); }
    if (held.length) { this.news.push({ k: 'pull' }); e.pull = 0.18; for (const c of held) { const f = c.foe!; if (f.big) { this.hurt(f, 0.4 * big, 'jerk'); continue; } if (f.turns >= 1.9 && f.kind !== 'slab') this.swing(f, c, big); else if (f.kind === 'slab' && f.turns >= 0.9) { f.state = 'down'; f.t = 3; this.hurt(f, 2 * big, 'swing'); } else if (f.swept <= 0) { f.swept = 1; this.hurt(f, 0.4 * big, 'jerk'); if (f.state !== 'down') { f.state = 'down'; f.t = 0.8; } } } return; }
    // Stones and logs: the first pull lays a loop round them, every other one draws them a step toward the hand. A log goes up over a branch.
    const b = this.blocks.find((q) => q.roped && !q.done && far(q, e) <= this.L); if (b) { if (b.kind === 'log' && !this.posts.some((p) => p.kind === 'tree' && p.mark && far(p, e) < 2.4)) { this.news.push({ k: 'miss' }); return; } this.news.push({ k: 'pull' }); e.pull = 0.18; b.pulls++; this.news.push({ k: 'tug', n: b.pulls, x: b.x, y: b.y }); if (b.kind === 'log') { if (b.pulls >= 3) { b.done = true; this.voids[0].built = 1; } } else { const d = far(b, e) || 1; if (d > 1.7) { b.x += ((e.x - b.x) / d) * 1.5; b.y += ((e.y - b.y) / d) * 1.5; } b.x = Math.max(1.4, b.x); b.y = Math.max(1, Math.min(H - 1, b.y)); } return; }
    const lie = this.blocks.filter((q) => !q.done && far(q, e) < q.r + 1.9).sort((p, q) => far(p, e) - far(q, e))[0]; if (lie) { for (const q of this.blocks) q.roped = false; lie.roped = true; this.news.push({ k: 'loop' }); return; }
    const air = this.foes.filter((f) => (f.kind === 'kite' || f.kind === 'kite3') && f.state !== 'down' && f.state !== 'come' && f.state !== 'hooked' && far(f, e) < 5.4).sort((p, q) => far(p, e) - far(q, e))[0]; if (air) { this.news.push({ k: 'loop' }); if (air.big) { air.state = 'hooked'; air.t = 0; } else { air.state = 'down'; air.t = 3.4; this.hurt(air, 0.6 * big, 'jerk'); } return; }
    const high = this.loose.find((l) => l.kind === 'high' && !l.got && far(l, e) < 3.4); if (high) { this.take(high); this.news.push({ k: 'loop' }); return; }
    if (g === 'zip' && !this.held && e.x > 5 && e.x < 8.8) { this.held = true; this.news.push({ k: 'loop' }); return; }
    if ((g === 'bridge' && Math.abs(e.x - 7.2) < 1.7) || (g === 'door' && this.posts.filter((p) => p.mark).every((p) => this.catches.some((c) => c.post === p)))) { if (this.tugs < this.wantTugs) { this.tugs++; this.news.push({ k: 'tug', n: this.tugs, x: g === 'door' ? 20 : 12, y: 5 }); if (this.tugs >= this.wantTugs && g === 'bridge') { this.voids[0].built = 1; this.news.push({ k: 'bridge' }); } } return; }
    if (this.used > this.L * 0.8) { e.pull = 0.3; this.news.push({ k: 'pull' }); } else this.news.push({ k: 'miss' });
  }
  get zipped(): boolean { return this.held; }
  private swing(f: Foe, c: Catch, big: number): void { const i = this.catches.indexOf(c), a = this.line[i * 2]; let dx = -(f.y - a.y) * c.s, dy = (f.x - a.x) * c.s; const goal = this.foes.filter((q) => q !== f && this.low(q) && far(q, f) < 9).sort((p, q) => (q.big ? 1 : 0) - (p.big ? 1 : 0) || far(p, f) - far(q, f))[0]; if (goal) { dx = goal.x - f.x; dy = goal.y - f.y; } const d = Math.hypot(dx, dy) || 1; f.dx = dx / d; f.dy = dy / d; this.lose(c); this.hurt(f, 1.6 * big * (1 + this.way.bag.feed * 0.03), 'swing'); f.state = 'fly'; f.t = 0.62; f.act = 'swing'; f.tagged = 0; }
  /** A dug-in end lets go: what leans on a rope that runs round a post is shot away. */
  private sling(e: End): void { if (!this.taut || !this.catches.some((c) => c.post)) return; void e; for (const f of [...this.foes]) { if (f.big || !this.low(f)) continue; const q = this.near(f); if (q.d > f.r + 0.5) continue; const d = q.d || 1; f.dx = (f.x - q.x) / d; f.dy = (f.y - q.y) / d; const c = this.catches.find((x) => x.foe === f); if (c) this.lose(c); this.hurt(f, 2, 'sling'); f.state = 'fly'; f.t = 0.6; f.act = 'sling'; f.tagged = 0; } }
  private kick(e: End): void { e.kick = 1; for (const f of [...this.foes]) if (this.low(f) && far(f, e) < 1.9 + f.r) { this.hurt(f, 0.6, 'kick'); if (!f.big && f.kind !== 'slab') { f.state = 'down'; f.t = 1; } } }
  /** A tamed beast comes once in every fight. */
  private help(): void { const k = this.way.friend; if (!k || this.helped || this.now.gear || !this.foes.length) return; this.helped = true; if (k === 'slab') { this.posts.push({ x: Math.min(W - 2, this.child.x + this.child.lx * 1.4), y: Math.max(1, Math.min(H - 1, this.child.y + this.child.ly * 1.4)), r: 0.6, kind: 'rock' }); this.news.push({ k: 'slam' }); } else if (k === 'kite') { this.child.fly = 5; this.news.push({ k: 'loop' }); } else { this.friends.push({ kind: k, x: 0, y: this.child.y, t: 0 }); this.news.push({ k: 'rumble' }); } }
  private aid(dt: number): void { for (const f of this.friends) { f.t += dt; f.x += 11 * dt; for (const q of this.foes) if (this.low(q) && Math.hypot(q.x - f.x, (q.y - f.y) * 0.45) < 1.3 && q.swept <= 0) { q.swept = 1; this.hurt(q, 2, 'swing'); if (!q.big) { q.state = 'down'; q.t = 2; } } } this.friends = this.friends.filter((f) => f.x < W + 2); }

  // ───────── The beasts ─────────
  private beasts(dt: number): void {
    const { child, mule } = this, alive = this.foes.filter((f) => !f.big).length, most = this.now.boss ? Math.min(2, this.val.most) : this.val.most; if (!this.hush && this.queue.length && alive < most && (this.spawnT -= dt) <= 0) { let at = this.queue.length - 1; while (at > 0 && this.foes.filter((q) => q.kind === this.queue[at]).length >= (CAP[this.queue[at]] ?? 9)) at--; const k = this.queue.splice(at, 1)[0], side = this.r() < 0.7; this.spawn(k, side ? 18 + this.r() * 5 : 8 + this.r() * 8, side ? 1.4 + this.r() * 7.2 : this.r() < 0.5 ? 0.9 : 9); this.spawnT = 0.5; }
    for (const f of [...this.foes]) {
      if (!this.foes.includes(f)) continue; const s = KIND[f.kind]; f.t -= dt; f.safe -= dt; f.hurt -= dt; f.swept -= dt; const bound = f.turns >= 2, slow = Math.max(0.15, 1 - 0.3 * f.turns), hit = s.hit * this.val.k * BLOW * (s.big ? 0.72 : 1), go = (x: number, y: number, sp: number): number => { const dx = x - f.x, dy = y - f.y, d = Math.hypot(dx, dy); if (d > 0.05) { const m = Math.min(d, sp * slow * dt); f.x += (dx / d) * m; f.y += (dy / d) * m; f.lx = dx / d; f.ly = dy / d; } return d; };
      // Whatever pushed it last must not wake it again.
      if (f.kind === 'lord' && this.knots.on) f.state = 'knot';
      if (f.state === 'knot') { const w = this.way.asMule ? mule : child, a = Math.atan2(w.y - f.y, w.x - f.x); if (far(w, f) < 5) this.knots.a = Math.max(-0.5, this.knots.a - ang(a - this.knots.last)); this.knots.last = a; if (this.knots.a >= TAU * 3) { this.news.push({ k: 'untied' }); this.money += s.pay; this.bells.push('lord'); this.foes = []; } continue; }
      if (f.state === 'come') { if (f.t <= 0) { f.state = f.kind === 'mole' ? 'under' : 'walk'; f.t = f.kind === 'mole' ? 1.4 + this.r() : s.wait * (0.3 + this.r() * 0.6); } continue; }
      if (f.state === 'fly') { const m = 13 * dt; f.x += f.dx * m; f.y += f.dy * m; for (const q of [...this.foes]) if (q !== f && this.low(q) && far(q, f) < q.r + f.r + 0.25 && !(f.tagged & (1 << (q.id % 30)))) { f.tagged |= 1 << (q.id % 30); this.hurt(q, 1.6, 'swing'); if (!q.big) { q.state = 'down'; q.t = 1.6; } } if (f.x < 1 || f.x > W - 1 || f.y < 0.8 || f.y > H - 0.8) { f.t = 0; } if (f.t <= 0) { f.x = Math.max(1, Math.min(W - 1, f.x)); f.y = Math.max(0.8, Math.min(H - 0.8, f.y)); f.state = 'down'; f.t = 1.4; } continue; }
      if (f.state === 'hang') { if (f.t <= 0) { f.t = 0.5; this.hurt(f, 0.5, 'hang'); } continue; }
      if (f.state === 'hooked') { f.y += Math.sin(this.time * 3) * dt; const firm = child.dug || mule.dug || mule.stay; if (firm && f.t < -0.9) { f.state = 'down'; f.t = 5.5; this.hurt(f, 1.5, 'jerk'); this.news.push({ k: 'slam' }); } else if (f.t < -4) { f.state = 'rest'; f.t = 1; } continue; }
      if (f.state === 'down') { if (f.t <= 0) { f.state = f.kind === 'mole' && f.turns < 1 ? 'under' : 'rest'; f.t = f.kind === 'mole' ? 1.6 : 0.7; } continue; }
      if (bound && !f.big) { f.state = 'rest'; f.t = 0.4; continue; }
      // The rope sweeps into it, or it runs into the rope.
      const q = this.near(f), on = this.taut && this.low(f) && q.d < f.r + 0.08 && q.u > 0.03 && q.u < 0.97, moving = (f.state === 'act' && f.act !== 'ring') || (f.kind === 'roller' && f.state === 'walk');
      if (on && moving && f.act !== 'done') { if (f.kind === 'goat' && f.state === 'act' && f.t > 0.12) { f.safe = 0.45; f.act = 'done'; f.t = Math.min(f.t, 0.4); this.news.push({ k: 'hop' }); continue; } if (f.kind === 'roller') { const firm = this.catches.some((c) => c.post) || ((child.dug || mule.dug || mule.stay) && (child.dug || !child.going)); f.dx = -f.dx; f.dy = -f.dy; f.safe = 0.5; this.hurt(f, firm ? 2 : 0.8, firm ? 'sling' : 'trip'); if (firm) { f.state = 'down'; f.t = 2.2; f.safe = 0; } continue; } if (f.kind === 'slab') { /* it does not run */ } else { this.hurt(f, f.big ? 1.6 : 1, 'trip'); f.state = 'down'; f.t = f.big ? 1.6 : 2.5; continue; } }
      if (on && f.swept <= 0 && (child.going || mule.going) && !this.catches.some((c) => c.foe === f && c.a > 1)) { f.swept = 1.6; this.hurt(f, f.kind === 'slab' && !f.big ? 0.3 : 0.5, 'sweep'); if (!f.big && f.kind !== 'slab' && this.foes.includes(f)) { f.state = 'down'; f.t = Math.max(0.5, 0.9); continue; } }
      this.act(f, s, dt, hit, slow, go);
      if (f.state !== 'under' && f.kind !== 'kite' && f.kind !== 'kite3') for (const p of this.posts) { const dx = f.x - p.x, dy = f.y - p.y, d = Math.hypot(dx, dy) || 0.01, m = p.r + f.r; if (d < m) { if (f.state === 'act' && (f.kind === 'bigram' || f.kind === 'ram') && f.act === 'rush') { f.state = 'down'; f.t = f.big ? 3.4 : 1.8; this.hurt(f, f.big ? 3 : 1, 'post'); this.news.push({ k: 'slam' }); } f.x = p.x + (dx / d) * m; f.y = p.y + (dy / d) * m; if (f.kind === 'roller') { const k = f.dx * (dx / d) + f.dy * (dy / d); if (k < 0) { f.dx -= 2 * k * (dx / d); f.dy -= 2 * k * (dy / d); } } } }
      f.x = Math.max(0.8, Math.min(W - 0.8, f.x)); f.y = Math.max(0.7, Math.min(H - 0.6, f.y));
    }
    for (const a of this.foes) for (const b of this.foes) if (a.id < b.id && a.state !== 'under' && b.state !== 'under' && a.state !== 'fly' && b.state !== 'fly') { const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 0.01, m = (a.r + b.r) * 0.95; if (d < m) { const p = ((m - d) / 2) * Math.min(1, dt * 12), wa = a.big ? 0 : 1, wb = b.big ? 0 : 1; a.x -= (dx / d) * p * wa; a.y -= (dy / d) * p * wa; b.x += (dx / d) * p * wb; b.y += (dy / d) * p * wb; } }
  }
  private aimOf(f: Foe): End { const { child, mule } = this; if (child.down) return mule; if (mule.down) return child; const a = far(f, child), b = far(f, mule); return a < b + 2.4 ? child : mule; }
  private act(f: Foe, s: Sort, dt: number, hit: number, slow: number, go: (x: number, y: number, sp: number) => number): void {
    const { child, mule } = this, both = [child, mule], k = f.kind, touch = (r: number, n = 1): boolean => { let any = false; for (const e of both) if (far(e, f) < r + 0.3 && e.safe <= 0) { this.slam(e, hit * n); any = true; } return any; }, t = f.aim && !f.aim.down && f.state !== 'walk' ? f.aim : this.aimOf(f), d = far(f, t), wind = (act: string, sec: number): void => { f.state = 'wind'; f.t = sec; f.act = act; f.aim = t; this.news.push({ k: 'wind', kind: k }); }, rest = (x = 1): void => { f.state = 'rest'; f.t = s.wait * (0.45 + this.r() * 0.35) * x; };
    const line = (): void => { const q = Math.hypot(t.x - f.x, t.y - f.y) || 1; f.dx = (t.x - f.x) / q; f.dy = (t.y - f.y) / q; f.lx = f.dx; f.ly = f.dy; };
    if (k === 'roller') { if (!f.dx && !f.dy) { line(); } f.x += f.dx * s.speed * slow * dt; f.y += f.dy * s.speed * slow * dt; if (f.x < 1.2 || f.x > W - 1.2) { f.dx = Math.abs(f.dx) * (f.x < 5 ? 1 : -1); if (this.r() < 0.5) line(); } if (f.y < 1.1 || f.y > H - 1) f.dy = Math.abs(f.dy) * (f.y < 5 ? 1 : -1); f.state = 'walk'; f.act = 'rush'; f.lx = Math.sign(f.dx) || 1; touch(f.r + 0.15); return; }
    if (f.state === 'under') { if (this.taut && this.near(f).d < 0.45) { f.state = 'down'; f.t = 1.8; this.hurt(f, 0.6, 'sweep'); return; } go(t.x, t.y, s.speed); if (f.t <= 0 && d < 1.1) wind('pop', 0.5); return; }
    if (f.state === 'wind') { if (k === 'ram' || k === 'bigram' || k === 'goat' || k === 'kite' || k === 'kite3') { if (f.t > 0.18) line(); } if (f.t > 0) return; f.state = 'act'; if (f.act === 'rush') f.t = k === 'bigram' ? 1.3 : k === 'goat' ? 0.75 : k === 'ram' ? 1.15 : 0.8; else if (f.act === 'jump') { f.t = 0.6; f.tx = t.x; f.ty = t.y; f.dx = f.x; f.dy = f.y; } else if (f.act === 'bite') f.t = 0.25; else if (f.act === 'pop') { f.t = 0.2; touch(1); } else { f.t = 0.3; this.news.push({ k: 'slam' }); touch(k === 'lord' ? 3 : k === 'guard' ? 2.5 : 1.9); }
      if (k === 'bigram' && f.act === 'rush' && this.way.knot !== 'loose') { const c = this.catches.find((x) => x.foe === f); if (c && !this.catches.some((x) => x.post) && c.a > TAU) { c.a -= TAU; c.from = Math.max(0, c.from - 1); } } return; }
    if (f.state === 'act') { if (f.act === 'jump') { const u = 1 - f.t / 0.6; f.x = f.dx + (f.tx - f.dx) * Math.min(1, u); f.y = f.dy + (f.ty - f.dy) * Math.min(1, u); if (f.t <= 0) { touch(0.7); rest(); } return; } if (f.act === 'rush' || f.act === 'done') { const sp = k === 'bigram' ? 9.5 : k === 'kite' || k === 'kite3' ? 7.6 : k === 'goat' ? 8 : 8.6; f.x += f.dx * sp * slow * dt; f.y += f.dy * sp * slow * dt; if (touch(f.r + 0.1)) { rest(); return; } if (f.x <= 0.9 || f.x >= W - 0.9 || f.y <= 0.75 || f.y >= H - 0.65) f.t = 0; } if (f.act === 'bite' && f.t < 0.1) { touch(0.9); f.act = 'done2'; } if (f.t <= 0) { if (k === 'mole') { f.state = 'rest'; f.t = 1.7; } else rest(k === 'goat' ? 1.2 : 1); } return; }
    if (f.state === 'rest') { if (f.t <= 0) { f.state = k === 'mole' ? 'under' : 'walk'; f.t = k === 'mole' ? 1.6 + this.r() : 0.2 + this.r() * 0.4; } if (k !== 'mole' && !f.big && f.turns < 1) go(Math.max(3, Math.min(W - 3, t.x + Math.cos(f.id * 2.1) * 5)), Math.max(2.4, Math.min(H - 2.4, t.y + Math.sin(f.id * 2.1) * 3)), s.speed * 0.6); return; }
    // Walking up to strike.
    if (k === 'snake') { const q = this.near(f); if (this.taut && q.d < 0.6 && !f.along && f.turns < 0.5) f.along = true; if (f.along) { const e = far(f, child) < far(f, mule) ? child : mule; f.safe = 0.2; const l = this.line, i = q.i * 2, to = e === child ? l[i] : l[i + 1]; go(to.x, to.y, 3); if (far(f, e) < 1 && f.t <= 0) { this.slam(e, hit); f.along = false; f.safe = 0; rest(); } return; } if (go(t.x, t.y, s.speed) < 1.3 && f.t <= 0) wind('bite', 0.45); return; }
    if (k === 'slab') { if (go(t.x, t.y, s.speed) < 1.9 && f.t <= 0) wind('ring', 0.9); return; }
    if (k === 'guard') { const mate = this.foes.find((q) => q.kind === 'guard' && q !== f); if (f.twin === 1 && mate) { go(mate.x, H - mate.y, 3); if (mate.state === 'wind' && f.t <= 0) wind('ring', Math.max(0.3, mate.t)); return; } if (go(t.x, Math.max(1.6, Math.min(4.2, t.y > 5 ? H - t.y : t.y)), s.speed) < 2.6 && f.t <= 0) wind('ring', 1); else if (f.t < -2.5) wind('ring', 1); return; }
    if (k === 'lord') { if (d > 3) go(t.x, t.y, s.speed); if (f.t <= 0) { wind(d < 4.2 ? 'ring' : 'jump', d < 4.2 ? 1 : 0.8); if (d >= 4.2) this.news.push({ k: 'rumble' }); } return; }
    const want = k === 'hopper' ? 3.6 : k === 'ram' ? 6 : k === 'bigram' ? 7 : k === 'goat' ? 4 : 5; if (d > want) go(t.x, t.y, s.speed); if (f.t <= 0 && d < want + 2.4) wind(k === 'hopper' ? 'jump' : 'rush', k === 'hopper' ? 0.45 : k === 'bigram' ? 0.95 : 0.65);
  }

  // ───────── Ground that takes part, and when a piece is done ─────────
  private ground(dt: number): void {
    const g = this.now.gear, { child, mule } = this; if (g === 'wind') { this.wind.t += dt; const on = this.wind.t % 4.6 > 2.7; if (on && !this.wind.on) this.news.push({ k: 'gust' }); this.wind.on = on; }
    if (g === 'snow' && !this.clear) { this.snow.t += dt; const u = this.snow.t % 6.2; if (u - dt < 2.4 && u >= 2.4) this.news.push({ k: 'rumble' }); if (u - dt < 4.2 && u >= 4.2) { this.news.push({ k: 'snow' }); for (const e of [child, mule]) if (e.x > 4.6 && e.x < 19.4 && !this.posts.some((p) => p.kind === 'rock' && Math.abs(p.x - e.x) < 1.5 && e.y < p.y && e.y > p.y - 3)) { if (e.who === 'mule' && !this.way.duo && !this.way.asMule) continue; e.hp = Math.max(1, e.hp - e.max * 0.12); e.safe = 0.8; e.leap = { x: e.x, y: e.y, tx: Math.max(3.4, e.x - 4), ty: Math.max(1, e.y - 1.6), t: 0 }; this.news.push({ k: 'slip', who: e.who }); } } }
    for (const l of this.lamps) if (!l.lit && (far(l, child) < 1.1 || far(l, mule) < 1.1)) { l.lit = true; this.news.push({ k: 'lamp' }); }
  }
  private take(l: Loose): void { l.got = true; this.way.got[l.i] = true; this.news.push({ k: 'end', i: l.i, x: l.x, y: l.y }); }
  private goals(dt: number): void {
    const f = this.now, g = f.gear, { child, mule } = this; for (const l of this.loose) if (!l.got && l.kind !== 'high' && (far(l, child) < 0.9 || far(l, mule) < 0.9) && (l.kind === 'plain' || !this.blocks.some((b) => b.tx === -1 && far(b, l) < 1.3))) this.take(l);
    for (const b of this.blocks) if (!b.done && b.tx && b.tx > 0 && b.x > b.tx - 1.7) { b.done = true; this.tugs++; this.news.push({ k: 'tug', n: this.tugs, x: b.x, y: b.y }); if (this.blocks.filter((q) => q.tx && q.tx > 0).every((q) => q.done)) this.voids[0].built = 1; }
    if (!this.clear) {
      let ok = false; if (!g) ok = !this.queue.length && !this.foes.length; else if (g === 'drag') ok = this.blocks.filter((b) => !b.tx).every((b) => Math.hypot(b.x - 17.6, b.y - 5) > 2.6); else if (g === 'posts') ok = this.posts.filter((p) => p.mark).every((p) => this.catches.some((c) => c.post === p)); else if (g === 'dark' || g === 'ice') ok = this.lamps.every((l) => l.lit); else if (g === 'door') ok = this.tugs >= this.wantTugs; else if (g === 'mix') { if (!this.lit && this.posts.filter((p) => p.mark).every((p) => this.catches.some((c) => c.post === p))) { this.lit = true; this.news.push({ k: 'open' }); } ok = this.lit && child.x > 18.6 && mule.x > 18.5; } else if (g === 'bridge') ok = this.voids[0].built === 1 && Math.max(child.x, mule.x) > 18 && Math.min(child.x, mule.x) > 14; else { const x = g === 'wind' || g === 'snow' || g === 'climb' ? 19.6 : this.voids[0].x1; const far2 = Math.max(child.x, mule.x), back = Math.min(child.x, mule.x); ok = far2 > x + 0.01 && back > (this.voids.length ? x - 0.01 : x - 2.6); }
      if (ok) { this.clear = true; this.catches = this.catches.filter((c) => c.post); if (g === 'bridge') { this.over = 'won'; this.money += this.val.fee; } this.news.push({ k: g && g !== 'bridge' ? 'open' : 'clear' }); if (!this.last && this.way.duo === false) this.mule.stay = false; }
    } else if (!this.last && Math.max(child.x, mule.x) > W - 0.9 && !child.down && !mule.down) { this.field++; this.enter(); } void dt;
  }
}
/** The pieces of a valley: a fight, the place that needs a rope, two more fights, the bridge. */
export function plan(v: Valley, night = false): Field[] {
  const list = Object.entries(v.foes) as [Kind, number][], shares = v.boss ? [0.5, 0.5, 0] : [0.28, 0.33, 0.39], cut = shares.map((_, i) => list.map(([k, n]) => { const a = Math.round(n * shares.slice(0, i).reduce((x, y) => x + y, 0)), b = i === 2 ? n : Math.round(n * shares.slice(0, i + 1).reduce((x, y) => x + y, 0)); return [k, Math.max(0, (v.boss && i === 1 ? n : b) - a)] as [Kind, number]; }).filter(([, n]) => n > 0)), F = (fight: [Kind, number][], gear: Field['gear'], ends: number[], hut = false, boss: Kind | null = null): Field => ({ fight, gear, ends, hut, boss });
  if (night) return [F(cut[0], null, []), F([], 'bridge', [])]; return [F(cut[0], null, [0]), F([], v.gear, [1], true), F(cut[1], null, [2]), F(v.boss ? [] : cut[2], null, [], true, v.boss ?? null), F([], 'bridge', [], true)];
}
