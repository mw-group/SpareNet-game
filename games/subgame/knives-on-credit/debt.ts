// The whole play without a picture. A knife that lands does nothing; it carries a term, and on the moment that term
// comes true for its bearer, all knives with the same term on it are paid at once. Metres and seconds, y up.
export type Term = 'wall' | 'strike' | 'water' | 'three' | 'back' | 'stop' | 'fall' | 'bell';
export const TERMS: Term[] = ['wall', 'strike', 'water', 'three', 'back', 'stop', 'fall', 'bell'];
/** What a term multiplies the bill by, and the road that teaches it. */
export const TERM: Record<Term, { k: number; road: number }> = {
  wall: { k: 1, road: 0 }, strike: { k: 0.7, road: 1 }, water: { k: 1.1, road: 2 }, three: { k: 1.3, road: 5 },
  back: { k: 1.2, road: 6 }, stop: { k: 1.1, road: 7 }, fall: { k: 1.4, road: 10 }, bell: { k: 0.8, road: 12 },
};
export type Kind = 'hare' | 'crow' | 'pig' | 'coon' | 'toad' | 'mantis' | 'monk' | 'twin' | 'king' | 'ferry' | 'clerk';
interface Beast { hp: number; hit: number; gap: number; coins: number; r: number; speed: number }
export const KIND: Record<Kind, Beast> = {
  hare: { hp: 24, hit: 6, gap: 2.4, coins: 4, r: 0.5, speed: 3 },
  crow: { hp: 18, hit: 5, gap: 1.8, coins: 4, r: 0.45, speed: 4.2 },
  pig: { hp: 60, hit: 14, gap: 3.2, coins: 9, r: 0.7, speed: 2.2 },
  coon: { hp: 45, hit: 8, gap: 2.6, coins: 8, r: 0.55, speed: 3 },
  toad: { hp: 70, hit: 10, gap: 3, coins: 10, r: 0.7, speed: 1.4 },
  mantis: { hp: 55, hit: 12, gap: 2, coins: 11, r: 0.55, speed: 3.2 },
  monk: { hp: 90, hit: 12, gap: 3.4, coins: 14, r: 0.65, speed: 1.3 },
  twin: { hp: 50, hit: 10, gap: 2.2, coins: 10, r: 0.5, speed: 2.8 },
  king: { hp: 260, hit: 14, gap: 2.6, coins: 60, r: 1.25, speed: 2.6 },
  ferry: { hp: 420, hit: 16, gap: 2.4, coins: 110, r: 1.05, speed: 3 },
  clerk: { hp: 620, hit: 18, gap: 2.4, coins: 180, r: 1, speed: 2.2 },
};
export interface Road { mobs: Partial<Record<Kind, number>>; k: number; fee: number; boss?: Kind; /** Rocks, puddles, and whether a wall runs along the far side. */ rocks: number; water: number; wall: boolean; /** Paid at once for the second stamp. */ big: number; land: number }
export const ROADS: Road[] = [
  { mobs: { hare: 14 }, k: 1.2, fee: 30, rocks: 2, water: 0, wall: true, big: 2, land: 0 },
  { mobs: { hare: 12, crow: 10 }, k: 1.25, fee: 30, rocks: 4, water: 0, wall: true, big: 2, land: 1 },
  { mobs: { hare: 10, toad: 8 }, k: 1, fee: 40, rocks: 2, water: 3, wall: false, big: 2, land: 2 },
  { mobs: { hare: 12, pig: 8, crow: 6 }, k: 1.05, fee: 40, rocks: 4, water: 1, wall: true, big: 3, land: 0 },
  { mobs: { pig: 6, hare: 8 }, k: 1.5, fee: 120, boss: 'king', rocks: 4, water: 1, wall: false, big: 3, land: 3 },
  { mobs: { coon: 13, crow: 14 }, k: 1.55, fee: 60, rocks: 3, water: 1, wall: false, big: 4, land: 1 },
  { mobs: { coon: 9, pig: 9, toad: 6 }, k: 1.15, fee: 60, rocks: 4, water: 2, wall: false, big: 4, land: 3 },
  { mobs: { mantis: 14, hare: 12 }, k: 1.15, fee: 70, rocks: 3, water: 1, wall: false, big: 4, land: 0 },
  { mobs: { toad: 12, crow: 16, mantis: 5 }, k: 1.3, fee: 70, rocks: 1, water: 4, wall: false, big: 4, land: 2 },
  { mobs: { toad: 9, crow: 12 }, k: 1.8, fee: 200, boss: 'ferry', rocks: 1, water: 4, wall: false, big: 4, land: 2 },
  { mobs: { monk: 11, coon: 11 }, k: 1.6, fee: 90, rocks: 3, water: 1, wall: true, big: 5, land: 3 },
  { mobs: { twin: 22, mantis: 8 }, k: 1.35, fee: 90, rocks: 3, water: 2, wall: false, big: 5, land: 1 },
  { mobs: { pig: 14, crow: 16, twin: 8 }, k: 1.5, fee: 100, rocks: 3, water: 2, wall: false, big: 5, land: 0 },
  { mobs: { monk: 10, mantis: 12, pig: 8 }, k: 1.35, fee: 110, rocks: 4, water: 2, wall: true, big: 6, land: 3 },
  { mobs: { twin: 8, monk: 6 }, k: 1.95, fee: 300, boss: 'clerk', rocks: 3, water: 2, wall: true, big: 6, land: 1 },
];
export const COST = { sharp: [80, 130, 190, 260, 340, 430, 530, 640, 760, 890], knives: [90, 160, 250, 360, 490, 640, 810, 1000], guard: [80, 140, 220, 320, 430, 560, 700, 850] };
export type Gear = Record<keyof typeof COST, number>;
/** How many terms go along, and which are known when `done` roads are behind. */
export const slots = (road: number): number => (road >= 9 ? 4 : road >= 4 ? 3 : 2);
export const known = (done: number): Term[] => TERMS.filter((t) => TERM[t].road <= done);
/** The road (from 0) that brings each later rule. */
export const RULE = { interest: 3, forgive: 8, tear: 11, move: 13, chain: 14 };

/** What a blow costs, on top of the numbers above. */
const SORE = 1.35;
export const W = 22, H = 11.4, FLOOR = 0.8, TOP = 9.8, REACH = 7, LATE = 15;
export interface Knife { id: number; state: 'hand' | 'fly' | 'on' | 'ground' | 'back' | 'lent'; x: number; y: number; on: number; term: Term; age: number; t: number }
export interface Foe {
  id: number; kind: Kind; big: boolean; boss: boolean; x: number; y: number; r: number; hp: number; max: number;
  state: 'come' | 'go' | 'wind' | 'act' | 'rest' | 'stun' | 'fly' | 'rub'; t: number; cool: number; dx: number; dy: number;
  /** Where it looks. */ lx: number; ly: number; still: number; back: number; touch: boolean; wet: boolean; twin: number; fast: number; friend: number;
  /** Lives of a boss already gone. */ seg: number; swings: number; spin: number; goal: number; rub: number; page: number; /** The term the office refuses today. */ no: Term | null; /** The term it paid last. */ paid: Term | null; /** How often running. */ same: number; gone: boolean;
}
export interface Rock { x: number; y: number; r: number; kind: 'rock' | 'boat' }
export interface Pool { x: number; y: number; r: number; t: number }
export interface Shot { x: number; y: number; dx: number; dy: number; t: number; T: number; r: number; hit: number; kind: 'spit' | 'bead' | 'knife' | 'curse' | 'oar'; tx: number; ty: number; word?: Curse; dead?: boolean }
export type Curse = 'stand' | 'water' | 'wall' | 'throw';
export const CURSES: Curse[] = ['stand', 'water', 'wall', 'throw'];
export type News =
  | { k: 'bill'; x: number; y: number; n: number; sum: number; term: Term; foes: number; id: number; chain: number; half: boolean }
  | { k: 'throw' | 'ouch' | 'dodge' | 'jump' | 'late' | 'pick' | 'tea' | 'clear' | 'field' | 'wave' | 'tear' | 'ring' | 'forgive' | 'empty' | 'flip' | 'catch' | 'rub' | 'seg' | 'spit' | 'splash' | 'curse' | 'cursed'; x: number; y: number; id?: number }
  | { k: 'fall'; x: number; y: number; kind: Kind; coins: number; big: boolean }
  | { k: 'no'; term: Term; x: number; y: number };
export interface Hand { x: number; y: number; toss: boolean; flip: boolean; flipHeld: boolean; dodge: boolean; dodgeHeld: boolean }
export type Mode = 'road' | 'old' | 'night';
type At = { x: number; y: number };
const far = (a: At, b: At): number => Math.hypot(a.x - b.x, a.y - b.y);

export class Debt {
  me = { x: 2, y: 5, hp: 100, max: 100, lx: 1, ly: 0, dodge: 0, wait: 0, dx: 1, dy: 0, hurt: 0, still: 0 };
  knives: Knife[] = []; foes: Foe[] = []; rocks: Rock[] = []; pools: Pool[] = []; shots: Shot[] = []; news: News[] = [];
  curses: { word: Curse; age: number }[] = [];
  field = 0; time = 0; at = 0; coins = 0; /** Most paid at once. */ most = 0; bad = 0; hits = 0; over: null | 'won' | 'down' = null;
  tea: At | null = null; clear = false; rings = 2; torn = false; road: Road; li = 0; readonly one: number; readonly mode: Mode;
  private level: number; private queue: { kind: Kind; big: boolean }[][] = []; private ids = 1; private tossed = 0;
  private group = { t: -9, foes: new Set<number>() }; private last = -9; private chain = 0; private flipT = 0; private bellT = 0; private flipUsed = false; private bellUsed = false; private calm = 0; private curseT = 5;

  readonly n: number; readonly terms: Term[]; readonly gear: Gear; readonly rnd: () => number;
  constructor(n: number, terms: Term[], gear: Gear, rnd: () => number, o: { mode?: Mode; learned?: number } = {}) {
    this.n = n; this.terms = terms; this.gear = gear; this.rnd = rnd; this.mode = o.mode ?? 'road'; this.level = o.learned ?? n; this.road = this.mode === 'night' ? night(0, rnd) : ROADS[n];
    this.one = 10 + 3 * gear.sharp; this.me.hp = this.me.max = 100 + 12 * gear.guard;
    for (let i = 0; i < 6 + gear.knives; i++) this.knives.push({ id: i, state: 'hand', x: 0, y: 0, on: 0, term: terms[0], age: 0, t: 0 });
    this.plan(); this.enter();
  }
  get term(): Term { return this.terms[this.at] ?? this.terms[0]; }
  get inHand(): number { let n = 0; for (const k of this.knives) if (k.state === 'hand') n++; return n; }
  get wavesLeft(): number { if (this.mode === 'night') return 0; const q = this.queue.length; return this.road.boss ? (this.field === 2 ? 0 : q - (this.field === 0 ? 3 : 1)) : q - (2 - this.field) * 2; }
  has(rule: keyof typeof RULE): boolean { return this.level >= RULE[rule]; }
  on(f: Foe): Knife[] { return this.knives.filter((k) => k.state === 'on' && k.on === f.id); }
  foe(id: number): Foe | undefined { return this.foes.find((f) => f.id === id && !f.gone); }

  /** Two waves in each of three clearings, the last the fullest; there one big debtor stands for five small ones. */
  private plan(): void {
    const { mobs, boss } = this.road, { rnd } = this, all: { kind: Kind; big: boolean }[] = [], kinds = Object.keys(mobs) as Kind[];
    const main = [...kinds].sort((a, b) => (mobs[b] ?? 0) * KIND[b].hp - (mobs[a] ?? 0) * KIND[a].hp)[0], one = !boss && this.mode !== 'night' && this.n > 0;
    for (const k of kinds) { let c = mobs[k] ?? 0; if (one && k === main) c = Math.max(1, c - 5); if (k === 'twin') c -= c % 2; for (let i = 0; i < c; i++) all.push({ kind: k, big: false }); }
    // Mixed, but twins stay together.
    const units: { kind: Kind; big: boolean }[][] = [], tw = all.filter((m) => m.kind === 'twin');
    for (let i = 0; i < tw.length; i += 2) units.push([tw[i], tw[i + 1]]);
    for (const m of all) if (m.kind !== 'twin') units.push([m]);
    for (let i = units.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [units[i], units[j]] = [units[j], units[i]]; }
    const share = this.mode === 'night' ? [1] : boss ? [2, 3, 3, 4] : [2, 3, 3, 3, 3.5, 3.5], total = share.reduce((a, b) => a + b, 0), n = units.length;
    this.queue = share.map(() => []); let used = 0, sum = 0;
    share.forEach((s, i) => { sum += s; const upto = i === share.length - 1 ? n : Math.round((n * sum) / total); while (used < upto) this.queue[i].push(...units[used++]); });
    if (one) this.queue[5].unshift({ kind: main, big: true });
    if (boss) this.queue.push([{ kind: boss, big: false }]);
  }
  private enter(): void {
    const { rnd, me } = this, r = this.road, bossHere = !!r.boss && this.field === 2;
    this.rocks = []; this.pools = []; this.shots = []; this.foes = []; this.tea = null; this.clear = false; this.rings = 2; this.curses = []; this.calm = 0;
    for (const k of this.knives) k.state = 'hand';
    me.x = 2; me.y = 5; me.lx = 1; me.ly = 0;
    if (r.boss === 'ferry' && bossHere) {
      for (const x of [8.6, 11, 13.4]) for (const y of [3.4, 5.6, 7.8]) this.pools.push({ x, y, r: 1.6, t: 1e9 });
      this.rocks = [{ x: 6.4, y: 8, r: 0.8, kind: 'boat' }, { x: 15.6, y: 8, r: 0.8, kind: 'boat' }];
    } else {
      const free = (x: number, y: number, gap: number): boolean => Math.hypot(x - 2, y - 5) > 2.6 && Math.hypot(x - W / 2, y - 5) > 2.4 && [...this.rocks, ...this.pools].every((o) => Math.hypot(o.x - x, o.y - y) > o.r + gap);
      const place = (count: number, gap: number, put: (x: number, y: number) => void): void => { for (let i = 0, tries = 0; i < count && tries < 400; tries++) { const x = 4 + rnd() * (W - 7.5), y = 2 + rnd() * (TOP - 3.6); if (free(x, y, gap)) { put(x, y); i++; } } };
      place(bossHere ? Math.max(3, r.rocks) : r.rocks, 2.4, (x, y) => this.rocks.push({ x, y, r: 0.75, kind: 'rock' }));
      place(r.water, 2, (x, y) => this.pools.push({ x, y, r: 1.3 + rnd() * 0.5, t: 1e9 }));
    }
    this.next();
  }
  private next(): void {
    const w = this.queue.shift(); if (!w) return; const { rnd } = this, first = this.n === 0 && this.mode === 'road' && this.time < 1; let pair: Foe | null = null;
    w.forEach((m, i) => {
      const k = KIND[m.kind], boss = m.kind === 'king' || m.kind === 'ferry' || m.kind === 'clerk', hp = k.hp * this.road.k * (m.big ? 5 : 1) * (this.n >= 4 ? 1.15 : 1), right = i % 3 !== 2 || this.time < 1;
      const f: Foe = {
        id: this.ids++, kind: m.kind, big: m.big, boss, x: boss ? W - 5 : right ? W - 1 - rnd() * 4 : 5 + rnd() * 6, y: boss ? 5.4 : FLOOR + 1 + rnd() * (TOP - FLOOR - 2), r: k.r * (m.big ? 1.55 : 1), hp, max: hp,
        state: 'come', t: 0.6 + i * 0.12, cool: 0.8 + rnd() * 1.6, dx: -1, dy: 0, lx: -1, ly: 0, still: 0, back: 0, touch: false, wet: false, twin: 0, fast: 0, friend: 0, seg: 0, swings: 0, spin: rnd() < 0.5 ? 1 : -1, goal: 0, rub: 6, page: 12, no: null, paid: null, same: 0, gone: false,
      };
      if (first) { f.x = 9 + i * 5; f.y = i ? 4.6 : 7.6; }
      if (m.kind === 'ferry') { f.x = 15.6; f.y = 6.4; }
      if (m.kind === 'twin') { if (pair) { f.twin = pair.id; pair.twin = f.id; f.x = pair.x + 0.9; f.y = Math.min(TOP - 0.6, pair.y + 0.9); pair = null; } else pair = f; }
      this.foes.push(f);
    });
    this.news.push({ k: 'wave', x: 0, y: 0 });
  }

  /** The one a thrown knife goes to: the nearest debtor in front, else the nearest in front, else the nearest. */
  aim(): Foe | null {
    const { me } = this, can = this.foes.filter((f) => !f.gone && f.friend <= 0 && f.state !== 'come' && far(f, me) <= REACH + f.r); if (!can.length) return null;
    const near = (l: Foe[]): Foe => l.reduce((a, b) => (far(a, me) - a.r <= far(b, me) - b.r ? a : b)), front = can.filter((f) => ((f.x - me.x) * me.lx + (f.y - me.y) * me.ly) / (far(f, me) || 1) > 0.5), one = near(front.length ? front : can), debt = front.filter((f) => this.on(f).length);
    if (!debt.length) return one; const d = near(debt); return far(one, me) < 1.6 ? one : d;
  }
  step(dt: number, h: Hand): void {
    this.news = []; if (this.over) return; this.time += dt; const { me } = this, l = Math.hypot(h.x, h.y), going = l > 0.15;
    me.hurt -= dt; me.wait -= dt; this.tossed -= dt;
    // Walking and slipping aside.
    if (h.dodge && me.wait <= 0) { me.dodge = 0.35; me.wait = 1.2; me.dx = going ? h.x / l : me.lx; me.dy = going ? h.y / l : me.ly; this.news.push({ k: 'dodge', x: me.x, y: me.y }); this.jump(); }
    if (me.dodge > 0) { me.dodge -= dt; me.x += me.dx * 8.6 * dt; me.y += me.dy * 8.6 * dt; }
    else if (going) { const v = 4.4 * Math.min(1, l); me.x += (h.x / l) * v * dt; me.y += (h.y / l) * v * dt; me.lx = h.x / l; me.ly = h.y / l; }
    me.still = going || me.dodge > 0 ? 0 : me.still + dt; let wall = false;
    for (const r of this.rocks) { const d = far(me, r) || 1, m = r.r + 0.35; if (d < m) { wall = true; me.x = r.x + ((me.x - r.x) / d) * m; me.y = r.y + ((me.y - r.y) / d) * m; } }
    if (me.y > TOP) { me.y = TOP; if (this.road.wall) wall = true; }
    me.y = Math.max(FLOOR, me.y); me.x = Math.max(0.6, Math.min(W - 0.6, me.x));
    this.buttons(dt, h);
    for (const k of this.knives) this.knife(k, dt);
    let busy = this.foes.filter((f) => f.state === 'wind' || f.state === 'act').length;
    for (const f of [...this.foes]) if (!f.gone) busy += this.mob(f, dt, busy);
    for (const f of [...this.foes]) if (!f.gone && f.state !== 'come') this.due(f);
    this.fly(dt); this.pools = this.pools.filter((p) => (p.t -= dt) > 0); this.foes = this.foes.filter((f) => !f.gone);
    this.cursing(dt, wall); this.flow(dt);
  }
  /** The ledger turns on letting go, held it lets a debtor off; the dodge held down rings the bell. */
  private buttons(dt: number, h: Hand): void {
    const { me } = this;
    if (h.flipHeld) { this.flipT += dt; if (this.flipT > 0.5 && !this.flipUsed && this.has('forgive')) { this.flipUsed = true; this.forgive(); } }
    else { if (h.flip || (this.flipT > 0 && !this.flipUsed)) { this.at = (this.at + 1) % this.terms.length; this.news.push({ k: 'flip', x: me.x, y: me.y }); } this.flipT = 0; this.flipUsed = false; }
    if (h.dodgeHeld) {
      this.bellT += dt;
      if (this.bellT > 0.5 && !this.bellUsed && this.terms.includes('bell')) { this.bellUsed = true; if (this.rings > 0) { this.rings--; this.news.push({ k: 'ring', x: me.x, y: me.y }); for (const f of [...this.foes]) this.pay(f, 'bell'); } else this.news.push({ k: 'empty', x: me.x, y: me.y }); }
    } else { this.bellT = 0; this.bellUsed = false; }
    if (!h.toss || this.tossed > 0) return;
    const k = this.knives.find((q) => q.state === 'hand'), f = this.aim(); this.tossed = 0.4;
    if (!k) { this.news.push({ k: 'empty', x: me.x, y: me.y }); return; }
    if (!f) { this.tossed = 0; return; }
    const d = far(f, me) || 1; me.lx = (f.x - me.x) / d; me.ly = (f.y - me.y) / d; Object.assign(k, { state: 'fly', on: f.id, term: this.term, x: me.x, y: me.y, t: 0, age: 0 }); this.news.push({ k: 'throw', x: me.x, y: me.y }); this.fulfil('throw');
  }
  private flow(dt: number): void {
    const { me } = this, left = this.foes.filter((f) => f.friend <= 0).length, boss = this.foes.some((f) => f.boss);
    if (!this.clear && !boss) {
      if (this.wavesLeft > 0) { if (left <= (this.n === 0 && this.field === 0 ? 0 : 2)) this.next(); }
      else if (left === 0 && (this.calm += dt) > 0.5) {
        this.clear = true; this.foes = []; this.shots = []; this.news.push({ k: 'clear', x: me.x, y: me.y });
        for (const k of this.knives) if (k.state !== 'hand') { k.state = 'back'; k.t = 0; }
        if (this.mode !== 'night' && this.field === 2) this.over = 'won'; else this.tea = { x: W / 2, y: 5 };
      }
    }
    if (this.tea && far(this.tea, me) < 1) { this.tea = null; me.hp = Math.min(me.max, me.hp + me.max * (this.mode === 'night' ? 0.2 : 0.3)); this.news.push({ k: 'tea', x: me.x, y: me.y }); }
    if (this.clear && !this.over && me.x > W - 1.1) { this.field++; if (this.mode === 'night') { this.li++; this.road = night(this.li, this.rnd); this.plan(); } this.enter(); this.news.push({ k: 'field', x: 0, y: 0 }); }
  }

  private knife(k: Knife, dt: number): void {
    const { me } = this; k.t += dt;
    if (k.state === 'fly') {
      const f = this.foe(k.on); if (!f) { k.state = 'back'; k.t = 0; return; }
      const d = far(k, f) || 1; if (d < f.r + 0.5 || k.t > 1.2) { k.state = 'on'; k.age = 0; k.t = 0; } else { k.x += ((f.x - k.x) / d) * 21 * dt; k.y += ((f.y - k.y) / d) * 21 * dt; }
    } else if (k.state === 'on') {
      k.age += dt; if (k.age <= LATE) return;
      const f = this.foe(k.on); k.state = 'ground'; k.t = 0; k.x = Math.max(0.8, Math.min(W - 0.8, (f?.x ?? me.x) + (this.rnd() - 0.5) * 1.2)); k.y = Math.max(FLOOR, (f?.y ?? me.y) - 0.4); this.bad++; this.news.push({ k: 'late', x: k.x, y: k.y });
    } else if (k.state === 'ground') { if (k.t > 0.3 && far(k, me) < 1) { k.state = 'hand'; this.news.push({ k: 'pick', x: k.x, y: k.y }); } }
    else if (k.state === 'back' && k.t > 0.35) k.state = 'hand';
  }
  /** Slipping aside while somebody strikes: the nearest debtor owes a second more. */
  private jump(): void {
    const { me } = this; if (!this.foes.some((f) => (f.state === 'act' || (f.state === 'wind' && f.t < 0.3)) && f.friend <= 0 && far(f, me) < f.r + 3)) return;
    const d = this.foes.filter((f) => this.on(f).length).sort((a, b) => far(a, me) - far(b, me))[0]; if (!d) return;
    for (const k of this.on(d)) k.age = Math.min(LATE - 0.5, k.age + 1); this.news.push({ k: 'jump', x: d.x, y: d.y, id: d.id });
  }
  private forgive(): void {
    const { me } = this, f = this.foes.filter((q) => !q.boss && q.friend <= 0 && this.on(q).length).sort((a, b) => far(a, me) - far(b, me))[0];
    if (!f || far(f, me) > REACH + 2) { this.news.push({ k: 'empty', x: me.x, y: me.y }); return; }
    this.home(f, this.on(f)); f.friend = 8; f.state = 'go'; this.news.push({ k: 'forgive', x: f.x, y: f.y, id: f.id });
  }
  private home(f: At, ks: Knife[]): void { for (const k of ks) { k.state = 'back'; k.t = 0; k.x = f.x; k.y = f.y; } }

  /** Which terms are true for this one just now. */
  private due(f: Foe): void {
    const ks = this.on(f); if (!ks.length) return; const w = f.twin ? this.foe(f.twin) : undefined;
    for (const t of new Set(ks.map((k) => k.term))) {
      let yes = false;
      if (t === 'wall') yes = f.touch || !!w?.touch; else if (t === 'water') yes = f.wet || !!w?.wet; else if (t === 'stop') yes = f.still >= 1 || (w?.still ?? 0) >= 1; else if (t === 'back') yes = f.back >= 0.5 || (w?.back ?? 0) >= 0.5;
      // A lonely boss: three knives at once count as three debts, close to Orin.
      else if (t === 'three') yes = this.foes.filter((o) => o !== f && !o.gone && this.on(o).length && far(o, f) < 3 + o.r).length >= 2 || (f.boss && ks.length >= 3 && far(f, this.me) < 3);
      if (yes) this.pay(f, t);
    }
  }
  /** The bill: every knife with this term, with interest, the more knives the dearer. */
  pay(f: Foe, term: Term): void {
    const ks = this.on(f).filter((k) => k.term === term); if (!ks.length || f.gone) return;
    if (f.no === term) { if (f.rub > 0.6) { this.news.push({ k: 'no', term, x: f.x, y: f.y }); f.rub = 0; } return; }
    const n = ks.length; let sum = 0; for (const k of ks) sum += this.one * (1 + Math.min(1, 0.1 * k.age)); sum *= (1 + 0.1 * (n - 1)) * TERM[term].k;
    // A boss knows the trick: every time the same term comes running it is worth half as much again.
    const half = f.boss && f.paid === term; if (f.boss) { f.same = half ? f.same + 1 : 0; f.paid = term; sum *= 0.5 ** f.same; }
    if (this.time - this.group.t > 0.8) this.group.foes.clear(); this.group.t = this.time; this.group.foes.add(f.id);
    if (this.has('chain')) { this.chain = this.time - this.last < 1 ? Math.min(5, this.chain + 1) : 0; sum *= 1 + 0.2 * this.chain; } this.last = this.time;
    const w = f.twin ? this.foe(f.twin) : undefined; if (w) this.group.foes.add(w.id); this.most = Math.max(this.most, this.group.foes.size);
    this.home(f, ks); f.still = 0; f.back = 0; this.news.push({ k: 'bill', x: f.x, y: f.y, n, sum: Math.round(sum), term, foes: this.group.foes.size, id: f.id, chain: this.chain, half });
    this.hurt(f, sum); if (w) this.hurt(w, sum * 0.6);
  }
  private hurt(f: Foe, sum: number): void {
    if (f.gone) return; f.hp -= sum;
    if (f.boss) { const floor = f.max * (1 - (f.seg + 1) / 3); if (f.hp > floor + 0.01) return; f.seg++; if (f.seg < 3) { f.hp = floor; this.shake(f); f.state = 'rest'; f.t = 1.2; f.cool = 1.4; this.news.push({ k: 'seg', x: f.x, y: f.y }); return; } }
    else if (f.hp > 0.01) return;
    f.gone = true; const c = Math.round(KIND[f.kind].coins * (f.big ? 5 : 1)); this.coins += c; this.news.push({ k: 'fall', x: f.x, y: f.y, kind: f.kind, coins: c, big: f.big });
    const near = this.foes.filter((o) => !o.gone && far(o, f) < 6), to = near.filter((o) => o.friend <= 0).sort((a, b) => far(a, f) - far(b, f))[0], ks = this.on(f);
    if (this.has('move') && to) for (const k of ks) { k.state = 'fly'; k.on = to.id; k.x = f.x; k.y = f.y; k.t = 0; } else this.home(f, ks);
    for (const o of near) { if (o.kind === 'monk') o.fast = 5; this.pay(o, 'fall'); }
  }
  /** All knives fall off it. */
  private shake(f: Foe): void { for (const k of this.on(f)) { const a = this.rnd() * 6.28; k.state = 'ground'; k.t = 0; k.x = Math.max(0.8, Math.min(W - 0.8, f.x + Math.cos(a) * 1.8)); k.y = Math.max(FLOOR, Math.min(TOP, f.y + Math.sin(a) * 1.4)); } }

  /** A blow on Orin; true when it lands. */
  private blow(hit: number, x: number, y: number): boolean {
    const { me } = this; if (me.dodge > 0 || me.hurt > 0 || this.clear) return false;
    me.hp -= hit * this.road.k * SORE * (this.mode === 'road' ? 1 : 0.7); me.hurt = 0.7; this.hits++; this.news.push({ k: 'ouch', x, y }); if (me.hp > 0) return true;
    if (this.has('tear') && !this.torn && this.mode !== 'night') { this.torn = true; this.coins = 0; me.hp = me.max * 0.6; me.hurt = 2; this.news.push({ k: 'tear', x: me.x, y: me.y }); } else { me.hp = 0; this.over = 'down'; }
    return true;
  }
  // After the end the others hold the ledger: words stick to Orin and fall due when they come true.
  private cursing(dt: number, wall: boolean): void {
    const { me } = this;
    if (this.curses.length) { for (const c of this.curses) c.age += dt; this.curses = this.curses.filter((c) => c.age < 10); if (this.pools.some((p) => far(p, me) < p.r)) this.fulfil('water'); if (wall) this.fulfil('wall'); if (me.still > 1) { me.still = 0; this.fulfil('stand'); } }
    if (this.mode !== 'old' || !this.foes.length || (this.curseT -= dt) > 0) return; this.curseT = 4.6;
    const f = this.foes[Math.floor(this.rnd() * this.foes.length)]; if (f.state === 'come' || f.friend > 0) return;
    const d = far(f, me) || 1; this.shots.push({ x: f.x, y: f.y, dx: ((me.x - f.x) / d) * 7.5, dy: ((me.y - f.y) / d) * 7.5, t: 0, T: 3, r: 0.35, hit: 0, kind: 'curse', tx: 0, ty: 0, word: CURSES[Math.floor(this.rnd() * 4)] }); this.news.push({ k: 'curse', x: f.x, y: f.y });
  }
  private fulfil(w: Curse): void { const c = this.curses.filter((q) => q.word === w && q.age > 0.4); if (!c.length) return; this.curses = this.curses.filter((q) => !c.includes(q)); const { me } = this; me.hurt = 0; this.blow(c.reduce((a, q) => a + 9 * (1 + 0.1 * q.age), 0), me.x, me.y); }
  private fly(dt: number): void {
    const { me } = this;
    for (const s of this.shots) {
      s.t += dt;
      if (s.kind === 'spit') { if (s.t < s.T) continue; s.dead = true; this.news.push({ k: 'splash', x: s.tx, y: s.ty }); if (Math.hypot(me.x - s.tx, me.y - s.ty) < 1.15) this.blow(s.hit, s.tx, s.ty); if (this.pools.filter((p) => p.t < 1e8).length < 5) this.pools.push({ x: s.tx, y: s.ty, r: 1.25, t: 14 }); continue; }
      s.x += s.dx * dt; s.y += s.dy * dt;
      if (s.x < 0 || s.x > W || s.y < 0 || s.y > H || s.t > s.T || (s.kind !== 'oar' && this.rocks.some((r) => far(r, s) < r.r))) { s.dead = true; if (s.kind === 'knife') this.land(s); continue; }
      if (far(s, me) >= s.r + 0.38) continue;
      if (s.kind === 'curse') { if (me.dodge <= 0) { s.dead = true; if (this.curses.length < 4) this.curses.push({ word: s.word!, age: 0 }); this.news.push({ k: 'cursed', x: me.x, y: me.y }); } }
      else if (s.kind === 'knife') { s.dead = true; if (me.dodge > 0 || me.hurt > 0) { this.knives[s.tx].state = 'hand'; this.news.push({ k: 'catch', x: me.x, y: me.y }); } else { this.blow(s.hit, s.x, s.y); this.land(s); } }
      else if (this.blow(s.hit, s.x, s.y)) s.dead = true;
    }
    this.shots = this.shots.filter((s) => !s.dead);
  }
  private land(s: Shot): void { const k = this.knives[s.tx]; k.state = 'ground'; k.t = 0; k.x = Math.max(1, Math.min(W - 1, s.x)); k.y = Math.max(FLOOR, Math.min(TOP, s.y)); }

  // ───────── Those who owe ─────────
  /** One step of one of them; 1 when it begins to strike. */
  private mob(f: Foe, dt: number, busy: number): number {
    const { me, rnd } = this, k = KIND[f.kind]; f.t -= dt; f.cool -= dt; f.fast -= dt; let vx = 0, vy = 0, begun = 0;
    if (f.state === 'come') { if (f.t <= 0) f.state = 'go'; return 0; }
    let goal: At = me;
    if (f.friend > 0) { f.friend -= dt; const o = this.foes.filter((q) => !q.gone && q.friend <= 0).sort((a, b) => far(a, f) - far(b, f))[0]; if (!o) return 0; goal = o; f.state = 'go'; f.cool = Math.max(f.cool, 0.1); if (far(o, f) < o.r + f.r + 0.6 && (f.goal -= dt) <= 0) { f.goal = 1; this.hurt(o, this.one * 1.4); } }
    const dx = goal.x - f.x, dy = goal.y - f.y, d = Math.hypot(dx, dy) || 1, ux = dx / d, uy = dy / d, ready = f.cool <= 0 && busy < (f.boss ? 9 : 3), v = k.speed * (f.fast > 0 ? 2.1 : 1) * (f.big ? 0.85 : 1), bite = f.r + 0.42;
    const wind = (t: number): void => { f.state = 'wind'; f.t = t; f.dx = ux; f.dy = uy; begun = 1; this.pay(f, 'strike'); const w = f.twin ? this.foe(f.twin) : undefined; if (w) this.pay(w, 'strike'); };
    const face = (x: number, y: number): void => { const l = Math.hypot(x, y); if (l > 0.05) { f.lx = x / l; f.ly = y / l; } };
    const walk = (x: number, y: number, s: number): void => { const l = Math.hypot(x, y) || 1; vx = (x / l) * s; vy = (y / l) * s; face(vx, vy); };
    const act = (t: number): void => { f.state = 'act'; f.t = t; };
    const rest = (t: number): void => { f.state = 'rest'; f.t = t; f.cool = k.gap * (0.85 + rnd() * 0.3); };
    /** Rushing straight on; against a stone it is stunned. */
    const rush = (s: number, len: number, after: number, dizzy: number): void => { vx = f.dx * s; vy = f.dy * s; face(vx, vy); if (d < bite) this.blow(k.hit, f.x, f.y); if (f.touch && f.t < len - 0.05 && dizzy) { f.state = 'stun'; f.t = dizzy; f.cool = k.gap; } else if (f.t <= 0) rest(after); };
    const shoot = (kind: Shot['kind'], fan: number, gap: number, s: number, r: number, hit: number): void => { for (let i = 0; i < fan; i++) { const a = (i - (fan - 1) / 2) * gap, c = Math.cos(a), n = Math.sin(a); this.shots.push({ x: f.x, y: f.y, dx: (ux * c - uy * n) * s, dy: (ux * n + uy * c) * s, t: 0, T: 2.6, r, hit: k.hit * hit, kind, tx: 0, ty: 0 }); } this.news.push({ k: 'spit', x: f.x, y: f.y }); };
    const s = f.state;
    if (s === 'stun') { if (f.t <= 0) f.state = 'go'; }
    else if (s === 'rest') { if (f.t <= 0) f.state = 'go'; if (f.kind !== 'pig' && f.kind !== 'king' && f.kind !== 'crow') face(ux, uy); }
    else if (f.kind === 'hare') {
      if (s === 'go') { if (ready && d < 5) wind(0.5); else if (d > 4.4) walk(dx, dy, v); else if (d < 2.6) walk(-dx, -dy, v * 0.8); else walk(-dy * f.spin + dx * 0.15, dx * f.spin + dy * 0.15, v * 0.6); }
      else if (s === 'wind') { if (f.t <= 0) act(0.62); } else rush(11, 0.62, 0.5, 0.9);
    } else if (f.kind === 'crow') {
      if (s === 'go') { const a = Math.atan2(f.y - goal.y, f.x - goal.x) + f.spin * 0.5; walk(goal.x + Math.cos(a) * 3.7 - f.x, goal.y + Math.sin(a) * 3 - f.y, v); face(ux, uy); if (ready && d < 5.2) wind(0.4); }
      else if (s === 'wind') { if (f.t <= 0) act(0.6); } else rush(10, 0.6, 1.5, 0);
    } else if (f.kind === 'pig') {
      if (s === 'go') { if (ready && d < 8) wind(0.6); else walk(dx, dy, d > 5 ? v : v * 0.35); } else if (s === 'wind') { if (f.t <= 0) act(0.9); } else rush(9, 0.9, 1.2, 1.1);
    } else if (f.kind === 'coon') {
      // It hides behind the others until it is ready.
      if (s === 'go') {
        const o = f.cool > 0.3 ? this.foes.filter((q) => q !== f && !q.gone && q.kind !== 'crow').sort((a, b) => far(a, f) - far(b, f))[0] : undefined;
        if (ready && d < 2.6) wind(0.45); else if (f.cool <= 0.3) walk(dx, dy, v * 1.15);
        else if (o && far(o, me) > 1) { const e = far(o, me), tx = o.x + ((o.x - me.x) / e) * 1.5 - f.x, ty = o.y + ((o.y - me.y) / e) * 1.5 - f.y; if (Math.hypot(tx, ty) > 0.3) walk(tx, ty, v); else face(ux, uy); }
        else if (d < 3) walk(-dx, -dy, v * 0.7); else walk(-dy * f.spin, dx * f.spin, v * 0.5);
      } else if (s === 'wind') { if (f.t <= 0) act(0.3); } else rush(8, 0.3, 0.45, 0);
    } else if (f.kind === 'toad') {
      // After spitting it hops into its own puddle and sits there: that is where "in the water" comes true.
      if (s === 'go' && f.goal > 0 && f.friend <= 0) { f.goal -= dt; if (Math.hypot(f.dx - f.x, f.dy - f.y) > 0.5) walk(f.dx - f.x, f.dy - f.y, 2.7); else face(ux, uy); }
      else if (s === 'go') { face(ux, uy); if (ready && d < 8) wind(0.65); else if (d > 6.4) walk(dx, dy, v); else if (d < 3) walk(-dx, -dy, v * 1.2); }
      else if (f.t <= 0) { this.shots.push({ x: f.x, y: f.y, dx: 0, dy: 0, tx: me.x, ty: me.y, t: 0, T: 0.8, r: 1, hit: k.hit, kind: 'spit' }); this.news.push({ k: 'spit', x: f.x, y: f.y }); rest(0.9); f.dx = me.x; f.dy = me.y; f.goal = 2.4; }
    } else if (f.kind === 'mantis') {
      // It stands quite still for a second before two cuts.
      if (s === 'go') { if (f.goal > 0) { f.goal -= dt; face(ux, uy); if (f.goal <= 0) { if (busy < 3) { f.swings = 2; wind(0.28); } else f.goal = 0.2; } } else if (f.cool <= 0 && d < 2.3) f.goal = 1.1; else if (d > 1.9) walk(dx, dy, f.cool > 0.4 ? v * 0.6 : v); else face(ux, uy); }
      else if (s === 'wind') { if (f.t <= 0) { act(0.2); f.dx = ux; f.dy = uy; } }
      else { vx = f.dx * 7; vy = f.dy * 7; if (d < bite + 0.65) this.blow(k.hit * 0.7, f.x, f.y); if (f.t <= 0) { if (--f.swings > 0) { f.state = 'wind'; f.t = 0.32; } else rest(0.6); } }
    } else if (f.kind === 'monk') {
      if (s === 'go') { if (ready && d < 2.4) wind(0.75); else if (d > 1.6) walk(dx, dy, v); else face(ux, uy); }
      else if (s === 'wind') { if (f.t <= 0) { act(0.25); if (d < 2.6 + f.r * 0.4) this.blow(k.hit, f.x, f.y); } } else if (f.t <= 0) rest(0.8);
    } else if (f.kind === 'twin') {
      const w = f.twin ? this.foe(f.twin) : undefined;
      if (s === 'go') { if (ready && d < 3.4 && w?.state !== 'wind' && w?.state !== 'act') wind(0.4); else { const a = Math.atan2(f.y - goal.y, f.x - goal.x) + (w && w.id < f.id ? 0.3 : -0.3), tx = goal.x + Math.cos(a) * 3 - f.x, ty = goal.y + Math.sin(a) * 2.6 - f.y; if (Math.hypot(tx, ty) > 0.3) walk(tx, ty, v); face(ux, uy); } }
      else if (s === 'wind') { if (f.t <= 0) act(0.45); } else rush(9, 0.45, 0.5, 0.8);
    } else if (f.kind === 'king') {
      // Every eight seconds he runs to a stone and rubs the knives off, which is a wall as well.
      f.rub += dt;
      if (s === 'go') { if (f.rub > 8 && this.on(f).length && this.rocks.length) { f.state = 'rub'; f.t = 3; f.goal = this.rocks.map((r, i) => [far(r, f), i]).sort((a, b) => a[0] - b[0])[0][1]; } else if (ready && d < 9) wind(0.7); else walk(dx, dy, d > 4 ? v : v * 0.4); }
      else if (s === 'rub') { const r = this.rocks[f.goal]; walk(r.x - f.x, r.y - f.y, 5.5); if (f.touch || f.t <= 0) { f.rub = 0; const seg = f.seg; if (f.touch) this.pay(f, 'wall'); if (!f.gone && seg === f.seg) { this.shake(f); this.news.push({ k: 'rub', x: f.x, y: f.y }); f.state = 'rest'; f.t = 0.8; } } }
      else if (s === 'wind') { if (f.t <= 0) act(0.95); }
      else { rush(9.5, 0.95, 1.1, 1.3); if (f.state === 'rest' && f.seg > 0 && ++f.swings % 2) { f.state = 'go'; f.cool = 0.1; } }
    } else if (f.kind === 'ferry') {
      // Two boats, water between them; he leaps across and throws back a knife he owes for.
      if (s === 'go') { face(ux, uy); if (ready) { f.swings++; if (f.swings % 3 === 0) { f.goal = 1 - f.goal; f.state = 'fly'; f.t = 1.1; f.dx = f.x; f.dy = f.y; } else wind(0.7); } }
      else if (s === 'fly') { const x = f.goal ? 6.4 : 15.6, u = 1 - Math.max(0, f.t) / 1.1; f.x = f.dx + (x - f.dx) * u; f.y = f.dy + (6.4 - f.dy) * u; face(x - f.dx, 0); if (f.t <= 0) { f.state = 'rest'; f.t = 0.4; f.cool = 0.7; if (d < 2.4) this.blow(k.hit, f.x, f.y); } }
      else if (s === 'wind') {
        if (f.t <= 0) {
          act(0.3); const own = this.on(f);
          if (d < 3) this.blow(k.hit, f.x, f.y);
          else if (own.length && f.swings % 2 === 0) { own[0].state = 'lent'; this.shots.push({ x: f.x, y: f.y, dx: ux * 9, dy: uy * 9, t: 0, T: 2.4, r: 0.4, hit: k.hit * 0.7, kind: 'knife', tx: own[0].id, ty: 0 }); this.news.push({ k: 'spit', x: f.x, y: f.y }); }
          else shoot('oar', f.seg ? 3 : 2, 0.33, 7.5, 0.5, 0.75);
        }
      } else if (f.t <= 0) rest(0.5);
    } else if (f.kind === 'clerk') {
      // Every twelve seconds he turns a page and says which term the office refuses today.
      f.rub += dt; f.page -= dt; if (f.page <= 0) { f.page = 12; const l = this.terms.filter((t) => t !== f.no); f.no = l[Math.floor(rnd() * l.length)] ?? null; if (f.no) this.news.push({ k: 'no', term: f.no, x: f.x, y: f.y }); }
      if (s === 'go') { if (ready) wind(0.7); else if (d > 3.2) walk(dx, dy, v); else walk(-dy * f.spin, dx * f.spin, v * 0.7); }
      else if (s === 'wind') { if (f.t <= 0) { if (d < 2.8) act(0.35); else { shoot('bead', 3 + f.seg * 2, 0.27, 6.6, 0.34, 0.7); rest(1.1); } } } else rush(9, 0.35, 0.8, 1);
    }
    this.move(f, vx * dt, vy * dt, dt); return begun;
  }
  /** Moving, and what it runs into. */
  private move(f: Foe, mx: number, my: number, dt: number): void {
    const { me } = this, ox = f.x, oy = f.y, flies = f.kind === 'crow' || f.kind === 'ferry'; f.x += mx; f.y += my; f.touch = false;
    if (!flies) {
      for (const r of this.rocks) { const e = far(f, r) || 1, m = r.r + f.r * 0.8; if (e >= m + 0.05) continue; f.touch = true; if (e < m) { const nx = (f.x - r.x) / e, ny = (f.y - r.y) / e; f.x = r.x + nx * m; f.y = r.y + ny * m; if (f.state === 'go') { f.x -= ny * f.spin * 2.4 * dt; f.y += nx * f.spin * 2.4 * dt; } } }
      if (this.road.wall && f.y > TOP - 0.05) f.touch = true;
    }
    if (f.state !== 'fly') for (const o of this.foes) if (o !== f && !o.gone) { const e = far(o, f), m = (o.r + f.r) * 0.95; if (e < m && e > 0.01) { f.x += ((f.x - o.x) / e) * (m - e) * 0.3; f.y += ((f.y - o.y) / e) * (m - e) * 0.3; } }
    f.x = Math.max(0.7, Math.min(W - 0.7, f.x)); f.y = Math.max(FLOOR, Math.min(TOP, f.y));
    f.wet = (f.kind !== 'crow' || f.state === 'rest') && this.pools.some((p) => far(p, f) < p.r + 0.2);
    f.still = Math.hypot(f.x - ox, f.y - oy) / Math.max(dt, 1e-4) < 0.4 ? f.still + dt : 0;
    f.back = ((me.x - f.x) * f.lx + (me.y - f.y) * f.ly) / (far(f, me) || 1) < -0.2 ? f.back + dt : 0;
  }
}
/** The road without an end: every clearing is one li. */
export function night(li: number, rnd: () => number): Road {
  const kinds: Kind[] = ['hare', 'crow', 'pig', 'coon', 'toad', 'mantis', 'monk', 'twin']; for (let i = 7; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [kinds[i], kinds[j]] = [kinds[j], kinds[i]]; }
  const pick = kinds.slice(0, li > 6 ? 3 : 2), budget = 260 + li * 26, mobs: Partial<Record<Kind, number>> = {};
  for (const k of pick) mobs[k] = Math.max(k === 'twin' ? 2 : 1, Math.min(8, Math.round(budget / pick.length / KIND[k].hp)));
  return { mobs, k: 1.3 + li * 0.05, fee: 0, rocks: 2 + Math.floor(rnd() * 3), water: 1 + Math.floor(rnd() * 3), wall: rnd() < 0.4, big: 99, land: Math.floor(li / 3) % 4 };
}
