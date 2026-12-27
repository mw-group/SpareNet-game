// Everything that happens, without a picture: the hero, the foes of the areas that are there, rest points, doors, ladders, lifts,
// things to take, the rooms of bosses, dying and waking, and the save. The checks play it alone.
//
// One step: the foes think (foes/), the fight turns wishes into moves (fight/), the walk carries the bodies (walk.ts), the blows land
// (fight/), and at last the world looks at what came of it.

import type { Post, Rope } from './fight/types';
import type { Folk } from './talk';
import type { Area, Body, Cord, Deeds, Dust, Field, Floor, FoePlace, Ground, HeroBody, Iron, Link, News, Order, PersonPlace, Room, Spot, Wish } from './types';
import { DEG, STEP } from './types';
import { crossed, through } from './borders';
import { dusty, plateAt, sheets } from './iron';
import { long, pace, Walk } from './walk';

/** What the other parts hand in: main.ts and the checks put them together, see parts.ts. */
export interface Parts {
  ground(areas: Area[]): Ground;
  hero(deeds: Deeds): HeroBody;
  /** In the air only what he wants is noted. */
  heroFalls(field: Field, wish: Wish): void;
  /** Weight left on the ground: the save afterwards, and what is lost by it. */
  leave(deeds: Deeds, count: number, at: [number, number, number]): { deeds: Deeds; lost: number };
  /** The grade of burden with so much more on it. */
  grade(deeds: Deeds, more: number): 0 | 1 | 2 | 3;
  loud(deeds: Deeds): number;
  /** He has just set weight down. */
  yields?(field: Field): void;
  /** What he holds up swallows every sound of his; how far he hears through walls when he stands still. */
  dries?(field: Field, foe: Body): void; blowsOf?(hero: HeroBody): NonNullable<Field['blows']>; lain?(foe: Body): boolean;
  muffled?(hero: HeroBody): boolean; ears?(hero: HeroBody): number;
  awake(foe: Body): boolean; phase(foe: Body): number;
  /** It notices the hero, whatever it hears or sees. */
  rouse(foe: Body): void;
  /** Lumps of lead that have fallen out of it. */
  shed(foe: Body): number;
  /** Fits life, stamina, load and the rest to what the hero wears and carries now. `full` heals as well. */
  refit(field: Field, deeds: Deeds, full: boolean): void;
  /** Whether his weapon is still hot from the last rest; how much of his weight stays on him when he falls. */
  hot?(field: Field, deeds: Deeds): boolean; keeps?(deeds: Deeds): number;
  /** The flask: how far it has come, what the deeds are once she has given it or has taken one thing for it, and how often one can drink. */
  flask?: { of(d: Deeds): Deeds['flask'] | null; given(d: Deeds): Deeds; better(d: Deeds, what: 'more' | 'better'): Deeds | null; holds(d: Deeds): number };
  foe(sort: string): Body;
  /** The names of all its blows. */
  moves(sort: string): string[];
  /** Weight it leaves. */
  worth(sort: string): number;
  think(field: Field, dt: number): Map<number, Order>;
  /** The foes forget the hero; with a list, these are gone and only they are forgotten. */
  forget(ids?: number[]): void;
  heroStep(field: Field, wish: Wish, dt: number): void;
  foeStep(field: Field, foe: Body, order: Order, dt: number): void;
  land(field: Field, dt: number): void;
  fallen(field: Field, body: Body, deep: number): void;
  /** The hero goes on elsewhere, with everything he is doing turned round. */
  turnBy(body: Body, turn: number, way: (x: number, z: number) => [number, number]): void;
  /** Moves on what was thrown; foes near where it comes down hear it. */
  fly(field: Field, dt: number): void;
  /** What is in the air. */
  flying(): readonly { id: number; x: number; y: number; z: number }[];
  /** Pillows that lie about. */
  pads(): readonly { x: number; y: number; z: number }[];
  /** Strips of cold lead that lie about. */
  pools(hero: HeroBody): NonNullable<Field['pools']>;
  lumps(hero: HeroBody): NonNullable<Field['lumps']>;
  /** The post he has left in the ground, standing or lying. */
  post(hero: HeroBody): Post | null; rope(hero: HeroBody): Readonly<Rope> | null;
  /** Takes back what a foe has taken off the hero; the weight of what he has thrown and not fetched. */
  /** Too large to be thrown about, or hurt by a fall. */
  large?(foe: Body): boolean;
  /** Takes one heap after the other and keeps them all. */
  gathers?(foe: Body): boolean;
  /** What lay on a floor that is gone lies on the next one. */
  sunk?(field: Field): void;
  repay(foe: Body): number; owed(hero: HeroBody): number;
  /** Spikes that lie about, how many hold in a foe, whether there is something in his ladle: for the picture. */
  /** Whom he has tied with a rope, and to what spot; null: only slower for it. */
  ties(): { who: Body; at: Spot | null }[];
  nails(hero: HeroBody): readonly { x: number; y: number; z: number; count: number }[]; stuckIn(foe: Body): number; ladleful(hero: HeroBody): boolean; /** Whether his shield has the print of a blow. */ printed(hero: HeroBody): boolean;
  /** Moves on what falls from above and says what has landed; `soon`: what is on its way; `clear`: all of it begins anew. */
  above(field: Field, falls: NonNullable<Area['falls']>, dt: number): { at: Spot; r: number }[];
  soon(now: number): NonNullable<Field['falls']>; clear(): void;
}

/** Something within reach of the hand, and what the button would do. */
export interface Near { what: 'rest' | 'light' | 'door' | 'ladder' | 'lift' | 'item' | 'chest' | 'talk' | 'read' | 'weight' | 'raise'; id: string; at: [number, number, number]; name?: string }

/** Only what is this near to the hero moves. */
export const AWAKE = 42, STOREY = 14;
export const still = (): Wish => ({ x: 0, z: 0, run: false, light: false, heavy: false, heavyHold: false, guardPress: false, guard: false, roll: false, drink: false, use: false, target: null });

export const fresh = (rest: string): Deeds => ({
  version: 1, rest, area: '', restArea: '', lit: [], at: null, hp: 0, drinks: -1, weight: 0, drop: null, stats: {}, bag: {}, up: {}, worn: {}, done: [], people: {}, deaths: 0, time: 0,
});

const flat = (a: { x: number; z: number }, x: number, z: number): number => Math.hypot(a.x - x, a.z - z);
/** Whether x, z lies in a convex outline, whichever way round it is written. */
export function within(p: readonly (readonly number[])[], x: number, z: number): boolean {
  let side = 0;
  for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length], s = (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]); if (s && side && s > 0 !== side > 0) return false; if (s) side = s; }
  return true;
}
const heightOf = (f: Floor): [number, number] => { let lo = Infinity, hi = -Infinity; for (let i = 0; i < f.p.length; i++) { const y = f.p[i][2]; if (y < lo) lo = y; if (y > hi) hi = y; } return [lo, hi]; };

/** So long the hero must be in another area before one that is no longer next to him is let go: he may turn round at the seam. */
const LINGER = 8;
/** After the name of the last foe: it has sat down and only waits to be lifted. */
const SAT = '-sat';
const NONE: readonly Cord[] = [];
/** Metres from her within which she takes something from his hand. */
const BY_HER = 4;
/** How many areas are there beside the one he is in; from how many metres before its way in one is fetched, how many more it stays, and how much nearer another has to be to take its place: so nobody who walks to and fro has them fetched each time. CLOSE: the same for a way out of an open place, see about(). */
const BESIDE = 2, FETCH = 60, KEEP = 20, NEARER = 8, CLOSE = 32;

export class World implements Field {
  now = 0;
  hero: HeroBody;
  foes: Body[] = [];
  /** Every foe of the areas that are there, near or far. */
  all: Body[] = [];
  ground: Ground;
  walk: Walk;
  deeds: Deeds;
  areas: Area[] = [];
  /** The area the hero is in. */
  here = '';
  near: Near | null = null;
  /** The room whose mist is shut, and the boss in it. */
  room: Room | null = null; boss: Body | null = null;
  /** Where a lift stands now: 0 at its low end, 1 at the high one. */
  lifts = new Map<string, number>();
  rested?: number;
  /** His weapon is hot: for the picture and the ear. */
  hot = false;
  /** What the people have to say; without it nobody speaks. */
  folk: Folk | null = null;
  /** The hint was touched. */
  wantUse = false;
  /** What he goes up to just now (grasp.ts): it stays at hand, whatever else he comes by. */
  prefers = '';
  readonly parts: Parts; private news: News[] = []; private seed: number; private ids = 1; private places = new Map<number, FoePlace>();
  /** A lift that comes because it was called. */
  private called = new Map<string, number>();
  private deadT = 0; private lookT = 0;

  constructor(parts: Parts, areas: Area[], deeds: Deeds, seed = 7) {
    this.parts = parts; this.deeds = deeds; this.seed = seed;
    this.ground = parts.ground(areas); this.hero = parts.hero(deeds); this.walk = new Walk(this);
    if (deeds.at) this.felled = new Set(deeds.down);
    this.add(areas);
    // In a game begun before the flask was hers to give he has it, and what was done for it by then is counted once.
    if (deeds.flask === undefined && parts.flask) deeds.flask = parts.flask.of(deeds);
    if (deeds.at === null) this.rested = this.now; parts.refit(this, deeds, deeds.at === null); this.hot = !!parts.hot?.(this, deeds);
    // The land may have been built anew since then: where nothing is under him any more he wakes at his lamp.
    if (deeds.at && !this.areaAt(deeds.at[0], deeds.at[1], deeds.at[2], 1)) { deeds.at = null; this.raiseAll(); }
    if (deeds.at) { this.walk.put(this.hero, ...deeds.at); if (deeds.hp > 0) this.hero.hp = Math.min(deeds.hp, this.hero.hpMax); if (deeds.drinks >= 0) this.hero.drinks = deeds.drinks; this.hero.gulps = deeds.gulps ?? 0; } else this.toRest();
    this.settle(this.areas);
    this.look();
  }

  // ───────── The field ─────────
  rnd(): number { this.seed = (this.seed * 48271) % 2147483647; return this.seed / 2147483647; }
  tell(n: News): void {
    this.news.push(n);
    if (n.t === 'died' && n.who !== this.hero) this.killed(n.who);
    if (n.t === 'cord-cut') this.snips(n.id); if (n.t === 'chain-hit') this.bites(n.id, n.force, n.at);
    if ((n.t === 'step' || n.t === 'roll' || n.t === 'landed') && n.who === this.hero && this.iron.size) this.rang(n.t);
    if (n.t === 'fell' && n.who.loose) this.went.set(n.who.id, { ...(this.walk.brink ?? n.who) });
    if (n.t === 'landed') { if (n.who === this.hero && this.now < this.spared) this.spared = 0; else this.parts.fallen(this, n.who, n.deep); }
  }
  dusts: Dust[] = [];
  /** The sheets of iron there are now, and where he was last loud on one. */
  private iron = new Map<Floor, number>(); rung: Field['rung'] = null;
  plate(at: Spot): number | null { return plateAt(this.iron, this.ground, at); }
  private rang(what: 'step' | 'roll' | 'landed'): void {
    const h = this.hero; if ((what === 'step' && !h.running) || this.parts.muffled?.(h)) return; const plate = this.plate(h); if (plate === null) return;
    const loud = what === 'step' ? 1 : what === 'roll' ? 2 : 3; this.rung = { x: h.x, y: h.y, z: h.z, plate, now: this.now, loud }; this.news.push({ t: 'rang', at: { x: h.x, y: h.y, z: h.z }, loud });
  }
  /** Ropes from the ground up, and those cut since he last woke or rested in the room of a boss that stands. */
  private strung: { cord: Cord; room: Room | null; iron?: Iron }[] = []; private snipped = new Set<string>(); private inRoom: Cord[] = []; private roomOf: Room | null = null;
  get cords(): readonly Cord[] { if (!this.strung.length) return NONE; if (this.roomOf !== this.room) { this.roomOf = this.room; this.inRoom = this.pick(); } return this.inRoom; }
  private pick(): Cord[] { return this.strung.filter((q) => !this.room || q.room?.id === this.room.id).map((q) => q.cord); }
  private string(): void {
    this.strung = this.areas.flatMap((a) => (a.ropes ?? []).map((c) => { const [x, y, z] = c.at; return { ...(c.iron ? { iron: c.iron } : {}), cord: { id: c.id, x, y, z, cut: this.did(c.id) || this.snipped.has(c.id) || (!!c.iron && this.did(c.iron.slips)), ...(c.iron ? { iron: true } : {}) }, room: a.rooms.find((r) => y > r.y0 - 0.5 && y < r.y1 && within(r.p, x, z)) ?? null }; }));
    this.roomOf = this.room; this.inRoom = this.pick(); this.rings = this.areas.flatMap((a) => (a.rings ?? []).map(([x, y, z]) => ({ x, y, z })));
  }
  rings: readonly Spot[] = [];
  /** The rope he is caught in, for the picture. */
  get rope(): Readonly<Rope> | null { return this.parts.rope(this.hero); }
  /** One in a boss's room is there again with him, until he is dead. */
  private snips(id: string): void { const q = this.strung.find((c) => c.cord.id === id); if (!q) return; if (q.room) this.snipped.add(id); else { this.mark(id); this.ground.open(id); } }
  // ───────── A chain (types.ts, `Iron`) ─────────
  /** How many strong blows it has had, and how far its edge is down, 0 to 1, for the picture. */
  private bitten = new Map<string, number>(); readonly tips = new Map<string, number>();
  private parted(q: { cord: Cord }, t: 'chain-cut' | 'chain-freed', mark: string, at: Spot): void { q.cord.cut = true; this.tips.delete(q.cord.id); this.mark(mark); this.ground.open(mark); this.news.push({ t, id: q.cord.id, at }); }
  private bites(id: string, force: number, at: Spot): void {
    const q = this.strung.find((c) => c.cord.id === id), i = q?.iron; if (!q || !i || q.cord.cut) return; const ground = this.did(i.ground), bit = ground || force >= 3, n = (this.bitten.get(id) ?? 0) + (bit ? 1 : 0);
    this.bitten.set(id, n); if (ground || n >= i.blows) this.parted(q, 'chain-cut', id, at); else this.news.push({ t: 'chain-held', id, bit, at });
  }
  private presses(dt: number): void {
    const h = this.hero; for (const q of this.strung) {
      const i = q.iron; if (!i || q.cord.cut) continue; const id = q.cord.id, was = this.tips.get(id) ?? 0, on = h.way === 'ground' && h.stance !== 'dead' && h.load >= i.needs && Math.abs(h.y - i.at[1]) < 0.6 && flat(h, i.at[0], i.at[2]) <= i.r;
      const now = Math.min(1, Math.max(0, was + (on ? dt : -dt) / i.secs)); if (now === was) continue; this.tips.set(id, now); const at = { x: i.at[0], y: i.at[1], z: i.at[2] };
      if (now === 1) this.parted(q, 'chain-freed', i.slips, at); else if (was === 0) this.tell({ t: 'chain-tips', id, at });
    }
  }
  take(): News[] { const n = this.news; this.news = []; return n; }
  get weight(): number { return this.deeds.weight; }
  set weight(w: number) { this.deeds.weight = Math.max(0, Math.round(w)); this.parts.refit(this, this.deeds, false); }
  call(sort: string, at: Spot, face: number): Body {
    const b = this.parts.foe(sort); b.id = this.ids++; b.sort = sort; b.x = at.x; b.z = at.z; b.y = this.ground.floorAt(at.x, at.z, at.y + 0.3) ?? at.y; b.face = face; b.from = b.y;
    this.all.push(b); return b;
  }
  get blows(): Field['blows'] { return this.parts.blowsOf?.(this.hero); }
  get pools(): NonNullable<Field['pools']> { return this.parts.pools(this.hero); }
  get lumps(): NonNullable<Field['lumps']> { return this.parts.lumps(this.hero); }
  get loud(): number { return this.parts.muffled?.(this.hero) ? 0 : this.parts.loud(this.deeds); }
  place(foe: Body): FoePlace | null { return this.places.get(foe.id) ?? null; }

  // ───────── The areas ─────────
  /** Through the middle of a porch he goes on in the other one, which lies elsewhere and looks just the same (docs/SCALE.md). What lies about or flies stays behind. */
  private passes(was: Spot): void {
    const h = this.hero; if (h.way !== 'ground' || h.stance === 'dead') return; const j = crossed(this.areas, this.here, was, h); if (!j) return;
    // The other one is still on its way: he waits at the line. Beyond it lies the half of the passage that has no door, and from there no way leads out.
    if (!this.has(j.to)) { h.x = was.x; h.z = was.z; h.vx = h.vz = 0; return; }
    const p = through(this.areas, this.here, was, h); if (!p) return;
    const from = { x: h.x, y: h.y, z: h.z }, at = p.at(h); Object.assign(h, at); h.from = h.y; this.parts.turnBy(h, p.turn, p.way); this.walk.safe = this.walk.safe.map((q) => p.at(q));
    this.near = null; this.held = null; this.tell({ t: 'passed', to: p.to, turn: p.turn, from, at: { x: at.x, y: at.y, z: at.z } }); this.look();
  }
  /** More of the world is there: the ground is laid anew, its foes take their places. */
  add(areas: Area[]): void {
    const more = areas.filter((a) => !this.areas.some((o) => o.id === a.id)); if (!more.length) return;
    this.areas.push(...more); for (const a of more) a.floors.forEach((f, i) => { if (this.broken.has(a.id + ':' + i)) this.gone.add(f); }); this.lay();
    for (const a of more) { this.raise(a); for (const l of a.links) if (l.kind === 'lift' && !this.lifts.has(l.id)) this.lifts.set(l.id, l.one && this.did(l.id) ? (l.first === 'high' ? 0 : 1) : l.first === 'high' || (l.needs !== undefined && !l.floats) ? 1 : 0); }
    this.settle(more);
  }
  /** Lifts that were let go once wait at the end that is nearer to the hero: after a rest, after waking, and in an area that comes. */
  private settle(areas: Area[]): void {
    for (const a of areas) for (const l of a.links) if (l.kind === 'lift' && !l.one && l.needs === undefined && this.walk.ride?.link !== l && (!l.first || this.did(l.id))) { this.called.delete(l.id); this.lifts.set(l.id, Math.abs(this.hero.y - l.low[1]) < Math.abs(this.hero.y - l.high[1]) ? 0 : 1); }
  }
  private lay(): void {
    for (const a of this.areas) for (const f of a.floors) if (f.layer && this.did(this.through(a, f.layer))) this.gone.add(f);
    this.ground = this.parts.ground(this.areas); for (const id of this.deeds.done) this.ground.open(id); this.left.clear();
    this.over = this.areas.flatMap((a) => a.falls ?? []); if (this.room) this.ground.mist(this.room.id, true); for (const f of this.gone) this.ground.fall?.(f);
    this.unbury(); this.iron = sheets(this.areas); this.rung = null; this.string();
  }
  /** The floors of a boss's room are whole again, and his heap would lie under them: it lies on the uppermost one instead. */
  private unbury(): void {
    const d = this.deeds.drop; if (!d || this.bearer) return; const [x, y, z] = d.at; let top = -Infinity;
    for (const a of this.areas) for (const f of a.floors) if (f.layer && !this.gone.has(f) && within(f.p, x, z)) top = Math.max(top, heightOf(f)[1]);
    if (top > y + 0.5) d.at = [x, this.ground.floorAt(x, z, top + 0.3) ?? y, z];
    // A porch that leads elsewhere now, or nowhere: what lay in it lies on the nearest ground before it.
    if (this.areaAt(x, y, z, 1.5)) return;
    for (const a of this.areas) if (a.bygone?.some((f) => within(f.p, x, z) && Math.abs(heightOf(f)[1] - y) < 1.5)) {
      let near = Infinity; for (const f of a.floors) {
        const [lo, hi] = heightOf(f), xs = f.p.map((c) => c[0]), zs = f.p.map((c) => c[1]), into = (v: number, l: number[]): number => { const p = Math.min(...l) + 0.6, q = Math.max(...l) - 0.6; return p > q ? (p + q) / 2 : Math.min(q, Math.max(p, v)); };
        if (hi - lo > 0.1 || Math.abs(hi - y) > 1.5 || f.door || f.layer || f.bears !== undefined || f.look === 'unseen' || f.look === 'roof') continue; const nx = into(x, xs), nz = into(z, zs), far = Math.hypot(nx - x, nz - z); if (far < near && within(f.p, nx, nz)) { near = far; d.at = [nx, hi, nz]; }
      }
    }
  }
  /** The places where things come down, of all areas that are there. */
  private over: NonNullable<Area['falls']> = [];
  falls: NonNullable<Field['falls']> = [];
  /** This one is far away and goes, with everything in it. What was done there is in the deeds; who was struck down and what broke since the last rest is remembered. */
  remove(id: string): void {
    const a = this.areas.find((q) => q.id === id); if (!a) return;
    const mine = new Set(a.foes), off = this.all.filter((f) => mine.has(this.places.get(f.id)!)), ids = off.map((f) => f.id);
    this.areas = this.areas.filter((q) => q !== a); this.all = this.all.filter((f) => !off.includes(f)); this.foes = this.foes.filter((f) => !off.includes(f));
    for (const f of off) this.repaid(f);
    for (const i of ids) { this.places.delete(i); if (this.bearer?.id === i) this.bearer = null; } this.parts.forget(ids); if (a.falls?.length) { this.parts.clear(); /* The scene may draw before the next step, and its model is gone by then. */ this.falls = []; }
    for (const f of a.floors) this.gone.delete(f);
    for (const l of a.links) { const to = this.called.get(l.id); if (to !== undefined) { this.lifts.set(l.id, to); this.called.delete(l.id); } }
    this.near = null; this.held = null; this.lay();
  }
  /** Whoever has gone for good is in nobody's way any more. */
  private left = new Set<string>();
  private leaves(): void { for (const a of this.areas) for (const p of a.people) if (!this.left.has(p.who) && this.folk?.gone(p.who, this.deeds)) { this.left.add(p.who); this.ground.open('left-' + p.who); } }
  has(id: string): boolean { return this.areas.some((a) => a.id === id); }
  /** Ids of areas that should be fetched now; for a dead hero first the one he will wake in, then the one behind the door he has his hand on, then the nearest. While there are as many as there is room for, one has to go first. */
  wanted(): string[] {
    const a = this.areas.find((q) => q.id === this.here), r = this.deeds.restArea; if (this.going) return this.has(r) ? [] : [r];
    const first = (id: string): number => (this.dead && id === r ? -2 : id === this.held?.to ? -1 : a ? this.wayTo(a, id) : 0);
    return [...new Set([...(this.dead && r ? [r] : []), ...(a && this.areas.length <= BESIDE ? this.about(a) : [])])].filter((id) => !this.has(id)).sort((p, q) => first(p) - first(q));
  }
  /** The neighbours that have to be there: those one sees, and as many of the others as there is room for, the nearest first. */
  private about(a: Area): string[] {
    const { next } = a; if (!a.sees && next.length <= BESIDE) return next; const sees = a.sees ?? [], far = (id: string, less: number): number => this.wayTo(a, id) - (this.has(id) ? less : 0);
    // An open place: the first ones of its list lie in plain view and are there everywhere; one of the others takes the place of the farthest of them, but only close to the way that leads into it.
    if (!a.sees) { const more = next.slice(BESIDE).filter((id) => far(id, NEARER) < CLOSE).sort((p, q) => far(p, NEARER) - far(q, NEARER)).slice(0, 1); return [...next.slice(0, BESIDE).sort((p, q) => far(p, NEARER) - far(q, NEARER)).slice(0, BESIDE - more.length), ...more]; }
    return [...sees, ...next.filter((id) => !sees.includes(id) && far(id, KEEP) < FETCH).sort((p, q) => far(p, NEARER) - far(q, NEARER)).slice(0, Math.max(1, BESIDE - sees.length))];
  }
  /** Metres to the nearest way that leads from this area into that one; 0 if the map does not say where it is. */
  private wayTo(a: Area, id: string): number {
    const h = this.hero, at = [...(a.seams ?? []).filter((s) => s.to === id).map((s) => [(s.a[0] + s.b[0]) / 2, s.y0, (s.a[1] + s.b[1]) / 2]), ...(a.joins ?? []).filter((j) => j.to === id).map((j) => [(j.a[0] + j.b[0]) / 2, j.y0, (j.a[1] + j.b[1]) / 2]), ...a.doors.filter((d) => d.to === id).map((d) => d.at), ...a.links.filter((l) => l.to === id).flatMap((l) => [l.low, l.high]), ...(a.ways ?? []).filter((v) => v.to === id).map((v) => v.at)];
    return at.length ? Math.min(...at.map(([x, y, z]) => Math.hypot(x - h.x, y - h.y, z - h.z))) : 0;
  }
  /** Ids of areas that may go: neither here nor next to here, and nobody in them has to do with the hero. `now`: without lingering. */
  stale(now = false): string[] {
    if (this.going) { const to = this.deeds.restArea, by = this.known.find((q) => q.id === to)?.next ?? []; return this.areas.filter((q) => q.id !== to && !by.includes(q.id)).map((q) => q.id); }
    const a = this.areas.find((q) => q.id === this.here); if (!a || (!now && (this.hereT < LINGER || this.dead || this.room || this.hero.way !== 'ground'))) return [];
    const about = this.about(a); return this.areas.filter((q) => q !== a && !about.includes(q.id) && (now || !this.foes.some((f) => f.stance !== 'dead' && this.parts.awake(f) && q.foes.includes(this.places.get(f.id)!)))).map((q) => q.id);
  }
  /** Seconds since the hero came into this area. */
  private hereT = 0;
  /** Foes struck down and boards broken since the hero last rested: an area that comes back has them no more. */
  private felled = new Set<string>(); private broken = new Set<string>();
  did(id: string): boolean { return this.deeds.done.includes(id); }
  private mark(id: string): void { if (!this.did(id)) this.deeds.done.push(id); }

  private raise(a: Area): void {
    for (const p of a.foes) {
      if (this.did(p.id) || this.felled.has(p.id)) continue;
      const b = this.call(p.kind, { x: p.at[0], y: p.at[1], z: p.at[2] }, p.yaw ?? 0); b.key = p.id; this.places.set(b.id, p);
      // It had sat down already when he went: it sits there still.
      if (this.did(p.id + SAT)) b.hp = 1;
    }
  }
  /** Everything that was struck down stands again, but for bosses and what falls only once. */
  private raiseAll(): void {
    for (const f of this.all) this.repaid(f);
    this.all = []; this.foes = []; this.places.clear(); this.felled.clear(); this.broken.clear(); this.parts.forget(); this.parts.clear(); this.bearer = null; this.leaveRoom();
    this.rung = null; this.dusts = []; if (this.snipped.size) { this.snipped.clear(); this.string(); } if (this.gone.size) { this.gone.clear(); this.lay(); }
    for (const a of this.areas) this.raise(a);
  }
  private leaveRoom(): void { if (this.room) this.ground.mist(this.room.id, false); this.room = null; this.boss = null; }

  /** The area of the nearest floor above or below this place, no farther than `far` metres. */
  private areaAt(x: number, y: number, z: number, far: number): string {
    let best = '', gap = far;
    for (const a of this.areas) for (let i = 0; i < a.floors.length; i++) {
      const f = a.floors[i], [lo, hi] = heightOf(f), d = y < lo ? lo - y : y > hi ? y - hi : 0;
      if (d < gap && within(f.p, x, z)) { gap = d; best = a.id; }
    }
    return best;
  }
  /** Which area and which boss's room the hero stands in, and which foes are near. */
  /** With the tube on him he hears, while he stands still, the nearest of those he cannot see. One knock every two seconds or so. */
  private listens(): void {
    const h = this.hero, far = this.parts.ears?.(h) ?? 0; if (!far || h.stance !== 'idle' || h.way !== 'ground' || Math.hypot(h.vx, h.vz) > 0.1) { this.quietT = this.now; return; }
    if (this.now - this.quietT < 0.8 || this.now - this.heardT < 2.2) return;
    let best: Body | null = null, near = far; const eye = { x: h.x, y: h.y + 1.5, z: h.z };
    for (const f of this.foes) { const d = Math.hypot(f.x - h.x, f.y - h.y, f.z - h.z); if (d < near && f.stance !== 'dead' && f.way !== 'fall' && this.ground.ray(eye, { x: f.x, y: f.y + 1, z: f.z }, 0, false, true) < 1) { best = f; near = d; } }
    if (best) { this.heardT = this.now; this.tell({ t: 'overheard', at: { x: best.x, y: best.y + 1, z: best.z }, far: near }); }
  }
  private quietT = 0; private heardT = -9;
  private look(): void {
    const h = this.hero; this.leaves(); this.listens(); for (const f of this.all) if (f.holds && h.stance !== 'dead' && !this.parts.awake(f)) this.repaid(f);
    this.foes = this.all.filter((f) => f.way === 'fall' || (flat(h, f.x, f.z) < AWAKE && Math.abs(f.y - h.y) < STOREY));
    const best = this.areaAt(h.x, h.y, h.z, 6);
    if (best && best !== this.here) { this.here = best; this.hereT = 0; this.tell({ t: 'area', id: best }); }
    if (this.boss && this.parts.lain?.(this.boss)) { const id = this.place(this.boss)!.id + SAT; if (!this.did(id)) { this.mark(id); this.tell({ t: 'sat', who: this.boss }); } }
    if (!this.room && h.stance !== 'dead') for (const a of this.areas) for (const r of a.rooms) {
      if (h.y < r.y0 - 0.5 || h.y > r.y1 || !within(r.p, h.x, h.z)) continue;
      const boss = this.all.find((f) => f.stance !== 'dead' && this.place(f)?.room === r.id); if (!boss || this.did(this.place(boss)!.id + SAT)) continue;
      // The mist must not close on the hero's back.
      if (r.mist.some((m) => { const l = Math.hypot(m.b[0] - m.a[0], m.b[1] - m.a[1]); return Math.abs((m.b[0] - m.a[0]) * (h.z - m.a[1]) - (m.b[1] - m.a[1]) * (h.x - m.a[0])) / l < 1.4; })) continue;
      this.room = r; this.boss = boss; this.ground.mist(r.id, true); this.tell({ t: 'room', room: r.id, boss });
    }
  }

  // ───────── One step ─────────
  step(wish: Wish): void {
    const h = this.hero, dt = STEP; this.now += dt; this.hereT += dt; this.deeds.time += dt;
    if (h.stance === 'dead') h.stop = 0;
    const hot = !!this.parts.hot?.(this, this.deeds); if (hot !== this.hot) { this.hot = hot; this.changed(); }
    if (this.lookT-- <= 0) { this.lookT = 12; this.look(); }
    this.falls = this.over.length ? this.parts.soon(this.now) : [];
    const orders = this.parts.think(this, dt);
    // Behind the shut mist the boss knows that somebody is there.
    if (this.boss && this.boss.stance !== 'dead' && h.stance !== 'dead' && !this.parts.awake(this.boss)) this.parts.rouse(this.boss);
    h.vx = h.vy === 0 && h.way === 'ground' ? 0 : h.vx; if (h.way === 'ground') h.vz = 0;
    if (h.way === 'ground') this.parts.heroStep(this, wish, dt); else { if (h.way === 'fall') this.parts.heroFalls(this, wish); this.waits(h, dt); }
    if (this.ending) { orders.set(this.ending.id, { vx: 0, vz: 0, face: this.ending.face, turn: 0, ends: true }); this.ending = null; }
    for (const f of this.foes) {
      const o = orders.get(f.id);
      // A large one goes on with what it does while the floor falls away under it; only where it falls to is no longer its own affair.
      if (f.way === 'fall' && o && this.parts.large?.(f)) { const { vx, vz } = f; this.parts.foeStep(this, f, o, dt); f.vx = vx; f.vz = vz; if (o.sinks) this.sinks(f, o.sinks); continue; }
      if (f.way !== 'ground') { this.waits(f, dt); continue; }
      f.vx = f.vz = 0; if (!o) continue; this.parts.foeStep(this, f, o, dt); if (o.take && this.heap && f.stance !== 'dead') this.takes(f); if (o.drop) this.tell({ t: 'shed', who: f, count: o.drop });
      if (o.sinks) this.sinks(f, o.sinks);
      if (o.sweeps) this.sweeps(f, o.sweeps);
      if (o.settles) this.settles(f); if (o.dries) this.parts.dries?.(this, f);
      if (o.dust) this.dusts = dusty(this.dusts, 0, [{ y: f.y, ...o.dust }]);
    }
    // Struck on the ladder one lets go.
    if (h.way === 'climb' && (h.stance === 'hurt' || h.stance === 'down')) this.walk.drop(h);
    const up = this.climbs(wish);
    const was = { x: h.x, y: h.y, z: h.z }; if (h.stop <= 0) { this.walk.step(h, dt, up, wish.run); this.passes(was); }
    for (const f of this.foes) if (f.stop <= 0) this.walk.step(f, dt);
    this.keepIn(); this.boards(dt); this.presses(dt);
    if (this.dusts.length) this.dusts = dusty(this.dusts, dt); this.parts.land(this, dt); this.parts.fly(this, dt); if (this.over.length) for (const q of this.parts.above(this, this.over, dt)) this.tell({ t: 'crashed', ...q });
    this.liftsMove(dt);
    if (h.stance === 'dead') { this.near = null; if (this.deadT === 0) this.lose(); this.deadT += dt; return; }
    this.reach(); if (wish.use || this.wantUse) this.use(); this.wantUse = false;
    const w = this.held; if (!w) return;
    if (h.stance !== 'idle' || h.way !== 'ground' || flat(h, w.x, w.z) > 0.8) this.held = null; else if (this.has(w.to)) { this.held = null; this.near = w.near; this.use(); }
  }
  /** In the air and on a ladder the fight only lets the hurt pass. */
  private waits(b: Body, dt: number): void { if (b.stop > 0) { b.stop -= dt; return; } b.t += dt; if (b.stance === 'hurt' && b.t > 0.5) { b.stance = 'idle'; b.t = 0; } }
  private climbs(w: Wish): number {
    const h = this.hero; if (h.way !== 'climb') return 0;
    // Pushing towards the ladder goes up.
    const k = w.x * Math.sin(h.face / DEG) + w.z * Math.cos(h.face / DEG); return Math.abs(k) < 0.25 ? 0 : Math.sign(k);
  }
  /** Thin boards creak under one who is too heavy, and then they are gone. Whoever comes down on one from above counts as one grade heavier, and it goes at once. */
  private creak = 0; private air = false;
  private boards(dt: number): void {
    const h = this.hero, u = h.way === 'ground' ? this.ground.under?.(h.x, h.z, h.y) : null, down = this.air && h.way === 'ground' && h.from - h.y > 1.2; this.air = h.way === 'fall';
    if (!u || u.floor.bears === undefined || h.load + (down ? 1 : 0) <= u.floor.bears) { this.creak = Math.max(0, this.creak - dt); return; }
    this.creak += dt; if (this.creak < 0.7 && !down) return;
    this.creak = 0; this.gone.add(u.floor); for (const a of this.areas) { const i = a.floors.indexOf(u.floor); if (i >= 0) this.broken.add(a.id + ':' + i); } this.ground.fall?.(u.floor); this.tell({ t: 'broke', at: { x: h.x, y: h.y, z: h.z } });
    this.air = true; this.walk.through(h);
  }
  /** Boards that have broken since the hero last rested. */
  gone = new Set<Floor>();
  /** A boss does not leave its room. */
  private keepIn(): void {
    const b = this.boss, r = this.room; if (!b || !r || within(r.p, b.x, b.z)) return;
    const mx = r.p.reduce((n, c) => n + c[0], 0) / r.p.length, mz = r.p.reduce((n, c) => n + c[1], 0) / r.p.length, d = flat(b, mx, mz);
    b.x += (mx - b.x) / d * 0.08; b.z += (mz - b.z) / d * 0.08;
  }

  /** The hero's heap goes on its back; one that gathers keeps it with all it has taken off him. */
  private takes(b: Body): void {
    const d = this.deeds; if (this.parts.gathers?.(b) && d.drop) { b.holds = (b.holds ?? 0) + d.drop.weight; d.drop = null; } else this.bearer = b;
    this.tell({ t: 'carried-off', who: b });
  }
  /** He has lifted it down (`lifted`), and the picture of that is over: it is at its end, and he can move again. */
  released(b: Body): void { this.ending = b; this.free(); }
  private ending: Body | null = null;
  /** It lies down with the heap: the weight is gone, and so is it after the next rest. Whoever strikes it down after that gets nothing. */
  private settled = new Set<number>();
  private settles(b: Body): void {
    const d = this.deeds, p = this.place(b); if (!d.drop || this.bearer || flat(b, d.drop.at[0], d.drop.at[2]) > 2.5 || Math.abs(b.y - d.drop.at[1]) > 1.2) return;
    d.drop = null; this.settled.add(b.id); if (p) this.mark(p.id); this.tell({ t: 'settled', who: b });
  }
  /** The heap goes along before its board, a little in each step, and stops where the ground ends or something stands. */
  private sweeps(b: Body, to: { x: number; z: number }): void {
    const d = this.deeds.drop; if (!d || this.bearer || flat(b, d.at[0], d.at[2]) > 2.5 || Math.abs(b.y - d.at[1]) > 1) return;
    const [x, y, z] = d.at, dx = to.x - x, dz = to.z - z, l = Math.hypot(dx, dz); if (l < 1e-4) return;
    const k = Math.min(1, 0.15 / l), at = this.ground.move(x, z, y, dx * k, dz * k, 0.35), firm = (u: number, v: number): boolean => { const g = this.ground.floorAt(at.x + u, at.z + v, y + 0.3); return g !== null && Math.abs(g - y) < 0.4; };
    if (firm(0, 0) && firm(0.5, 0) && firm(-0.5, 0) && firm(0, 0.5) && firm(0, -0.5)) d.at = [at.x, this.ground.floorAt(at.x, at.z, y + 0.3)!, at.z];
  }
  /** Until then no landing hurts him: the floor went away under him, he did not fall off anything. */
  private spared = 0;
  /** A boss has broken through the floor of its room. What lies on it comes down as well. */
  private sinks(b: Body, layer: 1 | 2): void {
    const room = this.place(b)?.room, a = this.areas.find((q) => q.rooms.some((r) => r.id === room)); if (!room || !a) return;
    let any = false; a.floors.forEach((f, i) => { if (f.layer !== layer || this.gone.has(f)) return; any = true; this.gone.add(f); this.broken.add(a.id + ':' + i); this.ground.fall?.(f); }); if (!any) return;
    this.spared = this.now + 3; this.walk.safe = []; this.parts.sunk?.(this); this.tell({ t: 'sunk-in', room, layer });
    const d = this.deeds.drop; if (d) d.at[1] = Math.min(d.at[1], this.ground.floorAt(d.at[0], d.at[2], d.at[1] + 0.3) ?? d.at[1]);
  }
  /** Which floors stay broken: those of a boss that is dead. */
  private through(a: Area, layer: number): string { return `${a.id}-sunk-${layer}`; }

  /** Who rushed over an edge, and from where: what it carried stays up there. */
  private went = new Map<number, Spot>();
  /** What it had taken off him is his again. */
  private repaid(b: Body): void { const n = b.holds ? this.parts.repay(b) : 0; if (n) { this.weight += n; this.tell({ t: 'repaid', who: b, count: n }); } }
  private killed(b: Body): void {
    // Its load lies where it fell, unless that is where nobody gets down to: then where it was taken.
    if (this.bearer === b) { const d = this.deeds.drop, w = this.went.get(b.id); this.bearer = null; if (d) { if (w) d.at = [w.x, w.y, w.z]; else if (b.way === 'ground') d.at = [b.x, b.y, b.z]; this.tell({ t: 'set-down', who: b }); } }
    this.repaid(b); const w = this.settled.has(b.id) || this.felled.has(this.place(b)?.id ?? '') ? 0 : Math.max(0, this.parts.worth(b.sort) - (b.eased ?? 0)); if (w) { this.weight += w; this.news.push({ t: 'weight', count: w }); }
    const p = this.place(b); if (p?.room || p?.once) this.mark(p.id); else if (p) this.felled.add(p.id);
    if (p?.room) for (const a of this.areas) if (a.rooms.some((r) => r.id === p.room)) { for (const f of a.floors) if (f.layer && this.gone.has(f)) this.mark(this.through(a, f.layer)); for (const c of this.strung) if (c.room?.id === p.room && c.cord.cut) this.mark(c.cord.id); }
    if (p?.room && this.room?.id === p.room) { const g = this.room.gives; if (g && !this.deeds.bag[g]) { this.deeds.bag[g] = 1; this.news.push({ t: 'found', item: g, count: 1 }); } this.news.push({ t: 'won', room: p.room, boss: b }); this.leaveRoom(); }
    else if (p?.room && this.did(p.id + SAT)) this.news.push({ t: 'won', room: p.room, boss: b });
  }

  // ───────── Dying and resting ─────────
  /** What the hero carried stays where he last stood safely. An older heap is gone. */
  /** Chooses where his weight comes to lie, by what the eye sees. */
  lays: (() => Spot) | null = null;
  /** He fell where he stood: on firm ground, that he has not dropped down to or ridden to in the last second. There the weight may lie beside him. */
  private onFoot(): boolean { const h = this.hero, y = this.ground.floorAt(h.x, h.z, h.y + 0.3), way = [h, ...this.walk.safe]; return h.way === 'ground' && !this.walk.ride && this.walk.safe.length > 0 && y !== null && Math.abs(y - h.y) < 0.3 && way.every((q, i) => !i || Math.abs(q.y - way[i - 1].y) < 0.6); }
  private lose(): void {
    for (const f of this.all) if (f.holds) this.deeds.weight += this.parts.repay(f);
    const n = Math.max(0, this.deeds.weight - (this.parts.keeps?.(this.deeds) ?? 0)), at = this.lays && this.onFoot() ? this.lays() : { ...(this.walk.safe[this.walk.safe.length - 1] ?? this.hero) }; if (!this.walk.safe.length) at.y = this.ground.floorAt(at.x, at.z, at.y + 0.3) ?? at.y;
    if (n > 0) { const l = this.parts.leave(this.deeds, n, [at.x, at.y, at.z]); this.deeds = l.deeds; this.bearer = null; if (l.lost) this.news.push({ t: 'lost-weight', count: l.lost }); this.news.push({ t: 'dropped', count: n }); }
    this.deeds.deaths++; this.deeds.at = null;
  }
  /** Seconds since the hero died, 0 while alive. The picture decides when to wake him. */
  get dead(): number { return this.hero.stance === 'dead' ? Math.max(this.deadT, 1e-6) : 0; }
  wake(): void { this.deadT = 0; this.folk?.rested(this.deeds); this.raiseAll(); this.toRest(); this.settle(this.areas); this.rested = this.now; this.parts.refit(this, this.deeds, true); this.look(); this.tell({ t: 'woke' }); }
  private toRest(): void {
    const all = this.areas.flatMap((a) => a.rests), start = this.areas.find((a) => a.start)?.start; let r = all.find((q) => q.id === this.deeds.rest);
    if (!r && start) { this.walk.put(this.hero, ...start); return; }
    r ??= all[0]; if (!r) return;
    const a = (r.yaw ?? 0) / DEG; this.walk.put(this.hero, r.at[0] + Math.sin(a) * 1.4, r.at[1], r.at[2] + Math.cos(a) * 1.4, r.yaw ?? 0);
  }
  private rest(id: string): void {
    const d = this.deeds, first = !d.lit.includes(id); this.seat = first ? '' : id; d.rest = id; d.restArea = this.areas.find((a) => a.rests.some((q) => q.id === id))?.id ?? ''; if (first) { d.lit.push(id); this.tell({ t: 'lit', rest: id }); return; }
    const h = this.hero, r = this.areas.flatMap((a) => a.rests).find((q) => q.id === id)!;
    h.face = Math.atan2(r.at[0] - h.x, r.at[2] - h.z) * DEG; h.way = 'still'; h.wayT = 0; h.vx = h.vz = 0;
    this.folk?.rested(this.deeds); this.raiseAll(); this.settle(this.areas); this.rested = this.now; this.parts.refit(this, d, true); this.tell({ t: 'rested', rest: id });
  }
  /** Up from the rest point, away from the door, the talk is over. */
  free(): void { const h = this.hero; if (this.going) return; this.seat = ''; if (h.way === 'still') { h.way = 'ground'; h.wayT = 0; } }
  /** The lamp he sits at, and whether he is on his way to another. */
  private seat = ''; private going = false;
  /** All areas there are, near and far, with the ids of their rest points: play.ts knows them. */
  known: { id: string; next: string[]; rests: string[] }[] = [];
  /** The lamps that burn, in the order of the areas; `here` is the one he sits at. */
  lamps(): { id: string; area: string; here: boolean }[] {
    const all = this.known.length ? this.known : this.areas.map((a) => ({ id: a.id, rests: a.rests.map((r) => r.id) }));
    return all.flatMap((a) => a.rests.filter((id) => this.deeds.lit.includes(id)).map((id) => ({ id, area: a.id, here: id === this.seat })));
  }
  /** He sits at one lamp and goes to another that burns. The picture turns dark, takes away what is stale(true), brings what is wanted(), then calls arrive(). */
  travel(id: string): boolean {
    const to = this.lamps().find((l) => l.id === id), d = this.deeds; if (!to || !this.seat || to.here || this.going || this.room || this.hero.way !== 'still') return false;
    const from = this.seat; this.going = true; d.rest = id; d.restArea = to.area; this.tell({ t: 'travelled', from, to: id }); return true;
  }
  /** Like waking there: life and flask are full, and what was struck down stands again. False while the area is not there yet. */
  arrive(): boolean {
    const d = this.deeds; if (!this.going || !this.has(d.restArea)) return false;
    this.going = false; this.seat = ''; this.folk?.rested(this.deeds); this.raiseAll(); this.toRest(); this.settle(this.areas); this.rested = this.now; this.parts.refit(this, d, true); this.look(); this.tell({ t: 'arrived', rest: d.rest }); return true;
  }

  // ───────── The flask ─────────
  /** She gives it to him, full. False if he has it already. */
  handFlask(): boolean {
    const p = this.parts.flask; if (!p || p.of(this.deeds)) return false;
    this.deeds = p.given(this.deeds); this.fill(); this.tell({ t: 'flask-given' }); return true;
  }
  /** He gives her one thing for it: only while she is there and he is with her. One step at once, and it is full again. */
  fillFlask(what: 'more' | 'better'): boolean {
    const p = this.parts.flask, g = this.guest; if (!p || !g || flat(this.hero, g[0], g[2]) > BY_HER || Math.abs(g[1] - this.hero.y) > 1.6) return false;
    const d = p.better(this.deeds, what); if (!d) return false; this.deeds = d; this.fill(); this.tell({ t: 'flask-raised', what, level: d.flask![what] }); return true;
  }
  private fill(): void { this.changed(); this.hero.drinks = this.parts.flask!.holds(this.deeds); }
  /** After the menu changed what is worn or bought. */
  /** One is out of the hand. */
  spent(what: string): void { const b = this.deeds.bag; b[what] = Math.max(0, (b[what] ?? 0) - 1); this.changed(); }
  changed(): void { this.parts.refit(this, this.deeds, false); }
  /** Who has the heap on their back. The save keeps the place it was taken from. */
  bearer: Body | null = null;
  /** Lays weight on the ground. Only one heap is the hero's own: `lostBy` says what would be lost. */
  get heap(): Spot | null { const d = this.deeds.drop; return d && !this.bearer ? { x: d.at[0], y: d.at[1], z: d.at[2] } : null; }
  layDown(share: number): void {
    const d = this.deeds, h = this.hero, n = Math.round(d.weight * share); if (n <= 0 || h.way !== 'ground' || h.stance !== 'idle') return;
    const l = this.parts.leave(d, n, [h.x, h.y, h.z]); this.deeds = l.deeds; this.bearer = null; this.changed(); if (l.lost) this.tell({ t: 'lost-weight', count: l.lost });
    this.tell({ t: 'laid-down', count: n }); this.parts.yields?.(this);
  }

  // ───────── The hand ─────────
  private reach(): void {
    const h = this.hero; this.near = null; if (h.way !== 'ground' || h.stance !== 'idle') return;
    let best = 9;
    const see = (what: Near['what'], id: string, at: readonly number[], far: number, name?: string): void => {
      const d = flat(h, at[0], at[2]); if (d > far || Math.abs(at[1] - h.y) > 1.6) return;
      // Rather what lies ahead than what lies behind; and what can be taken before what stays: once it is taken, the other is at hand.
      const a = Math.abs((((Math.atan2(at[0] - h.x, at[2] - h.z) * DEG - h.face) % 360) + 540) % 360 - 180), k = d + (d > 0.5 ? a / 90 : 0) - (this.prefers === id ? 4 : 0) - (what === 'item' ? 0.8 : name === 'guide' && this.eager ? 2 : 0);
      if (k < best) { best = k; this.near = { what, id, at: [at[0], at[1], at[2]], name }; }
    };
    const d = this.deeds; if (d.drop && !this.bearer) see('weight', 'weight', d.drop.at, 1.5);
    const calm = !this.room; for (const f of this.foes) if (f.move === 'waits' && this.parts.lain?.(f)) see('raise', String(f.id), [f.x, f.y, f.z], f.r + 1.4);
    for (const a of this.areas) {
      if (calm) for (const r of a.rests) see(d.lit.includes(r.id) ? 'rest' : 'light', r.id, r.at, 2);
      for (const i of a.items) if (!this.did(i.id)) see(i.chest ? 'chest' : 'item', i.id, i.at, 1.7, i.item);
      for (const q of a.doors) if (!this.did(q.id)) see('door', q.id, q.at, q.wide / 2 + 1.3);
      if (calm && this.guest) see('talk', 'guide', this.guest, this.eager ? 2.6 : 1.9, 'guide');
      if (calm) for (const p of a.people) if (this.there(p) && !this.folk?.silent(p.who, d)) see('talk', p.id, p.at, 2.2, p.who);
      for (const q of a.signs ?? []) see('read', q.id, q.at, 1.8);
      for (const l of a.links) if (!l.self && (!l.door || this.did(l.door))) for (const at of !l.one ? [l.low, l.high] : /* it goes one way and once */ this.did(l.id) ? [] : [l.first === 'low' ? l.low : l.high]) see(l.kind, l.id, at, l.kind === 'lift' ? 1.6 : 1.3);
    }
  }
  /** Where the lamplighter is to be spoken to; null while she is away (lamplighter.ts). */
  guest: readonly number[] | null = null;
  /** She knows how to get past what struck him down last: she comes before the lamp. */
  eager = false;
  /** What she is doing, by the name of the movement: for the ear. */
  guestDoes?: string;
  /** Who has come while one looked there: he is not there before one has looked away. The picture knows (scene.ts). */
  readonly unseen = new Set<string>();
  /** Whether this person stands at this place now. */
  there(p: PersonPlace): boolean { return !this.unseen.has(p.who) && (!p.stage || (this.deeds.people[p.who] ?? '') === p.stage) && !this.folk?.gone(p.who, this.deeds); }
  private find<T extends { id: string }>(of: (a: Area) => T[], id: string): T { for (const a of this.areas) { const q = of(a).find((o) => o.id === id); if (q) return q; } throw new Error(id); }
  use(): void {
    const n = this.near, h = this.hero, d = this.deeds; if (!n) return;
    if (n.what === 'weight') { const w = d.drop!.weight; d.drop = null; this.weight = d.weight + w; this.tell({ t: 'picked-up', count: w }); }
    else if (n.what === 'rest' || n.what === 'light') this.rest(n.id);
    else if (n.what === 'read') this.tell({ t: 'read', id: n.id });
    else if (n.what === 'raise') { const f = this.foes.find((q) => String(q.id) === n.id); if (f) { h.way = 'still'; h.wayT = 0; h.face = Math.atan2(f.x - h.x, f.z - h.z) * DEG; this.tell({ t: 'lifted', who: f }); } }
    else if (n.what === 'talk') { h.way = 'still'; h.wayT = 0; h.face = Math.atan2(n.at[0] - h.x, n.at[2] - h.z) * DEG; this.tell({ t: 'talk', who: n.name! }); }
    else if (n.what === 'item' || n.what === 'chest') { const i = this.find((a) => a.items, n.id); this.mark(n.id); d.bag[i.item] = (d.bag[i.item] ?? 0) + (i.count ?? 1); this.tell({ t: 'found', item: i.item, count: i.count ?? 1 }); }
    else if (n.what === 'door') {
      const q = this.find((a) => a.doors, n.id), s = Math.sin(q.yaw / DEG), c = Math.cos(q.yaw / DEG), side = (x: number, z: number): number => Math.sign((x - q.at[0]) * s + (z - q.at[2]) * c);
      if (q.side && side(h.x, h.z) !== side(q.side[0], q.side[2])) this.tell({ t: 'other-side', id: q.id });
      else if (q.key && !d.bag[q.key]) this.tell({ t: 'locked', id: q.id });
      else if (!this.waitsFor(q.to, n)) { this.mark(q.id); this.ground.open(q.id); this.tell({ t: 'opened', id: q.id }); }
    } else {
      const l = this.find((a) => a.links, n.id), low = Math.abs(h.y - l.low[1]) < Math.abs(h.y - l.high[1]);
      if (l.one && this.did(l.id)) { this.tell({ t: 'other-side', id: l.id }); return; }
      // It is only marked as used once it can go: else it would refuse him when what lies behind has come.
      if (l.one && this.waitsFor(l.to, n)) return;
      if (l.first && !this.did(l.id)) { if ((l.first === 'low') !== low) { this.tell({ t: 'other-side', id: l.id }); return; } this.mark(l.id); this.tell({ t: 'opened', id: l.id }); if (l.alone) { this.lifts.set(l.id, 0); return; } }
      if (l.kind === 'lift') {
        const at = this.lifts.get(l.id) ?? 0;
        if (Math.abs(at - (low ? 0 : 1)) > 0.02) { this.called.set(l.id, low ? 0 : 1); this.tell({ t: 'moved', id: l.id }); return; }
        if (low && l.floats && l.needs !== undefined && this.pressing(l) >= l.needs) { this.tell({ t: 'too-heavy', id: l.id }); return; }
        if (!low && !l.floats && l.needs !== undefined && this.pressing(l) < l.needs) { this.tell({ t: 'too-light', id: l.id }); return; }
        if (this.waitsFor(l.to, n)) return;
        this.called.delete(l.id); this.sets = l.id;
      } else if (this.waitsFor(l.to, n)) return;
      this.walk.mount(h, l); this.near = null; this.setsOut();
    }
  }
  /** The lift he has stepped onto: it is heard when it sets out, once he stands on it. */
  private sets = '';
  private setsOut(): void { const r = this.walk.ride; if (!this.sets || (r?.step && r.link.id === this.sets && this.hero.wayT < r.step.long)) return; this.tell({ t: 'moved', id: this.sets }); this.sets = ''; }
  /** Whether the hand is at a lift that stands at its other end: there is nothing here to step on, only the rope. */
  away(n: Near): boolean { if (n.what !== 'lift') return false; const l = this.find((a) => a.links, n.id), low = Math.abs(this.hero.y - l.low[1]) < Math.abs(this.hero.y - l.high[1]); return Math.abs((this.lifts.get(l.id) ?? 0) - (low ? 0 : 1)) > 0.02; }
  /** What lies behind is not there yet: the hand stays on it, and it opens by itself. */
  private held: { near: Near; to: string; x: number; z: number } | null = null;
  private waitsFor(to: string | undefined, near: Near): boolean { if (!to || this.has(to)) return false; if (this.held?.near.id !== near.id) this.tell({ t: 'slow', id: near.id }); this.held = { near, to, x: this.hero.x, z: this.hero.z }; return true; }
  /** How laden the hero is on a lift, with the heap that lies on it. */
  private pressing(l: Link): number { const p = this.deeds.drop, on = p && !this.bearer && flat({ x: l.high[0], z: l.high[2] }, p.at[0], p.at[2]) < 2; return this.parts.grade(this.deeds, on ? p.weight : 0); }
  /** Those nobody has to let go: they feel who stands on them. */
  private stood = 0; private still = new Set<string>();
  private feels(dt: number): void {
    const h = this.hero, d = this.deeds; let on = false;
    for (const a of this.areas) for (const l of a.links) if (l.self && l.needs !== undefined) {
      const home = l.floats ? 0 : 1, at = this.lifts.get(l.id) ?? home, spot = (k: number): Spot => ({ x: l.low[0] + (l.high[0] - l.low[0]) * k, y: l.low[1] + (l.high[1] - l.low[1]) * k, z: l.low[2] + (l.high[2] - l.low[2]) * k }), p = spot(at);
      const q = d.drop, heap = !!q && !this.bearer && Math.hypot(q.at[0] - p.x, q.at[2] - p.z) < 1.6 && Math.abs(q.at[1] - p.y) < 0.6, riding = this.walk.ride?.link === l;
      if (riding) { const r = this.walk.ride!; if (heap) q!.at = [q!.at[0], q!.at[1] + spot(r.k).y - p.y, q!.at[2]]; continue; }
      if (h.way === 'ground' && h.stance === 'idle' && flat(h, p.x, p.z) < 1.2 && Math.abs(h.y - p.y) < 0.5 && (at < 0.02 || at > 0.98)) {
        const grade = this.parts.grade(d, heap ? q!.weight : 0), down = grade >= l.needs; if (l.to && !this.has(l.to)) continue;
        // At rest under somebody it will not carry: said once, or he takes it for a thing that only lies there.
        if (down !== (at > 0.5)) { if (Math.abs(at - home) < 0.02 && !this.still.has(l.id)) { on = true; if ((this.stood += dt) > 1.2) { this.stood = 0; this.still.add(l.id); this.tell({ t: l.floats ? 'too-heavy' : 'too-light', id: l.id }); } } continue; }
        on = true; if ((this.stood += dt) > 0.6) { this.stood = 0; if (home && !down) this.still.add(l.id); this.called.delete(l.id); this.tell({ t: 'moved', id: l.id }); this.walk.mount(h, l); this.near = null; }
      // Never down onto his head. What lies on a mat comes down with it, so it is waiting for nobody up there.
      } else if (Math.abs(at - home) > 0.02 && (!heap || !home) && !this.called.has(l.id) && (home || h.y > p.y - 0.5 || flat(h, l.low[0], l.low[2]) > 2) && (flat(h, p.x, p.z) > 6 || Math.abs(h.y - p.y) > 3)) this.called.set(l.id, home);
    }
    if (!on) this.stood = 0;
  }
  private liftsMove(dt: number): void {
    this.setsOut();
    this.feels(dt);
    const r = this.walk.ride; if (r && r.link.kind === 'lift') this.lifts.set(r.link.id, r.k);
    for (const [id, to] of this.called) {
      const l = this.find((a) => a.links, id), at = this.lifts.get(id) ?? 0, step = pace(l) * dt / long(l), next = Math.abs(to - at) <= step ? to : at + Math.sign(to - at) * step;
      if (l.floats) {
        const y = l.low[1] + (l.high[1] - l.low[1]) * at, d = this.deeds.drop, h = this.hero; if (d && !this.bearer && Math.hypot(d.at[0] - l.low[0], d.at[2] - l.low[2]) < 1.6 && Math.abs(d.at[1] - y) < 0.6) d.at[1] += (l.high[1] - l.low[1]) * (next - at);
        if (next < at && h.y < y && flat(h, l.low[0], l.low[2]) < 1.6) continue;
      }
      this.lifts.set(id, next); if (next === to) this.called.delete(id);
    }
  }

  // ───────── The save ─────────
  keep(): Deeds {
    const h = this.hero, d = this.deeds, s = this.walk.safe[0];
    // Never in the middle of a fall, of a boss's room or of dying.
    // The area belongs to that place: at a seam he may be over it already while the last safe step was before it, or the other way round.
    d.area = (s && this.areaAt(s.x, s.y, s.z, 1)) || this.here;
    d.at = h.stance === 'dead' || this.room || !s ? null : [s.x, s.y, s.z, h.face]; d.hp = h.hp; d.drinks = h.drinks; if (h.gulps) d.gulps = h.gulps; else delete d.gulps;
    // What others have of his, and what he has thrown, is his again when he goes on.
    const all = JSON.parse(JSON.stringify(d)) as Deeds; all.down = [...this.felled]; all.weight += this.all.reduce((n, f) => n + (f.holds ?? 0), 0) + this.parts.owed(h); return all;
  }
}
